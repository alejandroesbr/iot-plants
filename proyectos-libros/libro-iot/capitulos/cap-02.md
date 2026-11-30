# Capítulo 2 — Subsistema de memoria Flash/PSRAM, fuentes de reloj e interfaces de programación

**Módulo 1 — Arquitectura de hardware y diseño de PCB con ESP32-S3**

**Prerrequisitos:** Capítulo 1 (Sección 1.2.3 y Sección 1.2.5).

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), secciones 1.3.1, 1.3.4, 1.3.5, 1.3.7, 1.3.8, 1.3.10, 1.3.12, 1.3.13, 1.4.3, 1.4.5, 1.4.6, 1.4.8, 1.4.9 y 1.5 (pp. impresas 4–6, 9–19, 24, 28–32, 35–36).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), secciones 1, 2.2–2.6, 3.3–3.4, 4.1.2, 4.1.3.3, 4.1.3.9, 4.2.1 y 5.7 (pp. 13–24, 31, 34–42, 45, 51–57, 68–69, 79).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulos 4, 6, 7, 8, 10, 14, 17, 26, 30, 32 y 33 (pp. 408–411, 493–494, 529–538, 607–608, 624–628, 680–682, 828, 840, 924–932, 944, 955, 1106–1110, 1227–1231, 1243–1258).
- Espressif Systems (2026). *ESP32-S3-WROOM-1 & ESP32-S3-WROOM-1U Datasheet* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_WROOM_1_Datasheet.pdf` (**F09**), secciones 1.2, 3.2, 8 y 9 (pp. 3–4, 11–12, 39–41).

---

## 2.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Integrar** memorias Flash y PSRAM tanto en encapsulado (*in-package*) como externas (*off-package*) sobre el bus `SPI0`/`SPI1` y el dominio `VDD_SPI`, aplicando las reglas de reserva estricta de pines (`GPIO26`–`GPIO32` en Quad SPI, `GPIO33`–`GPIO37` en Octal SPI y cambio de dominio de `GPIO47`/`GPIO48` a $1{,}8\ \text{V}$ en variantes como `ESP32-S3R16V`), las resistencias serie de amortiguamiento y el código de corrección de errores (ECC) para operación hasta $85\ \text{°C}$. Se verifica con la pregunta A1, el problema B2 y el caso de estudio 2.5.
2. **Dimensionar** el oscilador principal obligatorio de cristal de $40\ \text{MHz}$ ($\pm 10\ \text{ppm}$, amplitud $> 500\ \text{mV}$, red serie de $24\ \text{nH}$ inicial en `XTAL_P`) y sus condensadores de carga $C_1$ y $C_4$ descontando la capacitancia parásita $C_{\text{stray}}$, cuantificando el impacto de un desajuste capacitivo sobre la desviación de portadora Wi-Fi/BLE en $2{,}4\ \text{GHz}$. Se verifica con la pregunta A2, el problema B1 y el caso de estudio 2.5.
3. **Diseñar** la etapa opcional de reloj RTC de $32{,}768\ \text{kHz}$ ($\text{ESR} \le 70\ \text{k}\Omega$) sobre `XTAL_32K_P`/`XTAL_32K_N` (`GPIO15`/`GPIO16`) y configurar los divisores fraccionarios del reloj de respaldo `BACKUP32K_CLK` gobernado por el perro guardián `XTWDT` ante fallos de oscilación en campo. Se verifica con el problema B3 y el caso de estudio 2.5.
4. **Implementar** las interfaces físicas y lógicas de programación, registro y depuración por `UART0` (`GPIO43`/`GPIO44`, filtro serie de $499\ \Omega$ en `U0TXD`, divisor fraccionario de baudios y silenciamiento de mensajes ROM) y por el controlador nativo `USB Serial/JTAG` / `USB OTG` (`GPIO19` `USB_D-` y `GPIO20` `USB_D+`, par diferencial de $90\ \Omega \pm 10\ \%$, *pull-up* interno seleccionable de $2{,}2\ \text{k}\Omega$ o $1{,}1\ \text{k}\Omega$, máquina de estados `RTS`/`DTR` y bloqueo de cambios de pines por *eFuse*). Se verifica con las preguntas A3, A4, A5 y los problemas B4 y B5.
5. **Auditar** mediante firmware en C (ESP-IDF) la fuente activa del árbol de relojes (`SYSTEM_SYSCLK_CONF_REG` y `RTC_CNTL_RTC_CLK_CONF_REG`), el divisor exacto de `UART0` (`UART_CLKDIV_REG`) y el estado eléctrico del transceptor USB integrado (`USB_SERIAL_JTAG_CONF0_REG`). Se verifica en la sección 2.3.2.

### Alcance técnico

- **Incluye:** la organización de memoria interna/externa y cachés del ESP32-S3, el mapeo pin a pin para Single, Dual, Quad y Octal SPI, las variantes térmicas de chip y módulos `WROOM-1`/`1U`, la física del oscilador de cuarzo de $40\ \text{MHz}$ y del cristal RTC de $32{,}768\ \text{kHz}$, el árbol de relojes de CPU/APB/periféricos, el amortiguamiento serie en buses `UART`/`SPI`/`SDIO`/`USB`, y la arquitectura del transceptor compartido entre `USB OTG` y `USB Serial/JTAG`.
- **No incluye:** el diseño electromagnético de la línea de radiofrecuencia de $50\ \Omega$, el *stub* de supresión de segundo armónico ni el apilamiento físico detallado de 4 capas con zonas de exclusión de antena (capítulo 3); ni la tabla de particiones lógica y las actualizaciones OTA sobre la memoria Flash (Secciones 4.2.2 y 4.2.3).

---

## 2.2 Fundamento físico, matemático y normativo

### 2.2.1 Arquitectura del subsistema de memoria Flash y PSRAM

El ESP32-S3 integra en la pastilla de silicio (*on-die*) $384\ \text{KB}$ de memoria ROM para código de arranque, $512\ \text{KB}$ de SRAM principal (capaz de operar hasta $240\ \text{MHz}$), $8\ \text{KB}$ de memoria `RTC FAST`, $8\ \text{KB}$ de memoria `RTC SLOW` y un bloque de $4096\ \text{bits}$ de *eFuses* ($1792\ \text{bits}$ disponibles para el usuario) [F07, Sección 4.1.2.1, pp. 38–39; F08, Sección 15.3, p. 684]. Sin embargo, el SoC carece de memoria Flash no volátil monolítica dentro del propio dado CMOS: requiere obligatoriamente memoria Flash SPI en encapsulado (*in-package*) o externa (*off-package*) para almacenar el firmware y los datos, mientras que la PSRAM SPI es opcional [F01, Sección 1.3.4, p. 9].

El acceso desde los dos núcleos LX7 hacia la memoria externa se realiza a través de cuatro controladores SPI diferenciados [F07, Sección 4.2.1.5, p. 53; F08, Sección 30.1, p. 1106]:

- **`SPI0` y `SPI1` ( dedicados a memoria):** `SPI0` es operado por el hardware de caché (caché de instrucciones configurable en $16$ o $32\ \text{KB}$, y caché de datos configurable en $32$ o $64\ \text{KB}$, con líneas de $16$ o $32\ \text{B}$) y por el controlador `GDMA`, además del bloque de cifrado/descifrado al vuelo `XTS-AES` conforme a IEEE Std 1619-2007 [F07, Secciones 4.1.2.2–4.1.2.3 y 4.1.4.7, pp. 39, 49]. `SPI1` es utilizado por la CPU para operaciones explícitas de programación, borrado de sectores y lectura de identificadores JEDEC. Aunque la unidad de gestión de memoria (`MMU`) admite direccionar hasta $1\ \text{GB}$ físico externo, en un instante dado mapea simultáneamente hasta $32\ \text{MB}$ en el espacio de instrucciones (`0x4200_0000`–`0x43FF_FFFF`) y hasta $32\ \text{MB}$ en el espacio de datos (`0x3C00_0000`–`0x3DFF_FFFF`), en bloques individuales de $64\ \text{KB}$ [F07, Fig. 4-1 y Sección 4.1.2.2, pp. 38–39].
- **`GP-SPI2` (prefijo de señal `FSPI`) y `GP-SPI3` (prefijo `SPI3`):** controladores periféricos de propósito general hasta $80\ \text{MHz}$ como maestro y $60\ \text{MHz}$ como esclavo [F08, Sección 30.3, p. 1108]. Una diferencia arquitectónica crítica para el diseño de PCB es que `GP-SPI2` puede enrutar sus señales directamente a través de `IO_MUX` (evitando retardos de sincronización en `GPIO9`–`GPIO14` o `GPIO33`–`GPIO38`; F07, Tabla 2-4, pp. 21–22) y soporta modos Octal/OPI con hasta seis líneas `CS` (`FSPICS0`–`FSPICS5`), mientras que `GP-SPI3` pasa exclusivamente por la matriz GPIO, llega como máximo a Quad SPI/QPI y ofrece tres líneas `CS` (`SPI3_CS0`–`SPI3_CS2`) [F08, Secciones 30.2–30.5.1, pp. 1107–1110].

La Tabla 2.1 consolida el mapeo físico entre los pines del encapsulado QFN56, su numeración GPIO equivalente en `IO_MUX`, el dominio eléctrico que los alimenta y su asignación en buses Quad SPI (4 líneas de datos) frente a Octal SPI (8 líneas de datos más estrobo `DQS`).

**Tabla 2.1 — Mapeo de pines del bus de memoria `SPI0`/`SPI1` y reglas de ocupación (según F01, Tablas 3–5 y Tabla 9; F07, Tablas 2-4, 2-14 y 7-1; F08, Cap. 6, p. 494).**

| Pin QFN56 | Nombre pad | GPIO equivalente (`IO_MUX` F1) | Dominio eléctrico | Estado en reset | Función Quad SPI (Flash / PSRAM) | Función Octal SPI (Flash / PSRAM) |
|---|---|---|---|---|---|---|
| 28 | `SPICS1` | `GPIO26` | `VDD_SPI` | `IE, WPU` | `—` / `CE#` (PSRAM) | `—` / `CE#` (PSRAM) |
| 30 | `SPIHD` | `GPIO27` | `VDD_SPI` | `IE, WPU` | `HOLD#` / `SIO3` | `DQ3` / `DQ3` |
| 31 | `SPIWP` | `GPIO28` | `VDD_SPI` | `IE, WPU` | `WP#` / `SIO2` | `DQ2` / `DQ2` |
| 32 | `SPICS0` | `GPIO29` | `VDD_SPI` | `IE, WPU` | `CS#` (Flash) / `—` | `CS#` (Flash) / `—` |
| 33 | `SPICLK` | `GPIO30` | `VDD_SPI` | `IE, WPU` | `CLK` / `CLK` | `CLK` / `CLK` |
| 34 | `SPIQ` | `GPIO31` | `VDD_SPI` | `IE, WPU` | `DO` / `SO (SIO1)` | `DQ1` / `DQ1` |
| 35 | `SPID` | `GPIO32` | `VDD_SPI` | `IE, WPU` | `DI` / `SI (SIO0)` | `DQ0` / `DQ0` |
| 38 | `GPIO33` | `GPIO33` | `VDD_SPI` o `VDD3P3_CPU` | `IE` (posreset) | Libre si no hay Octal | `DQ4` (`SPIIO4`) |
| 39 | `GPIO34` | `GPIO34` | `VDD_SPI` o `VDD3P3_CPU` | `IE` (posreset) | Libre si no hay Octal | `DQ5` (`SPIIO5`) |
| 40 | `GPIO35` | `GPIO35` | `VDD_SPI` o `VDD3P3_CPU` | `IE` (posreset) | Libre si no hay Octal | `DQ6` (`SPIIO6`) |
| 41 | `GPIO36` | `GPIO36` | `VDD_SPI` o `VDD3P3_CPU` | `IE` (posreset) | Libre si no hay Octal | `DQ7` (`SPIIO7`) |
| 42 | `GPIO37` | `GPIO37` | `VDD_SPI` o `VDD3P3_CPU` | `IE` (posreset) | Libre si no hay Octal | `DQS / DM` (`SPIDQS`) |
| 37 | `SPICLK_P` | `GPIO47` | `VDD_SPI` o `VDD3P3_CPU` | `IE` | Libre (`GPIO47`) | Reloj dif. `SPICLK_P_DIFF` (opcional) |
| 36 | `SPICLK_N` | `GPIO48` | `VDD_SPI` o `VDD3P3_CPU` | `IE` | Libre (`GPIO48`) | Reloj dif. `SPICLK_N_DIFF` (opcional) |

