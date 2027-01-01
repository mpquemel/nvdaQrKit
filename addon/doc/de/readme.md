# NVDA QR Kit — Benutzerhandbuch

**Autor:** Melhym Quemel  
**Version:** 1.0.0  
**Kompatibilität:** NVDA 2026.1 oder neuer (64-Bit, Python 3.13+; getestet bis NVDA 2026.3.3)  
**Lizenz:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Überblick und 100-%-Offline-Garantie

**NVDA QR Kit** ist ein vollständiges, barrierefreies und **zu 100 % offline arbeitendes** QR-Code-Werkzeugpaket für NVDA. Es ermöglicht blinden und sehbehinderten Nutzern sowohl das sichere **Lesen** von QR-Codes aus Dateien, Screenshots, der Zwischenablage oder aktiven Fenstern als auch das **Erstellen** hochwertiger, visuell ansprechender und selbstgeprüfter QR-Codes in den Formaten PNG, SVG, Unicode-Text oder Unicode-Braille – mit vollständigem nicht-visuellem Feedback und ganz ohne Internetverkehr.

### Was NVDA QR Kit garantiert

- **100 % Offline-Betrieb:** Jeder Schritt der Generierung, visuellen Darstellung, Kontrastberechnung, EMV/CRC16-Pix-Prüfung und QR-Dekodierung erfolgt lokal auf Ihrem Computer. Die Erweiterung überträgt niemals Texte, Bilder, Passwörter, Links oder Nutzungsstatistiken über das Netzwerk.
- **Keine automatische Ausführung:** Das Lesen eines QR-Codes öffnet **niemals** automatisch einen Browser, eine lokale Datei, eine Telefon- oder E-Mail-App oder einen Systembefehl. Das Drücken von `Eingabetaste` (`Enter`) im Ergebnisdialog kopiert immer den Text – niemals öffnet es einen Link.
- **Datenschutz als Standard:** Der Verlauf ist **standardmäßig deaktiviert** (es existiert keine Datei `history.json` auf der Festplatte, sofern Sie ihn nicht ausdrücklich einschalten). WLAN-Passwörter (Wi-Fi) und 2FA-Geheimnisse (`otpauth://`) werden auf dem Bildschirm verborgen, in der Sprachausgabe maskiert, standardmäßig vom Verlauf ausgeschlossen und optional durch zeitgesteuertes Leeren der Zwischenablage geschützt.
- **Bereinigte Protokollierung:** Weder QR-Texte noch URLs, Passwörter, Pix-Schlüssel, Inhalte der Zwischenablage oder persönliche Dateipfade werden jemals in `nvda.log` geschrieben.

### Ehrliche Grenzen (was NVDA QR Kit nicht verspricht)

- **Kein Virenschutz und kein Online-Anti-Phishing-Filter:** Die Bestätigung, dass ein QR-Link `https://` verwendet, belegt zwar, dass das Protokoll verschlüsselt und kein aktives Skript-Schema ist, garantiert aber nicht, dass die Zielwebsite vertrauenswürdig ist. Prüfen Sie vor dem Öffnen eines Links stets sorgfältig die angesagte Zieldomain.
- **Die Offline-Pix-Validierung prüft die Struktur, nicht Bankdatenbanken:** Die Prüfung der EMVCo-TLV-Struktur und die Neuberechnung der CRC16-CCITT-Prüfsumme bestätigen, dass der Pix BR Code nicht beschädigt oder abgeschnitten wurde, fragen jedoch weder die Zentralbank (DICT) ab noch überprüfen sie online die Identität des Empfängers.
- **Bereits auf Windows laufende Schadsoftware lässt sich nicht isolieren:** Das zeitgesteuerte automatische Leeren der Zwischenablage verkürzt das Zeitfenster, in dem kopierte Geheimnisse in der Zwischenablage verbleiben, kann aber Schadprogramme nicht stoppen, die bereits Ihre Windows-Zwischenablage oder Festplatte überwachen.

---

## 2. Installation und Systemanforderungen

- **NVDA:** Version **2026.1** oder neuer (64-Bit-Windows 10 oder Windows 11). Getestet mit **NVDA 2026.3.3**.
- **Abhängigkeiten:** Alle benötigten Bibliotheken (`Segno`, `zxing-cpp` und `Pillow`) sind lokal im Erweiterungspaket enthalten. Es sind weder eine Internetverbindung noch eine externe Python-Installation oder Visual C++ 2013 Redistributable erforderlich.
- **Installation:** Installieren Sie die Erweiterung über den offiziellen NVDA Add-on Store oder öffnen Sie die `.nvda-addon`-Datei direkt bei laufendem NVDA und bestätigen Sie die Rückfrage.

