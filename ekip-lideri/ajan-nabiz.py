#!/usr/bin/env python3
"""ajan-nabiz: çalışan Codex / Gemini (agy) süreçlerinin ve Claude alt ajanlarının
tıkalı kalıp kalmadığını kontrol eder. Salt okur; hiçbir süreci durdurmaz.

Kullanım:
  python3 ajan-nabiz.py                 # tek seferlik tablo
  python3 ajan-nabiz.py --esik 180      # şu kadar sn sessizlik "takılı" sayılır (varsayılan 180)
  python3 ajan-nabiz.py --izle 60       # 60 sn'de bir yinele (Ctrl+C ile çık)
  python3 ajan-nabiz.py --json          # makinece okunur çıktı
  python3 ajan-nabiz.py --pencere 3     # Claude alt ajanları için son kaç saate bakılır (varsayılan 3)

Çıkış kodu: 0 = takılı yok, 1 = en az bir ajan TAKILI.

Durumlar:
  ÇALIŞIYOR  son çıktı eşikten yeni
  SESSİZ     eşikten uzun süredir çıktı yok ama işlemci kullanıyor (uzun düşünme/render olabilir)
  TAKILI     eşikten uzun süredir çıktı yok ve işlemci boşta, ya da bilinen bir takılma işareti var
  BİTTİ      (yalnız Claude alt ajanı) kayıt bitmiş görünüyor
  DURDURULDU (yalnız Claude alt ajanı) kullanıcı elle durdurmuş; çalışmıyor, takılı sayılmaz
"""
import argparse, glob, json, os, re, subprocess, sys, time
from datetime import datetime

EV = os.path.expanduser("~")
ISARETLER = [
    (r"Reading (additional input|prompt) from stdin", "stdin bekliyor (komuta `< /dev/null` ekle)"),
    (r"No prompt provided via stdin", "prompt ulaşmadı (argüman sırası: prompt, sonra -i)"),
    (r"rate limit|usage limit|\b429\b|quota exceeded|RESOURCE_EXHAUSTED", "kota/limit doldu"),
    (r"PreToolUse Failed", "hook reddetti (PreToolUse Failed)"),
    (r"waiting for approval|Do you want to|Allow this|\(y/n\)", "onay bekliyor"),
    (r"not logged in|login required|401 Unauthorized", "giriş gerekli"),
]


def calistir(komut):
    try:
        return subprocess.run(komut, capture_output=True, text=True, timeout=10).stdout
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


def fd_hedefi(pid, fd):
    """lsof ile sürecin fd'sinin (0=stdin, 1=stdout, cwd) gösterdiği yol."""
    cikti = calistir(["lsof", "-a", "-p", str(pid), "-d", str(fd), "-Fn"])
    for satir in cikti.splitlines():
        if satir.startswith("n"):
            return satir[1:]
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


def codex_rollout(baslangic_ts):
    """Sürecin başlangıcına en yakın Codex oturum kaydı (±90 sn)."""
    en_iyi, fark = "", 91
    gun = datetime.fromtimestamp(baslangic_ts)
    for d in {gun.strftime("%Y/%m/%d"), datetime.now().strftime("%Y/%m/%d")}:
        for yol in glob.glob(f"{EV}/.codex/sessions/{d}/rollout-*.jsonl"):
            m = re.search(r"rollout-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})", yol)
            if not m:
                continue
            t = datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S").timestamp()
            if abs(t - baslangic_ts) < fark:
                en_iyi, fark = yol, abs(t - baslangic_ts)
    return en_iyi


