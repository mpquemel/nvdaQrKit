# NVDA QR Kit — Manual do Usuário

**Autor:** Melhym Quemel  
**Versão:** 1.0.0  
**Compatibilidade:** NVDA 2026.1 ou posterior (64 bits, Python 3.13+; testado até o NVDA 2026.3.3)  
**Licença:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Visão Geral e Garantia 100% Offline

O **NVDA QR Kit** é um conjunto completo, acessível e **100% offline** de ferramentas de Código QR para o NVDA. Ele capacita usuários cegos e com baixa visão tanto a **ler** códigos QR com segurança a partir de arquivos, capturas de tela, área de transferência ou janelas ativas quanto a **criar** códigos QR de alta qualidade, visualmente caprichados e autoverificados em PNG, SVG, texto Unicode ou Braille Unicode — com retorno não visual completo e zero tráfego na internet.

### O que o NVDA QR Kit Garante

- **Operação 100% offline:** cada etapa de geração, renderização visual, cálculo de contraste, verificação EMV/CRC16 de Pix e decodificação de QR é executada localmente no seu computador. O complemento nunca transmite nenhum texto, imagem, senha, link ou estatística de uso pela rede.
- **Zero execução automática:** ler um código QR **nunca** abre automaticamente um navegador, arquivo local, discador, aplicativo de e-mail ou comando do sistema. Pressionar `Enter` no diálogo de resultados sempre copia o texto — nunca abre um link.
- **Privacidade por padrão:** o histórico fica **desativado por padrão** (nenhum arquivo `history.json` existe no disco, a menos que você opte por ativá-lo). Senhas de Wi-Fi e segredos 2FA (`otpauth://`) ficam ocultos na tela, mascarados na fala, excluídos do histórico por padrão e protegidos por limpeza temporizada opcional da área de transferência.
- **Registro de log higienizado:** nenhum texto de QR, URL, senha, chave Pix, conteúdo da área de transferência ou caminho de arquivo pessoal é gravado no `nvda.log`.

### Limitações Honestas (O que o NVDA QR Kit Não Promete)

- **Não é um antivírus nem filtro antiphishing online:** confirmar que um link de QR usa `https://` comprova que o protocolo é criptografado e não um esquema ativo de script, mas não pode garantir que o site de destino seja confiável. Inspecione sempre o domínio de destino anunciado antes de optar por abrir um link.
- **A validação offline de Pix verifica a estrutura, não bases bancárias:** verificar a estrutura EMVCo TLV e recalcular a soma de verificação CRC16-CCITT comprova que o BR Code Pix não foi corrompido nem truncado, mas não consulta o Banco Central (DICT) nem verifica online a identidade do recebedor.
- **Não pode isolar malwares que já estejam em execução no Windows:** a limpeza automática temporizada da área de transferência reduz a janela durante a qual segredos copiados permanecem ali, mas não pode impedir que um software malicioso já ativo monitore a área de transferência ou o disco do Windows.

---

## 2. Instalação e Requisitos

- **NVDA:** versão **2026.1** ou mais recente (Windows 10 ou Windows 11 de 64 bits). Testado no **NVDA 2026.3.3**.
- **Dependências:** todas as bibliotecas necessárias (`Segno`, `zxing-cpp` e `Pillow`) vêm empacotadas localmente dentro do complemento. Não é necessária conexão à internet, instalação externa do Python nem o pacote redistribuível do Visual C++ 2013.
- **Instalação:** instale pela Loja de Complementos oficial do NVDA ou abra o arquivo `.nvda-addon` diretamente com o NVDA em execução e confirme o aviso.

---

## 3. Atalhos de Teclado e Economia de Comandos

O NVDA QR Kit segue uma rigorosa **política de atalho único** para evitar conflitos com comandos nativos do NVDA ou outros complementos. Em especial, o NVDA QR Kit intencionalmente **nunca** associa `NVDA+Control+Shift+R` nem `NVDA+Control+Shift+C`, pois errar a tecla Shift perto de `NVDA+Control+R` (reverter configurações) ou `NVDA+Control+C` (salvar configurações) é perigoso.

