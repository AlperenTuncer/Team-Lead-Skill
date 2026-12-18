# Ekip Lideri · yapay zeka ajanları için skill

Kod yazan ajanını **ekip liderine** çevirir. Lider işi alt görevlere böler, her görevi uygun role ve modele verir, çıktıları bağımsız ajanlara denetletir ve sana yalnız ilerleme ile sonucu raporlar. Kodu kendisi yazmaz.

Üç sağlayıcıyla çalışır: **Claude** (Claude Code), **Codex** (OpenAI Codex CLI) ve **Gemini** (Antigravity CLI, `agy`). Lider bunlardan herhangi biri olabilir; skill'i hangi oturumda açarsan lider odur. Kod işi iki taraf arasında paylaşılır ("kod çifti"): Claude + Codex, Codex + Gemini ya da Claude + Gemini. Tek sağlayıcın varsa yine çalışır, yalnız çapraz denetim olmaz.

macOS, Linux ve Windows için yazıldı; neyin denendiği aşağıda.

## Ne yapar

- **Görevleri dalgalara böler.** Aynı dalgadaki görevler birbirine bağımlı olmaz ve aynı dosyaya dokunmaz; paralel çalışır.
- **Rol ve model eşler.** Araştırma küçük modele, rutin kod orta modele, planlama ve eleştiri büyük modele gider.
- **Çapraz denetim.** Kodu bir taraf yazdıysa diğer taraf inceler. Yazan kendi işini onaylamaz.
- **Göz ve kulak Gemini.** Video izleme, animasyon ve ses denetimi ile görsel üretim her durumda Gemini'ye gider. Gemini kod çiftinde değilse kod yazmaz.
- **Kontrol kapısı.** Her kodlama görevi önce senin belirlediğin komuttan (`npm test`, `dotnet build` gibi) geçer; geçmeyen iş eleştirmene bile gitmez.
- **Test kilidi.** Kodlayıcı testleri değiştirip "geçti" diyemez; test dosyasına dokunan görev otomatik hata sayılır.
- **Denetçi.** İş bitmeden önce en büyük model, taze bağlamla işin bütününe bakar.
- **Kota dengesi.** İşleri iki tarafa yaklaşık eşit dağıtır; kotası azalan tarafı az kullanır.
- **Çalışma kaydı.** Her çalışmanın sonunda projeye `.ekip/kayit/` altında kısa bir kayıt bırakır; sonraki oturum oradan devam eder.

## Kurulum

```bash
git clone https://github.com/AlperenTuncer/ekip-lideri-skill.git
```

`ekip-lideri` klasörünü liderin skill klasörüne kopyala:

