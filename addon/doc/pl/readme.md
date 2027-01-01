# NVDA QR Kit — Podręcznik użytkownika

**Autor:** Melhym Quemel  
**Wersja:** 1.0.0  
**Zgodność:** NVDA 2026.1 lub nowsza (64-bit, Python 3.13+; przetestowano do NVDA 2026.3.3)  
**Licencja:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Przegląd i gwarancja działania w 100% offline

**NVDA QR Kit** to kompletny, dostępny, działający w **100% offline** zestaw narzędzi do obsługi kodów QR dla czytnika ekranu NVDA. Umożliwia osobom niewidomym i słabowidzącym zarówno bezpieczne **odczytywanie** kodów QR z plików, zrzutów ekranu, schowka lub otwartych okien, jak i **tworzenie** wysokiej jakości, estetycznych, lokalnie weryfikowanych kodów QR w formatach PNG, SVG, tekstowym Unicode lub brajla Unicode — z pełnym niewizualnym sprzężeniem zwrotnym i zerowym ruchem sieciowym.

### Co gwarantuje NVDA QR Kit

- **Działanie w 100% offline:** Każdy etap generowania, renderowania wizualnego, obliczania kontrastu, weryfikacji EMV/CRC16 kodów Pix oraz dekodowania kodów QR odbywa się lokalnie na Twoim komputerze. Dodatek nigdy nie przesyła przez sieć żadnego tekstu, obrazu, hasła, łącza ani statystyk użycia.
- **Zero automatycznego uruchamiania:** Odczytanie kodu QR **nigdy** nie otwiera automatycznie przeglądarki, pliku lokalnego, aplikacji telefonu, klienta poczty ani poleceń systemowych. Naciśnięcie `Enter` w oknie wyników zawsze kopiuje tekst — nigdy nie otwiera łącza.
- **Prywatność domyślnie:** Historia jest **domyślnie wyłączona** (na dysku nie powstaje plik `history.json`, dopóki sam jej nie włączysz). Hasła Wi-Fi oraz sekrety 2FA (`otpauth://`) są ukryte na ekranie, maskowane w mowie, domyślnie wykluczane z historii i chronione opcjonalnym czasowym czyszczeniem schowka.
- **Oczyszczane logi:** Żaden tekst kodu QR, adres URL, hasło, klucz Pix, zawartość schowka ani osobiste ścieżki plików nigdy nie są zapisywane w `nvda.log`.

### Uczciwe ograniczenia (czego NVDA QR Kit nie obiecuje)

- **To nie jest program antywirusowy ani sieciowy filtr antyphishingowy:** Potwierdzenie, że łącze QR korzysta z `https://`, dowodzi, że protokół jest szyfrowany i nie stanowi aktywnego schematu skryptowego, ale nie gwarantuje, że docelowa witryna jest godna zaufania. Zawsze sprawdź oznajmioną domenę docelową, zanim zdecydujesz się otworzyć łącze.
- **Weryfikacja Pix offline sprawdza strukturę, a nie bazy bankowe:** Weryfikacja struktury EMVCo TLV i ponowne obliczenie sumy kontrolnej CRC16-CCITT dowodzi, że kod Pix BR Code nie został uszkodzony ani ucięty, ale nie odpytuje Banku Centralnego (DICT) ani nie potwierdza tożsamości odbiorcy przez internet.
- **Nie odizoluje złośliwego oprogramowania już działającego w systemie Windows:** Czasowe automatyczne czyszczenie schowka skraca czas, przez jaki skopiowane sekrety pozostają w schowku, ale nie powstrzyma złośliwego oprogramowania, które już monitoruje schowek lub dysk systemu Windows.

---

## 2. Instalacja i wymagania

- **NVDA:** Wersja **2026.1** lub nowsza (64-bitowy system Windows 10 lub Windows 11). Przetestowano na **NVDA 2026.3.3**.
- **Zależności:** Wszystkie wymagane biblioteki (`Segno`, `zxing-cpp` i `Pillow`) są dołączone lokalnie wewnątrz pakietu dodatku. Nie jest wymagane połączenie z internetem, zewnętrzna instalacja Pythona ani pakiet redystrybucyjny Visual C++ 2013.
- **Instalacja:** Zainstaluj z oficjalnego sklepu z dodatkami NVDA (NVDA Add-on Store) albo otwórz plik `.nvda-addon` bezpośrednio przy uruchomionym NVDA i potwierdź instalację.