De la Tabla 2.1 y del análisis comparativo de variantes en **F01** (pp. 9–10, 15), **F07** (Tabla 1-1, p. 13) y **F09** (Tablas 1-1, 1-2 y 3-1, pp. 3–4, 11–12) se desprenden cuatro leyes de diseño industrial innegociables:

1. **Exclusividad física del bus `SPI0`/`SPI1`:** los pines de memoria del chip admiten como máximo **una memoria Flash** (en `SPICS0`) y **una memoria PSRAM** (en `SPICS1`) [F01, p. 9]. Si una variante ya incluye Flash y PSRAM en encapsulado (como `ESP32-S3FH4R2`), esos pines no pueden conectar ninguna memoria adicional ni utilizarse para periféricos externos. En los módulos `ESP32-S3-WROOM-1`/`1U`, los pines `GPIO26`–`GPIO34` ni siquiera se exponen en el contorno almenado del módulo; sin embargo, `IO35`, `IO36` e `IO37` (pines 28, 29 y 30 del módulo) sí salen al exterior para mantener huella común, quedando **estrictamente prohibido conectarlos** en variantes con PSRAM Octal (`N4R8`, `N8R8`, `N16R8` y `N16R16VA`) porque internamente están unidos a `DQ6`, `DQ7` y `DQS` a través de resistencias de $0\ \Omega$ [F09, Tabla 3-1 Nota b, p. 12; Fig. 8-1, p. 39].
2. **Acoplamiento de dominio de tensión en `GPIO47` y `GPIO48`:** `SPICLK_N` (`GPIO48`), `SPICLK_P` (`GPIO47`) y `GPIO33`–`GPIO37` comparten dominio de potencia con la interfaz Octal [F01, p. 15]. En consecuencia, cuando se emplea un chip o módulo con PSRAM Octal de $1{,}8\ \text{V}$ (`ESP32-S3R16V` o `ESP32-S3-WROOM-1-N16R16VA`, donde `VDD_SPI` está fijado a $1{,}8\ \text{V}$ por *eFuse*), los niveles lógicos de `GPIO47` y `GPIO48` operan a **$1{,}8\ \text{V}$ en lugar de $3{,}3\ \text{V}$** [F07, p. 17; F09, Tabla 3-1 Nota c, p. 12]. Conectarles una señal externa de $3{,}3\ \text{V}$ viola la tensión máxima de entrada $V_{DD} + 0{,}3\ \text{V} = 2{,}1\ \text{V}$ de ese dominio.
3. **Compromiso entre temperatura ambiente máxima y capacidad PSRAM con ECC:** mientras que las variantes sin PSRAM o con PSRAM Quad de alta temperatura (`ESP32-S3`, `ESP32-S3RH2`, `WROOM-1-H4`) operan de $-40\ \text{°C}$ a $+105\ \text{°C}$ y las variantes `N` estándar operan de $-40\ \text{°C}$ a $+85\ \text{°C}$, todas las variantes con PSRAM Octal (`ESP32-S3R8` y `ESP32-S3R16V`) están limitadas por defecto a **$-40\ \text{°C} \sim +65\ \text{°C}$** debido a la tasa de refresco y retención de celdas DRAM dinámicas a alta temperatura [F07, Tabla 1-1, p. 13; F09, Tabla 1-1, p. 3]. Para recintos industriales expuestos a radiación solar donde la temperatura interna supera $65\ \text{°C}$, **F07** (Tabla 1-1, Nota 3, p. 13) documenta que habilitar la función **ECC (*Error Correction Code*) de la PSRAM** eleva la temperatura ambiente máxima admisible de $65\ \text{°C}$ a **$85\ \text{°C}$**, reduciendo en $1/16$ la capacidad útil disponible.
4. **Caudal bruto y límites de reloj:** por defecto, tanto la Flash como la PSRAM calificadas operan hasta $F_C = 80\ \text{MHz}$ [F07, Tabla 1-1 Nota 2, Tablas 5-11 y 5-12, pp. 13, 68–69], aunque el controlador `SPI0`/`SPI1` soporta hasta $120\ \text{MHz}$ en modos SDR/DDR de 8 líneas bajo validación específica con el fabricante [F07, Sección 4.2.1.5, p. 53].

Formalizando la capacidad útil bajo ECC y la tasa bruta de transferencia en fase de datos del bus síncrono:

$$
C_{\text{PSRAM,útil}} = \left(1 - \frac{1}{16}\right) C_{\text{PSRAM,nom}} = \frac{15}{16}\,C_{\text{PSRAM,nom}}, \qquad B_{\text{bruto}} = \frac{W_{\text{bus}} \cdot k_{\text{rate}} \cdot f_{\text{SPI}}}{8}
\tag{2.1}
$$

donde:

- $C_{\text{PSRAM,nom}}$ es la capacidad nominal de la PSRAM Octal ($8\ \text{MB}$ o $16\ \text{MB}$), en MB;
- $C_{\text{PSRAM,útil}}$ es la capacidad neta direccionable tras reservar $1/16$ para paridad ECC ($7{,}5\ \text{MB}$ o $15{,}0\ \text{MB}$), en MB;
- $B_{\text{bruto}}$ es el ancho de banda pico teórico en fase de datos (sin descontar ciclos de comando, dirección ni estados de espera *dummy*), en MB/s;
- $W_{\text{bus}} \in \{1, 2, 4, 8\}$ es el número de líneas paralelas de datos activas;
- $k_{\text{rate}}$ vale $1$ en tasa simple (*Single Data Rate*, SDR) y $2$ en tasa doble (*Double Data Rate*, DDR, soportada en modo de 8 líneas según F07, p. 53);
- $f_{\text{SPI}}$ es la frecuencia de reloj en `SPICLK`, en MHz.

### 2.2.2 Oscilador principal de cristal de $40\ \text{MHz}$ y sintonía de frecuencia portadora

A diferencia de microcontroladores capaces de arrancar y operar únicamente con osciladores RC internos, **el ESP32-S3 es incapaz de operar sin un reloj de cristal principal externo** [F07, Sección 4.1.3.3, Nota en p. 42], y el firmware oficial soporta **exclusivamente un cristal fundamental de $40\ \text{MHz}$** conectado entre `XTAL_P` (pin 54) y `XTAL_N` (pin 53), con una exactitud inicial dentro de **$\pm 10\ \text{ppm}$** y una amplitud de oscilación recomendada **mayor que $500\ \text{mV}$** [F01, Sección 1.3.5, pp. 10–11; F09, Fig. 8-1, p. 39]. Asimismo, el bloque interno *Clock Glitch Detection* vigila permanentemente `XTAL_CLK` y bloquea la señal si detecta pulsos espurios con anchura inferior a $3\ \text{ns}$ [F07, Sección 4.1.4.8, p. 50].

En la topología Pierce integrada del ESP32-S3, dos condensadores cerámicos externos $C_1$ (entre `XTAL_N`/`XIN` y `GND`) y $C_4$ (entre el extremo `XOUT` del cristal y `GND`), junto con un componente serie de filtrado armónico en la rama `XTAL_P` (valor inicial sugerido: un inductor de **$24\ \text{nH}$**, rotulado como `R4` en F09 Fig. 8-1, p. 39, ajustado tras ensayo de emisiones RF), fijan la capacitancia de carga efectiva vista entre los terminales del cristal [F01, Sección 1.3.5, Fig. 5, pp. 10–11]:

$$
C_L = \frac{C_1 \cdot C_4}{C_1 + C_4} + C_{\text{stray}}
\tag{2.2}
$$

donde:

- $C_L$ es la capacitancia de carga nominal especificada en la hoja técnica del fabricante del cristal de $40\ \text{MHz}$, en pF;
- $C_1$ y $C_4$ son las capacitancias externas discretas conectadas desde cada terminal del cristal hacia el plano `GND`, en pF;
- $C_{\text{stray}}$ es la capacitancia parásita equivalente combinada entre los pads internos del SoC (`XTAL_P`/`XTAL_N`), las almohadillas del encapsulado SMD del cristal y el trazado en la PCB, en pF.

Adoptando valores externos simétricos $C_1 = C_4 = C_{\text{ext}}$ (práctica estándar recomendada por F01, p. 11, salvo ajuste fino asimétrico), el valor comercial inicial se despeja directamente de la Ec. (2.2):

$$
C_{\text{ext}} = 2\,\left(C_L - C_{\text{stray}}\right)
\tag{2.3}
$$

Para comprender cuantitativamente el protocolo de calibración de radiofrecuencia de **F01** (p. 11), considérese el modelo electromecánico de Butterworth-Van Dyke de un resonador de cuarzo operando en resonancia paralela cerca de su frecuencia nominal $f_0 = 40\ \text{MHz}$, caracterizado por su capacitancia dinámica (mocional) $C_m$ (del orden de unidades de femtofaradios) y su capacitancia estática de electrodos $C_0$ (típicamente $1{,}5$ a $3{,}0\ \text{pF}$). Si la capacitancia de carga real en placa $C_{L,\text{real}}$ difiere de la nominal $C_L$ en $\Delta C_L = C_{L,\text{real}} - C_L$, la desviación fraccionaria de frecuencia $\Delta f / f_0$ viene dada por la relación clásica de tiraje (*pullability*):

$$
\frac{\Delta f}{f_0} \approx \frac{C_m}{2}\left(\frac{1}{C_0 + C_{L,\text{real}}} - \frac{1}{C_0 + C_L}\right) \approx -\frac{C_m \cdot \Delta C_L}{2\,\left(C_0 + C_L\right)^2}
\tag{2.4}
$$

donde:

- $\Delta f = f_{\text{real}} - f_0$ es el desplazamiento de frecuencia del oscilador de referencia, en Hz;
- $f_0 = 40 \times 10^6\ \text{Hz}$ es la frecuencia nominal del cristal principal;
- $C_m$ es la capacitancia mocional de la rama serie del cristal, expresada en la misma unidad que $C_0$ y $C_L$;
- $C_0$ es la capacitancia paralela entre electrodos del encapsulado del cristal, en pF;
- $C_{L,\text{real}}$ es la capacitancia de carga realmente presente en la PCB según la Ec. (2.2), en pF.

Dado que el sintetizador de radiofrecuencia de $2{,}4\ \text{GHz}$ multiplica coherentemente `XTAL_CLK` mediante el lazo enganchado en fase (`PLL`), el error relativo $\Delta f / f_0$ se transfiere de forma íntegra a la portadora radiada $f_{\text{RF}} \in [2412,\ 2484]\ \text{MHz}$ [F07, Tabla 6-1, p. 70]:

$$
\Delta f_{\text{RF}} = f_{\text{RF}} \cdot \frac{\Delta f}{f_0}
\tag{2.5}
$$

donde $\Delta f_{\text{RF}}$ es el desplazamiento absoluto de la frecuencia central de transmisión RF, en Hz. A $f_{\text{RF}} = 2440\ \text{MHz}$, la exigencia de mantener el error dentro de $\pm 10\ \text{ppm}$ [F01, p. 11] equivale a acotar $|\Delta f_{\text{RF}}| \le 24{,}4\ \text{kHz}$. El signo negativo de la Ec. (2.4) justifica rigurosamente las dos reglas empíricas de ajuste en analizador de espectro dictadas por **F01** (p. 11):
- Si la portadora medida presenta **desplazamiento positivo** ($\Delta f_{\text{RF}} > 0$), entonces $C_{L,\text{real}} < C_L$ y **deben incrementarse** $C_1$ y $C_4$.
- Si el desplazamiento es **negativo** ($\Delta f_{\text{RF}} < 0$), entonces $C_{L,\text{real}} > C_L$ y **deben reducirse** $C_1$ y $C_4$.

### 2.2.3 Árbol de relojes del sistema, cristal RTC de $32{,}768\ \text{kHz}$ y perro guardián `XTWDT`

El árbol interno de relojes del ESP32-S3 se divide en dominios de alta velocidad y dominios de baja potencia [F07, Sección 4.1.3.3, pp. 41–42; F08, Sección 7.2, pp. 529–533]:

