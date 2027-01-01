# NVDA QR Kit — Manuale utente

**Autore:** Melhym Quemel  
**Versione:** 1.0.0  
**Compatibilità:** NVDA 2026.1 o successivo (64 bit, Python 3.13+; testato fino a NVDA 2026.3.3)  
**Licenza:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Panoramica e garanzia 100% offline

**NVDA QR Kit** è una suite completa, accessibile e **100% offline** di strumenti per codici QR dedicata a NVDA. Consente agli utenti ciechi e ipovedenti sia di **leggere** codici QR in tutta sicurezza da file, schermate, appunti o finestre attive, sia di **creare** codici QR di alta qualità, curati dal punto di vista visivo e autoverificati nei formati PNG, SVG, testo Unicode o Braille Unicode, con feedback non visivo completo e zero traffico internet.

### Cosa garantisce NVDA QR Kit

- **Funzionamento 100% offline:** Ogni fase di generazione, rendering visivo, calcolo del contrasto, verifica EMV/CRC16 per Pix e decodifica QR avviene localmente sul tuo computer. Il componente aggiuntivo non trasmette mai testo, immagini, password, collegamenti o statistiche di utilizzo sulla rete.
- **Zero esecuzioni automatiche:** Leggere un codice QR non apre **mai** automaticamente il browser, un file locale, un compositore telefonico, un client di posta o un comando di sistema. Premere `Invio` nella finestra dei risultati copia sempre il testo, senza mai aprire un collegamento.
- **Privacy per impostazione predefinita:** La cronologia è **disattivata per impostazione predefinita** (nessun file `history.json` esiste su disco a meno che tu non decida di attivarla). Le password Wi-Fi e i segreti 2FA (`otpauth://`) sono nascosti sullo schermo, mascherati nella sintesi vocale, esclusi dalla cronologia per impostazione predefinita e protetti dalla cancellazione temporizzata opzionale degli appunti.
- **Log sanitizzati:** Nessun testo QR, URL, password, chiave Pix, contenuto degli appunti o percorso di file personale viene mai scritto in `nvda.log`.

### Limitazioni oneste (cosa NVDA QR Kit non promette)

- **Non è un antivirus né un filtro anti-phishing online:** Confermare che un collegamento QR usa `https://` dimostra che il protocollo è cifrato e non si tratta di uno schema di script attivo, ma non può garantire che il sito web di destinazione sia affidabile. Controlla sempre il dominio di destinazione annunciato prima di scegliere di aprire un collegamento.
- **La convalida offline di Pix controlla la struttura, non le banche dati bancarie:** Verificare la struttura EMVCo TLV e ricalcolare il checksum CRC16-CCITT dimostra che il BR Code Pix non è stato danneggiato o troncato, ma non interroga la Banca Centrale (DICT) né verifica online l'identità del beneficiario.
- **Non può isolare malware già in esecuzione su Windows:** La cancellazione automatica temporizzata degli appunti riduce la finestra temporale in cui i segreti copiati rimangono negli appunti, ma non può impedire a software malevolo già attivo di monitorare gli appunti o il disco di Windows.

---

## 2. Installazione e requisiti

- **NVDA:** Versione **2026.1** o successiva (Windows 10 o Windows 11 a 64 bit). Testato su **NVDA 2026.3.3**.
- **Dipendenze:** Tutte le librerie necessarie (`Segno`, `zxing-cpp` e `Pillow`) sono incluse localmente nel pacchetto del componente aggiuntivo. Non sono necessari connessione internet, installazione esterna di Python o Visual C++ 2013 Redistributable.
- **Installazione:** Installa il componente aggiuntivo dallo Store ufficiale dei componenti aggiuntivi di NVDA oppure apri direttamente il file `.nvda-addon` con NVDA in esecuzione e conferma la richiesta.

---

## 3. Scorciatoie da tastiera ed economia dei comandi

NVDA QR Kit adotta una rigorosa **politica a scorciatoia singola** per evitare conflitti con i comandi di base di NVDA o con altri componenti aggiuntivi. In particolare, NVDA QR Kit non assegna **mai** intenzionalmente `NVDA+Control+Shift+R` o `NVDA+Control+Shift+C`, poiché premere per sbaglio `Shift` vicino a `NVDA+Control+R` (ripristina configurazione) o `NVDA+Control+C` (salva configurazione) è rischioso.