---

## 3. Skróty klawiszowe i ekonomia poleceń

NVDA QR Kit stosuje ścisłą **politykę jednego skrótu**, aby uniknąć kolizji z wbudowanymi poleceniami NVDA lub innymi dodatkami. W szczególności NVDA QR Kit celowo **nigdy** nie przypisuje skrótów `NVDA+Control+Shift+R` ani `NVDA+Control+Shift+C`, ponieważ pomyłkowe wciśnięcie lub pominięcie klawisza Shift w pobliżu `NVDA+Control+R` (przywrócenie konfiguracji) lub `NVDA+Control+C` (zapisanie konfiguracji) jest ryzykowne.

### Domyślny skrót globalny

| Skrót | Działanie |
| --- | --- |
| `NVDA+Control+Shift+Q` | Otwiera **Centrum NVDA QR Kit** (lub aktywuje warstwowy tryb poleceń klawisza Q, jeśli został włączony w Ustawieniach). |

### Bezpośrednie jednoliterowe skróty w Centrum

Gdy naciśniesz `NVDA+Control+Shift+Q`, NVDA QR Kit przechwytuje bieżący kontekst (aktywne okno, zaznaczony tekst, obiekt nawigatora oraz obecność obrazu w schowku) i natychmiast otwiera Centrum. Wewnątrz Centrum możesz poruszać się klawiszem `Tab` lub nacisnąć bezpośrednio literę dowolnej akcji — daje to błyskawiczne dwustopniowe sekwencje, takie jak `NVDA+Control+Shift+Q`, a następnie `G` lub `L`:

| Klawisz w Centrum | Działanie |
| --- | --- |
| `G` | Otwórz okno **Generowanie kodu QR** (wstępnie wypełnione z zaznaczenia, schowka lub obiektu nawigatora). |
| `F` | **Odczytaj kod QR z pliku** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Odczytaj kod QR ze schowka** (działa zarówno ze skopiowanymi zrzutami ekranu/obrazami, jak i z plikami graficznymi skopiowanymi przez `Ctrl+C` w Eksploratorze plików). |
| `W` | **Skanuj poprzednie okno** (skanuje okno, które miało fokus tuż przed otwarciem Centrum; zgodne z Kurtyną ekranu). |
| `S` | **Skanuj cały ekran** w poszukiwaniu kodów QR. |
| `O` | **Skanuj bieżący obiekt nawigatora** (obszar jego prostokąta ograniczającego) w poszukiwaniu kodów QR. |
| `B` | Otwórz okno **Skanowanie wsadowe** (wiele plików lub folder z opcjonalnymi podfolderami). |
| `C` | Otwórz okno **Porównaj dwa kody QR**. |
| `V` | Otwórz menedżer **Ulubionych**. |
| `H` | Otwórz okno **Historii** (widoczne, gdy Historia jest włączona w Ustawieniach). |
| `R` | **Powtórz ostatni odczytany wynik** na głos. |
| `P` | Otwórz **Preferencje NVDA QR Kit** w Ustawieniach NVDA. |
| `Ctrl+V` | Natychmiast odczytaj kod QR ze schowka. |
| `F1` | Otwórz ten podręcznik użytkownika w aktywnym języku NVDA. |
| `Esc` | Zamknij Centrum i przywróć fokus do poprzedniej aplikacji. |

### Opcjonalny warstwowy tryb klawisza Q (bez okna Centrum)

Jeśli wolisz warstwę poleceń w stylu JAWS bez otwierania okna Centrum, włącz opcję **Użyj warstwowego trybu poleceń klawisza Q pod NVDA+Control+Shift+Q** w **Menu NVDA -> Ustawienia -> Ustawienia -> NVDA QR Kit**. Naciśnięcie `NVDA+Control+Shift+Q` odtworzy wówczas krótki wysoki sygnał dźwiękowy i poczeka do 6 sekund na pojedynczą literę (`Q` – Centrum, `G` – generowanie, `L` – schowek, `F` – plik, `W` – okno, `S` – ekran, `O` – obiekt, `B` – skanowanie wsadowe, `C` – porównanie, `V` – ulubione, `H` – historia, `R` – powtórz, `P` – preferencje lub `Esc`, aby anulować).

