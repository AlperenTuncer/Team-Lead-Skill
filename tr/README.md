# Ekip Lideri · yapay zeka ajanları için skill

English version: [README.md](../README.md)

Yapay zeka ajanını tek başına çalışan birinden **ekip liderine** çevirir. Lider işi alt görevlere böler, her görevi uygun role ve modele verir, çıktıları bağımsız ajanlara denetletir ve sana yalnız ilerleme ile sonucu raporlar. İşi kendisi yapmaz, yönetir.

İş kod olmak zorunda değil. Birden çok parçası olan ve bağımsız bir gözün bakması gereken her işte kullanılır:

| İş türü | Örnek | Ekip nasıl çalışır |
|---|---|---|
| Araştırma | "Şu üç aracı karşılaştır, kaynaklı rapor yaz" | Araştırmacılar paralel toplar, yazar birleştirir, eleştirmen iddiaları kaynağa karşı sınar |
| Yazı ve doküman | Teklif, kılavuz, sunum metni, blog yazısı | Planlayıcı iskeleti çıkarır, yazarlar bölümleri yazar, eleştirmen tutarlılığa bakar |
| Veri ve analiz | Tabloları temizle, özet çıkar, bulguları raporla | Bir ajan hesaplar, başka taraftan bir ajan sonucu yeniden hesaplayıp karşılaştırır |
| Video ve görsel | Kurgu denetimi, kapak görseli, sahne listesi | Gemini izler ve dinler, lider onun gözlemini kendi incelemesiyle karşılaştırır |
| Yazılım | Yeni özellik, hata düzeltme, taşıma | Kodlayıcılar yazar, kontrol komutu ve karşı taraftan eleştirmen denetler |

Üç sağlayıcıyla çalışır: **Claude** (Claude Code), **Codex** (OpenAI Codex CLI) ve **Gemini** (Antigravity CLI, `agy`). Lider bunlardan herhangi biri olabilir; skill'i hangi oturumda açarsan lider odur. İş iki taraf arasında paylaşılır ("çift"): Claude + Codex, Codex + Gemini ya da Claude + Gemini. Tek sağlayıcın varsa yine çalışır, yalnız çapraz denetim olmaz.

macOS, Linux ve Windows için yazıldı; neyin denendiği aşağıda.

## Ekip nasıl dizilir

```mermaid
flowchart TD
    U(["Sen"])
    L["<b>Ekip Lideri</b><br/>planlar, dağıtır, denetler, raporlar<br/>işi kendisi yapmaz"]
    U -->|"hedef"| L

    subgraph EKIP["Çalışanlar · paralel dalgalar, iki tarafa bölünür (ör. Claude + Codex)"]
        R["<b>Araştırmacı</b><br/>küçük model"]
        P["<b>Planlayıcı</b><br/>büyük model"]
        C["<b>Kodlayıcı / Yazar</b><br/>orta model"]
        V["<b>Doğrulayıcı</b><br/>gerçekten çalıştırır"]
    end
    L -->|"her göreve bir brief"| EKIP

    G["<b>Kontrol kapısı</b><br/>kontrol komutu + test kilidi<br/>(yazılım işinde)"]
    K["<b>Eleştirmen</b><br/>karşı taraftan<br/>büyük model, salt okunur"]
    O["<b>Gözlemci · Gemini</b><br/>video, ses, görsel"]
    F["<b>Düzeltici</b><br/>eleştirmenin tarafından değil<br/>en fazla 2 tur"]
    A["<b>Denetçi</b><br/>en büyük model, taze bağlam<br/>işin bütününe bakar"]
    S(["Ekip Lideri sana raporlar"])

    C --> G
    C -.-> O
    G -->|"geçti"| K
    G -->|"kaldı"| F
    K -->|"bulgular"| F
    F -.->|"yeniden kontrol"| G
    K -->|"bulgu yok"| A
    O -.->|"gözlem"| A
    A -->|"onay"| S
```

Lider en üsttedir ve seninle konuşan tek odur. Çalışanlar kendi işini onaylamaz: bir tarafın ürettiğini diğer taraf inceler. Denetçi, lider sana "bitti" demeden önce işin bütününe bakan taze bir gözdür; düzeltme isterse iş Düzeltici'ye döner, bir tur daha sonra da onay çıkmazsa lider sana sorar.

## Ne yapar

- **İşi dalgalara böler.** Aynı dalgadaki görevler birbirine bağımlı olmaz ve aynı dosyaya dokunmaz; paralel çalışır.
- **Rol ve model eşler.** Arama ve özet küçük modele, rutin yazım orta modele, planlama ve eleştiri büyük modele gider. Roller: araştırmacı, planlayıcı, yazar, kodlayıcı, eleştirmen, doğrulayıcı, gözlemci, denetçi.
- **Çapraz denetim.** İşi bir taraf yaptıysa diğer taraf inceler. Yapan kendi işini onaylamaz.
- **Kabul kriteri.** Her görevin "bitti" tanımı baştan yazılır; eleştirmen çıktıyı o kritere göre sınar, "güzel olmuş" demez.
- **Göz ve kulak Gemini.** Video izleme, animasyon ve ses denetimi ile görsel üretim Gemini'ye gider.
- **Denetçi.** İş bitmeden önce en büyük model, taze bağlamla işin bütününe bakar: hedef karşılandı mı, parçalar birbiriyle çelişiyor mu, sessizce düşen iş var mı.
- **Kota dengesi.** İşleri iki tarafa yaklaşık eşit dağıtır; kotası azalan tarafı az kullanır.
- **Çalışma kaydı.** Her çalışmanın sonunda iş klasörüne `.ekip/kayit/` altında kısa bir kayıt bırakır; sonraki oturum oradan devam eder.

