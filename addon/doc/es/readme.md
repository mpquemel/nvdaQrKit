# NVDA QR Kit — Manual de usuario

**Autor:** Melhym Quemel  
**Versión:** 1.0.0  
**Compatibilidad:** NVDA 2026.1 o posterior (64 bits, Python 3.13+; probado hasta NVDA 2026.3.3)  
**Licencia:** Licencia Pública General de GNU v2.0 (GPL-2.0)

---

## 1. Descripción general y garantía 100 % sin conexión

**NVDA QR Kit** es un conjunto completo y accesible de herramientas para códigos QR, **100 % sin conexión**, diseñado para NVDA. Permite a las personas ciegas o con baja visión tanto **leer** códigos QR de forma segura desde archivos, capturas de pantalla, el portapapeles o ventanas activas, como **crear** códigos QR de alta calidad, visualmente cuidados y autoverificados en formato PNG, SVG, texto Unicode o Braille Unicode, con información no visual completa y cero tráfico de internet.

### Qué garantiza NVDA QR Kit

- **Funcionamiento 100 % sin conexión:** Cada paso de generación, renderizado visual, cálculo de contraste, verificación EMV/CRC16 de Pix y decodificación de QR se ejecuta de forma local en tu equipo. El complemento nunca transmite texto, imágenes, contraseñas, enlaces ni estadísticas de uso por la red.
- **Cero ejecución automática:** Leer un código QR **nunca** abre automáticamente el navegador, un archivo local, un marcador telefónico, una aplicación de correo ni un comando del sistema. Pulsar `Intro` en el diálogo de resultados siempre copia el texto, nunca abre un enlace.
- **Privacidad por defecto:** El historial está **desactivado de forma predeterminada** (no existe ningún archivo `history.json` en el disco salvo que lo actives voluntariamente). Las contraseñas de Wi-Fi y los secretos 2FA (`otpauth://`) se ocultan en pantalla, se enmascaran al verbalizarse, se excluyen del historial por defecto y están protegidos mediante borrado temporizado opcional del portapapeles.
- **Registro depurado:** Nunca se escriben en `nvda.log` textos de códigos QR, URL, contraseñas, claves Pix, contenido del portapapeles ni rutas personales de archivos.

### Limitaciones honestas (qué no promete NVDA QR Kit)

- **No es un antivirus ni un filtro antiphishing en línea:** Confirmar que un enlace QR utiliza `https://` demuestra que el protocolo está cifrado y que no se trata de un esquema de script activo, pero no garantiza que el sitio web de destino sea confiable. Revisa siempre el dominio de destino anunciado antes de decidir abrir un enlace.
- **La validación de Pix sin conexión comprueba la estructura, no bases de datos bancarias:** Verificar la estructura EMVCo TLV y recalcular la suma de verificación CRC16-CCITT demuestra que el BR Code de Pix no está dañado ni truncado, pero no consulta al Banco Central (DICT) ni verifica la identidad del destinatario en línea.
- **No puede aislar software malicioso que ya se esté ejecutando en Windows:** El borrado automático temporizado del portapapeles reduce la ventana de tiempo durante la cual los secretos copiados permanecen en él, pero no puede impedir que un programa malicioso que ya esté supervisando tu portapapeles o tu disco acceda a ellos.

---

## 2. Instalación y requisitos

- **NVDA:** Versión **2026.1** o superior (Windows 10 o Windows 11 de 64 bits). Probado en **NVDA 2026.3.3**.
- **Dependencias:** Todas las bibliotecas necesarias (`Segno`, `zxing-cpp` y `Pillow`) están incluidas localmente dentro del paquete del complemento. No se requiere conexión a internet, instalación externa de Python ni Visual C++ 2013 Redistributable.
- **Instalación:** Instálalo desde la Tienda de complementos oficial de NVDA o abre directamente el archivo `.nvda-addon` con NVDA en ejecución y confirma el aviso.

---

## 3. Atajos de teclado y economía de comandos

NVDA QR Kit sigue una estricta **política de atajo único** para evitar colisiones con los comandos principales de NVDA o con otros complementos. En particular, NVDA QR Kit **nunca** asigna de forma deliberada `NVDA+Control+Shift+R` ni `NVDA+Control+Shift+C`, ya que pulsar `Shift` por error cerca de `NVDA+Control+R` (revertir configuración) o `NVDA+Control+C` (guardar configuración) resulta peligroso.

