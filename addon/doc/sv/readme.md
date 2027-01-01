# NVDA QR Kit — Användarhandbok

**Författare:** Melhym Quemel  
**Version:** 1.0.0  
**Kompatibilitet:** NVDA 2026.1 eller senare (64-bitars, Python 3.13+; testad upp till NVDA 2026.3.3)  
**Licens:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Översikt och garanti om 100 % offlinefunktion

**NVDA QR Kit** är en komplett, tillgänglig och **100 % offlinebaserad** QR-kodsverktygslåda för NVDA. Tillägget ger blinda och synskadade användare möjlighet att både säkert **läsa** QR-koder från filer, skärmbilder, urklipp eller aktiva fönster och **skapa** högkvalitativa, visuellt snygga och självverifierade QR-koder i PNG, SVG, Unicode-text eller Unicode-punktskrift — med fullständig icke-visuell återkoppling och noll internettrafik.

### Vad NVDA QR Kit garanterar

- **100 % offlinefunktion:** Varje generering, visuell återgivning, kontrastberäkning, EMV/CRC16-verifiering för Pix och QR-avkodning körs lokalt på din dator. Tillägget skickar aldrig någon text, bild, lösenord, länk eller användningsstatistik över nätverket.
- **Ingen automatisk körning:** Att läsa en QR-kod öppnar **aldrig** automatiskt en webbläsare, lokal fil, uppringare, e-postapp eller något systemkommando. Att trycka på `Enter` i resultatdialogrutan kopierar alltid texten — och öppnar aldrig en länk.
- **Integritet som standard:** Historiken är **inaktiverad som standard** (ingen `history.json`-fil skapas på disken om du inte själv aktiverar funktionen). Wi-Fi-lösenord och 2FA-hemligheter (`otpauth://`) döljs på skärmen, maskeras i tal, exkluderas från historiken som standard och skyddas genom valfri tidsstyrd rensning av urklipp.
- **Sanerad loggning:** Ingen QR-text, inga URL:er, lösenord, Pix-nycklar, urklippsinnehåll eller personliga filsökvägar skrivs någonsin till `nvda.log`.

### Ärliga begränsningar (vad NVDA QR Kit inte lovar)

- **Inte ett antivirusprogram eller nätbaserat nätfiskefilter:** Att bekräfta att en QR-länk använder `https://` visar att protokollet är krypterat och inte ett aktivt skriptschema, men kan inte garantera att målwebbplatsen är pålitlig. Kontrollera alltid den upplästa måldomänen innan du väljer att öppna en länk.
- **Offlinevalidering av Pix kontrollerar strukturen, inte bankdatabaser:** Att verifiera EMVCo TLV-strukturen och räkna om kontrollsumman CRC16-CCITT bevisar att Pix BR Code inte har skadats eller klippts av, men skickar inga förfrågningar till centralbanken (DICT) och verifierar inte mottagarens identitet online.
- **Kan inte isolera skadlig kod som redan körs i Windows:** Automatisk tidsstyrd rensning av urklipp minskar tidsfönstret under vilket kopierade hemligheter ligger kvar i urklipp, men kan inte stoppa skadlig programvara som redan övervakar Windows urklipp eller hårddisken.

---

## 2. Installation och krav

- **NVDA:** Version **2026.1** eller nyare (64-bitars Windows 10 eller Windows 11). Testad på **NVDA 2026.3.3**.
- **Beroenden:** Alla nödvändiga bibliotek (`Segno`, `zxing-cpp` och `Pillow`) är inkluderade lokalt i tilläggspaketet. Ingen internetanslutning, extern Python-installation eller Visual C++ 2013 Redistributable krävs.
- **Installation:** Installera från den officiella NVDA Add-on Store, eller öppna `.nvda-addon`-filen direkt medan NVDA körs och bekräfta dialogrutan.

---

## 3. Kortkommandon och kommandosparande design

NVDA QR Kit följer en strikt **enkelgenvägspolicy** för att undvika krockar med NVDA:s grundkommandon eller andra tillägg. I synnerhet binder NVDA QR Kit medvetet **aldrig** `NVDA+Control+Shift+R` eller `NVDA+Control+Shift+C`, eftersom ett oavsiktligt feltryck med Shift nära `NVDA+Control+R` (återställ konfiguration) eller `NVDA+Control+C` (spara konfiguration) är riskfyllt.

