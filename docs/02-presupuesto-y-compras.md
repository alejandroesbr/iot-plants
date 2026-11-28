# 02 — Presupuesto y lista de compras

> **Precios en COP con IVA, consultados el 26-nov-2026** con Firecrawl y Exa en las páginas de producto de cada tienda. Cambian seguido: confírmalos antes de pagar. "Agotado" quiere decir que la página lo mostraba así ese día. **Los envíos no están incluidos.** Electronilab calcula el envío al pagar (pedido mínimo COP 20.000), y recoger en la tienda (Calle 8 Bis #78-60, Bogotá) no cuesta nada.

## Resumen

| Concepto | Plan recomendado | Plan ahorro máximo |
|---|---|---|
| Tanda 1: MVP + nodo A + herramientas | COP 218.546 | ≈ COP 196.300 |
| Tanda 2: nodo B + riego por goteo en 2 zonas + cajas | ≈ COP 273.560 | ≈ COP 241.400 |
| **Total hardware núcleo (fases 0–5)** | **≈ COP 492.100** | **≈ COP 437.700** |
| Servidor (este PC) | COP 0 | COP 0 |
| Software (todo open source o plan gratuito) | COP 0 | COP 0 |
| Energía del servidor 24/7 (estimada) | ≈ COP 8.900/mes | ≈ COP 8.900/mes |
| Opcionales (analizador lógico, batería, etc.) | ver sección 4 | — |

**Lo que no se compró:** la Raspberry Pi 5 de la guía. Solo la placa cuesta desde **COP 481.950** (Sigma, en oferta) y el kit básico **COP 864.900** (Electronilab). Usar este PC ahorra **más de lo que cuesta todo el resto del hardware**.

**Por qué es más que el estimado de la guía (≈ COP 294.000):** este plan agrega lo que pide el patio (humedad y salpicaduras, aunque esté techado), el aislamiento y un **riego por goteo con una sola bomba y 2 zonas con válvula** (huerta y ornamentales), porque las plantas son de tipos distintos. Las 2 válvulas son COP 79.000 del aumento. Son 2 cajas IP65, prensaestopas, 2 placas desde el principio y un multímetro con rango de 2 mA. Además deja la batería como opcional, no incluida.

## 1. Tanda 1 — semana 0 (MVP y nodo A)

Se compran **2 placas desde el principio**: la segunda sirve de repuesto si quemas una con 5 V y luego se convierte en el nodo B. Además ahorra un segundo envío.

| # | Pieza | Cant. | Precio unit. | Subtotal | Tienda (enlace) | Nota |
|---|---|---|---|---|---|---|
| 1 | ESP32-S3 DevKitC-1 **N16R8**, doble USB-C (nativo + CH340) | 2 | 38.900 | 77.800 | [Electronilab](https://electronilab.co/tienda/board-de-desarrollo-con-esp32-s3-n16r8-devkitc-ch340-wifi-bluetooth-usb-c-dual/) (19 uds) | El puerto USB nativo trae JTAG. Sigma la vende a [35.700](https://www.sigmaelectronica.net/producto/esp32-s3-n16r8/) pero estaba agotada |
| 2 | Sensor capacitivo de humedad de suelo v1.2/v2.0 | 3 | 15.582 (precio por 3+) | 46.746 | [Electronilab](https://electronilab.co/tienda/sensor-de-humedad-de-suelo-capacitivo-higrometro/) | 2 para el nodo A + 1 de repuesto. Al recibirlos, revisa que el chip sea **TLC555**, no NE555 |
| 3 | BH1750 (GY-302), luz I2C | 1 | 10.000 | 10.000 | [La Red Electrónica](https://laredelectronica.com/producto/sensor-de-luminosidad-digital-bh1750/) (Bogotá) | En Electronilab estaba agotado (11.300) |
| 4 | AHT20 + BMP280, temperatura/humedad/presión I2C | 1 | 13.000 | 13.000 | [Mactronica](https://www.mactronica.com.co/sensor-de-temperatura-y-humedad-aht20-bmp280) | Más barato que un BME280 y sin el riesgo de que sea un BMP280 falsificado |
| 5 | Protoboard MB102 830 puntos | 1 | 13.900 | 13.900 | [Electronilab](https://electronilab.co/tienda/protoboard-adhesiva-mb102-830-puntos-16-5cm-x-5-5cm/) | |
| 6 | 40 jumpers macho-macho 20 cm | 1 | 9.900 | 9.900 | [Electronilab](https://electronilab.co/tienda/40-cables-conectores-planos-protoboard-macho-macho/) | Quedaba 1 unidad |
| 7 | 40 jumpers macho-hembra 20 cm | 1 | 9.900 | 9.900 | [Electronilab](https://electronilab.co/tienda/40-cables-conectores-planos-protoboard-macho-hembra) | |
| 8 | Cable USB-A a USB-C **de datos**, 30 cm | 1 | 4.300 | 4.300 | [Electronilab](https://electronilab.co/tienda/cable-usb-tipo-c/) | El MacBook tiene puertos USB-A. ⚠️ El cable de 1 m "con botón" de Electronilab es **solo de carga** y no sirve para programar |
| 9 | Multímetro DT9205A (rango de 2 mA con resolución de 1 µA) | 1 | 33.000 | 33.000 | [Ideas Technology](https://ideastechnology.co/repuestos/multimetro-jyd-dt9205a) | El Aneng M118A de Electronilab (73.900) **no** baja de 20 mA |
| | **Total tanda 1** | | | **218.546** | | |

**Tanda 1 mínima**, si necesitas empezar con menos plata: 1 ESP32 (38.900), 2 sensores de suelo (31.800), BH1750, AHT20, protoboard, jumpers y cable, sin multímetro. Suma **≈ COP 131.700**. La guía insiste en el multímetro, así que cómpralo antes de conectar la bomba.

## 2. Tanda 2 — cuando el nodo A funcione (≈ semana 5)

| # | Pieza | Cant. | Precio unit. | Subtotal | Tienda (enlace) | Nota |
|---|---|---|---|---|---|---|
| 10 | Sensor capacitivo de suelo | 3 | 15.582 (precio por 3+) | 46.746 | [Electronilab](https://electronilab.co/tienda/sensor-de-humedad-de-suelo-capacitivo-higrometro/) | 2 para la huerta (nodo B) + 1 para la suculenta (nodo A, solo monitoreo) |
| 11 | Protoboard 830 | 1 | 13.900 | 13.900 | Electronilab | Cada nodo en su propia caja |
| 12 | Mini bomba **de diafragma R385, 12 V** (autocebante, ~1,45 L/min) | 1 | 13.090 (11.000 + IVA) | 13.090 | [Ja-Bots](https://ja-bots.com/producto/micro-motobomba-385-dc-12v/) (Bogotá, 6 uds) | Reemplaza a la sumergible de 5 V: para 4 o más salidas de goteo hace falta presión. Electrosena la vende a 26.000; en Electronilab (58.900) estaba agotada |
| 13 | MOSFET **IRLZ44N** (nivel lógico) | 4 | 3.570 | 14.280 | [Sigma Electrónica](https://www.sigmaelectronica.net/categoria-producto/semiconductores-de-potencia/mosfets-de-potencia-semiconductores-de-potencia/mosfet-logic-level/) | Bomba + 2 válvulas + 1 de repuesto. **No** compres módulos con IRF520: no conducen bien a 3,3 V |
| 14 | Diodo Schottky 1N5819 (flyback) | 4 | 357 | 1.428 | [Sigma Electrónica](https://www.sigmaelectronica.net/categoria-producto/componentes-de-insercion/diodos-de-insercion/diodos-schottky/) | |
| 15 | Fuente **12 V 2 A** con jack 5,5/2,1 mm | 1 | 12.000 | 12.000 | [Roostech](https://roostech.co/potencia-y-alimentacion/fuentes-y-adaptadores/adaptador-fuente-de-voltaje-12v-2a-acdc-jack-5-5mm-2/) | Fuente aparte para bomba y válvulas, como pide la guía (bomba 0,5–0,7 A + 1 válvula). En Electronilab la de 2 A (17.900) estaba agotada |
| 16 | Jack DC hembra a bornera | 2 | 1.700 | 3.400 | [Electronilab](https://electronilab.co/tienda/conector-jack-dc-2-1mm-hembra-a-bornera-2p/) | |
| 17 | Caja hermética **IP65** 10×10 (ABS) | 2 | 14.200 | 28.400 | [Homecenter](https://www.homecenter.com.co/homecenter-co/product/643817/caja-hermetica-10x10-halux/643817/) | Una por nodo. Las cajas IP66 de Kowet arrancan en 39.900 |
| 18 | Prensaestopa PG7 (cables de 3,5–6 mm) | 12 | 1.200 | 14.400 | [Electronilab](https://electronilab.co/tienda/protector-contra-humedad-para-cable-pg-7/) | Caja A: 4 (alimentación + 3 sondas). Caja B: 8 (alimentación, 2 sondas, 12 V, bomba, 2 válvulas, flotador) |
| 19 | Varios: manguera de silicona 6 mm × 1 m (acople entre la bomba y la manguera de goteo), resistencias 220 Ω y 10 kΩ, condensador 470 µF/25 V, termoencogible | — | — | ≈ 8.000 | Cualquiera de las anteriores | **Precio estimado, no verificado** |
| 20 | Sensor de nivel de agua (flotador horizontal) | 1 | 11.300 | 11.300 | [Electronilab](https://electronilab.co/tienda/sensor-horizontal-de-nivel-de-agua/) (45 uds) | Evita que la bomba trabaje en seco y avisa cuando el depósito está vacío. Va en un agujero cerca del fondo del bidón; la versión vertical cuesta [12.900](https://electronilab.co/tienda/sensor-vertical-de-nivel-de-agua-plastico-flotador-interruptor/) |
| 21 | Gotero ajustable de 8 salidas, conexión 4/7 mm | 8 | 952 (800 + IVA) | 7.616 | [Ja-Bots](https://ja-bots.com/producto/gotero-de-riego-ajustable-de-8-agujeros/) (670 uds) | 1 por maceta de huerta y ornamentales + repuestos (ajusta la cantidad a tus macetas). Las suculentas no llevan |
| 22 | Manguera de goteo 4/7 mm (~5 m) + 6 conectores en T + 2 tapones | — | — | ≈ 12.000 | Ja-Bots, viveros o ferreterías | **Precio estimado, no verificado.** Si no la consigues suelta, el [kit de Promercioca](https://promercioca.com.co/product/kit_riego) (20 m + 20 T + boquillas) cuesta 59.000 |
| 23 | **Válvula solenoide 12 V normalmente cerrada, 1/2"** | 2 | 39.500 | 79.000 | [Electronilab](https://electronilab.co/tienda/electrovalvula-valvula-selenoide-agua-12v-dc-12/) (46 uds) | Una por zona de riego. Necesita ≥ 0,02 MPa para abrir; la bomba R385 da más que eso. Alternativas: Didácticas Electrónicas 44.625 (Medellín), Osaka Electronics 86.000 (agotada) |
| 24 | Adaptador de rosca macho 1/2" a espiga para manguera | 4 | — | ≈ 8.000 | Ferretería | **Precio estimado, no verificado.** 2 por válvula |
| | **Total tanda 2** | | | **≈ 273.560** | | |

**Depósito:** un bidón reciclado de ~5 L, **opaco y con tapa** (COP 0). Es el límite físico de agua del sistema; opaco para que no crezcan algas y tapado para que no críen zancudos.

**Alimentación de los nodos:** en el plan recomendado, cada nodo usa un **cargador de celular que ya tengas** (COP 0) con un cable USB de datos. Si no tienes, suma 13.500–19.900 por fuente.

## 3. Plan de ahorro máximo (≈ COP 54.000 menos)

| Cambio | Ahorro | Riesgo |
|---|---|---|
| 6 sensores de suelo en [Zamux](https://www.zamux.co/sensor-capacitivo-humedad-de-suelo-sen0193) (Bogotá) a 9.500, en vez de Electronilab | ≈ 36.500 | Igual de genéricos. Revisa el TLC555 en ambos casos |
| AHT20+BMP280 en [Tienda Alita](https://tienda-alita.com/index.php/producto/aht20-bmp280-presion-atmosferica-temperatura-y-humedad) a 9.000 | 4.000 | Ninguno relevante |
| Una sola protoboard; el nodo B se cablea con jumpers macho-hembra | 13.900 | Cableado menos ordenado |
| *(No incluido en el total)* Empezar con **1 sola válvula**: la huerta automática y las ornamentales con riego manual | 39.500 + 1 MOSFET | Pierdes la segunda zona automática; se agrega después sin cambiar código |

**No ahorres en esto**, porque perderías funcionalidad o seguridad:

- **ESP32-S3 N16R8:** los 16 MB de flash son los que permiten guardar meses de lecturas cuando el portátil sale de casa (ver [01](01-servidor-pc.md)). En Mercado Libre hay publicaciones desde COP 21.900, pero de vendedores sin verificar. Sirven como repuesto, no como placa principal.
- **MOSFET de nivel lógico, diodo flyback y fuente aparte para la bomba:** es la seguridad funcional del riego.
- **Bomba de diafragma y sensor de nivel:** una mini bomba sumergible no tiene presión para repartir agua a varias macetas (las últimas casi no reciben), y sin flotador la bomba puede trabajar en seco hasta dañarse.
- **Caja IP65 y prensaestopas:** el techo de teja evita la lluvia directa, pero no las salpicaduras del riego (la bomba está a centímetros de la electrónica), el rocío ni la lluvia con viento. Una caja de paso común (COP 6.268) no es hermética, y una caja IP65 cuesta COP 14.200: no vale la pena arriesgar dos placas por COP 8.000.
- **Cable de datos:** un cable solo de carga te hace perder una tarde depurando.

**Ahorros que ya están incluidos en el diseño:**

- **Un solo set de sensores de ambiente (luz, temperatura, humedad):** todas las plantas comparten el mismo lugar, así que el nodo A actúa como "estación de ambiente" y el nodo B solo mide suelo y riega. Esto **ahorra ≈ COP 23.000** y, de paso, demuestra que los nodos tienen capacidades distintas declaradas en su configuración.
- **No hace falta un sensor de luz de alto rango (VEML7700):** bajo teja opaca, la luz es de cientos a pocos miles de lux, muy dentro del rango del BH1750. Si la teja es translúcida y satura, bajando su registro MTreg llega a ~100.000 lux. Está explicado en la [fase 1](fases/fase-1-sensores.md).
- **Sin escudo de radiación comprado ni panel solar:** el techo da sombra, y los nodos usan cargadores de celular.
- **Red IoT aislada sin router extra:** la tarjeta Wi-Fi del MacBook crea el punto de acceso (ver [03](03-arquitectura-y-aislamiento.md)).

## 4. Opcionales (solo si suman a tu objetivo)

| Pieza | Precio | Tienda | ¿Vale la pena? |
|---|---|---|---|
| Caudalímetro YF-S401 (0,3–6 L/min, conexión 1/4") | 25.000 | [Mactronica](https://www.mactronica.com.co/sensor-de-flujo-de-agua-yf-s401) (3 uds) | **Sí, si te sobran 25k.** Mide los mililitros reales de cada riego y detecta fugas, goteros tapados y depósito vacío. El YF-S201 (Sigma, 17.969) es para 1–30 L/min: a 1,5 L/min queda en el borde inferior y mide mal |
| Analizador lógico USB 24 MHz, 8 canales (clon Saleae, funciona con PulseView) | 45.000 | [Tienda Alita](https://tienda-alita.com/index.php/producto/analizador-logico-usb-8-canales-can-dmx-512-i2c-i2s-pcm) (Electronilab: 56.900, agotado; Dynamo: 69.000) | **Sí, para el CV.** Una captura de I2C real en el repo es evidencia de depuración que pocos juniors muestran |
| Segundo set BH1750 + AHT20 para el nodo B | ≈ 23.000 | Las mismas tiendas | Útil para validar datos cruzados: dos sensores en el mismo sitio deberían coincidir |
| Adaptador Wi-Fi USB con modo AP (chipset **RT5370, MT7610U o MT7612U**; **evita el MT7601U**, que no hace AP) | ≈ 25.000–53.000 (referencial) | Varias. Confirma el chipset antes de comprar ([lista de chipsets para Linux](https://github.com/morrownr/USB-WiFi/blob/main/home/USB_WiFi_Chipsets.md)) | **Solo si** falla el AP integrado del Mac (se prueba en la fase 0) |
| **Fase 6:** ESP32-S3 extra solo para Secure Boot | 38.900 | Electronilab | Solo si llegas a la fase 6 |
| **Fase 6:** celda Samsung 30Q 18650 3000 mAh | 36.500 | [mDrone Colombia](https://www.mdronecolombia.com/product/samsung-30q-18650-3000mah-15a/) | Ídem |
| **Fase 6:** cargador TP4056 con protección DW01, USB-C | 5.500 | [Electronilab](https://electronilab.co/tienda/modulo-cargador-bateria-de-lipo-1a-usb-c-5v-tp4056/) | Ídem |
| **Fase 6:** regulador MCP1700-3302 (1,6 µA de reposo) | 2.800 | [Electrónicos Caldas](https://www.electronicoscaldas.com/es/reguladores-referencias-conversores-de-voltaje/217-regulador-mcp1700-3302e.html) | Ídem |
| **Fase 6:** módulo INA219 | 12.500 | [Servotronik](https://servotronik.com.co/tienda/modulos-y-robotica/modulo-sensor-de-corriente-ina219) | Ídem |
| | **Fase 6 completa ≈ 96.200** | | |

## 5. Dónde comprar (para pagar pocos envíos)

1. **Electronilab** (Bogotá, recogida o Coordinadora): ESP32, sensores de suelo, protoboards, jumpers, cable, válvulas, flotador, jacks, PG7 y TP4056. Es la mayor parte del pedido.
2. **Ja-Bots** (Calle 46A Sur #23A-30, Bogotá): bomba R385 y goteros. Pregunta si tienen manguera 4/7 y conectores en T.
3. **Sigma Electrónica** (Av. Cra. 24 #61D-65, Bogotá): IRLZ44N y 1N5819. Son centavos: pídelos junto con otra cosa o recógelos.
4. **La Red Electrónica** (Cra. 9 #19-59, Bogotá) y **Mactronica**: BH1750 y AHT20.
5. **Homecenter:** cajas IP65, en cualquier sede.
6. **Ideas Technology:** multímetro (o cómpralo en una tienda física de electrónica en Bogotá).

## 6. Software (COP 0)

VS Code + extensión ESP-IDF v6.1 · Docker 29 + Compose v5 (ya instalados) · Git + GitHub (repo público: Actions gratis) · Python 3.13 (instalado) · Wokwi (navegador) · Tailscale Personal (instalado) · Telegram · Open-Meteo (sin clave para uso no comercial) · OpenSSL 3.5.9 (instalado) · PulseView (si compras el analizador).

## Fuentes de precios (26-nov-2026)

Electronilab, Ja-Bots, Promercioca, Roostech, Sigma Electrónica, La Red Electrónica, Mactronica, Zamux, Tienda Alita, Ideas Technology, Homecenter, Electrónica Col, mDrone Colombia, Electrónicos Caldas, Servotronik, Dynamo Electronics y Didácticas Electrónicas (enlaces en cada fila). La tarifa de energía es de [Más Colombia (19-nov-2026)](https://mascolombia.com/enel-tarifa-energia-noviembre/), según el pliego de Enel de noviembre de 2026.