### Scorciatoia globale predefinita

| Scorciatoia | Azione |
| --- | --- |
| `NVDA+Control+Shift+Q` | Apre l'**Hub di NVDA QR Kit** (oppure attiva la modalità comandi a livelli con tasto Q se abilitata nelle Impostazioni). |

### Scorciatoie dirette a lettera singola nell'Hub

Quando premi `NVDA+Control+Shift+Q`, NVDA QR Kit acquisisce il contesto corrente (finestra attiva, testo selezionato, oggetto navigatore e presenza di immagini negli appunti) e apre immediatamente l'Hub. All'interno dell'Hub puoi spostarti con `Tab` oppure premere direttamente la lettera di qualsiasi azione, ottenendo sequenze istantanee in due passaggi come `NVDA+Control+Shift+Q` seguito da `G` o `L`:

| Tasto nell'Hub | Azione |
| --- | --- |
| `G` | Apri la finestra **Genera QR** (precompilata da selezione, appunti o oggetto navigatore). |
| `F` | **Leggi QR da file** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Leggi QR dagli appunti** (funziona con schermate/immagini copiate E con file immagine copiati con `Ctrl+C` in Esplora file). |
| `W` | **Scansiona finestra precedente** (scansiona la finestra che aveva il focus subito prima di aprire l'Hub; compatibile con Oscuramento schermo). |
| `S` | **Scansiona intero schermo** alla ricerca di codici QR. |
| `O` | **Scansiona oggetto navigatore** corrente all'interno del suo riquadro di delimitazione alla ricerca di codici QR. |
| `B` | Apri la finestra **Scansione batch** (più file o una cartella con eventuali sottocartelle). |
| `C` | Apri la finestra **Confronta due codici QR**. |
| `V` | Apri la gestione dei **Preferiti**. |
| `H` | Apri la finestra **Cronologia** (visibile quando la cronologia è abilitata nelle Impostazioni). |
| `R` | **Ripeti ultimo risultato** decodificato a voce. |
| `P` | Apri le **Preferenze di NVDA QR Kit** nelle Impostazioni di NVDA. |
| `Ctrl+V` | Leggi immediatamente un codice QR dagli appunti. |
| `F1` | Apri questo manuale utente nella lingua attiva di NVDA. |
| `Esc` | Chiudi l'Hub e riporta il focus all'applicazione precedente. |

### Modalità opzionale a livelli con tasto Q (senza finestra dell'Hub)

Se preferisci uno strato di comandi senza finestra in stile JAWS senza aprire la finestra dell'Hub, attiva **Usa modalità comandi a livelli con tasto Q su NVDA+Control+Shift+Q** in **Menu NVDA -> Preferenze -> Impostazioni -> NVDA QR Kit**. Premendo `NVDA+Control+Shift+Q` viene riprodotto un breve tono acuto e il componente aggiuntivo attende fino a 6 secondi una singola lettera (`Q` Hub, `G` genera, `L` appunti, `F` file, `W` finestra, `S` schermo, `O` oggetto, `B` scansione batch, `C` confronta, `V` preferiti, `H` cronologia, `R` ripeti, `P` preferenze oppure `Esc` per annullare).

### Personalizzazione delle scorciatoie dirette

Ogni singolo comando di NVDA QR Kit (inclusi **Genera rapidamente un QR dal testo selezionato / negli appunti / dell'oggetto navigatore** e **Copia negli appunti il contenuto dell'ultimo codice QR decodificato**) è registrato senza gesto predefinito nella categoria **NVDA QR Kit** in **Menu NVDA -> Preferenze -> Gesti di immissione**, così puoi assegnare in qualsiasi momento scorciatoie personali dirette ai tuoi flussi di lavoro preferiti.

### Scorciatoie comuni nelle finestre di dialogo

| Scorciatoia | Comportamento |
| --- | --- |
| `Invio` | Attiva il **pulsante sicuro predefinito** (in Genera: **Genera QR**; in Risultato QR decodificato: **Copia contenuto** — non apre mai un collegamento!). |
| `Esc` | Chiude la finestra di dialogo o annulla una scansione batch in corso. |
| `Ctrl+V` | (Nell'Hub e in Risultato QR decodificato) Legge immediatamente un'immagine o un file QR dagli appunti. |
| `Ctrl+Shift+C` | (Nella finestra Genera) Copia negli appunti l'immagine PNG del QR generato. |
| `Ctrl+S` | (Nella finestra Genera) Apre «Salva file PNG...». |
| `Ctrl+C` | (Negli elenchi: Risultato QR decodificato, Preferiti, Cronologia) Copia il contenuto della voce selezionata. |
| `Canc` | (In Preferiti e Cronologia) Elimina la voce selezionata previa conferma. |
| `F1` | Apre questo manuale. |

---

## 4. Guide pratiche passo passo

### Esempio 1: Pagare e ricevere con Pix (BR Code — Verifica 100% offline)

#### Leggere un codice QR Pix su un sito web, PDF o negli appunti

1. Se un codice QR Pix è visualizzato nel browser o nel lettore PDF, premi `NVDA+Control+Shift+Q` seguito da `W` (**Scansiona finestra precedente**). In alternativa, copia l'immagine (`Tasto destro -> Copia immagine`) oppure copia un file immagine in Esplora file (`Ctrl+C`) e premi `NVDA+Control+Shift+Q`, poi `L`.
2. NVDA annuncia un riepilogo conciso e sicuro, ad esempio:  
   `"1 codice QR letto: Pix valido (Statico), beneficiario Padaria Central, importo BRL 24.50. Apertura dei dettagli."`
3. Nella finestra **Risultato QR decodificato**, scorri con le frecce il **Riepilogo strutturato** per esaminare:
   - **Convalida:** struttura EMV valida, CRC16 verificato (oppure un avviso esplicito se il checksum CRC16 non è valido o è danneggiato!).
   - **Tipo Pix:** Statico o Dinamico.
   - **Beneficiario, Città, Importo, Chiave Pix / URL dinamico e TxID.**
4. Premi `Invio` (**Copia contenuto**) oppure `Alt+P` (**Copia Pix Copia e Incolla**) per copiare la stringa EMV verificata negli appunti e incollarla nella tua app bancaria.

#### Creare il proprio codice QR Pix statico

1. Premi `NVDA+Control+Shift+Q`, poi `G` per aprire **Genera codice QR**.
2. In **Tipo di contenuto**, seleziona **Pix statico (BR Code)**.
3. Compila i campi guidati:
   - **Chiave Pix:** CPF (11 cifre, con verifica delle cifre di controllo), CNPJ (14 cifre), indirizzo email, telefono E.164 (`+5521999998888`) o chiave casuale UUID.
   - **Nome beneficiario** (normalizzato automaticamente in ASCII BACEN fino a 25 caratteri) e **Città** (fino a 15 caratteri).
   - **Importo in BRL** (lascia vuoto per importo libero) e **TxID** facoltativo (predefinito `***`).
4. Premi **Genera contenuto dai campi guidati** (oppure vai direttamente a **Genera QR** con `Invio`). NVDA QR Kit calcola l'esatta stringa EMVCo TLV e il checksum CRC16-CCITT, genera l'immagine QR, la decodifica nuovamente in locale con `zxing-cpp` per certificarne la precisione al 100% e annuncia dimensioni e rapporto di contrasto WCAG.
5. Premi `Ctrl+Shift+C` per copiare l'immagine QR, `Ctrl+S` per salvare in PNG, `Alt+S` per salvare in SVG pronto per la stampa oppure `Alt+F` per salvarlo nei **Preferiti** e riutilizzarlo rapidamente.

---

### Esempio 2: Condividere e leggere reti Wi-Fi in sicurezza

#### Leggere un codice QR Wi-Fi senza esporre la password a voce

1. Scansiona un'immagine QR Wi-Fi da file (`F`), dagli appunti (`L`) oppure trascinandola sull'Hub.
2. NVDA pronuncia: `"1 codice QR letto: Rete Wi-Fi Office_5G, sicurezza WPA. Password nascosta."` Nota che la password non viene **mai pronunciata automaticamente**, tutelando la tua privacy in ambienti condivisi o durante chiamate vocali.
3. In **Risultato QR decodificato**, anche il contenuto grezzo maschera la password (`P:********`).
4. Premi `Alt+H` (**Copia chiave/segreto**) per copiare solo la password Wi-Fi. NVDA annuncia:  
   `"Segreto copiato negli appunti. Verrà cancellato automaticamente tra 30 secondi."`
5. Incolla la password nelle impostazioni Wi-Fi di Windows. Dopo 30 secondi (configurabile nelle Impostazioni), NVDA QR Kit verifica se gli appunti contengono ancora quella password e la cancella automaticamente.
6. Se hai bisogno di leggere la password carattere per carattere tramite sintesi vocale o Braille, seleziona **Mostra segreto nascosto sullo schermo** (`Alt+N`).

#### Creare un codice QR Wi-Fi per gli ospiti

1. Apri **Genera codice QR** (`NVDA+Control+Shift+Q`, poi `G`).
2. Seleziona **Rete Wi-Fi** in **Tipo di contenuto**.
3. Inserisci l'**SSID**, scegli **WPA/WPA2/WPA3**, **WEP** o **Aperta**, digita la password (campo mascherato) e seleziona facoltativamente **Rete nascosta**. I caratteri speciali (`;`, `:`, `,`, `\`, `"`) vengono sottoposti automaticamente a escape.
4. Premi `Invio` per generare e verificare, poi salva come PNG o SVG per stampare o condividere.

---

### Esempio 3: Scansionare un bollettino, un codice 2FA o WhatsApp Web direttamente sullo schermo

NVDA QR Kit può acquisire la finestra attiva tramite la funzione Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), che legge il contenuto della finestra **anche quando l'Oscuramento schermo di NVDA è attivo**:

1. Porta il focus sulla scheda del browser, portale bancario, WhatsApp Web, Discord o documento PDF che mostra il codice QR.
2. Premi `NVDA+Control+Shift+Q`, poi premi:
   - `W` per scansionare la **finestra precedente** (consigliato per browser e PDF, compatibile con Oscuramento schermo);
   - `S` per scansionare l'**intero schermo**; oppure
   - `O` per scansionare solo l'**oggetto navigatore corrente di NVDA** (ideale quando il cursore di navigazione è posizionato su un'immagine specifica).