### Atalho Global Padrão

| Atalho | Ação |
| --- | --- |
| `NVDA+Control+Shift+Q` | Abre o **Hub do NVDA QR Kit** (ou ativa o modo de comandos em camadas com a tecla Q, se estiver ativado nas Configurações). |

### Atalhos Diretos de Uma Letra no Hub

Quando você pressiona `NVDA+Control+Shift+Q`, o NVDA QR Kit captura o contexto atual (janela ativa, texto selecionado, objeto de navegação e presença de imagem na área de transferência) e abre o Hub imediatamente. Dentro do Hub, você pode navegar com `Tab` ou pressionar diretamente qualquer letra de ação — obtendo sequências instantâneas em dois passos, como `NVDA+Control+Shift+Q` seguido de `G` ou `L`:

| Tecla no Hub | Ação |
| --- | --- |
| `G` | Abrir o diálogo **Gerar QR** (preenchido a partir da seleção, área de transferência ou objeto de navegação). |
| `F` | **Ler QR de arquivo** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Ler QR da área de transferência** (funciona com capturas de tela/imagens copiadas E com arquivos de imagem copiados com `Ctrl+C` no Explorador de Arquivos). |
| `W` | **Escanear janela anterior** (escaneia a janela que tinha o foco logo antes de abrir o Hub; compatível com a Cortina de tela). |
| `S` | **Escanear tela inteira** em busca de códigos QR. |
| `O` | **Escanear objeto de navegação atual** (retângulo delimitador) em busca de códigos QR. |
| `B` | Abrir o diálogo **Escaneamento em Lote** (múltiplos arquivos ou pasta com subpastas opcionais). |
| `C` | Abrir o diálogo **Comparar Dois QRs**. |
| `V` | Abrir o gerenciador de **Favoritos**. |
| `H` | Abrir o diálogo **Histórico** (visível quando o Histórico está ativado nas Configurações). |
| `R` | **Repetir último resultado** decodificado em voz alta. |
| `P` | Abrir **Preferências do NVDA QR Kit** nas Configurações do NVDA. |
| `Ctrl+V` | Ler imediatamente um código QR da área de transferência. |
| `F1` | Abrir este manual do usuário no idioma ativo do NVDA. |
| `Esc` | Fechar o Hub e devolver o foco ao aplicativo anterior. |

### Modo Opcional em Camadas com a Tecla Q (Sem Janela do Hub)

Se você preferir uma camada de comandos sem janela, no estilo JAWS, sem abrir o diálogo do Hub, marque **Usar modo de comandos em camadas com a tecla Q em NVDA+Control+Shift+Q** em **Menu do NVDA -> Preferências -> Configurações -> NVDA QR Kit**. Pressionar `NVDA+Control+Shift+Q` então reproduz um breve tom agudo e aguarda até 6 segundos por uma única letra (`Q` Hub, `G` gerar, `L` área de transferência, `F` arquivo, `W` janela, `S` tela, `O` objeto, `B` lote, `C` comparar, `V` favoritos, `H` histórico, `R` repetir, `P` preferências ou `Esc` para cancelar).

### Personalizando Atalhos Diretos

Cada comando individual do NVDA QR Kit (incluindo os comandos instantâneos **Gerar QR rapidamente do texto selecionado / da área de transferência / do objeto de navegação** e **Copiar o conteúdo do último código QR decodificado**) é registrado sem gesto padrão na categoria **NVDA QR Kit** em **Menu do NVDA -> Preferências -> Definir comandos**, permitindo atribuir atalhos pessoais de um único toque aos seus fluxos favoritos a qualquer momento.

### Atalhos Comuns dos Diálogos