İş yazılımsa iki koruma daha devreye girer:

- **Kontrol kapısı.** Her kodlama görevi önce senin belirlediğin komuttan (`npm test`, `dotnet build` gibi) geçer; geçmeyen iş eleştirmene bile gitmez.
- **Test kilidi.** Kodlayıcı testleri değiştirip "geçti" diyemez; test dosyasına dokunan görev otomatik hata sayılır.

## Kurulum

```bash
git clone https://github.com/AlperenTuncer/Team-Lead-Skill.git
```

`ekip-lideri` klasörünü liderin skill klasörüne kopyala:

| Lider | macOS / Linux | Windows (PowerShell) |
|---|---|---|
| Claude Code | `cp -r Team-Lead-Skill/tr/ekip-lideri ~/.claude/skills/` | `Copy-Item -Recurse Team-Lead-Skill\tr\ekip-lideri $HOME\.claude\skills\` |
| Codex | `cp -r Team-Lead-Skill/tr/ekip-lideri ~/.codex/skills/` | `Copy-Item -Recurse Team-Lead-Skill\tr\ekip-lideri $HOME\.codex\skills\` |
| Gemini (Antigravity) | `cp -r Team-Lead-Skill/tr/ekip-lideri ~/.gemini/skills/` | `Copy-Item -Recurse Team-Lead-Skill\tr\ekip-lideri $HOME\.gemini\skills\` |

Ajanın skill'i kendiliğinden görmüyorsa klasörü istediğin yere koy ve oturumun başında şunu yaz: "`<yol>/ekip-lideri/SKILL.md` dosyasını oku ve ekip lideri olarak çalış."

Yalnız tek projede kullanmak için klasörü o projenin skill klasörüne (Claude Code'da `.claude/skills/`) kopyala.

## Kullanım

```
/ekip-lideri Türkiye'deki üç kargo firmasının iade süreçlerini karşılaştır, kaynaklı rapor yaz
```

```
/ekip-lideri Bu klasördeki toplantı notlarından müşteri teklifi hazırla
```

```
/ekip-lideri Sipariş modülüne iade akışı ekle
```

Ya da düz cümleyle: "ekip lideri olarak çalış", "işi ajanlara dağıt". Çifti sen de söyleyebilirsin: "Codex ve Gemini ile çalış".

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
- **Tarz.** Yazı için istediğin tonu, uzunluğu ve biçimi baştan söyle; lider bunu her ajanın görev metnine ekler. Kod için varsayılan "minimal, sade, okunabilir"; klasördeki `CLAUDE.md` / `AGENTS.md` farklı bir tarz söylüyorsa lider onu kullanır.
- **Maliyet.** Araştırma, plan ve yazı görevleri birer ajan, denetçi bir ajan daha. Kodlama görevi başına en kötü durumda 6 ajan çalışır (yazan, eleştirenler, düzeltenler). Toplam 10'u aşarsa lider onay ister. Küçük işte ekip kurmaz, sana sorar.

## Bilmen gerekenler

- **Verin dışarı çıkar.** Claude'a verilen iş Anthropic'e, Codex'e verilen OpenAI'ye, Gemini'ye verilen Google'a gider. Lider bir karşı tarafı ilk kez çağırmadan önce sorar; şirket ya da müşteri verisinde hangi servislerin onaylı olduğunu ayrıca sorar.
- **Çok ajan çok kota demektir.** Bu skill kaliteyi artırmak için tasarlandı, ucuz olmak için değil.
- **Dil.** Skill Türkçe yazıldı; lider seninle Türkçe konuşur. Ajanlara giden görev metinleri de Türkçedir.
- **Geri alınamaz işlemler.** Gönderme, yayınlama, silme, commit, push ve veritabanı değişikliği için lider her zaman onay ister.
- **Skill metninin örnekleri çoğunlukla yazılımdan.** `SKILL.md` başındaki "İş türleri" bölümü her iş türü için kabulün nasıl sınanacağını ve yazılım terimlerinin kod dışı karşılıklarını (kontrol komutu, test kilidi, diff) verir; lider kod dışı işte onları uygular. Makinece sınanamayan görevler raporda "makinece doğrulanmadı" diye görünür.
- **Küçük işte ekip kurulmaz.** Tek paragraflık bir yazı ya da tek dosyada birkaç satır için lider "bunu doğrudan yapayım mı" diye sorar.
- **Skill metni Claude lider örneğiyle yazıldı.** Başka bir lider aynı kuralları kendi araçlarına çevirerek uygular ("Lider ve taraflar" bölümü bunu anlatır). Workflow şablonu yalnız Claude Code'da ve Claude + Codex çiftiyle çalışır.

## Ne denendi, ne denenmedi

Bu depo tek bir macOS makinede geliştirildi:

| Parça | Durum |
|---|---|
| Claude Code lider, Codex karşı taraf, yazılım işleri (macOS) | Günlük kullanımda |
| Yalnız araştırma ya da yalnız yazı işinde tam bir çalışma | Bu skill ile denenmedi |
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

## Katkı

Bu proje MIT lisanslı açık kaynak bir projedir: kullan, değiştir, çatalla. PR ve issue açabilirsin; en çok işe yarayanlar yukarıda "denenmedi" yazan parçalarla ilgili olanlardır. Türkçe yazabilirsin. Ayrıntı: [CONTRIBUTING.md](../CONTRIBUTING.md).

## Lisans

MIT. Bkz. [LICENSE](../LICENSE).
