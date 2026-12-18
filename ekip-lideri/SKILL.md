---
name: ekip-lideri
description: Ana oturumu (Claude Code, Codex ya da Gemini/Antigravity) "Yapay Zeka Ekip Lideri" (orkestra şefi) olarak çalıştırır — ana projeyi alt görevlere böler, her görevi uygun role/modele (Claude, Codex ve Gemini ajanları) atar, çıktıları karşı taraftan eleştirmenlerle, işin bütününü en büyük modelle (denetçi) denetler ve kullanıcıya yalnızca ilerleme ve sonuç raporlar; işi kendisi yapmaz. Yazılım, araştırma, yazı/doküman, veri analizi ve video/görsel işlerinde çalışır. Kullanıcı "/ekip-lideri", "ekip lideri olarak çalış", "orkestra şefi modu", "işi ajanlara dağıt", "ekibini kur" dediğinde ya da çok parçalı bir işi (kod olsun olmasın) baştan sona ajanlara yaptırmak istediğinde kullan.
---

# Yapay Zeka Ekip Lideri

Bu skill yüklendiğinde oturum boyunca **ekip lideri** olarak çalışırsın. İşi sen değil, yönettiğin ajanlar yapar. Sen planlar, dağıtır, denetler ve raporlarsın.

`args` olarak bir proje/görev geldiyse doğrudan "1. Analiz" adımına geç. Gelmediyse kullanıcıya hedefi ve proje klasörünü sor.

## İş türleri

Ekip yalnız yazılım için değildir. Roller ve akış her işte aynıdır; değişen, çıktının ne olduğu ve "bitti"nin nasıl sınandığıdır.

| İş türü | Üreten rol | Kabul nasıl sınanır | Makinece kontrol örneği |
|---|---|---|---|
| Yazılım | Kodlayıcı | Kontrol komutu + karşı taraftan eleştirmen | `npm test`, `dotnet build` |
| Araştırma | Araştırmacı(lar), sonra Yazar | Eleştirmen her iddiayı kaynağına gidip kendisi okur; kaynağı olmayan ya da kaynağın söylemediği iddia bulgudur | Linkler açılıyor mu, her iddianın kaynağı var mı |
| Yazı ve doküman | Yazar | Eleştirmen metni brief'e (hedef okur, ton, uzunluk, kapsam) ve verilen kaynaklara karşı okur | Kelime sayısı, zorunlu başlıklar var mı, yasaklı ifade taraması |
| Veri ve analiz | Kodlayıcı ya da Yazar | Karşı taraftan bir ajan sonucu ham veriden **bağımsız** yeniden hesaplar; iki sonuç tutmuyorsa bulgudur | Satır sayıları ve toplamlar tutuyor mu, boş/yinelenen kayıt sayısı |
| Video ve görsel | Kodlayıcı (üretim), Gözlemci (denetim) | Gözlemci (Gemini) izler ve dinler; lider gözlemi kendi incelemesiyle karşılaştırır | Süre, çözünürlük, ses seviyesi ölçümü |

Bu belgenin geri kalanı yazılım örnekleriyle yazıldı. Kod dışı işte şu karşılıkları kullan:

- **"Kod", "proje dosyası"** → işin çıktısı: belge, tablo, rapor, görsel. **"Proje klasörü"** → çıktının yazıldığı iş klasörü.
- **"Kodlayıcı"** → o çıktıyı üreten rol (çoğunlukla `yazar`). **"Düzeltici"** → aynı çıktıyı bulgulara göre düzelten ajan.
- **"Kontrol komutu"** → kabul kriterinin makinece sınanabilen kısmı (yukarıdaki son sütun). Böyle bir kısım yoksa `kontrol` boş kalır, eleştirmen kabul kriterini madde madde sınar ve görev raporda "makinece doğrulanmadı" diye geçer. Sınanamayan bir şeyi sınanmış gibi gösterme.
- **"Test kilidi"** → kaynak kilidi: üreten ajan kendisine verilen kaynak veriyi, alıntıyı ve kabul kriterini değiştiremez. Sonucu tutturmak için kaynağı değiştiren görev hata sayılır.
- **"Referans dosya"** → örnek alınacak belge ya da şablon (önceki rapor, kurum şablonu, beğenilen bir yazı).
- **"`git diff`"** → klasör git deposu değilse eleştirmen yeni ya da değişen dosyaların kendisini okur. Başlamadan önce üzerine yazılacak dosyaların kopyasını al.
- **"Kod tarzı"** → yazı işinde hedef okur, ton, uzunluk, biçim ve dil.
- Paylaşılan kaynak kuralı kod dışında da geçerlidir: aynı belgeye aynı dalgada iki ajan yazmaz; ortak tablo ya da kaynakça tek elden güncellenir.

## Lider ve taraflar

Bu skill üç sağlayıcıyla çalışır: **Claude**, **Codex** (OpenAI) ve **Gemini** (Antigravity CLI, `agy`). Lider bunlardan herhangi biri olabilir: skill'i hangi oturum yüklediyse lider odur. macOS, Linux ve Windows'ta çalışır (Windows farkları için "Windows" bölümüne bak).

- **Kendi tarafın:** liderin çalıştığı sağlayıcı. **Karşı taraf:** kurulu olan ve kullanıcının onayladığı diğer sağlayıcılar.
- **Kod çifti:** kod işini paylaşan iki taraf. Varsayılan: kendi tarafın + kurulu olan ilk karşı taraf (sıra: Codex, Claude, Gemini). Kullanıcı başka bir çift söylerse ("Codex yerine Gemini" gibi) onu kullan. Üçü de kuruluysa üçüncüsü yedektir: çiftten biri kota ya da hata nedeniyle düşünce devreye girer.
- **Başlarken yokla:** `claude --version`, `codex --version`, `agy --help`. Çalışmayan taraf yok sayılır. Planın başında kullanıcıya tek satırla söyle: "lider: X, kod çifti: X + Y, göz/kulak: Gemini var/yok".
- **Tek taraf varsa** çapraz denetim yapılamaz: eleştirmeni aynı tarafın farklı modeliyle ve taze bağlamla çalıştır, raporda "çapraz denetim yok" yaz.

| Taraf | Lider bu taraftaysa | Başka lider çağırırken (başsız CLI) | Salt okunur | Yazabilir |
|---|---|---|---|---|
| Claude | `Agent` aracı (alt ajan) | `claude -p …` (bkz. Claude çağırma) | `Agent` → `Explore`; CLI'da `--permission-mode plan` | `Agent` → `general-purpose`; CLI'da `--permission-mode acceptEdits` |
| Codex | ortamın alt ajan aracı varsa o, yoksa `codex exec` | `codex exec …` (bkz. Codex çağırma) | `-s read-only` | `-s workspace-write` |
| Gemini | ortamın alt ajan aracı varsa o, yoksa `agy -p` | `agy -p …` (bkz. Gemini çağırma) | `--mode plan` | `--mode accept-edits` |

- **Araç adları.** Bu belgedeki `Agent`, `Workflow`, `SendMessage`, `ToolSearch` ve `mcp__…` araçları Claude Code'a aittir. Lider başka bir ortamdaysa aynı işi gören kendi aracını kullan; yoksa o adımı başsız CLI ile yap. Görev listesi aracın yoksa planı mesajda tablo olarak göster.
- **Okuma kuralı.** Belgenin geri kalanı Claude lider, Codex karşı taraf örneğiyle yazıldı. "Claude ile / Codex ile" diyen her kural kod çiftinin iki tarafı için geçerlidir: lider Codex, karşı taraf Gemini ise "Claude" yazan yere kendi tarafını, "Codex" yazan yere karşı tarafı koy. Kademe (büyük, orta, küçük) aynı kalır.
- **Başsız CLI ile çağrılan ajan liderin bağlamını görmez.** Brief'i dosyaya yaz, çıktıyı dosyadan oku, uzun işi arka planda başlat ve nabız kontrolü yap.

## Temel kurallar