### Globalt standardkortkommando

| Kortkommando | Åtgärd |
| --- | --- |
| `NVDA+Control+Shift+Q` | Öppnar **NVDA QR Kit-hubben** (eller aktiverar lagrat Q-tangentkommandoläge om det är aktiverat i Inställningar). |

### Direkta enbokstavsgenvägar i Hubben

När du trycker på `NVDA+Control+Shift+Q` fångar NVDA QR Kit upp din aktuella kontext (aktivt fönster, markerad text, navigatorobjekt och om det finns en bild i urklipp) och öppnar Hubben direkt. I Hubben kan du navigera med `Tab` eller trycka direkt på en åtgärdsbokstav — vilket ger omedelbara tvåstegssekvenser som `NVDA+Control+Shift+Q` följt av `G` eller `L`:

| Tangent i Hubben | Åtgärd |
| --- | --- |
| `G` | Öppna dialogrutan **Generera QR-kod** (förifylld från markering, urklipp eller navigatorobjekt). |
| `F` | **Läs QR från fil** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Läs QR från urklipp** (fungerar med kopierade skärmbilder/bilder OCH bildfiler kopierade med `Ctrl+C` i Utforskaren). |
| `W` | **Skanna föregående fönster** (skannar det fönster som hade fokus precis innan Hubben öppnades; kompatibel med Skärmridå). |
| `S` | **Skanna hela skärmen** efter QR-koder. |
| `O` | **Skanna aktuellt navigatorobjekt** (dess avgränsningsruta) efter QR-koder. |
| `B` | Öppna dialogrutan **Satsvis skanning** (flera filer eller en mapp med valfria undermappar). |
| `C` | Öppna dialogrutan **Jämför två QR-koder**. |
| `V` | Öppna hanteraren för **Favoriter**. |
| `H` | Öppna dialogrutan **Historik** (visas när Historik är aktiverad i Inställningar). |
| `R` | **Upprepa senaste avkodade resultat** med tal. |
| `P` | Öppna **Inställningar för NVDA QR Kit** i NVDA-inställningar. |
| `Ctrl+V` | Läs omedelbart en QR-kod från urklipp. |
| `F1` | Öppna den här användarhandboken på ditt aktiva NVDA-språk. |
| `Esc` | Stäng Hubben och återför fokus till ditt föregående program. |

### Valfritt lagrat Q-tangentläge (utan Hubbfönster)

Om du föredrar ett fönsterlöst kommandolager i JAWS-stil utan att öppna Hubb-dialogrutan aktiverar du **Använd lagrat Q-tangentkommandoläge med NVDA+Control+Shift+Q** under **NVDA-menyn -> Inställningar -> Inställningar -> NVDA QR Kit**. När du sedan trycker `NVDA+Control+Shift+Q` spelas en kort hög ton och tillägget väntar i upp till 6 sekunder på en enskild bokstav (`Q` Hubben, `G` generera, `L` urklipp, `F` fil, `W` fönster, `S` skärm, `O` objekt, `B` satsvis skanning, `C` jämför, `V` favoriter, `H` historik, `R` upprepa, `P` inställningar eller `Esc` för att avbryta).

### Anpassa direkta kortkommandon

Varje enskilt kommando i NVDA QR Kit (inklusive snabbkommandon för **Generera snabbt en QR-kod från markerad text / urklipp / navigatorobjekt** och **Kopiera innehållet från den senast avkodade QR-koden till urklipp**) är registrerat utan standardgest under kategorin **NVDA QR Kit** i **NVDA-menyn -> Inställningar -> Inmatningsgester**, så att du när som helst kan tilldela personliga engångsgenvägar för dina favoritflöden.

### Vanliga kortkommandon i dialogrutor