1. **Reloj maestro `CPU_CLK` y bus `APB_CLK`:** tras el reinicio, `SYSTEM_SOC_CLK_SEL = 0` y `SYSTEM_PRE_DIV_CNT = 1` en `SYSTEM_SYSCLK_CONF_REG` (`0x600C_0060`), fijando por defecto `CPU_CLK` = $\text{XTAL\_CLK} / 2 = 20\ \text{MHz}$ [F08, Tabla 7.2-2, p. 530; Reg. 17.20, p. 840]. En ejecución activa, el firmware conmuta `SYSTEM_SOC_CLK_SEL = 1` (`PLL_CLK` de $320$ o $480\ \text{MHz}$) para obtener $80$, $160$ o $240\ \text{MHz}$ en la CPU, fijando automáticamente `APB_CLK` en **$80\ \text{MHz}$** y `CRYPTO_PWM_CLK` en **$160\ \text{MHz}$** [F08, Tablas 7.2-4 y 7.2-5, p. 533]. **Restricción crítica:** los subsistemas Wi-Fi y Bluetooth LE solo pueden operar cuando `CPU_CLK` toma como fuente `PLL_CLK` [F08, Sección 7.2.4.3, p. 533], y el dispositivo `USB Serial/JTAG` exige tanto los $48\ \text{MHz}$ del PLL como un `APB_CLK` $\ge 40\ \text{MHz}$ para operación conforme a USB 2.0 [F08, Sección 33.4.2, p. 1253].
2. **Reloj lento `RTC_SLOW_CLK` y cristal externo de $32{,}768\ \text{kHz}$:** el contador de tiempo real, la PMU y el *watchdog* `RWDT` durante sueño profundo se alimentan de `RTC_SLOW_CLK` (seleccionado mediante `RTC_CNTL_ANA_CLK_RTC_SEL[31:30]` en `0x6000_8074`; F08, Reg. 10.25, p. 608), admitiendo tres fuentes [F07, p. 42; F08, p. 530]:
   - `RC_SLOW_CLK` (`0`, por defecto): oscilador RC interno lento de $\approx 136\ \text{kHz}$, económico pero sujeto a dispersión de proceso y deriva térmica.
   - `XTAL32K_CLK` (`1`): cristal externo opcional de $32{,}768\ \text{kHz}$ conectado entre `XTAL_32K_P` (`GPIO15`, pin 21) y `XTAL_32K_N` (`GPIO16`, pin 22). **F01** (Sección 1.3.5, p. 11) y **F09** (Fig. 9-1, p. 41) exigen una resistencia serie equivalente **$\text{ESR} \le 70\ \text{k}\Omega$**, capacitores en ambos extremos acordes a la hoja técnica del cristal ($12\ \text{pF}$ como referencia en F09, Fig. 9-1) y, solo si fuese necesario en casos especiales, una resistencia paralela de polarización $5\ \text{M}\Omega < R \le 10\ \text{M}\Omega$ (normalmente no poblada). Su alta estabilidad (típicamente $\pm 20\ \text{ppm}$) reduce las ventanas de guarda en protocolos sincronizados por tiempo y disminuye el consumo medio. Si no se utiliza, `GPIO15` y `GPIO16` quedan disponibles como GPIOs ordinarios.
   - `RC_FAST_DIV_CLK` (`2`): derivado de dividir por $256$ el oscilador interno `RC_FAST_CLK` ($\approx 17{,}5\ \text{MHz} / 256 \approx 68{,}36\ \text{kHz}$).

En despliegues agrícolas e industriales a la intemperie, los cristales de diapasón de $32{,}768\ \text{kHz}$ (que operan con niveles de excitación de sub-microvatios y alta impedancia) son vulnerables a detener su oscilación si se condensa humedad sobre los pines `GPIO15`/`GPIO16` o tras un impacto mecánico. Para evitar que el nodo quede permanentemente dormido en *Deep-sleep*, el ESP32-S3 incorpora el temporizador de vigilancia **`XTWDT` (*XTAL32K Watchdog Timer*)** [F08, Cap. 14, pp. 680–682]. Cuando `XTWDT` detecta ausencia de flancos positivos en `XTAL32K_CLK` hasta superar `RTC_CNTL_XTAL32K_WDT_TIMEOUT`, dispara la interrupción `RTC_XTAL32K_DEAD_INT` (despertando a la CPU si estaba en *Light-sleep* o *Deep-sleep*) y, si `RTC_CNTL_XTAL32K_AUTO_BACKUP = 1`, conmuta sin intervención de software `RTC_SLOW_CLK` hacia un reloj sintetizado de respaldo `BACKUP32K_CLK` derivado de `RC_SLOW_CLK` mediante ocho componentes enteros $x_0, x_1, \dots, x_7$ almacenados en `RTC_CNTL_RTC_XTAL32K_CLK_FACTOR_REG` (`0x6000_80F4`) [F08, Sección 14.3.2, pp. 681–682]:

$$
\Delta t_{\text{RTC}} = t_{\text{sleep}} \cdot \left|\epsilon_{\text{clk}}\right|, \qquad \frac{f_{\text{back\_clk}}}{4} = \frac{f_{\text{rc\_slow\_clk}}}{S}, \qquad S = \sum_{k=0}^{7} x_k
\tag{2.6}
$$

donde:

- $\Delta t_{\text{RTC}}$ es el error temporal acumulado al cabo de un intervalo de sueño $t_{\text{sleep}}$ (en s) bajo una tolerancia fraccionaria de reloj $\epsilon_{\text{clk}}$ (adimensional);
- $f_{\text{rc\_slow\_clk}}$ es la frecuencia real calibrada del oscilador `RC_SLOW_CLK` de esa unidad física, en Hz;
- $f_{\text{back\_clk}}$ es la frecuencia efectiva obtenida para `BACKUP32K_CLK` (objetivo $32\,768\ \text{Hz}$), en Hz;
- $x_0, \dots, x_7$ representan la duración en ciclos de `RC_SLOW_CLK` de los ocho semiperiodos (alto y bajo) de cuatro ciclos consecutivos de `BACKUP32K_CLK`, elegidos entre $M$ y $M + 1$ con $N = \lfloor f_{\text{rc\_slow\_clk}} / 32\,768 \rfloor$ y $M = \lfloor N / 2 \rfloor$.

### 2.2.4 Filtrado armónico y amortiguamiento serie en buses `UART`, `SPI` y `SDIO`

Toda transición digital rápida de amplitud $V_{DD}$ y tiempo de subida $t_r$ genera un espectro de armónicos cuya envolvente decae a $20\ \text{dB/década}$ por encima de $1/(\pi T_{\text{pulso}})$ y a $40\ \text{dB/década}$ por encima de $1/(\pi t_r)$. En una placa compacta con receptor Wi-Fi/BLE cuya sensibilidad llega a $-98{,}4\ \text{dBm}$ en `802.11b` a $1\ \text{Mbps}$ [F07, Tabla 6-4, p. 71], los armónicos de relojes y líneas TX no filtradas se acoplan por radiación o sustrato hacia `LNA_IN` y degradan la sensibilidad de recepción [F01, Sección 1.4.11, p. 34].

Modelando el excitador CMOS del pad del ESP32-S3 mediante su impedancia de salida $R_{\text{drv}}$, una resistencia serie discreta $R_s$ colocada **inmediatamente junto al pin transmisor** y la capacitancia total de carga de la pista y del receptor $C_{\text{load}}$, la constante de tiempo de primer orden, el tiempo de subida del $10\ \%$ al $90\ \%$ y la frecuencia de corte a $-3\ \text{dB}$ son:

$$
\tau_{\text{edge}} = \left(R_{\text{drv}} + R_s\right) C_{\text{load}}, \qquad t_{r,10-90\%} = \ln(9)\,\tau_{\text{edge}} \approx 2{,}197\,\tau_{\text{edge}}, \qquad f_{-3\text{dB}} = \frac{1}{2\pi\,\tau_{\text{edge}}}
\tag{2.7}
$$

donde:

- $\tau_{\text{edge}}$ es la constante de tiempo eléctrica de la línea amortiguada, en s;
- $R_{\text{drv}}$ es la resistencia equivalente de salida del *driver* interno del pad CMOS (del orden de $15$ a $40\ \Omega$ según el campo `FUN_DRV`; F07, Tabla 5-4, p. 65), en $\Omega$;
- $R_s$ es la resistencia serie externa soldada junto al pin de salida, en $\Omega$;
- $C_{\text{load}}$ es la capacitancia combinada de pista y pin receptor, en F;
- $f_{-3\text{dB}}$ es la frecuencia de polo de primer orden a partir de la cual se atenúan los armónicos de alta frecuencia, en Hz.

La Ec. (2.7) unifica cuantitativamente las recomendaciones de esquemático de **F01** y **F09** para todas las interfaces síncronas y asíncronas:

- **`UART0` (`U0TXD` en `GPIO43`, pin 49; `U0RXD` en `GPIO44`, pin 50):** **F01** (Sección 1.3.7, p. 14) y el esquemático interno del `WROOM-1` (**F09**, Fig. 8-1, p. 39, resistencia integrada de `499` en `U0TXD`) prescriben insertar **$R_s = 499\ \Omega$** en serie sobre `U0TXD` junto al chip (y alejada del cristal; F01, p. 28), recomendando además usar `UART1` o `UART2` con resistencia serie en su línea `TX` para comunicaciones de aplicación. Con $R_s = 499\ \Omega$, $R_{\text{drv}} \approx 25\ \Omega$ y $C_{\text{load}} = 15\ \text{pF}$, resulta $t_{r,10-90\%} = 17{,}3\ \text{ns}$ y $f_{-3\text{dB}} = 20{,}25\ \text{MHz}$: aporta más de $41\ \text{dB}$ de rechazo adicional en $2{,}4\ \text{GHz}$ sin distorsionar velocidades de descarga de $115\,200\ \text{Bd}$ ni $921\,600\ \text{Bd}$ ($T_{\text{bit}} = 1085\ \text{ns} \gg 17{,}3\ \text{ns}$). *Advertencia para placas con módulo:* dado que `ESP32-S3-WROOM-1`/`1U` **ya incorpora internamente** la resistencia de $499\ \Omega$ en serie con el pad `TXD0` [F09, Fig. 8-1, p. 39], no debe duplicarse otra resistencia de alto valor en la placa base si se exige operar a varios megabaudios sobre cables capacitivos.
- **Memoria externa `SPI0`/`SPI1` y periféricos `GP-SPI`:** en memorias *off-package* deben reservarse huellas de resistencias de $0\ \Omega$ en serie junto al ESP32-S3 en todas las líneas SPI (sustituibles por $10$–$33\ \Omega$ durante pruebas de integridad y EMC), mientras que en chips con memoria *in-package* exclusivamente no se pueblan ni trazan exteriormente [F01, pp. 4, 10, 28]. En buses periféricos `SPI` externos, **F01** (Sección 1.3.8, p. 14) indica prever huella de resistencia serie (o perla de ferrita) y condensador a `GND` sobre `SPI_CLK` —y, si el espacio lo permite, en las demás líneas— pegados al chip o módulo.
- **Interfaz `SDIO` Host:** el único controlador `SD/MMC Host` (hasta $80\ \text{MHz}$, 1/4/8 bits; no opera como esclavo) requiere resistencias de *pull-up* externas, resistencias serie reservadas por línea, impedancia simple de $50\ \Omega \pm 10\ \%$, longitud total $\le 2000\ \text{mil}$ ($50{,}8\ \text{mm}$) e igualación de longitudes dentro de $\pm 50\ \text{mil}$ ($1{,}27\ \text{mm}$) respecto de `SDIO_CLK` sin cambios de capa [F01, Secciones 1.3.12 y 1.4.9, pp. 18, 32].

En el plano lógico, los tres controladores `UART0`, `UART1` y `UART2` comparten una memoria RAM física de $1024 \times 8\ \text{bits}$ dividida en 8 bloques fijos de $128\ \text{B}$ [F08, Sección 26.4.2, p. 927], advirtiéndose que ampliar `UART_TX_SIZE` de `UART0` a 2 bloques invade el espacio por defecto de `UART1 Tx_FIFO` e inutiliza la transmisión de `UART1`. El generador de velocidad en baudios divide el reloj fuente seleccionado en `UART_SCLK_SEL` (`APB_CLK` a $80\ \text{MHz}$, `XTAL_CLK` a $40\ \text{MHz}$ o `RC_FAST_CLK` a $\approx 17{,}5\ \text{MHz}$) con resolución de $1/16$ mediante el registro `UART_CLKDIV_REG` (`0x0014` respecto de la base del controlador; F08, Sección 26.4.3.1, p. 928, y Reg. 26.7, p. 955):

