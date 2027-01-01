# NVDA QR Kit — Kullanım Kılavuzu

**Yazar:** Melhym Quemel  
**Sürüm:** 1.0.0  
**Uyumluluk:** NVDA 2026.1 veya üzeri (64-bit, Python 3.13+; NVDA 2026.3.3 sürümüne kadar test edilmiştir)  
**Lisans:** GNU Genel Kamu Lisansı v2.0 (GPL-2.0)

---

## 1. Genel Bakış ve %100 Çevrimdışı Güvencesi

**NVDA QR Kit**, NVDA için eksiksiz, erişilebilir ve **%100 çevrimdışı** çalışan bir QR kodu araç takımıdır. Görme engelli ve az gören kullanıcıların dosyalardan, ekran görüntülerinden, panodan veya açık pencerelerden QR kodlarını güvenle **okumasını** ve aynı zamanda PNG, SVG, Unicode metin veya Unicode Braille biçimlerinde yüksek kaliteli, görsel açıdan özenli, kendi kendini doğrulayan QR kodları **oluşturmasını** sağlar — üstelik eksiksiz görsel olmayan geri bildirimle ve sıfır internet trafiğiyle.

### NVDA QR Kit'in Garanti Ettikleri

- **%100 çevrimdışı çalışma:** Her kod oluşturma, görsel işleme, kontrast hesaplama, EMV/CRC16 Pix doğrulama ve QR kod çözme adımı tamamen bilgisayarınızda yerel olarak yürütülür. Eklenti hiçbir metni, görüntüyü, parolayı, bağlantıyı veya kullanım istatistiğini asla ağ üzerinden göndermez.
- **Sıfır otomatik yürütme:** Bir QR kodunu okumak **asla** otomatik olarak bir tarayıcı, yerel dosya, telefon arayıcı, e-posta uygulaması veya sistem komutu açmaz. Sonuç iletişim kutusunda `Enter` tuşuna basmak her zaman metni kopyalar — asla bir bağlantıyı açmaz.
- **Varsayılan olarak gizlilik:** Geçmiş **varsayılan olarak kapalıdır** (siz özellikle etkinleştirmediğiniz sürece diskte `history.json` dosyası oluşturulmaz). Wi-Fi parolaları ve 2FA gizli anahtarları (`otpauth://`) ekranda gizlenir, konuşmada maskelenir, varsayılan olarak geçmişin dışında tutulur ve isteğe bağlı zamanlı pano temizleme ile korunur.
- **Temizlenmiş günlük kaydı:** Hiçbir QR metni, URL, parola, Pix anahtarı, pano içeriği veya kişisel dosya yolu asla `nvda.log` dosyasına yazılmaz.

### Dürüst Sınırlamalar (NVDA QR Kit'in Vaat Etmedikleri)

- **Bir antivirüs veya çevrimiçi kimlik avı (phishing) filtresi değildir:** Bir QR bağlantısının `https://` kullandığını doğrulamak, protokolün şifreli olduğunu ve etkin bir betik şeması olmadığını kanıtlar; ancak hedef web sitesinin güvenilir olduğunu garanti edemez. Bir bağlantıyı açmayı seçmeden önce seslendirilen hedef alan adını her zaman inceleyin.
- **Çevrimdışı Pix doğrulaması banka veritabanlarını değil, yapıyı denetler:** EMVCo TLV yapısını doğrulamak ve CRC16-CCITT sağlama toplamını yeniden hesaplamak, Pix BR Code verisinin bozulmadığını veya eksik kesilmediğini kanıtlar; ancak Merkez Bankasını (DICT) sorgulamaz veya alıcının kimliğini çevrimiçi doğrulamaz.
- **Windows'ta hâlihazırda çalışan zararlı yazılımları yalıtamaz:** Zamanlı otomatik pano temizleme, kopyalanan gizli bilgilerin panoda kalma süresini daraltır; ancak Windows panonuzu veya diskinizi zaten izleyen kötü amaçlı yazılımları durduramaz.

---

## 2. Kurulum ve Gereksinimler