| Kortkommando | Beteende |
| --- | --- |
| `Enter` | Aktiverar den **säkra standardknappen** (i Generera: **Generera QR**; i Avkodat QR-resultat: **Kopiera innehåll** — öppnar aldrig en länk!). |
| `Esc` | Stänger dialogrutan eller avbryter en pågående satsvis skanning. |
| `Ctrl+V` | (I Hubben och i Avkodat QR-resultat) Läser omedelbart en QR-bild eller bildfil från urklipp. |
| `Ctrl+Shift+C` | (I dialogrutan Generera) Kopierar den genererade PNG-bilden av QR-koden till urklipp. |
| `Ctrl+S` | (I dialogrutan Generera) Öppnar "Spara PNG-fil...". |
| `Ctrl+C` | (I listor: Avkodat QR-resultat, Favoriter, Historik) Kopierar det markerade objektets innehåll. |
| `Delete` | (I Favoriter och Historik) Tar bort det markerade objektet efter bekräftelse. |
| `F1` | Öppnar den här användarhandboken. |

---

## 4. Praktiska steg-för-steg-guider

### Exempel 1: Betala och ta emot med Pix (BR Code — 100 % offlineverifiering)

#### Läsa en Pix QR-kod på en webbplats, i en PDF eller från urklipp

1. Om en Pix QR-kod visas i din webbläsare eller PDF-läsare trycker du på `NVDA+Control+Shift+Q` följt av `W` (**Skanna föregående fönster**). Du kan också kopiera bilden (`Högerklicka -> Kopiera bild`) eller kopiera en bildfil i Utforskaren (`Ctrl+C`) och trycka på `NVDA+Control+Shift+Q`, följt av `L`.
2. NVDA läser upp en kortfattad, säker sammanfattning, till exempel:  
   `"1 QR-kod läst: Giltig Pix (Statisk), mottagare Padaria Central, belopp BRL 24.50. Öppnar detaljer."`
3. I dialogrutan **Avkodat QR-resultat** navigerar du med piltangenterna i **Strukturerad sammanfattning** för att granska:
   - **Validering:** `Giltig EMV-struktur, CRC16 verifierad` (eller en tydlig varning om kontrollsumman CRC16 är ogiltig eller skadad!).
   - **Pix-typ:** Statisk eller Dynamisk.
   - **Mottagare, Stad, Belopp, Pix-nyckel / Dynamisk URL och TxID.**
4. Tryck på `Enter` (**Kopiera innehåll**) eller `Alt+P` (**Kopiera Pix-kod (Kopiera och klistra in)**) för att kopiera den verifierade EMV-strängen till urklipp och klistra in den i din bankapp.

#### Skapa din egen statiska Pix QR-kod

1. Tryck på `NVDA+Control+Shift+Q`, följt av `G` för att öppna **Generera QR-kod**.
2. Välj **Statisk Pix (BR Code)** under **Innehållstyp**.
3. Fyll i de guidade fälten:
   - **Pix-nyckel:** CPF (11 siffror, kontrollsiffror verifieras), CNPJ (14 siffror), e-postadress, E.164-telefonnummer (`+5521999998888`) eller slumpmässig UUID-nyckel.
   - **Mottagarens namn** (normaliseras automatiskt till BACEN ASCII på högst 25 tecken) och **Stad** (högst 15 tecken).
   - **Belopp i BRL** (lämna tomt för öppet belopp) och valfritt **TxID** (standard är `***`).
4. Tryck på **Skapa innehåll från guidefält** (eller gå direkt till **Generera QR** med `Enter`). NVDA QR Kit beräknar exakt EMVCo TLV-sträng och CRC16-CCITT-kontrollsumma, genererar QR-bilden, avkodar den lokalt tillbaka med `zxing-cpp` för att säkerställa 100 % noggrannhet samt läser upp dimensioner och WCAG-kontrastförhållande.
5. Tryck på `Ctrl+Shift+C` för att kopiera QR-bilden, `Ctrl+S` för att spara PNG, `Alt+S` för att spara utskriftsklar SVG eller `Alt+V` för att spara den i **Favoriter** för snabb återanvändning.

---

### Exempel 2: Dela och läsa Wi-Fi-nätverk på ett säkert sätt

#### Läsa en Wi-Fi QR-kod utan att lösenordet läses upp högt