$$
D_{\text{UART}} = \text{UART\_CLKDIV} + \frac{\text{UART\_CLKDIV\_FRAG}}{16}, \qquad B_{\text{real}} = \frac{f_{\text{sclk}}}{D_{\text{UART}}}
\tag{2.8}
$$

$$
\epsilon_B = \frac{B_{\text{real}} - B_{\text{obj}}}{B_{\text{obj}}}
\tag{2.9}
$$

donde:

- $\text{UART\_CLKDIV} \in [1,\ 4095]$ es la parte entera de 12 bits (`bits [11:0]` de `UART_CLKDIV_REG`, valor de reset `0x2B6` $= 694$);
- $\text{UART\_CLKDIV\_FRAG} \in [0,\ 15]$ es el numerador fraccionario de 4 bits (`bits [23:20]` de `UART_CLKDIV_REG`), que intercala $\text{UART\_CLKDIV\_FRAG}$ pulsos de anchura $(\text{UART\_CLKDIV} + 1)$ y $(16 - \text{UART\_CLKDIV\_FRAG})$ pulsos de anchura $\text{UART\_CLKDIV}$ cada 16 pulsos de salida;
- $f_{\text{sclk}}$ es la frecuencia del reloj fuente del núcleo UART, en Hz;
- $B_{\text{obj}}$ y $B_{\text{real}}$ son las tasas de símbolo objetivo y efectiva (máximo $5\ \text{Mbaud}$ con $f_{\text{sclk}} = 80\ \text{MHz}$), en Bd;
- $\epsilon_B$ es el error relativo de velocidad de transmisión (en tramas asíncronas estándar `8N1` de 10 bits debe mantenerse holgadamente dentro de $|\epsilon_B| < 1{,}5\ \%$ sumando ambos extremos).

### 2.2.5 Interfaces nativas `USB Serial/JTAG` y `USB 2.0 OTG` sobre `GPIO19` y `GPIO20`

El ESP32-S3 integra **dos periféricos USB 2.0 Full-Speed ($12\ \text{Mbps}$) independientes** pero **un único transceptor físico analógico interno (PHY)** conectado a `GPIO19` (`USB_D-`, pin 25) y `GPIO20` (`USB_D+`, pin 26) [F07, Secciones 4.2.1.7–4.2.1.8, pp. 55–56; F08, Sección 33.3.1, pp. 1244–1246]:

1. **`USB Serial/JTAG Controller` (`0x6003_8000`):** dispositivo compuesto de función fija en silicio (CDC-ACM para puerto serie virtual con paquetes de hasta $64\ \text{B}$ + interfaz JTAG IEEE 1149.1 comprimida en *nibbles* con reloj `TCK` hasta $\text{APB\_CLK}/2 = 40\ \text{MHz}$). **Por defecto (`EFUSE_USB_PHY_SEL = 0`), este controlador está conectado al PHY interno** y permite descargar firmware a Flash, leer registros de consola y depurar ambos núcleos LX7 con puntos de ruptura hardware usando únicamente los dos hilos `D-`/`D+`, liberando los cuatro pines JTAG tradicionales (`MTDI`/`GPIO41`, `MTCK`/`GPIO39`, `MTMS`/`GPIO42` y `MTDO`/`GPIO40`) [F08, Secciones 33.1–33.4.1, pp. 1243–1252].
2. **`USB 2.0 OTG` (`0x6008_0000`):** controlador programable completo con soporte *Host* (8 canales) y *Device* (`EP0` bidireccional más 6 *endpoints* configurables, máximo 5 `IN` concurrentes y soporte DFU en ROM) [F07, pp. 55–56; F08, Cap. 32 y p. 1252]. Para usar `USB OTG` sobre el PHY interno desde el arranque debe quemarse `EFUSE_USB_PHY_SEL = 1` o conmutarse en tiempo de ejecución mediante `RTC_CNTL_SW_HW_USB_PHY_SEL = 1` y `RTC_CNTL_SW_USB_PHY_SEL = 1` [F08, Tabla 33.4-1, p. 1252].

En el diseño eléctrico de `GPIO19` y `GPIO20`, **F01** (Secciones 1.3.13 y 1.4.8, pp. 18–19, 30) y **F08** (Reg. 33.3 `USB_SERIAL_JTAG_CONF0_REG`, p. 1257) imponen cuatro condiciones críticas:

- **Red RC serie y par diferencial de $90\ \Omega$:** reservar resistencias serie junto al chip con valor inicial de **$22\ \Omega$ o $33\ \Omega$** y huellas de condensadores a `GND` inicialmente **no pobladas (`NC`)** [F01, Fig. 10, p. 19], trazando `D-` y `D+` como par diferencial paralelo de igual longitud con impedancia diferencial **$Z_{\text{diff}} = 90\ \Omega \pm 10\ \%$** sobre plano continuo de referencia `GND` [F01, p. 30].
- **Comportamiento del *pull-up* en `USB_D+` (`GPIO20`):** al salir de reinicio, `USB_SERIAL_JTAG_CONF0_REG` (`0x6003_8018`) inicializa `USB_PAD_ENABLE = 1` (`bit 14`), `DP_PULLUP = 1` (`bit 9`) y `PULLUP_VALUE = 0` (`bit 13`, que selecciona una resistencia interna de **$2{,}2\ \text{k}\Omega$**, conmutable a **$1{,}1\ \text{k}\Omega$** escribiendo `1`) [F08, Reg. 33.3, p. 1257]. **F01** (p. 19) advierte que durante el encendido `USB_D+` fluctúa entre alto y bajo, y que el nivel alto interno es relativamente fuerte: si una aplicación que reutiliza `GPIO20` necesita forzar nivel bajo al arrancar requeriría un *pull-down* muy bajo (creando un divisor indeseado mientras `DP_PULLUP = 1`), mientras que si necesita garantizar un estado inicial alto limpio sin fluctuaciones se recomienda añadir una resistencia de *pull-up* externa.
- **Secuencia automática de reinicio y descarga por `RTS`/`DTR` sin transistores externos:** a diferencia de `UART0` (donde las placas de desarrollo emplean dos transistores NPN cruzados desde `DTR`/`RTS` de un puente USB-UART externo hacia `CHIP_PU` y `GPIO0`), el controlador `USB Serial/JTAG` decodifica internamente la petición `SET_CONTROL_LINE_STATE` de CDC-ACM [F08, Tabla 33.3-2, p. 1248]: `RTS = 0, DTR = 1` activa la bandera interna de modo descarga; `RTS = 1, DTR = 0` reinicia el SoC (sin reiniciar el propio bloque USB cuando usa `SRST`); y `RTS = 0, DTR = 0` limpia la bandera para arrancar desde Flash. **Advertencia operativa (F01, Sección 1.5, p. 36):** esta autodescarga por USB **deja de funcionar** si el firmware en ejecución deshabilita el PHY USB, reconfigura el periférico como `USB Host` / dispositivo `USB OTG` estándar o reasigna `GPIO19`/`GPIO20` a otras funciones (`UART`, `LEDC`, GPIO). Por ello, un diseño industrial debe conservar siempre acceso de prueba o control sobre `GPIO0` y `CHIP_PU`, y **F01** (p. 36) recomienda preservar también la interfaz `UART0` porque el firmware oficial de certificación y prueba de RF (*RF test firmware*) solo soporta `UART0`.
- **Efecto colateral de *USB-OTG Download Boot* sobre 6 GPIOs:** cuando el chip entra en modo descarga y `USB-OTG Download Boot` no está deshabilitado, la ROM inicializa los pads asociados a un PHY externo forzando **`MTDO` (`GPIO40`) como salida en ALTO** y **`MTCK` (`GPIO39`) junto con `GPIO38` como salidas en BAJO** (mientras `MTMS`/`GPIO42`, `MTDI`/`GPIO41` y `GPIO21` quedan como entradas) [F01, Tabla 12, p. 19; F08, Tabla 33.4-2, p. 1253]. Si `GPIO38`, `GPIO39` o `GPIO40` gobiernan periféricos en la placa, debe quemarse **`EFUSE_DIS_USB_OTG_DOWNLOAD_MODE = 1`** cuando no se requiera descarga por `USB-OTG`.

---

## 2.3 Implementación práctica paso a paso

### 2.3.1 Reglas de diseño de esquemático y trazado local para memoria, relojes y programación

1. **Subsistema Flash y PSRAM (diseño discreto QFN56 frente a módulo `WROOM-1`/`1U`):**
   - En diseño con módulo `ESP32-S3-WROOM-1`/`1U`, elegir la variante según memoria y techo térmico: `N8` o `N8R2` para ambientes de hasta $+85\ \text{°C}$ (o `H4` hasta $+105\ \text{°C}$), y `N8R8`/`N16R8` solo si la temperatura ambiente bajo carcasa no supera $+65\ \text{°C}$ o si se habilita obligatoriamente **PSRAM ECC** en `menuconfig` para operar hasta $+85\ \text{°C}$ [F07, p. 13; F09, p. 3]. Dejar los pines 28, 29 y 30 del módulo (`IO35`, `IO36`, `IO37`) **totalmente desconectados (`NC`)** en variantes `R8` y `R16VA`.
   - En diseño discreto con memoria *off-package*, emplear modelos validados por Espressif compatibles con la tensión de `VDD_SPI` ($3{,}3\ \text{V}$ o $1{,}8\ \text{V}$), insertar resistencias serie de $0\ \Omega$ pegadas a los pines 28 y 30–35 (más 38–42 en Octal), enrutar preferiblemente en capa interna (capa 3) con guarda de masa e igualación de longitud en Octal SPI, y añadir condensadores de desacoplo ($0{,}1\ \mu\text{F} + 1\ \mu\text{F}$) tanto junto al pin 29 (`VDD_SPI`) como junto al pin $V_{CC}$ de la memoria si esta se ubica alejada del SoC [F01, Secciones 1.3.4 y 1.4.5, pp. 7, 10, 28].

2. **Oscilador principal de $40\ \text{MHz}$ (diseño discreto QFN56; ya integrado en `WROOM-1`/`1U`):**
   - Seleccionar un cristal SMD de $40{,}000\ \text{MHz}$ de 4 terminales (2 de cristal + 2 de carcasa conectados a `GND` mediante vías directas), tolerancia inicial $\le \pm 10\ \text{ppm}$ y estabilidad térmica $\le \pm 10\ \text{ppm}$ en todo el rango operativo.
   - Intercalar en la pista `XTAL_P` (junto al pin 54 del SoC) una huella `0201`/`0402` poblada inicialmente con un inductor de $24\ \text{nH}$ [F01, p. 10, 24].
   - Calcular $C_1 = C_4$ con la Ec. (2.3) estimando $C_{\text{stray}} \approx 2{,}0$ a $3{,}0\ \text{pF}$, ubicarlos en los extremos de la pista junto al cristal (sin conectar $C_4$ antes del inductor serie, asegurando que sus pads de `GND` queden pegados a los pads `GND` del cristal), mantener una separación $\ge 2{,}0\ \text{mm}$ entre el cristal y los pines del chip, **prohibir vías** en las pistas `XTAL_P`/`XTAL_N`, prohibir pistas digitales o inductores magnéticos cercanos/inferiores y rodear el conjunto con costura densa de vías de masa [F01, Sección 1.4.3, p. 24].

3. **Cristal RTC opcional de $32{,}768\ \text{kHz}$ (aplicable tanto a QFN56 como a placa base de `WROOM-1`/`1U`):**
   - Seleccionar cristal con $\text{ESR} \le 70\ \text{k}\Omega$ y baja capacitancia de carga ($C_L = 6$ a $12{,}5\ \text{pF}$). Conectar tan cerca como sea posible de `GPIO15` (`XTAL_32K_P`) y `GPIO16` (`XTAL_32K_N`) con sus dos capacitores a `GND`. Si en futuras revisiones pudiera omitirse el cristal y reutilizar `IO15`/`IO16`, prever resistencias serie de $0\ \Omega$ de aislamiento como ilustra `R4`/`R6` y `R3`/`R5 (NC)` en **F09** (Fig. 9-1, p. 41). Habilitar en firmware el perro guardián `XTWDT` con `BACKUP32K_CLK` calibrado.

