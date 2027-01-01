# NVDA QR Kit — Gebruikershandleiding

**Auteur:** Melhym Quemel  
**Versie:** 1.0.0  
**Compatibiliteit:** NVDA 2026.1 of nieuwer (64-bits, Python 3.13+; getest tot en met NVDA 2026.3.3)  
**Licentie:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Overzicht en garantie van 100% offline werking

**NVDA QR Kit** is een complete, toegankelijke en **100% offline** QR-codetoolkit voor NVDA. De add-on stelt blinde en slechtziende gebruikers in staat om zowel veilig QR-codes te **lezen** uit bestanden, schermafbeeldingen, het klembord of actieve vensters, als hoogwaardige, visueel verzorgde en zelfgeverifieerde QR-codes te **maken** in PNG, SVG, Unicode-tekst of Unicode-braille — met volledige niet-visuele feedback en zonder enig internetverkeer.

### Wat NVDA QR Kit garandeert

- **100% offline werking:** Elke generatie, visuele weergave, contrastberekening, EMV/CRC16 Pix-verificatie en QR-decodering vindt volledig lokaal op uw computer plaats. De add-on verzendt nooit tekst, afbeeldingen, wachtwoorden, links of gebruiksstatistieken over het netwerk.
- **Geen automatische uitvoering:** Het lezen van een QR-code opent **nooit** automatisch een browser, lokaal bestand, belprogramma, e-mailclient of systeemopdracht. Drukken op `Enter` in het resultatendialoogvenster kopieert altijd de tekst — en opent nooit een link.
- **Privacy als standaard:** De geschiedenis is **standaard uitgeschakeld** (er bestaat geen bestand `history.json` op schijf tenzij u dit zelf inschakelt). Wi-Fi-wachtwoorden en 2FA-geheimen (`otpauth://`) worden op het scherm verborgen, in spraak gemaskeerd, standaard uitgesloten van de geschiedenis en beschermd door optioneel getimed wissen van het klembord.
- **Opgeschoonde logboekregistratie:** Er worden nooit QR-teksten, URL's, wachtwoorden, Pix-sleutels, klembordinhoud of persoonlijke bestandspaden weggeschreven naar `nvda.log`.

### Eerlijke beperkingen (wat NVDA QR Kit niet belooft)

- **Geen antivirus of online anti-phishingfilter:** Bevestigen dat een QR-link `https://` gebruikt bewijst dat het protocol versleuteld is en geen actief scriptschema is, maar garandeert niet dat de bestemmingswebsite betrouwbaar is. Controleer altijd het uitgesproken bestemmingsdomein voordat u ervoor kiest een link te openen.
- **Offline Pix-validatie controleert de structuur, niet bankdatabases:** Het verifiëren van de EMVCo TLV-structuur en het herberekenen van de CRC16-CCITT-controlesom bewijst dat de Pix BR Code niet beschadigd of afgekapt is, maar raadpleegt de Centrale Bank (DICT) niet en verifieert de identiteit van de ontvanger niet online.
- **Kan geen malware isoleren die al op Windows draait:** Het automatisch na verloop van tijd wissen van het klembord verkleint het tijdsvenster waarin gekopieerde geheimen op het klembord blijven staan, maar kan kwaadaardige software die uw Windows-klembord of schijf al bewaakt niet tegenhouden.

---

## 2. Installatie en vereisten

- **NVDA:** Versie **2026.1** of nieuwer (64-bits Windows 10 of Windows 11). Getest op **NVDA 2026.3.3**.
- **Afhankelijkheden:** Alle vereiste bibliotheken (`Segno`, `zxing-cpp` en `Pillow`) zijn lokaal gebundeld in het add-onpakket. Er is geen internetverbinding, externe Python-installatie of Visual C++ 2013-redistributable nodig.
- **Installatie:** Installeer via de officiële NVDA Add-on Store, of open het `.nvda-addon`-bestand rechtstreeks terwijl NVDA actief is en bevestig de vraag.

---