| Lider | macOS / Linux | Windows (PowerShell) |
|---|---|---|
| Claude Code | `cp -r ekip-lideri-skill/ekip-lideri ~/.claude/skills/` | `Copy-Item -Recurse ekip-lideri-skill\ekip-lideri $HOME\.claude\skills\` |
| Codex | `cp -r ekip-lideri-skill/ekip-lideri ~/.codex/skills/` | `Copy-Item -Recurse ekip-lideri-skill\ekip-lideri $HOME\.codex\skills\` |
| Gemini (Antigravity) | `cp -r ekip-lideri-skill/ekip-lideri ~/.gemini/skills/` | `Copy-Item -Recurse ekip-lideri-skill\ekip-lideri $HOME\.gemini\skills\` |

Ajanın skill'i kendiliğinden görmüyorsa klasörü istediğin yere koy ve oturumun başında şunu yaz: "`<yol>/ekip-lideri/SKILL.md` dosyasını oku ve ekip lideri olarak çalış."

Yalnız tek projede kullanmak için klasörü o projenin skill klasörüne (Claude Code'da `.claude/skills/`) kopyala.

## Kullanım

```
/ekip-lideri Sipariş modülüne iade akışı ekle
```

Ya da düz cümleyle: "ekip lideri olarak çalış", "işi ajanlara dağıt". Kod çiftini sen de söyleyebilirsin: "kod çifti Codex ve Gemini olsun".

Lider önce kurulu tarafları yoklar, planı ve tahmini ajan sayısını gösterir, onayından sonra başlar.

## Gereksinimler

| Ne | Zorunlu mu | Not |
|---|---|---|
| Claude Code, Codex CLI ya da Antigravity CLI | En az biri | Lider olarak. İkincisi kuruluysa çapraz denetim yapılır |
| İkinci sağlayıcı | Hayır | Yoksa eleştirmen aynı tarafın farklı modelidir, rapor "çapraz denetim yok" der |
| Antigravity CLI (`agy`) | Hayır | Gemini için; yoksa görsel/işitsel denetim raporda "doğrulanmadı" diye geçer |
| `Workflow` aracı | Hayır | Yalnız Claude Code lider iken, büyük projede; yoksa lider dalgaları kendisi yürütür |
| CodexBar | Hayır | macOS'ta kota okumak için; yoksa lider kotayı sana sorar |
| Python 3 | Hayır | `ajan-nabiz.py` için; ek paket gerekmez |
| Git Bash (Windows) | Hayır | Test kilidi için; yoksa lider test dosyalarına kendisi bakar |

## Kendine göre ayarla

- **Model adları.** `SKILL.md` içindeki denklik tablosu ve Workflow şablonundaki `CODEX` / `MODEL` sabitleri yazıldığı günün model adlarını taşır. Kendi planında hangi modeller varsa onlarla değiştir. Gemini sütunu yer tutucudur (`<gemini-büyük>` gibi): kendi kurulumundaki adları yaz.
- **Kod tarzı.** Varsayılan "minimal, sade, okunabilir". Projendeki `CLAUDE.md` / `AGENTS.md` farklı bir tarz söylüyorsa lider onu kullanır.
- **Maliyet.** Kodlama görevi başına en kötü durumda 6 ajan çalışır. Toplam 10'u aşarsa lider onay ister. Küçük işte ekip kurmaz, sana sorar.

## Bilmen gerekenler

- **Kodun dışarı çıkar.** Claude'a verilen iş Anthropic'e, Codex'e verilen OpenAI'ye, Gemini'ye verilen Google'a gider. Lider bir karşı tarafı ilk kez çağırmadan önce sorar; şirket ya da müşteri kodunda hangi servislerin onaylı olduğunu ayrıca sorar.
- **Çok ajan çok kota demektir.** Bu skill kaliteyi artırmak için tasarlandı, ucuz olmak için değil.
- **Dil.** Skill Türkçe yazıldı; lider seninle Türkçe konuşur. Ajanlara giden görev metinleri de Türkçedir.
- **Geri alınamaz işlemler.** Commit, push, silme ve veritabanı değişikliği için lider her zaman onay ister.
- **Skill metni Claude lider örneğiyle yazıldı.** Başka bir lider aynı kuralları kendi araçlarına çevirerek uygular ("Lider ve taraflar" bölümü bunu anlatır). Workflow şablonu yalnız Claude Code'da ve Claude + Codex çiftiyle çalışır.

## Ne denendi, ne denenmedi

Bu depo tek bir macOS makinede geliştirildi:

| Parça | Durum |
|---|---|
| Claude Code lider, Codex karşı taraf (macOS) | Günlük kullanımda |
| `codex exec` ve `agy -p` çağrı kalıpları (okuma ve yazma modu) | macOS'ta denendi |
| `ajan-nabiz.py`, macOS | Çalışan gerçek süreçle denendi |
| `ajan-nabiz.py`, Windows | Komut tanıma ve durum mantığı örnek Windows süreç verisiyle sınandı; gerçek Windows makinede çalıştırılmadı |
| `claude -p` ile Claude'u başka liderden çağırma | Denenmedi |
| Codex ya da Gemini'nin lider olduğu tam bir çalışma | Denenmedi |
| PowerShell karşılıkları | Denenmedi |
| Skill'in `~/.codex/skills` ve `~/.gemini/skills` klasöründen yüklenmesi | Denenmedi |

Denenmeyen bir parçada sorun görürsen issue aç.

## `ajan-nabiz.py`

Arka planda çalışan Codex, Gemini (`agy`) ve Claude (`claude -p`) süreçlerinin ve Claude Code alt ajanlarının takılıp takılmadığını gösterir. Yalnız okur, hiçbir süreci durdurmaz, model çağırmaz.

```bash
python3 ~/.claude/skills/ekip-lideri/ajan-nabiz.py --bitenleri-gizle
```

Windows'ta:

```powershell
py -3 "$HOME\.claude\skills\ekip-lideri\ajan-nabiz.py" --bitenleri-gizle --kayit .\kayit.log
```

Çıkış kodu 1 ise en az bir ajan takılı demektir; satırda nedeni yazar (stdin bekliyor, kota doldu, onay bekliyor, giriş gerekli).

Windows bir sürecin çıktısının hangi dosyaya yönlendirildiğini vermez. Bu yüzden orada çıktı dosyası komut satırındaki `-o <dosya>` değerinden ve `--kayit` ile verdiğin dosyalardan okunur; `--kayit` vermezsen betik yalnız süreye ve işlemci kullanımına bakar.

## Lisans

MIT. Bkz. [LICENSE](LICENSE).