3. Se sulla stessa schermata o sullo stesso documento compaiono più codici QR, la finestra dei risultati apre un elenco che mostra per ciascun QR **Tipo**, **Riepilogo**, **Posizione** (come in alto a sinistra, al centro, in basso a destra) e stato di **Sicurezza**. Usa le frecce Su/Giù nell'elenco per esaminare ogni QR senza perdere il focus.

---

### Esempio 4: Trasferire testo o collegamenti tra computer e smartphone

1. Seleziona qualsiasi testo o URL in Blocco note, Word o nel browser (oppure copialo negli appunti).
2. Premi `NVDA+Control+Shift+Q`, poi `G`. Il campo **Contenuto** viene precompilato automaticamente dalla selezione (priorità: Selezione -> Appunti -> Oggetto navigatore).
3. Premi `Invio` per generare e verificare. Gli utenti ipovedenti o i colleghi vedenti possono inquadrare direttamente l'anteprima visiva, oppure puoi premere `Ctrl+Shift+C` per copiare l'immagine PNG e incollarla in WhatsApp, Word o in un'email.
4. Per flussi di lavoro ancora più rapidi con un solo tasto, assegna un gesto personale in **Gesti di immissione di NVDA -> NVDA QR Kit** a **Genera rapidamente un QR dal testo selezionato e copia l'immagine negli appunti**.

