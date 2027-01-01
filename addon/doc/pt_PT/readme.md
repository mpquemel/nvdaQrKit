# NVDA QR Kit — Manual do Utilizador

**Autor:** Melhym Quemel  
**Versão:** 1.0.0  
**Compatibilidade:** NVDA 2026.1 ou posterior (64 bits, Python 3.13+; testado até ao NVDA 2026.3.3)  
**Licença:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Visão Geral e Garantia 100% Offline

O **NVDA QR Kit** é um conjunto completo, acessível e **100% offline** de ferramentas de Código QR para o NVDA. Permite a utilizadores cegos e com baixa visão tanto **ler** códigos QR com segurança a partir de ficheiros, capturas de ecrã, área de transferência ou janelas ativas, como **criar** códigos QR de elevada qualidade, visualmente cuidados e autoverificados em PNG, SVG, texto Unicode ou Braille Unicode — com retorno não visual completo e zero tráfego na Internet.

### O que o NVDA QR Kit Garante

- **Funcionamento 100% offline:** cada etapa de geração, renderização visual, cálculo de contraste, verificação EMV/CRC16 de Pix e descodificação de QR decorre localmente no computador. O extra nunca transmite qualquer texto, imagem, palavra-passe, ligação ou estatística de utilização através da rede.
- **Zero execução automática:** a leitura de um código QR **nunca** abre automaticamente um navegador, ficheiro local, marcador telefónico, aplicação de e-mail ou comando do sistema. Premir `Enter` na caixa de diálogo de resultados copia sempre o texto — nunca abre uma ligação.
- **Privacidade por predefinição:** o histórico está **desativado por predefinição** (não existe qualquer ficheiro `history.json` no disco a menos que o ative explicitamente). As palavras-passe de Wi-Fi e segredos 2FA (`otpauth://`) ficam ocultos no ecrã, mascarados na fala, excluídos do histórico por predefinição e protegidos por limpeza temporizada opcional da área de transferência.
- **Registo de log higienizado:** nenhum texto de QR, URL, palavra-passe, chave Pix, conteúdo da área de transferência ou caminho de ficheiro pessoal é alguma vez escrito em `nvda.log`.

### Limitações Honestas (O que o NVDA QR Kit Não Promete)

- **Não é um antivírus nem filtro antiphishing online:** confirmar que uma ligação de QR utiliza `https://` comprova que o protocolo é encriptado e não um esquema ativo de script, mas não pode garantir que o sítio Web de destino seja fidedigno. Inspecione sempre o domínio de destino anunciado antes de decidir abrir uma ligação.
- **A validação offline de Pix verifica a estrutura, não bases bancárias:** verificar a estrutura EMVCo TLV e recalcular a soma de verificação CRC16-CCITT comprova que o BR Code Pix não foi corrompido nem truncado, mas não consulta o Banco Central (DICT) nem verifica online a identidade do destinatário.
- **Não pode isolar malware já em execução no Windows:** a limpeza automática temporizada da área de transferência reduz o intervalo durante o qual segredos copiados permanecem na área de transferência, mas não pode impedir que software malicioso já ativo monitorize a área de transferência ou o disco do Windows.

---

## 2. Instalação e Requisitos

- **NVDA:** versão **2026.1** ou posterior (Windows 10 ou Windows 11 de 64 bits). Testado no **NVDA 2026.3.3**.
- **Dependências:** todas as bibliotecas necessárias (`Segno`, `zxing-cpp` e `Pillow`) estão empacotadas localmente dentro do extra. Não é necessária ligação à Internet, instalação externa do Python nem o pacote redistribuível do Visual C++ 2013.
- **Instalação:** instale através da Loja de Extras oficial do NVDA ou abra o ficheiro `.nvda-addon` diretamente com o NVDA em execução e confirme o pedido.

---

## 3. Atalhos de Teclado e Economia de Comandos

O NVDA QR Kit segue uma rigorosa **política de atalho único** para evitar conflitos com comandos nativos do NVDA ou outros extras. Em particular, o NVDA QR Kit intencionalmente **nunca** associa `NVDA+Control+Shift+R` nem `NVDA+Control+Shift+C`, porque premir inadvertidamente Shift perto de `NVDA+Control+R` (reverter configuração) ou `NVDA+Control+C` (guardar configuração) é perigoso.