4. **Puertos de programación, consola y prueba de RF (`UART0` y `USB`):**
   - **Conector de servicio/producción `UART0`:** exponer en puntos de prueba (*test points*) para agujas *pogo-pin*: `3V3`, `GND`, `EN` (`CHIP_PU`), `IO0` (`GPIO0`), `TXD0` (`GPIO43`) y `RXD0` (`GPIO44`). En diseño QFN56 discreto, colocar $R_s = 499\ \Omega$ en `U0TXD` junto al pin 49 y lejos del cristal [F01, pp. 14, 28]; en diseño con módulo `WROOM-1`, recordar que los $499\ \Omega$ ya están dentro del módulo [F09, p. 39]. En producción, evaluar silenciar los mensajes de arranque en `UART0` mediante `EFUSE_UART_PRINT_CONTROL = 3` (o condicionarlos a `GPIO46` con valor `1` o `2`; F08, Tabla 8.3-1, p. 536) si `UART0` convive con otro equipo, sin deshabilitar el modo descarga hasta finalizar las pruebas de RF.
   - **Puerto nativo `USB` (`GPIO19` `D-`, `GPIO20` `D+`):** colocar junto al conector USB un arreglo de diodos TVS de ultra baja capacitancia ($< 1\ \text{pF}$) para `VBUS`, `D-` y `D+` (Sección 3.2.5, Ec. (3.9)), insertar resistencias serie de $22\ \Omega$ o $33\ \Omega$ junto a `GPIO19`/`GPIO20` con huellas de condensadores a masa sin poblar (`NC`) [F01, p. 19] y enrutar como par diferencial de $90\ \Omega \pm 10\ \%$ sin cruzar divisiones de plano [F01, p. 30]. Quemar `EFUSE_DIS_USB_OTG_DOWNLOAD_MODE = 1` si `GPIO38`, `GPIO39` o `GPIO40` controlan cargas externas.

### 2.3.2 Auditoría de relojes, `UART0` y transceptor USB en firmware (C / ESP-IDF)

El siguiente módulo en C inspecciona directamente los registros hardware verificados en **F08** para confirmar tras el arranque qué fuente impulsa a la CPU y al dominio RTC lento, cuál es la desviación exacta de baudios en `UART0` y cómo está polarizado el transceptor `USB Serial/JTAG` (incluyendo una rutina segura para liberar `GPIO19`/`GPIO20` como GPIOs desactivando el *pull-up* de $2{,}2\ \text{k}\Omega$ cuando el producto final no usa USB).

**Suposiciones explícitas y modos de fallo del fragmento de firmware:**
- Direcciones base verificadas en **F08** (Tabla 4.3-3, pp. 408–409): `UART0` en `0x60000000`, `RTC_CNTL` en `0x60008000`, `USB_SERIAL_JTAG` en `0x60038000` y `SYSTEM` en `0x600C0000`.
- Desplazamientos verificados en **F08**: `UART_CLKDIV_REG` (`0x0014`, p. 955), `RTC_CNTL_RTC_CLK_CONF_REG` (`0x0074`, pp. 607–608), `USB_SERIAL_JTAG_CONF0_REG` (`0x0018`, p. 1257) y `SYSTEM_SYSCLK_CONF_REG` (`0x0060`, p. 840).
- **Advertencia crítica de recuperabilidad:** invocar `s3_usb_pins_release_for_gpio()` desconecta el PHY USB (`USB_PAD_ENABLE = 0`) y apaga `DP_PULLUP`. Conforme a **F01** (Sección 1.5, p. 36), a partir de ese instante **queda inoperativa la autodescarga remota por USB (`RTS`/`DTR`)**; el hardware deberá forzar físicamente `GPIO0 = 0` y pulsar `CHIP_PU` para entrar en *Joint Download Boot* en futuras reprogramaciones por cable.

```c
/* Auditoría de árbol de relojes, divisor UART0 y estado eléctrico USB en ESP32-S3 (Cap. 2).
 * Fuentes: ESP32-S3 TRM v1.8 (F08), Tabla 4.3-3 (pp. 408-409), Tabla 7.2-1 (p. 530),
 *          Reg. 10.25 (pp. 607-608), Reg. 17.20 (p. 840), Reg. 26.7 (p. 955) y Reg. 33.3 (p. 1257).
 */
#include <stdint.h>
#include <stdbool.h>
#include "esp_log.h"
#include "esp_err.h"

#define S3_UART0_BASE_ADDR                 0x60000000UL
#define S3_RTC_CNTL_BASE_ADDR              0x60008000UL
#define S3_USB_SJTAG_BASE_ADDR             0x60038000UL
#define S3_SYSTEM_BASE_ADDR                0x600C0000UL

#define S3_UART0_CLKDIV_REG                (*(volatile const uint32_t *)(S3_UART0_BASE_ADDR    + 0x0014UL))
#define S3_RTC_CLK_CONF_REG                (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE_ADDR + 0x0074UL))
#define S3_USB_SJTAG_CONF0_REG             (*(volatile uint32_t *)      (S3_USB_SJTAG_BASE_ADDR + 0x0018UL))
#define S3_SYSTEM_SYSCLK_CONF_REG          (*(volatile const uint32_t *)(S3_SYSTEM_BASE_ADDR   + 0x0060UL))

/* Bits de USB_SERIAL_JTAG_CONF0_REG verificados en F08, Reg. 33.3 (p. 1257) */
#define S3_USB_CONF0_PHY_SEL_BIT           (1UL << 0)
#define S3_USB_CONF0_PAD_PULL_OVR_BIT      (1UL << 8)
#define S3_USB_CONF0_DP_PULLUP_BIT         (1UL << 9)
#define S3_USB_CONF0_DP_PULLDOWN_BIT       (1UL << 10)
#define S3_USB_CONF0_DM_PULLUP_BIT         (1UL << 11)
#define S3_USB_CONF0_DM_PULLDOWN_BIT       (1UL << 12)
#define S3_USB_CONF0_PULLUP_VAL_1K1_BIT    (1UL << 13) /* 0: 2,2 kOhm; 1: 1,1 kOhm */
#define S3_USB_CONF0_USB_PAD_ENABLE_BIT    (1UL << 14)

typedef struct {
    uint8_t  soc_clk_sel;        /* 0: XTAL_CLK, 1: PLL_CLK, 2: RC_FAST_CLK (Tabla 7.2-1) */
    uint8_t  xtal_freq_mhz;      /* Campo RO SYSTEM_CLK_XTAL_FREQ [18:12] */
    uint8_t  rtc_slow_clk_sel;   /* 0: RC_SLOW, 1: XTAL32K, 2: RC_FAST_DIV (Reg. 10.25) */
    uint16_t uart0_clkdiv_int;   /* Parte entera [11:0] */
    uint8_t  uart0_clkdiv_frag;  /* Parte fraccionaria [23:20] en dieciseisavos */
    bool     usb_pad_enabled;
    bool     usb_dp_pullup_on;
    uint16_t usb_pullup_ohm;     /* 2200 o 1100 Ohm */
} s3_clk_io_audit_t;

static const char *TAG = "CLK_IO_AUDIT";

esp_err_t s3_audit_clocks_and_prog_if(s3_clk_io_audit_t *out, bool require_xtal32k)
{
    if (out == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    const uint32_t sysclk = S3_SYSTEM_SYSCLK_CONF_REG;
    const uint32_t rtcclk = S3_RTC_CLK_CONF_REG;
    const uint32_t u0div  = S3_UART0_CLKDIV_REG;
    const uint32_t usb0   = S3_USB_SJTAG_CONF0_REG;

    out->soc_clk_sel       = (uint8_t)((sysclk >> 10) & 0x03U);
    out->xtal_freq_mhz     = (uint8_t)((sysclk >> 12) & 0x7FU);
    out->rtc_slow_clk_sel  = (uint8_t)((rtcclk >> 30) & 0x03U);
    out->uart0_clkdiv_int  = (uint16_t)(u0div & 0x0FFFU);
    out->uart0_clkdiv_frag = (uint8_t)((u0div >> 20) & 0x0FU);

    out->usb_pad_enabled   = (usb0 & S3_USB_CONF0_USB_PAD_ENABLE_BIT) != 0U;
    out->usb_dp_pullup_on  = (usb0 & S3_USB_CONF0_DP_PULLUP_BIT) != 0U;
    out->usb_pullup_ohm    = ((usb0 & S3_USB_CONF0_PULLUP_VAL_1K1_BIT) != 0U) ? 1100U : 2200U;

    ESP_LOGI(TAG, "SOC_CLK=%u XTAL=%uMHz RTC_SLOW=%u | U0_DIV=%u+%u/16 | USB_PAD=%d DP_PU=%d (%u Ohm)",
             out->soc_clk_sel, out->xtal_freq_mhz, out->rtc_slow_clk_sel,
             out->uart0_clkdiv_int, out->uart0_clkdiv_frag,
             out->usb_pad_enabled, out->usb_dp_pullup_on, out->usb_pullup_ohm);

    if (out->xtal_freq_mhz != 40U) {
        ESP_LOGW(TAG, "XTAL reportado (%u MHz) difiere de los 40 MHz obligatorios (F01 Sec. 1.3.5)",
                 out->xtal_freq_mhz);
    }

    if (require_xtal32k && (out->rtc_slow_clk_sel != 1U)) {
        ESP_LOGE(TAG, "FALLO RTC: se exigia XTAL32K_CLK (1), pero RTC_SLOW_CLK opera en fuente %u",
                 out->rtc_slow_clk_sel);
        return ESP_ERR_INVALID_STATE;
    }

    return ESP_OK;
}

/* Desactiva de forma determinista el pull-up USB en GPIO20 cuando GPIO19/20 se usan como GPIOs */
void s3_usb_pins_release_for_gpio(void)
{
    uint32_t reg = S3_USB_SJTAG_CONF0_REG;
    reg |= S3_USB_CONF0_PAD_PULL_OVR_BIT;
    reg &= ~(S3_USB_CONF0_DP_PULLUP_BIT | S3_USB_CONF0_DP_PULLDOWN_BIT |
             S3_USB_CONF0_DM_PULLUP_BIT | S3_USB_CONF0_DM_PULLDOWN_BIT |
             S3_USB_CONF0_USB_PAD_ENABLE_BIT);
    S3_USB_SJTAG_CONF0_REG = reg;
}
```

### 2.3.3 Herramienta de cálculo de cristales, `BACKUP32K_CLK` y `UART` en Python

El siguiente módulo autónomo en Python 3 (biblioteca estándar, ejecutable con `python3 -I -W error`) implementa las ecuaciones (2.1) a (2.9) para dimensionar capacitores de carga del cristal de $40\ \text{MHz}$, predecir desplazamientos de portadora RF, sintetizar los ocho coeficientes de `BACKUP32K_CLK` y obtener el valor hexadecimal exacto de `UART_CLKDIV_REG`.

```python
"""Cálculo y verificación de memoria, cristales, XTWDT y UART del ESP32-S3 (capítulo 2)."""
import math


def calcular_capacitores_cristal(c_l_pf, c_stray_pf):
    """Ecs. 2.2 y 2.3: devuelve (C_ext simétrico en pF, C_L verificada en pF)."""
    if c_l_pf <= c_stray_pf:
        raise ValueError("C_L nominal debe ser mayor que la capacitancia parásita C_stray.")
    c_ext = 2.0 * (c_l_pf - c_stray_pf)
    c_l_verif = (c_ext * c_ext) / (2.0 * c_ext) + c_stray_pf
    return c_ext, c_l_verif


def offset_frecuencia_cristal_ppm(c_1_pf, c_4_pf, c_stray_pf, c_l_nom_pf, c_0_pf, c_m_ff, f_rf_mhz=2440.0):
    """Ecs. 2.2, 2.4 y 2.5: devuelve (C_L_real_pF, error_ppm, offset_RF_kHz)."""
    c_l_real = (c_1_pf * c_4_pf) / (c_1_pf + c_4_pf) + c_stray_pf
    c_m_pf = c_m_ff * 1e-3
    df_rel = 0.5 * c_m_pf * (1.0 / (c_0_pf + c_l_real) - 1.0 / (c_0_pf + c_l_nom_pf))
    return c_l_real, df_rel * 1e6, (f_rf_mhz * 1e3) * df_rel


def configurar_divisor_backup32k(f_rc_slow_hz, f_back_deseada_hz=32768.0):
    """Ec. 2.6 (F08, Secciones 14.3.2-14.3.3, pp. 681-682): devuelve (S, [x0..x7], f_real_Hz, err_%)."""
    s_total = round(4.0 * f_rc_slow_hz / f_back_deseada_hz)
    n_int = int(f_rc_slow_hz // f_back_deseada_hz)
    m_base = n_int // 2
    num_m1 = s_total - 8 * m_base
    if not (0 <= num_m1 <= 8):
        m_base = s_total // 8
        num_m1 = s_total - 8 * m_base
    x_vec, acc = [], 0
    for _ in range(8):
        acc += num_m1
        if acc >= 8:
            x_vec.append(m_base + 1)
            acc -= 8
        else:
            x_vec.append(m_base)
    f_real = 4.0 * f_rc_slow_hz / sum(x_vec)
    err_pct = 100.0 * (f_real - f_back_deseada_hz) / f_back_deseada_hz
    return s_total, x_vec, f_real, err_pct


def divisor_baud_uart(f_sclk_hz, baud_objetivo):
    """Ecs. 2.8 y 2.9 (F08, p. 928 y Reg. 26.7, p. 955): devuelve parámetros y UART_CLKDIV_REG."""
    pasos_16 = round(16.0 * f_sclk_hz / baud_objetivo)
    clkdiv_int = pasos_16 // 16
    clkdiv_frag = pasos_16 % 16
    if not (1 <= clkdiv_int <= 0xFFF):
        raise ValueError("UART_CLKDIV fuera del rango de 12 bits [1, 4095].")
    baud_real = f_sclk_hz / (clkdiv_int + clkdiv_frag / 16.0)
    err_pct = 100.0 * (baud_real - baud_objetivo) / baud_objetivo
    reg_hex = ((clkdiv_frag & 0xF) << 20) | (clkdiv_int & 0xFFF)
    return clkdiv_int, clkdiv_frag, baud_real, err_pct, reg_hex
```

