# Ekip Lideri · Claude Code skill'i

Claude Code'u kod yazan ajandan **ekip liderine** çevirir. Lider işi alt görevlere böler, her görevi uygun role ve modele verir, çıktıları bağımsız ajanlara denetletir ve sana yalnız ilerleme ile sonucu raporlar. Kodu kendisi yazmaz.

İki tarafla çalışır: **Claude alt ajanları** ve (kuruluysa) **OpenAI Codex CLI**. Codex yoksa her şey Claude tarafında döner. Video, ses ve görsel işlerde üçüncü taraf olarak (kuruluysa) **Gemini** devreye girer.

## Ne yapar

- **Görevleri dalgalara böler.** Aynı dalgadaki görevler birbirine bağımlı olmaz ve aynı dosyaya dokunmaz; paralel çalışır.
- **Rol ve model eşler.** Araştırma küçük modele, rutin kod orta modele, planlama ve eleştiri büyük modele gider.
- **Çapraz denetim.** Claude yazdıysa Codex inceler, Codex yazdıysa Claude inceler. Yazan kendi işini onaylamaz.
- **Göz ve kulak Gemini.** Kod işi Claude ile Codex arasında paylaşılır; video izleme, animasyon ve ses denetimi ile görsel üretim Gemini'ye gider. Gemini kod yazmaz, kod incelemez.
- **Kontrol kapısı.** Her kodlama görevi önce senin belirlediğin komuttan (`npm test`, `dotnet build` gibi) geçer; geçmeyen iş eleştirmene bile gitmez.
- **Test kilidi.** Kodlayıcı testleri değiştirip "geçti" diyemez; test dosyasına dokunan görev otomatik hata sayılır.
- **Denetçi.** İş bitmeden önce en büyük model, taze bağlamla işin bütününe bakar.
- **Kota dengesi.** İşleri iki tarafa yaklaşık eşit dağıtır; kotası azalan tarafı az kullanır.
- **Çalışma kaydı.** Her çalışmanın sonunda projeye `.ekip/kayit/` altında kısa bir kayıt bırakır; sonraki oturum oradan devam eder.

## Kurulum

```bash
git clone https://github.com/AlperenTuncer/ekip-lideri-skill.git
```

```bash
cp -r ekip-lideri-skill/ekip-lideri ~/.claude/skills/
```

Yalnız tek projede kullanmak için klasörü o projenin `.claude/skills/` klasörüne kopyala.

## Kullanım

Claude Code'da:

```
/ekip-lideri Sipariş modülüne iade akışı ekle
```

Ya da düz cümleyle: "ekip lideri olarak çalış", "işi ajanlara dağıt".

Lider önce planı ve tahmini ajan sayısını gösterir, onayından sonra başlar.

## Gereksinimler

| Ne | Zorunlu mu | Not |
|---|---|---|
| Claude Code | Evet | Alt ajan (`Agent`) desteği olan güncel bir sürüm |
| OpenAI Codex CLI | Hayır | Kuruluysa işlerin yarısı ve çapraz denetim Codex'e gider |
| Antigravity CLI (`agy`) | Hayır | Gemini için; yoksa görsel/işitsel denetim raporda "doğrulanmadı" diye geçer |
| `Workflow` aracı | Hayır | Yalnız büyük projelerde; yoksa lider dalgaları kendisi yürütür |
| CodexBar | Hayır | macOS'ta kota okumak için; yoksa lider kotayı sana sorar |
| Python 3 | Hayır | `ajan-nabiz.py` için (macOS) |

## Kendine göre ayarla

- **Model adları.** `SKILL.md` içindeki denklik tablosu ve Workflow şablonundaki `CODEX` / `MODEL` sabitleri yazıldığı günün model adlarını taşır. Kendi planında hangi modeller varsa onlarla değiştir. Gemini bölümündeki `<gemini-modeli>` yerine kendi kurulumundaki model adını yaz.
- **Kod tarzı.** Varsayılan "minimal, sade, okunabilir". Projendeki `CLAUDE.md` / `AGENTS.md` farklı bir tarz söylüyorsa lider onu kullanır.
- **Maliyet.** Kodlama görevi başına en kötü durumda 6 ajan çalışır. Toplam 10'u aşarsa lider onay ister. Küçük işte ekip kurmaz, sana sorar.

## Bilmen gerekenler

- **Kodun dışarı çıkar.** Codex'e verilen görev OpenAI'ye gider. Gemini'ye verilen dosya da Google'a gider. Lider ilk Codex ve ilk Gemini çağrısından önce sorar; şirket ya da müşteri kodunda hangi servislerin onaylı olduğunu ayrıca sorar.
- **Çok ajan çok kota demektir.** Bu skill kaliteyi artırmak için tasarlandı, ucuz olmak için değil.
- **Dil.** Skill Türkçe yazıldı; lider seninle Türkçe konuşur. Ajanlara giden görev metinleri de Türkçedir.
- **Geri alınamaz işlemler.** Commit, push, silme ve veritabanı değişikliği için lider her zaman onay ister.

## `ajan-nabiz.py`

Arka planda çalışan Codex, Gemini (`agy`) süreçlerinin ve Claude alt ajanlarının takılıp takılmadığını gösterir. Yalnız okur, hiçbir süreci durdurmaz, model çağırmaz.

```bash
python3 ~/.claude/skills/ekip-lideri/ajan-nabiz.py --bitenleri-gizle
```

Çıkış kodu 1 ise en az bir ajan takılı demektir; satırda nedeni yazar (stdin bekliyor, kota doldu, onay bekliyor). macOS içindir.

## Lisans

MIT. Bkz. [LICENSE](LICENSE).