### Atalho Global Predefinido

| Atalho | Ação |
| --- | --- |
| `NVDA+Control+Shift+Q` | Abre o **Hub do NVDA QR Kit** (ou ativa o modo de comandos em camadas com a tecla Q, se estiver ativado nas Definições). |

### Atalhos Diretos de Uma Letra no Hub

Ao premir `NVDA+Control+Shift+Q`, o NVDA QR Kit captura o contexto atual (janela ativa, texto selecionado, objeto de navegação e estado de imagem na área de transferência) e abre imediatamente o Hub. No Hub, pode navegar com `Tab` ou premir diretamente qualquer letra de ação — obtendo sequências imediatas de dois passos, como `NVDA+Control+Shift+Q` seguido de `G` ou `L`:

| Tecla no Hub | Ação |
| --- | --- |
| `G` | Abrir a caixa de diálogo **Gerar QR** (preenchida a partir da seleção, área de transferência ou objeto de navegação). |
| `F` | **Ler QR de ficheiro** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Ler QR da área de transferência** (funciona com capturas de ecrã/imagens copiadas E com ficheiros de imagem copiados com `Ctrl+C` no Explorador de Ficheiros). |
| `W` | **Analisar janela anterior** (analisa a janela que tinha o foco imediatamente antes de abrir o Hub; compatível com a Cortina de ecrã). |
| `S` | **Analisar ecrã inteiro** à procura de códigos QR. |
| `O` | **Analisar objeto de navegação atual** (retângulo delimitador) à procura de códigos QR. |
| `B` | Abrir a caixa de diálogo **Análise em Lote** (múltiplos ficheiros ou pasta com subpastas opcionais). |
| `C` | Abrir a caixa de diálogo **Comparar Dois QRs**. |
| `V` | Abrir o gestor de **Favoritos**. |
| `H` | Abrir a caixa de diálogo **Histórico** (visível quando o Histórico está ativado nas Definições). |
| `R` | **Repetir último resultado** descodificado em voz alta. |
| `P` | Abrir **Preferências do NVDA QR Kit** nas Definições do NVDA. |
| `Ctrl+V` | Ler imediatamente um código QR da área de transferência. |
| `F1` | Abrir este manual do utilizador no idioma ativo do NVDA. |
| `Esc` | Fechar o Hub e devolver o foco à aplicação anterior. |

### Modo Opcional em Camadas com a Tecla Q (Sem Janela do Hub)

Se preferir uma camada de comandos sem janela, ao estilo JAWS, sem abrir a caixa de diálogo do Hub, ative **Utilizar modo de comandos em camadas com a tecla Q em NVDA+Control+Shift+Q** em **Menu do NVDA -> Preferências -> Definições -> NVDA QR Kit**. Premir `NVDA+Control+Shift+Q` reproduz então um breve tom agudo e aguarda até 6 segundos por uma única letra (`Q` Hub, `G` gerar, `L` área de transferência, `F` ficheiro, `W` janela, `S` ecrã, `O` objeto, `B` lote, `C` comparar, `V` favoritos, `H` histórico, `R` repetir, `P` preferências ou `Esc` para cancelar).

### Personalizar Atalhos Diretos

Cada comando individual do NVDA QR Kit (incluindo os comandos imediatos **Gerar QR rapidamente a partir do texto selecionado / da área de transferência / do objeto de navegação** e **Copiar o conteúdo do último código QR descodificado**) está registado sem gesto predefinido na categoria **NVDA QR Kit** em **Menu do NVDA -> Preferências -> Definir comandos**, permitindo atribuir atalhos pessoais de um só toque aos seus fluxos favoritos em qualquer altura.

### Atalhos Comuns das Caixas de Diálogo