### 2.3.4 Erratas y discrepancias detectadas en las fuentes primarias

La verificación documental cruzada entre **F01**, **F07**, **F08** y **F09** reveló cuatro inconsistencias técnicas en la documentación oficial de Espressif que deben tenerse presentes al diseñar esquemáticos o controladores de bajo nivel:

1. **Permutación de señales diferenciales `SPICLK_P_DIFF` y `SPICLK_N_DIFF` en tablas de resumen (F07, p. 79 y F09, p. 11 frente a F07, p. 22 y F08, p. 494):**
   - En la Tabla 2-4 (*IO MUX Functions*, p. 22) de **F07** y en la lista maestra de `IO_MUX` del Capítulo 6 de **F08** (p. 494), el pin 36 (`SPICLK_N` / `GPIO48`) corresponde a `SPICLK_N_DIFF` y el pin 37 (`SPICLK_P` / `GPIO47`) corresponde a `SPICLK_P_DIFF`.
   - Sin embargo, en el apéndice *Consolidated Pin Overview* de **F07** (Tabla 7-1, p. 79) y en la Tabla 3-1 de **F09** (p. 11), las etiquetas aparecen invertidas (`SPICLK_N` asociado a `SPICLK_P_DIFF` y `IO47` asociado a `SPICLK_P_DIFF`, pero en F07 p. 79 pin 37 `SPICLK_P` figura como `SPICLK_N_DIFF`). **Criterio verificado:** la polaridad física verdadera es `Pin 37 / SPICLK_P / GPIO47 = SPICLK_P_DIFF` y `Pin 36 / SPICLK_N / GPIO48 = SPICLK_N_DIFF` conforme a F08 (p. 494) y F07 (Tabla 2-4, p. 22).

2. **«Cada byte» frente a «cada *nibble* (4 bits)» en `RTC_CNTL_XTAL32K_CLK_FACTOR_REG` (F08, Sección 14.3.2, p. 681 frente a Registro 10.54, p. 624):**
   - El texto de la Sección 14.3.2 afirma literalmente: «Each byte in this register corresponds to a divisor component ($x_0 \sim x_7$)». Ocho bytes requerirían un registro de $64\ \text{bits}$, pero el Registro 10.54 (`0x00F4`, p. 624) tiene $32\ \text{bits}$ (`[31:0]`), por lo que cada componente $x_k$ ocupa en realidad un campo de **$4\ \text{bits}$ (*nibble*)** ($8 \times 4 = 32\ \text{bits}$).

3. **Número máximo de bits de parada en `UART` (F07, Sección 4.2.1.1, p. 51 frente a F08, Secciones 26.2 y 26.4.4, pp. 924, 930):**
   - **F07** enumera en la lista de características de `UART`: «Stop bits of 1, 1.5, 2, or 3 bits», mientras que el manual de referencia **F08** documenta únicamente «1, 1.5, or 2 bits» configurados mediante `UART_STOP_BIT_NUM` (con retardo adicional de inversión de sentido de 1 ciclo en modo RS-485 mediante `UART_DL0_EN`/`UART_DL1_EN`; p. 932).

4. **Denominación de variedades con PSRAM en nota de consumo de **F07** (Sección 5.6.2, p. 67):**
   - El párrafo introductorio cita textualmente `ESP32-S3FH8` y `ESP32-S3FN4R2` en lugar de las referencias comerciales vigentes en la Tabla 1-1 (`ESP32-S3FN8` y `ESP32-S3FH4R2`).

---

## 2.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 2.2 — Matriz de decisiones de diseño, modos de fallo en producción y mitigaciones para memoria, relojes e interfaces.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Pines de PSRAM Octal en módulos `WROOM-1` | Conectar sensores, I2C o CS SPI a `IO35`, `IO36` o `IO37` en un módulo `WROOM-1-N8R8` o `N16R16VA` porque los pines existen físicamente en la huella | Colisión eléctrica directa con `DQ6`, `DQ7` y `DQS` de la PSRAM interna: pánico de caché (`Cache error` / `IllegalInstruction`) inmediato al inicializar PSRAM | Dejar `IO35`–`IO37` estrictamente sin conexión (`NC`) en toda placa base compatible con variantes `R8` o `R16VA` (F01, p. 10; F09, p. 12) |
| Temperatura ambiente con PSRAM Octal | Desplegar `ESP32-S3R8` / `WROOM-1-N8R8` dentro de una caja estanca al sol ($T_{\text{amb}} = 75\ \text{°C}$) con configuración por defecto | Corrupción silenciosa de bits en PSRAM por superar el techo de $+65\ \text{°C}$ especificado sin ECC | Activar obligatoriamente **PSRAM ECC** en firmware (ampliando el rango hasta $+85\ \text{°C}$ con $15/16$ de capacidad útil) o usar `WROOM-1-N8R2` calificado a $+85\ \text{°C}$ (F07, Tabla 1-1 Nota 3, p. 13) |
| Niveles lógicos en `GPIO47` y `GPIO48` | Conectar una salida digital de $3{,}3\ \text{V}$ a `IO47`/`IO48` en un módulo `WROOM-1-N16R16VA` (`ESP32-S3R16V`) | Sobretensión sobre el dominio de $1{,}8\ \text{V}$ ($V_{\max} = 2{,}1\ \text{V}$), inyección de corriente por diodos ESD hacia `VDD_SPI` e inestabilidad de la memoria | Emplear traslación de nivel a $1{,}8\ \text{V}$ en `IO47`/`IO48` para variantes `V` o reasignar la señal a GPIOs del dominio `VDD3P3_CPU`/`VDD3P3_RTC` (F09, p. 12) |
| Capacitores del cristal de $40\ \text{MHz}$ | Soldar $C_1 = C_4 = C_L$ (p. ej., $12\ \text{pF}$ para un cristal de $C_L = 12\ \text{pF}$ olvidando el factor $2$ y $C_{\text{stray}}$) o trazar UART/SPI bajo el cristal | Desviación de portadora RF $> \pm 25\ \text{ppm}$ ($> 60\ \text{kHz}$ en $2{,}4\ \text{GHz}$) y ruido de fase elevado: fallos de asociación Wi-Fi y degradación de EVM | Calcular $C_{\text{ext}} = 2(C_L - C_{\text{stray}})$, verificar en analizador dentro de $\pm 10\ \text{ppm}$, aislar $\ge 2{,}0\ \text{mm}$ y mantener plano `GND` íntegro bajo el cristal sin pistas ni vías (F01, pp. 10–11, 24, 34) |
| Autodescarga por USB nativo (`GPIO19`/`20`) | Eliminar `UART0`, `GPIO0` y `EN` del conector de fábrica confiando únicamente en el puerto USB, y luego reconfigurar USB OTG o dormir en *Deep-sleep* | El nodo deja de responder a la secuencia `RTS`/`DTR` y no puede actualizarse ni depurarse por cable sin abrir y puentear pines sobre el encapsulado | Exponer siempre *test points* de `IO0`, `EN`, `TXD0` y `RXD0` en PCB; conservar `UART0` para pruebas de certificación RF (F01, Sección 1.5, p. 36) |
| Descarga `USB-OTG` y pines `GPIO38`–`40` | Conectar actuadores activos en alto a `MTDO` (`GPIO40`) o activos en bajo a `MTCK` (`GPIO39`) / `GPIO38` sin quemar *eFuse* de bloqueo | Al entrar en modo descarga, la ROM fuerza `GPIO40 = HIGH` y `GPIO38`/`GPIO39 = LOW` para el PHY externo, accionando indebidamente las cargas | Quemar `EFUSE_DIS_USB_OTG_DOWNLOAD_MODE = 1` cuando el producto no utilice descarga por `USB-OTG` en PHY externo (F01, Tabla 12, p. 19; F08, p. 1253) |

---

## 2.5 Caso de estudio cuantitativo: rediseño de nodo de telemetría e imagen agrícola para invernadero cálido

### Planteamiento del problema

Un equipo de ingeniería desarrolla la revisión B de un nodo autónomo de monitoreo fitosanitario con cámara de baja cadencia y enlace Wi-Fi sincronizado por ranuras horarias (*TDMA*), instalado bajo cubierta plástica de invernadero donde la temperatura interna del aire alrededor de la placa alcanza **$T_{\text{amb,máx}} = 75\ \text{°C}$**. El prototipo inicial presentó cuatro incidencias en validación climática y de pre-certificación RF:

1. **Memoria y temperatura:** requiere al menos $6{,}5\ \text{MB}$ de búfer RAM externo para compresión local de tramas antes de transmitir, por lo que se eligió el SoC `ESP32-S3R8` ($8\ \text{MB}$ de PSRAM Octal a $3{,}3\ \text{V}$), cuya calificación estándar es $-40\ \text{°C}$ a $+65\ \text{°C}$.
2. **Desviación de portadora RF en $2{,}44\ \text{GHz}$:** en el diseño discreto se eligió un cristal de $40\ \text{MHz}$ ($\pm 5\ \text{ppm}$ iniciales) con $C_L = 10{,}0\ \text{pF}$, $C_0 = 2{,}0\ \text{pF}$ y $C_m = 8{,}0\ \text{fF}$. El diseñador soldó por error $C_1 = C_4 = 10\ \text{pF}$ sobre una PCB cuya capacitancia parásita medida por lado es tal que $C_{\text{stray}} = 2{,}5\ \text{pF}$. En cámara semianecoica el analizador midió un desplazamiento positivo excesivo de frecuencia que impide conectar con ciertos puntos de acceso industriales.
3. **Sincronización en sueño profundo y fallo por condensación:** el nodo duerme $t_{\text{sleep}} = 3600\ \text{s}$ ($1\ \text{h}$) entre ventanas de recepción de baliza que toleran una incertidumbre temporal máxima de $\pm 250\ \text{ms}$. En caso de parada del cristal externo de $32{,}768\ \text{kHz}$ ($\pm 20\ \text{ppm}$) por condensación nocturna, el sistema debe conmutar mediante `XTWDT` a `BACKUP32K_CLK` sabiendo que el oscilador interno `RC_SLOW_CLK` de esa unidad fue calibrado en arranque a $f_{\text{rc\_slow\_clk}} = 138\,400\ \text{Hz}$.
4. **Interfaz de diagnóstico local a $921\,600\ \text{Bd}$:** `UART0` debe volcar telemetría cruda en banco a $921\,600\ \text{Bd}$ usando directamente `XTAL_CLK` ($40\ \text{MHz}$) como reloj fuente y manteniendo la resistencia serie $R_s = 499\ \Omega$ en `U0TXD` ($R_{\text{drv}} = 25\ \Omega$, $C_{\text{load}} = 15\ \text{pF}$).

Se pide resolver numéricamente los cuatro subsistemas y verificar que el rediseño cumple todas las cotas de las hojas técnicas.

### Resolución paso a paso

#### Paso 1 — Habilitación térmica de `ESP32-S3R8` a $75\ \text{°C}$ mediante PSRAM ECC