## 3. Sneltoetsen en spaarzaam toetsengebruik

NVDA QR Kit volgt een strikt **beleid met één enkele sneltoets** om conflicten met NVDA-kernopdrachten of andere add-ons te vermijden. In het bijzonder koppelt NVDA QR Kit bewust **nooit** `NVDA+Control+Shift+R` of `NVDA+Control+Shift+C`, omdat het per ongeluk indrukken van Shift nabij `NVDA+Control+R` (configuratie terugzetten) of `NVDA+Control+C` (configuratie opslaan) riskant is.

### Standaard globale sneltoets

| Sneltoets | Actie |
| --- | --- |
| `NVDA+Control+Shift+Q` | Opent de **NVDA QR Kit-Hub** (of activeert de gelaagde Q-toets-opdrachtmodus indien ingeschakeld in Instellingen). |

### Directe éénlettersneltoetsen in de Hub

Wanneer u op `NVDA+Control+Shift+Q` drukt, legt NVDA QR Kit uw huidige context vast (actieve venster, geselecteerde tekst, navigatorobject en klembordafbeeldingsstatus) en opent direct de Hub. In de Hub kunt u navigeren met `Tab` of direct op een actieletter drukken — zodat u razendsnelle tweestapsreeksen hebt zoals `NVDA+Control+Shift+Q` gevolgd door `G` of `L`:

| Toets in Hub | Actie |
| --- | --- |
| `G` | Opent het dialoogvenster **QR-code genereren** (vooraf ingevuld vanuit selectie, klembord of navigatorobject). |
| `F` | **QR lezen uit bestand** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **QR lezen van klembord** (werkt met gekopieerde schermafbeeldingen/afbeeldingen EN afbeeldingsbestanden gekopieerd met `Ctrl+C` in Verkenner). |
| `W` | **Vorig venster scannen** (scant het venster dat focus had vlak voordat de Hub werd geopend; compatibel met Schermgordijn). |
| `S` | **Volledige scherm scannen** op QR-codes. |
| `O` | Het begrenzingskader van het **huidige navigatorobject scannen** op QR-codes. |
| `B` | Opent het dialoogvenster **Batchscan** (meerdere bestanden of map met optionele submappen). |
| `C` | Opent het dialoogvenster **Twee QR-codes vergelijken**. |
| `V` | Opent het beheer voor **Favorieten**. |
| `H` | Opent het dialoogvenster **Geschiedenis** (zichtbaar wanneer Geschiedenis is ingeschakeld in Instellingen). |
| `R` | **Laatst gedecodeerde resultaat** hardop herhalen. |
| `P` | Opent **Voorkeuren van NVDA QR Kit** in de NVDA-instellingen. |
| `Ctrl+V` | Leest direct een QR-code van het klembord. |
| `F1` | Opent deze gebruikershandleiding in uw actieve NVDA-taal. |
| `Esc` | Sluit de Hub en geeft de focus terug aan uw vorige toepassing. |

### Optionele gelaagde Q-toetsmodus (zonder Hub-venster)

Als u de voorkeur geeft aan een vensterloze opdrachtlaag in JAWS-stijl zonder het Hub-dialoogvenster te openen, schakelt u **Gelaagde Q-toets-opdrachtmodus gebruiken bij NVDA+Control+Shift+Q** in via **NVDA-menu -> Voorkeuren -> Instellingen -> NVDA QR Kit**. Wanneer u vervolgens op `NVDA+Control+Shift+Q` drukt, klinkt een korte hoge toon en wacht de add-on maximaal 6 seconden op één enkele letter (`Q` Hub, `G` genereren, `L` klembord, `F` bestand, `W` venster, `S` scherm, `O` object, `B` batchscan, `C` vergelijken, `V` favorieten, `H` geschiedenis, `R` herhalen, `P` voorkeuren, of `Esc` om te annuleren).

### Directe sneltoetsen aanpassen