---

### Esempio 5: Riconoscere collegamenti sospetti e codici QR malevoli

I codici QR malevoli (*quishing*) tentano spesso di eseguire script, avviare gestori locali di Windows, camuffare domini o nascondersi dietro servizi di abbreviazione URL. NVDA QR Kit applica una politica di sicurezza **fail-closed** (blocco predefinito in caso di dubbio):

- **Bloccati permanentemente (non apribili):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, percorsi locali Windows (`C:\...`), condivisioni di rete UNC (`\\server\share`) e qualsiasi schema URI personalizzato sconosciuto — anche se offuscato con maiuscole/minuscole miste, tabulazioni o spazi. Il pulsante **Apri nel browser** viene disabilitato con la dicitura **«Apertura bloccata per sicurezza»**.
- **Avvisi di spoofing evidenziati chiaramente:**
  - **Credenziali incorporate (`https://mybank.com@scam.xyz`):** Ti avvisa e mostra il vero dominio di destinazione (`scam.xyz`).
  - **IDN Punycode / omografi (`xn--...` o lettere latine mescolate a cirilliche):** Mostra l'host punycode letterale e mette in guardia dai domini ingannevolmente simili.
  - **Caratteri invisibili o di inversione bidirezionale (`U+202E`):** Avvisa esplicitamente che sono stati rilevati caratteri di controllo nascosti che invertono il testo.
  - **Abbreviatori di URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, ecc.):** Avvisa che la reale destinazione finale non può essere verificata offline.
  - **`http://` non cifrato:** Avvisa che la connessione non utilizza HTTPS.