### Dostosowywanie bezpośrednich skrótów

Każde pojedyncze polecenie NVDA QR Kit (w tym natychmiastowe **Szybkie generowanie kodu QR z zaznaczonego tekstu / schowka / obiektu nawigatora** oraz **Skopiuj treść ostatnio odczytanego kodu QR do schowka**) jest zarejestrowane bez domyślnego gestu w kategorii **NVDA QR Kit** w **Menu NVDA -> Ustawienia -> Zdarzenia wejścia**, dzięki czemu w dowolnym momencie możesz przypisać własne pojedyncze skróty do najczęściej używanych czynności.

### Wspólne skróty w oknach dialogowych

| Skrót | Zachowanie |
| --- | --- |
| `Enter` | Uruchamia **bezpieczny przycisk domyślny** (w Generowaniu: **Generuj QR**; w Wynikach dekodowania: **Kopiuj treść** — nigdy nie otwiera łącza!). |
| `Esc` | Zamyka okno dialogowe lub anuluje trwające skanowanie wsadowe. |
| `Ctrl+V` | (W Centrum i Wyniku dekodowania) Natychmiast odczytuje obraz lub plik kodu QR ze schowka. |
| `Ctrl+Shift+C` | (W oknie Generowania) Kopiuje wygenerowany obraz PNG kodu QR do schowka. |
| `Ctrl+S` | (W oknie Generowania) Otwiera okno „Zapisz plik PNG...”. |
| `Ctrl+C` | (Na listach: Wynik dekodowania, Ulubione, Historia) Kopiuje treść zaznaczonego elementu. |
| `Delete` | (W Ulubionych i Historii) Usuwa zaznaczony element po potwierdzeniu. |
| `F1` | Otwiera ten podręcznik. |

---

## 4. Praktyczne przewodniki krok po kroku

### Przykład 1: Płacenie i przyjmowanie płatności Pix (BR Code — weryfikacja w 100% offline)

#### Odczytywanie kodu QR Pix na stronie WWW, w pliku PDF lub ze schowka

1. Jeśli kod QR Pix jest wyświetlany w przeglądarce lub czytniku PDF, naciśnij `NVDA+Control+Shift+Q`, a następnie `W` (**Skanuj poprzednie okno**). Alternatywnie skopiuj obraz (`Prawy przycisk myszy -> Kopiuj obraz`) lub skopiuj plik graficzny w Eksploratorze plików (`Ctrl+C`) i naciśnij `NVDA+Control+Shift+Q`, a potem `L`.
2. NVDA oznajmi zwięzłe, bezpieczne podsumowanie, na przykład:  
   `"Odczytano 1 kod QR: Prawidłowy Pix (Statyczny), odbiorca Padaria Central, kwota BRL 24.50. Otwieranie szczegółów."`
3. W oknie **Wynik dekodowania QR** poruszaj się strzałkami po polu **Podsumowanie strukturalne**, aby sprawdzić:
   - **Walidacja:** `Prawidłowa struktura EMV, zweryfikowano CRC16` (lub wyraźne ostrzeżenie, jeśli suma kontrolna CRC16 jest nieprawidłowa lub uszkodzona!).
   - **Typ Pix:** Statyczny lub Dynamiczny.
   - **Odbiorca, Miasto, Kwota, Klucz Pix / Dynamiczny adres URL oraz TxID.**
4. Naciśnij `Enter` (**Kopiuj treść**) lub `Alt+P` (**Kopiuj Pix Kopiuj i Wklej**), aby skopiować zweryfikowany ciąg EMV do schowka i wkleić go w aplikacji bankowej.

#### Tworzenie własnego statycznego kodu QR Pix

1. Naciśnij `NVDA+Control+Shift+Q`, a następnie `G`, aby otworzyć okno **Generowanie kodu QR**.
2. W polu **Typ treści** wybierz **Statyczny Pix (BR Code)**.
3. Wypełnij pola kreatora:
   - **Klucz Pix:** CPF (11 cyfr z weryfikacją cyfr kontrolnych), CNPJ (14 cyfr), adres e-mail, numer telefonu w formacie E.164 (`+5521999998888`) lub losowy klucz UUID.
   - **Nazwa odbiorcy** (automatycznie normalizowana do standardu BACEN ASCII do 25 znaków) oraz **Miasto** (do 15 znaków).
   - **Kwota w BRL** (pozostaw puste dla kwoty otwartej) oraz opcjonalny **TxID** (domyślnie `***`).