Sin ECC, operar `ESP32-S3R8` a $75\ \text{°C}$ excede en $+10\ \text{°C}$ el máximo de $+65\ \text{°C}$ de la Tabla 1-1 de **F07** (p. 13). Activando **PSRAM ECC** conforme a la Nota 3 de la misma tabla, el límite ambiente recomendado sube a **$+85\ \text{°C}$** (dejando $10\ \text{°C}$ de margen térmico positivo sobre $75\ \text{°C}$). Aplicando la Ec. (2.1):

$$
C_{\text{PSRAM,útil}} = \frac{15}{16} \times 8{,}0\ \text{MB} = \mathbf{7{,}50\ \text{MB}}\ (7680\ \text{KB}), \qquad C_{\text{ECC}} = 512\ \text{KB}
$$

Los $7{,}50\ \text{MB}$ netos superan con $1{,}0\ \text{MB}$ de holgura el requisito de $6{,}5\ \text{MB}$ de la aplicación, con un ancho de banda bruto en Octal SDR a $80\ \text{MHz}$ de $B_{\text{bruto}} = (8 \times 1 \times 80)/8 = \mathbf{80\ \text{MB/s}}$ (el doble que los $40\ \text{MB/s}$ de una PSRAM Quad SPI).

#### Paso 2 — Diagnóstico y corrección de los capacitores del cristal de $40\ \text{MHz}$

Con los $C_1 = C_4 = 10\ \text{pF}$ montados inicialmente y $C_{\text{stray}} = 2{,}5\ \text{pF}$, la Ec. (2.2) arroja:

$$
C_{L,\text{real,inicial}} = \frac{10 \times 10}{10 + 10} + 2{,}5 = 5{,}0 + 2{,}5 = \mathbf{7{,}50\ \text{pF}} < 10{,}0\ \text{pF}
$$

Evaluando las ecuaciones exactas (2.4) y (2.5) con $C_0 = 2{,}0\ \text{pF}$, $C_m = 0{,}008\ \text{pF}$ y $f_{\text{RF}} = 2440\ \text{MHz}$:

$$
\frac{\Delta f}{f_0} = \frac{0{,}008}{2}\left(\frac{1}{2{,}0 + 7{,}5} - \frac{1}{2{,}0 + 10{,}0}\right) = 0{,}004 \times \left(0{,}105263 - 0{,}083333\right) = \mathbf{+87{,}72\ \text{ppm}}
$$

$$
\Delta f_{\text{RF}} = 2440 \times 10^6\ \text{Hz} \times 87{,}72 \times 10^{-6} = \mathbf{+214{,}04\ \text{kHz}}
$$

La desviación de $+87{,}72\ \text{ppm}$ multiplica casi por nueve el límite máximo de $\pm 10\ \text{ppm}$ de **F01** (p. 11). Aplicando la Ec. (2.3), el valor correcto es:

$$
C_{\text{ext}} = 2 \times (10{,}0 - 2{,}5) = \mathbf{15{,}0\ \text{pF}}
$$

Al sustituir $C_1 = C_4 = 15\ \text{pF}$ (`NP0`/`C0G` al $\pm 2\ \%$), $C_{L,\text{real}}$ pasa a $7{,}5 + 2{,}5 = 10{,}0\ \text{pF}$ exactos, anulando el error sistemático de carga ($\Delta f_{\text{carga}} = 0\ \text{ppm}$) y dejando únicamente la tolerancia intrínseca del cristal ($\pm 5\ \text{ppm}$, es decir, $\pm 12{,}2\ \text{kHz}$ en $2{,}44\ \text{GHz}$, holgadamente dentro de $\pm 10\ \text{ppm}$).

#### Paso 3 — Ventana de sueño profundo con `XTAL32K` y síntesis de `BACKUP32K_CLK`

Evaluando la Ec. (2.6) durante $t_{\text{sleep}} = 3600\ \text{s}$:
- Con `RC_SLOW_CLK` sin cristal externo (suponiendo una deriva térmica conservadora del $\pm 5\ \%$ ante cambios día/noche en invernadero), $\Delta t_{\text{RTC}} = 3600 \times 0{,}05 = \mathbf{180\ \text{s}}$, perdiendo por completo la ventana TDMA de $\pm 250\ \text{ms}$.
- Con el cristal externo de $32{,}768\ \text{kHz}$ ($\pm 20\ \text{ppm}$), $\Delta t_{\text{RTC}} = 3600 \times 20 \times 10^{-6} = \mathbf{72{,}0\ \text{ms}} < 250\ \text{ms}$, cumpliendo con factor de seguridad $> 3{,}4$.
- Para proteger el sistema ante parada por condensación mediante `XTWDT`, con $f_{\text{rc\_slow\_clk}} = 138\,400\ \text{Hz}$ y $f_{\text{back\_clk}} = 32\,768\ \text{Hz}$ [F08, pp. 681–682]:
  $$S = \operatorname{round}\left(\frac{4 \times 138\,400}{32\,768}\right) = \operatorname{round}(16{,}8945) = \mathbf{17}$$
  Con $N = \lfloor 138\,400 / 32\,768 \rfloor = 4$ y $M = \lfloor 4/2 \rfloor = 2$, siete semiperiodos toman valor $2$ y uno toma valor $3$: $\{x_0,\dots,x_7\} = \{2, 2, 2, 2, 2, 2, 2, 3\}$ ($\sum x_k = 17$). La frecuencia de emergencia resultante es $f_{\text{back,real}} = 4 \times 138\,400 / 17 = \mathbf{32\,564{,}71\ \text{Hz}}$ (error de $-0{,}620\ \%$), manteniendo vivo el temporizador RTC y despertando a la CPU mediante `RTC_XTAL32K_DEAD_INT` para reintentar el arranque del cristal.

#### Paso 4 — Atenuación armónica en `U0TXD` y exactitud de `UART0` a $921\,600\ \text{Bd}$