| Atalho | Comportamento |
| --- | --- |
| `Enter` | Aciona o **botão predefinido seguro** (em Gerar: **Gerar QR**; em Resultado do QR Descodificado: **Copiar conteúdo** — nunca abre uma ligação!). |
| `Esc` | Fecha a caixa de diálogo ou cancela uma análise em lote em curso. |
| `Ctrl+V` | (No Hub e em Resultado do QR Descodificado) Lê imediatamente uma imagem ou ficheiro QR da área de transferência. |
| `Ctrl+Shift+C` | (Na caixa de diálogo Gerar) Copia a imagem PNG do QR gerado para a área de transferência. |
| `Ctrl+S` | (Na caixa de diálogo Gerar) Abre "Guardar ficheiro PNG...". |
| `Ctrl+C` | (Em listas: Resultado do QR Descodificado, Favoritos, Histórico) Copia o conteúdo do item selecionado. |
| `Delete` | (Em Favoritos e Histórico) Elimina o item selecionado após confirmação. |
| `F1` | Abre este manual. |

---

## 4. Guias Práticos Passo a Passo

### Exemplo 1: Pagar e Receber com Pix (BR Code — Verificação 100% Offline)

#### Ler um Código QR Pix num Sítio Web, PDF ou Área de Transferência

1. Se um código QR Pix estiver visível no navegador ou leitor de PDF, prima `NVDA+Control+Shift+Q` seguido de `W` (**Analisar janela anterior**). Em alternativa, copie a imagem (`Clique com o botão direito -> Copiar imagem`) ou copie um ficheiro de imagem no Explorador de Ficheiros (`Ctrl+C`) e prima `NVDA+Control+Shift+Q` e depois `L`.
2. O NVDA anuncia um resumo conciso e seguro, por exemplo:  
   `"1 código QR lido: Pix válido (Estático), destinatário Padaria Central, valor BRL 24.50. A abrir detalhes."`
3. Na caixa de diálogo **Resultado do QR Descodificado**, navegue com as setas pelo **Resumo estruturado** para inspecionar:
   - **Validação:** `Estrutura EMV válida, CRC16 verificado` (ou um aviso explícito caso a soma de verificação CRC16 esteja inválida ou corrompida!).
   - **Tipo de Pix:** Estático ou Dinâmico.
   - **Destinatário, Cidade, Valor, Chave Pix / URL dinâmica e TxID.**
4. Prima `Enter` (**Copiar conteúdo**) ou `Alt+P` (**Copiar Pix Copia e Cola**) para copiar a cadeia EMV verificada para a área de transferência e colá-la na aplicação bancária.

#### Criar o Seu Próprio Código QR Pix Estático

1. Prima `NVDA+Control+Shift+Q` e depois `G` para abrir **Gerar Código QR**.
2. Em **Tipo de conteúdo**, selecione **Pix estático (BR Code)**.
3. Preencha os campos guiados:
   - **Chave Pix:** CPF (11 dígitos, dígitos de controlo validados), CNPJ (14 dígitos), endereço de e-mail, telefone no formato E.164 (`+5521999998888`) ou chave aleatória UUID.
   - **Nome do destinatário** (normalizado automaticamente para ASCII no padrão BACEN até 25 caracteres) e **Cidade** (até 15 caracteres).
   - **Valor em BRL** (deixe em branco para valor aberto) e **TxID** opcional (predefinição `***`).
4. Prima **Construir conteúdo a partir dos campos do assistente** (`Alt+D`) ou avance diretamente para **Gerar QR** com `Enter`. O NVDA QR Kit calcula a cadeia EMVCo TLV exata e a soma de verificação CRC16-CCITT, gera a imagem QR, descodifica-a localmente de volta com `zxing-cpp` para certificar 100% de precisão e anuncia as dimensões e a relação de contraste WCAG.
5. Prima `Ctrl+Shift+C` para copiar a imagem QR, `Ctrl+S` para guardar PNG, `Alt+S` para guardar SVG pronto para impressão ou `Alt+V` para adicionar aos **Favoritos** para reutilização rápida.

---

### Exemplo 2: Partilhar e Ler Redes Wi-Fi com Segurança

#### Ler um Código QR Wi-Fi Sem Expor a Palavra-Passe em Voz Alta