4. Naciśnij **Utwórz treść z pól kreatora** (lub przejdź od razu do **Generuj QR** klawiszem `Enter`). NVDA QR Kit obliczy dokładny ciąg EMVCo TLV wraz z sumą kontrolną CRC16-CCITT, wygeneruje obraz QR, zdekoduje go lokalnie za pomocą `zxing-cpp`, aby potwierdzić 100% poprawności, oraz oznajmi wymiary i współczynnik kontrastu WCAG.
5. Naciśnij `Ctrl+Shift+C`, aby skopiować obraz QR, `Ctrl+S`, aby zapisać plik PNG, `Alt+S`, aby zapisać plik wektorowy SVG gotowy do druku, lub `Alt+U`, aby zapisać go w **Ulubionych** do szybkiego ponownego użycia.

---

### Przykład 2: Bezpieczne udostępnianie i odczytywanie sieci Wi-Fi

#### Odczytywanie kodu QR Wi-Fi bez ujawniania hasła na głos

1. Zeskanuj obraz kodu QR Wi-Fi z pliku (`F`), schowka (`L`) lub przeciągnij go i upuść w oknie Centrum.
2. NVDA powie: `"Odczytano 1 kod QR: Sieć Wi-Fi Office_5G, zabezpieczenia WPA. Hasło ukryte."` Zwróć uwagę, że hasło **nigdy nie jest wypowiadane automatycznie**, co chroni Twoją prywatność w miejscach publicznych lub podczas rozmów głosowych.
3. W oknie **Wynik dekodowania QR** pole pełnej nieprzetworzonej treści również maskuje hasło (`P:********`).
4. Naciśnij `Alt+L` (**Kopiuj klucz/sekret**), aby skopiować wyłącznie hasło Wi-Fi. NVDA oznajmi:  
   `"Sekret skopiowany do schowka. Zostanie automatycznie wyczyszczony za 30 sekund."`
5. Wklej hasło w ustawieniach Wi-Fi systemu Windows. Po 30 sekundach (czas można zmienić w Ustawieniach) NVDA QR Kit sprawdzi, czy w schowku nadal znajduje się to hasło, i automatycznie go wyczyści.
6. Jeśli chcesz odczytać hasło znak po znaku za pomocą mowy lub brajla, zaznacz pole **Pokaż ukryty sekret na ekranie** (`Alt+U`).

#### Tworzenie kodu QR Wi-Fi dla gości

1. Otwórz **Generowanie kodu QR** (`NVDA+Control+Shift+Q`, następnie `G`).
2. Wybierz **Sieć Wi-Fi** w polu **Typ treści**.
3. Wpisz **SSID**, wybierz **WPA/WPA2/WPA3**, **WEP** lub **Otwarta**, wprowadź hasło (pole maskowane) i opcjonalnie zaznacz **Sieć ukryta**. Znaki specjalne (`;`, `:`, `,`, `\`, `"`) są automatycznie poprzedzane znakiem ucieczki.
4. Naciśnij `Enter`, aby wygenerować i zweryfikować kod, a następnie zapisz go jako PNG lub SVG do wydrukowania albo udostępnienia.

---

### Przykład 3: Skanowanie kodu QR z rachunku (Boleto), 2FA lub WhatsApp Web bezpośrednio z ekranu

NVDA QR Kit potrafi przechwytywać aktywne okno za pomocą funkcji Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), która odczytuje zawartość okna **nawet przy włączonej Kurtynie ekranu NVDA**:

1. Ustaw fokus na karcie przeglądarki, portalu bankowym, WhatsApp Web, Discordzie lub pliku PDF wyświetlającym kod QR.
2. Naciśnij `NVDA+Control+Shift+Q`, a następnie wybierz:
   - `W`, aby zeskanować **poprzednie aktywne okno** (zalecane dla przeglądarek i plików PDF, działa z Kurtyną ekranu);
   - `S`, aby zeskanować **cały ekran**; lub
   - `O`, aby zeskanować wyłącznie **bieżący obiekt nawigatora NVDA** (idealne, gdy kursor nawigatora znajduje się na konkretnym obrazku).