| Atalho | Comportamento |
| --- | --- |
| `Enter` | Aciona o **botão padrão seguro** (em Gerar: **Gerar QR**; em Resultado do QR Decodificado: **Copiar conteúdo** — nunca abre um link!). |
| `Esc` | Fecha o diálogo ou cancela um escaneamento em lote em andamento. |
| `Ctrl+V` | (No Hub e em Resultado do QR Decodificado) Lê imediatamente uma imagem ou arquivo QR da área de transferência. |
| `Ctrl+Shift+C` | (No diálogo Gerar) Copia a imagem PNG do QR gerado para a área de transferência. |
| `Ctrl+S` | (No diálogo Gerar) Abre "Salvar arquivo PNG...". |
| `Ctrl+C` | (Em listas: Resultado do QR Decodificado, Favoritos, Histórico) Copia o conteúdo do item selecionado. |
| `Delete` | (Em Favoritos e Histórico) Exclui o item selecionado após confirmação. |
| `F1` | Abre este manual. |

---

## 4. Guias Práticos Passo a Passo

### Exemplo 1: Pagando e Recebendo com Pix (BR Code — Verificação 100% Offline)

#### Lendo um Código QR Pix em um Site, PDF ou Área de Transferência

1. Se um código QR Pix estiver visível no seu navegador ou leitor de PDF, pressione `NVDA+Control+Shift+Q` seguido de `W` (**Escanear janela anterior**). Como alternativa, copie a imagem (`Clique com o botão direito -> Copiar imagem`) ou copie um arquivo de imagem no Explorador de Arquivos (`Ctrl+C`) e pressione `NVDA+Control+Shift+Q` e depois `L`.
2. O NVDA anuncia um resumo conciso e seguro, por exemplo:  
   `"1 código QR lido: Pix válido (Estático), recebedor Padaria Central, valor BRL 24.50. Abrindo detalhes."`
3. No diálogo **Resultado do QR Decodificado**, navegue com as setas pelo **Resumo estruturado** para inspecionar:
   - **Validação:** `Estrutura EMV válida, CRC16 verificado` (ou um aviso explícito caso a soma de verificação CRC16 esteja inválida ou corrompida!).
   - **Tipo de Pix:** Estático ou Dinâmico.
   - **Recebedor, Cidade, Valor, Chave Pix / URL dinâmica e TxID.**
4. Pressione `Enter` (**Copiar conteúdo**) ou `Alt+P` (**Copiar Pix Copia e Cola**) para copiar a sequência EMV verificada para a área de transferência e colá-la no aplicativo do seu banco.

#### Criando Seu Próprio Código QR Pix Estático

1. Pressione `NVDA+Control+Shift+Q` e depois `G` para abrir **Gerar Código QR**.
2. Em **Tipo de conteúdo**, selecione **Pix estático (BR Code)**.
3. Preencha os campos guiados:
   - **Chave Pix:** CPF (11 dígitos, dígitos verificadores validados), CNPJ (14 dígitos), endereço de e-mail, telefone no padrão E.164 (`+5521999998888`) ou chave aleatória UUID.
   - **Nome do recebedor** (normalizado automaticamente para ASCII no padrão BACEN com até 25 caracteres) e **Cidade** (até 15 caracteres).
   - **Valor em BRL** (deixe em branco para valor aberto) e **TxID** opcional (padrão `***`).
4. Pressione **Montar conteúdo pelos campos do assistente** (`Alt+D`) ou vá direto para **Gerar QR** com `Enter`. O NVDA QR Kit calcula a sequência EMVCo TLV exata e o checksum CRC16-CCITT, gera a imagem QR, decodifica-a localmente de volta com `zxing-cpp` para certificar 100% de precisão e anuncia as dimensões e a taxa de contraste WCAG.
5. Pressione `Ctrl+Shift+C` para copiar a imagem QR, `Ctrl+S` para salvar PNG, `Alt+S` para salvar SVG pronto para impressão ou `Alt+V` para adicionar aos **Favoritos** para reutilização rápida.

---

### Exemplo 2: Compartilhando e Lendo Redes Wi-Fi com Segurança

#### Lendo um Código QR Wi-Fi Sem Expor a Senha em Voz Alta