---

## 3. Tastaturbefehle und Befehlsökonomie

NVDA QR Kit verfolgt eine strikte **Einzelkurzbefehl-Strategie**, um Kollisionen mit NVDA-Kernbefehlen oder anderen Erweiterungen zu vermeiden. Insbesondere belegt NVDA QR Kit absichtlich **niemals** `NVDA+Control+Shift+R` oder `NVDA+Control+Shift+C`, da ein Vertippen der Umschalttaste in der Nähe von `NVDA+Control+R` (Konfiguration zurücksetzen) oder `NVDA+Control+C` (Konfiguration speichern) riskant wäre.

### Globaler Standard-Kurzbefehl

| Kurzbefehl | Aktion |
| --- | --- |
| `NVDA+Control+Shift+Q` | Öffnet den **NVDA QR Kit Hub** (oder aktiviert den Ebenen-Befehlsmodus mit Taste Q, sofern in den Einstellungen eingeschaltet). |

### Direkte Einzelbuchstaben-Kurzbefehle im Hub

Wenn Sie `NVDA+Control+Shift+Q` drücken, erfasst NVDA QR Kit Ihren aktuellen Kontext (aktives Fenster, markierter Text, Navigator-Objekt und Bildstatus der Zwischenablage) und öffnet sofort den Hub. Im Hub können Sie mit `Tab` navigieren oder direkt einen Aktionsbuchstaben drücken – so erhalten Sie schnelle Zweischritt-Sequenzen wie `NVDA+Control+Shift+Q` gefolgt von `G` oder `L`:

| Taste im Hub | Aktion |
| --- | --- |
| `G` | Dialog **QR-Code generieren** öffnen (vorausgefüllt aus Auswahl, Zwischenablage oder Navigator-Objekt). |
| `F` | **QR-Code aus Datei lesen** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **QR-Code aus Zwischenablage lesen** (funktioniert sowohl mit kopierten Screenshots/Bildern ALS AUCH mit im Datei-Explorer per `Ctrl+C` kopierten Bilddateien). |
| `W` | **Vorheriges Fenster scannen** (scannt das Fenster, das unmittelbar vor dem Öffnen des Hubs den Fokus hatte; kompatibel mit dem Bildschirmvorhang). |
| `S` | **Gesamten Bildschirm scannen** nach QR-Codes. |
| `O` | **Aktuelles Navigator-Objekt scannen** (dessen sichtbaren Bildschirmausschnitt) nach QR-Codes. |
| `B` | Dialog **Stapelscan** öffnen (mehrere Dateien oder Ordner mit optionalen Unterordnern). |
| `C` | Dialog **Zwei QR-Codes vergleichen** öffnen. |
| `V` | **Favoriten**-Verwaltung öffnen. |
| `H` | Dialog **Verlauf** öffnen (sichtbar, wenn der Verlauf in den Einstellungen aktiviert ist). |
| `R` | **Letztes dekodiertes Ergebnis** laut wiederholen. |
| `P` | **Einstellungen von NVDA QR Kit** in den NVDA-Einstellungen öffnen. |
| `Ctrl+V` | Sofort einen QR-Code aus der Zwischenablage lesen. |
| `F1` | Dieses Benutzerhandbuch in Ihrer aktiven NVDA-Sprache öffnen. |
| `Esc` | Den Hub schließen und den Fokus an die vorherige Anwendung zurückgeben. |

### Optionaler Ebenen-Befehlsmodus mit Taste Q (ohne Hub-Fenster)

Wenn Sie eine fensterlose Befehls-Ebene im JAWS-Stil bevorzugen, ohne den Hub-Dialog zu öffnen, aktivieren Sie **Ebenen-Befehlsmodus mit Taste Q bei NVDA+Control+Shift+Q verwenden** unter **NVDA-Menü -> Optionen -> Einstellungen -> NVDA QR Kit**. Beim Drücken von `NVDA+Control+Shift+Q` ertönt dann ein kurzer hoher Ton, und NVDA wartet bis zu 6 Sekunden auf einen einzelnen Buchstaben (`Q` Hub, `G` generieren, `L` Zwischenablage, `F` Datei, `W` Fenster, `S` Bildschirm, `O` Objekt, `B` Stapelscan, `C` vergleichen, `V` Favoriten, `H` Verlauf, `R` wiederholen, `P` Einstellungen oder `Esc` zum Abbrechen).