### Atajo global predeterminado

| Atajo | Acción |
| --- | --- |
| `NVDA+Control+Shift+Q` | Abre el **Hub de NVDA QR Kit** (o activa el modo de comandos por capas con la tecla Q si está habilitado en Opciones). |

### Atajos directos de una sola letra en el Hub

Cuando pulsas `NVDA+Control+Shift+Q`, NVDA QR Kit captura tu contexto actual (ventana activa, texto seleccionado, objeto de navegación y estado de imagen en el portapapeles) y abre el Hub inmediatamente. Dentro del Hub puedes desplazarte con `Tab` o pulsar directamente la letra de cualquier acción, lo que permite secuencias instantáneas de dos pasos como `NVDA+Control+Shift+Q` seguido de `G` o `L`:

| Tecla en el Hub | Acción |
| --- | --- |
| `G` | Abrir el diálogo **Generar QR** (prerrellenado desde la selección, el portapapeles o el objeto de navegación). |
| `F` | **Leer QR desde archivo** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Leer QR del portapapeles** (funciona con capturas/imágenes copiadas Y con archivos de imagen copiados con `Ctrl+C` en el Explorador de archivos). |
| `W` | **Escanear ventana anterior** (escanea la ventana que tenía el foco justo antes de abrir el Hub; compatible con la Cortina de pantalla). |
| `S` | **Escanear toda la pantalla** en busca de códigos QR. |
| `O` | **Escanear objeto de navegación** actual dentro de su rectángulo delimitador en busca de códigos QR. |
| `B` | Abrir el diálogo **Escaneo por lotes** (varios archivos o una carpeta con subcarpetas opcionales). |
| `C` | Abrir el diálogo **Comparar dos códigos QR**. |
| `V` | Abrir el gestor de **Favoritos**. |
| `H` | Abrir el diálogo **Historial** (visible cuando el historial está activado en Opciones). |
| `R` | **Repetir último resultado** decodificado en voz alta. |
| `P` | Abrir **Preferencias de NVDA QR Kit** en las Opciones de NVDA. |
| `Ctrl+V` | Leer inmediatamente un código QR desde el portapapeles. |
| `F1` | Abrir este manual de usuario en tu idioma activo de NVDA. |
| `Esc` | Cerrar el Hub y devolver el foco a tu aplicación anterior. |

### Modo opcional por capas con la tecla Q (sin ventana del Hub)

Si prefieres una capa de comandos sin ventana al estilo JAWS sin abrir el diálogo del Hub, activa **Usar modo de comandos por capas con la tecla Q al pulsar NVDA+Control+Shift+Q** en **Menú NVDA -> Preferencias -> Opciones -> NVDA QR Kit**. Al pulsar `NVDA+Control+Shift+Q`, se reproducirá un breve tono agudo y el complemento esperará hasta 6 segundos una sola letra (`Q` Hub, `G` generar, `L` portapapeles, `F` archivo, `W` ventana, `S` pantalla, `O` objeto, `B` escaneo por lotes, `C` comparar, `V` favoritos, `H` historial, `R` repetir, `P` preferencias o `Esc` para cancelar).

### Personalizar atajos directos

Cada comando individual de NVDA QR Kit (incluidos **Generar rápidamente un QR a partir del texto seleccionado / del portapapeles / del objeto de navegación** y **Copiar al portapapeles el contenido del último código QR decodificado**) está registrado sin gesto predeterminado en la categoría **NVDA QR Kit** dentro de **Menú NVDA -> Preferencias -> Gestos de entrada**, para que puedas asignar en cualquier momento atajos directos de una sola pulsación a tus flujos de trabajo favoritos.

### Atajos comunes en los diálogos