1. Escaneie uma imagem QR de Wi-Fi a partir de arquivo (`F`), área de transferência (`L`) ou arrastando e soltando o arquivo sobre o Hub.
2. O NVDA fala: `"1 código QR lido: Rede Wi-Fi Office_5G, segurança WPA. Senha oculta."` Repare que a senha **nunca é falada automaticamente**, protegendo sua privacidade em ambientes compartilhados ou chamadas de voz.
3. Em **Resultado do QR Decodificado**, o conteúdo bruto também mascara a senha (`P:********`).
4. Pressione `Alt+H` (**Copiar chave/segredo**) para copiar apenas a senha do Wi-Fi. O NVDA anuncia:  
   `"Segredo copiado para a área de transferência. Ele será limpo automaticamente em 30 segundos."`
5. Cole a senha nas configurações de Wi-Fi do Windows. Após 30 segundos (configurável nas Configurações), o NVDA QR Kit verifica se a área de transferência ainda contém essa senha e a limpa automaticamente.
6. Se precisar ler a senha caractere por caractere com fala ou Braille, marque **Mostrar segredo oculto na tela** (`Alt+O`).

#### Criando um Código QR Wi-Fi para Convidados

1. Abra **Gerar Código QR** (`NVDA+Control+Shift+Q` e depois `G`).
2. Selecione **Rede Wi-Fi** em **Tipo de conteúdo**.
3. Digite o **SSID**, escolha **WPA/WPA2/WPA3**, **WEP** ou **Aberta**, digite a senha (campo mascarado) e, se desejar, marque **Rede oculta**. Caracteres especiais (`;`, `:`, `,`, `\`, `"`) são escapados automaticamente.
4. Pressione `Enter` para gerar e verificar e depois salve como PNG ou SVG para imprimir ou compartilhar.

---

### Exemplo 3: Escaneando um QR de Boleto, 2FA ou WhatsApp Web Diretamente na Tela

O NVDA QR Kit pode capturar a janela ativa usando a API `PrintWindow` do Windows (`PW_RENDERFULLCONTENT`), que lê o conteúdo da janela **mesmo quando a Cortina de tela do NVDA está ativada**:

1. Coloque o foco na aba do navegador, portal bancário, WhatsApp Web, Discord ou PDF que exibe o código QR.
2. Pressione `NVDA+Control+Shift+Q` e em seguida pressione:
   - `W` para escanear a **janela ativa anterior** (recomendado para navegadores e PDFs; funciona com a Cortina de tela);
   - `S` para escanear a **tela inteira**; ou
   - `O` para escanear apenas o **objeto de navegação atual do NVDA** (ideal quando o cursor de navegação está posicionado sobre uma imagem específica).
3. Se vários códigos QR aparecerem na mesma tela ou documento, o diálogo de resultados abre uma lista exibindo **Tipo**, **Resumo**, **Posição** (como `Superior esquerdo`, `Centro`, `Inferior direito`) e status de **Segurança** de cada QR. Use as setas Cima/Baixo na lista para inspecionar cada QR sem perder o foco.

---

### Exemplo 4: Transferindo Textos ou Links Entre Computador e Smartphone

1. Selecione qualquer texto ou URL no Bloco de Notas, Word ou navegador (ou copie para a área de transferência).
2. Pressione `NVDA+Control+Shift+Q` e depois `G`. O campo **Conteúdo** é preenchido automaticamente a partir da seleção (prioridade: Seleção -> Área de transferência -> Objeto de navegação).
3. Pressione `Enter` para gerar e verificar. Usuários com baixa visão ou colegas que enxergam podem apontar a câmera diretamente para a prévia visual, ou você pode pressionar `Ctrl+Shift+C` para copiar a imagem PNG e colá-la no WhatsApp, Word ou e-mail.
4. Para um fluxo ainda mais rápido em um único comando, atribua um gesto pessoal em **Menu do NVDA -> Preferências -> Definir comandos -> NVDA QR Kit** para **Gerar QR rapidamente do texto selecionado e copiar a imagem para a área de transferência**.

---

### Exemplo 5: Identificando Links Suspeitos e Códigos QR Maliciosos

Códigos QR maliciosos ("quishing") frequentemente tentam executar scripts, acionar manipuladores locais do Windows, disfarçar domínios ou se esconder atrás de encurtadores. O NVDA QR Kit aplica uma política de segurança **fail-closed** (bloqueio por padrão):

- **Bloqueados permanentemente (não podem ser abertos):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, caminhos locais do Windows (`C:\...`), compartilhamentos de rede UNC (`\\servidor\compartilhamento`) e qualquer esquema URI personalizado desconhecido — mesmo ofuscados com maiúsculas/minúsculas misturadas, tabulações ou espaços. O botão **Abrir no navegador** fica desabilitado com o rótulo **"Abertura bloqueada por segurança"**.
- **Avisos de falsificação destacados com clareza:**
  - **Credenciais embutidas (`https://meubanco.com@golpe.xyz`):** alerta você e exibe o verdadeiro domínio de destino (`golpe.xyz`).
  - **Punycode / IDNs homógrafos (`xn--...` ou letras latinas misturadas com cirílicas):** exibe o host literal em punycode e alerta contra domínios falsificados visualmente parecidos.
  - **Caracteres invisíveis ou de inversão bidirecional (`U+202E`):** alerta explicitamente que caracteres ocultos de inversão de texto foram encontrados.
  - **Encurtadores de URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, etc.):** alerta que o destino final verdadeiro não pode ser verificado offline.
  - **`http://` sem criptografia:** alerta que a conexão não usa HTTPS.