1. Analise uma imagem QR de Wi-Fi a partir de ficheiro (`F`), área de transferência (`L`) ou arrastando e largando o ficheiro sobre o Hub.
2. O NVDA lê: `"1 código QR lido: Rede Wi-Fi Office_5G, segurança WPA. Palavra-passe oculta."` Repare que a palavra-passe **nunca é falada automaticamente**, protegendo a sua privacidade em espaços partilhados ou chamadas de voz.
3. Em **Resultado do QR Descodificado**, o conteúdo bruto também mascara a palavra-passe (`P:********`).
4. Prima `Alt+H` (**Copiar chave/segredo**) para copiar apenas a palavra-passe Wi-Fi. O NVDA anuncia:  
   `"Segredo copiado para a área de transferência. Será limpo automaticamente dentro de 30 segundos."`
5. Cole a palavra-passe nas definições de Wi-Fi do Windows. Passados 30 segundos (configurável nas Definições), o NVDA QR Kit verifica se a área de transferência ainda contém essa palavra-passe e limpa-a automaticamente.
6. Se precisar de ler a palavra-passe caractere a caractere com fala ou Braille, marque **Mostrar segredo oculto no ecrã** (`Alt+O`).

#### Criar um Código QR Wi-Fi para Convidados

1. Abra **Gerar Código QR** (`NVDA+Control+Shift+Q` e depois `G`).
2. Selecione **Rede Wi-Fi** em **Tipo de conteúdo**.
3. Introduza o **SSID**, escolha **WPA/WPA2/WPA3**, **WEP** ou **Aberta**, introduza a palavra-passe (campo mascarado) e, se pretender, marque **Rede oculta**. Os caracteres especiais (`;`, `:`, `,`, `\`, `"`) são escapados automaticamente.
4. Prima `Enter` para gerar e verificar e depois guarde como PNG ou SVG para imprimir ou partilhar.

---

### Exemplo 3: Analisar um QR de Boleto, 2FA ou WhatsApp Web Diretamente no Ecrã

O NVDA QR Kit consegue capturar a janela ativa através da API `PrintWindow` do Windows (`PW_RENDERFULLCONTENT`), que lê o conteúdo da janela **mesmo quando a Cortina de ecrã do NVDA está ativada**:

1. Coloque o foco no separador do navegador, portal bancário, WhatsApp Web, Discord ou PDF que apresenta o código QR.
2. Prima `NVDA+Control+Shift+Q` e em seguida prima:
   - `W` para analisar a **janela ativa anterior** (recomendado para navegadores e PDFs; funciona com a Cortina de ecrã);
   - `S` para analisar o **ecrã inteiro**; ou
   - `O` para analisar apenas o **objeto de navegação atual do NVDA** (ideal quando o cursor de navegação está posicionado numa imagem específica).
3. Se existirem vários códigos QR no mesmo ecrã ou documento, a caixa de diálogo de resultados abre uma lista com **Tipo**, **Resumo**, **Posição** (como `Superior esquerdo`, `Centro`, `Inferior direito`) e estado de **Segurança** de cada QR. Utilize as setas Cima/Baixo na lista para inspecionar cada QR sem perder o foco.

---

### Exemplo 4: Transferir Texto ou Ligações Entre Computador e Telemóvel

1. Selecione qualquer texto ou URL no Bloco de Notas, Word ou navegador (ou copie para a área de transferência).
2. Prima `NVDA+Control+Shift+Q` e depois `G`. O campo **Conteúdo** é preenchido automaticamente a partir da seleção (prioridade: Seleção -> Área de transferência -> Objeto de navegação).
3. Prima `Enter` para gerar e verificar. Utilizadores com baixa visão ou colegas normovisuais podem apontar a câmara diretamente para a pré-visualização, ou pode premir `Ctrl+Shift+C` para copiar a imagem PNG e colá-la no WhatsApp, Word ou e-mail.
4. Para um fluxo ainda mais rápido de um único toque, atribua um gesto pessoal em **Menu do NVDA -> Preferências -> Definir comandos -> NVDA QR Kit** a **Gerar QR rapidamente a partir do texto selecionado e copiar a imagem para a área de transferência**.

---

### Exemplo 5: Detetar Ligações Suspeitas e Códigos QR Maliciosos

Códigos QR maliciosos ("quishing") tentam frequentemente executar scripts, lançar manipuladores locais do Windows, disfarçar domínios ou esconder-se atrás de encurtadores. O NVDA QR Kit aplica uma política de segurança **fail-closed** (bloqueio por predefinição):

- **Bloqueados permanentemente (não podem ser abertos):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, caminhos locais do Windows (`C:\...`), partilhas de rede UNC (`\\servidor\partilha`) e qualquer esquema URI personalizado desconhecido — mesmo ofuscados com maiúsculas/minúsculas misturadas, tabulações ou espaços. O botão **Abrir no navegador** fica desativado com a indicação **"Abertura bloqueada por segurança"**.
- **Avisos de falsificação destacados com clareza:**
  - **Credenciais embutidas (`https://meubanco.com@fraude.xyz`):** alerta o utilizador e apresenta o verdadeiro domínio de destino (`fraude.xyz`).
  - **Punycode / IDNs homógrafos (`xn--...` ou letras latinas misturadas com cirílicas):** apresenta o anfitrião literal em punycode e alerta contra domínios visualmente idênticos.
  - **Caracteres invisíveis ou de inversão bidirecional (`U+202E`):** avisa explicitamente que foram encontrados caracteres ocultos de inversão de texto.
  - **Encurtadores de URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, etc.):** avisa que o destino final real não pode ser verificado offline.
  - **`http://` sem encriptação:** avisa que a ligação não utiliza HTTPS.
