# NVDA QR Kit — Manuel d'utilisation

**Auteur :** Melhym Quemel  
**Version :** 1.0.0  
**Compatibilité :** NVDA 2026.1 ou version ultérieure (64 bits, Python 3.13+ ; testé jusqu'à NVDA 2026.3.3)  
**Licence :** Licence publique générale GNU v2.0 (GPL-2.0)

---

## 1. Présentation et garantie 100 % hors ligne

**NVDA QR Kit** est une boîte à outils complète, accessible et **100 % hors ligne** dédiée aux codes QR pour NVDA. Elle permet aux utilisateurs aveugles et malvoyants à la fois de **lire** des codes QR en toute sécurité depuis des fichiers, des captures d'écran, le presse-papiers ou des fenêtres actives, et de **créer** des codes QR visuellement soignés, de haute qualité et auto-vérifiés au format PNG, SVG, texte Unicode ou Braille Unicode — avec un retour complet non visuel et zéro trafic Internet.

### Ce que garantit NVDA QR Kit

- **Fonctionnement 100 % hors ligne :** chaque étape de génération, de rendu visuel, de calcul de contraste, de vérification Pix EMV/CRC16 et de décodage de code QR s'exécute localement sur votre ordinateur. L'extension ne transmet jamais de texte, d'image, de mot de passe, de lien ni de statistique d'utilisation sur le réseau.
- **Aucune exécution automatique :** la lecture d'un code QR n'ouvre **jamais** automatiquement un navigateur, un fichier local, une application d'appel ou de messagerie, ni une commande système. Appuyer sur `Entrée` dans la boîte de dialogue des résultats copie toujours le texte — sans jamais ouvrir de lien.
- **Confidentialité par défaut :** l'historique est **désactivé par défaut** (aucun fichier `history.json` n'existe sur le disque tant que vous ne l'activez pas volontairement). Les mots de passe Wi-Fi et les secrets 2FA (`otpauth://`) sont masqués à l'écran, occultés dans la synthèse vocale, exclus de l'historique par défaut et protégés par un effacement temporisé optionnel du presse-papiers.
- **Journalisation assainie :** aucun texte de code QR, aucune URL, aucun mot de passe, aucune clé Pix, aucun contenu du presse-papiers ni aucun chemin de fichier personnel n'est jamais écrit dans `nvda.log`.

### Limites honnêtes (ce que NVDA QR Kit ne promet pas)

- **Ce n'est ni un antivirus ni un filtre anti-hameçonnage en ligne :** confirmer qu'un lien QR utilise `https://` prouve que le protocole est chiffré et qu'il ne s'agit pas d'un protocole de script actif, mais ne garantit pas que le site de destination est digne de confiance. Vérifiez toujours le domaine de destination annoncé avant de décider d'ouvrir un lien.
- **La validation Pix hors ligne vérifie la structure, pas les bases bancaires :** vérifier la structure EMVCo TLV et recalculer la somme de contrôle CRC16-CCITT prouve que le Pix BR Code n'a pas été corrompu ni tronqué, mais n'interroge pas la Banque centrale (DICT) et ne vérifie pas l'identité du bénéficiaire en ligne.
- **Impossible d'isoler un logiciel malveillant déjà actif sous Windows :** l'effacement automatique temporisé réduit la durée pendant laquelle les secrets copiés restent dans le presse-papiers, mais ne peut pas bloquer un programme malveillant qui surveille déjà votre presse-papiers ou votre disque Windows.

---

## 2. Installation et configuration requise

- **NVDA :** version **2026.1** ou ultérieure (Windows 10 ou Windows 11 64 bits). Testé sur **NVDA 2026.3.3**.
- **Dépendances :** toutes les bibliothèques nécessaires (`Segno`, `zxing-cpp` et `Pillow`) sont intégrées localement dans le paquet de l'extension. Aucune connexion Internet, installation externe de Python ni redistribuable Visual C++ 2013 n'est requis.
- **Installation :** installez l'extension depuis l'Add-on Store officiel de NVDA, ou ouvrez directement le fichier `.nvda-addon` lorsque NVDA est en cours d'exécution et confirmez la boîte de dialogue.

---

## 3. Raccourcis clavier et économie de commandes

NVDA QR Kit applique une **politique stricte de raccourci unique** afin d'éviter tout conflit avec les commandes natives de NVDA ou d'autres extensions. En particulier, NVDA QR Kit n'attribue **jamais** `NVDA+Control+Shift+R` ni `NVDA+Control+Shift+C`, car une erreur de frappe sur la touche Maj près de `NVDA+Control+R` (rétablir la configuration) ou `NVDA+Control+C` (enregistrer la configuration) serait risquée.

### Raccourci global par défaut

| Raccourci | Action |
| --- | --- |
| `NVDA+Control+Shift+Q` | Ouvre le **Hub NVDA QR Kit** (ou active le mode de commandes en couches par touche Q s'il est activé dans les paramètres). |

### Raccourcis directs à une lettre dans le Hub

Lorsque vous appuyez sur `NVDA+Control+Shift+Q`, NVDA QR Kit capture votre contexte actuel (fenêtre active, texte sélectionné, objet navigateur et présence d'une image dans le presse-papiers) et ouvre immédiatement le Hub. Dans le Hub, vous pouvez naviguer avec `Tab` ou appuyer directement sur une lettre d'action — ce qui vous offre des séquences instantanées en deux temps telles que `NVDA+Control+Shift+Q` suivi de `G` ou `L` :

| Touche dans le Hub | Action |
| --- | --- |
| `G` | Ouvrir la boîte de dialogue **Générer un code QR** (préremplie depuis la sélection, le presse-papiers ou l'objet navigateur). |
| `F` | **Lire un code QR depuis un fichier** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Lire un code QR depuis le presse-papiers** (fonctionne avec les captures d'écran/images copiées ET les fichiers image copiés avec `Ctrl+C` dans l'Explorateur de fichiers). |
| `W` | **Analyser la fenêtre précédente** (analyse la fenêtre qui avait le focus juste avant l'ouverture du Hub ; compatible avec le Rideau d'écran). |
| `S` | **Analyser tout l'écran** à la recherche de codes QR. |
| `O` | **Analyser l'objet navigateur actuel** (sa zone délimitée à l'écran) pour détecter des codes QR. |
| `B` | Ouvrir la boîte de dialogue **Analyse par lot** (plusieurs fichiers ou un dossier avec sous-dossiers en option). |
| `C` | Ouvrir la boîte de dialogue **Comparer deux codes QR**. |
| `V` | Ouvrir le gestionnaire de **Favoris**. |
| `H` | Ouvrir la boîte de dialogue **Historique** (visible lorsque l'historique est activé dans les paramètres). |
| `R` | **Répéter le dernier résultat** décodé à voix haute. |
| `P` | Ouvrir les **Préférences de NVDA QR Kit** dans les paramètres de NVDA. |
| `Ctrl+V` | Lire immédiatement un code QR depuis le presse-papiers. |
| `F1` | Ouvrir ce manuel d'utilisation dans la langue active de NVDA. |
| `Esc` | Fermer le Hub et rendre le focus à votre application précédente. |

### Mode optionnel de commandes en couches par touche Q (sans fenêtre Hub)

Si vous préférez une couche de commandes discrète à la manière de JAWS, sans ouvrir la fenêtre du Hub, activez **Utiliser le mode de commandes en couches (touche Q) avec NVDA+Control+Shift+Q** dans **Menu NVDA -> Préférences -> Paramètres -> NVDA QR Kit**. Appuyer sur `NVDA+Control+Shift+Q` émet alors un bref signal aigu et attend jusqu'à 6 secondes une seule lettre (`Q` Hub, `G` générer, `L` presse-papiers, `F` fichier, `W` fenêtre, `S` écran, `O` objet, `B` lot, `C` comparer, `V` favoris, `H` historique, `R` répéter, `P` préférences, ou `Esc` pour annuler).

### Personnalisation des raccourcis directs

Chaque commande individuelle de NVDA QR Kit (y compris **Générer rapidement un code QR depuis le texte sélectionné / le presse-papiers / l'objet navigateur** et **Copier le contenu du dernier code QR décodé**) est enregistrée sans geste par défaut dans la catégorie **NVDA QR Kit** de **Menu NVDA -> Préférences -> Gestes de commande**, afin que vous puissiez attribuer à tout moment des raccourcis directs à vos actions favorites.

### Raccourcis communs aux boîtes de dialogue

| Raccourci | Comportement |
| --- | --- |
| `Entrée` | Déclenche le **bouton sûr par défaut** (dans Générer : **Générer le code QR** ; dans Résultat du code QR décodé : **Copier le contenu** — n'ouvre jamais un lien !). |
| `Esc` | Ferme la boîte de dialogue ou annule une analyse par lot en cours. |
| `Ctrl+V` | (Dans le Hub et dans Résultat du code QR décodé) Lit immédiatement une image ou un fichier QR depuis le presse-papiers. |
| `Ctrl+Shift+C` | (Dans la boîte de dialogue Générer) Copie l'image PNG du code QR généré dans le presse-papiers. |
| `Ctrl+S` | (Dans la boîte de dialogue Générer) Ouvre « Enregistrer le fichier PNG... ». |
| `Ctrl+C` | (Dans les listes : Résultats décodés, Favoris, Historique) Copie le contenu de l'élément sélectionné. |
| `Suppr` | (Dans Favoris et Historique) Supprime l'élément sélectionné après confirmation. |
| `F1` | Ouvre ce manuel d'utilisation. |

---

## 4. Guides pratiques étape par étape

### Exemple 1 : Payer et recevoir avec Pix (BR Code — vérification 100 % hors ligne)

#### Lire un code QR Pix sur un site Web, un PDF ou dans le presse-papiers

1. Si un code QR Pix s'affiche dans votre navigateur ou votre lecteur PDF, appuyez sur `NVDA+Control+Shift+Q` puis sur `W` (**Analyser la fenêtre précédente**). Vous pouvez également copier l'image (`Clic droit -> Copier l'image`) ou copier un fichier image dans l'Explorateur de fichiers (`Ctrl+C`), puis appuyer sur `NVDA+Control+Shift+Q` suivi de `L`.
2. NVDA annonce un résumé concis et sûr, par exemple :  
   `« 1 code QR lu : Pix valide (Statique), bénéficiaire Padaria Central, montant BRL 24.50. Ouverture des détails. »`
3. Dans la boîte de dialogue **Résultat du code QR décodé**, parcourez le **Résumé structuré** avec les flèches pour vérifier :
   - **Validation :** structure EMV valide et CRC16 vérifié (ou avertissement explicite si la somme de contrôle CRC16 est invalide ou corrompue !).
   - **Type Pix :** Statique ou Dynamique.
   - **Bénéficiaire, Ville, Montant, Clé Pix / URL dynamique et TxID.**
4. Appuyez sur `Entrée` (**Copier le contenu**) ou sur `Alt+P` (**Copier le code Pix Copier-Coller**) pour copier la chaîne EMV vérifiée dans le presse-papiers et la coller dans votre application bancaire.

#### Créer votre propre code QR Pix statique

1. Appuyez sur `NVDA+Control+Shift+Q`, puis sur `G` pour ouvrir **Générer un code QR**.
2. Dans **Type de contenu**, sélectionnez **Pix statique (BR Code)**.
3. Remplissez les champs guidés :
   - **Clé Pix :** CPF (11 chiffres, chiffres de contrôle vérifiés), CNPJ (14 chiffres), adresse e-mail, téléphone au format E.164 (`+5521999998888`) ou clé aléatoire UUID.
   - **Nom du bénéficiaire** (normalisé automatiquement en ASCII BACEN jusqu'à 25 caractères) et **Ville** (jusqu'à 15 caractères).
   - **Montant en BRL** (laissez vide pour un montant libre) et **TxID** facultatif (`***` par défaut).
4. Activez **Construire le contenu depuis les champs de l'assistant** (ou passez directement à **Générer le code QR** avec `Entrée`). NVDA QR Kit calcule la chaîne EMVCo TLV exacte ainsi que la somme de contrôle CRC16-CCITT, génère l'image QR, la relit localement avec `zxing-cpp` pour certifier une exactitude de 100 %, et annonce les dimensions ainsi que le rapport de contraste WCAG.
5. Appuyez sur `Ctrl+Shift+C` pour copier l'image QR, `Ctrl+S` pour enregistrer le PNG, `Alt+S` pour enregistrer un fichier SVG prêt à imprimer, ou `Alt+V` pour l'enregistrer dans les **Favoris** afin de le réutiliser rapidement.

---

### Exemple 2 : Partager et lire des réseaux Wi-Fi en toute sécurité

#### Lire un code QR Wi-Fi sans exposer le mot de passe à voix haute

1. Analysez une image de code QR Wi-Fi depuis un fichier (`F`), le presse-papiers (`L`), ou par glisser-déposer sur le Hub.
2. NVDA prononce : `« 1 code QR lu : Réseau Wi-Fi Office_5G, sécurité WPA. Mot de passe masqué. »` Notez que le mot de passe n'est **jamais prononcé automatiquement**, ce qui protège votre confidentialité dans les lieux partagés ou lors d'appels vocaux.
3. Dans **Résultat du code QR décodé**, le contenu brut masque également le mot de passe (`P:********`).
4. Appuyez sur `Alt+L` (**Copier la clé / le secret**) pour copier uniquement le mot de passe Wi-Fi. NVDA annonce :  
   `« Secret copié dans le presse-papiers. Il sera effacé automatiquement dans 30 secondes. »`
5. Collez le mot de passe dans les paramètres Wi-Fi de Windows. Après 30 secondes (configurable dans les paramètres), NVDA QR Kit vérifie si votre presse-papiers contient encore ce mot de passe et l'efface automatiquement.
6. Si vous devez lire le mot de passe caractère par caractère en parole ou en braille, cochez **Afficher le secret caché à l'écran** (`Alt+H`).

#### Créer un code QR Wi-Fi pour vos invités

1. Ouvrez **Générer un code QR** (`NVDA+Control+Shift+Q`, puis `G`).
2. Sélectionnez **Réseau Wi-Fi** dans **Type de contenu**.
3. Saisissez le **SSID**, choisissez **WPA/WPA2/WPA3**, **WEP** ou **Ouvert**, indiquez le mot de passe (champ masqué) et cochez éventuellement **Réseau masqué**. Les caractères spéciaux (`;`, `:`, `,`, `\`, `"`) sont échappés automatiquement.
4. Appuyez sur `Entrée` pour générer et vérifier le code, puis enregistrez-le en PNG ou SVG pour l'imprimer ou le partager.

---

### Exemple 3 : Analyser un boleto, un code 2FA ou WhatsApp Web directement à l'écran

NVDA QR Kit peut capturer la fenêtre active à l'aide de l'API Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), ce qui lit le contenu de la fenêtre **même lorsque le Rideau d'écran de NVDA est activé** :

1. Placez le focus sur l'onglet du navigateur, le portail bancaire, WhatsApp Web, Discord ou le PDF affichant le code QR.
2. Appuyez sur `NVDA+Control+Shift+Q`, puis sur :
   - `W` pour analyser la **fenêtre active précédente** (recommandé pour les navigateurs et les PDF ; fonctionne avec le Rideau d'écran) ;
   - `S` pour analyser **tout l'écran** ; ou
   - `O` pour analyser uniquement l'**objet navigateur actuel de NVDA** (idéal lorsque le curseur navigateur est positionné sur une image précise).
3. Si plusieurs codes QR figurent sur le même écran ou document, la boîte de dialogue des résultats ouvre une liste indiquant pour chaque code son **Type**, son **Résumé**, sa **Position** (par exemple haut-gauche, centre, bas-droite) et son statut de **Sécurité**. Utilisez les flèches Haut/Bas dans la liste pour inspecter chaque code QR sans perdre le focus.

---

### Exemple 4 : Transférer du texte ou des liens entre ordinateur et smartphone

1. Sélectionnez n'importe quel texte ou URL dans le Bloc-notes, Word ou votre navigateur (ou copiez-le dans le presse-papiers).
2. Appuyez sur `NVDA+Control+Shift+Q`, puis sur `G`. Le champ **Contenu** est automatiquement prérempli depuis votre sélection (priorité : Sélection -> Presse-papiers -> Objet navigateur).
3. Appuyez sur `Entrée` pour générer et vérifier. Les utilisateurs malvoyants ou les collègues voyants peuvent scanner directement l'aperçu visuel, ou vous pouvez appuyer sur `Ctrl+Shift+C` pour copier l'image PNG et la coller dans WhatsApp, Word ou un e-mail.
4. Pour un flux encore plus rapide en une seule touche, attribuez un geste personnel dans **Gestes de commande NVDA -> NVDA QR Kit** à **Générer rapidement un code QR depuis le texte sélectionné et copier l'image dans le presse-papiers**.

---

### Exemple 5 : Repérer les liens suspects et les codes QR malveillants

Les codes QR malveillants (« quishing ») tentent souvent d'exécuter des scripts, de lancer des gestionnaires locaux Windows, de maquiller des domaines ou de se cacher derrière des raccourcisseurs d'URL. NVDA QR Kit applique une politique de sécurité à **blocage par défaut** (*fail-closed*) :

- **Bloqués en permanence (ouverture impossible) :** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, les chemins locaux Windows (`C:\...`), les partages réseau UNC (`\\server\share`) et tout protocole URI personnalisé inconnu — même obfusqué avec des majuscules/minuscules mélangées, des tabulations ou des espaces. Le bouton **Ouvrir dans le navigateur** se désactive et affiche **« Ouverture bloquée par sécurité »**.
- **Avertissements d'usurpation clairement signalés :**
  - **Identifiants intégrés (`https://mybank.com@scam.xyz`) :** vous alerte et affiche le véritable domaine de destination (`scam.xyz`).
  - **Punycode / IDN homographes (`xn--...` ou mélange de caractères latins et cyrilliques) :** affiche l'hôte punycode littéral et met en garde contre les domaines sosies.
  - **Caractères invisibles ou de forçage bidirectionnel (`U+202E`) :** signale explicitement la présence de caractères de contrôle masqués inversant l'ordre du texte.
  - **Raccourcisseurs d'URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, etc.) :** avertit que la véritable destination finale ne peut pas être vérifiée hors ligne.
  - **Protocole `http://` non chiffré :** avertit que la connexion n'utilise pas HTTPS.
- **Ouverture explicite en deux étapes :** appuyer sur `Entrée` copie toujours le texte. Pour ouvrir un lien `https://` ou `http://` autorisé, appuyez sur `Alt+O` (**Ouvrir dans le navigateur...**), lisez attentivement la boîte de confirmation annonçant le **Protocole**, le **Domaine de destination** et les éventuels avertissements, puis confirmez par **Oui**.

---

### Exemple 6 : Personnalisation visuelle, préréglages et logos centraux (vérifiés sans vision)

Les utilisateurs aveugles peuvent créer en toute confiance des codes QR esthétiques et personnalisés sans devoir deviner si une caméra pourra les lire :

1. Dans **Générer un code QR**, choisissez un **Préréglage d'apparence** :
   - **High Contrast Standard (Contraste élevé standard) :** noir sur blanc (contraste WCAG 21:1), ECC M, échelle 10.
   - **Vector Print (SVG) (Impression vectorielle SVG) :** ECC Q, tracé vectoriel net pour les documents imprimés.
   - **Large Poster (Grande affiche) :** échelle 24, zone calme 6, haute résolution pour la signalétique murale.
   - **Safe Central Logo (ECC H) (Logo central sûr ECC H) :** bleu marine foncé sur blanc, modules et repères d'angle arrondis, ECC H (30 % de récupération d'erreur).
   - **Low Vision (Yellow on Black) (Basse vision, jaune sur noir) :** polarité inversée à haute visibilité (contraste 19,6:1).
2. Activez **Options avancées d'apparence et de correction...** (`Alt+A`) pour personnaliser :
   - **Correction d'erreur (`L`, `M`, `Q`, `H`)**, **Échelle (2 à 40 px/module)**, **Zone calme (0 à 16 modules ; avertit sous le minimum ISO de 4)**, **Version fixe (Automatique ou 1 à 40)** et **Encodage explicite UTF-8 ECI**.
   - **Couleurs (hex) :** l'indicateur de contraste WCAG en direct vous avertit si le contraste descend sous `4,5:1` ou si la polarité est inversée.
   - **Forme des modules** (`Carré`, `Arrondi`, `Points / Cercles`, `Losanges`) et **Style des repères d'angle** (`Carré`, `Arrondi`, `Circulaire`).
   - **Logo central :** accepte uniquement les images matricielles (`PNG`, `JPEG`, `BMP`, `WebP` — les logos SVG sont strictement rejetés par sécurité). L'ajout d'un logo élève automatiquement la correction d'erreur à **H (30 %)**, ajoute une marge protectrice de fond, avertit au-delà de **18 %** de couverture et impose un plafond de sécurité strict de **22 %**.
3. Cliquez sur **Générer le code QR**. NVDA QR Kit effectue une véritable vérification locale par décodage du PNG généré via `zxing-cpp` et inscrit un rapport objectif dans **Résumé de l'image générée** : réussite ou échec de la vérification, dimensions exactes en pixels, version QR, taille d'impression suggérée en centimètres à 300 DPI, distance de lecture recommandée, rapport de contraste et pourcentage exact de couverture du logo.
4. Cliquez sur **Sauvegarder le préréglage personnalisé...** (`Alt+U`) pour enregistrer votre propre combinaison de couleurs et de styles en vue d'une utilisation ultérieure.

---

### Exemple 7 : Analyse par lot de dossiers et exportation de rapports

1. Appuyez sur `NVDA+Control+Shift+Q`, puis sur `B` pour ouvrir **Analyse par lot** (ou glissez-déposez plusieurs fichiers image sur le Hub).
2. Utilisez **Ajouter des fichiers...** (`Alt+F`) ou **Sélectionner un dossier...** (`Alt+O`), et cochez éventuellement **Inclure les sous-dossiers** (`Alt+U`).
3. Appuyez sur **Démarrer l'analyse par lot** (`Entrée`). Le traitement s'exécute en arrière-plan pour que NVDA ne se bloque jamais et annonce périodiquement la progression. Appuyez sur `Esc` ou sur **Annuler l'analyse** (`Alt+A`) pour interrompre le traitement.
4. Parcourez la liste des résultats (**Résultats du lot**, `Alt+R`). Activez **Inspecter la sélection** (`Alt+I`) pour ouvrir la boîte de dialogue complète **Résultat du code QR décodé** d'un fichier donné.
5. Exportez le rapport complet du lot au format **TXT** (`Alt+T`), **CSV** (`Alt+C`) ou **JSON** (`Alt+J`). Les mots de passe sensibles et secrets 2FA restent masqués dans les rapports exportés.

---

### Exemple 8 : Comparer deux codes QR

Vous souhaitez vérifier si un autocollant imprimé, une facture ou un code QR envoyé par un tiers correspond bien à votre code Pix officiel ou à votre site Web ?

1. Appuyez sur `NVDA+Control+Shift+Q`, puis sur `C` pour ouvrir **Comparer deux codes QR**.
2. Pour **QR 1** et **QR 2**, choisissez n'importe quelle combinaison parmi **Fichier image**, **Image du presse-papiers**, **Favori enregistré** ou **Texte brut**.
3. Appuyez sur `Entrée` (**Comparer les codes QR**). NVDA annonce immédiatement s'ils sont **identiques** ou énumère chaque différence exacte — domaine d'URL modifié, bénéficiaire Pix altéré, clé Pix différente, montant changé ou CRC16 invalide !

---

### Exemple 9 : Assistants structurés et exportation texte Unicode / Braille

Dans **Générer un code QR -> Type de contenu**, vous disposez également d'assistants guidés pour :
- **Contact (vCard 3.0) :** nom, téléphone, e-mail, organisation, site Web, remarque.
- **Position géographique (Geo) :** latitude, longitude et nom de lieu facultatif (`geo:`).
- **Courriel (`mailto:`) :** destinataire, objet et corps du message.
- **Numéro de téléphone (`tel:`)** et **Message SMS (`smsto:`)**.
- **Événement d'agenda (`BEGIN:VEVENT`) :** titre, dates/heures de début et de fin (`YYYYMMDD` ou `YYYYMMDDTHHMMSS`), lieu, description.

Après avoir généré n'importe quel code QR, **Exporter en texte / Braille...** (`Alt+B`) vous permet de copier ou d'enregistrer :
- **Texte en demi-blocs Unicode** (`█`, `▀`, `▄`) pour les terminaux et les notes en texte brut.
- **Braille Unicode (`U+2800`–`U+28FF`)** pour l'exploration tactile/pédagogique ou l'embossage. *Remarque honnête : un afficheur braille éphémère standard de 40 cellules ne montre qu'une seule ligne à la fois, ne peut pas afficher simultanément une matrice QR 2D complète et ne remplace pas une image PNG/SVG pour les caméras de smartphone.*

---

### Exemple 10 : Favoris et historique optionnel

- **Favoris (`NVDA+Control+Shift+Q`, puis `V`) :** enregistrez explicitement vos codes QR fréquemment utilisés (votre Pix, le réseau Wi-Fi invités, votre carte de visite vCard, votre site Web). Régénérez-les d'une simple pression sur `Entrée`, copiez-les (`Ctrl+C`), renommez-les (`Alt+R`), supprimez-les (`Suppr`), ou sauvegardez-les et transférez-les entre ordinateurs avec **Exporter en JSON...** (`Alt+X`) et **Importer en JSON...** (`Alt+I`).
- **Historique (`NVDA+Control+Shift+Q`, puis `H`) :** désactivé par défaut. Activez-le uniquement si vous le souhaitez dans **Paramètres NVDA -> NVDA QR Kit**. Les codes sensibles Wi-Fi et 2FA sont exclus par défaut, la rétention est plafonnée (30 éléments par défaut), et vous pouvez effacer immédiatement tout l'historique via **Effacer tout l'historique** ou lorsque vous désactivez l'option.

---

## 5. Référence des paramètres

Ouvrez **Menu NVDA -> Préférences -> Paramètres -> NVDA QR Kit** (ou appuyez sur `NVDA+Control+Shift+Q`, puis `P`) :

- **Niveau de correction d'erreur par défaut :** `L` (7 %), `M` (15 %, recommandé), `Q` (25 %) ou `H` (30 %).
- **Échelle des modules par défaut :** de 2 à 40 pixels par module (`10` par défaut).
- **Zone calme par défaut :** de 0 à 16 modules (`4` par défaut, minimum ISO).
- **Préréglage d'apparence par défaut :** préréglage intégré ou personnalisé enregistré.
- **Vérifier automatiquement en local les codes QR générés :** activé par défaut ; effectue une relecture complète de chaque PNG généré avec `zxing-cpp`.
- **Jouer des tons discrets de progression :** activé par défaut ; émet de brefs signaux sonores discrets lors des analyses longues et du mode de commandes en couches.
- **Taille maximale des fichiers image à décoder (Mo) :** de 1 à 50 Mo (`20` Mo par défaut ; une protection contre les bombes de décompression rejette également les images dépassant 40 mégapixels).
- **Effacer automatiquement les secrets copiés du presse-papiers après (secondes) :** de 0 à 300 secondes (`30` par défaut ; saisissez `0` pour désactiver).
- **Utiliser le mode de commandes en couches (touche Q) avec NVDA+Control+Shift+Q :** désactivé par défaut (le Hub s'ouvre directement).
- **Activer l'historique QR local :** désactivé par défaut (stocké dans le profil de base de NVDA afin que les changements de profil ne modifient jamais la confidentialité par mégarde).
- **Nombre maximal d'éléments d'historique à conserver :** de 5 à 200 éléments (`30` par défaut).
- **Exclure les codes sensibles (mots de passe Wi-Fi, 2FA) de l'historique :** activé par défaut.
- **Effacer l'historique enregistré maintenant :** supprime immédiatement `history.json` du disque.

Toutes les données utilisateur (`favorites.json`, `presets.json` et le fichier optionnel `history.json`) sont enregistrées dans `<NVDA configPath>\nvdaQrKit\`, garantissant une compatibilité totale avec les installations standard comme avec les copies portables de NVDA.

---

## 6. Dépannage

- **« Aucun code QR trouvé dans l'image » :** vérifiez que le code QR n'est pas coupé sur les bords et qu'il dispose d'une marge blanche claire (zone calme). Pour de petites images sur des pages Web, essayez d'agrandir la page (`Ctrl++`) et d'analyser de nouveau la fenêtre (`W`).
- **L'analyse de fenêtre ne renvoie rien sur une application protégée par DRM :** certaines applications vidéo ou bancaires protégées bloquent la capture de fenêtre par le système d'exploitation. Faites une capture d'écran dans le presse-papiers ou enregistrez l'image du code QR, puis lisez-la avec `L` (presse-papiers) ou `F` (fichier).
- **Le code QR généré a échoué à la vérification locale de lisibilité :** réduisez le pourcentage de couverture du logo central (restez à 16–18 % ou moins), choisissez une paire de couleurs plus contrastée (visez >= 4,5:1) ou revenez aux modules carrés.
- **Bureau sécurisé Windows (UAC / écran de verrouillage) :** les boîtes de dialogue de fichiers, les écritures sur disque, la capture d'écran et l'ouverture de navigateurs externes sont volontairement désactivés sur le bureau sécurisé Windows pour des raisons de sécurité.

---

## 7. Licence et crédits tiers

NVDA QR Kit est un logiciel libre distribué sous **Licence publique générale GNU v2.0** (`COPYING.txt`).

Bibliothèques hors ligne embarquées (mentions complètes de licence dans `THIRD_PARTY_LICENSES.txt`) :
- **Segno 1.6.6** — BSD-3-Clause (encodeur QR ISO/IEC 18004 en pur Python).
- **zxing-cpp 3.2.3** — Apache-2.0 (décodeur C++ multi-QR hors ligne).
- **Pillow 13.0.0** — MIT-CMU (chargement hors ligne d'images matricielles, correction EXIF et rendu personnalisé de codes QR).