- **Abertura explícita em dois passos:** pressionar `Enter` sempre copia o texto. Para abrir um link `https://` ou `http://` permitido, pressione `Alt+A` (**Abrir no navegador...**), revise cuidadosamente o diálogo de confirmação que anuncia exatamente o **Esquema**, o **Domínio de destino** e quaisquer avisos, e confirme **Sim**.

---

### Exemplo 6: Personalização Visual, Predefinições e Logotipos Centrais (Verificados Sem Visão)

Usuários cegos podem criar com confiança códigos QR visualmente atraentes e personalizados sem precisar adivinhar se uma câmera conseguirá lê-los:

1. Em **Gerar Código QR**, escolha uma **Predefinição de aparência**:
   - **Padrão Alto Contraste:** preto sobre branco (contraste WCAG 21:1), ECC M, escala 10.
   - **Impressão Vetorial (SVG):** ECC Q, estilo vetorial nítido para documentos impressos.
   - **Pôster Grande:** escala 24, zona quieta 6, alta resolução para cartazes de parede.
   - **Logotipo Central Seguro (ECC H):** azul-marinho escuro sobre branco, módulos e cantos arredondados, ECC H (30% de recuperação de erros).
   - **Baixa Visão (Amarelo sobre Preto):** polaridade invertida de alta visibilidade (contraste 19,6:1).
2. Pressione **Opções avançadas de aparência e correção...** (`Alt+A`) para personalizar:
   - **Correção de erros (`L`, `M`, `Q`, `H`)**, **Escala (2–40 pixels por módulo)**, **Zona quieta (0–16 módulos; alerta abaixo do mínimo ISO 4)**, **Versão fixa (Automática ou 1–40)** e **UTF-8 ECI explícito**.
   - **Cores (hex):** leitura ao vivo da taxa de contraste WCAG avisa se o contraste cair abaixo de `4.5:1` ou se a polaridade estiver invertida.
   - **Formato do módulo** (`Quadrado`, `Arredondado`, `Pontos / Círculos`, `Losangos`) e **Estilo dos cantos (olhos)** (`Quadrado`, `Arredondado`, `Circular`).
   - **Logotipo central:** aceita apenas imagens raster (`PNG`, `JPEG`, `BMP`, `WebP` — logotipos SVG são estritamente rejeitados por segurança). Adicionar um logotipo eleva automaticamente a correção de erros para **H (30%)**, adiciona uma margem protetora de fundo, emite aviso acima de **18%** de cobertura e aplica um teto rígido de segurança de **22%**.
3. Clique em **Gerar QR**. O NVDA QR Kit executa uma decodificação local real sobre o PNG renderizado usando `zxing-cpp` e grava um relatório objetivo em **Resumo da imagem gerada**: aprovação/falha na verificação, dimensões exatas em pixels, versão do QR, tamanho sugerido de impressão em centímetros a 300 DPI, distância recomendada de leitura, taxa de contraste e percentual exato de cobertura do logotipo.
4. Clique em **Salvar predefinição personalizada...** (`Alt+Z`) para guardar sua combinação de cores e estilos para uso futuro.