- Con $R_{\text{drv}} + R_s = 25 + 499 = 524\ \Omega$ y $C_{\text{load}} = 15\ \text{pF}$, la Ec. (2.7) da $\tau_{\text{edge}} = 7{,}86\ \text{ns}$, $t_{r,10-90\%} = \mathbf{17{,}27\ \text{ns}}$ y $f_{-3\text{dB}} = \mathbf{20{,}25\ \text{MHz}}$. En $2{,}40\ \text{GHz}$, el filtro introduce una atenuación de $20\log_{10}\sqrt{1 + (2400/20{,}25)^2} = \mathbf{41{,}48\ \text{dB}}$, mientras que el tiempo de subida representa apenas el $1{,}59\ \%$ del periodo de bit a $921\,600\ \text{Bd}$ ($T_{\text{bit}} = 1085{,}1\ \text{ns}$).
- Con $f_{\text{sclk}} = 40\,000\,000\ \text{Hz}$ y $B_{\text{obj}} = 921\,600\ \text{Bd}$, las ecuaciones (2.8) y (2.9) dan $16 \times 40 \times 10^6 / 921\,600 = 694{,}44 \implies 694$ dieciseisavos, es decir, $\text{UART\_CLKDIV} = \mathbf{43}$ (`0x02B`) y $\text{UART\_CLKDIV\_FRAG} = \mathbf{6}$ (`0x6`, registro `UART_CLKDIV_REG = 0x0060002B`), logrando $B_{\text{real}} = 40 \times 10^6 / 43{,}375 = \mathbf{922\,190{,}2\ \text{Bd}}$ con un error $\epsilon_B = \mathbf{+0{,}064\ \%} \ll 1{,}5\ \%$.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 2.5: PSRAM ECC a 75 °C, ajuste de cristal 40 MHz, XTWDT y UART0."""
import math

# 1. PSRAM Octal 8 MB con ECC habilitado (F07, Tabla 1-1 Nota 3)
psram_util_mb = 8.0 * (15.0 / 16.0)
bw_opi_mb_s = (8 * 1 * 80.0) / 8.0
print(f"Paso 1 -> PSRAM util con ECC: {psram_util_mb:.2f} MB (T_max = 85 C) | BW bruto: {bw_opi_mb_s:.0f} MB/s")

# 2. Cristal 40 MHz (C_L = 10 pF, C0 = 2 pF, Cm = 8 fF, C_stray = 2,5 pF)
c_l_nom, c_0, c_m_pf, c_stray = 10.0, 2.0, 8.0e-3, 2.5
c_l_mal = (10.0 * 10.0) / (10.0 + 10.0) + c_stray
df_rel_mal = 0.5 * c_m_pf * (1.0 / (c_0 + c_l_mal) - 1.0 / (c_0 + c_l_nom))
c_ext_corr = 2.0 * (c_l_nom - c_stray)
print(f"Paso 2 -> Inicial (10 pF): C_L_real={c_l_mal:.2f} pF, err={df_rel_mal*1e6:+.2f} ppm "
      f"({2440e3*df_rel_mal:+.2f} kHz) | Corregido: C1=C4={c_ext_corr:.1f} pF")

# 3. Deriva en 1 h Deep-sleep y respaldo XTWDT (f_rc_slow = 138,4 kHz)
dt_xtal32k_ms = 3600.0 * 20e-6 * 1e3
f_rc = 138_400.0
s_div = round(4.0 * f_rc / 32_768.0)
f_bkp = 4.0 * f_rc / s_div
err_bkp = 100.0 * (f_bkp - 32_768.0) / 32_768.0
print(f"Paso 3 -> Deriva XTAL32K (1 h): {dt_xtal32k_ms:.1f} ms | XTWDT: S={s_div}, f_bkp={f_bkp:.2f} Hz ({err_bkp:+.3f}%)")

# 4. Filtro 499 Ohm en U0TXD y divisor fraccionario a 921 600 Bd con XTAL_CLK = 40 MHz
tau = (25.0 + 499.0) * 15e-12
t_r_ns = math.log(9.0) * tau * 1e9
f_3db_mhz = 1.0 / (2.0 * math.pi * tau) * 1e-6
aten_db = 20.0 * math.log10(math.sqrt(1.0 + (2400.0 / f_3db_mhz) ** 2))
pasos16 = round(16.0 * 40_000_000.0 / 921_600.0)
div_i, div_f = pasos16 // 16, pasos16 % 16
b_real = 40_000_000.0 / (div_i + div_f / 16.0)
err_b = 100.0 * (b_real - 921_600.0) / 921_600.0
reg_u0 = (div_f << 20) | div_i
print(f"Paso 4 -> U0TXD: t_r={t_r_ns:.2f} ns, f_c={f_3db_mhz:.2f} MHz, Aten@2.4GHz={aten_db:.2f} dB | "
      f"UART0: {div_i}+{div_f}/16 (0x{reg_u0:08X}), B={b_real:.1f} Bd ({err_b:+.3f}%)")
```

---

## 2.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de hardware

**A1.** Un ingeniero diseña una placa base universal que debe admitir tanto el módulo `ESP32-S3-WROOM-1-N8R2` como el `ESP32-S3-WROOM-1-N16R16VA`. En su esquemático asigna `IO35` y `IO36` al bus I2C de sensores de $3{,}3\ \text{V}$, e `IO47` a la entrada digital de $3{,}3\ \text{V}$ de un caudalímetro. Identifique los dos fallos graves que ocurrirán al montar la variante `N16R16VA`.

*Criterio de verificación:* Primero, `N16R16VA` incorpora el SoC `ESP32-S3R16V` con PSRAM Octal de $16\ \text{MB}$, donde `IO35` (`SPIIO6`/`DQ6`) e `IO36` (`SPIIO7`/`DQ7`) están unidos internamente al bus de memoria Octal y no pueden usarse para ninguna otra función (F09, Tabla 3-1 Nota b, p. 12). Segundo, en `ESP32-S3R16V` `VDD_SPI` opera a $1{,}8\ \text{V}$, lo que fuerza a `IO47` e `IO48` a trabajar en el dominio de $1{,}8\ \text{V}$ (F09, Tabla 3-1 Nota c, p. 12); inyectar $3{,}3\ \text{V}$ desde el caudalímetro excede el máximo permitido del pad ($1{,}8 + 0{,}3 = 2{,}1\ \text{V}$).

**A2.** Durante el ensayo de certificación RF de una placa prototipo en modo tono continuo (*TX tone mode*), el analizador de espectro muestra la portadora centrada en $2440{,}042\ \text{MHz}$ cuando el canal comando es exactamente $2440{,}000\ \text{MHz}$. Determine el desplazamiento en ppm, dictamine si cumple el requisito de Espressif e indique si deben aumentarse o disminuirse los condensadores $C_1$ y $C_4$ del cristal de $40\ \text{MHz}$.

*Criterio de verificación:* El desplazamiento es $+42\ \text{kHz}$, equivalente a $+42\,000 / 2440 = \mathbf{+17{,}21\ \text{ppm}}$, lo que **incumple** el margen recomendado de $\pm 10\ \text{ppm}$ de F01 (Sección 1.3.5, p. 11). Al ser un desplazamiento positivo, la capacitancia de carga equivalente real es demasiado pequeña ($C_{L,\text{real}} < C_L$), por lo que **deben incrementarse** $C_1$ y $C_4$.

**A3.** Un desarrollador intenta reducir el consumo activo del nodo configurando `SYSTEM_SOC_CLK_SEL = 0` (`CPU_CLK` derivado directamente de `XTAL_CLK` a $10\ \text{MHz}$ con preescalador `SYSTEM_PRE_DIV_CNT = 3`) mientras mantiene activa una conexión Bluetooth LE y la consola por `USB Serial/JTAG`. Explique por qué ambos subsistemas fallarán.

*Criterio de verificación:* Según F08 (Sección 7.2.4.3, p. 533), Wi-Fi y Bluetooth LE solo pueden funcionar cuando `CPU_CLK` utiliza `PLL_CLK` como fuente de reloj. Además, según F08 (Sección 33.4.2, p. 1253), el controlador `USB Serial/JTAG` depende de los $48\ \text{MHz}$ del PLL y exige un `APB_CLK` $\ge 40\ \text{MHz}$ para operación conforme al estándar USB (con $10\ \text{MHz}$ en `XTAL_CLK`, `APB_CLK` cae a $10\ \text{MHz}$ según Tabla 7.2-4, provocando desconexiones o falta de respuesta ante el *host*).

**A4.** En un nodo sellado se conecta únicamente el puerto USB nativo (`GPIO19`/`GPIO20`) al conector impermeable exterior, omitiendo botones o contactos para `GPIO0`, `CHIP_PU` y `UART0`. En una actualización de firmware se despliega una aplicación que configura el periférico `USB OTG` en modo *Host* para leer una memoria *flash* USB. Explique qué ocurre cuando un técnico intenta flashear una corrección conectando un portátil por USB.

*Criterio de verificación:* Según F01 (Sección 1.5, p. 36), la autodescarga por USB (`RTS`/`DTR` sobre CDC-ACM) queda deshabilitada cuando la aplicación reconfigura el puerto para otras funciones USB (como `USB Host`) o deshabilita el PHY para `USB Serial/JTAG`. Sin acceso físico a `GPIO0` y `CHIP_PU` para forzar *Joint Download Boot* en el arranque, el dispositivo no puede entrar en modo descarga por cable. Además, se pierde la interfaz `UART0` exigida por el firmware oficial de prueba de RF.

**A5.** Compare el enrutamiento hardware de `GP-SPI2` (`FSPI`) frente a `GP-SPI3` (`SPI3`) cuando se necesita operar un convertidor externo rápido a $80\ \text{MHz}$ como maestro con mínima dispersión temporal de flancos.

*Criterio de verificación:* Debe seleccionarse `GP-SPI2` sobre sus pines dedicados de `IO_MUX` (`GPIO9`–`GPIO14` o `GPIO33`–`GPIO38` si no hay memoria Octal; F07, Tabla 2-4, pp. 21–22), ya que `IO_MUX` conecta las señales de alta velocidad directamente al periférico puenteando la matriz GPIO (F07, p. 41; F08, Sección 30.4, p. 1109). En cambio, todas las señales de `GP-SPI3` atraviesan obligatoriamente la matriz GPIO y carecen de soporte para modos de 8 líneas.

### B. Problemas cuantitativos de cálculo

**B1.** Se selecciona un cristal de $40\ \text{MHz}$ con $C_L = 8{,}0\ \text{pF}$, $C_0 = 1{,}8\ \text{pF}$ y $C_m = 7{,}5\ \text{fF}$ para una PCB cuya capacitancia parásita se estima en $C_{\text{stray}} = 2{,}0\ \text{pF}$. (a) Calcule el valor simétrico ideal de $C_1$ y $C_4$. (b) Si en ensamblaje se montan por confusión condensadores de $18\ \text{pF}$, calcule $C_{L,\text{real}}$, el error en ppm y la desviación de portadora a $2440\ \text{MHz}$.

*Criterio de verificación:* (a) Por la Ec. (2.3), $C_1 = C_4 = 2 \times (8{,}0 - 2{,}0) = \mathbf{12{,}0\ \text{pF}}$. (b) Con $18\ \text{pF}$, $C_{L,\text{real}} = 9{,}0 + 2{,}0 = \mathbf{11{,}0\ \text{pF}}$; por las ecuaciones (2.4) y (2.5), $\Delta f / f_0 = 0{,}5 \times 0{,}0075 \times (1/12{,}8 - 1/9{,}8) = \mathbf{-89{,}68\ \text{ppm}}$ y $\Delta f_{\text{RF}} = \mathbf{-218{,}83\ \text{kHz}}$ (desplazamiento negativo severo fuera de norma).

**B2.** Un sistema basado en `ESP32-S3R16V` ($16\ \text{MB}$ de PSRAM Octal a $1{,}8\ \text{V}$) habilita PSRAM ECC para operar hasta $+85\ \text{°C}$. Calcule la memoria PSRAM útil resultante y compare el ancho de banda bruto a $80\ \text{MHz}$ entre Quad SPI SDR, Octal SPI SDR y Octal SPI DDR.

*Criterio de verificación:* Por la Ec. (2.1), $C_{\text{PSRAM,útil}} = (15/16) \times 16 = \mathbf{15{,}0\ \text{MB}}$ ($1\ \text{MB}$ reservado para ECC). A $80\ \text{MHz}$, el ancho de banda bruto vale $\mathbf{40\ \text{MB/s}}$ en Quad SDR ($W=4, k=1$), $\mathbf{80\ \text{MB/s}}$ en Octal SDR ($W=8, k=1$) y $\mathbf{160\ \text{MB/s}}$ en Octal DDR ($W=8, k=2$).

**B3.** Calcule la suma $S$, el vector de 8 semiperiodos $\{x_0, \dots, x_7\}$, la frecuencia real obtenida y el error porcentual de `BACKUP32K_CLK` para un chip cuyo oscilador `RC_SLOW_CLK` mide exactamente el valor nominal por defecto de $136\,000\ \text{Hz}$ (F08, p. 530).

*Criterio de verificación:* Por la Ec. (2.6), $S = \operatorname{round}(4 \times 136\,000 / 32\,768) = \operatorname{round}(16{,}6016) = \mathbf{17}$. Con $N = 4$ y $M = 2$, el vector contiene siete valores igual a $2$ y un valor igual a $3$: $\{2, 2, 2, 2, 2, 2, 2, 3\}$. La frecuencia resultante es $f_{\text{back\_clk}} = 4 \times 136\,000 / 17 = \mathbf{32\,000{,}00\ \text{Hz}}$, con un error relativo de $\mathbf{-2{,}344\ \%}$.

**B4.** Se configura `UART1` para comunicarse a $460\,800\ \text{Bd}$. Obtenga `UART_CLKDIV`, `UART_CLKDIV_FRAG`, la tasa real y el error porcentual en dos escenarios: (a) usando `RC_FAST_CLK` nominal ($17{,}5\ \text{MHz}$), y (b) usando `XTAL_CLK` ($40{,}0\ \text{MHz}$). Comente además la estabilidad física de ambos relojes.

*Criterio de verificación:* (a) Con $17{,}5\ \text{MHz}$: $16 \times 17{,}5 \times 10^6 / 460\,800 = 607{,}64 \approx 608 \implies \text{UART\_CLKDIV} = \mathbf{38}$, $\text{FRAG} = \mathbf{0}$, $B_{\text{real}} = \mathbf{460\,526{,}3\ \text{Bd}}$ ($\epsilon_B = -0{,}0594\ \%$ solo de cuantificación, pero expuesto a la deriva porcentual térmica del oscilador RC). (b) Con $40\ \text{MHz}$: $16 \times 40 \times 10^6 / 460\,800 = 1388{,}89 \approx 1389 \implies \text{UART\_CLKDIV} = \mathbf{86}$, $\text{FRAG} = \mathbf{13}$, $B_{\text{real}} = \mathbf{460\,763{,}1\ \text{Bd}}$ ($\epsilon_B = \mathbf{-0{,}0080\ \%}$, respaldado además por la estabilidad de $\pm 10\ \text{ppm}$ del cuarzo).

**B5.** En una placa alimentada a $3{,}30\ \text{V}$, un diseñador conecta una resistencia externa de *pull-down* de $4{,}7\ \text{k}\Omega$ a `GPIO20` (`USB_D+`) intentando mantener en bajo la compuerta de un transistor durante el arranque, sin deshabilitar por firmware `USB_SERIAL_JTAG_DP_PULLUP`. Calcule la tensión estacionaria resultante en `GPIO20` tanto para el valor de *reset* (`PULLUP_VALUE = 0`, $2{,}2\ \text{k}\Omega$) como para `PULLUP_VALUE = 1` ($1{,}1\ \text{k}\Omega$; F08, Reg. 33.3, p. 1257) y compárelas con $V_{IL}$ y $V_{IH}$.

*Criterio de verificación:* Con $2{,}2\ \text{k}\Omega$ internos, $V_{\text{GPIO20}} = 3{,}30 \times 4{,}7 / (2{,}2 + 4{,}7) = \mathbf{2{,}248\ \text{V}}$ (cae en la zona prohibida/indeterminada entre $V_{IL} = 0{,}825\ \text{V}$ y $V_{IH} = 2{,}475\ \text{V}$, y basta para encender en zona lineal un MOSFET de bajo umbral). Con $1{,}1\ \text{k}\Omega$, $V_{\text{GPIO20}} = 3{,}30 \times 4{,}7 / (1{,}1 + 4{,}7) = \mathbf{2{,}674\ \text{V}} > V_{IH}$ (nivel alto franco). Esto confirma la advertencia de F01 (p. 19) sobre la fortaleza del nivel alto en `USB_D+`.

---

## 2.7 Resumen de estado

1. El bus `SPI0`/`SPI1` admite a lo sumo una memoria Flash (`SPICS0`) y una PSRAM (`SPICS1`), reservando `GPIO26`–`GPIO32` en Quad SPI y sumando `GPIO33`–`GPIO37` en Octal SPI (pines `IO35`–`IO37` intocables en módulos `R8`/`R16VA`, más `GPIO47`/`GPIO48` reducidos a $1{,}8\ \text{V}$ en variantes `V`); activar PSRAM ECC amplía el techo térmico de las variantes Octal de $65\ \text{°C}$ a $85\ \text{°C}$ conservando $15/16$ de capacidad.
2. El ESP32-S3 exige obligatoriamente un cristal principal externo de $40\ \text{MHz}$ ($\pm 10\ \text{ppm}$, $> 500\ \text{mV}$, inductor serie inicial de $24\ \text{nH}$ en `XTAL_P`) dimensionado según $C_{\text{ext}} = 2(C_L - C_{\text{stray}})$ para acotar el error de portadora RF dentro de $\pm 24{,}4\ \text{kHz}$ en $2{,}4\ \text{GHz}$.
3. Para sincronización precisa en sueño profundo se integra un cristal opcional de $32{,}768\ \text{kHz}$ ($\text{ESR} \le 70\ \text{k}\Omega$) sobre `GPIO15`/`GPIO16`, respaldado ante fallos físicos por el perro guardián `XTWDT` y el sintetizador fraccionario `BACKUP32K_CLK`.
4. Las interfaces de descarga y diagnóstico combinan `UART0` (`GPIO43`/`GPIO44`, con filtro armónico de $499\ \Omega$ en `U0TXD` e imprescindible para el firmware de pruebas RF) y el controlador nativo `USB Serial/JTAG` sobre `GPIO19`/`GPIO20` ($22/33\ \Omega$ serie, par de $90\ \Omega$, *pull-up* interno de $2{,}2\ \text{k}\Omega$ activo en reset y *eFuse* `EFUSE_DIS_USB_OTG_DOWNLOAD_MODE` para proteger `GPIO38`–`GPIO40`).
5. Definidos los circuitos de potencia, arranque, memoria, relojes y programación del SoC, el Capítulo 3 completa el Módulo 1 abordando la cadena electromagnética de radiofrecuencia de $50\ \Omega$, el apilamiento de PCB de 4 capas, la protección ESD y las reglas geométricas de implantación de módulos en placa base.