- **Abertura explícita em dois passos:** premir `Enter` copia sempre o texto. Para abrir uma ligação `https://` ou `http://` permitida, prima `Alt+A` (**Abrir no navegador...**), reveja cuidadosamente a caixa de diálogo de confirmação que anuncia com exatidão o **Esquema**, o **Domínio de destino** e eventuais avisos, e confirme **Sim**.

---

### Exemplo 6: Estilo Visual Personalizado, Predefinições e Logótipos Centrais (Verificados Sem Visão)

Os utilizadores cegos podem criar com confiança códigos QR visualmente atrativos e personalizados sem terem de adivinhar se uma câmara conseguirá lê-los:

1. Em **Gerar Código QR**, escolha uma **Predefinição de aparência**:
   - **Padrão de Alto Contraste:** preto sobre branco (contraste WCAG 21:1), ECC M, escala 10.
   - **Impressão Vetorial (SVG):** ECC Q, estilo vetorial nítido para documentos impressos.
   - **Cartaz Grande:** escala 24, zona quieta 6, alta resolução para cartazes de parede.
   - **Logótipo Central Seguro (ECC H):** azul-marinho escuro sobre branco, módulos e cantos arredondados, ECC H (30% de recuperação de erros).
   - **Baixa Visão (Amarelo sobre Preto):** polaridade invertida de alta visibilidade (contraste 19,6:1).
2. Prima **Opções avançadas de aparência e correção...** (`Alt+A`) para personalizar:
   - **Correção de erros (`L`, `M`, `Q`, `H`)**, **Escala (2–40 píxeis por módulo)**, **Zona quieta (0–16 módulos; alerta abaixo do mínimo ISO 4)**, **Versão fixa (Automática ou 1–40)** e **UTF-8 ECI explícito**.
   - **Cores (hex):** leitura em tempo real da relação de contraste WCAG avisa se o contraste ficar abaixo de `4.5:1` ou se a polaridade estiver invertida.
   - **Formato do módulo** (`Quadrado`, `Arredondado`, `Pontos / Círculos`, `Losangos`) e **Estilo dos cantos (olhos)** (`Quadrado`, `Arredondado`, `Circular`).
   - **Logótipo central:** aceita apenas imagens raster (`PNG`, `JPEG`, `BMP`, `WebP` — logótipos SVG são estritamente rejeitados por segurança). Adicionar um logótipo eleva automaticamente a correção de erros para **H (30%)**, adiciona uma margem protetora de fundo, avisa acima de **18%** de cobertura e impõe um limite máximo de segurança de **22%**.
3. Clique em **Gerar QR**. O NVDA QR Kit executa uma descodificação local real sobre o PNG renderizado através de `zxing-cpp` e escreve um relatório objetivo em **Resumo da imagem gerada**: aprovação/falha da verificação, dimensões exatas em píxeis, versão do QR, tamanho sugerido de impressão em centímetros a 300 DPI, distância recomendada de leitura, relação de contraste e percentagem exata de cobertura do logótipo.
4. Clique em **Guardar predefinição personalizada...** (`Alt+Z`) para armazenar a sua combinação de cores e estilo para utilização futura.