---

### Exemplo 7: Escaneamento em Lote de Pastas e Exportação de Relatórios

1. Pressione `NVDA+Control+Shift+Q` e depois `B` para abrir **Escaneamento em Lote** (ou arraste e solte vários arquivos de imagem sobre o Hub).
2. Use **Adicionar arquivos...** (`Alt+A`) ou **Selecionar pasta...** (`Alt+P`) e, opcionalmente, marque **Incluir subpastas** (`Alt+B`).
3. Pressione **Iniciar escaneamento em lote** (`Enter`). O processamento é executado em segundo plano para que o NVDA nunca trave, anunciando o progresso periodicamente. Pressione `Esc` ou **Cancelar escaneamento** (`Alt+N`) para interromper antes do fim.
4. Navegue pela lista **Resultados do lote** (`Alt+R`). Pressione **Inspecionar selecionado** (`Alt+O`) para abrir o diálogo completo **Resultado do QR Decodificado** de qualquer arquivo.
5. Exporte o relatório completo do lote em **TXT** (`Alt+T`), **CSV** (`Alt+C`) ou **JSON** (`Alt+J`). Senhas sensíveis e segredos 2FA permanecem mascarados nos relatórios exportados.

---

### Exemplo 8: Comparando Dois Códigos QR

Quer conferir se um adesivo impresso, fatura ou QR enviado por outra pessoa corresponde ao seu código Pix oficial ou site?

1. Pressione `NVDA+Control+Shift+Q` e depois `C` para abrir **Comparar Dois QRs**.
2. Para **QR 1** e **QR 2**, escolha qualquer combinação de **Arquivo de imagem**, **Imagem da área de transferência**, **Favorito salvo** ou **Texto bruto**.
3. Pressione `Enter` (**Comparar QRs**). O NVDA anuncia imediatamente se eles são **Idênticos** ou lista cada diferença exata — como domínio de URL alterado, recebedor Pix diferente, chave Pix modificada, valor alterado ou CRC16 inválido!

---

### Exemplo 9: Assistentes Estruturados e Exportação em Texto Unicode / Braille

Em **Gerar Código QR -> Tipo de conteúdo**, você também conta com assistentes guiados para:
- **Contato (vCard 3.0):** nome, telefone, e-mail, empresa/organização, site, observação.
- **Localização (Geo):** latitude, longitude e rótulo opcional do local (`geo:`).
- **E-mail (`mailto:`):** destinatário, assunto e corpo da mensagem.
- **Telefone (`tel:`)** e **SMS (`smsto:`)**.
- **Evento de calendário (`BEGIN:VEVENT`):** título, datas/horas de início e término (`YYYYMMDD` ou `YYYYMMDDTHHMMSS`), local e descrição.

Após gerar qualquer código QR, **Exportar texto / Braille...** (`Alt+B`) permite copiar ou salvar:
- **Texto Unicode em meios-blocos** (`█`, `▀`, `▄`) para terminais e anotações em texto puro.
- **Braille Unicode (`U+2800`–`U+28FF`)** para exploração tátil/educacional ou impressão em relevo. *Nota honesta: uma linha braille padrão de 40 células exibe apenas uma linha por vez e não consegue mostrar uma matriz QR 2D inteira simultaneamente, nem o texto em Braille substitui uma imagem PNG/SVG para câmeras de celular.*

---

### Exemplo 10: Favoritos e Histórico Opcional

- **Favoritos (`NVDA+Control+Shift+Q` e depois `V`):** salve explicitamente códigos QR usados com frequência (seu Pix, rede Wi-Fi de visitantes, vCard comercial, site). Gere novamente com um toque de `Enter`, copie (`Ctrl+C`), renomeie (`Alt+R`), exclua (`Delete`) ou faça backup e transfira entre computadores com **Exportar JSON...** (`Alt+P`) e **Importar JSON...** (`Alt+I`).
- **Histórico (`NVDA+Control+Shift+Q` e depois `H`):** desativado por padrão. Ative-o apenas se desejar em **Configurações do NVDA -> NVDA QR Kit**. Códigos sensíveis de Wi-Fi e 2FA ficam excluídos por padrão, a retenção possui limite máximo (padrão de 30 itens) e você pode apagar todo o histórico imediatamente por **Limpar todo o histórico** ou ao desativar a configuração.