3. Jeśli na tym samym ekranie lub w dokumencie znajduje się wiele kodów QR, okno wyników otwiera listę prezentującą dla każdego kodu **Typ**, **Podsumowanie**, **Położenie** (np. `Lewy górny`, `Środek`, `Prawy dolny`) oraz status **Bezpieczeństwa**. Użyj strzałek Góra/Dół na liście, aby sprawdzić każdy kod QR bez utraty fokusu.

---

### Przykład 4: Przenoszenie tekstu lub linków między komputerem a smartfonem

1. Zaznacz dowolny tekst lub adres URL w Notatniku, programie Word albo przeglądarce (lub skopiuj go do schowka).
2. Naciśnij `NVDA+Control+Shift+Q`, a następnie `G`. Pole **Treść** zostanie automatycznie wypełnione zaznaczeniem (priorytet: Zaznaczenie -> Schowek -> Obiekt nawigatora).
3. Naciśnij `Enter`, aby wygenerować i zweryfikować kod. Osoby słabowidzące lub widzący współpracownicy mogą zeskanować podgląd wizualny bezpośrednio z ekranu, a Ty możesz nacisnąć `Ctrl+Shift+C`, aby skopiować mapę bitową PNG i wkleić ją w WhatsAppie, Wordzie lub wiadomości e-mail.
4. Aby pracować jeszcze szybciej jednym skrótem, przypisz własny gest w **Menu NVDA -> Ustawienia -> Zdarzenia wejścia -> NVDA QR Kit** do polecenia **Szybko wygeneruj kod QR z zaznaczonego tekstu i skopiuj obraz do schowka**.

---

### Przykład 5: Wykrywanie podejrzanych linków i złośliwych kodów QR

Złośliwe kody QR („quishing”) często próbują uruchamiać skrypty, wywoływać lokalne mechanizmy systemu Windows, podszywać się pod domeny lub ukrywać cel za skracaczami adresów. NVDA QR Kit wymusza rygorystyczną politykę bezpieczeństwa typu **fail-closed**:

- **Zablokowane na stałe (nie można otworzyć):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, lokalne ścieżki systemu Windows (`C:\...`), udziały sieciowe UNC (`\\serwer\udział`) oraz wszelkie nieznane niestandardowe schematy URI — nawet jeśli zostały zaciemnione różną wielkością liter, tabulatorami czy spacjami. Przycisk **Otwórz w przeglądarce** zostaje wówczas wyłączony z etykietą **„Otwieranie zablokowane ze względów bezpieczeństwa”**.
- **Wyraźnie sygnalizowane ostrzeżenia przed podszywaniem się:**
  - **Osadzone poświadczenia (`https://mojbank.pl@oszustwo.xyz`):** Ostrzega Cię i wyświetla prawdziwą domenę docelową (`oszustwo.xyz`).
  - **Punycode / homografy IDN (`xn--...` lub mieszane litery łacińskie i cyrylicy):** Wyświetla dosłowną nazwę hosta w punycode i ostrzega przed łudząco podobnymi domenami.
  - **Niewidoczne znaki lub znaki nadpisania kierunku tekstu (`U+202E`):** Wyraźnie ostrzega o wykryciu ukrytych znaków sterujących odwracających tekst.
  - **Skracacze adresów URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de` itp.):** Ostrzega, że prawdziwego adresu docelowego nie da się sprawdzić offline.
  - **Nieszyfrowany protokół `http://`:** Ostrzega, że połączenie nie korzysta z HTTPS.
- **Jawne dwustopniowe otwieranie:** Naciśnięcie `Enter` zawsze kopiuje tekst. Aby otworzyć dozwolone łącze `https://` lub `http://`, naciśnij `Alt+O` (**Otwórz w przeglądarce...**), uważnie zapoznaj się z oknem potwierdzenia podającym dokładny **Schemat**, **Domenę docelową** oraz wszelkie ostrzeżenia, a następnie potwierdź przyciskiem **Tak**.

---

### Przykład 6: Własny wygląd, szablony i logo centralne (weryfikowane bezwzrokowo)