- **Apertura esplicita in due passaggi:** Premere `Invio` copia sempre il testo. Per aprire un collegamento consentito `https://` o `http://`, premi `Alt+A` (**Apri nel browser...**), esamina attentamente la finestra di conferma che annuncia l'esatto **Schema**, il **Dominio di destinazione** ed eventuali avvisi, quindi conferma con **Sì**.

---

### Esempio 6: Stile visivo personalizzato, preimpostazioni e loghi centrali (verificati senza vista)

Gli utenti ciechi possono creare con piena fiducia codici QR visivamente curati e personalizzati con il proprio marchio senza dover tirare a indovinare se una fotocamera riuscirà a scansionarli:

1. In **Genera codice QR**, scegli una **Preimpostazione aspetto**:
   - **Standard ad alto contrasto:** Nero su bianco (contrasto WCAG 21:1), ECC M, scala 10.
   - **Stampa vettoriale (SVG):** ECC Q, stile vettoriale nitido per documenti stampati.
   - **Poster grande:** Scala 24, zona di margine 6, alta risoluzione per cartelli a parete.
   - **Logo centrale sicuro (ECC H):** Blu marino scuro su bianco, moduli e occhi arrotondati, ECC H (30% di recupero degli errori).
   - **Ipovisione (giallo su nero):** Polarità invertita ad alta visibilità (contrasto 19,6:1).
2. Premi **Opzioni avanzate di aspetto ed errori...** (`Alt+A`) per personalizzare:
   - **Correzione degli errori (`L`, `M`, `Q`, `H`)**, **Scala (2–40 px/modulo)**, **Zona di margine (0–16 moduli; avvisa sotto il minimo ISO di 4)**, **Versione fissa (Automatico o 1–40)** e **UTF-8 ECI esplicito**.
   - **Colori (hex):** L'indicatore in tempo reale del rapporto di contrasto WCAG avvisa se il contrasto scende sotto `4.5:1` o se la polarità è invertita.
   - **Forma dei moduli** (`Quadrato`, `Arrotondato`, `Punti / Cerchi`, `Rombi`) e **Stile degli occhi agli angoli** (`Quadrato`, `Arrotondato`, `Circolare`).
   - **Logo centrale:** Accetta solo immagini raster (`PNG`, `JPEG`, `BMP`, `WebP` — i loghi SVG sono rigorosamente rifiutati per motivi di sicurezza). L'aggiunta di un logo innalza automaticamente la correzione degli errori a **H (30%)**, aggiunge un margine protettivo di sfondo, avvisa sopra il **18%** di copertura e impone un limite rigido di sicurezza del **22%**.
3. Fai clic su **Genera QR**. NVDA QR Kit esegue una reale verifica locale di decodifica sul PNG renderizzato tramite `zxing-cpp` e scrive un report oggettivo in **Riepilogo immagine generata**: esito della verifica (superata/non superata), dimensioni esatte in pixel, versione QR, dimensione di stampa consigliata in centimetri a 300 DPI, distanza di scansione raccomandata, rapporto di contrasto e percentuale esatta di copertura del logo.
4. Fai clic su **Salva preimpostazione personalizzata...** (`Alt+O`) per salvare la tua combinazione di colori e stile per utilizzi futuri.