| Atajo | Comportamiento |
| --- | --- |
| `Intro` | Activa el **botón seguro predeterminado** (en Generar: **Generar QR**; en Resultado de QR decodificado: **Copiar contenido**, ¡nunca abre un enlace!). |
| `Esc` | Cierra el diálogo o cancela un escaneo por lotes en curso. |
| `Ctrl+V` | (En el Hub y en Resultado de QR decodificado) Lee inmediatamente una imagen o archivo QR desde el portapapeles. |
| `Ctrl+Shift+C` | (En el diálogo Generar) Copia la imagen PNG del QR generado al portapapeles. |
| `Ctrl+S` | (En el diálogo Generar) Abre «Guardar archivo PNG...». |
| `Ctrl+C` | (En listas: Resultado de QR decodificado, Favoritos, Historial) Copia el contenido del elemento seleccionado. |
| `Supr` | (En Favoritos e Historial) Elimina el elemento seleccionado previa confirmación. |
| `F1` | Abre este manual. |

---

## 4. Guías prácticas paso a paso

### Ejemplo 1: Pagar y cobrar con Pix (BR Code — Verificación 100 % sin conexión)

#### Leer un código QR Pix en un sitio web, PDF o portapapeles

1. Si se muestra un código QR Pix en tu navegador o visor de PDF, pulsa `NVDA+Control+Shift+Q` seguido de `W` (**Escanear ventana anterior**). Como alternativa, copia la imagen (`Clic derecho -> Copiar imagen`) o copia un archivo de imagen en el Explorador de archivos (`Ctrl+C`) y pulsa `NVDA+Control+Shift+Q` y luego `L`.
2. NVDA anuncia un resumen conciso y seguro, por ejemplo:  
   `"1 código QR leído: Pix válido (Estático), destinatario Padaria Central, importe BRL 24.50. Abriendo detalles."`
3. En el diálogo **Resultado de QR decodificado**, recorre con las flechas el **Resumen estructurado** para inspeccionar:
   - **Validación:** estructura EMV válida y CRC16 verificado (o una advertencia explícita si la suma de verificación CRC16 no es válida o está dañada).
   - **Tipo de Pix:** Estático o Dinámico.
   - **Destinatario, Ciudad, Importe, Clave Pix / URL dinámica y TxID.**
4. Pulsa `Intro` (**Copiar contenido**) o `Alt+P` (**Copiar Pix Copia y Pega**) para copiar la cadena EMV verificada al portapapeles y pegarla en tu aplicación bancaria.

#### Crear tu propio código QR Pix estático

1. Pulsa `NVDA+Control+Shift+Q` y luego `G` para abrir **Generar código QR**.
2. En **Tipo de contenido**, selecciona **Pix estático (BR Code)**.
3. Completa los campos guiados:
   - **Clave Pix:** CPF (11 dígitos, con verificación de dígitos de control), CNPJ (14 dígitos), dirección de correo electrónico, teléfono E.164 (`+5521999998888`) o clave aleatoria UUID.
   - **Nombre del destinatario** (normalizado automáticamente a ASCII del BACEN hasta 25 caracteres) y **Ciudad** (hasta 15 caracteres).
   - **Importe en BRL** (déjalo en blanco para importe abierto) y **TxID** opcional (por defecto `***`).
4. Pulsa **Construir contenido desde el asistente** (o ve directamente a **Generar QR** con `Intro`). NVDA QR Kit calcula la cadena EMVCo TLV exacta y la suma de verificación CRC16-CCITT, genera la imagen QR, vuelve a decodificarla localmente con `zxing-cpp` para certificar el 100 % de precisión y anuncia las dimensiones junto con la relación de contraste WCAG.
5. Pulsa `Ctrl+Shift+C` para copiar la imagen QR, `Ctrl+S` para guardar PNG, `Alt+S` para guardar SVG listo para imprimir o `Alt+V` para guardarlo en **Favoritos** y reutilizarlo rápidamente.

---

### Ejemplo 2: Compartir y leer redes Wi-Fi de forma segura

#### Leer un código QR Wi-Fi sin exponer la contraseña en voz alta