Elke afzonderlijke opdracht van NVDA QR Kit (inclusief direct **Snel een QR-code genereren uit selectie / klembord / navigatorobject** en **Inhoud van de laatst gedecodeerde QR-code naar het klembord kopiëren**) is zonder standaardhandeling geregistreerd onder de categorie **NVDA QR Kit** in **NVDA-menu -> Voorkeuren -> Invoerhandelingen**, zodat u op elk moment persoonlijke enkelvoudige sneltoetsen kunt toewijzen aan uw favoriete werkwijzen.

### Algemene sneltoetsen in dialoogvensters

| Sneltoets | Gedrag |
| --- | --- |
| `Enter` | Activeert de **veilige standaardknop** (in Genereren: **QR genereren**; in Gedecodeerd QR-resultaat: **Inhoud kopiëren** — opent nooit een link!). |
| `Esc` | Sluit het dialoogvenster of annuleert een lopende batchscan. |
| `Ctrl+V` | (In de Hub en in Gedecodeerd QR-resultaat) Leest direct een QR-afbeelding of -bestand van het klembord. |
| `Ctrl+Shift+C` | (In het dialoogvenster Genereren) Kopieert de gegenereerde PNG-afbeelding van de QR-code naar het klembord. |
| `Ctrl+S` | (In het dialoogvenster Genereren) Opent "PNG-bestand opslaan...". |
| `Ctrl+C` | (In lijsten: Gedecodeerd QR-resultaat, Favorieten, Geschiedenis) Kopieert de inhoud van het geselecteerde item. |
| `Delete` | (In Favorieten en Geschiedenis) Verwijdert het geselecteerde item na bevestiging. |
| `F1` | Opent deze handleiding. |

---

## 4. Praktische stapsgewijze handleidingen

### Voorbeeld 1: Betalen en ontvangen met Pix (BR Code — 100% offline verificatie)

#### Een Pix QR-code lezen op een website, in een PDF of vanaf het klembord

1. Als er een Pix QR-code wordt weergegeven in uw browser of PDF-lezer, drukt u op `NVDA+Control+Shift+Q` gevolgd door `W` (**Vorig venster scannen**). U kunt ook de afbeelding kopiëren (`Rechtermuisknop -> Afbeelding kopiëren`) of een afbeeldingsbestand in Verkenner kopiëren (`Ctrl+C`) en op `NVDA+Control+Shift+Q`, gevolgd door `L` drukken.
2. NVDA spreekt een beknopte, veilige samenvatting uit, bijvoorbeeld:  
   `"1 QR-code gelezen: Geldige Pix (Statisch), ontvanger Padaria Central, bedrag BRL 24.50. Details worden geopend."`
3. Gebruik in het dialoogvenster **Gedecodeerd QR-resultaat** de pijltoetsen in **Gestructureerde samenvatting** om het volgende te bekijken:
   - **Validatie:** `Geldige EMV-structuur, CRC16 geverifieerd` (of een duidelijke waarschuwing als de CRC16-controlesom ongeldig of beschadigd is!).
   - **Pix-type:** Statisch of Dynamisch.
   - **Ontvanger, Stad, Bedrag, Pix-sleutel / Dynamische URL en TxID.**
4. Druk op `Enter` (**Inhoud kopiëren**) of `Alt+P` (**Pix-code (Kopiëren en plakken) kopiëren**) om de geverifieerde EMV-tekenreeks naar uw klembord te kopiëren en in uw bankapp te plakken.

#### Uw eigen statische Pix QR-code maken

1. Druk op `NVDA+Control+Shift+Q`, gevolgd door `G` om **QR-code genereren** te openen.
2. Selecteer bij **Inhoudstype** de optie **Statische Pix (BR Code)**.
3. Vul de begeleide velden in:
   - **Pix-sleutel:** CPF (11 cijfers, controlecijfers worden geverifieerd), CNPJ (14 cijfers), e-mailadres, E.164-telefoonnummer (`+5521999998888`) of willekeurige UUID-sleutel.
   - **Naam van ontvanger** (automatisch genormaliseerd naar BACEN ASCII tot maximaal 25 tekens) en **Stad** (maximaal 15 tekens).
   - **Bedrag in BRL** (laat leeg voor een open bedrag) en optioneel **TxID** (standaard `***`).