- **NVDA:** **2026.1** veya daha yeni sürüm (64-bit Windows 10 veya Windows 11). **NVDA 2026.3.3** üzerinde test edilmiştir.
- **Bağımlılıklar:** Gerekli tüm kütüphaneler (`Segno`, `zxing-cpp` ve `Pillow`) eklenti paketinin içine yerel olarak dahil edilmiştir. İnternet bağlantısı, harici Python kurulumu veya Visual C++ 2013 yeniden dağıtılabilir paketi gerekmez.
- **Kurulum:** Resmi NVDA Eklenti Mağazasından kurun veya NVDA çalışırken `.nvda-addon` dosyasını doğrudan açıp istemi onaylayın.

---

## 3. Klavye Kısayolları ve Komut Ekonomisi

NVDA QR Kit, NVDA çekirdek komutlarıyla veya diğer eklentilerle çakışmayı önlemek için katı bir **tek kısayol politikası** izler. Özellikle NVDA QR Kit kasıtlı olarak `NVDA+Control+Shift+R` veya `NVDA+Control+Shift+C` kısayollarını **asla** atamaz; çünkü `NVDA+Control+R` (yapılandırmayı geri al) veya `NVDA+Control+C` (yapılandırmayı kaydet) yakınında Shift tuşuna yanlışlıkla basmak tehlikelidir.

### Varsayılan Genel Kısayol