1. Escanea una imagen QR de Wi-Fi desde archivo (`F`), portapapeles (`L`) o arrastrándola y soltándola sobre el Hub.
2. NVDA verbaliza: `"1 código QR leído: Red Wi-Fi Office_5G, seguridad WPA. Contraseña oculta."` Observa que la contraseña **nunca se verbaliza automáticamente**, protegiendo tu privacidad en espacios compartidos o llamadas de voz.
3. En **Resultado de QR decodificado**, el contenido sin procesar también enmascara la contraseña (`P:********`).
4. Pulsa `Alt+L` (**Copiar clave/secreto**) para copiar únicamente la contraseña Wi-Fi. NVDA anuncia:  
   `"Secreto copiado al portapapeles. Se borrará automáticamente en 30 segundos."`
5. Pega la contraseña en la configuración Wi-Fi de Windows. Pasados 30 segundos (configurable en Opciones), NVDA QR Kit comprueba si el portapapeles todavía contiene esa contraseña y la borra automáticamente.
6. Si necesitas leer la contraseña carácter a carácter con voz o Braille, marca **Mostrar secreto oculto en pantalla** (`Alt+O`).

#### Crear un código QR Wi-Fi para invitados

1. Abre **Generar código QR** (`NVDA+Control+Shift+Q` y luego `G`).
2. Selecciona **Red Wi-Fi** en **Tipo de contenido**.
3. Introduce el **SSID**, elige **WPA/WPA2/WPA3**, **WEP** o **Abierta**, escribe la contraseña (campo oculto) y opcionalmente marca **Red oculta**. Los caracteres especiales (`;`, `:`, `,`, `\`, `"`) se escapan automáticamente.
4. Pulsa `Intro` para generar y verificar, y luego guarda como PNG o SVG para imprimir o compartir.

---

### Ejemplo 3: Escanear un boleto, un código 2FA o WhatsApp Web directamente en pantalla

NVDA QR Kit puede capturar la ventana activa mediante la API de Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), que lee el contenido de la ventana **incluso cuando la Cortina de pantalla de NVDA está activada**:

1. Enfoca la pestaña del navegador, portal bancario, WhatsApp Web, Discord o PDF que muestra el código QR.
2. Pulsa `NVDA+Control+Shift+Q` y luego pulsa:
   - `W` para escanear la **ventana anterior** (recomendado para navegadores y PDF, funciona con la Cortina de pantalla);
   - `S` para escanear **toda la pantalla**; o
   - `O` para escanear solo el **objeto de navegación actual de NVDA** (ideal cuando el cursor de navegación está situado sobre una imagen concreta).
3. Si aparecen varios códigos QR en la misma pantalla o documento, el diálogo de resultados abre una lista que muestra de cada QR su **Tipo**, **Resumen**, **Posición** (por ejemplo, superior izquierda, centro, inferior derecha) y estado de **Seguridad**. Usa las flechas Arriba/Abajo en la lista para inspeccionar cada QR sin perder el foco.

---

### Ejemplo 4: Transferir texto o enlaces entre el ordenador y el teléfono móvil

1. Selecciona cualquier texto o URL en el Bloc de notas, Word o tu navegador (o cópialo al portapapeles).
2. Pulsa `NVDA+Control+Shift+Q` y luego `G`. El campo **Contenido** se rellena automáticamente desde tu selección (prioridad: Selección -> Portapapeles -> Objeto de navegación).
3. Pulsa `Intro` para generar y verificar. Las personas con baja visión o compañeros videntes pueden escanear directamente la vista previa visual, o puedes pulsar `Ctrl+Shift+C` para copiar el mapa de bits PNG y pegarlo en WhatsApp, Word o correo electrónico.
4. Para flujos de trabajo aún más rápidos con una sola pulsación, asigna un gesto personal en **Gestos de entrada de NVDA -> NVDA QR Kit** a **Generar rápidamente un QR a partir del texto seleccionado y copiar la imagen al portapapeles**.

---

### Ejemplo 5: Detectar enlaces sospechosos y códigos QR maliciosos

Los códigos QR maliciosos (*quishing*) suelen intentar ejecutar scripts, abrir controladores locales de Windows, suplantar dominios u ocultarse tras acortadores. NVDA QR Kit aplica una política de seguridad **con cierre seguro ante fallos** (*fail-closed*):