Osoby niewidome mogą z pełnym zaufaniem tworzyć atrakcyjne wizualnie, firmowe kody QR bez zgadywania, czy aparat telefonu zdoła je odczytać:

1. W oknie **Generowanie kodu QR** wybierz **Szablon wyglądu**:
   - **Wysoki kontrast (standard):** Czarny na białym (kontrast WCAG 21:1), ECC M, skala 10.
   - **Druk wektorowy (SVG):** ECC Q, ostre renderowanie wektorowe do dokumentów drukowanych.
   - **Duży plakat:** Skala 24, strefa ciszy 6, wysoka rozdzielczość na tablice i plakaty.
   - **Bezpieczne logo centralne (ECC H):** Ciemny granat na białym, zaokrąglone moduły i znaczniki, ECC H (30% odzyskiwania błędów).
   - **Słabe widzenie (żółty na czarnym):** Dobrze widoczna odwrócona polaryzacja (kontrast 19,6:1).
2. Naciśnij **Zaawansowane opcje wyglądu i korekcji błędów...** (`Alt+A`), aby dostosować:
   - **Poziom korekcji błędów (`L`, `M`, `Q`, `H`)**, **Skalę (2–40 px/moduł)**, **Strefę ciszy (0–16 modułów; ostrzega poniżej minimum ISO 4)**, **Stałą wersję (Automatycznie lub 1–40)** oraz **Jawne kodowanie UTF-8 ECI**.
   - **Kolory (hex):** Bieżący odczyt współczynnika kontrastu WCAG ostrzega, jeśli kontrast spadnie poniżej `4,5:1` lub gdy polaryzacja jest odwrócona.
   - **Kształt modułów** (`Kwadratowe`, `Zaokrąglone`, `Kropki / Kółka`, `Romby`) oraz **Styl narożnych znaczników** (`Kwadratowe`, `Zaokrąglone`, `Okrągłe`).
   - **Logo centralne:** Akceptuje wyłącznie obrazy rastrowe (`PNG`, `JPEG`, `BMP`, `WebP` — logotypy SVG są rygorystycznie odrzucane ze względów bezpieczeństwa). Dodanie logo automatycznie podnosi poziom korekcji błędów do **H (30%)**, dodaje ochronny margines tła, ostrzega powyżej **18%** pokrycia i wymusza twardy limit bezpieczeństwa **22%**.
3. Kliknij **Generuj QR**. NVDA QR Kit przeprowadza rzeczywistą lokalną próbę dekodowania wyrenderowanego pliku PNG przy użyciu `zxing-cpp` i zapisuje obiektywny raport w polu **Podsumowanie wygenerowanego obrazu**: wynik weryfikacji (zaliczona/niezaliczona), dokładne wymiary w pikselach, wersję QR, sugerowany rozmiar wydruku w centymetrach przy 300 DPI, zalecaną odległość skanowania, współczynnik kontrastu oraz dokładny procent pokrycia logo.
4. Kliknij **Zapisz własny szablon...** (`Alt+W`), aby zachować własną kombinację kolorów i stylu do późniejszego wykorzystania.

---

### Przykład 7: Skanowanie wsadowe folderów i eksport raportów

1. Naciśnij `NVDA+Control+Shift+Q`, a następnie `B`, aby otworzyć **Skanowanie wsadowe** (lub przeciągnij i upuść wiele plików graficznych w oknie Centrum).
2. Użyj przycisków **Dodaj pliki...** (`Alt+P`) lub **Wybierz folder...** (`Alt+F`) oraz opcjonalnie zaznacz **Uwzględnij podfoldery** (`Alt+O`).
3. Naciśnij **Rozpocznij skanowanie wsadowe** (`Enter`). Przetwarzanie odbywa się w wątku w tle, dzięki czemu NVDA nigdy się nie zawiesza i okresowo informuje o postępie. Naciśnij `Esc` lub **Anuluj skanowanie** (`Alt+A`), aby wcześniej przerwać operację.
4. Przejrzyj listę wyników (`Alt+W`). Naciśnij **Sprawdź zaznaczony** (`Alt+S`), aby otworzyć pełne okno **Wynik dekodowania QR** dla wybranego pliku.
5. Wyeksportuj pełny raport wsadowy w formacie **TXT** (`Alt+T`), **CSV** (`Alt+C`) lub **JSON** (`Alt+J`). Poufne hasła i sekrety 2FA pozostają zamaskowane w wyeksportowanych raportach.