4. Druk op **Inhoud opbouwen uit wizardvelden** (of ga direct naar **QR genereren** met `Enter`). NVDA QR Kit berekent de exacte EMVCo TLV-tekenreeks en CRC16-CCITT-controlesom, genereert de QR-afbeelding, decodeert deze lokaal terug met `zxing-cpp` om 100% nauwkeurigheid te garanderen en meldt de afmetingen en de WCAG-contrastverhouding.
5. Druk op `Ctrl+Shift+C` om de QR-afbeelding te kopiëren, `Ctrl+S` om PNG op te slaan, `Alt+S` om een drukklare SVG op te slaan, of `Alt+F` om deze op te slaan in **Favorieten** voor snel hergebruik.

---

### Voorbeeld 2: Wi-Fi-netwerken veilig delen en lezen

#### Een Wi-Fi QR-code lezen zonder het wachtwoord hardop te onthullen

1. Scan een Wi-Fi QR-afbeelding uit een bestand (`F`), vanaf het klembord (`L`), of sleep en zet het bestand neer op de Hub.
2. NVDA spreekt uit: `"1 QR-code gelezen: Wi-Fi-netwerk Office_5G, beveiliging WPA. Wachtwoord verborgen."` Merk op dat het wachtwoord **nooit automatisch wordt uitgesproken**, zodat uw privacy in gedeelde ruimtes of spraakgesprekken beschermd blijft.
3. In **Gedecodeerd QR-resultaat** wordt het wachtwoord ook in de onbewerkte inhoud gemaskeerd (`P:********`).
4. Druk op `Alt+H` (**Sleutel/geheim kopiëren**) om alleen het Wi-Fi-wachtwoord te kopiëren. NVDA meldt:  
   `"Geheim naar het klembord gekopieerd. Het wordt automatisch gewist over 30 seconden."`
5. Plak het wachtwoord in de Wi-Fi-instellingen van Windows. Na 30 seconden (aanpasbaar in Instellingen) controleert NVDA QR Kit of dat wachtwoord nog op uw klembord staat en wist het automatisch.
6. Als u het wachtwoord teken voor teken via spraak of braille moet lezen, schakelt u **Verborgen geheim op scherm tonen** (`Alt+G`) in.

#### Een Wi-Fi QR-code voor gasten maken

1. Open **QR-code genereren** (`NVDA+Control+Shift+Q`, daarna `G`).
2. Selecteer **Wi-Fi-netwerk** bij **Inhoudstype**.
3. Voer de **SSID** in, kies **WPA/WPA2/WPA3**, **WEP** of **Open**, voer het wachtwoord in (gemaskeerd veld) en vink optioneel **Verborgen netwerk** aan. Speciale tekens (`;`, `:`, `,`, `\`, `"`) worden automatisch geëscaped.
4. Druk op `Enter` om te genereren en te verifiëren, en sla vervolgens op als PNG of SVG om af te drukken of te delen.

---

### Voorbeeld 3: Een Boleto-, 2FA- of WhatsApp Web-QR rechtstreeks op het scherm scannen

NVDA QR Kit kan het actieve venster vastleggen met Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), waarmee vensterinhoud wordt gelezen **zelfs wanneer het Schermgordijn van NVDA is ingeschakeld**:

1. Zet de focus op het browsertabblad, bankportaal, WhatsApp Web, Discord of de PDF waarin de QR-code wordt weergegeven.
2. Druk op `NVDA+Control+Shift+Q` en druk daarna op:
   - `W` om het **vorige actieve venster** te scannen (aanbevolen voor browsers en PDF's, werkt met Schermgordijn);
   - `S` om het **volledige scherm** te scannen; of
   - `O` om alleen het **huidige NVDA-navigatorobject** te scannen (ideaal wanneer uw navigatorcursor op een specifieke afbeelding staat).
3. Als er meerdere QR-codes op hetzelfde scherm of in hetzelfde document staan, opent het resultatendialoogvenster een lijst met van elke QR-code het **Type**, de **Samenvatting**, de **Positie** (zoals `Linksboven`, `Midden`, `Rechtsonder`) en de **Beveiliging**-status. Gebruik de pijltoetsen Omhoog/Omlaag in de lijst om elke QR-code te inspecteren zonder de focus te verliezen.

---

### Voorbeeld 4: Tekst of links overzetten tussen computer en smartphone

1. Selecteer willekeurige tekst of een URL in Kladblok, Word of uw browser (of kopieer deze naar het klembord).
2. Druk op `NVDA+Control+Shift+Q`, gevolgd door `G`. Het veld **Inhoud** wordt automatisch vooraf ingevuld vanuit uw selectie (volgorde van prioriteit: Selectie -> Klembord -> Navigatorobject).
3. Druk op `Enter` om te genereren en te verifiëren. Slechtziende gebruikers of ziende collega's kunnen de visuele voorvertoning rechtstreeks scannen, of u drukt op `Ctrl+Shift+C` om de PNG-bitmap te kopiëren en te plakken in WhatsApp, Word of e-mail.
4. Voor nog snellere werkwijzen met één toetscombinatie kunt u in **NVDA Invoerhandelingen -> NVDA QR Kit** een persoonlijke sneltoets toewijzen aan **Snel een QR-code genereren uit geselecteerde tekst en de afbeelding naar het klembord kopiëren**.

---

### Voorbeeld 5: Verdachte links en kwaadaardige QR-codes herkennen

Kwaadaardige QR-codes ("quishing") proberen vaak scripts uit te voeren, lokale Windows-handlers te starten, domeinen te vermommen of zich achter linkverkorters te verbergen. NVDA QR Kit hanteert een **fail-closed** beveiligingsbeleid:

- **Permanent geblokkeerd (kan niet worden geopend):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, lokale Windows-paden (`C:\...`), UNC-netwerkshares (`\\server\share`) en elk onbekend aangepast URI-schema — zelfs wanneer gemaskeerd met wisselende hoofdletters, tabs of spaties. De knop **Openen in browser** wordt uitgeschakeld met de tekst **"Openen geblokkeerd om veiligheidsredenen"**.
- **Waarschuwingen voor spoofing duidelijk uitgelicht:**
  - **Ingesloten aanmeldgegevens (`https://mijnbank.nl@scam.xyz`):** Waarschuwt u en toont het werkelijke bestemmingsdomein (`scam.xyz`).
  - **Punycode / Homograaf-IDN's (`xn--...` of gemengde Latijnse + Cyrillische letters):** Toont de letterlijke punycode-hostnaam en waarschuwt voor op elkaar lijkende domeinen.
  - **Onzichtbare of bidirectionele stuurtekens (`U+202E`):** Waarschuwt expliciet dat verborgen stuurtekens voor tekstomkering zijn aangetroffen.
  - **URL-verkorters (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, enz.):** Waarschuwt dat de werkelijke eindbestemming niet offline kan worden gecontroleerd.
  - **Onversleutelde `http://`:** Waarschuwt dat de verbinding geen HTTPS is.
- **Expliciet openen in twee stappen:** Drukken op `Enter` kopieert altijd de tekst. Om een toegestane `https://`- of `http://`-link te openen, drukt u op `Alt+O` (**Openen in browser...**), controleert u zorgvuldig het bevestigingsvenster waarin het exacte **Schema**, het **Bestemmingsdomein** en eventuele waarschuwingen worden aangekondigd, en bevestigt u met **Ja**.

---

### Voorbeeld 6: Aangepaste visuele vormgeving, voorinstellingen en centrale logo's (geverifieerd zonder zicht)

Blinde gebruikers kunnen vol vertrouwen visueel aantrekkelijke QR-codes in huisstijl maken zonder te hoeven raden of een camera ze kan scannen:

1. Kies in **QR-code genereren** een **Weergavevoorinstelling**:
   - **Standaard hoog contrast (High Contrast Standard):** Zwart op wit (21:1 WCAG-contrast), ECC M, schaal 10.
   - **Vectorafdruk (SVG) (Vector Print):** ECC Q, haarscherpe vectorstijl voor gedrukte documenten.
   - **Grote poster (Large Poster):** Schaal 24, rustzone 6, hoge resolutie voor muurposters.
   - **Veilig centraal logo (ECC H) (Safe Central Logo):** Donker marineblauw op wit, afgeronde modules en hoekmarkeringen, ECC H (30% foutherstel).
   - **Slechtziendheid (geel op zwart) (Low Vision):** Goed zichtbare omgekeerde polariteit (19,6:1 contrast).
2. Druk op **Geavanceerde weergave- en foutopties...** (`Alt+A`) om het volgende aan te passen:
   - **Foutcorrectie (`L`, `M`, `Q`, `H`)**, **Schaal (2–40 px/module)**, **Rustzone (0–16 modules; waarschuwt onder het ISO-minimum van 4)**, **Vaste versie (Automatisch of 1–40)** en **Expliciete UTF-8 ECI**.
   - **Kleuren (hex):** Live weergave van de WCAG-contrastverhouding waarschuwt als het contrast onder `4,5:1` zakt of als de polariteit is omgekeerd.
   - **Modulevorm** (`Vierkant`, `Afgerond`, `Stippen / Cirkels`, `Ruiten`) en **Stijl van hoekmarkeringen** (`Vierkant`, `Afgerond`, `Cirkelvormig`).
   - **Centraal logo:** Accepteert uitsluitend rasterafbeeldingen (`PNG`, `JPEG`, `BMP`, `WebP` — SVG-logo's worden om veiligheidsredenen strikt geweigerd). Het toevoegen van een logo verhoogt de foutcorrectie automatisch naar **H (30%)**, voegt een beschermende achtergrondmarge toe, waarschuwt boven **18%** dekking en dwingt een harde veiligheidslimiet van **22%** af.
3. Klik op **QR genereren**. NVDA QR Kit voert een echte lokale decoderingscontrole uit op de gerenderde PNG met `zxing-cpp` en schrijft een objectief rapport in **Samenvatting van gegenereerde afbeelding**: resultaat van de verificatie (geslaagd/mislukt), exacte pixelafmetingen, QR-versie, aanbevolen afdrukformaat in centimeters bij 300 DPI, aanbevolen scanafstand, contrastverhouding en exact dekkingspercentage van het logo.
4. Klik op **Aangepaste voorinstelling opslaan...** (`Alt+P`) om uw eigen kleur-/stijlcombinatie op te slaan voor toekomstig gebruik.

---

### Voorbeeld 7: Mappen batchgewijs scannen en rapporten exporteren

1. Druk op `NVDA+Control+Shift+Q`, gevolgd door `B` om **Batchscan** te openen (of sleep meerdere afbeeldingsbestanden naar de Hub).
2. Gebruik **Bestanden toevoegen...** (`Alt+B`) of **Map selecteren...** (`Alt+M`), en vink optioneel **Submappen opnemen** (`Alt+O`) aan.
3. Druk op **Batchscan starten** (`Enter`). De verwerking draait op een achtergrondthread zodat NVDA nooit vastloopt, en meldt periodiek de voortgang. Druk op `Esc` of **Scan annuleren** (`Alt+A`) om vroegtijdig te stoppen.
4. Blader door de resultatenlijst (`Alt+R`). Druk op **Geselecteerde inspecteren** (`Alt+I`) om het volledige dialoogvenster **Gedecodeerd QR-resultaat** van elk bestand te openen.
5. Exporteer het volledige batchrapport als **TXT** (`Alt+T`), **CSV** (`Alt+C`) of **JSON** (`Alt+J`). Gevoelige wachtwoorden en 2FA-geheimen blijven gemaskeerd in geëxporteerde rapporten.

---

### Voorbeeld 8: Twee QR-codes vergelijken

Wilt u controleren of een gedrukte sticker, factuur of een QR-code die iemand u heeft gestuurd overeenkomt met uw officiële Pix-code of website?

1. Druk op `NVDA+Control+Shift+Q`, gevolgd door `C` om **Twee QR-codes vergelijken** te openen.
2. Kies voor **QR 1** en **QR 2** een willekeurige combinatie van **Afbeeldingsbestand**, **Klembordafbeelding**, **Opgeslagen favoriet** of **Onbewerkte tekst**.
3. Druk op `Enter` (**QR's vergelijken**). NVDA meldt onmiddellijk of ze **Identiek** zijn of somt elk exact verschil op — zoals een gewijzigd URL-domein, een aangepaste Pix-ontvanger, een andere Pix-sleutel, een gewijzigd bedrag of een ongeldige CRC16!

---

### Voorbeeld 9: Gestructureerde wizards en export als Unicode-tekst / braille

In **QR-code genereren -> Inhoudstype** beschikt u daarnaast over begeleide wizards voor:
- **Contactpersoon (vCard 3.0):** Naam, telefoonnummer, e-mailadres, organisatie, website, notitie.
- **Locatie (Geo):** Breedtegraad, lengtegraad en optioneel plaatslabel (`geo:`).
- **E-mail (`mailto:`):** Ontvanger, onderwerp en berichttekst.
- **Telefoonnummer (`tel:`)** en **Sms-bericht (`smsto:`)**.
- **Agenda-afspraak (`BEGIN:VEVENT`):** Titel, begin-/eindtijdstempels (`JJJJMMDD` of `JJJJMMDDTUUMMSS`), locatie, beschrijving.

Na het genereren van een QR-code kunt u via **Tekst / Braille exporteren...** (`Alt+B`) het volgende kopiëren of opslaan:
- **Unicode-halfbloktekst** (`█`, `▀`, `▄`) voor terminals en notities in platte tekst.
- **Unicode-braille (`U+2800`–`U+28FF`)** voor tactiele/educatieve verkenning of brailleprinten. *Eerlijke opmerking: een standaard brailleleesregel van 40 cellen toont slechts één regel tegelijk en kan geen volledige 2D-QR-matrix tegelijkertijd weergeven, en brailletekst vervangt evenmin een PNG/SVG-afbeelding voor smartphonecamera's.*

---

### Voorbeeld 10: Favorieten en opt-in geschiedenis

- **Favorieten (`NVDA+Control+Shift+Q`, daarna `V`):** Sla veelgebruikte QR-codes expliciet op (uw Pix, gasten-Wi-Fi-netwerk, zakelijke vCard, website). Genereer opnieuw met één druk op `Enter`, kopieer (`Ctrl+C`), wijzig de naam (`Alt+W`), verwijder (`Delete`), of maak een back-up en zet gegevens over naar andere computers met **JSON exporteren...** (`Alt+X`) en **JSON importeren...** (`Alt+I`).
- **Geschiedenis (`NVDA+Control+Shift+Q`, daarna `H`):** Standaard uitgeschakeld. Schakel deze alleen in als u dat wenst via **NVDA-instellingen -> NVDA QR Kit**. Gevoelige Wi-Fi- en 2FA-codes worden standaard uitgesloten, de bewaarlimiet is begrensd (standaard 30 items) en u kunt alle geschiedenis onmiddellijk wissen via **Alle geschiedenis wissen** of wanneer u de instelling uitschakelt.

---

## 5. Overzicht van instellingen

Open **NVDA-menu -> Voorkeuren -> Instellingen -> NVDA QR Kit** (of druk op `NVDA+Control+Shift+Q`, gevolgd door `P`):

- **Standaard foutcorrectieniveau:** `L` (7%), `M` (15%, aanbevolen), `Q` (25%) of `H` (30%).
- **Standaard moduleschaal:** 2 tot 40 pixels per module (standaard `10`).
- **Standaard rustzone:** 0 tot 16 modules (standaard `4`, ISO-minimum).
- **Standaard weergavevoorinstelling:** Ingebouwde of zelf opgeslagen voorinstelling.
- **Gegenereerde QR-codes automatisch lokaal verifiëren:** Standaard ingeschakeld; decodeert elke gegenereerde PNG lokaal terug met `zxing-cpp`.
- **Subtiele voortgangstonen afspelen:** Standaard ingeschakeld; speelt discrete tonen af tijdens langere scans en in de gelaagde toetsmodus.
- **Maximale afbeeldingsbestandsgrootte voor decodering (MB):** 1 tot 50 MB (standaard `20` MB; de beveiliging tegen decompressiebommen weigert bovendien afbeeldingen boven 40 megapixels).
- **Gekopieerde geheimen automatisch van klembord wissen na (seconden):** 0 tot 300 seconden (standaard `30`; stel `0` in om uit te schakelen).
- **Gelaagde Q-toets-opdrachtmodus gebruiken bij NVDA+Control+Shift+Q:** Standaard uitgeschakeld (de Hub opent direct).
- **Lokale QR-geschiedenis inschakelen:** Standaard uitgeschakeld (opgeslagen in het NVDA-basisprofiel zodat profielwisselingen de privacy nooit onbedoeld veranderen).
- **Maximaal aantal te bewaren geschiedenisitems:** 5 tot 200 items (standaard `30`).
- **Gevoelige codes (Wi-Fi-wachtwoorden, 2FA) uitsluiten van geschiedenis:** Standaard ingeschakeld.
- **Opgeslagen geschiedenis nu wissen:** Verwijdert `history.json` onmiddellijk van schijf.

Alle gebruikersgegevens (`favorites.json`, `presets.json` en opt-in `history.json`) worden opgeslagen in `<NVDA configPath>\nvdaQrKit\`, wat volledige compatibiliteit garandeert met zowel geïnstalleerde als draagbare NVDA-kopieën.

---

## 6. Probleemoplossing

- **"Geen QR-code gevonden in de afbeelding":** Controleer of de QR-code niet aan de randen is afgesneden en een duidelijke witte rand (rustzone) heeft. Probeer bij kleine afbeeldingen op webpagina's de pagina in te zoomen (`Ctrl++`) en het venster opnieuw te scannen (`W`).
- **Vensterscan levert niets op in een met DRM beveiligde app:** Sommige beveiligde video- of bankapps blokkeren vensteropname door het besturingssysteem. Maak een schermafbeelding naar het klembord of sla de QR-afbeelding op en lees deze via `L` (klembord) of `F` (bestand).
- **Gegenereerde QR-code is niet geslaagd voor de lokale leesbaarheidsverificatie:** Verlaag het dekkingspercentage van het centrale logo (blijf op of onder 16–18%), kies een kleurencombinatie met een hoger contrast (streef naar >= 4,5:1) of schakel terug naar vierkante modules.
- **NVDA Beveiligd bureaublad (UAC / Vergrendelscherm):** Bestandsdialoogvensters, schijfschrijfbewerkingen, schermopnamen en het starten van externe browsers zijn om veiligheidsredenen bewust uitgeschakeld op het beveiligde bureaublad van Windows.

---

## 7. Licentie en vermelding van derden

NVDA QR Kit is vrije software onder de licentie **GNU General Public License v2.0** (`COPYING.txt`).

Gebundelde offline runtimebibliotheken (volledige licentievermeldingen in `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (pure Python ISO/IEC 18004 QR-codeerder).
- **zxing-cpp 3.2.3** — Apache-2.0 (offline multi-QR C++-decodeerder).
- **Pillow 13.0.0** — MIT-CMU (offline laden van rasterafbeeldingen, EXIF-correctie en aangepaste QR-rendering).