### Direkte Kurzbefehle individuell anpassen

Jeder einzelne Befehl von NVDA QR Kit (einschließlich **Schnell einen QR-Code aus dem markierten Text / der Zwischenablage / dem Navigator-Objekt generieren** und **Inhalt des zuletzt dekodierten QR-Codes in die Zwischenablage kopieren**) ist ohne Standard-Tastenbefehl in der Kategorie **NVDA QR Kit** unter **NVDA-Menü -> Optionen -> Tastenbefehle** registriert. So können Sie jederzeit persönliche Direkttasten für Ihre bevorzugten Arbeitsabläufe festlegen.

### Gemeinsame Dialog-Kurzbefehle

| Kurzbefehl | Verhalten |
| --- | --- |
| `Enter` | Löst die **sichere Standardschaltfläche** aus (im Dialog Generieren: **QR-Code generieren**; im Ergebnisdialog: **Inhalt kopieren** – öffnet niemals einen Link!). |
| `Esc` | Schließt den Dialog oder bricht einen laufenden Stapelscan ab. |
| `Ctrl+V` | (Im Hub und im Ergebnisdialog) Liest sofort ein QR-Bild oder eine kopierte Bilddatei aus der Zwischenablage. |
| `Ctrl+Shift+C` | (Im Dialog Generieren) Kopiert das erzeugte QR-PNG-Bild in die Zwischenablage. |
| `Ctrl+S` | (Im Dialog Generieren) Öffnet „PNG-Datei speichern...“. |
| `Ctrl+C` | (In Listen: Dekodierte Ergebnisse, Favoriten, Verlauf) Kopiert den Inhalt des ausgewählten Eintrags. |
| `Entf` (`Delete`) | (In Favoriten und Verlauf) Löscht den ausgewählten Eintrag nach Bestätigung. |
| `F1` | Öffnet dieses Benutzerhandbuch. |

---

## 4. Praktische Schritt-für-Schritt-Anleitungen

### Beispiel 1: Mit Pix bezahlen und Geld empfangen (BR Code — 100 % Offline-Prüfung)

#### Einen Pix-QR-Code auf einer Website, in einem PDF oder aus der Zwischenablage lesen

1. Wenn in Ihrem Browser oder PDF-Betrachter ein Pix-QR-Code angezeigt wird, drücken Sie `NVDA+Control+Shift+Q` gefolgt von `W` (**Vorheriges Fenster scannen**). Alternativ kopieren Sie das Bild (`Rechtsklick -> Bild kopieren`) oder kopieren eine Bilddatei im Datei-Explorer (`Ctrl+C`) und drücken `NVDA+Control+Shift+Q`, dann `L`.
2. NVDA sagt eine knappe, sichere Zusammenfassung an, zum Beispiel:  
   `„1 QR-Code gelesen: Gültiger Pix (Statisch), Empfänger Padaria Central, Betrag BRL 24.50. Details werden geöffnet.“`
3. Navigieren Sie im Dialog **Dekodiertes QR-Ergebnis** mit den Pfeiltasten durch die **Strukturierte Zusammenfassung**, um Folgendes zu prüfen:
   - **Validierung:** gültige EMV-Struktur und bestätigte CRC16-Prüfsumme (oder eine ausdrückliche Warnung, falls die CRC16-Prüfsumme ungültig oder beschädigt ist!).
   - **Pix-Typ:** Statisch oder Dynamisch.
   - **Empfänger, Stadt, Betrag, Pix-Schlüssel / dynamische URL und TxID.**
4. Drücken Sie `Enter` (**Inhalt kopieren**) oder `Alt+P` (**Pix Copy and Paste kopieren**), um die geprüfte EMV-Zeichenkette in die Zwischenablage zu kopieren und in Ihre Banking-App einzufügen.

#### Ihren eigenen statischen Pix-QR-Code erstellen