---

### Esempio 7: Scansione batch di cartelle ed esportazione dei report

1. Premi `NVDA+Control+Shift+Q`, poi `B` per aprire **Scansione batch** (oppure trascina più file immagine sull'Hub).
2. Usa **Aggiungi file...** (`Alt+F`) o **Seleziona cartella...** (`Alt+L`) e, se desideri, seleziona **Includi sottocartelle** (`Alt+O`).
3. Premi **Avvia scansione batch** (`Invio`). L'elaborazione viene eseguita in un thread in background così NVDA non si blocca mai e annuncia periodicamente l'avanzamento. Premi `Esc` o **Annulla scansione** (`Alt+N`) per interrompere anticipatamente.
4. Sfoglia l'elenco dei risultati (`Alt+R`). Premi **Ispeziona selezionato** (`Alt+I`) per aprire la finestra completa **Risultato QR decodificato** di qualsiasi file.
5. Esporta il report batch completo in formato **TXT** (`Alt+T`), **CSV** (`Alt+C`) o **JSON** (`Alt+J`). Le password sensibili e i segreti 2FA restano mascherati nei report esportati.

---

### Esempio 8: Confrontare due codici QR

Vuoi verificare se un adesivo stampato, una fattura o un QR inviato da qualcun altro corrisponde al tuo codice Pix o sito web ufficiale?

1. Premi `NVDA+Control+Shift+Q`, poi `C` per aprire **Confronta due codici QR**.
2. Per **QR 1** e **QR 2**, scegli qualsiasi combinazione di **File immagine**, **Immagine negli appunti**, **Preferito salvato** o **Testo grezzo**.
3. Premi `Invio` (**Confronta codici QR**). NVDA annuncia immediatamente se sono **Identici** oppure elenca ogni differenza esatta — come dominio URL modificato, beneficiario Pix alterato, chiave Pix diversa, importo cambiato o CRC16 non valido!

---

### Esempio 9: Procedure guidate strutturate ed esportazione in testo Unicode / Braille

In **Genera codice QR -> Tipo di contenuto**, disponi anche di procedure guidate per:
- **Contatto (vCard 3.0):** Nome, telefono, email, organizzazione, sito web, nota.
- **Posizione (Geo):** Latitudine, longitudine ed etichetta facoltativa del luogo (`geo:`).
- **Email (`mailto:`):** Destinatario, oggetto e corpo del messaggio.
- **Telefono (`tel:`)** e **SMS (`smsto:`)**.
- **Evento di calendario (`BEGIN:VEVENT`):** Titolo, date/ore di inizio e fine (`AAAAMMGG` o `AAAAMMGGTHHMMSS`), luogo, descrizione.

Dopo aver generato qualsiasi codice QR, **Esporta testo / Braille...** (`Alt+B`) consente di copiare o salvare:
- **Testo Unicode a mezzi blocchi** (`█`, `▀`, `▄`) per terminali e note in testo semplice.
- **Braille Unicode (`U+2800`–`U+28FF`)** per esplorazione tattile/didattica o stampa in rilievo. *Nota onesta: un display Braille standard da 40 celle mostra solo una riga alla volta e non può visualizzare simultaneamente un'intera matrice QR bidimensionale, né il testo Braille sostituisce un'immagine PNG/SVG per le fotocamere degli smartphone.*

---

### Esempio 10: Preferiti e cronologia opzionale

- **Preferiti (`NVDA+Control+Shift+Q`, poi `V`):** Salva esplicitamente i codici QR usati di frequente (il tuo Pix, la rete Wi-Fi ospiti, la tua vCard professionale, il sito web). Rigenerali con una sola pressione di `Invio`, copiali (`Ctrl+C`), rinominali (`Alt+R`), eliminali (`Canc`) oppure eseguine il backup e trasferiscili tra computer con **Esporta JSON...** (`Alt+P`) e **Importa JSON...** (`Alt+I`).
- **Cronologia (`NVDA+Control+Shift+Q`, poi `H`):** Disattivata per impostazione predefinita. Attivala solo se desiderato in **Impostazioni di NVDA -> NVDA QR Kit**. I codici sensibili Wi-Fi e 2FA sono esclusi per impostazione predefinita, la conservazione è limitata (30 voci predefinite) e puoi cancellare subito tutta la cronologia tramite **Svuota tutta la cronologia** oppure disattivando l'opzione.

---

## 5. Guida alle impostazioni

Apri **Menu NVDA -> Preferenze -> Impostazioni -> NVDA QR Kit** (oppure premi `NVDA+Control+Shift+Q`, poi `P`):

- **Livello di correzione degli errori predefinito:** `L` (7%), `M` (15%, consigliato), `Q` (25%) o `H` (30%).
- **Scala modulo predefinita:** da 2 a 40 pixel per modulo (predefinito `10`).
- **Zona di margine predefinita:** da 0 a 16 moduli (predefinito `4`, minimo ISO).
- **Preimpostazione aspetto predefinita:** preimpostazione integrata o personalizzata salvata.
- **Verifica automaticamente in locale i codici QR generati:** attivata per impostazione predefinita; decodifica di controllo ogni PNG generato con `zxing-cpp`.
- **Riproduci toni discreti di avanzamento:** attivata per impostazione predefinita; riproduce toni discreti durante le scansioni più lunghe e nella modalità a livelli.
- **Dimensione massima del file immagine da decodificare (MB):** da 1 a 50 MB (predefinito `20` MB; la protezione contro le bombe di decompressione rifiuta inoltre immagini superiori a 40 megapixel).
- **Cancella automaticamente i segreti copiati dagli appunti dopo (secondi):** da 0 a 300 secondi (predefinito `30`; imposta `0` per disattivare).
- **Usa modalità comandi a livelli con tasto Q su NVDA+Control+Shift+Q:** disattivata per impostazione predefinita (l'Hub si apre direttamente).
- **Abilita cronologia QR locale:** disattivata per impostazione predefinita (salvata nel profilo base di NVDA affinché il cambio di profilo non alteri mai accidentalmente la privacy).
- **Numero massimo di voci della cronologia da conservare:** da 5 a 200 voci (predefinito `30`).
- **Escludi dalla cronologia i codici sensibili:** attivata per impostazione predefinita.
- **Cancella ora la cronologia salvata:** elimina immediatamente `history.json` dal disco.

Tutti i dati utente (`favorites.json`, `presets.json` e il file opzionale `history.json`) sono memorizzati in `<NVDA configPath>\nvdaQrKit\`, garantendo piena compatibilità sia con le copie installate sia con quelle portatili di NVDA.

---

## 6. Risoluzione dei problemi

- **«Nessun codice QR trovato nell'immagine»:** Verifica che il codice QR non sia tagliato ai bordi e includa un margine libero (zona di margine). Per immagini piccole sulle pagine web, prova ad aumentare lo zoom della pagina (`Ctrl++`) e a scansionare di nuovo la finestra (`W`).
- **La scansione finestra non restituisce nulla in un'app protetta da DRM:** Alcune app video o bancarie protette bloccano la cattura delle finestre del sistema operativo. Acquisisci una schermata negli appunti oppure salva l'immagine QR e leggila con `L` (appunti) o `F` (file).
- **Il QR generato non ha superato la verifica locale di leggibilità:** Riduci la percentuale del logo centrale (resta al 16–18% o meno), scegli una coppia di colori con contrasto più elevato (obiettivo >= 4.5:1) oppure torna ai moduli quadrati.
- **Desktop sicuro di NVDA (UAC / Schermata di blocco):** Le finestre di dialogo dei file, la scrittura su disco, la cattura dello schermo e l'avvio del browser esterno sono disabilitati intenzionalmente sul desktop sicuro di Windows per motivi di sicurezza.

---

## 7. Licenza e crediti di terze parti

NVDA QR Kit è software libero concesso in licenza secondo la **GNU General Public License v2.0** (`COPYING.txt`).

Librerie di runtime offline incluse (note di licenza complete in `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (codificatore QR ISO/IEC 18004 in puro Python).
- **zxing-cpp 3.2.3** — Apache-2.0 (decodificatore C++ multi-QR offline).
- **Pillow 13.0.0** — MIT-CMU (caricamento offline di immagini raster, correzione EXIF e rendering personalizzato di QR).
