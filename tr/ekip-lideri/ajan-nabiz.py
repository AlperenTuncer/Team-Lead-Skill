#!/usr/bin/env python3
"""ajan-nabiz: çalışan Codex / Gemini (agy) / Claude (claude -p) süreçlerinin ve Claude Code
alt ajanlarının tıkalı kalıp kalmadığını kontrol eder. Salt okur; hiçbir süreci durdurmaz,
model çağırmaz. macOS, Linux ve Windows'ta çalışır; ek paket gerektirmez.

Kullanım (Windows'ta `python3` yerine `py -3` ya da `python`):
  python3 ajan-nabiz.py                 # tek seferlik tablo
  python3 ajan-nabiz.py --esik 180      # şu kadar sn sessizlik "takılı" sayılır (varsayılan 180)
  python3 ajan-nabiz.py --izle 60       # 60 sn'de bir yinele (Ctrl+C ile çık)
  python3 ajan-nabiz.py --json          # makinece okunur çıktı
  python3 ajan-nabiz.py --pencere 3     # Claude Code alt ajanları için son kaç saate bakılır (varsayılan 3)
  python3 ajan-nabiz.py --kayit a.log --kayit b.log
                                        # sürecin çıktı dosyası bulunamazsa bu dosyalara bakılır

Çıkış kodu: 0 = takılı yok, 1 = en az bir ajan TAKILI.

Durumlar:
  ÇALIŞIYOR  son çıktı eşikten yeni
  SESSİZ     eşikten uzun süredir çıktı yok ama işlemci kullanıyor (uzun düşünme/render olabilir)
  TAKILI     eşikten uzun süredir çıktı yok ve işlemci boşta, ya da bilinen bir takılma işareti var
  BİTTİ      (yalnız Claude Code alt ajanı) kayıt bitmiş görünüyor
  DURDURULDU (yalnız Claude Code alt ajanı) kullanıcı elle durdurmuş; çalışmıyor, takılı sayılmaz

Platform farkı:
  macOS/Linux  süreçler `ps`, çıktı dosyası ve stdin `lsof` (yoksa Linux'ta /proc) ile bulunur.
  Windows      süreçler PowerShell (`Get-CimInstance Win32_Process`) ile okunur. Windows bir sürecin
               çıktısının hangi dosyaya yönlendirildiğini vermez; bu yüzden çıktı dosyası komut
               satırındaki `-o <dosya>` değerinden ve `--kayit` ile verdiğin dosyalardan alınır.
               "stdin bekliyor" tahmini Windows'ta yapılamaz; kayıttaki işaretlerden yakalanır.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time
from datetime import datetime

WINDOWS = os.name == "nt"
EV = os.path.expanduser("~")
BOS_GIRDI = ("/dev/null", "NUL", "nul")
SARMALAYICI = ("node", "bun", "deno", "npx", "sh", "bash", "zsh", "cmd", "powershell", "pwsh", "env", "winpty")
ISARETLER = [
    (r"Reading (additional input|prompt) from stdin", "stdin bekliyor (bash: komuta `< /dev/null` ekle; PowerShell: `$null | <komut>`)"),
    (r"No prompt provided via stdin", "prompt ulaşmadı (argüman sırası: prompt, sonra -i)"),
    (r"took \"--\w+\" as its prompt", "agy promptu almadı (promptu -p'nin hemen ardına yaz)"),
    (r"rate limit|usage limit|\b429\b|quota exceeded|RESOURCE_EXHAUSTED", "kota/limit doldu"),
    (r"PreToolUse Failed", "hook reddetti (PreToolUse Failed)"),
    (r"waiting for approval|Do you want to|Allow this|\(y/n\)", "onay bekliyor"),
    (r"not logged in|login required|401 Unauthorized|Failed to authenticate", "giriş gerekli"),
]

# Windows: iki ölçüm arasındaki işlemci süresi farkından anlık yüzde çıkarılır (≈1 sn sürer).
PS_SURECLER = r"""
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$a = Get-CimInstance Win32_Process | Select-Object ProcessId, KernelModeTime, UserModeTime
Start-Sleep -Milliseconds 1000
$b = Get-CimInstance Win32_Process
$h = @{}
foreach ($p in $a) { $h[[int]$p.ProcessId] = [double]$p.KernelModeTime + [double]$p.UserModeTime }
$simdi = Get-Date
$b | ForEach-Object {
  $t = [double]$_.KernelModeTime + [double]$_.UserModeTime
  $o = $h[[int]$_.ProcessId]; if ($null -eq $o) { $o = $t }
  $s = 0; if ($_.CreationDate) { $s = [int]($simdi - $_.CreationDate).TotalSeconds }
  [pscustomobject]@{ pid = [int]$_.ProcessId; ppid = [int]$_.ParentProcessId; sure = $s
                     cpu = [math]::Round(($t - $o) / 100000, 1); komut = [string]$_.CommandLine }
} | ConvertTo-Json -Compress
"""


def calistir(komut, sure=10):
    try:
        return subprocess.run(komut, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=sure).stdout or ""
    except Exception:
        return ""


def etime_sn(s):
    # ps etime: [[gg-]ss:]dd:ss
    gun = 0
    if "-" in s:
        g, s = s.split("-", 1)
        gun = int(g)
    p = [int(x) for x in s.split(":")]
    while len(p) < 3:
        p.insert(0, 0)
    return gun * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def surec_listesi_posix():
    liste = []
    for satir in calistir(["ps", "-axo", "pid=,ppid=,etime=,pcpu=,command="]).splitlines():
        p = satir.split(None, 4)
        if len(p) < 5:
            continue
        try:
            liste.append({"pid": p[0], "ppid": p[1], "sure": etime_sn(p[2]), "cpu": float(p[3]), "komut": p[4]})
        except ValueError:
            continue
    return liste


def windows_json_coz(metin):
    """PowerShell çıktısını (tek nesne ya da dizi) süreç listesine çevirir."""
    try:
        veri = json.loads(metin)
    except Exception:
        return []
    if isinstance(veri, dict):
        veri = [veri]
    liste = []
    for v in veri:
        if not isinstance(v, dict) or not v.get("komut"):
            continue
        liste.append({"pid": str(v.get("pid")), "ppid": str(v.get("ppid")), "sure": int(v.get("sure") or 0),
                      "cpu": float(v.get("cpu") or 0), "komut": str(v["komut"])})
    return liste


def surec_listesi_windows():
    for kabuk in ("powershell", "pwsh"):
        if shutil.which(kabuk):
            cikti = calistir([kabuk, "-NoProfile", "-NonInteractive", "-Command", PS_SURECLER], sure=40)
            liste = windows_json_coz(cikti)
            if liste:
                return liste
    return []


def fd_hedefi(pid, fd):
    """Sürecin fd'sinin (0=stdin, 1=stdout, cwd) gösterdiği yol. Windows'ta bilinemez."""
    if WINDOWS:
        return ""
    if shutil.which("lsof"):
        for satir in calistir(["lsof", "-a", "-p", str(pid), "-d", str(fd), "-Fn"]).splitlines():
            if satir.startswith("n"):
                return satir[1:]
    try:  # Linux'ta lsof yoksa
        return os.readlink(f"/proc/{pid}/cwd" if fd == "cwd" else f"/proc/{pid}/fd/{fd}")
    except Exception:
        return ""


def kuyruk(yol, bayt=4000):
    try:
        with open(yol, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - bayt))
            return f.read().decode("utf-8", "replace")
    except Exception:
        return ""


def isaret_bul(metin):
    for desen, aciklama in ISARETLER:
        if re.search(desen, metin, re.I):
            return aciklama
    return ""


def tur_bul(komut):
    """Komut satırından ajan türü: codex | gemini | claude | ''."""
    # Masaüstü uygulamalarının kendi arka plan süreçleri ajan değildir.
    if ".app/Contents/" in komut or "ajan-nabiz" in komut or "\\WindowsApps\\" in komut:
        return ""
    parcalar = [x.strip('"') for x in re.findall(r'"[^"]*"|\S+', komut)]
    ad = lambda x: re.sub(r"\.(exe|cmd|bat|ps1|js|mjs)$", "", os.path.basename(x.replace("\\", "/")).lower())
    # Ajan komutu en başta ya da bir sarmalayıcının ardında durur:
    # `codex exec ...`, `node /yol/codex exec ...`, `cmd /c codex exec ...`, `"C:\Program Files\nodejs\node.exe" ...\codex.js exec ...`
    for i, x in enumerate(parcalar[:5]):
        if ad(x) in ("codex", "agy", "claude"):
            arac, kalan = ad(x), parcalar[i + 1:]
            break
        if not (ad(x) in SARMALAYICI or x.startswith("-") or x.lower() == "/c"):
            return ""
    else:
        return ""
    if arac == "codex":
        return "codex" if "exec" in kalan[:5] else ""
    if any(k in ("-p", "--print", "--prompt") or k.startswith(("-p=", "--print=", "--prompt=")) for k in kalan):
        return "gemini" if arac == "agy" else "claude"
    return ""


def komuttaki_cikti(komut):
    """`-o <dosya>` / `--output-last-message <dosya>` ile verilen çıktı dosyası (varsa)."""
    m = re.search(r"\s(?:-o|--output-last-message)[\s=]+(\"[^\"]+\"|'[^']+'|\S+)", komut)
    return m.group(1).strip("\"'") if m else ""


def codex_rollout(baslangic_ts):
    """Sürecin başlangıcına en yakın Codex oturum kaydı (±90 sn)."""
    en_iyi, fark = "", 91
    gun = datetime.fromtimestamp(baslangic_ts)
    for d in {gun.strftime("%Y/%m/%d"), datetime.now().strftime("%Y/%m/%d")}:
        for yol in glob.glob(os.path.join(EV, ".codex", "sessions", *d.split("/"), "rollout-*.jsonl")):
            m = re.search(r"rollout-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})", yol)
            if not m:
                continue
            t = datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S").timestamp()
            if abs(t - baslangic_ts) < fark:
                en_iyi, fark = yol, abs(t - baslangic_ts)
    return en_iyi


def surecler(esik, liste=None, ek_kayitlar=()):
    simdi = time.time()
    if liste is None:
        liste = surec_listesi_windows() if WINDOWS else surec_listesi_posix()
    sonuc, adaylar, cocuklar, cpular = [], [], {}, {}
    for s in liste:
        cocuklar.setdefault(s["ppid"], []).append(s["pid"])
        cpular[s["pid"]] = s["cpu"]
        tur = tur_bul(s["komut"])
        if tur:
            adaylar.append((s, tur))
    for s, tur in adaylar:
        pid, komut, sure = s["pid"], s["komut"], s["sure"]
        # Sarmalayıcı (node/sh/cmd) ile asıl süreç ikisi de eşleşirse yalnız çocuğu say.
        if any(a["ppid"] == pid for a, _ in adaylar):
            continue
        # Ajanın başlattığı komutlar (test, render) da iş sayılır: alt süreçlerin işlemcisini topla.
        yigin, cpu, gorulen = [pid], 0.0, set()
        while yigin:
            x = yigin.pop()
            if x in gorulen:
                continue
            gorulen.add(x)
            cpu += cpular.get(x, 0.0)
            yigin.extend(cocuklar.get(x, []))
        cwd, stdin, stdout = fd_hedefi(pid, "cwd"), fd_hedefi(pid, 0), fd_hedefi(pid, 1)
        zamanlar, metin, kayit = [], "", ""
        adaylar_dosya = [stdout, komuttaki_cikti(komut)]
        if not (stdout and os.path.isfile(stdout)):
            adaylar_dosya += list(ek_kayitlar)   # çıktı dosyası bilinmiyorsa kullanıcının verdikleri
        for yol in adaylar_dosya:
            if yol and os.path.isfile(yol):
                zamanlar.append(os.path.getmtime(yol))
                metin += kuyruk(yol)
                kayit = kayit or yol
        if tur == "codex":
            r = codex_rollout(simdi - sure)
            if r:
                zamanlar.append(os.path.getmtime(r))
                metin += kuyruk(r, 2000)
        sessiz = max(0, int(simdi - max(zamanlar))) if zamanlar else None
        neden = isaret_bul(metin)
        if (not neden and stdin and stdin not in BOS_GIRDI and not os.path.isfile(stdin)
                and sure > 60 and cpu < 0.5 and (sessiz is None or sessiz > 60)):
            neden = "stdin açık ve süreç boşta (stdin bekliyor olabilir)"
        if neden or (sessiz is not None and sessiz >= esik and cpu < 1.0):
            durum = "TAKILI"
            neden = neden or f"{sessiz} sn'dir çıktı yok, işlemci boşta"
        elif sessiz is not None and sessiz >= esik:
            durum, neden = "SESSİZ", f"{sessiz} sn'dir çıktı yok ama işlemci %{cpu:.1f}"
        elif sessiz is None and sure >= esik and cpu < 1.0:
            durum, neden = "SESSİZ", "çıktı dosyası bulunamadı, işlemci boşta (elle bak ya da --kayit ver)"
        else:
            durum = "ÇALIŞIYOR"
        sonuc.append({"tur": tur, "pid": int(pid), "durum": durum, "sure_sn": sure, "sessiz_sn": sessiz,
                      "cpu": round(cpu, 1), "neden": neden, "klasor": cwd, "cikti": kayit,
                      "komut": re.sub(r"\s+", " ", komut)[:140]})
    return sonuc


def claude_alt_ajanlar(esik, pencere_saat):
    simdi = time.time()
    sonuc = []
    desen = os.path.join(EV, ".claude", "projects", "*", "*", "subagents", "agent-*.meta.json")
    for meta_yol in glob.glob(desen):
        kayit = meta_yol.replace(".meta.json", ".jsonl")
        if not os.path.isfile(kayit):
            continue
        mt = os.path.getmtime(kayit)
        if simdi - mt > pencere_saat * 3600:
            continue
        try:
            with open(meta_yol, encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            meta = {}
        sessiz = int(simdi - mt)
        if meta.get("finished"):
            durum, neden = "BİTTİ", ""
        elif "[Request interrupted by user]" in kuyruk(kayit, 1500):
            # Elle durdurulan ajan "finished" işareti almaz; takılı değildir.
            durum, neden = "DURDURULDU", "kullanıcı durdurdu (kayıt kapanmamış, çalışmıyor)"
        elif sessiz >= esik:
            durum, neden = "TAKILI", f"{sessiz} sn'dir kayda yazı yok ve bitmiş işaretlenmemiş"
            ek = isaret_bul(kuyruk(kayit, 3000))
            if ek:
                neden += f"; {ek}"
        else:
            durum, neden = "ÇALIŞIYOR", ""
        sonuc.append({"tur": "claude-alt", "pid": None, "durum": durum, "sure_sn": None, "sessiz_sn": sessiz,
                      "cpu": None, "neden": neden, "klasor": "", "cikti": kayit,
                      "komut": f"{meta.get('description', '?')} ({meta.get('model', '?')})"})
    return sonuc


def sure_yaz(sn):
    if sn is None:
        return "-"
    if sn < 60:
        return f"{sn} sn"
    if sn < 3600:
        return f"{sn // 60} dk {sn % 60} sn"
    return f"{sn // 3600} sa {sn % 3600 // 60} dk"


def tablo(ajanlar):
    if not ajanlar:
        print("Çalışan Codex/Gemini/Claude süreci ya da yakın zamanda çalışmış Claude Code alt ajanı yok.")
        return
    sira = {"TAKILI": 0, "SESSİZ": 1, "ÇALIŞIYOR": 2, "DURDURULDU": 3, "BİTTİ": 4}
    for a in sorted(ajanlar, key=lambda x: sira[x["durum"]]):
        print(f"[{a['durum']:<9}] {a['tur']:<10} pid={a['pid'] or '-':<6} süre={sure_yaz(a['sure_sn']):<12} "
              f"son çıktı={sure_yaz(a['sessiz_sn'])} önce  {a['komut'][:70]}")
        if a["neden"]:
            print(f"            ↳ {a['neden']}")
        if a["durum"] in ("TAKILI", "SESSİZ") and a["cikti"]:
            print(f"            ↳ kayıt: {a['cikti']}")
    takili = sum(a["durum"] == "TAKILI" for a in ajanlar)
    print(f"\nÖzet: {len(ajanlar)} ajan, {takili} takılı, "
          f"{sum(a['durum'] == 'SESSİZ' for a in ajanlar)} sessiz, "
          f"{sum(a['durum'] == 'ÇALIŞIYOR' for a in ajanlar)} çalışıyor.")


def main():
    for akis in (sys.stdout, sys.stderr):  # Windows konsolunda Türkçe harfler bozulmasın
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Codex/Gemini/Claude ajanları takılı mı?")
    ap.add_argument("--esik", type=int, default=180)
    ap.add_argument("--pencere", type=float, default=3)
    ap.add_argument("--izle", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--bitenleri-gizle", action="store_true")
    ap.add_argument("--kayit", action="append", default=[], metavar="DOSYA",
                    help="çıktı dosyası bulunamayan süreçler için bakılacak kayıt dosyası (tekrarlanabilir)")
    a = ap.parse_args()
    while True:
        ajanlar = surecler(a.esik, ek_kayitlar=a.kayit) + claude_alt_ajanlar(a.esik, a.pencere)
        if a.bitenleri_gizle:
            ajanlar = [x for x in ajanlar if x["durum"] not in ("BİTTİ", "DURDURULDU")]
        if a.json:
            print(json.dumps(ajanlar, ensure_ascii=False, indent=1))
        else:
            if a.izle:
                print(f"\n=== {datetime.now():%H:%M:%S} ===")
            tablo(ajanlar)
        if not a.izle:
            sys.exit(1 if any(x["durum"] == "TAKILI" for x in ajanlar) else 0)
        time.sleep(a.izle)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