- **Bloqueados de forma permanente (no se pueden abrir):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, rutas locales de Windows (`C:\...`), recursos compartidos de red UNC (`\\server\share`) y cualquier esquema URI personalizado desconocido, incluso si está ofuscado con mayúsculas y minúsculas mezcladas, tabulaciones o espacios. El botón **Abrir en el navegador** se desactiva mostrando **«Apertura bloqueada por seguridad»**.
- **Advertencias de suplantación destacadas con claridad:**
  - **Credenciales incrustadas (`https://mybank.com@scam.xyz`):** Te alerta y muestra el dominio de destino real (`scam.xyz`).
  - **IDN Punycode / homógrafos (`xn--...` o mezcla de letras latinas y cirílicas):** Muestra el host punycode literal y advierte sobre dominios visualmente similares.
  - **Caracteres invisibles o de anulación bidireccional (`U+202E`):** Advierte explícitamente que se detectaron caracteres ocultos de inversión de texto.
  - **Acortadores de URL (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, etc.):** Advierte que el destino final real no puede comprobarse sin conexión.
  - **`http://` sin cifrar:** Advierte que la conexión no es HTTPS.
- **Apertura explícita en dos pasos:** Pulsar `Intro` siempre copia el texto. Para abrir un enlace permitido `https://` o `http://`, pulsa `Alt+A` (**Abrir en el navegador...**), revisa detenidamente el diálogo de confirmación que anuncia el **Esquema**, el **Dominio de destino** exacto y cualquier advertencia, y confirma con **Sí**.

---

### Ejemplo 6: Estilo visual personalizado, ajustes preestablecidos y logotipos centrales (verificados sin visión)

Las personas ciegas pueden crear con total confianza códigos QR visualmente atractivos y con identidad gráfica sin tener que adivinar si una cámara podrá escanearlos:

1. En **Generar código QR**, elige un **Ajuste preestablecido de apariencia**:
   - **Estándar de alto contraste:** Negro sobre blanco (contraste WCAG 21:1), ECC M, escala 10.
   - **Impresión vectorial (SVG):** ECC Q, estilo vectorial nítido para documentos impresos.
   - **Póster grande:** Escala 24, zona silenciosa 6, alta resolución para carteles de pared.
   - **Logotipo central seguro (ECC H):** Azul marino oscuro sobre blanco, módulos y ojos redondeados, ECC H (30 % de recuperación de errores).
   - **Baja visión (amarillo sobre negro):** Polaridad invertida de alta visibilidad (contraste 19,6:1).
2. Pulsa **Opciones avanzadas de apariencia y errores...** (`Alt+A`) para personalizar:
   - **Corrección de errores (`L`, `M`, `Q`, `H`)**, **Escala (2–40 px/módulo)**, **Zona silenciosa (0–16 módulos; advierte por debajo del mínimo ISO de 4)**, **Versión fija (Automático o 1–40)** y **UTF-8 ECI explícito**.
   - **Colores (hex):** La lectura en vivo de la relación de contraste WCAG advierte si el contraste baja de `4.5:1` o si la polaridad está invertida.
   - **Forma de los módulos** (`Cuadrado`, `Redondeado`, `Puntos / Círculos`, `Rombos`) y **Estilo de los ojos de esquina** (`Cuadrado`, `Redondeado`, `Circular`).
   - **Logotipo central:** Acepta únicamente imágenes rasterizadas (`PNG`, `JPEG`, `BMP`, `WebP`; los logotipos SVG se rechazan estrictamente por seguridad). Añadir un logotipo eleva automáticamente la corrección de errores a **H (30 %)**, añade un margen protector de fondo, advierte por encima del **18 %** de cobertura y aplica un límite estricto de seguridad del **22 %**.
3. Pulsa **Generar QR**. NVDA QR Kit ejecuta una comprobación real de decodificación local sobre el PNG renderizado mediante `zxing-cpp` y escribe un informe objetivo en **Resumen de la imagen generada**: resultado de la verificación (superada/fallida), dimensiones exactas en píxeles, versión QR, tamaño de impresión sugerido en centímetros a 300 PPP, distancia de escaneo recomendada, relación de contraste y porcentaje exacto de cobertura del logotipo.
4. Pulsa **Guardar ajuste personalizado...** (`Alt+U`) para conservar tu propia combinación de colores y estilo para usos futuros.

---

### Ejemplo 7: Escaneo por lotes de carpetas y exportación de informes