1. Drücken Sie `NVDA+Control+Shift+Q` und danach `G`, um **QR-Code generieren** zu öffnen.
2. Wählen Sie unter **Inhaltstyp** die Option **Statischer Pix (BR Code)**.
3. Füllen Sie die geführten Felder aus:
   - **Pix-Schlüssel:** CPF (11 Ziffern, Prüfziffern werden überprüft), CNPJ (14 Ziffern), E-Mail-Adresse, E.164-Telefonnummer (`+5521999998888`) oder zufälliger UUID-Schlüssel.
   - **Empfängername** (wird automatisch auf BACEN-ASCII mit bis zu 25 Zeichen normalisiert) und **Stadt** (bis zu 15 Zeichen).
   - **Betrag in BRL** (leer lassen für freien Betrag) und optionale **TxID** (Standard `***`).
4. Betätigen Sie **Inhalt aus Assistentenfeldern erstellen** (oder gehen Sie mit `Enter` direkt zu **QR-Code generieren**). NVDA QR Kit berechnet die exakte EMVCo-TLV-Zeichenkette samt CRC16-CCITT-Prüfsumme, erzeugt das QR-Bild, dekodiert es zur 100-%-igen Kontrolle lokal mit `zxing-cpp` zurück und sagt Abmessungen sowie WCAG-Kontrastverhältnis an.
5. Drücken Sie `Ctrl+Shift+C`, um das QR-Bild zu kopieren, `Ctrl+S` zum Speichern als PNG, `Alt+S` zum Speichern als druckfertiges SVG oder `Alt+F`, um es für die schnelle Wiederverwendung zu den **Favoriten** hinzuzufügen.

---

### Beispiel 2: WLAN-Netzwerke (Wi-Fi) sicher teilen und auslesen

#### Einen WLAN-QR-Code lesen, ohne das Passwort laut preiszugeben

1. Scannen Sie ein WLAN-QR-Bild aus einer Datei (`F`), aus der Zwischenablage (`L`) oder ziehen Sie es per Drag-and-Drop auf den Hub.
2. NVDA sagt an: `„1 QR-Code gelesen: WLAN-Netzwerk Office_5G, Sicherheit WPA. Passwort verborgen.“` Beachten Sie, dass das Passwort **niemals automatisch vorgelesen** wird – so bleibt Ihre Privatsphäre in gemeinsam genutzten Räumen oder Sprachanrufen geschützt.
3. Im Dialog **Dekodiertes QR-Ergebnis** maskiert auch der Rohinhalt das Passwort (`P:********`).
4. Drücken Sie `Alt+L` (**Schlüssel/Geheimnis kopieren**), um ausschließlich das WLAN-Passwort zu kopieren. NVDA meldet:  
   `„Geheimnis in die Zwischenablage kopiert. Es wird in 30 Sekunden automatisch gelöscht.“`
5. Fügen Sie das Passwort in die Windows-WLAN-Einstellungen ein. Nach 30 Sekunden (in den Einstellungen anpassbar) prüft NVDA QR Kit, ob die Zwischenablage dieses Passwort noch enthält, und löscht es automatisch.
6. Wenn Sie das Passwort zeichenweise per Sprachausgabe oder Braillezeile lesen müssen, aktivieren Sie **Verborgenes Geheimnis auf dem Bildschirm anzeigen** (`Alt+H`).

#### Einen WLAN-QR-Code für Gäste erstellen