---

## 5. Referência de Configurações

Abra **Menu do NVDA -> Preferências -> Configurações -> NVDA QR Kit** (ou pressione `NVDA+Control+Shift+Q` e depois `P`):

- **Nível padrão de correção de erros:** `L` (7%), `M` (15%, recomendado), `Q` (25%) ou `H` (30%).
- **Escala padrão do módulo:** 2 a 40 pixels por módulo (padrão `10`).
- **Zona quieta padrão:** 0 a 16 módulos (padrão `4`, mínimo ISO).
- **Predefinição de aparência padrão:** predefinição integrada ou personalizada salva.
- **Verificar automaticamente os códigos QR gerados localmente:** ativado por padrão; decodifica de volta cada PNG gerado usando `zxing-cpp`.
- **Reproduzir tons sutis de progresso:** ativado por padrão; toca tons discretos durante escaneamentos mais longos e no modo em camadas.
- **Tamanho máximo do arquivo de imagem para decodificar (MB):** 1 a 50 MB (padrão `20` MB; proteção contra bombas de descompressão também rejeita imagens acima de 40 megapixels).
- **Limpar automaticamente segredos copiados da área de transferência após (segundos):** 0 a 300 segundos (padrão `30`; defina `0` para desativar).
- **Usar modo de comandos em camadas com a tecla Q em NVDA+Control+Shift+Q:** desativado por padrão (o Hub abre diretamente).
- **Ativar histórico local de QR:** desativado por padrão (armazenado no perfil base do NVDA para que trocas de perfil nunca alterem a privacidade por engano).
- **Máximo de itens de histórico a manter:** 5 a 200 itens (padrão `30`).
- **Excluir códigos sensíveis do histórico:** ativado por padrão.
- **Limpar histórico salvo agora:** exclui imediatamente `history.json` do disco.

Todos os dados do usuário (`favorites.json`, `presets.json` e o `history.json` opcional) ficam armazenados dentro de `<NVDA configPath>\nvdaQrKit\`, garantindo compatibilidade total tanto com cópias instaladas quanto portáteis do NVDA.

---

## 6. Solução de Problemas

- **"Nenhum código QR encontrado na imagem":** verifique se o código QR não está cortado nas bordas e possui uma margem limpa (zona quieta). Em imagens pequenas de páginas web, experimente dar zoom na página (`Ctrl++`) e escanear a janela novamente (`W`).
- **O escaneamento de janela não retorna nada em um aplicativo protegido por DRM:** alguns aplicativos protegidos de vídeo ou banco bloqueiam a captura de janela do sistema operacional. Tire uma captura de tela para a área de transferência ou salve a imagem do QR e leia via `L` (área de transferência) ou `F` (arquivo).
- **O QR gerado falhou na verificação local de legibilidade:** diminua o percentual do logotipo central (mantenha em 16–18% ou menos), escolha um par de cores com maior contraste (meta >= 4.5:1) ou volte para módulos quadrados.
- **Área de trabalho segura do Windows (UAC / Tela de bloqueio):** diálogos de arquivo, gravações em disco, captura de tela e abertura externa do navegador são desativados intencionalmente na área de trabalho segura do Windows por razões de segurança.

---

## 7. Licença e Créditos de Terceiros

O NVDA QR Kit é software livre licenciado sob a **GNU General Public License v2.0** (`COPYING.txt`).

Bibliotecas offline empacotadas em tempo de execução (avisos completos de licença em `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (codificador QR ISO/IEC 18004 em Python puro).
- **zxing-cpp 3.2.3** — Apache-2.0 (decodificador C++ offline multi-QR).
- **Pillow 13.0.0** — MIT-CMU (carregamento offline de imagens raster, correção EXIF e renderização personalizada de QR).