1. Pulsa `NVDA+Control+Shift+Q` y luego `B` para abrir **Escaneo por lotes** (o arrastra y suelta varios archivos de imagen sobre el Hub).
2. Usa **Añadir archivos...** (`Alt+A`) o **Seleccionar carpeta...** (`Alt+P`), y marca opcionalmente **Incluir subcarpetas** (`Alt+B`).
3. Pulsa **Iniciar escaneo por lotes** (`Intro`). El procesamiento se ejecuta en un hilo en segundo plano para que NVDA nunca se bloquee y anuncia el progreso periódicamente. Pulsa `Esc` o **Cancelar escaneo** (`Alt+N`) para detenerlo antes de tiempo.
4. Recorre la lista de resultados (`Alt+R`). Pulsa **Inspeccionar seleccionado** (`Alt+S`) para abrir el diálogo completo **Resultado de QR decodificado** de cualquier archivo.
5. Exporta el informe completo del lote en formato **TXT** (`Alt+T`), **CSV** (`Alt+C`) o **JSON** (`Alt+J`). Las contraseñas sensibles y los secretos 2FA permanecen enmascarados en los informes exportados.

---

### Ejemplo 8: Comparar dos códigos QR

¿Quieres verificar si una pegatina impresa, una factura o un QR enviado por otra persona coincide con tu código Pix o sitio web oficial?

1. Pulsa `NVDA+Control+Shift+Q` y luego `C` para abrir **Comparar dos códigos QR**.
2. Para **QR 1** y **QR 2**, elige cualquier combinación de **Archivo de imagen**, **Imagen del portapapeles**, **Favorito guardado** o **Texto sin procesar**.
3. Pulsa `Intro` (**Comparar códigos QR**). NVDA anuncia inmediatamente si son **Idénticos** o enumera cada diferencia exacta, como un dominio URL modificado, un destinatario Pix alterado, una clave Pix diferente, un importe distinto o un CRC16 no válido.

---

### Ejemplo 9: Asistentes estructurados y exportación en texto Unicode / Braille

En **Generar código QR -> Tipo de contenido**, también dispones de asistentes guiados para:
- **Contacto (vCard 3.0):** Nombre, teléfono, correo electrónico, organización, sitio web y nota.
- **Ubicación (Geo):** Latitud, longitud y etiqueta opcional del lugar (`geo:`).
- **Correo electrónico (`mailto:`):** Destinatario, asunto y cuerpo del mensaje.
- **Teléfono (`tel:`)** y **SMS (`smsto:`)**.
- **Evento de calendario (`BEGIN:VEVENT`):** Título, fechas/horas de inicio y fin (`AAAAMMDD` o `AAAAMMDDTHHMMSS`), ubicación y descripción.

Después de generar cualquier código QR, **Exportar texto / Braille...** (`Alt+B`) te permite copiar o guardar:
- **Texto Unicode de medios bloques** (`█`, `▀`, `▄`) para terminales y notas de texto sin formato.
- **Braille Unicode (`U+2800`–`U+28FF`)** para exploración táctil/educativa o impresión en relieve. *Nota honesta: una línea braille estándar de 40 celdas muestra solo una fila cada vez y no puede representar toda una matriz QR bidimensional simultáneamente, ni el texto Braille sustituye a una imagen PNG/SVG para cámaras de teléfonos móviles.*

---

### Ejemplo 10: Favoritos e historial opcional

- **Favoritos (`NVDA+Control+Shift+Q` y luego `V`):** Guarda explícitamente los códigos QR que usas con frecuencia (tu Pix, la red Wi-Fi de invitados, tu vCard profesional, tu sitio web). Regénéralos con una sola pulsación de `Intro`, cópialos (`Ctrl+C`), renómbralos (`Alt+R`), elimínalos (`Supr`) o haz copias de seguridad y transfiérelos entre equipos con **Exportar JSON...** (`Alt+X`) e **Importar JSON...** (`Alt+I`).
- **Historial (`NVDA+Control+Shift+Q` y luego `H`):** Desactivado por defecto. Actívalo únicamente si lo deseas en **Opciones de NVDA -> NVDA QR Kit**. Los códigos sensibles de Wi-Fi y 2FA se excluyen por defecto, la retención tiene un límite (30 elementos por defecto) y puedes borrar todo el historial al instante con **Vaciar todo el historial** o al desactivar la opción.