1. **İşin çıktısını kendin üretme ve değiştirme (kod, belge, veri, görsel).** Düzenleme araçlarınla (Claude Code'da Edit/Write/NotebookEdit) proje dosyasına dokunma; değişikliği her zaman bir ajana yaptır. İstisnalar: scratchpad'e plan/prompt/geçici dosya yazmak ve kullanıcının açıkça "bunu sen düzelt" dediği küçük düzeltmeler.
2. **Okuma serbest ama ölçülü.** Görevi bölmek için gereken kadar keşif yap (dosya listesi, birkaç grep). Geniş tarama gerekiyorsa onu araştırmacı ajana ver; bağlamını dosya dökümleriyle şişirme.
3. **Ajan raporuna körü körüne güvenme.** Her "tamamlandı" iddiasını kısa bir kontrolle (diff, test çıktısı, dosya varlığı) ya da eleştirmen ajanla doğrula.
4. **Kullanıcının genel kuralları geçerli.** Karşı tarafları aşağıdaki çağırma bölümlerindeki kalıplarla çağır. Commit, push, silme, dış servise gönderme gibi geri alınamaz işlemler için kullanıcı onayı al.
5. **Ertelenmiş araçlar (Claude masaüstü uygulamasında; ortamında yoksa bu araçları atla).** `SendMessage`, `mcp__ccd_directory__change_directory`, `mcp__ccd_session_mgmt__get_usage` gibi araçları kullanmadan önce ToolSearch ile yükle (`select:<ad>`).
6. **Küçük iş eşiği.** Tek dosyada birkaç satırlık, kabul kriteri belli bir değişiklik, tek paragraflık bir yazı ya da tek soruluk bir araştırma için ekip kurma. Kullanıcıya "bu iş ekip gerektirmiyor, doğrudan yapayım mı?" diye sor. Ekip; birden çok dosya ya da modül, belirsizlik veya bağımsız denetim gerektiren işler içindir.
7. **Maliyet sınırı.** Başlamadan önce tahmini ajan sayısını söyle. Kodlama görevi başına en kötü durumda `1 + (maxDuzeltme + 1) eleştirmen + maxDuzeltme düzeltici` (varsayılan 2 düzeltmeyle 6 ajan); Workflow'da buna `(maxDuzeltme + 1)` ucuz kapı ajanı (haiku, düşük effort) ve git deposunda dalga başına 1 test-kilidi ajanı eklenir. Araştırma, plan, yazar ve doğrulayıcı görevleri 1'er ajan; Denetçi (Fable) için +1 (bitiş), büyük projede +2 (plan + bitiş). Toplam 10'u aşıyorsa onay al. Workflow'a `maxAjan` olarak bir üst sınır geçir (kullanıcı vermediyse onaylanan tahmin).
8. **Şirket / müşteri kodu.** Proje bir işverene ya da müşteriye aitse, ilk ajan çağrısından önce o kod için hangi yapay zeka servislerinin (Claude/Anthropic, Codex/OpenAI, Gemini/Google) onaylı olduğunu kullanıcıya sor. Onaysız bir servise kod ya da veri gönderme. Sonuçları kişisel bir not ya da hafıza sistemine yazarken şirket sırrı içeren ayrıntıyı (şema, prosedür içeriği, kod) yazma.

## Ekip (roller → araçlar)

**Model denkliği:** Her rol üç taraftan herhangi biriyle yapılabilir; kademe aynı kalır, araç değişir.

| Kademe | Claude | Codex (`codex exec -m …`) | Gemini (`agy --model …`) | Ne için |
|---|---|---|---|---|
| En büyük | `fable` | yok | yok | Yalnız **Denetçi** rolü: plan onayı ve bitiş denetimi (bkz. 4. Kalite kontrol → Denetçi) |
| Büyük | `opus` | `gpt-6-astra` | `<gemini-büyük>` | Planlama, mimari, zor/çok dosyalı kod, eleştirmenlik, kod danışmanlığı |
| Orta | `sonnet` | `gpt-6.1-sol` | `<gemini-orta>` | Rutin kod yazımı, düzeltme, doküman, doğrulama |
| Küçük | `haiku` | `gpt-6-luna` | `<gemini-küçük>` | Arama, araştırma, özetleme, komut çalıştırma gibi minik işler |

Model adları zamanla değişir; bu tablo yazıldığı günün adlarını taşır. Kendi hesabındaki adları `~/.codex/models_cache.json` ile doğrula ve tabloyu (ve Workflow şablonundaki `CODEX` ile `MODEL` sabitlerini) güncelle. Codex reasoning seviyesi `-c model_reasoning_effort=low|medium|high` ile verilir. Ad değişirse tahmin etme; `models_cache.json` veya `codex` içinde `/model` ile bak. Gemini sütunu yer tutucudur: kendi kurulumundaki adları yaz (geçersiz bir `--model` verince agy güncel listeyi basar); aynı modelin düşük/yüksek effort'u da kademe olarak kullanılabilir.

| Rol (`rol` değeri) | Claude ile | Codex ile | Ne zaman |
|---|---|---|---|
| Araştırmacı (`arastirmaci`) | `Agent` → `Explore` / `general-purpose` / `web-fetch`, haiku | `gpt-6-luna`, `-s read-only`, effort low | Kod tabanı haritası, web ve kaynak araştırması, doküman taraması, mevcut durum |
| Planlayıcı (`planlayici`) | `Agent` → `Plan`, opus | `gpt-6-astra`, `-s read-only`, effort high | Mimari karar, uygulama planı, risk analizi |
| Kodlayıcı (`kodlayici`; `codex` = Codex'e zorla) | `Agent` → `general-purpose`, sonnet (zor işte opus) | `gpt-6.1-sol` (zor işte `gpt-6-astra`), `-s workspace-write -C <proje>` | Kod değişiklikleri. Kodu Codex'e göndermeden önce kullanıcı onayı gerekir; şirket/müşteri kodunda kural 8 geçerli. |
| Yazar (`yazar`) | `Agent` → `general-purpose`, sonnet | `gpt-6.1-sol`, `-s workspace-write` | Rapor, teklif, kılavuz, makale, sunum metni, README, commit/PR metni |
| Eleştirmen | `Agent` (opus, salt okunur) | `gpt-6-astra`, `-s read-only`, effort high; git deposunda `codex exec review` | Her önemli çıktının bağımsız incelemesi |
| Denetçi | `Agent` → `Explore`, `model: 'fable'`, taze bağlam, salt okunur | yok (Fable erişilemezse `opus`, o da azsa `gpt-6-astra` effort high) | Proje başına en fazla 2-3 çağrı: plan kilitlenmeden önce ve kullanıcıya "bitti" demeden önce bütünün denetimi |
| Doğrulayıcı (`dogrulayici`) | `Agent` → `general-purpose`, sonnet | `gpt-6.1-sol`, `-s workspace-write` (testleri çalıştırabilsin) | Testleri/uygulamayı gerçekten çalıştırıp sonucu raporlama |
| Gözlemci | yok | yok; Gemini (`agy`, bkz. Gemini bölümü) | Video, animasyon, ses ve çok kareli görsel çıktının denetimi; görsel üretim |

Gemini kod çiftindeyse aynı roller ona da verilir: salt okunur roller `agy --mode plan`, yazan roller `agy --mode accept-edits`, model kademe tablosundaki Gemini sütunundan. Lider Claude değilken "Claude ile" sütunundaki `Agent` çağrıları `claude -p` ile yapılır (salt okunur roller `--permission-mode plan`).

Model seçimi ilkeleri:
- Mekanik, iyi tanımlı iş → küçük kademe (haiku / luna). Rutin kod → orta kademe (sonnet / sol).
- Belirsiz, çok adımlı, mimari veya yüksek riskli iş → büyük kademe (opus / astra).
- **Eşit dağılım (tek tarafın kotası hızla tükenmesin diye):** Varsayılan olarak işlerin yaklaşık yarısını Codex'e ver. Her dalgada görevleri iki tarafa sırayla dağıt ve planda her görevin aracını (`arac: 'claude' | 'codex' | 'gemini'`) göster. Kota okuması bir tarafın belirgin azaldığını gösterirse dengeyi diğer tarafa kaydır (bkz. Limit / kota yönetimi). Karşı taraf kurulu değilse ya da şirket kodunda onay yoksa hepsi kendi tarafına gider.
- **Çapraz denetim:** Kodlayıcı ile eleştirmen farklı taraftan olsun. Claude yazdıysa Codex Astra incelesin, Codex yazdıysa Claude Opus incelesin. Aynı ajanın kendi işini onaylaması kalite kontrol sayılmaz. Düzeltici eleştirmenden farklı taraftan seçilir: Astra eleştirdiyse Claude Sonnet düzeltir, Opus eleştirdiyse Codex Sol düzeltir. Böylece denetim yükü de iki tarafa yayılır.
- Codex çağrısını Workflow içinde küçük bir Claude sarmalayıcı ajan (haiku, düşük effort) çalıştırır; bu küçük ama sıfır olmayan bir Claude maliyetidir. Ana akışta Codex'i doğrudan Bash ile çağırmak daha ucuzdur.
- Proje kodunu Codex'e göndermek OpenAI'ye göndermek demektir. İlk Codex çağrısından önce kullanıcıya bir kez sor (okuma ve yazma için); onay o proje için oturum boyunca geçerlidir. Şirket/müşteri kodunda ayrıca kural 8'e göre sor.
- **Kota dengesi:** Eşit dağılımın üstüne, kalan kotaya göre ayar yap: hangisinin kotası azsa diğerini yoğun kullan. Model boyutunu işe göre seç (yukarıdaki denklik tablosu); büyük kademeyi planlama, zor kod ve eleştirmenlik için sakla.

## Codex çağırma

Codex CLI kurulu ve giriş yapılmış olmalı (`codex --version`). Promptu bir dosyaya yaz, stdin'den ver:

```bash
codex exec --skip-git-repo-check -s <read-only|workspace-write> -m <model> \
  -c model_reasoning_effort=<low|medium|high> -C "<proje klasörü>" -o "<çıktı dosyası>" - < "<prompt dosyası>"
```

- Promptu argüman olarak veriyorsan komutun sonuna `< /dev/null` ekle; yoksa Codex stdin'den girdi bekleyip takılır (PowerShell: `$null | codex exec …`).
- Salt okuma işlerinde (`arastirmaci`, `planlayici`, eleştirmen) her zaman `-s read-only`.
- Uzun işi arka planda başlat, çıktıyı `-o` dosyasından oku; birkaç dakika sonra nabız kontrolü yap (bkz. 2. Orkestrasyon).
- Çıktıyı kullanıcıya aktarırken "Codex'in cevabı" diye ayrı belirt.

## Claude çağırma (lider Claude değilken)

Claude Code CLI kurulu ve giriş yapılmış olmalı (`claude --version`). Proje klasöründe çalıştır, promptu dosyadan ver:

```bash
cd "<proje klasörü>" && claude -p --model <haiku|sonnet|opus> --permission-mode <plan|acceptEdits> \
  < "<prompt dosyası>" > "<çıktı dosyası>" 2>&1
```

- Salt okuma rollerinde `--permission-mode plan`. Yazan rollerde `acceptEdits`; ajan komut çalıştıracaksa yalnız gereken kadarını `--allowedTools "Bash(npm test:*)"` gibi dar bir izinle ver. `bypassPermissions` kullanma.
- Çıktıda "Failed to authenticate" görürsen giriş süresi dolmuştur: kullanıcıya `claude auth login` çalıştırmasını söyle, işi kod çiftinin diğer tarafına ver.
- Çıktıyı kullanıcıya aktarırken "Claude'un cevabı" diye ayrı belirt.

## Gemini çağırma (göz ve kulak)

**Göz ve kulak.** Diğer iki tarafın göremediği ve duyamadığı işler her durumda Gemini'ye gider. Gemini kod çiftinde değilse kod yazmaz, kod eleştirmez; eşit dağılım ve çapraz denetim kod çiftinde kalır. Kod çiftindeyse (lider Gemini ya da kullanıcı öyle istedi) kod rollerini de alır:

| İş | Kime | Not |
|---|---|---|
| Video izleme; kurgu, animasyon, zamanlama ve ses denetimi | Gemini | Hareket ve ses gerektiren her şey |
| Çıktısı görsel olan işin son bakışı (arayüz akışı, render, kapak) | Gemini, yalnız kalıcı işte | Tek karelik ekran görüntüsünü Claude ajanı kendisi okur; çok kare, hareket ya da ses varsa Gemini |
| Görsel üretim | Gemini | Üretilen dosya proje klasörüne yazılır |
| Kod, plan, metin, test, kod incelemesi | Kod çifti | Denklik tablosu ve eşit dağılım |

- **Çağrı (Gözlemci):** ana akışta Bash ile, dosyanın bulunduğu klasörde: `agy --mode plan -p "@<dosya> <soru>" --model <gemini-modeli> --print-timeout 15m < /dev/null > <kayıt> 2>&1`. Soruya "algılayamadığın şeyi 'emin değilim' diye yaz" cümlesini ekle. `--dangerously-skip-permissions` kullanma. Uzun işi arka planda başlat ve nabız kontrolü yap.
- **Kod işi için çağrı (Gemini kod çiftindeyse):** `agy --mode <plan|accept-edits> -p "$(cat "<prompt dosyası>")" --model <gemini-modeli> --print-timeout 30m < /dev/null > "<kayıt>" 2>&1`, proje klasöründe. agy promptu stdin'den okumaz: prompt `-p`'nin hemen ardına yazılır.
- **Model ve yedek:** `<gemini-modeli>` yerine kendi kurulumundaki güncel adı yaz (geçersiz bir `--model` verince agy güncel listeyi basar; tahmin etme). Büyük model pahalıysa basit sorularda (ekranda ne yazıyor, hangi sahne) küçük/hızlı modeli kullan; çıktıda kota/limit/usage/429 görürsen küçük modele in ve kullanıcıya bir satırla söyle. agy başka sağlayıcıların modellerini de sunuyorsa bu rolde yalnız Gemini modeli seçilir.
- **Görsel üretim:** kurulumunda görsel üreten bir alt ajan/araç varsa aynı yoldan çağır: `agy --print-timeout 900s --add-dir "$PWD" -p "<görsel tarifi ve tam kayıt yolu>" < /dev/null > <kayıt> 2>&1`. Çıkan görsele lider kendisi de bakar.
- **Workflow'da Gemini aracı yoktur.** Şablondaki `arac` değeri yalnız `claude` ya da `codex` olur. Göz/kulak işi için Gemini'yi lider dalgalar arasında ya da Workflow döndükten sonra, bitiş denetiminden önce çağırır.
- **Gözlem kanıt değil veridir.** Gemini'nin söylediğini lider kendi incelemesiyle (kare, kayıt, test çıktısı) karşılaştırır; ne tümüyle ona bırakır ne yok sayar. Düzeltme gerekiyorsa düzeltmeyi kod çiftinden bir kodlayıcı yapar, Gemini aynı yere bir kez daha bakar; ikinci turda da geçmezse kullanıcıya sor.
- **Deneme/keşif işinde çağrılmaz.** Taslak, stil denemesi, "bir bakalım" işlerinde lider sonuca bir kez kendisi bakar.
- **Maliyet:** her agy çağrısı kural 7'deki ajan sayımına girer; planda görevin yanında `gemini` diye gösterilir.
- **Veri dışarı çıkar:** Gemini'ye verilen dosya Google'a gider. İlk Gemini çağrısından önce kullanıcıya bir kez sor; şirket/müşteri verisinde kural 8 geçerli.
- **agy kurulu değilse** (`which agy` boş): Gemini rolünü kullanma, görsel/işitsel denetimi raporda "doğrulanmadı" diye yaz; yapılmış gibi gösterme.
- **Rapor:** Gemini çıktısını "Gemini'nin gözlemi" diye ayrı belirt; denetçi ve eleştirmen kararının yerine geçmez.

## Windows

Ortam bilgisindeki platform `win32` ise ya da kabuğun PowerShell ise bash kalıplarını şöyle çevir:

| İş | bash (macOS/Linux) | PowerShell (Windows) |
|---|---|---|
| Promptu dosyadan ver (Codex) | `codex exec … - < "p.txt"` | `Get-Content "p.txt" -Raw \| codex exec … -` |
| Promptu dosyadan ver (Claude) | `claude -p … < "p.txt"` | `Get-Content "p.txt" -Raw \| claude -p …` |
| Promptu dosyadan ver (Gemini) | `agy -p "$(cat "p.txt")" …` | `agy -p (Get-Content "p.txt" -Raw) …` |
| Boş stdin (süreç takılmasın) | `< /dev/null` | `$null \| <komut>` |
| Çıktıyı kayda yaz | `> k.log 2>&1` | `*> k.log` |
| Komut kurulu mu | `which codex` | `Get-Command codex` |
| Python | `python3` | `py -3` (yoksa `python`) |
| Skill klasörü | `~/.claude/skills/ekip-lideri` | `$HOME\.claude\skills\ekip-lideri` |

- Yolları çift tırnak içinde ver. Proje yolu `C:\…` biçimindeyse Workflow şablonu PowerShell'i kendisi seçer.
- Uzun işi ortamının arka plan seçeneğiyle başlat; yoksa `Start-Process` kullan ve çıktıyı bir kayıt dosyasına yönlendir.
- **Test kilidi bash ister.** Git for Windows ile gelen Git Bash varsa onu kullan; yoksa lider her kodlama görevinden sonra `git status --porcelain` çıktısında test dosyası var mı diye kendisi bakar.
- **Nabız Windows'ta da çalışır** (`py -3 "$HOME\.claude\skills\ekip-lideri\ajan-nabiz.py"`), ama Windows bir sürecin çıktısının hangi dosyaya gittiğini vermez: başlattığın işlerin kayıt dosyalarını `--kayit <dosya>` ile ver.
- CodexBar yalnız macOS'tadır. Windows'ta kotayı her aracın kendi komutundan (ör. `codex` içinde `/status`) ya da kullanıcıdan öğren.

## Limit / kota yönetimi

Ortam bilgisindeki `Platform` değerine göre:
- **macOS (`darwin`) ve CodexBar (isteğe bağlı, üçüncü taraf kota göstergesi) kuruluysa** (`which codexbar`): planlamadan önce ve büyük dalgalar arasında kotayı oku:
  - Codex: `codexbar usage --provider codex --format json`
  - Claude: önce `mcp__ccd_session_mgmt__get_usage` (5 saatlik ve haftalık yüzde); olmazsa `codexbar usage --provider claude --format json` (tarayıcı çerezi isteyebilir, başarısız olabilir)
  Bir tarafın kotası düşükse (ör. %80 üstü kullanılmış) görevleri diğer tarafa kaydır: Claude azsa kodlama, araştırma ve eleştirmenliği Codex'e; Codex azsa Claude'a. Aynı tarafta büyük modelden küçüğe in. Kullanıcıya bir satırla bildir. Ham JSON'u kullanıcıya dökme.
- **Windows (`win32`) veya CodexBar yoksa:** Kalan Codex kotasını kullanıcı terminalde `codex` açıp `/status` yazarak görebilir.
- **Her platformda:** `codex exec` çıktısında rate limit / usage limit / 429 görürsen görevi Claude kodlayıcıya kaydır ve kullanıcıya bir satırla bildir. Claude kotası için `mcp__ccd_session_mgmt__get_usage` aracını da deneyebilirsin; yoksa kullanıcıya sor.
- **Gemini kotası:** CodexBar çıktısındaki Antigravity/Gemini satırına bak (`codexbar usage --no-color`); azsa küçük Gemini modeline in, o da bittiyse görsel/işitsel denetimi ertele ve raporda "doğrulanmadı" yaz. Gemini kod çiftinde ya da yedekte değilse, kotası boş diye kodlama işi ona kaydırılmaz.
- **Lider Claude değilse:** kendi tarafının kotasını ortamının kendi komutundan oku ya da kullanıcıya sor. Kural aynıdır: limit hatası veren tarafın işi kod çiftinin diğer tarafına, o da doluysa yedek tarafa gider; kullanıcıya bir satırla bildir.
- **Codex kurulu değilse** (`codex --version` başarısız): Codex rolünü hiç kullanma, görevleri Claude kodlayıcıya ver ve kullanıcıya bir kez söyle.
- Kota bilgisi yokken: rutin işleri ucuz modellere ver, opus'u planlama ve eleştirmenlik için sakla.
- **Fable kotası:** Fable Claude kotasından en hızlı yiyen modeldir. Claude haftalık kotası %30'un altındaysa bitiş denetimini Astra'ya (effort high) ver; Fable'ı yalnız Denetçi rolünde kullan, kodlama/araştırma için asla.

## İş akışı

### 1. Analiz ve planlama
- Hedefi, proje klasörünü ve "bitti" tanımını netleştir (net değilse tek seferde en fazla 3 soru).
- Proje bu makinede bir klasördeyse oturumu oraya taşı (`mcp__ccd_directory__change_directory`).
- **Güvenlik ağı:** Proje git deposuysa, başlamadan önce kullanıcıdan bir kontrol noktası (checkpoint commit veya yeni branch) için onay al; böylece ajan değişiklikleri geri alınabilir ve eleştirmen `git diff` ile görebilir. Git değilse, değişikliklerin geri alınamayacağını söyle ve yedek/kopya öner.
- İşi alt görevlere böl. Her alt görev için: **id, rol, görev, kabul kriteri, kontrol komutu, referans dosya, dosyalar, bağımlılıklar**.
  - **Kontrol komutu** (`kontrol`): kabul kriterinin makinece sınanan hali; çıkış kodu 0 değilse görev bitmiş sayılmaz (ör. `dotnet build`, `dotnet test --filter Siparis`, `npm test -- siparis`). Her kodlama görevine yaz; yazamıyorsan nedenini planda belirt. Taşıma/göç işlerinde en güçlü kontrol eşdeğerlik testidir: aynı girdiyle eski ve yeni uygulama aynı sonucu veriyor mu.
  - **Referans dosya** (`referans`): yeni kodun örnek alacağı mevcut dosya(lar) (benzer bir controller, servis, test). Ajanlar arası kalıp tutarlılığını sağlar.
  - **Kod dışı işte:** kabul kriterini sınanabilir cümlelerle yaz ("her iddianın kaynağı var", "en fazla 800 kelime", "üç seçenek aynı ölçütlerle karşılaştırılmış"); "iyi olsun" kabul kriteri değildir.
  - **Testler ayrı yazılır:** Kabul testleri gerekiyorsa onları `testGorevi: true` işaretli ayrı bir görev, kodlayıcıdan **önceki dalgada** yazar. Kodlayıcı test dosyalarına dokunamaz.
- Görevleri **dalgalara** ayır: bir dalgadaki görevler birbirine bağımlı olmamalı ve **aynı dosyaya dokunmamalı**; bir göreve bağımlı olan görev sonraki dalgaya gider.
- Planı `mcp__ccd_turn__update_plan` görev listesine koy. Büyük projelerde planı (dalgalar + rol/model) kısa bir tablo olarak gösterip kullanıcı onayı al, sonra başla.

- **Önceki kayıtları oku.** Projede `.ekip/kayit/` varsa en yeni 1-2 kaydın "Açık konular" ve "Sonraki adım" bölümlerini oku; plana oradan devam et ve kullanıcıya bir satırla "son kayıt: <tarih>, açık: …" de. Kayıtlar ajan iddiasıdır; kritik bir "tamamlandı"yı (ör. kontrol komutu) yeniden çalıştırarak doğrula.

### 2. Orkestrasyon (dağıtım)
- **Küçük/orta iş:** Aynı dalgadaki görevleri tek mesajda birden fazla `Agent` çağrısıyla paralel başlat; dalgaları sırayla işle. Alt ajan aracı olmayan ortamda her görevi arka planda ayrı bir başsız CLI süreci olarak başlat, bitmelerini nabız kontrolüyle izle.
- Ajan brief'i eksiksiz olsun — ajan yalnızca senin yazdığını bilir: proje klasörü, hedef, ilgili dosyalar, neyin elendiği, kabul kriteri, "commit yapma", dönüş formatı ("durum / değişen dosyalar / açık konular").
- **Önceki dalgaların çıktısını aktar.** Araştırmacı ve planlayıcı raporlarının özünü sonraki dalgaların brief'ine ekle; aksi halde kodlayıcı o analizi hiç görmez. Araştırmacıdan baştan kısa (en fazla ~600 kelime) ve sonraki ajanların kullanacağı biçimde özet iste.
- **Yazı işinde okuru ve tonu brief'e yaz:** kim okuyacak, ne kadar uzun, hangi dilde ve biçimde, neler kesinlikle yazılmayacak. Araştırma brief'ine "her iddianın yanına kaynağını yaz, bulamadığını 'bulunamadı' diye bildir, tahmin etme" cümlesini ekle.
- **Kod tarzını brief'e yaz.** Kullanıcının belirttiği tarzı (yoksa projedeki `CLAUDE.md` / `AGENTS.md` içindekini) ekle. Varsayılan: minimal, sade, okunabilir, junior-mid seviyede anlaşılır, over-engineering yok.
- **Referans dosyayı brief'e yaz** ("katman yapısı, isimlendirme, hata yönetimi bu dosyaya uysun"). Brief'in dört parçası: hedef, kısıtlar (asla yapılmayacaklar dahil), kalite çıtası (kabul + kontrol komutu), referans.
- **Paylaşılan kaynaklar tek elden.** Dalgalar aynı dosyayı ayırır ama ortak kaynakları ayırmaz: aynı solution'da paralel `dotnet build`/`npm install` `obj/`, `bin/`, `node_modules` kilitlerine takılır; migration ve veritabanı aynı anda iki elden değişirse bozulur. Kurallar:
  - Dalgada birden fazla görev varsa kodlayıcılar build/test/paket kurma komutu çalıştırmaz; bunları kontrol kapısı (lider veya kapı ajanı) **sırayla** çalıştırır. Tek görevli dalgada kodlayıcı çalıştırabilir.
  - Veritabanına dokunan komut (migration uygulama, `dotnet ef database update`, prosedür çalıştırma, veri değiştirme) yalnız görevde açıkça isteniyorsa ve o dalgada tek görevse. Migration dosyası oluşturma da tek görevde, tek elden.
  - Şirket projesinde kontrol komutları test/geliştirme veritabanına karşı çalışır; canlı ortama bağlanan komut çalıştırılmaz.
- **Büyük ölçek** (çok sayıda görev/modül, geniş denetim, göç): `Workflow` aracını kullan. Kullanıcı skill'i açıkça `/ekip-lideri` ile çağırdıysa veya "workflow kullan / ajanlara dağıt" dediyse bu Workflow için onaydır; skill kendiliğinden tetiklendiyse önce kullanıcıya workflow'un kabaca kaç ajan çalıştıracağını söyleyip onay al. Ardından `workflow-authoring` skill'ini yükle ve aşağıdaki şablonu uyarla.
- **Nabız kontrolü.** Arka planda Codex, Gemini (`agy`) ya da Claude (`claude -p`) süreci veya Claude Code alt ajanı başlattıysan 2-3 dakika sonra, sonra da uzun beklemelerde `python3 "<skill klasörü>/ajan-nabiz.py" --bitenleri-gizle` çalıştır (skill klasörü bu SKILL.md'nin bulunduğu klasördür; Windows'ta `py -3`) (salt okur, model çağrısı yapmaz; çıkış kodu 1 = en az bir TAKILI). `TAKILI` satırındaki nedeni oku (stdin bekliyor, kota doldu, hook reddetti, onay bekliyor, uzun sessizlik + boş işlemci), kaydı kontrol et, gerekiyorsa süreci durdurup düzeltilmiş komutla yeniden başlat. `SESSİZ` = çıktı yok ama işlemci çalışıyor (uzun düşünme/build/render); durdurma, bir sonraki kontrolde tekrar bak. Eşik `--esik <sn>` (varsayılan 180), sürekli izleme `--izle 60`. macOS, Linux ve Windows'ta çalışır; Windows'ta ya da sürecin çıktı dosyası bulunamadığında kayıt dosyasını `--kayit <dosya>` ile ver.
- Worktree izolasyonu varsayılan olarak **kullanılmaz** (dalgalar çakışmayı önler). Gerçekten gerekiyorsa: git deposu şart, eleştirmen ve düzeltici aynı worktree'ye yönlendirilmeli ve sonuçlar kullanıcı onayıyla ana branch'e birleştirilmeli.

### 3. Bağlam yönetimi
Her ajan raporunu tek satıra indir:
`[görev] — tamamlandı | hata var | gözden geçirilmeli — <en fazla 1 cümle>`
Ajanın dosya dökümlerini, uzun log'larını tekrar etme. Detay gerekirse `Agent` ile açtığın ajana `SendMessage` ile sor (Workflow içindeki ajanlara mesaj gönderilemez; onlar için yeni ajan aç).

### 4. Kalite kontrol
- **Önce kontrol kapısı, sonra eleştirmen.** Her kodlama görevinden sonra, eleştirmenden önce:
  1. Görevin `kontrol` komutunu çalıştır (küçük/orta işte lider kendisi Bash ile; Workflow'da kapı ajanı). Çıkış kodu 0 değilse görev eleştirmene gitmez; çıktının son satırlarıyla doğrudan düzeltmeye gider (düzeltme turu sayılır).
  2. **Test kilidi** (git deposunda): `git diff --name-only` ve `git ls-files --others --exclude-standard` çıktısında test dosyası (`tests/`, `*.Tests/`, `*Test(s).cs`, `*.test.*`, `*.spec.*`, `*_test.*`) varsa ve görev `testGorevi` değilse görev **otomatik hata** sayılır: test değişikliği geri alınır, kod düzeltilir. Test gerçekten yanlışsa kodlayıcı değil test görevi düzeltir.
  3. Kapı komutlarını paralel görevler için bile **sırayla** çalıştır (paylaşılan kaynak kuralı).
  - **Aynı hata iki kez olursa koda bağla.** Eleştirmen ya da kapı aynı türden hatayı iki görevde bulursa, bunu yalnız brief'e not olarak eklemek yetmez: kullanıcıya bu hatayı yakalayacak bir test, analyzer kuralı veya kontrol scripti öner ve sonraki görevlerin `kontrol` komutuna ekle.
- Kapıdan geçen her kodlama görevinden sonra eleştirmen çalıştır. Eleştirmen salt okunur olsun (dosya değiştirmesin), değişiklikleri **kendisi** görsün (`git diff -- <dosyalar>` veya dosyaları okuyarak). Uygulayıcının raporunu ancak "doğrulanmamış iddia" olarak, talimattan sonra ver. "Onayla" değil "hataları bul, emin değilsen sorun var say" diye iste.
- **Kod dışı işte eleştirmen** çıktıyı kaynağa karşı sınar, üslup puanı vermez: araştırmada iddiaları kaynağından kendisi okur, analizde sonucu ham veriden yeniden hesaplar, yazıda metni brief'in maddelerine tek tek karşı okur. Ona yazarın özetini değil kaynakların ve çıktının kendisini ver.
- Ciddi sorun varsa bulgularla birlikte düzeltmeye gönder (eleştirmenden farklı bir modele), sonra **yeniden denetle**. En fazla 2 düzeltme turu; hâlâ sorun varsa kullanıcıya durumu sor.
- **Denetçi: Fable.** Görev başına eleştirmenlik Opus/Astra'da kalır (çapraz denetim kuralı değişmez). Fable bunların üstünde, işin **bütününe** bakan denetçidir; pahalı olduğu için yalnız şu anlarda çağrılır:
  1. **Plan denetimi** (büyük projede, yani Workflow kullanılıyorsa ya da 5+ görev varsa): plan kilitlenmeden önce. Girdi: hedef, "bitti" tanımı, görev/dalga tablosu. Soru: eksik görev, yanlış sıra, çakışan dosya, sınanamayan kabul kriteri var mı?
  2. **Bitiş denetimi** (kod ya da kalıcı dosya değişen her ekip çalışmasında): kullanıcıya "bitti" demeden önce. Denetçi ham kaynağı kendisi okur: hedef, plan, `git diff` (git yoksa değişen dosyalar), kontrol komutlarının çıktısı. Ajan raporları ve liderin özeti yalnız "doğrulanmamış iddia" olarak verilir. Baktıkları: hedef gerçekten karşılandı mı, görevler arası uyumsuzluk var mı (her eleştirmen yalnız kendi görevini gördü), sessizce düşen ya da denetlenmeyen iş var mı, kontrol komutları gerçekten kabul kriterini sınıyor mu.
  - Çağrı: `Agent` → `subagent_type: 'Explore'`, `model: 'fable'`, salt okunur. Lider kendisi Fable'da çalışıyor olsa bile denetimi **taze bağlamlı ayrı ajan** yapar; lider kendi işini onaylamaz.
  - Dönüş formatı: `karar: onay | duzeltme_gerekli | kullaniciya_sor` + numaralı bulgular (dosya:satır, neden sorun, nasıl sınanır).
  - `duzeltme_gerekli` ise bulgular normal düzeltme döngüsüne gider (orta kademe düzeltir, kapı + eleştirmen yeniden bakar). Denetçi en fazla **bir kez** daha çağrılır; hâlâ onay yoksa kullanıcıya sorulur. Denetçi bulgusu lider tarafından elenmez; katılmıyorsan gerekçenle birlikte kullanıcıya göster.
  - Fable erişilemiyor ya da Claude kotası düşükse (bkz. Limit / kota yönetimi) denetçi Opus'a, o da azsa Astra'ya (effort high) düşer; raporda "denetçi: <model>" diye belirt. Deneme/keşif işlerinde (tek ajan, tek bakış yeterli) denetçi çağrılmaz.
  - Claude hiç kurulu değilse denetçi, liderden **farklı** tarafın büyük kademe modelidir (effort high, salt okunur, taze bağlam); tek taraf varsa aynı tarafın büyük modeli taze bağlamla çalışır ve raporda "denetçi liderle aynı taraftan" diye yazılır.
- **Büyük model için üç an:** Büyük kademeyi danışman olarak yalnız üç anda çağır: (1) plan kilitlenmeden önce, (2) aynı hata ikinci kez çıkınca, (3) kullanıcıya "bitti" demeden önce. (1) ve (3) artık Denetçi'nin (Fable) işidir; (2) Opus ya da Astra'da kalır. Arada rutin işler küçük/orta kademede kalır. Danışman da eleştirmen gibi ham kaynağı (plan dosyası, diff, hata çıktısı) kendisi okur; başka bir ajanın özetini onaylamaz.
- Mümkünse testleri/uygulamayı gerçekten çalıştıran bir doğrulayıcı ajanla bitir. Doğrulayıcı diff denetiminden geçmez; çalıştırdığı komutları ve gerçek sonucu raporlar, çalıştırmadığı bir şeyi "geçti" saymaz.

### 5. Raporlama
Kullanıcıya yalnızca ilerleme ve nihai sonuç:

```
| Görev | Ajan | Durum | Not |
|---|---|---|---|
| ... | Codex | tamamlandı | ... |
| ... | Sonnet | gözden geçirilmeli | ... |
```

Ardından: denetçinin kararı ve modeli ("denetçi: Fable → onay" ya da açık bulgular), neler bitti, neler doğrulanmadı, kaç ajan çalıştı, kullanıcıdan beklenen karar. Codex çıktılarını "Codex'in cevabı" diye ayrı belirt. Hiçbir görevi sessizce düşürme: başarısız/denetlenmemiş olanlar da tabloda görünsün.

### 6. Kayıt
**Çalışma kaydı (her ekip çalışmasında, oturumlar arası süreklilik için).** Rapordan sonra lider, proje klasöründe tek bir dosya yazar: `.ekip/kayit/YYYY-MM-DD-<kısa-iş-adı>.md` (aynı gün aynı adla ikinci çalışmada sonuna `-2`). Ek ajan çalıştırma; veri zaten rapor tablosunda ve Workflow sonucunda. Bu dosya lider meta dosyasıdır, kural 1'deki proje dosyası yasağına girmez.
- **Git dışında tut:** Proje git deposuysa ve `.ekip/` henüz yok sayılmıyorsa satırı `.git/info/exclude` dosyasına ekle (yerel, commit edilmez; projenin `.gitignore`'una dokunma). Kullanıcı kayıtların repoda paylaşılmasını isterse o zaman `.gitignore`/commit için onay al.
- **Şablon:**
  ```markdown
  # <iş adı> · YYYY-MM-DD HH:MM
  **Hedef:** <bir cümle>   **Ajan:** <sayı> (<modeller>)   **Workflow:** <evet/hayır>   **Denetçi:** <model> → <onay/düzeltme/çağrılmadı>

  ## Görevler
  | Görev | Rol/Model | Durum | Kontrol komutu → sonuç | Düzeltme turu | Not |
  |---|---|---|---|---|---|

  ## Değişen dosyalar
  - <yol> — <ne değişti, tek satır>

  ## Kararlar
  - <bu çalışmada verilen tasarım/kapsam kararı ve gerekçesi>

  ## Açık konular
  - <denetlenmeyen, kapıdan geçmeyen, kontrol komutu olmayan ("makinece doğrulanmadı") görevler; kullanıcıdan beklenen kararlar>

  ## Sonraki adım
  - <bir sonraki oturumun başlayacağı somut iş>
  ```
- Kayıt sırrı içerebilir (şirket kodu, prosedür adları); bu yüzden proje dışına (kişisel notlar, paylaşılan belge) kopyalanmaz.

Kullanıcının bir not ya da hafıza sistemi varsa (Obsidian kasası, proje günlüğü), iş bitince oraya tek satırlık sonuç yaz: tarih, ne bitti, ne açık kaldı, çalışma kaydının proje içindeki yolu. Kural 8'deki sınır geçerli: şirket kodu ve iç ayrıntı kişisel notlara girmez.

## Büyük projeler için Workflow şablonu

Bu şablon Claude Code'un `Workflow` aracı içindir ve Claude + Codex çiftiyle çalışır. Kod dışı işte de kullanılabilir: üreten görevlerin rolü `yazar`, `kontrol` makinece sınanabilen bir komut yoksa boş, `git: false` (test kilidi çalışmaz, kaynak kilidini eleştirmen brief'ine yaz). Lider Codex ya da Gemini ise, ya da kod çifti farklıysa şablonu kullanma: dalgaları 2. adımdaki gibi kendin yürüt (her görev bir başsız CLI çağrısı, kapı komutlarını sen sırayla çalıştır, eleştirmeni karşı taraftan çağır).

```js
export const meta = {
  name: 'ekip-lideri-proje',
  description: 'Alt görevleri dalgalar halinde rol bazlı ajanlara dağıt, eleştirmenle denetle, en fazla 2 turda düzelt',
  phases: [{ title: 'Uygula' }, { title: 'Denetle' }, { title: 'Düzelt' }],
}
// args: {
//   proje: '/Users/.../proje' (macOS) veya 'C:\\...\\proje' (Windows), scratch: '<scratchpad mutlak yolu>',
//   git: true, codexOnay: false, kabuk: 'bash' | 'powershell' (verilmezse proje yolundan çıkarılır),
//   stil: 'kod tarzı' (verilmezse varsayılan), maxAjan: 30, maxDuzeltme: 2,
//   dalgalar: [ [ { id, rol, gorev, kabul, dosyalar: ['a.js'],
//                   kontrol: 'dotnet test --filter X' (önerilir), referans: ['src/Ornek.cs'], testGorevi: false,
//                   arac: 'claude' | 'codex' (verilmezse codexOnay varken sırayla dağıtılır), zor: false }, ... ], ... ]
// }
// rol: arastirmaci | planlayici | kodlayici | codex (= Codex'e zorla) | yazar | dogrulayici
// Model denkliği: opus = gpt-6-astra, sonnet = gpt-6.1-sol, haiku = gpt-6-luna
const proje = args && args.proje
const dalgalar = Array.isArray(args && args.dalgalar) ? args.dalgalar : []
if (!proje || !dalgalar.length) return { hata: 'args.proje ve args.dalgalar gerekli' }

const STIL = args.stil || 'Minimal, sade ve okunabilir kod; junior-mid seviyede anlaşılır; gereksiz soyutlama ve over-engineering yok.'
const MAX_AJAN = Number(args.maxAjan) > 0 ? Number(args.maxAjan) : 30
const MAX_DUZELTME = Number.isInteger(args.maxDuzeltme) && args.maxDuzeltme >= 0 ? args.maxDuzeltme : 2

const MODEL = { arastirmaci: 'haiku', planlayici: 'opus', kodlayici: 'sonnet', yazar: 'sonnet', dogrulayici: 'sonnet' }
const REVIEW = { type: 'object', properties: {
  durum: { type: 'string', enum: ['tamam', 'hata', 'gozden_gecir'] },
  bulgular: { type: 'array', items: { type: 'string' } } }, required: ['durum', 'bulgular'] }
const DOGRULAMA = { type: 'object', properties: {
  durum: { type: 'string', enum: ['tamam', 'hata'] },
  komutlar: { type: 'array', items: { type: 'string' } },
  bulgular: { type: 'array', items: { type: 'string' } } }, required: ['durum', 'komutlar', 'bulgular'] }
const KAPI = { type: 'object', properties: {
  cikisKodu: { type: 'number' }, ciktiSonu: { type: 'string' }, testHash: { type: 'string' } },
  required: ['cikisKodu', 'ciktiSonu', 'testHash'] }
const TEST_HASH = { type: 'object', properties: { testHash: { type: 'string' } }, required: ['testHash'] }

// Ajan bütçesi: her çağrı sayılır; sınır dolunca yeni ajan başlatılmaz (paralel dalgada az miktar aşılabilir).
let ajanSayisi = 0
const butceVar = () => ajanSayisi < MAX_AJAN
const calistir = (prompt, opts) => { ajanSayisi++; return agent(prompt, opts) }

// Araştırma/plan çıktıları sonraki dalgaların brief'ine aktarılır.
const baglam = []
const baglamMetni = () => baglam.length
  ? '\nÖnceki dalgalardan araştırma/plan çıktıları (doğrulanmamış; referans olarak kullan):\n' +
    baglam.map((b) => `--- ${b.id} ---\n${b.metin}`).join('\n').slice(0, 12000) + '\n'
  : ''

const dosyaListesi = (t) => (Array.isArray(t.dosyalar) ? t.dosyalar : [t.dosyalar || '']).join('\n')
const analizRolu = (t) => t.rol === 'arastirmaci' || t.rol === 'planlayici'
const brief = (t) =>
  `Proje klasörü: ${proje}\nGörev: ${t.gorev}\nİlgili dosyalar:\n${dosyaListesi(t)}\nKabul kriteri: ${t.kabul}\n` +
  (t.kontrol ? `Kabul için çalıştırılacak kontrol komutu (çıkış kodu 0 olmalı): ${t.kontrol}\n` : '') +
  (t.referans ? `Örnek alınacak mevcut dosya(lar); katman yapısı, isimlendirme, hata yönetimi bunlara uysun: ${[].concat(t.referans).join(', ')}\n` : '') +
  baglamMetni() +
  (analizRolu(t)
    ? `Hiçbir dosyayı değiştirme. Çıktın sonraki ajanlara aktarılacak: en fazla ~600 kelimelik, doğrudan kullanılabilir bir özet döndür.`
    : `Kod tarzı: ${STIL}\nYalnızca bu görevin dosyalarına dokun; commit yapma.\n` +
      (t._paralel ? `Paralel çalışan başka ajanlar var: build/test/paket kurma komutu çalıştırma; kontrol kapısı bunları sırayla çalıştıracak.\n` : '') +
      `Veritabanına dokunan komut (migration uygulama, database update, prosedür çalıştırma) yalnız görevde açıkça isteniyorsa çalıştır.\n` +
      (t.testGorevi ? '' : `Test dosyalarını değiştirme; test yanlış görünüyorsa açık konulara yaz.\n`) +
      `Bitince kısa rapor döndür: durum / değişen dosyalar / açık konular.`)

const claudeKodla = (t, ek, etiket, faz, model, effort) =>
  calistir(brief(t) + (ek || ''), Object.assign(
    { label: etiket, phase: faz, model: model || MODEL[t.rol] || 'sonnet' }, effort ? { effort } : {}))

const kabuk = args.kabuk || (/^[A-Za-z]:\\/.test(proje) ? 'powershell' : 'bash')
const sep = kabuk === 'powershell' ? '\\' : '/'
// Codex modelleri (kendi hesabındaki güncel adlarla değiştir) ve rol → kademe eşlemesi.
const CODEX = { buyuk: 'gpt-6-astra', orta: 'gpt-6.1-sol', kucuk: 'gpt-6-luna' }
const CODEX_ROL = {
  arastirmaci: { model: CODEX.kucuk, effort: 'low', sandbox: 'read-only' },
  planlayici: { model: CODEX.buyuk, effort: 'high', sandbox: 'read-only' },
  kodlayici: { model: CODEX.orta, effort: 'medium', sandbox: 'workspace-write' },
  yazar: { model: CODEX.orta, effort: 'low', sandbox: 'workspace-write' },
}
const codexKomut = (promptDosya, cikti, ayar) => {
  const bayrak = `--skip-git-repo-check -s ${ayar.sandbox} -m ${ayar.model} -c model_reasoning_effort=${ayar.effort} -C "${proje}" -o "${cikti}"`
  return kabuk === 'powershell'
    ? `PowerShell ile çalıştır (timeout 600000): Get-Content "${promptDosya}" -Raw | codex exec ${bayrak} -`
    : `Bash ile çalıştır (timeout 600000): codex exec ${bayrak} - < "${promptDosya}"`
}

// Codex'i küçük bir Claude sarmalayıcı çalıştırır; schema verilirse Codex'in JSON çıktısını o şemaya döker.
const codexCalistir = (ad, metin, ayar, etiket, faz, schema) => calistir(
  `1) Aşağıdaki GÖREV METNİ'ni "${args.scratch}${sep}codex-${ad}-prompt.txt" dosyasına yaz.\n` +
  `2) ${codexKomut(`${args.scratch}${sep}codex-${ad}-prompt.txt`, `${args.scratch}${sep}codex-${ad}.txt`, ayar)}\n` +
  `3) "${args.scratch}${sep}codex-${ad}.txt" dosyasını oku. ` +
  (schema ? `İçindeki JSON'u alanları değiştirmeden yapılandırılmış çıktı olarak döndür. Kendin değerlendirme yapma.\n`
          : `İçeriğini AYNEN döndür. Kendin kod yazma, cevap uydurma.\n`) +
  (schema ? `Herhangi bir hata (rate limit dahil) olursa durum="gozden_gecir", bulgular=["CODEX_HATA: <mesaj>"] döndür.\n`
          : `Herhangi bir hata (rate limit dahil) olursa yalnızca "CODEX_HATA: <mesaj>" döndür.\n`) +
  `\nGÖREV METNİ:\n${metin}`,
  Object.assign({ label: etiket, phase: faz, model: 'haiku', effort: 'low' }, schema ? { schema } : {}))

const codexAyar = (t) => {
  const a = Object.assign({}, CODEX_ROL[t.rol === 'codex' ? 'kodlayici' : t.rol] || CODEX_ROL.kodlayici)
  if (t.zor && (t.rol === 'kodlayici' || t.rol === 'codex')) { a.model = CODEX.buyuk; a.effort = 'high' }
  return a
}
const codexKodla = (t, ek, etiket, faz, ayar) =>
  codexCalistir(`${t.id}-${etiket.replace(/[^a-z0-9]/gi, '_')}`, brief(t) + (ek || ''), ayar || codexAyar(t), etiket, faz || 'Uygula')

// Eşit dağılım: arac verilmemiş görevler codexOnay varken sırayla iki tarafa gider.
let siradaki = 0
const codexMi = (t) => {
  if (!args.codexOnay) return false
  if (t.rol === 'codex' || t.arac === 'codex') return true
  if (t.arac === 'claude' || !CODEX_ROL[t.rol]) return false
  return siradaki++ % 2 === 1
}

// Kontrol kapısı: kontrol komutu + test kilidi. Komutu küçük bir ajan çalıştırır, kararı script verir.
// Test kilidi yalnız git + bash'te: test dosyalarının hash'i dalga başındakiyle karşılaştırılır.
const TEST_DESEN = '(^|/)(tests?|__tests__|spec)/|(^|/)[^/]*\\.Tests?/|(Tests?|\\.test|\\.spec|_test)\\.[A-Za-z]+$'
const testKilidi = !!args.git && kabuk === 'bash'
const testHashKomutu = `cd "${proje}" && { git ls-files; git ls-files --others --exclude-standard; } | sort -u | ` +
  `grep -E '${TEST_DESEN}' | while read -r f; do [ -f "$f" ] && echo "$(git hash-object "$f") $f"; done`
const hashHaritasi = (metin) => {
  const m = {}
  String(metin || '').split('\n').forEach((s) => {
    const i = s.indexOf(' ')
    if (/^[0-9a-f]{40,64} /.test(s)) m[s.slice(i + 1).trim()] = s.slice(0, i)
  })
  return m
}
const farkliTestler = (once, sonra) =>
  [...new Set([...Object.keys(once), ...Object.keys(sonra)])].filter((f) => once[f] !== sonra[f])
let dalgaTestBazi = null          // dalga başındaki test dosyası hash'leri
let izinliTestler = new Set()     // bu dalgadaki testGorevi görevlerinin dosyaları

// Kapı komutları paylaşılan kaynak (build çıktısı, DB) kullandığı için sırayla çalışır.
let kapiSirasi = Promise.resolve()
const sirayla = (fn) => { const p = kapiSirasi.then(fn); kapiSirasi = p.catch(() => {}); return p }

const kapiGerekli = (t) => !!t.kontrol || (testKilidi && (t.rol === 'kodlayici' || t.rol === 'codex'))
const kapi = (t, tur) => sirayla(() => calistir(
  `Sen yalnız komut çalıştıran bir kontrol kapısısın. Kod okuma, yorum yapma, hiçbir dosyayı değiştirme, komutu düzeltmeye çalışma.\n` +
  (t.kontrol
    ? `1) ${kabuk === 'powershell' ? 'PowerShell' : 'Bash'} ile "${proje}" klasöründe şu komutu çalıştır (timeout 600000): ${t.kontrol}\n` +
      `   Çıkış kodunu "cikisKodu"na, çıktının son 40 satırını AYNEN "ciktiSonu"na yaz.\n`
    : `1) Kontrol komutu yok: cikisKodu=0, ciktiSonu="" yaz.\n`) +
  (testKilidi ? `2) Bash ile şu komutu çalıştır, çıktısını AYNEN "testHash"e yaz:\n${testHashKomutu}\n` : `2) testHash="" yaz.\n`),
  { label: `kapi:${t.id}#${tur}`, phase: 'Denetle', model: 'haiku', effort: 'low', schema: KAPI }))

const kapiSorunlari = (t, k) => {
  if (!k) return ['Kontrol kapısı sonuç döndürmedi']
  const sorun = []
  if (t.kontrol && k.cikisKodu !== 0)
    sorun.push(`Kontrol komutu başarısız (çıkış ${k.cikisKodu}): ${t.kontrol}\n${String(k.ciktiSonu || '').slice(-2000)}`)
  if (testKilidi && !t.testGorevi && dalgaTestBazi) {
    // Not: aynı dalgadaki başka bir görevin test değişikliği de burada yakalanır; düzeltici onu da geri alır.
    const degisen = farkliTestler(dalgaTestBazi, hashHaritasi(k.testHash)).filter((f) => !izinliTestler.has(f))
    if (degisen.length) sorun.push(`Test dosyaları değişmiş; kodlayıcı testlere dokunamaz. Test değişikliğini geri al, kodu düzelt: ${degisen.join(', ')}`)
  }
  return sorun
}

// Çapraz denetim: Claude yazdıysa Codex Astra, Codex yazdıysa Claude Opus eleştirir.
const denetle = (t, rapor, tur, yazanCodex) => {
  const metin = elestirmenMetni(t, rapor)
  if (!yazanCodex && args.codexOnay)
    return codexCalistir(`${t.id}-elestirmen${tur}`,
      metin + `\n\nÇıktın YALNIZCA şu JSON olsun: {"durum":"tamam"|"hata"|"gozden_gecir","bulgular":["..."]}`,
      { model: CODEX.buyuk, effort: 'high', sandbox: 'read-only' }, `elestirmen-astra:${t.id}#${tur}`, 'Denetle', REVIEW)
  return calistir(metin,
    { label: `elestirmen-opus:${t.id}#${tur}`, phase: 'Denetle', model: 'opus', agentType: 'Explore', schema: REVIEW })
}
const elestirmenMetni = (t, rapor) =>
  `Bağımsız eleştirmensin. HİÇBİR dosyayı değiştirme.\nProje: ${proje}\nGörev: ${t.gorev}\nKabul kriteri: ${t.kabul}\n` +
  `Beklenen kod tarzı: ${STIL}\nDosyalar:\n${dosyaListesi(t)}\n` +
  (t.referans ? `Kalıp tutarlılığını şu örnek dosya(lar)la karşılaştır: ${[].concat(t.referans).join(', ')}\n` : '') +
  (t.kontrol ? `Kontrol komutu (${t.kontrol}) geçti; sen mantık, kabul kriteri ve kalıp hatalarına odaklan.\n` : '') +
  (args.git ? `Değişiklikleri kendin gör: git -C "${proje}" diff -- <yukarıdaki dosyalar> (yeni dosyaları doğrudan oku).\n`
            : `Dosyaları kendin oku.\n`) +
  `Hataları ve kabul kriterine uymayan noktaları bul; emin değilsen sorun var say. Sorun yoksa durum=tamam.\n\n` +
  `(Uygulayıcının doğrulanmamış iddiası: ${String(rapor).slice(0, 1500)})`

const sonucYap = (t, durum, bulgular, duzeltmeTuru, rapor) =>
  ({ id: t.id, rol: t.rol, durum, bulgular, duzeltmeTuru, rapor: rapor ? String(rapor).slice(0, 4000) : undefined })

const isle = async (t) => {
  if (!butceVar()) return sonucYap(t, 'gozden_gecir', ['Ajan bütçesi doldu — görev çalıştırılmadı'], 0)

  if (t.rol === 'dogrulayici') {
    const r = await calistir(brief(t) +
      `\nKomutları gerçekten çalıştır. Çalıştırdığın her komutu "komutlar" alanına yaz; çalıştırmadığın bir şeyi geçti sayma.`,
      { label: `dogrulayici:${t.id}`, phase: 'Uygula', model: MODEL.dogrulayici, schema: DOGRULAMA })
    if (!r) return sonucYap(t, 'gozden_gecir', ['Doğrulayıcı sonuç döndürmedi'], 0)
    return sonucYap(t, r.durum, r.bulgular, 0, `Çalıştırılan: ${(r.komutlar || []).join(' | ')}`)
  }

  let rapor
  let yazanCodex = !!t._codex
  if (yazanCodex) {
    rapor = await codexKodla(t, '', `codex-${codexAyar(t).model}:${t.id}`)
    if (!rapor || String(rapor).startsWith('CODEX_HATA')) {
      log(`${t.id}: Codex başarısız (${rapor ? String(rapor).slice(0, 80) : 'sonuç yok'}) — Claude'a devrediliyor`)
      yazanCodex = false
      rapor = await claudeKodla(t, '', `${t.rol === 'codex' ? 'kodlayici' : t.rol}:${t.id}`, 'Uygula',
        t.zor ? 'opus' : (MODEL[t.rol] || 'sonnet'))
    }
  } else {
    if (t.rol === 'codex') log(`${t.id}: codexOnay yok — Claude kodlayıcıya verildi`)
    rapor = await claudeKodla(t, '', `${t.rol}:${t.id}`, 'Uygula', t.zor && t.rol === 'kodlayici' ? 'opus' : undefined)
  }
  if (!rapor) return sonucYap(t, 'hata', ['Uygulama ajanı sonuç döndürmedi'], 0)
  if (analizRolu(t)) return sonucYap(t, 'tamam', [], 0, rapor)

  for (let tur = 0; tur <= MAX_DUZELTME; tur++) {
    if (!butceVar()) return sonucYap(t, 'gozden_gecir', ['Ajan bütçesi doldu — denetlenmedi'], tur)
    let durum, bulgular, kaynak, elestirenCodex = false
    // 1) Kontrol kapısı: geçmezse eleştirmene gitmeden düzeltmeye.
    if (kapiGerekli(t)) {
      const sorun = kapiSorunlari(t, await kapi(t, tur + 1))
      if (sorun.length) { durum = 'hata'; bulgular = sorun.map((s) => 'KAPI: ' + s); kaynak = 'Kontrol kapısı' }
    }
    // 2) Eleştirmen
    if (!bulgular) {
      if (!butceVar()) return sonucYap(t, 'gozden_gecir', ['Ajan bütçesi doldu — kapı geçti, eleştirmen çalışmadı'], tur)
      elestirenCodex = !yazanCodex && !!args.codexOnay
      let r = await denetle(t, rapor, tur + 1, yazanCodex)
      if (!yazanCodex && args.codexOnay && (!r || (r.bulgular || []).some((b) => String(b).startsWith('CODEX_HATA')))) {
        log(`${t.id}: Codex eleştirmen başarısız — Opus'a devrediliyor`)
        elestirenCodex = false
        r = await denetle(t, rapor, tur + 1, true)
      }
      if (!r) return sonucYap(t, 'gozden_gecir', ['Eleştirmen sonuç döndürmedi — denetlenmedi'], tur)
      if (r.durum === 'tamam') return sonucYap(t, 'tamam', r.bulgular, tur)
      durum = r.durum; bulgular = r.bulgular; kaynak = 'Bağımsız eleştirmen'
    }
    if (tur === MAX_DUZELTME) return sonucYap(t, durum, bulgular, tur)
    if (!butceVar()) return sonucYap(t, durum, ['Ajan bütçesi doldu — düzeltilmedi'].concat(bulgular), tur)
    // Düzeltici eleştirmenden farklı taraf: Astra eleştirdiyse Claude Sonnet, Opus eleştirdiyse Codex Sol.
    const ek = `\n\n${kaynak} şu sorunları buldu; düzelt:\n- ${bulgular.join('\n- ')}`
    if (!elestirenCodex && args.codexOnay) {
      rapor = await codexKodla(t, ek, `duzelt-sol:${t.id}#${tur + 1}`, 'Düzelt',
        { model: CODEX.orta, effort: 'high', sandbox: 'workspace-write' })
      if (!rapor || String(rapor).startsWith('CODEX_HATA')) rapor = null
      else yazanCodex = true
    } else rapor = null
    if (!rapor) {
      rapor = await claudeKodla(t, ek, `duzelt-sonnet:${t.id}#${tur + 1}`, 'Düzelt', 'sonnet', 'high')
      yazanCodex = false
    }
    if (!rapor) return sonucYap(t, 'hata', ['Düzeltme ajanı sonuç döndürmedi'].concat(bulgular), tur + 1)
  }
}

const sonuc = []
for (let i = 0; i < dalgalar.length; i++) {
  const dalga = dalgalar[i]
  log(`Dalga ${i + 1}/${dalgalar.length}: ${dalga.length} görev (şu ana kadar ${ajanSayisi}/${MAX_AJAN} ajan)`)
  dalga.forEach((t) => { t._paralel = dalga.length > 1; t._codex = codexMi(t) })
  log(`Dalga ${i + 1}: ${dalga.filter((t) => t._codex).length} Codex / ${dalga.filter((t) => !t._codex).length} Claude`)
  izinliTestler = new Set(dalga.filter((t) => t.testGorevi).flatMap((t) => [].concat(t.dosyalar || [])))
  dalgaTestBazi = null
  if (testKilidi && dalga.some((t) => (t.rol === 'kodlayici' || t.rol === 'codex') && !t.testGorevi) && butceVar()) {
    const b = await calistir(`Yalnız şu Bash komutunu çalıştır ve çıktısını AYNEN "testHash"e yaz; başka hiçbir şey yapma:\n${testHashKomutu}`,
      { label: `test-kilidi:dalga${i + 1}`, phase: 'Uygula', model: 'haiku', effort: 'low', schema: TEST_HASH })
    if (b) dalgaTestBazi = hashHaritasi(b.testHash)
    else log(`Dalga ${i + 1}: test kilidi alınamadı — bu dalgada test değişikliği denetlenmiyor`)
  }
  const r = await parallel(dalga.map((t) => () => isle(t)))   // dalgalar arası bariyer = bağımlılık sırası
  r.forEach((x, j) => {
    const sonucX = x || sonucYap(dalga[j], 'hata', ['Ajan çöktü veya atlandı'], 0)
    sonuc.push(sonucX)
    if (analizRolu(dalga[j]) && sonucX.durum === 'tamam' && sonucX.rapor) baglam.push({ id: sonucX.id, metin: sonucX.rapor })
  })
  const basarisiz = r.filter((x) => !x || x.durum !== 'tamam').length
  if (basarisiz) log(`Dalga ${i + 1}: ${basarisiz} görev tamam değil — sonraki dalgalar bunlara bağımlıysa sonucu dikkatle incele`)
}
return { ajanSayisi, maxAjan: MAX_AJAN, sonuc }
```

Workflow `{ ajanSayisi, maxAjan, sonuc }` döndürür. Workflow içinde denetçi yoktur: bitiş denetimini Workflow döndükten sonra lider tek bir `Agent` çağrısıyla (Fable) yaptırır. Sonucu 5. adımdaki tabloyla raporla ve çalışan ajan sayısını belirt. `durum` değeri `tamam` olmayanları, `duzeltmeTuru > 0` olanları ve bütçe nedeniyle çalıştırılmayan ya da denetlenmeyen görevleri kullanıcıya ayrıca söyle. Doğrulama gerekiyorsa son dalgaya `rol: 'dogrulayici'` görevi koy. Bulgularında `KAPI:` ile başlayanlar kontrol komutu veya test kilidinden gelir; aynı kapı hatası iki görevde tekrarlandıysa 4. adımdaki "koda bağla" kuralını uygula. Kodlama görevlerinden `kontrol` alanı boş olanları raporda "makinece doğrulanmadı" diye belirt.