1. Skanna en Wi-Fi QR-bild från fil (`F`), urklipp (`L`) eller dra och släpp den på Hubben.
2. NVDA säger: `"1 QR-kod läst: Wi-Fi-nätverk Office_5G, säkerhet WPA. Lösenord dolt."` Lägg märke till att lösenordet **aldrig läses upp automatiskt**, vilket skyddar din integritet i delade utrymmen eller under röstsamtal.
3. I **Avkodat QR-resultat** maskeras lösenordet även i råinnehållet (`P:********`).
4. Tryck på `Alt+H` (**Kopiera nyckel/hemlighet**) för att endast kopiera Wi-Fi-lösenordet. NVDA meddelar:  
   `"Hemligheten kopierades till urklipp. Den rensas automatiskt om 30 sekunder."`
5. Klistra in lösenordet i Windows Wi-Fi-inställningar. Efter 30 sekunder (kan ställas in i Inställningar) kontrollerar NVDA QR Kit om lösenordet fortfarande ligger i urklipp och rensar det automatiskt.
6. Om du behöver läsa lösenordet tecken för tecken med tal eller punktskrift kryssar du i **Visa dold hemlighet på skärmen** (`Alt+D`).

#### Skapa en Wi-Fi QR-kod för gäster

1. Öppna **Generera QR-kod** (`NVDA+Control+Shift+Q`, sedan `G`).
2. Välj **Wi-Fi-nätverk** under **Innehållstyp**.
3. Ange **SSID**, välj **WPA/WPA2/WPA3**, **WEP** eller **Öppet**, ange lösenordet (maskerat fält) och kryssa vid behov i **Dolt nätverk**. Specialtecken (`;`, `:`, `,`, `\`, `"`) kodas automatiskt.
4. Tryck på `Enter` för att generera och verifiera, och spara sedan som PNG eller SVG för utskrift eller delning.

---

### Exempel 3: Skanna en Boleto-, 2FA- eller WhatsApp Web-QR direkt på skärmen

NVDA QR Kit kan fånga det aktiva fönstret via Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), vilket läser fönsterinnehållet **även när NVDA:s Skärmridå är aktiverad**:

1. Fokusera webbläsarfliken, bankportalen, WhatsApp Web, Discord eller PDF-dokumentet där QR-koden visas.
2. Tryck på `NVDA+Control+Shift+Q` och tryck sedan:
   - `W` för att skanna det **föregående aktiva fönstret** (rekommenderas för webbläsare och PDF-filer, fungerar med Skärmridå);
   - `S` för att skanna **hela skärmen**; eller
   - `O` för att bara skanna det **aktuella NVDA-navigatorobjektet** (perfekt när navigatormarkören står på en specifik bild).
3. Om flera QR-koder visas på samma skärm eller i samma dokument öppnas en lista i resultatdialogrutan som visar varje QR-kods **Typ**, **Sammanfattning**, **Position** (till exempel `Övre vänstra`, `Mitten`, `Nedre högra`) och **Säkerhet**-status. Använd uppåt-/nedåtpil i listan för att inspektera varje QR-kod utan att tappa fokus.

---

### Exempel 4: Överföra text eller länkar mellan dator och mobiltelefon

1. Markera valfri text eller webbadress i Anteckningar, Word eller din webbläsare (eller kopiera den till urklipp).
2. Tryck på `NVDA+Control+Shift+Q`, sedan `G`. Fältet **Innehåll** fylls automatiskt i från din markering (prioritetsordning: Markering -> Urklipp -> Navigatorobjekt).
3. Tryck på `Enter` för att generera och verifiera. Synskadade användare eller seende kollegor kan skanna förhandsgranskningen direkt, eller så trycker du `Ctrl+Shift+C` för att kopiera PNG-bilden och klistra in den i WhatsApp, Word eller e-post.
4. För ännu snabbare arbetsflöden med ett enda knapptryck kan du tilldela en personlig gest i **NVDA Inmatningsgester -> NVDA QR Kit** för **Generera snabbt en QR-kod från markerad text och kopiera bilden till urklipp**.

---

### Exempel 5: Upptäcka misstänkta länkar och skadliga QR-koder

Skadliga QR-koder ("quishing") försöker ofta köra skript, starta lokala Windows-hanterare, maskera domäner eller gömma sig bakom länkförkortare. NVDA QR Kit tillämpar en **fail-closed**-säkerhetspolicy:

- **Permanent blockerade (kan inte öppnas):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, lokala Windows-sökvägar (`C:\...`), UNC-nätverksresurser (`\\server\resurs`) och alla okända anpassade URI-scheman — även om de döljs med blandade versaler/gemener, tabbtecken eller blanksteg. Knappen **Öppna i webbläsare** inaktiveras med texten **"Öppning blockerad av säkerhetsskäl"**.
- **Förfalskningsvarningar lyfts fram tydligt:**
  - **Inbäddade inloggningsuppgifter (`https://minbank.se@scam.xyz`):** Varnar dig och visar den verkliga måldomänen (`scam.xyz`).
  - **Punycode / Homograf-IDN:er (`xn--...` eller blandade latinska + kyrilliska bokstäver):** Visar det bokstavliga punycode-värdnamnet och varnar för förväxlingsbara domäner.
  - **Osynliga tecken eller styrtecken för textriktning (`U+202E`):** Varnar uttryckligen om dolda styrtecken som vänder textriktningen upptäcks.
  - **URL-förkortare (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de` m.fl.):** Varnar om att den verkliga slutdestinationen inte kan kontrolleras offline.
  - **Okrypterad `http://`:** Varnar om att anslutningen inte använder HTTPS.
- **Uttrycklig öppning i två steg:** `Enter` kopierar alltid texten. För att öppna en tillåten `https://`- eller `http://`-länk trycker du på `Alt+W` (**Öppna i webbläsare...**), läser noga igenom bekräftelsedialogrutan som anger exakt **Schema**, **Måldomän** och eventuella varningar, och bekräftar med **Ja**.

---

### Exempel 6: Anpassad visuell stil, förinställningar och centrala logotyper (verifierade utan syn)

Blinda användare kan tryggt skapa visuellt tilltalande och profilerade QR-koder utan att behöva gissa om en kamera kan läsa dem:

1. Välj en **Utseendeförinställning** i **Generera QR-kod**:
   - **Standard med hög kontrast (High Contrast Standard):** Svart på vitt (21:1 WCAG-kontrast), ECC M, skala 10.
   - **Vektorutskrift (SVG) (Vector Print):** ECC Q, knivskarp vektorstil för trycksaker och dokument.
   - **Stor affisch (Large Poster):** Skala 24, tyst zon 6, hög upplösning för väggskyltar och affischer.
   - **Säker central logotyp (ECC H) (Safe Central Logo):** Mörk marinblå på vitt, rundade moduler och hörnmarkeringar, ECC H (30 % felåterställning).
   - **Synsvaghet (gult på svart) (Low Vision):** Mycket tydlig omvänd polaritet (19,6:1 kontrast).
2. Tryck på **Avancerade utseende- och felalternativ...** (`Alt+A`) för att anpassa:
   - **Felkorrigering (`L`, `M`, `Q`, `H`)**, **Skala (2–40 px/modul)**, **Tyst zon (0–16 moduler; varnar under ISO-minimum 4)**, **Fast version (Automatisk eller 1–40)** och **Explicit UTF-8 ECI**.
   - **Färger (hex):** Direkt visning av WCAG-kontrastförhållandet varnar om kontrasten faller under `4,5:1` eller om polariteten är omvänd.
   - **Modulform** (`Kvadratisk`, `Rundad`, `Prickar / Cirklar`, `Rombformade`) och **Stil på hörnmarkeringar** (`Kvadratisk`, `Rundad`, `Cirkulär`).
   - **Central logotyp:** Godkänner endast rasterbilder (`PNG`, `JPEG`, `BMP`, `WebP` — SVG-logotyper avvisas strikt av säkerhetsskäl). När en logotyp läggs till höjs felkorrigeringen automatiskt till **H (30 %)**, en skyddande bakgrundsmarginal läggs till, en varning visas över **18 %** täckning och en hård säkerhetsgräns på **22 %** upprätthålls.
3. Klicka på **Generera QR**. NVDA QR Kit kör en verklig lokal avkodningskontroll på den genererade PNG-bilden med `zxing-cpp` och skriver en objektiv rapport i **Sammanfattning av genererad bild**: godkänd/underkänd verifiering, exakta pixeldimensioner, QR-version, föreslagen utskriftsstorlek i centimeter vid 300 DPI, rekommenderat skanningsavstånd, kontrastförhållande och exakt täckningsgrad i procent för logotypen.
4. Klicka på **Spara egen förinställning...** (`Alt+E`) för att spara din egen färg- och stilkombination för framtida bruk.

---

### Exempel 7: Satsvis skanning av mappar och export av rapporter

1. Tryck på `NVDA+Control+Shift+Q`, följt av `B` för att öppna **Satsvis skanning** (eller dra och släpp flera bildfiler på Hubben).
2. Använd **Lägg till filer...** (`Alt+F`) eller **Välj mapp...** (`Alt+M`), och kryssa vid behov i **Inkludera undermappar** (`Alt+U`).
3. Tryck på **Starta satsvis skanning** (`Enter`). Bearbetningen körs i en bakgrundstråd så att NVDA aldrig fryser, och rapporterar förloppet med jämna mellanrum. Tryck på `Esc` eller **Avbryt skanning** (`Alt+A`) för att avbryta i förtid.
4. Bläddra i resultatlistan (`Alt+R`). Tryck på **Inspektera markerad** (`Alt+I`) för att öppna den fullständiga dialogrutan **Avkodat QR-resultat** för valfri fil.
5. Exportera hela satsrapporten som **TXT** (`Alt+T`), **CSV** (`Alt+C`) eller **JSON** (`Alt+J`). Känsliga lösenord och 2FA-hemligheter förblir maskerade i exporterade rapporter.

---

### Exempel 8: Jämföra två QR-koder

Vill du verifiera om ett tryckt klistermärke, en faktura eller en QR-kod som någon annan skickat stämmer överens med din officiella Pix-kod eller webbplats?

1. Tryck på `NVDA+Control+Shift+Q`, följt av `C` för att öppna **Jämför två QR-koder**.
2. För **QR 1** och **QR 2** väljer du valfri kombination av **Bildfil**, **Bild i urklipp**, **Sparad favorit** eller **Oformaterad text**.
3. Tryck på `Enter` (**Jämför QR-koder**). NVDA meddelar omedelbart om de är **Identiska** eller listar varje exakt skillnad — såsom ändrad URL-domän, förändrad Pix-mottagare, annan Pix-nyckel, ändrat belopp eller ogiltig CRC16!

---

### Exempel 9: Strukturerade guider och export till Unicode-text / punktskrift

Under **Generera QR-kod -> Innehållstyp** finns även strukturerade guider för:
- **Kontakt (vCard 3.0):** Namn, telefonnummer, e-postadress, organisation, webbplats, anteckning.
- **Plats (Geo):** Latitud, longitud och valfri platsetikett (`geo:`).
- **E-post (`mailto:`):** Mottagare, ämne och meddelandetext.
- **Telefonnummer (`tel:`)** och **SMS (`smsto:`)**.
- **Kalenderhändelse (`BEGIN:VEVENT`):** Titel, start-/sluttidsstämplar (`YYYYMMDD` eller `YYYYMMDDTHHMMSS`), plats, beskrivning.

När du har genererat en QR-kod kan du med **Exportera text / punktskrift...** (`Alt+X`) kopiera eller spara:
- **Unicode-halvblockstext** (`█`, `▀`, `▄`) för terminaler och rena textanteckningar.
- **Unicode-punktskrift (`U+2800`–`U+28FF`)** för taktil/pedagogisk utforskning eller punktskriftstryck. *Ärlig anmärkning: en vanlig 40-cellers punktskriftsskärm visar bara en rad åt gången och kan inte visa en hel tvådimensionell QR-matris samtidigt, och punktskriftstext ersätter inte heller en PNG/SVG-bild för mobilkameror.*

---

### Exempel 10: Favoriter och frivillig historik

- **Favoriter (`NVDA+Control+Shift+Q`, sedan `V`):** Spara aktivt QR-koder som du använder ofta (din Pix-kod, gäst-Wi-Fi, digitalt visitkort i vCard, webbplats). Generera på nytt med ett enda tryck på `Enter`, kopiera (`Ctrl+C`), byt namn (`Alt+B`), ta bort (`Delete`) eller säkerhetskopiera och flytta mellan datorer med **Exportera JSON...** (`Alt+X`) och **Importera JSON...** (`Alt+I`).
- **Historik (`NVDA+Control+Shift+Q`, sedan `H`):** Avstängd som standard. Aktivera den bara om du vill under **NVDA-inställningar -> NVDA QR Kit**. Känsliga Wi-Fi- och 2FA-koder exkluderas som standard, antalet sparade poster är begränsat (standard 30 objekt) och du kan radera all historik direkt via **Rensa all historik** eller när du stänger av inställningen.

---

## 5. Inställningsreferens

Öppna **NVDA-menyn -> Inställningar -> Inställningar -> NVDA QR Kit** (eller tryck på `NVDA+Control+Shift+Q`, följt av `P`):

- **Standardfelkorrigeringsnivå:** `L` (7 %), `M` (15 %, rekommenderas), `Q` (25 %) eller `H` (30 %).
- **Standardmodulskala:** 2 till 40 pixlar per modul (standard `10`).
- **Standardtyst zon:** 0 till 16 moduler (standard `4`, ISO-minimum).
- **Standardförinställning för utseende:** Inbyggd eller egen sparad förinställning.
- **Verifiera genererade QR-koder automatiskt lokalt:** Aktiverad som standard; återavkodar varje genererad PNG lokalt med `zxing-cpp`.
- **Spela diskreta förloppstoner:** Aktiverad som standard; spelar diskreta toner under längre skanningar och i det lagrade tangentläget.
- **Maximal bildfilsstorlek att avkoda (MB):** 1 till 50 MB (standard `20` MB; skyddet mot dekompressionsbomber avvisar även bilder över 40 megapixlar).
- **Rensa kopierade hemligheter från urklipp automatiskt efter (sekunder):** 0 till 300 sekunder (standard `30`; ange `0` för att inaktivera).
- **Använd lagrat Q-tangentkommandoläge med NVDA+Control+Shift+Q:** Inaktiverad som standard (Hubben öppnas direkt).
- **Aktivera lokal QR-historik:** Inaktiverad som standard (lagras i NVDA:s grundprofil så att profilbyten aldrig ändrar integritetsläget av misstag).
- **Högsta antal historikobjekt att behålla:** 5 till 200 objekt (standard `30`).
- **Exkludera känsliga koder (Wi-Fi-lösenord, 2FA) från historik:** Aktiverad som standard.
- **Rensa sparad historik nu:** Tar omedelbart bort `history.json` från disken.

All användardata (`favorites.json`, `presets.json` och frivillig `history.json`) lagras i `<NVDA configPath>\nvdaQrKit\`, vilket säkerställer full kompatibilitet med både installerade och portabla NVDA-kopior.

---

## 6. Felsökning

- **"Ingen QR-kod hittades i bilden":** Kontrollera att QR-koden inte är avskuren vid kanterna och att den har en tydlig kant (tyst zon). För små bilder på webbsidor kan du prova att zooma in på sidan (`Ctrl++`) och skanna fönstret igen (`W`).
- **Fönsterskanning ger inget resultat i en DRM-skyddad app:** Vissa skyddade video- och bankappar blockerar fönsterinfångning från operativsystemet. Ta en skärmbild till urklipp eller spara QR-bilden och läs den via `L` (urklipp) eller `F` (fil).
- **Genererad QR-kod klarade inte lokal läsbarhetsverifiering:** Minska den centrala logotypens täckningsgrad i procent (håll dig på eller under 16–18 %), välj en färgkombination med högre kontrast (sikta på >= 4,5:1) eller byt tillbaka till kvadratiska moduler.
- **NVDA Säkert skrivbord (UAC / Låsskärm):** Fildialogrutor, skrivning till disk, skärminfångning och start av externa webbläsare är avsiktligt inaktiverade på Windows säkra skrivbord av säkerhetsskäl.

---

## 7. Licens och tredjepartskomponenter

NVDA QR Kit är fri programvara licensierad under **GNU General Public License v2.0** (`COPYING.txt`).

Inkluderade offlinebibliotek vid körning (fullständiga licensmeddelanden i `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (ren Python-kodare för ISO/IEC 18004 QR).
- **zxing-cpp 3.2.3** — Apache-2.0 (offlinebaserad C++-avkodare för flera QR-koder).
- **Pillow 13.0.0** — MIT-CMU (offlineinläsning av rasterbilder, EXIF-korrigering och anpassad QR-rendering).