---

### Przykład 8: Porównywanie dwóch kodów QR

Chcesz sprawdzić, czy wydrukowana naklejka, faktura lub kod QR przesłany przez inną osobę zgadza się z Twoim oficjalnym kodem Pix lub adresem strony?

1. Naciśnij `NVDA+Control+Shift+Q`, a następnie `C`, aby otworzyć okno **Porównaj dwa kody QR**.
2. Dla **QR 1** i **QR 2** wybierz dowolną kombinację źródeł: **Plik graficzny**, **Obraz ze schowka**, **Zapisany ulubiony** lub **Zwykły tekst**.
3. Naciśnij `Enter` (**Porównaj kody QR**). NVDA natychmiast oznajmi, czy kody są **Identyczne**, albo wymieni każdą dokładną różnicę — na przykład zmienioną domenę URL, innego odbiorcę Pix, inny klucz Pix, zmienioną kwotę lub nieprawidłową sumę CRC16!

---

### Przykład 9: Kreatory strukturalne oraz eksport tekstowy i brajlowski Unicode

W oknie **Generowanie kodu QR -> Typ treści** masz również do dyspozycji kreatory z podpowiedziami dla:
- **Kontakt (vCard 3.0):** Imię i nazwisko, telefon, e-mail, firma/organizacja, strona internetowa, notatka.
- **Lokalizacja (Geo):** Szerokość geograficzna, długość geograficzna i opcjonalna nazwa miejsca (`geo:`).
- **E-mail (`mailto:`):** Odbiorca, temat i treść wiadomości.
- **Numer telefonu (`tel:`)** oraz **Wiadomość SMS (`smsto:`)**.
- **Wydarzenie kalendarza (`BEGIN:VEVENT`):** Tytuł, daty/godziny rozpoczęcia i zakończenia (`RRRRMMDD` lub `RRRRMMDDTGGMMSS`), lokalizacja, opis.

Po wygenerowaniu dowolnego kodu QR przycisk **Eksportuj tekst / Braille'a...** (`Alt+B`) pozwala skopiować lub zapisać:
- **Tekst Unicode z półblokami** (`█`, `▀`, `▄`) do terminali i notatek tekstowych.
- **Wzór Braille'a Unicode (`U+2800`–`U+28FF`)** do eksploracji dotykowej/edukacyjnej lub druku na drukarce brajlowskiej. *Uczciwa uwaga: standardowy 40-znakowy monitor brajlowski wyświetla tylko jeden wiersz naraz i nie może pokazać całej dwuwymiarowej matrycy QR jednocześnie, a zapis brajlowski nie zastępuje obrazu PNG/SVG dla aparatów w smartfonach.*

---

### Przykład 10: Ulubione i opcjonalna historia

- **Ulubione (`NVDA+Control+Shift+Q`, następnie `V`):** Zapisuj jawnie często używane kody QR (Twój kod Pix, sieć Wi-Fi dla gości, wizytówkę vCard, stronę WWW). Generuj ponownie jednym naciśnięciem `Enter`, kopiuj (`Ctrl+C`), zmieniaj nazwę (`Alt+N`), usuwaj (`Delete`) lub twórz kopie zapasowe i przenoś dane między komputerami za pomocą **Eksportuj JSON...** (`Alt+E`) oraz **Importuj JSON...** (`Alt+I`).
- **Historia (`NVDA+Control+Shift+Q`, następnie `H`):** Domyślnie wyłączona. Włącz ją tylko wtedy, gdy tego potrzebujesz, w **Ustawienia NVDA -> NVDA QR Kit**. Poufne kody Wi-Fi i 2FA są domyślnie wykluczone, liczba zapisywanych wpisów jest ograniczona (domyślnie 30 elementów), a całą historię możesz natychmiast usunąć przyciskiem **Wyczyść całą historię** lub podczas wyłączania tej funkcji.

---

## 5. Przegląd ustawień

Otwórz **Menu NVDA -> Ustawienia -> Ustawienia -> NVDA QR Kit** (lub naciśnij `NVDA+Control+Shift+Q`, a następnie `P`):