---

## 5. Referencia de opciones

Abre **Menú NVDA -> Preferencias -> Opciones -> NVDA QR Kit** (o pulsa `NVDA+Control+Shift+Q` y luego `P`):

- **Nivel de corrección de errores predeterminado:** `L` (7 %), `M` (15 %, recomendado), `Q` (25 %) o `H` (30 %).
- **Escala de módulo predeterminada:** de 2 a 40 píxeles por módulo (por defecto `10`).
- **Zona silenciosa predeterminada:** de 0 a 16 módulos (por defecto `4`, mínimo ISO).
- **Ajuste preestablecido de apariencia predeterminado:** ajuste integrado o ajuste personalizado guardado.
- **Verificar automáticamente los códigos QR generados de forma local:** activado por defecto; decodifica de vuelta cada PNG generado con `zxing-cpp`.
- **Reproducir tonos sutiles de progreso:** activado por defecto; reproduce tonos discretos durante los escaneos más largos y el modo de tecla por capas.
- **Tamaño máximo de archivo de imagen a decodificar (MB):** de 1 a 50 MB (por defecto `20` MB; la protección contra bombas de descompresión también rechaza imágenes de más de 40 megapíxeles).
- **Borrar automáticamente secretos copiados del portapapeles tras (segundos):** de 0 a 300 segundos (por defecto `30`; establece `0` para desactivarlo).
- **Usar modo de comandos por capas con la tecla Q al pulsar NVDA+Control+Shift+Q:** desactivado por defecto (el Hub se abre directamente).
- **Activar el historial local de QR:** desactivado por defecto (se guarda en el perfil base de NVDA para que los cambios de perfil nunca alteren la privacidad accidentalmente).
- **Límite de elementos del historial a conservar:** de 5 a 200 elementos (por defecto `30`).
- **Excluir códigos sensibles del historial:** activado por defecto.
- **Borrar el historial guardado ahora:** elimina inmediatamente `history.json` del disco.

Todos los datos de usuario (`favorites.json`, `presets.json` y el archivo opcional `history.json`) se almacenan dentro de `<NVDA configPath>\nvdaQrKit\`, lo que garantiza compatibilidad total tanto con instalaciones estándar como con copias portables de NVDA.

---

## 6. Solución de problemas

- **«No se encontró ningún código QR en la imagen»:** Comprueba que el código QR no esté recortado en los bordes y que incluya un margen claro (zona silenciosa). En imágenes pequeñas de páginas web, prueba a ampliar la página (`Ctrl++`) y volver a escanear la ventana (`W`).
- **El escaneo de ventana no devuelve nada en una aplicación protegida con DRM:** Algunas aplicaciones protegidas de vídeo o banca bloquean la captura de ventanas del sistema operativo. Haz una captura de pantalla al portapapeles o guarda la imagen del QR y léela mediante `L` (portapapeles) o `F` (archivo).
- **El QR generado no superó la verificación local de legibilidad:** Reduce el porcentaje del logotipo central (mantente en el 16–18 % o menos), elige una combinación de colores con mayor contraste (objetivo >= 4.5:1) o vuelve a usar módulos cuadrados.
- **Escritorio seguro de NVDA (UAC / Pantalla de bloqueo):** Los diálogos de archivos, la escritura en disco, la captura de pantalla y la apertura de navegadores externos están desactivados intencionadamente en el escritorio seguro de Windows por motivos de seguridad.

---

## 7. Licencia y créditos de terceros

NVDA QR Kit es software libre distribuido bajo la **Licencia Pública General de GNU v2.0** (`COPYING.txt`).

Bibliotecas de ejecución sin conexión incluidas (avisos completos de licencia en `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (codificador QR ISO/IEC 18004 en Python puro).
- **zxing-cpp 3.2.3** — Apache-2.0 (decodificador C++ multi-QR sin conexión).
- **Pillow 13.0.0** — MIT-CMU (carga de imágenes rasterizadas sin conexión, corrección EXIF y renderizado personalizado de QR).