1. Öffnen Sie **QR-Code generieren** (`NVDA+Control+Shift+Q`, dann `G`).
2. Wählen Sie **WLAN-Netzwerk** unter **Inhaltstyp**.
3. Geben Sie die **SSID** ein, wählen Sie **WPA/WPA2/WPA3**, **WEP** oder **Offen**, tragen Sie das Passwort ein (maskiertes Feld) und aktivieren Sie bei Bedarf **Verborgenes Netzwerk**. Sonderzeichen (`;`, `:`, `,`, `\`, `"`) werden automatisch maskiert (escaped).
4. Drücken Sie `Enter` zum Generieren und Prüfen und speichern Sie den Code anschließend als PNG oder SVG zum Ausdrucken oder Teilen.

---

### Beispiel 3: Boleto, 2FA- oder WhatsApp-Web-QR direkt vom Bildschirm scannen

NVDA QR Kit kann das aktive Fenster über die Windows-Funktion `PrintWindow` (`PW_RENDERFULLCONTENT`) erfassen und liest Fensterinhalte **selbst dann, wenn der NVDA-Bildschirmvorhang eingeschaltet ist**:

1. Fokussieren Sie den Browser-Tab, das Bankportal, WhatsApp Web, Discord oder das PDF mit dem angezeigten QR-Code.
2. Drücken Sie `NVDA+Control+Shift+Q` und anschließend:
   - `W`, um das **vorherige aktive Fenster** zu scannen (empfohlen für Browser und PDFs, funktioniert mit dem Bildschirmvorhang);
   - `S`, um den **gesamten Bildschirm** zu scannen; oder
   - `O`, um nur das **aktuelle NVDA-Navigator-Objekt** zu scannen (ideal, wenn sich der Navigator-Cursor auf einem bestimmten Bild befindet).
3. Werden mehrere QR-Codes auf demselben Bildschirm oder im selben Dokument gefunden, zeigt der Ergebnisdialog eine Liste mit **Typ**, **Zusammenfassung**, **Position** (z. B. oben links, Mitte, unten rechts) und **Sicherheit** jedes Codes an. Nutzen Sie die Pfeiltasten Auf/Ab in der Liste, um jeden QR-Code zu prüfen, ohne den Fokus zu verlieren.

---

### Beispiel 4: Text oder Links zwischen Computer und Smartphone übertragen

1. Markieren Sie beliebigen Text oder eine URL im Editor, in Word oder im Browser (oder kopieren Sie den Text in die Zwischenablage).
2. Drücken Sie `NVDA+Control+Shift+Q`, dann `G`. Das Feld **Inhalt** wird automatisch aus Ihrer Markierung vorausgefüllt (Priorität: Auswahl -> Zwischenablage -> Navigator-Objekt).
3. Drücken Sie `Enter` zum Generieren und Prüfen. Sehbehinderte Nutzer oder sehende Kollegen können die Vorschau direkt scannen, oder Sie drücken `Ctrl+Shift+C`, um das PNG-Bild zu kopieren und in WhatsApp, Word oder einer E-Mail einzufügen.
4. Für noch schnellere Ein-Tasten-Abläufe weisen Sie unter **NVDA-Tastenbefehle -> NVDA QR Kit** einen eigenen Kurzbefehl für **Schnell einen QR-Code aus dem markierten Text generieren und das Bild in die Zwischenablage kopieren** zu.

---

### Beispiel 5: Verdächtige Links und bösartige QR-Codes erkennen

Bösartige QR-Codes („Quishing“) versuchen häufig, Skripte auszuführen, lokale Windows-Handler zu starten, Domains zu verschleiern oder sich hinter Kurz-URLs zu verbergen. NVDA QR Kit erzwingt eine strikte **Fail-Closed-Sicherheitsrichtlinie** (im Zweifel gesperrt):

- **Dauerhaft blockiert (Öffnen nicht möglich):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, lokale Windows-Pfade (`C:\...`), UNC-Netzwerkfreigaben (`\\server\share`) sowie jedes unbekannte benutzerdefinierte URI-Schema – selbst wenn es durch gemischte Groß-/Kleinschreibung, Tabulatoren oder Leerzeichen verschleiert wurde. Die Schaltfläche **Im Browser öffnen** wird deaktiviert und lautet **„Öffnen aus Sicherheitsgründen blockiert“**.
- **Täuschungswarnungen werden deutlich hervorgehoben:**
  - **Eingebettete Zugangsdaten (`https://mybank.com@scam.xyz`):** Warnt Sie und zeigt die tatsächliche Zieldomain (`scam.xyz`) an.
  - **Punycode / Homograph-IDNs (`xn--...` oder gemischte lateinische und kyrillische Zeichen):** Zeigt den wörtlichen Punycode-Hostnamen an und warnt vor optisch täuschend ähnlichen Domains.
  - **Unsichtbare Zeichen oder bidirektionale Steuerzeichen (`U+202E`):** Warnt ausdrücklich davor, dass verborgene Steuerzeichen zur Textumkehr gefunden wurden.
  - **URL-Verkürzer (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de` usw.):** Warnt, dass das tatsächliche Endziel offline nicht geprüft werden kann.
  - **Unverschlüsseltes `http://`:** Warnt, dass die Verbindung kein HTTPS nutzt.
- **Ausdrückliches zweistufiges Öffnen:** Das Drücken von `Enter` kopiert immer nur den Text. Um einen zulässigen `https://`- oder `http://`-Link zu öffnen, drücken Sie `Alt+B` (**Im Browser öffnen...**), prüfen Sie sorgfältig den Bestätigungsdialog mit **Schema**, **Zieldomain** und allen Warnungen und bestätigen Sie erst dann mit **Ja**.

---

### Beispiel 6: Individuelle Gestaltung, Vorlagen und zentrale Logos (geprüft ohne Sehvermögen)

Blinde Nutzer können zuverlässig visuell ansprechende QR-Codes im eigenen Design erstellen, ohne raten zu müssen, ob eine Kamera den Code zuverlässig erfassen kann:

1. Wählen Sie in **QR-Code generieren** eine **Darstellungsvorlage**:
   - **High Contrast Standard (Hoher Kontrast Standard):** Schwarz auf Weiß (WCAG-Kontrast 21:1), ECC M, Skalierung 10.
   - **Vector Print (SVG) (Vektordruck SVG):** ECC Q, gestochen scharfe Vektordarstellung für gedruckte Dokumente.
   - **Large Poster (Großes Plakat):** Skalierung 24, Ruhezone 6, hohe Auflösung für Aushänge.
   - **Safe Central Logo (ECC H) (Sicheres zentrales Logo ECC H):** Dunkelmarineblau auf Weiß, abgerundete Module und Eckmuster, ECC H (30 % Fehlerwiederherstellung).
   - **Low Vision (Yellow on Black) (Sehbehinderung, Gelb auf Schwarz):** Kontraststarke invertierte Polarität (Kontrast 19,6:1).
2. Betätigen Sie **Erweiterte Darstellungs- und Fehleroptionen...** (`Alt+O`), um Folgendes anzupassen:
   - **Fehlerkorrekturstufe (`L`, `M`, `Q`, `H`)**, **Skalierung (2–40 Pixel/Modul)**, **Ruhezone (0–16 Module; warnt unter dem ISO-Minimum von 4)**, **Feste QR-Version (Automatisch oder 1–40)** und **Explizite UTF-8-ECI-Kodierung**.
   - **Farben (Hex):** Eine Live-WCAG-Kontrastanzeige warnt, wenn der Kontrast unter `4,5:1` fällt oder die Polarität invertiert ist.
   - **Modulform** (`Quadratisch`, `Abgerundet`, `Punkte / Kreise`, `Rauten`) und **Eckmuster-Stil** (`Quadratisch`, `Abgerundet`, `Kreisförmig`).
   - **Zentrales Logo:** Akzeptiert ausschließlich Rastergrafiken (`PNG`, `JPEG`, `BMP`, `WebP` – SVG-Logos werden aus Sicherheitsgründen strikt abgelehnt). Das Hinzufügen eines Logos erhöht die Fehlerkorrektur automatisch auf **H (30 %)**, fügt einen schützenden Hintergrundrand hinzu, warnt ab **18 %** Abdeckung und erzwingt eine feste Sicherheitsgrenze von **22 %**.
3. Klicken Sie auf **QR-Code generieren**. NVDA QR Kit führt eine echte lokale Gegenprüfung des gerenderten PNG mit `zxing-cpp` durch und schreibt einen objektiven Bericht in **Zusammenfassung des erzeugten Bildes**: Prüfergebnis (bestanden/fehlgeschlagen), genaue Pixelabmessungen, QR-Version, empfohlene Druckgröße in Zentimetern bei 300 DPI, empfohlener Scanabstand, Kontrastverhältnis und exakter prozentualer Logo-Anteil.
4. Klicken Sie auf **Benutzerdefinierte Vorlage speichern...** (`Alt+U`), um Ihre eigene Farb- und Stilkombination für künftige Einsätze zu sichern.

---

### Beispiel 7: Ordner im Stapel scannen und Berichte exportieren

1. Drücken Sie `NVDA+Control+Shift+Q`, dann `B`, um den **Stapelscan** zu öffnen (oder ziehen Sie mehrere Bilddateien per Drag-and-Drop auf den Hub).
2. Nutzen Sie **Dateien hinzufügen...** (`Alt+D`) oder **Ordner auswählen...** (`Alt+O`) und aktivieren Sie bei Bedarf **Unterordner einbeziehen** (`Alt+U`).
3. Starten Sie mit **Stapelscan starten** (`Enter`). Die Verarbeitung läuft in einem Hintergrund-Thread, sodass NVDA niemals einfriert, und meldet regelmäßig den Fortschritt. Drücken Sie `Esc` oder **Scan abbrechen** (`Alt+A`), um vorzeitig abzubrechen.
4. Durchsuchen Sie die Ergebnisliste (**Stapelergebnisse**, `Alt+R`). Wählen Sie **Ausgewähltes prüfen** (`Alt+P`), um für jede Datei den vollständigen Dialog **Dekodiertes QR-Ergebnis** zu öffnen.
5. Exportieren Sie den vollständigen Stapelbericht als **TXT** (`Alt+T`), **CSV** (`Alt+C`) oder **JSON** (`Alt+J`). Sensible Passwörter und 2FA-Geheimnisse bleiben in exportierten Berichten maskiert.

---

### Beispiel 8: Zwei QR-Codes vergleichen

Möchten Sie prüfen, ob ein gedruckter Aufkleber, eine Rechnung oder ein von jemand anderem gesendeter QR-Code tatsächlich mit Ihrem offiziellen Pix-Code oder Ihrer Website übereinstimmt?

1. Drücken Sie `NVDA+Control+Shift+Q`, dann `C`, um **Zwei QR-Codes vergleichen** zu öffnen.
2. Wählen Sie für **QR 1** und **QR 2** eine beliebige Kombination aus **Bilddatei**, **Bild aus Zwischenablage**, **Gespeicherter Favorit** oder **Rohtext**.
3. Drücken Sie `Enter` (**QR-Codes vergleichen**). NVDA sagt sofort an, ob beide **identisch** sind, oder listet jeden genauen Unterschied auf – etwa eine geänderte URL-Domain, einen veränderten Pix-Empfänger, einen anderen Pix-Schlüssel, einen abweichenden Betrag oder eine ungültige CRC16-Prüfsumme!

---

### Beispiel 9: Strukturierte Assistenten und Export als Unicode-Text / Braille

Unter **QR-Code generieren -> Inhaltstyp** stehen Ihnen außerdem geführte Assistenten zur Verfügung für:
- **Kontakt (vCard 3.0):** Name, Telefon, E-Mail, Organisation, Website, Notiz.
- **Standort (Geo):** Breitengrad, Längengrad und optionale Ortsbezeichnung (`geo:`).
- **E-Mail (`mailto:`):** Empfänger, Betreff und Nachrichtentext.
- **Telefonnummer (`tel:`)** und **SMS-Nachricht (`smsto:`)**.
- **Kalenderereignis (`BEGIN:VEVENT`):** Titel, Start-/Endzeitpunkt (`YYYYMMDD` oder `YYYYMMDDTHHMMSS`), Ort, Beschreibung.

Nach dem Generieren eines beliebigen QR-Codes können Sie über **Text / Braille exportieren...** (`Alt+B`) Folgendes kopieren oder speichern:
- **Unicode-Halbblock-Text** (`█`, `▀`, `▄`) für Terminals und reine Textnotizen.
- **Unicode-Braille (`U+2800`–`U+28FF`)** zur taktilen/didaktischen Erkundung oder für den Brailledruck. *Ehrlicher Hinweis: Eine gewöhnliche 40-stellige Braillezeile zeigt jeweils nur eine Zeile gleichzeitig an, kann keine vollständige 2D-QR-Matrix auf einmal darstellen und ersetzt kein PNG-/SVG-Bild für Smartphone-Kameras.*

---

### Beispiel 10: Favoriten und optionaler Verlauf

- **Favoriten (`NVDA+Control+Shift+Q`, dann `V`):** Speichern Sie häufig genutzte QR-Codes gezielt ab (Ihren Pix-Code, das Gäste-WLAN, Ihre vCard-Visitenkarte, Ihre Website). Generieren Sie sie mit einem Druck auf `Enter` erneut, kopieren (`Ctrl+C`), umbenennen (`Alt+U`) oder löschen (`Entf`) Sie Einträge, oder sichern und übertragen Sie Ihre Sammlung zwischen Computern per **JSON exportieren...** (`Alt+X`) und **JSON importieren...** (`Alt+I`).
- **Verlauf (`NVDA+Control+Shift+Q`, dann `H`):** Standardmäßig ausgeschaltet. Aktivieren Sie ihn nur bei Bedarf unter **NVDA-Einstellungen -> NVDA QR Kit**. Sensible WLAN- und 2FA-Codes sind standardmäßig ausgeschlossen, die Anzahl gespeicherter Einträge ist begrenzt (Standard: 30 Einträge), und Sie können den gesamten Verlauf jederzeit sofort über **Gesamten Verlauf leeren** oder beim Deaktivieren der Option löschen.

---

## 5. Übersicht der Einstellungen

Öffnen Sie **NVDA-Menü -> Optionen -> Einstellungen -> NVDA QR Kit** (oder drücken Sie `NVDA+Control+Shift+Q`, dann `P`):

- **Standard-Fehlerkorrekturstufe:** `L` (7 %), `M` (15 %, empfohlen), `Q` (25 %) oder `H` (30 %).
- **Standard-Modulskalierung:** 2 bis 40 Pixel pro Modul (Standard `10`).
- **Standard-Ruhezone:** 0 bis 16 Module (Standard `4`, ISO-Minimum).
- **Standard-Darstellungsvorlage:** Integrierte oder selbst gespeicherte Vorlage.
- **Erzeugte QR-Codes lokal automatisch prüfen:** Standardmäßig aktiviert; dekodiert jedes erzeugte PNG zur Gegenprüfung lokal mit `zxing-cpp`.
- **Dezente Fortschrittstöne abspielen:** Standardmäßig aktiviert; spielt unaufdringliche Töne bei längeren Scans und im Ebenen-Befehlsmodus ab.
- **Maximale Bilddateigröße zum Dekodieren (MB):** 1 bis 50 MB (Standard `20` MB; ein Schutz gegen Dekompressionsbomben weist zudem Bilder über 40 Megapixel ab).
- **Kopierte Geheimnisse automatisch aus der Zwischenablage löschen nach (Sekunden):** 0 bis 300 Sekunden (Standard `30`; `0` deaktiviert die Funktion).
- **Ebenen-Befehlsmodus mit Taste Q bei NVDA+Control+Shift+Q verwenden:** Standardmäßig deaktiviert (der Hub öffnet sich direkt).
- **Lokalen QR-Verlauf aktivieren:** Standardmäßig deaktiviert (wird im NVDA-Basisprofil gespeichert, sodass Profilwechsel niemals versehentlich den Datenschutz verändern).
- **Maximale Anzahl gespeicherter Verlaufseinträge:** 5 bis 200 Einträge (Standard `30`).
- **Sensible Codes (WLAN-Passwörter, 2FA) vom Verlauf ausschließen:** Standardmäßig aktiviert.
- **Gespeicherten Verlauf jetzt löschen:** Löscht `history.json` sofort von der Festplatte.

Alle Benutzerdaten (`favorites.json`, `presets.json` sowie das optionale `history.json`) werden unter `<NVDA configPath>\nvdaQrKit\` abgelegt, sodass sowohl installierte als auch portable NVDA-Kopien vollständig unterstützt werden.

---

## 6. Fehlerbehebung

- **„Kein QR-Code im Bild gefunden“:** Stellen Sie sicher, dass der QR-Code an den Rändern nicht abgeschnitten ist und über einen klaren weißen Rand (Ruhezone) verfügt. Bei kleinen Bildern auf Webseiten vergrößern Sie die Seite (`Ctrl++`) und scannen das Fenster erneut (`W`).
- **Fensterscan liefert bei einer DRM-geschützten App kein Ergebnis:** Manche geschützten Video- oder Banking-Apps blockieren die Fenstererfassung durch das Betriebssystem. Erstellen Sie einen Screenshot in die Zwischenablage oder speichern Sie das QR-Bild und lesen Sie es über `L` (Zwischenablage) oder `F` (Datei).
- **Erzeugter QR-Code besteht die lokale Lesbarkeitsprüfung nicht:** Verringern Sie die prozentuale Abdeckung des zentralen Logos (bleiben Sie bei höchstens 16–18 %), wählen Sie ein kontraststärkeres Farbpaar (Ziel >= 4,5:1) oder wechseln Sie zurück zu quadratischen Modulen.
- **Sicherer Windows-Desktop (UAC / Sperrbildschirm):** Dateidialoge, Schreibzugriffe auf die Festplatte, Bildschirmaufnahmen und das Öffnen externer Browser sind auf dem sicheren Windows-Desktop aus Sicherheitsgründen absichtlich deaktiviert.

---

## 7. Lizenz und Hinweise zu Drittanbietern

NVDA QR Kit ist freie Software unter der **GNU General Public License v2.0** (`COPYING.txt`).

Enthaltene Offline-Laufzeitbibliotheken (vollständige Lizenzhinweise in `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (reiner Python-QR-Encoder nach ISO/IEC 18004).
- **zxing-cpp 3.2.3** — Apache-2.0 (Offline-Multi-QR-C++-Dekoder).
- **Pillow 13.0.0** — MIT-CMU (Offline-Laden von Rasterbildern, EXIF-Korrektur und individuelle QR-Darstellung).