- **Domyślny poziom korekcji błędów:** `L` (7%), `M` (15%, zalecany), `Q` (25%) lub `H` (30%).
- **Domyślna skala modułu:** od 2 do 40 pikseli na moduł (domyślnie `10`).
- **Domyślna strefa ciszy:** od 0 do 16 modułów (domyślnie `4`, minimum ISO).
- **Domyślny szablon wyglądu:** Wbudowany lub własny zapisany szablon.
- **Automatycznie weryfikuj wygenerowane kody QR lokalnie:** Domyślnie włączone; przeprowadza dekodowanie zwrotne każdego wygenerowanego pliku PNG za pomocą `zxing-cpp`.
- **Odtwarzaj subtelne dźwięki postępu:** Domyślnie włączone; odtwarza dyskretne sygnały podczas dłuższych skanowań oraz w warstwowym trybie poleceń.
- **Maksymalny rozmiar pliku obrazu do dekodowania (MB):** od 1 do 50 MB (domyślnie `20` MB; ochrona przed bombami dekompresyjnymi odrzuca również obrazy powyżej 40 megapikseli).
- **Automatycznie czyść skopiowane sekrety ze schowka po (sekundy):** od 0 do 300 sekund (domyślnie `30`; ustaw `0`, aby wyłączyć).
- **Użyj warstwowego trybu poleceń klawisza Q pod NVDA+Control+Shift+Q:** Domyślnie wyłączone (Centrum otwiera się bezpośrednio).
- **Włącz lokalną historię QR:** Domyślnie wyłączone (zapisywane w bazowym profilu NVDA, dzięki czemu przełączanie profili nigdy nie zmieni przypadkowo ustawień prywatności).
- **Maksymalna liczba przechowywanych elementów historii:** od 5 do 200 elementów (domyślnie `30`).
- **Wyklucz poufne kody (hasła Wi-Fi, 2FA) z historii:** Domyślnie włączone.
- **Wyczyść zapisaną historię teraz:** Natychmiast usuwa plik `history.json` z dysku.

Wszystkie dane użytkownika (`favorites.json`, `presets.json` oraz opcjonalny plik `history.json`) są przechowywane w folderze `<NVDA configPath>\nvdaQrKit\`, co zapewnia pełną zgodność zarówno z zainstalowanymi, jak i przenośnymi kopiami NVDA.

---

## 6. Rozwiązywanie problemów

- **„Nie znaleziono kodu QR na obrazie”:** Upewnij się, że kod QR nie jest przycięty przy krawędziach i ma wyraźny biały margines (strefę ciszy). W przypadku małych obrazów na stronach internetowych spróbuj powiększyć stronę (`Ctrl++`) i ponownie zeskanować okno (`W`).
- **Skanowanie okna nic nie zwraca w chronionej aplikacji DRM:** Niektóre chronione aplikacje wideo lub bankowe blokują przechwytywanie okna przez system operacyjny. Wykonaj zrzut ekranu do schowka lub zapisz obraz kodu QR i odczytaj go za pomocą `L` (schowek) lub `F` (plik).
- **Wygenerowany kod QR nie przeszedł lokalnej weryfikacji czytelności:** Zmniejsz procent pokrycia logo centralnego (pozostań na poziomie 16–18% lub niższym), wybierz parę kolorów o wyższym kontraście (celuj w ≥ 4,5:1) albo wróć do kwadratowych modułów.
- **Bezpieczny pulpit NVDA (UAC / ekran blokady):** Okna wyboru plików, zapis na dysk, przechwytywanie ekranu oraz uruchamianie zewnętrznej przeglądarki są celowo wyłączone na bezpiecznym pulpicie systemu Windows ze względów bezpieczeństwa.

---

## 7. Licencja i podziękowania dla projektów zewnętrznych

NVDA QR Kit jest wolnym oprogramowaniem udostępnianym na licencji **GNU General Public License v2.0** (`COPYING.txt`).

Dołączone biblioteki uruchomieniowe działające offline (pełne treści licencji w pliku `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (koder kodów QR ISO/IEC 18004 w czystym Pythonie).
- **zxing-cpp 3.2.3** — Apache-2.0 (dekoder C++ wielu kodów QR działający offline).
- **Pillow 13.0.0** — MIT-CMU (wczytywanie obrazów rastrowych offline, korekcja orientacji EXIF oraz niestandardowe renderowanie kodów QR).