---

### Exemplo 7: Análise em Lote de Pastas e Exportação de Relatórios

1. Prima `NVDA+Control+Shift+Q` e depois `B` para abrir **Análise em Lote** (ou arraste e largue vários ficheiros de imagem sobre o Hub).
2. Utilize **Adicionar ficheiros...** (`Alt+F`) ou **Selecionar pasta...** (`Alt+P`) e, opcionalmente, marque **Incluir subpastas** (`Alt+B`).
3. Prima **Iniciar análise em lote** (`Enter`). O processamento decorre em segundo plano para que o NVDA nunca bloqueie, anunciando o progresso periodicamente. Prima `Esc` ou **Cancelar análise** (`Alt+A`) para interromper antecipadamente.
4. Percorra a lista **Resultados do lote** (`Alt+R`). Prima **Inspecionar selecionado** (`Alt+O`) para abrir a caixa de diálogo completa **Resultado do QR Descodificado** de qualquer ficheiro.
5. Exporte o relatório completo do lote em **TXT** (`Alt+T`), **CSV** (`Alt+C`) ou **JSON** (`Alt+J`). As palavras-passe sensíveis e os segredos 2FA permanecem mascarados nos relatórios exportados.

---

### Exemplo 8: Comparar Dois Códigos QR

Pretende confirmar se um autocolante impresso, uma fatura ou um QR enviado por outra pessoa corresponde ao seu código Pix oficial ou sítio Web?

1. Prima `NVDA+Control+Shift+Q` e depois `C` para abrir **Comparar Dois QRs**.
2. Para **QR 1** e **QR 2**, escolha qualquer combinação de **Ficheiro de imagem**, **Imagem da área de transferência**, **Favorito guardado** ou **Texto bruto**.
3. Prima `Enter` (**Comparar QRs**). O NVDA anuncia de imediato se são **Idênticos** ou enumera cada diferença exata — como domínio de URL alterado, destinatário Pix diferente, chave Pix modificada, valor alterado ou CRC16 inválido!

---

### Exemplo 9: Assistentes Estruturados e Exportação em Texto Unicode / Braille

Em **Gerar Código QR -> Tipo de conteúdo**, dispõe também de assistentes guiados para:
- **Contacto (vCard 3.0):** nome, telefone, e-mail, empresa/organização, sítio Web, nota.
- **Localização (Geo):** latitude, longitude e etiqueta opcional do local (`geo:`).
- **E-mail (`mailto:`):** destinatário, assunto e corpo da mensagem.
- **Telefone (`tel:`)** e **SMS (`smsto:`)**.
- **Evento de calendário (`BEGIN:VEVENT`):** título, datas/horas de início e fim (`YYYYMMDD` ou `YYYYMMDDTHHMMSS`), localização e descrição.

Após gerar qualquer código QR, **Exportar texto / Braille...** (`Alt+B`) permite copiar ou guardar:
- **Texto Unicode em meios-blocos** (`█`, `▀`, `▄`) para terminais e notas em texto simples.
- **Braille Unicode (`U+2800`–`U+28FF`)** para exploração tátil/educativa ou impressão em relevo. *Nota honesta: uma linha braille padrão de 40 células apresenta apenas uma linha de cada vez e não consegue mostrar simultaneamente uma matriz QR 2D inteira, nem o texto em Braille substitui uma imagem PNG/SVG para câmaras de telemóvel.*

---

### Exemplo 10: Favoritos e Histórico Opcional

- **Favoritos (`NVDA+Control+Shift+Q` e depois `V`):** guarde explicitamente códigos QR utilizados com frequência (o seu Pix, rede Wi-Fi de convidados, vCard profissional, sítio Web). Volte a gerar com um toque de `Enter`, copie (`Ctrl+C`), renomeie (`Alt+R`), elimine (`Delete`) ou faça cópia de segurança e transfira entre computadores com **Exportar JSON...** (`Alt+X`) e **Importar JSON...** (`Alt+I`).
- **Histórico (`NVDA+Control+Shift+Q` e depois `H`):** desativado por predefinição. Ative-o apenas se desejar em **Definições do NVDA -> NVDA QR Kit**. Os códigos sensíveis de Wi-Fi e 2FA ficam excluídos por predefinição, a retenção tem um limite máximo (30 itens por predefinição) e pode apagar todo o histórico imediatamente através de **Limpar todo o histórico** ou ao desativar a definição.