| Kısayol | İşlem |
| --- | --- |
| `NVDA+Control+Shift+Q` | **NVDA QR Kit Merkezini** açar (veya Ayarlar'da etkinleştirildiyse katmanlı Q tuşu komut kipini etkinleştirir). |

### Merkez Doğrudan Tek Harfli Kısayolları

`NVDA+Control+Shift+Q` tuşlarına bastığınızda NVDA QR Kit geçerli bağlamınızı (etkin pencere, seçili metin, gezgin nesnesi ve pano görüntüsü durumu) yakalar ve Merkezi hemen açar. Merkez içinde `Tab` ile gezinebilir veya herhangi bir işlem harfine doğrudan basabilirsiniz — böylece `NVDA+Control+Shift+Q` ardından `G` veya `L` gibi anında iki adımlı diziler elde edersiniz:

| Merkezdeki Tuş | İşlem |
| --- | --- |
| `G` | **QR Kodu Oluştur** iletişim kutusunu açar (seçim, pano veya gezgin nesnesinden ön doldurulmuş). |
| `F` | **Dosyadan QR oku** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Panodan QR oku** (kopyalanmış ekran görüntüleri/resimler VE Dosya Gezgini'nde `Ctrl+C` ile kopyalanmış görüntü dosyaları ile çalışır). |
| `W` | **Önceki pencereyi tara** (Merkezi açmadan hemen önce odakta olan pencereyi tarar; Ekran Perdesi ile uyumludur). |
| `S` | **Tüm ekranı** QR kodları için **tara**. |
| `O` | **Geçerli gezgin nesnesinin** sınırlayıcı kutusunu QR kodları için **tara**. |
| `B` | **Toplu Tarama** iletişim kutusunu açar (birden fazla dosya veya isteğe bağlı alt klasörlü bir klasör). |
| `C` | **İki QR Kodunu Karşılaştır** iletişim kutusunu açar. |
| `V` | **Favoriler** yöneticisini açar. |
| `H` | **Geçmiş** iletişim kutusunu açar (Ayarlar'da Geçmiş etkinleştirildiğinde görünür). |
| `R` | **Son çözülen sonucu** sesli olarak **tekrarla**. |
| `P` | NVDA Ayarları içinde **NVDA QR Kit Tercihlerini** açar. |
| `Ctrl+V` | Panodan anında bir QR kodu okur. |
| `F1` | Bu kullanım kılavuzunu etkin NVDA dilinizde açar. |
| `Esc` | Merkezi kapatır ve odağı önceki uygulamanıza geri döndürür. |

### İsteğe Bağlı Katmanlı Q Tuşu Kipi (Merkez Penceresi Olmadan)

Merkez iletişim kutusunu açmadan JAWS tarzı penceresiz bir komut katmanını tercih ediyorsanız, **NVDA Tercihler -> Ayarlar -> NVDA QR Kit** altında **NVDA+Control+Shift+Q ile (Merkezi hemen açmak yerine) katmanlı Q tuşu komut kipini kullan** seçeneğini etkinleştirin. Bu durumda `NVDA+Control+Shift+Q` tuşlarına basıldığında kısa ve tiz bir ton çalar ve eklenti tek bir harf için 6 saniyeye kadar bekler (Merkez için `Q`, oluşturmak için `G`, pano için `L`, dosya için `F`, pencere için `W`, ekran için `S`, nesne için `O`, toplu tarama için `B`, karşılaştırma için `C`, favoriler için `V`, geçmiş için `H`, tekrar için `R`, tercihler için `P` veya iptal etmek için `Esc`).

### Doğrudan Kısayolları Özelleştirme

Her tekil NVDA QR Kit komutu (anında **Seçili metinden / Panodan / Gezgin nesnesinden hızlıca QR oluştur** ve **Son çözülen QR içeriğini panoya kopyala** dahil), **NVDA Menüsü -> Tercihler -> Girdi Hareketleri** altındaki **NVDA QR Kit** kategorisinde varsayılan hareket atanmadan kayıtlıdır; böylece dilediğiniz zaman favori iş akışlarınıza kişisel tek tuşlu kısayollar atayabilirsiniz.

### Ortak İletişim Kutusu Kısayolları

| Kısayol | Davranış |
| --- | --- |
| `Enter` | **Güvenli varsayılan düğmeyi** tetikler (Oluştur'da: **QR oluştur**; Çözülen QR Sonucunda: **İçeriği kopyala** — asla bağlantı açmaz!). |
| `Esc` | İletişim kutusunu kapatır veya devam eden toplu taramayı iptal eder. |
| `Ctrl+V` | (Merkez ve Çözülen QR Sonucunda) Panodaki bir QR görüntüsünü veya dosyasını anında okur. |
| `Ctrl+Shift+C` | (QR Kodu Oluştur iletişim kutusunda) Oluşturulan QR PNG görüntüsünü panoya kopyalar. |
| `Ctrl+S` | (QR Kodu Oluştur iletişim kutusunda) "PNG dosyası kaydet..." penceresini açar. |
| `Ctrl+C` | (Listelerde: Çözülen QR Sonucu, Favoriler, Geçmiş) Seçili öğenin içeriğini kopyalar. |
| `Delete` | (Favoriler ve Geçmiş'te) Onay aldıktan sonra seçili öğeyi siler. |
| `F1` | Bu kılavuzu açar. |

---

## 4. Adım Adım Uygulamalı Rehberler

### Örnek 1: Pix ile Ödeme Yapma ve Ödeme Alma (BR Code — %100 Çevrimdışı Doğrulama)

#### Bir Web Sitesi, PDF veya Panodaki Pix QR Kodunu Okuma

1. Tarayıcınızda veya PDF görüntüleyicinizde bir Pix QR kodu görünüyorsa `NVDA+Control+Shift+Q` ardından `W` (**Önceki pencereyi tara**) tuşlarına basın. Alternatif olarak görüntüyü kopyalayın (`Sağ tık -> Resmi kopyala`) veya Dosya Gezgini'nde bir görüntü dosyasını kopyalayın (`Ctrl+C`) ve `NVDA+Control+Shift+Q`, ardından `L` tuşlarına basın.
2. NVDA kısa ve güvenli bir özet seslendirir, örneğin:  
   `"1 QR kodu okundu: Geçerli Pix (Statik), alıcı Padaria Central, tutar BRL 24.50. Ayrıntılar açılıyor."`
3. **Çözülen QR Sonucu** iletişim kutusunda ok tuşlarıyla **Yapılandırılmış özet** içinde gezinerek şunları inceleyin:
   - **Doğrulama:** `Geçerli EMV yapısı, CRC16 doğrulandı` (veya CRC16 sağlama toplamı geçersiz ya da bozuksa açık bir uyarı!).
   - **Pix türü:** Statik veya Dinamik.
   - **Alıcı, Şehir, Tutar, Pix anahtarı / Dinamik URL ve TxID.**
4. Doğrulanmış EMV dizesini panonuza kopyalayıp banka uygulamanıza yapıştırmak için `Enter` (**İçeriği kopyala**) veya `Alt+X` (**Pix Kopyala ve Yapıştır kodunu kopyala**) tuşlarına basın.

#### Kendi Statik Pix QR Kodunuzu Oluşturma

1. **QR Kodu Oluştur** penceresini açmak için `NVDA+Control+Shift+Q`, ardından `G` tuşlarına basın.
2. **İçerik türü** listesinde **Statik Pix (BR Code)** seçeneğini seçin.
3. Yönlendirmeli alanları doldurun:
   - **Pix anahtarı:** CPF (11 hane, kontrol basamakları doğrulanır), CNPJ (14 hane), e-posta adresi, E.164 telefon (`+5521999998888`) veya rastgele UUID anahtarı.
   - **Alıcı adı** (en fazla 25 karaktere kadar otomatik olarak BACEN ASCII biçimine dönüştürülür) ve **Şehir** (en fazla 15 karakter).
   - **BRL tutarı** (açık tutar için boş bırakın) ve isteğe bağlı **TxID** (varsayılan `***`).
4. **Sihirbaz alanlarından içerik oluştur** düğmesine basın (veya `Enter` ile doğrudan **QR oluştur** işlemine geçin). NVDA QR Kit tam EMVCo TLV dizesini ve CRC16-CCITT sağlama toplamını hesaplar, QR görüntüsünü oluşturur, %100 doğruluğu onaylamak için `zxing-cpp` ile yerel olarak geri çözer ve boyutlarla WCAG kontrast oranını seslendirir.
5. QR görüntüsünü kopyalamak için `Ctrl+Shift+C`, PNG olarak kaydetmek için `Ctrl+S`, baskıya hazır SVG olarak kaydetmek için `Alt+S` veya hızlı yeniden kullanım amacıyla **Favoriler** listesine eklemek için `Alt+V` tuşlarına basın.

---

### Örnek 2: Wi-Fi Ağlarını Güvenle Paylaşma ve Okuma

#### Parolayı Sesli İfşa Etmeden Wi-Fi QR Kodu Okuma

1. Bir Wi-Fi QR görüntüsünü dosyadan (`F`), panodan (`L`) tarayın veya Merkeze sürükleyip bırakın.
2. NVDA şunu söyler: `"1 QR kodu okundu: Wi-Fi ağı Office_5G, güvenlik WPA. Parola gizli."` Ortak alanlarda veya sesli aramalarda gizliliğinizi korumak için parolanın **asla otomatik olarak seslendirilmediğine** dikkat edin.
3. **Çözülen QR Sonucu** penceresinde ham içerik de parolayı maskeler (`P:********`).
4. Yalnızca Wi-Fi parolasını kopyalamak için `Alt+A` (**Anahtarı/gizli bilgiyi kopyala**) tuşlarına basın. NVDA şunu seslendirir:  
   `"Gizli bilgi panoya kopyalandı. 30 saniye içinde otomatik olarak temizlenecek."`
5. Parolayı Windows Wi-Fi ayarlarına yapıştırın. 30 saniye sonra (Ayarlar'dan yapılandırılabilir), NVDA QR Kit panonuzda hâlâ o parolanın bulunup bulunmadığını denetler ve otomatik olarak temizler.
6. Parolayı konuşma veya Braille ile karakter karakter okumanız gerekirse **Gizli bilgiyi ekranda göster** (`Alt+G`) onay kutusunu işaretleyin.

#### Misafirler İçin Wi-Fi QR Kodu Oluşturma

1. **QR Kodu Oluştur** iletişim kutusunu açın (`NVDA+Control+Shift+Q`, ardından `G`).
2. **İçerik türü** alanında **Wi-Fi ağı** seçeneğini seçin.
3. **SSID** adını girin, **WPA/WPA2/WPA3**, **WEP** veya **Açık (Open)** güvenlik türünü seçin, parolayı girin (maskeli alan) ve isteğe bağlı olarak **Gizli ağ** seçeneğini işaretleyin. Özel karakterler (`;`, `:`, `,`, `\`, `"`) otomatik olarak kaçış karakteriyle işlenir.
4. Oluşturup doğrulamak için `Enter` tuşuna basın, ardından yazdırmak veya paylaşmak üzere PNG ya da SVG olarak kaydedin.

---

### Örnek 3: Ekrandaki Fatura (Boleto), 2FA veya WhatsApp Web QR Kodunu Doğrudan Tarama

NVDA QR Kit, etkin pencereyi Windows `PrintWindow` (`PW_RENDERFULLCONTENT`) ile yakalayabilir; bu sayede **NVDA'nın Ekran Perdesi açıkken bile** pencere içeriğini okuyabilir:

1. QR kodunu gösteren tarayıcı sekmesine, banka portalına, WhatsApp Web'e, Discord'a veya PDF'ye odaklanın.
2. `NVDA+Control+Shift+Q` tuşlarına, ardından aşağıdakilerden birine basın:
   - **Önceki etkin pencereyi** taramak için `W` (tarayıcılar ve PDF'ler için önerilir, Ekran Perdesi ile çalışır);
   - **Tüm ekranı** taramak için `S`; veya
   - Yalnızca **geçerli NVDA gezgin nesnesini** taramak için `O` (gezgin imleciniz belirli bir görüntünün üzerindeyken idealdir).
3. Aynı ekranda veya belgede birden fazla QR kodu varsa sonuç iletişim kutusu her QR kodunun **Tür**, **Özet**, **Konum** (örneğin `Sol üst`, `Orta`, `Sağ alt`) ve **Güvenlik** durumunu gösteren bir liste açar. Odağı kaybetmeden her bir QR kodunu incelemek için listede Yukarı/Aşağı ok tuşlarını kullanın.

---

### Örnek 4: Bilgisayar ile Akıllı Telefon Arasında Metin veya Bağlantı Aktarma

1. Not Defteri, Word veya tarayıcınızda herhangi bir metni ya da URL'yi seçin (veya panoya kopyalayın).
2. `NVDA+Control+Shift+Q`, ardından `G` tuşlarına basın. **İçerik** alanı seçiminizden otomatik olarak doldurulur (öncelik sırası: Seçim -> Pano -> Gezgin Nesnesi).
3. Oluşturup doğrulamak için `Enter` tuşuna basın. Az gören kullanıcılar veya gören iş arkadaşları görsel önizlemeyi doğrudan tarayabilir ya da siz `Ctrl+Shift+C` ile PNG bit eşlemini kopyalayıp WhatsApp, Word veya e-postaya yapıştırabilirsiniz.
4. Daha da hızlı tek tuşlu iş akışları için **NVDA Girdi Hareketleri -> NVDA QR Kit** altında **Seçili metinden hızlıca QR kodu oluşturur ve görüntüyü panoya kopyalar** komutuna kişisel bir kısayol atayın.

---

### Örnek 5: Şüpheli Bağlantıları ve Zararlı QR Kodlarını Tespit Etme

Zararlı QR kodları ("quishing") sık sık betik çalıştırmaya, yerel Windows işleyicilerini başlatmaya, alan adlarını taklit etmeye veya kısaltıcıların arkasına gizlenmeye çalışır. NVDA QR Kit, **varsayılan olarak engelleyen (fail-closed)** bir güvenlik politikası uygular:

- **Kalıcı olarak engellenenler (açılamaz):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, yerel Windows yolları (`C:\...`), UNC ağ paylaşımları (`\\sunucu\paylaşım`) ve bilinmeyen tüm özel URI şemaları — büyük/küçük harf karıştırma, sekme veya boşluklarla gizlenmiş olsalar bile. **Tarayıcıda aç** düğmesi devre dışı kalır ve **"Güvenlik nedeniyle açılması engellendi"** etiketini gösterir.
- **Açıkça vurgulanan aldatmaca (spoofing) uyarıları:**
  - **Gömülü kimlik bilgileri (`https://mybank.com@scam.xyz`):** Sizi uyarır ve gerçek hedef alan adını (`scam.xyz`) gösterir.
  - **Punycode / Homograf IDN'ler (`xn--...` veya karışık Latin + Kiril harfleri):** Gerçek punycode ana bilgisayar adını gösterir ve taklit alan adlarına karşı uyarır.
  - **Görünmez veya çift yönlü metin geçersiz kılma karakterleri (`U+202E`):** Gizli metin ters çevirme denetim karakterleri bulunduğunu açıkça bildirir.
  - **URL kısaltıcılar (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de` vb.):** Gerçek son hedefin çevrimdışı olarak denetlenemediği konusunda uyarır.
  - **Şifrelenmemiş `http://`:** Bağlantının HTTPS olmadığı konusunda uyarır.
- **Açık iki adımlı açma:** `Enter` tuşuna basmak her zaman metni kopyalar. İzin verilen bir `https://` veya `http://` bağlantısını açmak için `Alt+D` (**Tarayıcıda aç...**) tuşlarına basın, tam **Şema**, **Hedef alan adı** ve tüm uyarıları seslendiren onay iletişim kutusunu dikkatle inceleyin ve **Evet** ile onaylayın.

---

### Örnek 6: Özel Görsel Stil, Ön Ayarlar ve Orta Logolar (Görmeden Doğrulanmış)

Görme engelli kullanıcılar, bir kameranın okuyup okuyamayacağını tahmin etmek zorunda kalmadan görsel olarak çekici, markalı QR kodlarını güvenle oluşturabilir:

1. **QR Kodu Oluştur** penceresinde bir **Görünüm ön ayarı** seçin:
   - **Yüksek Kontrast Standart (High Contrast Standard):** Beyaz üzerine siyah (21:1 WCAG kontrastı), ECC M, ölçek 10.
   - **Vektör Baskı (SVG) (Vector Print):** Basılı belgeler için ECC Q, net vektör stili.
   - **Büyük Afiş (Large Poster):** Duvar tabelaları için ölçek 24, sessiz bölge 6, yüksek çözünürlük.
   - **Güvenli Orta Logo (ECC H) (Safe Central Logo):** Beyaz üzerine koyu lacivert, yuvarlatılmış modüller ve gözler, ECC H (%30 hata kurtarma).
   - **Az Gören (Siyah Üzerine Sarı) (Low Vision):** Yüksek görünürlüklü ters kutupluluk (19.6:1 kontrast).
2. Aşağıdakileri özelleştirmek için **Gelişmiş görünüm ve hata seçenekleri...** (`Alt+G`) düğmesine basın:
   - **Hata düzeltme (`L`, `M`, `Q`, `H`)**, **Ölçek (2–40 piksel/modül)**, **Sessiz bölge (0–16 modül; ISO asgari 4 değerinin altında uyarır)**, **Sabit sürüm (Otomatik veya 1–40)** ve **Açık UTF-8 ECI**.
   - **Renkler (hex):** Canlı WCAG kontrast oranı bilgisi, kontrast `4.5:1` değerinin altına düşerse veya kutupluluk tersse uyarır.
   - **Modül şekli** (`Kare`, `Yuvarlatılmış`, `Noktalar / Daireler`, `Elmas`) ve **Köşe gözü stili** (`Kare`, `Yuvarlatılmış`, `Dairesel`).
   - **Orta logo:** Yalnızca raster görüntüleri kabul eder (`PNG`, `JPEG`, `BMP`, `WebP` — SVG logolar güvenlik nedeniyle kesinlikle reddedilir). Logo eklemek hata düzeltmeyi otomatik olarak **H (%30)** düzeyine yükseltir, koruyucu bir arka plan boşluğu ekler, **%18** kaplamanın üzerinde uyarır ve kesin **%22** güvenlik sınırını uygular.
3. **QR oluştur** düğmesine tıklayın. NVDA QR Kit, oluşturulan PNG üzerinde `zxing-cpp` kullanarak gerçek bir yerel kod çözme denetimi çalıştırır ve **Oluşturulan görüntü özeti** alanına nesnel bir rapor yazar: doğrulama geçti/kaldı sonucu, tam piksel boyutları, QR sürümü, 300 DPI için santimetre cinsinden önerilen baskı boyutu, önerilen tarama mesafesi, kontrast oranı ve tam logo kaplama yüzdesi.
4. Kendi renk/stil kombinasyonunuzu ileride yeniden kullanmak üzere saklamak için **Özel ön ayarı kaydet...** (`Alt+Z`) düğmesine tıklayın.

---

### Örnek 7: Klasörleri Toplu Tarama ve Rapor Dışa Aktarma

1. **Toplu Tarama** iletişim kutusunu açmak için `NVDA+Control+Shift+Q`, ardından `B` tuşlarına basın (veya birden fazla görüntü dosyasını Merkeze sürükleyip bırakın).
2. **Dosya ekle...** (`Alt+D`) veya **Klasör seç...** (`Alt+K`) düğmelerini kullanın ve isterseniz **Alt klasörleri dahil et** (`Alt+A`) seçeneğini işaretleyin.
3. **Toplu taramayı başlat** (`Enter`) düğmesine basın. İşlem arka plan iş parçacığında yürütülür; böylece NVDA asla donmaz ve ilerlemeyi düzenli aralıklarla bildirir. Erken durdurmak için `Esc` veya **Taramayı iptal et** (`Alt+I`) tuşlarına basın.
4. Sonuç listesinde (`Alt+S`) gezinin. Herhangi bir dosyanın tam **Çözülen QR Sonucu** iletişim kutusunu açmak için **Seçileni incele** (`Alt+L`) düğmesine basın.
5. Tüm toplu tarama raporunu **TXT** (`Alt+T`), **CSV** (`Alt+C`) veya **JSON** (`Alt+J`) olarak dışa aktarın. Hassas parolalar ve 2FA gizli bilgileri dışa aktarılan raporlarda maskeli kalır.

---

### Örnek 8: İki QR Kodunu Karşılaştırma

Basılı bir etiketin, faturanın veya bir başkasının gönderdiği QR kodunun resmi Pix kodunuzla ya da web sitenizle eşleşip eşleşmediğini doğrulamak mı istiyorsunuz?

1. **İki QR Kodunu Karşılaştır** penceresini açmak için `NVDA+Control+Shift+Q`, ardından `C` tuşlarına basın.
2. **QR 1** ve **QR 2** için **Görüntü dosyası**, **Pano görüntüsü**, **Kayıtlı favori** veya **Ham metin** kaynaklarının herhangi bir kombinasyonunu seçin.
3. `Enter` (**QR kodlarını karşılaştır**) tuşuna basın. NVDA kodların **Birebir aynı** olup olmadığını hemen bildirir veya her bir kesin farkı listeler — değişen URL alan adı, değiştirilmiş Pix alıcısı, farklı Pix anahtarı, değişen tutar veya geçersiz CRC16 gibi!

---

### Örnek 9: Yapılandırılmış Sihirbazlar ve Unicode Metin / Braille Dışa Aktarma

**QR Kodu Oluştur -> İçerik türü** altında şu yönlendirmeli sihirbazlar da bulunur:
- **Kişi (vCard 3.0):** Ad soyad, telefon, e-posta, şirket/kuruluş, web sitesi, not.
- **Konum (Geo):** Enlem, boylam ve isteğe bağlı yer etiketi (`geo:`).
- **E-posta (`mailto:`):** Alıcı, konu ve mesaj içeriği.
- **Telefon (`tel:`)** ve **SMS (`smsto:`)**.
- **Takvim Etkinliği (`BEGIN:VEVENT`):** Başlık, başlangıç/bitiş zaman damgaları (`YYYYMMDD` veya `YYYYMMDDTHHMMSS`), konum, açıklama.

Herhangi bir QR kodu oluşturduktan sonra **Metin / Braille dışa aktar...** (`Alt+B`) ile şunları kopyalayabilir veya kaydedebilirsiniz:
- Terminaller ve düz metin notları için **Unicode yarım blok metni** (`█`, `▀`, `▄`).
- Dokunsal/eğitsel inceleme veya kabartma baskı için **Unicode Braille (`U+2800`–`U+28FF`)**. *Dürüst not: Standart 40 hücreli yenilenebilir bir Braille ekran aynı anda yalnızca tek bir satır gösterir ve 2 boyutlu bir QR matrisinin tamamını eşzamanlı olarak gösteremez; ayrıca Braille metni akıllı telefon kameraları için PNG/SVG görüntüsünün yerini tutmaz.*

---

### Örnek 10: Favoriler ve İsteğe Bağlı Geçmiş

- **Favoriler (`NVDA+Control+Shift+Q`, ardından `V`):** Sık kullandığınız QR kodlarını (Pix kodunuz, misafir Wi-Fi ağınız, iş vCard'ınız, web siteniz) bilinçli olarak kaydedin. Tek bir `Enter` tuşuyla yeniden oluşturun, kopyalayın (`Ctrl+C`), yeniden adlandırın (`Alt+Y`), silin (`Delete`) veya **JSON dışa aktar...** (`Alt+J`) ve **JSON içe aktar...** (`Alt+A`) ile yedekleyip bilgisayarlar arasında aktarın.
- **Geçmiş (`NVDA+Control+Shift+Q`, ardından `H`):** Varsayılan olarak kapalıdır. Yalnızca isterseniz **NVDA Ayarları -> NVDA QR Kit** altından etkinleştirin. Hassas Wi-Fi ve 2FA kodları varsayılan olarak hariç tutulur, saklama sayısı sınırlıdır (varsayılan 30 öğe) ve tüm geçmişi **Tüm geçmişi temizle** ile ya da ayarı kapatırken anında silebilirsiniz.

---

## 5. Ayarlar Başvurusu

**NVDA Menüsü -> Tercihler -> Ayarlar -> NVDA QR Kit** yolunu açın (veya `NVDA+Control+Shift+Q`, ardından `P` tuşlarına basın):

- **Varsayılan hata düzeltme düzeyi:** `L` (%7), `M` (%15, önerilen), `Q` (%25) veya `H` (%30).
- **Varsayılan modül ölçeği:** Modül başına 2 ile 40 piksel arası (varsayılan `10`).
- **Varsayılan sessiz bölge:** 0 ile 16 modül arası (varsayılan `4`, ISO asgari değeri).
- **Varsayılan görünüm ön ayarı:** Yerleşik veya kayıtlı özel ön ayar.
- **Oluşturulan QR kodlarını yerel olarak otomatik doğrula:** Varsayılan olarak açıktır; oluşturulan her PNG görüntüsünü `zxing-cpp` ile geri çözerek doğrular.
- **Hafif ilerleme tonları çal:** Varsayılan olarak açıktır; daha uzun taramalar ve katmanlı tuş kipi sırasında ölçülü ses tonları çalar.
- **Çözülecek en büyük görüntü dosyası boyutu (MB):** 1 ile 50 MB arası (varsayılan `20` MB; açılma bombası koruması 40 megapikselin üzerindeki görüntüleri de reddeder).
- **Kopyalanan gizli bilgileri panodan şu süre sonra otomatik temizle (saniye):** 0 ile 300 saniye arası (varsayılan `30`; kapatmak için `0` girin).
- **NVDA+Control+Shift+Q ile katmanlı Q tuşu komut kipini kullan:** Varsayılan olarak kapalıdır (Merkez doğrudan açılır).
- **Yerel QR geçmişini etkinleştir:** Varsayılan olarak kapalıdır (profil değişimlerinin gizliliği kazara değiştirmemesi için NVDA temel profilinde saklanır).
- **Saklanacak en fazla geçmiş öğe limiti:** 5 ile 200 öğe arası (varsayılan `30`).
- **Hassas kodları geçmişin dışında tut:** Varsayılan olarak açıktır.
- **Kayıtlı geçmişi şimdi temizle:** `history.json` dosyasını diskten hemen siler.

Tüm kullanıcı verileri (`favorites.json`, `presets.json` ve isteğe bağlı `history.json`) `<NVDA configPath>\nvdaQrKit\` klasöründe saklanır; bu da hem kurulu hem taşınabilir NVDA kopyalarıyla tam uyumluluk sağlar.

---

## 6. Sorun Giderme

- **"Görüntüde QR kodu bulunamadı":** QR kodunun kenarlardan kesilmediğinden ve temiz bir kenar boşluğuna (sessiz bölge) sahip olduğundan emin olun. Web sayfalarındaki küçük görüntüler için sayfayı yakınlaştırmayı (`Ctrl++`) ve pencereyi yeniden taramayı (`W`) deneyin.
- **Korumalı bir DRM uygulamasında pencere taraması hiçbir şey döndürmüyor:** Bazı korumalı video/bankacılık uygulamaları işletim sistemi pencere yakalamasını engeller. Panoya ekran görüntüsü alın veya QR görüntüsünü kaydedin ve `L` (pano) ya da `F` (dosya) ile okuyun.
- **Oluşturulan QR kodu yerel okunabilirlik doğrulamasından geçemedi:** Orta logo yüzdesini düşürün (%16–18 veya altında tutun), daha yüksek kontrastlı bir renk çifti seçin (hedef >= 4.5:1) veya kare modüllere geri dönün.
- **NVDA Güvenli Masaüstü (UAC / Kilit Ekranı):** Dosya iletişim kutuları, diske yazma, ekran yakalama ve harici tarayıcı başlatma işlemleri güvenlik nedeniyle Windows güvenli masaüstünde kasıtlı olarak devre dışıdır.

---

## 7. Lisans ve Üçüncü Taraf Katkıları

NVDA QR Kit, **GNU Genel Kamu Lisansı v2.0** (`COPYING.txt`) altında lisanslanmış özgür bir yazılımdır.

Pakete dahil edilen çevrimdışı çalışma zamanı kütüphaneleri (tam lisans bildirimleri `THIRD_PARTY_LICENSES.txt` dosyasındadır):
- **Segno 1.6.6** — BSD-3-Clause (saf Python ISO/IEC 18004 QR kodlayıcı).
- **zxing-cpp 3.2.3** — Apache-2.0 (çevrimdışı çoklu QR C++ kod çözücü).
- **Pillow 13.0.0** — MIT-CMU (çevrimdışı raster görüntü yükleme, EXIF düzeltme ve özel QR görselleştirme).