def surecler(esik):
    simdi = time.time()
    sonuc, adaylar, cocuklar, cpular = [], [], {}, {}
    ps = calistir(["ps", "-axo", "pid=,ppid=,etime=,pcpu=,command="])
    for satir in ps.splitlines():
        p = satir.split(None, 4)
        if len(p) < 5:
            continue
        pid, ppid, etime, cpu, komut = p
        cocuklar.setdefault(ppid, []).append(pid)
        cpular[pid] = float(cpu)
        # Masaüstü uygulamalarının kendi arka plan süreçleri ajan değildir.
        if ".app/Contents/" in komut or "ajan-nabiz" in komut:
            continue
        parcalar = komut.split()
        # İlk iki parçaya bak: `codex exec ...` ya da `node /yol/codex exec ...`
        adlar = [os.path.basename(x) for x in parcalar[:2]]
        if "codex" in adlar and "exec" in parcalar[1:6]:
            tur = "codex"
        elif "agy" in adlar and re.search(r"\s(-p|--print|--prompt)(\s|=|$)", komut):
            tur = "gemini"
        else:
            continue
        adaylar.append((pid, ppid, etime, cpu, komut, tur))
    eslesen = {a[0] for a in adaylar}
    for pid, ppid, etime, cpu, komut, tur in adaylar:
        # Sarmalayıcı (node/sh) ile asıl süreç ikisi de eşleşirse yalnız çocuğu say.
        if any(a[1] == pid for a in adaylar):
            continue
        # Ajanın başlattığı komutlar (test, render) da iş sayılır: alt süreçlerin işlemcisini topla.
        yigin, toplam, gorulen = [pid], 0.0, set()
        while yigin:
            x = yigin.pop()
            if x in gorulen:
                continue
            gorulen.add(x)
            toplam += cpular.get(x, 0.0)
            yigin.extend(cocuklar.get(x, []))
        cpu = f"{toplam:.1f}"
        sure = etime_sn(etime)
        cwd = fd_hedefi(pid, "cwd")
        stdin = fd_hedefi(pid, 0)
        stdout = fd_hedefi(pid, 1)
        zamanlar, metin = [], ""
        if stdout and os.path.isfile(stdout):
            zamanlar.append(os.path.getmtime(stdout))
            metin += kuyruk(stdout)
        if tur == "codex":
            r = codex_rollout(simdi - sure)
            if r:
                zamanlar.append(os.path.getmtime(r))
                metin += kuyruk(r, 2000)
        sessiz = int(simdi - max(zamanlar)) if zamanlar else None
        neden = isaret_bul(metin)
        if not neden and stdin and stdin != "/dev/null" and not os.path.isfile(stdin) and sure > 60 and float(cpu) < 0.5 and (sessiz is None or sessiz > 60):
            neden = "stdin açık ve süreç boşta (stdin bekliyor olabilir)"
        if neden or (sessiz is not None and sessiz >= esik and float(cpu) < 1.0):
            durum = "TAKILI"
            neden = neden or f"{sessiz} sn'dir çıktı yok, işlemci boşta"
        elif sessiz is not None and sessiz >= esik:
            durum, neden = "SESSİZ", f"{sessiz} sn'dir çıktı yok ama işlemci %{cpu}"
        elif sessiz is None and sure >= esik and float(cpu) < 1.0:
            durum, neden = "SESSİZ", "çıktı dosyası bulunamadı, işlemci boşta (elle bak)"
        else:
            durum = "ÇALIŞIYOR"
        gorev = re.sub(r"\s+", " ", komut)
        sonuc.append({"tur": tur, "pid": int(pid), "durum": durum, "sure_sn": sure, "sessiz_sn": sessiz,
                      "cpu": float(cpu), "neden": neden, "klasor": cwd, "cikti": stdout, "komut": gorev[:140]})
    return sonuc


def claude_alt_ajanlar(esik, pencere_saat):
    simdi = time.time()
    sonuc = []
    for meta_yol in glob.glob(f"{EV}/.claude/projects/*/*/subagents/agent-*.meta.json"):
        kayit = meta_yol.replace(".meta.json", ".jsonl")
        if not os.path.isfile(kayit):
            continue
        mt = os.path.getmtime(kayit)
        if simdi - mt > pencere_saat * 3600:
            continue
        try:
            meta = json.load(open(meta_yol, encoding="utf-8"))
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
        sonuc.append({"tur": "claude", "pid": None, "durum": durum, "sure_sn": None, "sessiz_sn": sessiz,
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
        print("Çalışan Codex/Gemini süreci ya da yakın zamanda çalışmış Claude alt ajanı yok.")
        return
    sira = {"TAKILI": 0, "SESSİZ": 1, "ÇALIŞIYOR": 2, "DURDURULDU": 3, "BİTTİ": 4}
    for a in sorted(ajanlar, key=lambda x: sira[x["durum"]]):
        print(f"[{a['durum']:<9}] {a['tur']:<6} pid={a['pid'] or '-':<6} süre={sure_yaz(a['sure_sn']):<12} "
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
    ap = argparse.ArgumentParser(description="Codex/Gemini/Claude ajanları takılı mı?")
    ap.add_argument("--esik", type=int, default=180)
    ap.add_argument("--pencere", type=float, default=3)
    ap.add_argument("--izle", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--bitenleri-gizle", action="store_true")
    a = ap.parse_args()
    while True:
        ajanlar = surecler(a.esik) + claude_alt_ajanlar(a.esik, a.pencere)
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