---

## 5. Referência de Definições

Abra **Menu do NVDA -> Preferências -> Definições -> NVDA QR Kit** (ou prima `NVDA+Control+Shift+Q` e depois `P`):

- **Nível predefinido de correção de erros:** `L` (7%), `M` (15%, recomendado), `Q` (25%) ou `H` (30%).
- **Escala predefinida do módulo:** 2 a 40 píxeis por módulo (predefinição `10`).
- **Zona quieta predefinida:** 0 a 16 módulos (predefinição `4`, mínimo ISO).
- **Predefinição de aparência:** predefinição integrada ou personalizada guardada.
- **Verificar automaticamente os códigos QR gerados localmente:** ativado por predefinição; descodifica de volta cada PNG gerado com `zxing-cpp`.
- **Reproduzir tons subtis de progresso:** ativado por predefinição; reproduz tons discretos durante análises mais demoradas e no modo em camadas.
- **Tamanho máximo do ficheiro de imagem a descodificar (MB):** 1 a 50 MB (predefinição `20` MB; a proteção contra bombas de descompressão rejeita também imagens acima de 40 megapíxeis).
- **Limpar automaticamente segredos copiados da área de transferência após (segundos):** 0 a 300 segundos (predefinição `30`; defina `0` para desativar).
- **Utilizar modo de comandos em camadas com a tecla Q em NVDA+Control+Shift+Q:** desativado por predefinição (o Hub abre diretamente).
- **Ativar histórico local de QR:** desativado por predefinição (guardado no perfil base do NVDA para que mudanças de perfil nunca alterem acidentalmente a privacidade).
- **Máximo de itens de histórico a manter:** 5 a 200 itens (predefinição `30`).
- **Excluir códigos sensíveis do histórico:** ativado por predefinição.
- **Limpar histórico guardado agora:** elimina imediatamente `history.json` do disco.

Todos os dados do utilizador (`favorites.json`, `presets.json` e o `history.json` opcional) são guardados dentro de `<NVDA configPath>\nvdaQrKit\`, garantindo compatibilidade total tanto com instalações normais como com cópias portáteis do NVDA.

---

## 6. Resolução de Problemas

- **"Não foi encontrado nenhum código QR na imagem":** verifique se o código QR não está cortado nas margens e inclui uma borda limpa (zona quieta). Em imagens pequenas de páginas Web, experimente ampliar a página (`Ctrl++`) e analisar novamente a janela (`W`).
- **A análise de janela não devolve nada numa aplicação protegida por DRM:** algumas aplicações protegidas de vídeo ou banca bloqueiam a captura de janela do sistema operativo. Efetue uma captura de ecrã para a área de transferência ou guarde a imagem do QR e leia-a através de `L` (área de transferência) ou `F` (ficheiro).
- **O QR gerado falhou na verificação local de legibilidade:** reduza a percentagem do logótipo central (mantenha em 16–18% ou menos), escolha um par de cores com contraste mais elevado (objetivo >= 4.5:1) ou volte aos módulos quadrados.
- **Ambiente de trabalho seguro do Windows (UAC / Ecrã de bloqueio):** as caixas de diálogo de ficheiros, escritas em disco, captura de ecrã e aberturas externas do navegador são intencionalmente desativadas no ambiente de trabalho seguro do Windows por motivos de segurança.

---

## 7. Licença e Créditos de Terceiros

O NVDA QR Kit é software livre licenciado sob a **GNU General Public License v2.0** (`COPYING.txt`).

Bibliotecas offline empacotadas em tempo de execução (avisos completos de licença em `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (codificador QR ISO/IEC 18004 em Python puro).
- **zxing-cpp 3.2.3** — Apache-2.0 (descodificador C++ offline multi-QR).
- **Pillow 13.0.0** — MIT-CMU (carregamento offline de imagens raster, correção EXIF e renderização personalizada de QR).
