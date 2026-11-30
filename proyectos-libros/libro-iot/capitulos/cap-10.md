# Capítulo 10 — Integración digital por I2C de sensores ambientales: arquitectura y compensación del `BME280` y `AHT20`

**Módulo 4 — Buses de sensores, manufactura térmica y adquisición de señales de campo**

**Prerrequisitos:** configuración de interfaces digitales y relojes del ESP32-S3 (Secciones 2.2.3 y 2.2.5), junto con las reglas de dominios de alimentación y retención en sueño profundo (Sección 1.2.1).

**Fuentes primarias de este capítulo:**
- Bosch Sensortec (2024). *BME280 Combined humidity and pressure sensor — Data sheet* (`BST-BME280-DS001-24`, rev. 1.24, febrero 2024). Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), secciones 1, 2, 3, 4, 5, 6, 7, 8, 9 y 10 (pp. 2–57).
- Aosong Electronics / ASAIR (2020). *AHT20 Product Manual — Temperature and Humidity Sensor* (versión V1.1 / rev. A0, abril 2020). Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), secciones 1 a 8 (pp. 1–10).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), sección 5.4, Tabla 5-4 (p. 65).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulo 27 (*I2C Controller*, pp. 985–990).
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- NXP Semiconductors (2021). *UM10204 I2C-bus specification and user manual* (Rev. 7.0, octubre 2021). Archivo: `fuentes/NXP_UM10204_I2C_Bus_Specification.pdf` (**F21**), secciones 6.1 y 7.1–7.5 (pp. 43–54).

---

## 10.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Diseñar** un bus I2C compartido a 3,30 V entre el controlador del ESP32-S3 y los sensores ambientales `BME280` (`0x76` o `0x77`) y `AHT20` (`0x38`), acotando analíticamente las resistencias de *pull-up* ($R_{p,\min} \le R_p \le R_{p,\max}$) tanto bajo el criterio estándar de la norma I2C (30 % a 70 % de $V_{DD}$) como bajo los umbrales lógicos más estrictos del `BME280` (20 % a 80 % de $V_{DDIO}$), y asegurando el desacoplo de 100 nF y la secuencia libre de retroalimentación parásita (*back-powering*). Se verifica con las preguntas A1, A2 y el problema B1.
2. **Configurar** de forma determinista el mapa de registros del `BME280` respetando el orden obligatorio de escritura (`config` en modo *sleep*, seguido de `ctrl_hum` antes de `ctrl_meas`), la lectura atómica en ráfaga (*burst read* de `0xF7` a `0xFE`) para activar el *shadowing* de registros y las incompatibilidades críticas frente al barómetro `BMP280`. Se verifica con las preguntas A3, A4 y el problema B5.
3. **Implementar** sin coma flotante el desempaquetado de los 18 coeficientes de calibración NVM del `BME280` —incluyendo la reconstrucción asimétrica con extensión de signo de 12 bits para `dig_H4` y `dig_H5`— y las rutinas oficiales de compensación en punto fijo de 32 y 64 bits articuladas por la variable térmica `t_fine`. Se verifica en la sección 10.3.2 y con los problemas B2 y B3.
4. **Programar** la máquina de estados no bloqueante del `AHT20` en ESP-IDF (`driver/i2c_master.h`), cubriendo la verificación inicial de calibración (`0x71` y `0xBE 0x08 0x00`), el disparo de conversión (`0xAC 0x33 0x00`), la supervisión del bit `Busy[7]`, la reconstrucción de palabras de 20 bits ($S_{RH}$ y $S_T$), el control del ciclo de activación ($\le 10$ %) y la validación de integridad mediante CRC-8 ($x^8 + x^5 + x^4 + 1$, semilla `0xFF`). Se verifica con la pregunta A5 y el problema B4.
5. **Diagnosticar y corregir** fallos combinados de integridad eléctrica, sobreconsumo por mala parametrización de registros y corrupción de tramas digitales en sondas ambientales cableadas mediante auditoría cuantitativa reproducible. Se verifica en el caso de estudio 10.5.

### Alcance técnico

- **Incluye:** la especificación eléctrica y temporal del bus I2C en modos *Standard* (100 kHz) y *Fast* (400 kHz) sobre ESP32-S3, la topología de alimentación y desacoplo de los encapsulados LGA de 8 pines (`BME280`) y SMD sin terminales de 6 contactos (`AHT20`), la física algorítmica de compensación polinómica en punto fijo del `BME280`, la verificación algebraica CRC-8 del `AHT20`, y su integración concurrente y segura en hilos (*thread-safe*) con el controlador `i2c_master` de ESP-IDF v6.1.1.
- **No incluye:** los perfiles térmicos de soldadura por reflujo, la deriva de *offset* por retrabajo manual ni los protocolos de rehidratación de polímeros sensores, que constituyen el objeto íntegro del Capítulo 11; tampoco abarca la recuperación activa ante bloqueos severos de línea (`SDA` retenida a nivel bajo) ni la protección frente a descargas electrostáticas (ESD) en tendidos exteriores (Secciones 13.2.2 y 13.2.3).

---

## 10.2 Fundamento físico, matemático y normativo

### 10.2.1 Arquitectura eléctrica del bus I2C compartido y secuencia de alimentación

En una estación agroindustrial o nodo ambiental industrial resulta habitual combinar sobre un mismo bus I2C dos transductores complementarios: el sensor combinado `BME280` de Bosch Sensortec (temperatura, humedad relativa y presión barométrica en encapsulado LGA con tapa metálica de $2{,}5 \times 2{,}5 \times 0{,}93$ mm; **F03**, p. 2) alojado en la cámara protegida de electrónica para registrar la presión atmosférica local y detectar condensación interna, y el higrotermómetro digital `AHT20` de Aosong/ASAIR (encapsulado plano SMD de doble fila sin plomo de $3{,}0 \times 3{,}0 \times 1{,}0$ mm; **F05**, Fig. 1, p. 1) expuesto en una ventana ventilada con membrana permeable al vapor hacia el dosel vegetal.

Para garantizar interoperabilidad eléctrica sin colisiones lógicas ni degradación de silicio sobre un riel común $V_{DD} = V_{DDIO} = 3{,}30$ V, deben conciliarse simultáneamente las especificaciones de etapa de entrada/salida de los tres circuitos integrados conectados al bus, resumidas en la Tabla 10.1.

**Tabla 10.1 — Comparativa eléctrica e interfaz I2C del maestro y los esclavos a $V_{DD} = V_{DDIO} = 3{,}30$ V (según F03, F05, F07, F08 y F21).**

| Parámetro | `ESP32-S3` (Maestro) | `BME280` (Esclavo 1) | `AHT20` (Esclavo 2) | Condición gobernante del bus |
|---|---|---|---|---|
| Rango de alimentación principal $V_{DD}$ | 3,0 a 3,6 V (**F07**, p. 64) | 1,71 a 3,6 V; rizado máx. 50 mVpp (**F03**, Tabla 1, p. 8) | 2,0 a 5,5 V; 3,3 V recomendado (**F05**, Tabla 2, p. 2) | Ventana común: 3,0 a 3,6 V con rizado $\le 50$ mVpp |
| Rango de interfaz $V_{DDIO}$ | Dominio del GPIO (3,3 V) | 1,2 a 3,6 V (**F03**, Tabla 1, p. 8) | Único pin $V_{DD}$ (**F05**, Tabla 5, p. 6) | Riel unificado $V_{DD} = V_{DDIO} = 3{,}30$ V |
| Dirección I2C de 7 bits | Programable por transacción | `0x76` (`SDO` a `GND`) o `0x77` (`SDO` a `VDDIO`) (**F03**, p. 32) | `0x38` fija en silicio (**F05**, Sección 5.3, p. 8) | Sin colisión (`0x76`/`0x77` $\ne$ `0x38`) |
| Frecuencia de reloj $f_{\text{SCL}}$ soportada | Hasta 100 kHz (*Sm*) y 400 kHz (*Fm*) (**F08**, p. 985; **F19**) | Hasta 3,4 MHz (*Sm*, *Fm*, *Hs*) (**F03**, p. 2, 32) | 0 a 100 kHz y 0 a 400 kHz; lógica estática sin mínimo (**F05**, p. 6, Tabla 8, p. 7) | Techo del bus: $f_{\text{SCL}} \le 400$ kHz |
| Umbral máximo de entrada baja $V_{IL,\max}$ | $0{,}25\,V_{DD} = 0{,}825$ V (**F07**, Tabla 5-4) | $0{,}20\,V_{DDIO} = 0{,}660$ V (**F03**, Tabla 32, p. 35) | $0{,}30\,V_{DD} = 0{,}990$ V (**F05**, Tabla 7, p. 7) | Cota más estricta: **0,660 V** (`BME280`) |
| Umbral mínimo de entrada alta $V_{IH,\min}$ | $0{,}75\,V_{DD} = 2{,}475$ V (**F07**, Tabla 5-4) | $0{,}80\,V_{DDIO} = 2{,}640$ V (**F03**, Tabla 32, p. 35) | $0{,}70\,V_{DD} = 2{,}310$ V (**F05**, Tabla 7, p. 7) | Cota más estricta: **2,640 V** (`BME280`) |
| Tensión de salida baja $V_{OL,\max}$ y drenaje $I_{OL}$ | $0{,}10\,V_{DD}$ en alta Z; $I_{OL} = 28$ mA típ. a 0,495 V (**F07**, Tabla 5-4) | $0{,}20\,V_{DDIO}$ a $I_{OL} = 3$ mA ($V_{DDIO} = 1{,}62$ V; **F03**, Tabla 32) | 0,4 V máx. para $I_{OL} \le 4$ mA a $V_{DD} = 3{,}3$ V (**F05**, Tabla 7) | Límite estándar I2C: $I_{OL,\min} = 3$ mA a $V_{OL} \le 0{,}4$ V (**F21**, Tabla 10) |
| Desacoplo local obligatorio | Según dominio SoC | $C_1 = 100$ nF en `VDD` + $C_2 = 100$ nF en `VDDIO` (**F03**, Fig. 17, p. 39) | 100 nF inmediato entre `VDD` y `GND` (**F05**, Sección 3.1, p. 6) | Condensadores X7R de 100 nF pegados a cada cápsula |

El análisis cruzado de la Tabla 10.1 pone de manifiesto cuatro leyes de diseño de hardware que suelen pasarse por alto en prototipos rápidos:

1. **Cota inferior de la resistencia de *pull-up* ($R_{p,\min}$):** cuando cualquiera de los nodos conmuta a conducción su transistor NMOS de drenador abierto en `SDA` o `SCL`, debe drenar la corriente inyectada desde $V_{DD}$ manteniendo el nivel lógico bajo por debajo de $V_{OL,\max}$. De acuerdo con la Ecuación (2) de la especificación oficial I2C (**F21**, Sección 7.1, p. 50), para modos *Standard* y *Fast* ($I_{OL,\min} = 3$ mA a $V_{OL,\max} = 0{,}40$ V):

$$
R_{p,\min} = \frac{V_{DD,\max} - V_{OL,\max}}{I_{OL,\min}}
\tag{10.1}
$$

donde:

- $R_{p,\min}$ es la resistencia equivalente mínima admisible entre cada línea del bus (`SDA` o `SCL`) y el riel positivo, en $\Omega$;
- $V_{DD,\max}$ es la tensión máxima del riel de polarización del bus, en V (para un riel nominal de 3,30 V, $R_{p,\min} = (3{,}30 - 0{,}40) / 0{,}003 = 966{,}7\ \Omega$; a $V_{DD,\max} = 3{,}60$ V sube a $1066{,}7\ \Omega$, concordante con la advertencia $\ge 1\ \text{k}\Omega$ de **F19**);
- $V_{OL,\max}$ es la tensión máxima garantizada en estado bajo, igual a 0,40 V (**F05**, Tabla 7; **F21**, Tabla 10), que además respeta con holgura el umbral de entrada $V_{IL,\max} = 0{,}660$ V del `BME280` a 3,30 V;
- $I_{OL,\min}$ es la capacidad mínima garantizada de sumidero de corriente de los dispositivos del bus, igual a $3 \times 10^{-3}$ A (**F03**, Tabla 32; **F21**, Tabla 10).

2. **Cota superior de la resistencia de *pull-up* ($R_{p,\max}$) y asimetría de umbrales del `BME280`:** al liberarse la línea de drenador abierto, la capacitancia parásita total del bus $C_b$ (suma de pines del SoC, entradas de sensores, trazas de PCB y cableado, limitada a $C_b \le 400$ pF por **F03**, Tabla 32 y **F21**, Tabla 11) se carga exponencialmente según $V(t) = V_{DD}(1 - e^{-t/(R_p C_b)})$. La norma I2C (**F21**, Sección 7.1, Ec. 1, p. 50; **F05**, Figs. 18–19, pp. 7–8) mide el tiempo de subida $t_r$ entre $0{,}30\,V_{DD}$ y $0{,}70\,V_{DD}$, intervalo que requiere $\Delta t_{30\text{--}70} = \ln(0{,}70 / 0{,}30)\,R_p C_b = 0{,}8473\,R_p C_b$. Sin embargo, la Tabla 32 de **F03** (p. 35) exige en los pines `SDI` y `SCK` del `BME280` cruzar desde $V_{IL,\max} = 0{,}20\,V_{DDIO}$ hasta $V_{IH,\min} = 0{,}80\,V_{DDIO}$, transición que consume $\Delta t_{20\text{--}80} = \ln(0{,}80 / 0{,}20)\,R_p C_b = \ln(4)\,R_p C_b \approx 1{,}3863\,R_p C_b$ (un 63,6 % más de tiempo para la misma constante $R_p C_b$). Acotando ambos regímenes frente al tiempo máximo de subida permitido $t_{r,\max}$ (1000 ns en *Standard-mode* a 100 kHz y 300 ns en *Fast-mode* a 400 kHz; **F21**, Tabla 11, p. 44):

$$
R_{p,\max}^{\text{I2C}} = \frac{t_{r,\max}}{0{,}8473 \cdot C_b}, \qquad R_{p,\max}^{\text{BME}} = \frac{t_{r,\max}}{\ln(4) \cdot C_b} \approx \frac{t_{r,\max}}{1{,}3863 \cdot C_b}
\tag{10.2}
$$

donde:

- $R_{p,\max}^{\text{I2C}}$ es el valor máximo de resistencia de *pull-up* que cumple el límite normativo $t_{r,\max}$ entre $0{,}30\,V_{DD}$ y $0{,}70\,V_{DD}$, en $\Omega$;
- $R_{p,\max}^{\text{BME}}$ es la cota conservadora de diseño industrial para garantizar que la señal cruce íntegramente la ventana de indeterminación $[0{,}20\,V_{DDIO},\ 0{,}80\,V_{DDIO}]$ del `BME280` dentro de $t_{r,\max}$, en $\Omega$;
- $t_{r,\max}$ es el tiempo máximo de subida admisible del modo seleccionado ($1{,}0 \times 10^{-6}$ s a 100 kHz; $3{,}0 \times 10^{-7}$ s a 400 kHz), en s;
- $C_b$ es la capacitancia total acumulada entre la línea (`SDA` o `SCL`) y masa, en F.

Si en la configuración del controlador `i2c_master` del ESP32-S3 se activa simultáneamente el *pull-up* débil interno (`enable_internal_pullup = true`, con $R_{PU} = 45\ \text{k}\Omega$ típico; **F07**, Tabla 5-4, p. 65) en paralelo con una resistencia externa $R_{p,\text{ext}}$, la resistencia efectiva vista por el bus es:

$$
R_{p,\text{eff}} = \frac{R_{p,\text{ext}} \cdot R_{PU}}{R_{p,\text{ext}} + R_{PU}}
\tag{10.3}
$$

donde $R_{p,\text{eff}}$ debe satisfacer $R_{p,\min} \le R_{p,\text{eff}} \le R_{p,\max}^{\text{BME}}$. Utilizar únicamente $R_{PU} = 45\ \text{k}\Omega$ sin resistencia externa produce, incluso sobre una pista corta de $C_b = 120$ pF, $t_{r,30\text{--}70} = 4{,}58\ \mu\text{s}$ y $t_{r,20\text{--}80} = 7{,}49\ \mu\text{s}$, violando por más de cuatro veces el límite de *Standard-mode* y por más de quince veces el de *Fast-mode* (confirmando la advertencia explícita de **F19**). En diseño industrial se recomienda instalar resistencias externas dedicadas ($2{,}2\ \text{k}\Omega$ a $4{,}7\ \text{k}\Omega$ según $C_b$ y $f_{\text{SCL}}$) y fijar `enable_internal_pullup = false` para evitar dispersión por tolerancia del silicio.

3. **Prohibición de retroalimentación parásita (*back-powering*) y selección de interfaz:** ni el `BME280` ni el `AHT20` poseen entradas tolerantes a tensión en ausencia de alimentación:
   - En el `BME280`, los terminales `SDI` y `SCK` incorporan diodos internos de protección ESD hacia `VDDIO` y `GND` (`SCK` es entrada de alta impedancia porque el sensor jamás realiza estiramiento de reloj o *clock stretching*; **F03**, Sección 6.2, Fig. 8, p. 32), con tensión máxima absoluta $V_{DDIO} + 0{,}3$ V (**F03**, Tabla 5, p. 13). La Sección 3.2 (**F03**, p. 14) **prohíbe expresamente** mantener cualquier pin de interfaz (`SDI`, `SDO`, `SCK` o `CSB`) en nivel alto cuando `VDDIO` está apagado, pues la corriente inyectada a través de los diodos ESD daña permanentemente el dispositivo. En cambio, sí se permite mantener alimentado `VDDIO` mientras `VDD` está cortado (`SDI`/`SCK` permanecen en alta impedancia). Además, `CSB` debe unirse directamente a `VDDIO`: si `CSB` cae a nivel bajo una sola vez tras el arranque, el bloque I2C queda deshabilitado irreversiblemente hasta el siguiente *power-on reset*, atrapando al chip en modo SPI (**F03**, Sección 6.1, p. 32); y `SDO` jamás debe quedar flotante (**F03**, p. 33).
   - En el `AHT20`, la Tabla 6 (**F05**, p. 6) limita `SDA` y `SCL` a $V_{DD} + 0{,}3$ V y $\pm 10$ mA por pin, y la Sección 3.1 (**F05**, p. 6) exige que `VDD` se energice **antes o de forma síncrona** con `SDA` y `SCL` (la Nota 1 de la Fig. 16 exige que las resistencias de *pull-up* de `SCL` y `SDA` cuelguen del mismo dominio `VDD` del sensor, pudiendo elevar `SCL`/`SDA` tras 5 ms según la Fig. 15-1, p. 5). Si `SCL` y `SDA` permanecen polarizados a 3,3 V mientras se corta el pin `VDD` del `AHT20` con un interruptor para ahorrar energía, la corriente de *pull-up* se cuela hacia el interior del chip y bloquea su ASIC en un estado inoperante tras reencenderlo. Por igual motivo, el circuito alternativo de corte por masa (`GND` conmutado por transistor, Fig. 15-2 de **F05**, p. 5) solo es admisible si el sensor no comparte líneas `SCL`/`SDA` activas a otro potencial o si el bus completo reposa despolarizado; en un bus compartido con otros esclavos activos, tanto `BME280` (`VDD` = 0,1 $\mu$A típ. en *sleep*; **F03**, Tabla 1) como `AHT20` ($I_{DD} \le 0{,}25\ \mu$A en reposo; **F05**, Tabla 2) consumen tan poca corriente durmiente que mantenerlos alimentados continuamente desde el riel común de 3,3 V resulta más seguro y eficiente que seccionar su alimentación.

4. **Integridad de cableado entre `SCL` y `SDA`:** cuando el bus sale de la PCB principal o recorre más de 10 cm, el acoplamiento capacitivo mutuo entre `SCL` y `SDA` induce flancos falsos durante las transiciones rápidas. Tanto **F05** (Sección 2.7, p. 6) como **F21** (Sección 7.5, p. 54) prescriben intercalar las líneas de alimentación y masa como blindaje electrostático entre las dos señales digitales, adoptando el orden físico `SDA` — `VDD` — `GND` — `SCL` en cables planos o trenzando cada línea de señal con un retorno de masa. En el interior del ESP32-S3, el controlador I2C añade una segunda barrera mediante los filtros digitales programables `SCL_Filter` y `SDA_Filter`, que descartan pulsos espurios más breves que `glitch_ignore_cnt` ciclos del reloj `I2C_SCLK` (típicamente 7 ciclos a $f_{\text{XTAL}} = 40$ MHz, equivalentes a 175 ns; **F08**, Sección 27.4.2, pp. 988–989; **F19**).

### 10.2.2 Modos de operación, filtro IIR, lectura en ráfaga (*shadowing*) e incompatibilidades con `BMP280`

Tras superar los umbrales de *power-on reset* ($V_{DD} > 1{,}58$ V y $V_{DDIO} > 0{,}65$ V), el `BME280` completa su inicialización interna en un máximo de $t_{\text{startup}} = 2$ ms y entra en modo de reposo (*sleep mode*, `mode[1:0] = 00`), donde consume $I_{DDSL} = 0{,}1\ \mu$A típicos y $0{,}3\ \mu$A máximos (**F03**, Tabla 1, p. 8; Sección 3.2, p. 14). A partir de ese estado dispone de dos regímenes de adquisición (**F03**, Secciones 3.3.3–3.3.4, pp. 15–16):

- **Modo forzado (*forced mode*, `mode[1:0] = 01` o `10`):** al escribir en `ctrl_meas` (`0xF4`), el sensor ejecuta una única secuencia determinista —temperatura (`osrs_t`), presión (`osrs_p`) y humedad (`osrs_h`)—, actualiza los registros de salida y **retorna automáticamente a *sleep mode*** (`mode[1:0]` vuelve a `00`). Es el modo idóneo para nodos autónomos sincronizados por temporizador o ciclos de sueño profundo.
- **Modo normal (*normal mode*, `mode[1:0] = 11`):** el dispositivo alterna perpetuamente sin intervención del microcontrolador entre un intervalo activo de medición $t_{\text{measure}}$ y un periodo inactivo de espera $t_{\text{standby}}$ (seleccionable entre 0,5 y 1000 ms mediante `t_sb[2:0]` en `config` `0xF5`, con consumo $I_{DDSB} = 0{,}2\ \mu$A típ. / $0{,}5\ \mu$A máx. y tolerancia $\Delta t_{\text{standby}} = \pm 5$ % típ. / $\pm 25$ % máx.; **F03**, Tabla 1, p. 8 y Tabla 27, p. 30).

Para atenuar perturbaciones barométricas fugaces (ráfagas de viento sobre la envolvente o apertura brusca de compuertas en invernaderos) sin sobrecargar el bus I2C, el `BME280` integra un filtro digital de respuesta infinita al impulso (IIR) de primer orden aplicable a presión y temperatura —no a humedad, cuya respuesta física $\tau_{63\%} = 1$ s ya actúa como pasobajo natural— (**F03**, Tabla 2, p. 9; Sección 3.4.4, p. 18):

$$
y[k] = \frac{y[k-1] \cdot (c_{\text{IIR}} - 1) + x_{\text{ADC}}[k]}{c_{\text{IIR}}}
\tag{10.4}
$$

donde:

- $y[k]$ (`data_filtered` en **F03**) es la nueva palabra de 20 bits almacenada en la memoria del filtro y volcada a los registros de salida en el ciclo $k$, en cuentas ADC;
- $y[k-1]$ (`data_filtered_old`) es el estado previo de la memoria del filtro en el ciclo $k-1$, en cuentas ADC;
- $x_{\text{ADC}}[k]$ (`data_ADC`) es la adquisición cruda recién entregada por el convertidor tras el sobremuestreo en el ciclo $k$, en cuentas ADC;
- $c_{\text{IIR}} \in \{2, 4, 8, 16\}$ (`filter_coefficient`) es el coeficiente seleccionado mediante `filter[2:0]` en el registro `0xF5` (`000` desactiva el filtro, lo que equivale a $c_{\text{IIR}} = 1$; escribir en `0xF5` reinicializa la memoria del filtro con la siguiente muestra).

Cuando el sensor opera en *normal mode* (o cuando el maestro lee registros sin sincronizarse estrictamente con el bit `measuring[0]` del registro `status` `0xF3`), una nueva conversión podría concluir exactamente a mitad de la transferencia I2C, mezclando el byte más significativo (`MSB`) de una muestra antigua con el menos significativo (`LSB`) de una muestra nueva y aun peor, desparejando la muestra cruda de presión o humedad respecto de la lectura de temperatura que genera `t_fine`. Para impedirlo en hardware, el `BME280` implementa un mecanismo de **registros sombra (*shadowing*)** (**F03**, Sección 4.1, p. 23): mientras una lectura I2C permanece abierta, cualquier conversión recién terminada se retiene en registros sombra internos y solo se transfiere en bloque a los registros de usuario (`0xF7`–`0xFE`) cuando el sensor detecta la condición `STOP` en el bus I2C. Este cerrojo atómico **solo funciona si todos los registros de datos se extraen en una única lectura en ráfaga (*burst read*)** iniciada en `0xF7` y extendida de forma continua hasta `0xFE` (8 bytes consecutivos con autoincremento de dirección). Incluso cuando una magnitud haya sido omitida (`osrs_p = 000`), Bosch Sensortec subraya que en I2C es más rápido y seguro leer los 8 bytes de corrido que partir la transacción en dos lecturas separadas (**F03**, Sección 4, p. 23).

La duración activa de conversión y la corriente media absorbida quedan gobernadas por los factores efectivos de sobremuestreo $N_T, N_P, N_H \in \{0, 1, 2, 4, 8, 16\}$ conforme a las ecuaciones de la Sección 9 de **F03** (pp. 51–52). Definiendo la función indicadora $\mathbb{I}(N > 0) = 1$ si la magnitud está habilitada ($N \ge 1$) y $0$ si se omite (`osrs = 000`, en cuyo caso el registro devuelve `0x80000` en $P, T$ o `0x8000` en $H$):

$$
t_{\text{measure,typ}} = 1 + \mathbb{I}(N_T > 0)\,[2\,N_T] + \mathbb{I}(N_P > 0)\,[2\,N_P + 0{,}5] + \mathbb{I}(N_H > 0)\,[2\,N_H + 0{,}5]
\tag{10.5}
$$

$$
t_{\text{measure,max}} = 1{,}25 + \mathbb{I}(N_T > 0)\,[2{,}3\,N_T] + \mathbb{I}(N_P > 0)\,[2{,}3\,N_P + 0{,}575] + \mathbb{I}(N_H > 0)\,[2{,}3\,N_H + 0{,}575]
\tag{10.6}
$$

donde $t_{\text{measure,typ}}$ y $t_{\text{measure,max}}$ resultan directamente expresados en **ms** (milisegundos, convención explícita del fabricante en **F03**, Sección 9.1, p. 51). Si el firmware utiliza espera temporal en *forced mode* antes de ejecutar la lectura en ráfaga, debe dimensionar siempre el retardo con $t_{\text{measure,max}}$ (y verificar `status.measuring == 0`), nunca con el valor típico. A una tasa efectiva de muestreo $f_{\text{ODR}}$ (en Hz; en *normal mode*, $f_{\text{ODR}} = 1000 / (t_{\text{measure,typ}} + t_{\text{standby}})$ con tiempos en ms), la corriente media consumida en $\mu\text{A}$ es (**F03**, Sección 9.5, p. 52):

$$
I_{DD,\text{avg}} = I_{DD,\text{idle}}\!\left(1 - \frac{t_{\text{measure,typ}}}{1000}\,f_{\text{ODR}}\right) + \frac{f_{\text{ODR}}}{1000}\Big(205 + I_{DDT}\,\mathbb{I}(N_T > 0)[2\,N_T] + I_{DDP}\,\mathbb{I}(N_P > 0)[2\,N_P + 0{,}5] + I_{DDH}\,\mathbb{I}(N_H > 0)[2\,N_H + 0{,}5]\Big)
\tag{10.7}
$$

donde:

- $I_{DD,\text{avg}}$ es la corriente media absorbida en `VDD`, en $\mu$A;
- $I_{DD,\text{idle}}$ vale $I_{DDSL} = 0{,}1\ \mu$A típ. en *forced mode* o $I_{DDSB} = 0{,}2\ \mu$A típ. en *normal mode*, en $\mu$A (**F03**, Tabla 1, p. 8);
- el término constante $205$ (en $\mu\text{A}\cdot\text{ms}$) modela la carga de despertar analógico inicial de 1 ms;
- $I_{DDT} = 350\ \mu$A, $I_{DDP} = 714\ \mu$A e $I_{DDH} = 340\ \mu$A son las corrientes durante cada fase activa de conversión (**F03**, Tabla 1, p. 8).

Un riesgo frecuente en cadenas de suministro y migraciones de código consiste en reutilizar controladores escritos para el sensor barométrico `BMP280` (o recibir módulos comerciales mal etiquetados que montan un `BMP280` de tapa rectangular sin canal de humedad en lugar de un `BME280` cuadrado con código de producto `U`; **F03**, Tabla 36, p. 44). Aunque el `BME280` es compatible hacia abajo con el `BMP280` en presión y temperatura, la Tabla 17 de **F03** (p. 26) y el mapa de memoria establecen cinco divergencias críticas que el firmware industrial debe auditar en tiempo de ejecución (Tabla 10.2).

**Tabla 10.2 — Incompatibilidades de registros y comportamiento entre `BMP280` y `BME280` (según F03, Secciones 5.2–5.4, Tablas 17 y 18, pp. 26–30).**

| Registro(s) | Campo / Bits | Comportamiento en `BMP280` | Comportamiento en `BME280` | Consecuencia de ignorar la diferencia |
|---|---|---|---|---|
| `0xD0` (`id`) | `chip_id[7:0]` | `0x58` en serie (`0x56`/`0x57` en muestras) | `0x60` | Un módulo falsificado con `BMP280` pasa desapercibido si no se valida `chip_id == 0x60` y devuelve basura constante en humedad |
| `0xF2` (`ctrl_hum`) | `osrs_h[2:0]` | No existe (reservado) | Controla sobremuestreo de humedad; **solo surte efecto tras escribir después en `0xF4` (`ctrl_meas`)** | Si se omite `0xF2` o se escribe *después* de `0xF4`, `osrs_h` permanece en `000` y `0xFD`–`0xFE` entregan fijo `0x8000` |
| `0xF5` (`config`) | `t_sb[2:0]` (bits `7:5`) | `'110'` = 2000 ms; `'111'` = 4000 ms | `'110'` = **10 ms**; `'111'` = **20 ms** | Reutilizar un ajuste `t_sb = 111` de `BMP280` pensando dormir 4 s acelera el muestreo decenas de veces y dispara el consumo de $\sim 6{,}6\ \mu$A a $> 425\ \mu$A |
| `0xF7`–`0xFC` (`press`, `temp`) | Bits `19:0` | Resolución (16 a 20 bits) depende únicamente de `osrs_p` y `osrs_t` | Sin filtro depende de `osrs_p`/`osrs_t`; **con filtro IIR activo es siempre de 20 bits** | Desplazamientos incorrectos si un controlador antiguo recorta los 4 bits `xlsb` cuando el filtro IIR está habilitado |
| `0xA1`, `0xE1`–`0xE7`, `0xFD`–`0xFE` | `dig_H1`–`dig_H6`, `hum` | Ausentes | Calibración NVM de humedad y lectura cruda `adc_H` de 16 bits | La ráfaga debe extenderse de 6 bytes (`0xF7`–`0xFC`) a 8 bytes (`0xF7`–`0xFE`) |

### 10.2.3 Desempaquetado de NVM y compensación en punto fijo de 32 y 64 bits con `t_fine`

Cada unidad `BME280` almacena de fábrica en su memoria no volátil (NVM) 18 coeficientes individuales de compensación repartidos en dos bloques discontinuos de registros de solo lectura (**F03**, Sección 4.2.2, Tabla 16, pp. 24–25):

- **Primer bloque (`0x88` a `0xA1`, 26 bytes útiles con salto en `0xA0`):** contiene tres palabras de 16 bits en *little-endian* para temperatura (`dig_T1` sin signo `uint16_t` en `0x88`/`0x89`; `dig_T2` y `dig_T3` con signo `int16_t` en `0x8A`–`0x8D`), nueve palabras de 16 bits para presión (`dig_P1` `uint16_t` en `0x8E`/`0x8F`; `dig_P2` a `dig_P9` `int16_t` en `0x90`–`0x9F`), un registro reservado en `0xA0` que no se usa, y `dig_H1` (`uint8_t`) en `0xA1`.
- **Segundo bloque (`0xE1` a `0xE7`, 7 bytes):** contiene `dig_H2` (`int16_t` en `0xE1`/`0xE2`), `dig_H3` (`uint8_t` en `0xE3`), la pareja cruzada de 12 bits con signo `dig_H4` y `dig_H5` compartiendo el byte intermedio `0xE5` (`0xE4`–`0xE6`), y `dig_H6` (`int8_t` en `0xE7`).

La reconstrucción de `dig_H4` y `dig_H5` constituye el error de codificación más extendido en controladores propios. Según la Tabla 16 de **F03** (p. 24), `0xE4` aloja `dig_H4[11:4]` y el nibble bajo `0xE5[3:0]` aloja `dig_H4[3:0]`; en cambio, el nibble alto `0xE5[7:4]` aloja la parte **baja** `dig_H5[3:0]` y `0xE6` aloja la parte **alta** `dig_H5[11:4]`. Ambos son enteros en complemento a dos de 12 bits ($[-2048,\ +2047]$), por lo que tras ensamblar la palabra sin signo de 12 bits $u_{12} \in [0,\ 4095]$ es indispensable aplicar extensión de signo desde el bit 11 antes de almacenarla en un `int16_t`:

$$
\begin{aligned}
u_{H4} &= (\text{reg}[\texttt{0xE4}] \cdot 16) + (\text{reg}[\texttt{0xE5}] \bmod 16), &\qquad \texttt{dig\_H4} &= \begin{cases} u_{H4} - 4096, & \text{si } u_{H4} \ge 2048 \\ u_{H4}, & \text{si } u_{H4} < 2048 \end{cases} \\
u_{H5} &= (\text{reg}[\texttt{0xE6}] \cdot 16) + \left\lfloor \frac{\text{reg}[\texttt{0xE5}]}{16} \right\rfloor, &\qquad \texttt{dig\_H5} &= \begin{cases} u_{H5} - 4096, & \text{si } u_{H5} \ge 2048 \\ u_{H5}, & \text{si } u_{H5} < 2048 \end{cases}
\end{aligned}
\tag{10.8}
$$

donde $\text{reg}[\cdot] \in \{0,\dots,255\}$ representa el byte sin signo leído del registro indicado, y `dig_H4`, `dig_H5` quedan expresados como enteros con signo en cuentas de calibración. Omitir la extensión de signo cuando `dig_H5 < 0` convierte un pequeño coeficiente negativo (por ejemplo, $-35$, codificado como `0xFDD`) en $+4061$, saturando la humedad compensada a $0{,}00$ % HR.

De la lectura en ráfaga `0xF7`–`0xFE` se ensamblan tres enteros positivos almacenados en variables de 32 bits con signo (`int32_t`): `adc_P` de 20 bits (`(press_msb << 12) | (press_lsb << 4) | (press_xlsb >> 4)`), `adc_T` de 20 bits (`(temp_msb << 12) | (temp_lsb << 4) | (temp_xlsb >> 4)`) y `adc_H` de 16 bits (`(hum_msb << 8) | hum_lsb`). Las fórmulas polinómicas subyacentes (**F03**, Sección 4.2.3, pp. 25–26, contrastadas con el modelo continuo del Apéndice 8.1, p. 49) se ejecutan obligatoriamente comenzando por la temperatura:

1. **Compensación cuadrática de temperatura (32 bits) y generación de `t_fine`:** modela la no linealidad térmica de segundo orden del elemento sensor respecto de `dig_T1` y sintetiza la variable global o de contexto `t_fine` (`int32_t`), cuya escala equivale a $5120\ \text{cuentas/°C}$ ($\approx 0{,}000195\ \text{°C/cuenta}$):

$$
\begin{aligned}
v_{1,T} &= \left\lfloor \frac{\left(\lfloor \texttt{adc\_T} / 2^3 \rfloor - 2\,\texttt{dig\_T1}\right) \cdot \texttt{dig\_T2}}{2^{11}} \right\rfloor \\
v_{2,T} &= \left\lfloor \frac{\left\lfloor \frac{\left(\lfloor \texttt{adc\_T} / 2^4 \rfloor - \texttt{dig\_T1}\right)^2}{2^{12}} \right\rfloor \cdot \texttt{dig\_T3}}{2^{14}} \right\rfloor \\
\texttt{t\_fine} &= v_{1,T} + v_{2,T}, \qquad T_{\text{centi}} = \left\lfloor \frac{5 \cdot \texttt{t\_fine} + 128}{2^8} \right\rfloor, \qquad T = \frac{T_{\text{centi}}}{100}
\end{aligned}
\tag{10.9}
$$

donde:

- $v_{1,T}$ y $v_{2,T}$ son los términos lineal y cuadrático intermedios de 32 bits con signo (`var1` y `var2` en el código rev. 1.1 de **F03**), en cuentas internas;
- `t_fine` es la temperatura interna de alta resolución que alimenta las rutinas de presión y humedad (centrada en $\texttt{t\_fine} = 128\,000$ a $25{,}00$ °C y $\texttt{t\_fine} = 76\,800$ a $15{,}00$ °C);
- $T_{\text{centi}}$ es el entero devuelto por `BME280_compensate_T_int32` en centésimas de grado Celsius (resolución de $0{,}01$ °C, con suma de $+128$ para redondeo al entero más próximo antes de dividir por $256 = 2^8$, de modo que $5 / 256 \cdot 100 = 1 / 51{,}2$, es decir, $\texttt{t\_fine} / 5120$);
- $T$ es la temperatura compensada del sensor, en °C (recordando la Nota 7 de **F03**, p. 12: refleja el equilibrio térmico del dado y de la PCB).

2. **Compensación barométrica en punto fijo de 64 bits (`Q24.8`):** la membrana piezoresistiva de presión presenta sensibilidad y *offset* fuertemente dependientes de la temperatura ($\Delta \tau_P = \texttt{t\_fine} - 128\,000$, referido a 25 °C) y curvatura de segundo orden con la presión. Aunque **F03** ofrece en el Apéndice 8.2 (p. 50) una variante recortada a 32 bits para microcontroladores de 8 bits, advierte que introduce un ruido de cuantificación típico de $\sim 1$ Pa ($1\sigma$), degradando los $0{,}2$ Pa RMS alcanzables con filtro IIR. En arquitecturas de 32 bits como el núcleo Xtensa LX7 del ESP32-S3, que soporta nativamente enteros de 64 bits (`int64_t`) mediante pares de registros, debe utilizarse siempre la formulación exacta de 64 bits de la Sección 4.2.3 (**F03**, p. 25), cuya salida $P_{\text{Q24.8}}$ (`uint32_t`) codifica 24 bits enteros y 8 bits fraccionarios ($1\ \text{LSB} = 1/256\ \text{Pa} \approx 0{,}0039\ \text{Pa}$):

$$
P = \frac{P_{\text{Q24.8}}}{256}\ \text{Pa} = \frac{P_{\text{Q24.8}}}{25\,600}\ \text{hPa}
\tag{10.10}
$$

donde $P_{\text{Q24.8}}$ es el entero sin signo devuelto por `BME280_compensate_P_int64` (protegido contra división por cero si `dig_P1 == 0` o memoria corrupta hace `var1 == 0`), y $P$ es la presión barométrica absoluta compensada en Pa o hPa ($1\ \text{hPa} = 100\ \text{Pa}$).

3. **Compensación higrométrica en punto fijo de 32 bits (`Q22.10`):** corrige la deriva térmica de *offset* y ganancia en torno a 15 °C ($\Delta \tau_H = \texttt{t\_fine} - 76\,800$) y la no linealidad capacitiva controlada por `dig_H1`, saturando el acumulador intermedio al intervalo físico $[0,\ 419\,430\,400]$ (dado que $419\,430\,400 / 2^{12} = 102\,400 = 100{,}000 \times 2^{10}$) antes de entregar un `uint32_t` en formato `Q22.10` (22 bits enteros y 10 fraccionarios, $1\ \text{LSB} = 1/1024\ \%\text{ HR} \approx 0{,}00098\ \%\text{ HR}$):

$$
RH = \frac{RH_{\text{Q22.10}}}{1024}\ \%\text{ HR}
\tag{10.11}
$$

donde $RH_{\text{Q22.10}}$ es la salida de `bme280_compensate_H_int32` y $RH \in [0,\ 100]$ es la humedad relativa compensada, en % HR. Como documenta la Tabla 15 de **F03** (p. 24), en un núcleo de 32 bits sin unidad de coma flotante de doble precisión en hardware (el ESP32-S3 solo dispone de FPU de precisión simple `float` de 32 bits, por lo que `double` de 64 bits se emula por software), la compensación entera requiere del orden de decenas a centenares de ciclos de reloj ($\sim 46$ ciclos para $T$, $\sim 83$ para $RH$ y $\sim 1400$ para $P$ en 64 bits sobre Cortex-M3) frente a más de $10\,700$ ciclos totales en `double` emulado, garantizando determinismo temporal estricto y ausencia de errores de redondeo dependientes del compilador.

### 10.2.4 Máquina de estados, conversión de 20 bits y polinomio CRC-8 del `AHT20`

A diferencia del `BME280`, el sensor `AHT20` ejecuta la linealización y compensación térmica internamente en su propio ASIC calibrado en fábrica, exponiendo en la dirección I2C fija `0x38` un protocolo orientado a comandos y estado (**F05**, Secciones 5.3–5.5, pp. 8–9):

1. **Estabilización y verificación única de calibración al encender:** tras aplicar $V_{DD}$ y esperar 40 ms (**F05**, Sección 5.4, Paso 1, p. 8), el maestro solicita el byte de estado enviando el comando `0x71` (o realizando una lectura directa de 1 byte en `0x38`) y comprueba el bit de habilitación de calibración `Bit[3]` (`CAL Enable`, máscara `0x08`; **F05**, Tabla 10, p. 8). Si `Bit[3] == 0`, debe emitirse el comando de inicialización de tres bytes `[0xBE, 0x08, 0x00]` y aguardar 10 ms (de ser necesario un reinicio lógico completo sin cortar energía, el comando de un byte `0xBA` ejecuta un *soft reset* en $\le 20$ ms; **F05**, Sección 5.5, p. 9).
2. **Disparo de medición y sondeo de `Busy`:** cada adquisición se inicia transmitiendo la trama de tres bytes `[0xAC, 0x33, 0x00]` (**F05**, Sección 5.4, Paso 2, p. 8), durante la cual el sensor consume típicamente $I_{DD,\text{meas}} = 23\ \mu$A ($0{,}07$ mW a 3,3 V; **F05**, Tabla 2, p. 2). Transcurridos 80 ms de espera no bloqueante (`vTaskDelay`), el maestro lee 7 bytes consecutivos $B_0, B_1, \dots, B_6$. Si el bit `Bit[7]` de $B_0$ (`Busy indication`, máscara `0x80`; **F05**, Tabla 10, p. 8) permanece en `1`, la conversión sigue en curso y debe repetirse la espera acotada; cuando `Bit[7] == 0`, el sensor ha retornado automáticamente a estado durmiente ($I_{DD,\text{dorm}} \le 0{,}25\ \mu$A máx.; **F05**, Tabla 2, p. 2) y los bytes $B_1 \dots B_5$ contienen las dos palabras crudas sin signo de 20 bits $S_{RH}$ y $S_T$ compartiendo el byte central $B_3$:

$$
S_{RH} = B_1 \cdot 2^{12} + B_2 \cdot 2^4 + \left\lfloor \frac{B_3}{16} \right\rfloor, \qquad S_T = (B_3 \bmod 16) \cdot 2^{16} + B_4 \cdot 2^8 + B_5
\tag{10.12}
$$

donde $B_1, \dots, B_5 \in \{0, \dots, 255\}$ son los bytes recibidos por `SDA` tras el byte de estado $B_0$, y $S_{RH}, S_T \in [0,\ 2^{20}-1]$ ($0 \le S < 1\,048\,576$) son las señales digitales calibradas de humedad relativa y temperatura (**F05**, diagrama de trama de la Sección 5.4, p. 8).

Las ecuaciones oficiales de transformación física (**F05**, Secciones 6.1 y 6.2, p. 9) y sus formulaciones equivalentes exactas en punto fijo de 32/64 bits con redondeo al centésimo de unidad son:

$$
RH = \frac{S_{RH}}{2^{20}} \cdot 100\ \%\text{ HR}, \qquad RH_{\text{centi}} = \left\lfloor \frac{10\,000 \cdot S_{RH} + 2^{19}}{2^{20}} \right\rfloor
\tag{10.13}
$$

$$
T = \frac{S_T}{2^{20}} \cdot 200 - 50\ \text{°C}, \qquad T_{\text{centi}} = \left\lfloor \frac{20\,000 \cdot S_T + 2^{19}}{2^{20}} \right\rfloor - 5000
\tag{10.14}
$$

donde:

- $RH$ es la humedad relativa medida, en % HR (resolución típica $100 / 2^{20} \approx 0{,}000095$ % HR digital, especificada como $0{,}024$ % HR efectiva con error típico de $\pm 2$ % HR a 25 °C entre 20 % y 80 % HR; **F05**, Tabla 1 y Fig. 2, p. 2);
- $T$ es la temperatura ambiente medida, en °C (resolución especificada de $0{,}01$ °C con exactitud típica de $\pm 0{,}3$ °C entre 20 y 60 °C; **F05**, Tabla 3 y Fig. 3, p. 2);
- $RH_{\text{centi}}$ y $T_{\text{centi}}$ expresan ambas magnitudes en centésimas enteras (`0,01 % HR` y `0,01 °C`), utilizando un entero de 64 bits sin signo (`uint64_t`) en el numerador dado que $20\,000 \times (2^{20}-1) \approx 2{,}097 \times 10^{10} > 2^{32}-1$.

Para impedir que la disipación interna eleve la temperatura propia del dado por encima de $0{,}1$ °C —lo que a 25 °C sesgaría también la humedad relativa local en torno a $-0{,}6$ % HR por psicrometría—, la Sección 2.4 de **F05** (p. 5) impone que **el tiempo activo del `AHT20` no supere el 10 % del periodo de medición**, recomendando adquirir como máximo una muestra cada $2$ s (a $T_{\text{meas}} = 2$ s, el ciclo activo de 80 ms representa el 4 %, y el consumo medio desciende a $3{,}3\ \mu$W o $1{,}0\ \mu$A a 3,3 V; **F05**, Tabla 2, p. 2).

Finalmente, cuando el maestro envía `ACK` tras el sexto byte ($B_5$), el `AHT20` transmite el séptimo byte $B_6$ con la suma de verificación **CRC-8** calculada sobre los 6 bytes precedentes ($B_0 \dots B_5$), tras el cual el maestro cierra la lectura con `NACK` y `STOP` (**F05**, Sección 5.4, Paso 4 y diagrama de lectura, p. 8). El código cíclico opera sobre el cuerpo finito $\text{GF}(2)$ con registro inicializado en semilla no nula $C_{\text{init}} = \texttt{0xFF}$ (que permite detectar tramas espurias compuestas íntegramente por ceros cuando `SDA` queda retenida a masa), desplazamiento por el bit más significativo (*MSB-first*), sin inversión ni `XOR` de salida, y polinomio generador:

$$
G(x) = x^8 + x^5 + x^4 + 1 \quad (\text{máscara truncada } \texttt{0x31})
\tag{10.15}
$$

Representando los 6 bytes de datos como el polinomio binario $M(x)$ de grado $\le 47$, el residuo transmitido en $B_6$ cumple sobre $\text{GF}(2)[x]$:

$$
\text{CRC}(M) = \left[\left(M(x) + \sum_{i=0}^{7} x^{40+i}\right) \cdot x^8\right] \bmod G(x)
\tag{10.16}
$$

Por la linealidad de la división polinómica en $\text{GF}(2)$, procesar secuencialmente los 7 bytes completos $[B_0, B_1, B_2, B_3, B_4, B_5, B_6]$ con el mismo algoritmo arroja idénticamente el residuo **`0x00`** si y solo si $B_6 = \text{CRC}(B_0 \dots B_5)$. Con distancia de Hamming $d_{\min} = 4$ para tramas de 48 bits de carga útil, este polinomio detecta el 100 % de errores de 1, 2 y 3 bits, todos los errores de número impar de bits y cualquier ráfaga contigua de ruido electromagnético de hasta 8 bits de longitud, evitando que un pulso inducido en `SDA` o una lectura `0xFF` con línea abierta corrompa silenciosamente el lazo de control climático.

---

## 10.3 Implementación práctica paso a paso

### 10.3.1 Asignación de pines e interconexión de hardware con ESP32-S3

La Tabla 10.3 detalla el esquema eléctrico de interconexión para una placa industrial de 3,30 V donde el `BME280` (en dirección `0x76`) y el `AHT20` (`0x38`) comparten el puerto `I2C_NUM_0` del ESP32-S3 utilizando pines libres de *strapping* y fuera del bus de memoria Flash/PSRAM (Secciones 1.2.5 y 2.2.1).

**Tabla 10.3 — Mapa de interconexión eléctrica del bus I2C ambiental compartido (`VDD = VDDIO = 3,30 V`).**

| Señal funcional | Pin `ESP32-S3` sugerido | Pin `BME280` (LGA-8, **F03** p. 38) | Pin `AHT20` (SMD-6, **F05** p. 6) | Componentes pasivos y reglas de trazado |
|---|---|---|---|---|
| Alimentación analógica / principal (`3V3_SENS`) | Riel regulado `3V3` | Pin 8 (`VDD`) | Pin 2 (`VDD`) | $C_1 = 100$ nF X7R junto al pin 8 del `BME280`; $C_3 = 100$ nF X7R junto al pin 2 del `AHT20`. Encendido simultáneo con `VDDIO` |
| Alimentación de interfaz digital | Riel regulado `3V3` | Pin 6 (`VDDIO`) y Pin 2 (`CSB`) | Unido internamente a `VDD` | $C_2 = 100$ nF X7R junto al pin 6 del `BME280`. Unión directa `CSB`–`VDDIO` obligatoria para fijar modo I2C |
| Referencia de masa (`GND`) | Plano continuo `GND` | Pines 1 y 7 (`GND`) | Pin 5 (`GND`) | Retorno directo por vía local al plano L2 `GND`; ranura de fresado térmico alrededor del `AHT20` (**F05**, Fig. 10/14, p. 5) |
| Reloj serie (`I2C_SCL`) | `GPIO8` (`RTC_GPIO8`) | Pin 4 (`SCK`) | Pin 3 (`SCL`) | Resistencia externa $R_p$ a `3V3_SENS` ($2{,}2\ \text{k}\Omega$ para 400 kHz en PCB; $3{,}3\ \text{k}\Omega$ para 100 kHz con cable $\le 200$ pF) |
| Datos serie (`I2C_SDA`) | `GPIO9` (`RTC_GPIO9`) | Pin 3 (`SDI`) | Pin 4 (`SDA`) | Resistencia externa $R_p$ idéntica a `3V3_SENS`; separar de `SCL` intercalando guarda de `GND` o `VDD` (**F05**, Sección 2.7; **F21**, Sección 7.5) |
| Selección de dirección / no conectados | — | Pin 5 (`SDO`) directo a `GND` (`0x76`) | Pines 1 y 6 (`NC`) suspendidos | Prohibido dejar `SDO` flotante en `BME280` (**F03**, p. 33); dejar pines 1 y 6 del `AHT20` sin conexión eléctrica (**F05**, Tabla 5, p. 6) |

*Advertencia geométrica de huella:* la numeración de pines del `BME280` gira en **sentido horario** en vista superior (*top view*), al revés de la convención JEDEC antihoraria habitual en encapsulados QFN/SOIC (**F03**, Nota de Fig. 16, p. 38). Invertir la huella en el CAD conecta alimentación sobre interfaz y destruye el sensor al primer encendido.

### 10.3.2 Controlador completo en C sobre ESP-IDF v6.1.1 (`driver/i2c_master.h`)

El siguiente módulo en C99 utiliza exclusivamente el nuevo controlador `i2c_master` orientado a bus y dispositivos de ESP-IDF v6.1.1 (**F19**), evitando la API heredada `driver/i2c.h`. Obsérvense cinco salvaguardas de grado industrial integradas en el código:

1. Se deshabilitan los *pull-ups* débiles internos (`enable_internal_pullup = false`) delegando la subida a las resistencias externas calculadas con la Ec. (10.2), y se activa el filtro antirrebotes de hardware con `glitch_ignore_cnt = 7` (**F08**, p. 988; **F19**).
2. En `bme280_init()` se verifica `chip_id == 0x60` (reportando explícitamente error de componente incompatible si se detecta `0x58` de un `BMP280`), se emite el reinicio por software `0xB6` en `0xE0` y se espera a que el bit `im_update[0]` (`status` `0xF3`) caiga a `0` antes de leer la NVM (**F03**, Tabla 21, p. 28).
3. El desempaquetado de `dig_H4` y `dig_H5` implementa la extensión de signo exacta de 12 a 16 bits sin depender de desplazamientos aritméticos indefinidos sobre tipos con signo negativos.
4. La configuración se escribe en orden estricto: `config` (`0xF5`) estando en *sleep mode*, luego `ctrl_hum` (`0xF2`) y finalmente `ctrl_meas` (`0xF4`) para disparar el modo forzado y hacer efectivo `osrs_h`.
5. Las funciones de compensación mantienen `t_fine` encapsulada dentro de la estructura de instancia `bme280_dev_t` (eliminando la variable global no reentrante del ejemplo de **F03**, lo que permite manejar dos `BME280` en `0x76` y `0x77` sin condiciones de carrera en FreeRTOS), y el lector del `AHT20` descarta toda muestra cuyo CRC-8 difiera del byte recibido.

```c
/*
 * env_sensors_i2c.c — Integración industrial de BME280 y AHT20 en bus I2C compartido
 * Plataforma: ESP32-S3 | ESP-IDF v6.1.1 (driver/i2c_master.h)
 * Suposiciones de hardware:
 *   - VDD = VDDIO = 3.30 V común y continuo; desacoplo de 100 nF en cada pin de potencia.
 *   - Resistencias externas Rp instaladas en SDA y SCL hacia VDD (p. ej. 2.2 kOhm a 400 kHz
 *     en PCB corta o 3.3 kOhm a 100 kHz con sonda cableada <= 180 pF).
 *   - BME280 con CSB unido a VDDIO y SDO unido a GND (0x76).
 */

#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/i2c_master.h"

static const char *TAG = "ENV_I2C";

/* Direcciones I2C de 7 bits (F03 Sec. 6.2; F05 Sec. 5.3) */
#define BME280_I2C_ADDR_PRIM       0x76
#define BME280_I2C_ADDR_SEC        0x77
#define AHT20_I2C_ADDR             0x38

/* Mapa de registros del BME280 (F03 Tabla 18, p. 27) */
#define BME280_REG_CALIB_00        0x88
#define BME280_REG_CALIB_25        0xA1
#define BME280_REG_CHIP_ID         0xD0
#define BME280_REG_RESET           0xE0
#define BME280_REG_CALIB_26        0xE1
#define BME280_REG_CTRL_HUM        0xF2
#define BME280_REG_STATUS          0xF3
#define BME280_REG_CTRL_MEAS       0xF4
#define BME280_REG_CONFIG          0xF5
#define BME280_REG_PRESS_MSB       0xF7

#define BME280_CHIP_ID_VAL         0x60
#define BMP280_CHIP_ID_MP          0x58
#define BME280_SOFT_RESET_CMD      0xB6
#define BME280_STATUS_MEASURING    (1U << 3)
#define BME280_STATUS_IM_UPDATE    (1U << 0)

/* Coeficientes de fábrica en NVM del BME280 (F03 Tabla 16, pp. 24-25) */
typedef struct {
    uint16_t dig_T1;
    int16_t  dig_T2;
    int16_t  dig_T3;
    uint16_t dig_P1;
    int16_t  dig_P2;
    int16_t  dig_P3;
    int16_t  dig_P4;
    int16_t  dig_P5;
    int16_t  dig_P6;
    int16_t  dig_P7;
    int16_t  dig_P8;
    int16_t  dig_P9;
    uint8_t  dig_H1;
    int16_t  dig_H2;
    uint8_t  dig_H3;
    int16_t  dig_H4;
    int16_t  dig_H5;
    int8_t   dig_H6;
} bme280_calib_t;

typedef struct {
    i2c_master_dev_handle_t dev;
    bme280_calib_t          calib;
    int32_t                 t_fine;      /* Variable térmica por instancia (reentrante) */
    uint8_t                 osrs_t_code; /* 0..5 (0=skip, 1=x1, 2=x2, 3=x4, 4=x8, 5=x16) */
    uint8_t                 osrs_p_code;
    uint8_t                 osrs_h_code;
} bme280_dev_t;

typedef struct {
    int32_t  temp_centi_c;   /* 0.01 °C (ej. 2333 -> 23.33 °C) */
    uint32_t press_q24_8_pa; /* Pa en Q24.8 (dividir entre 256.0 para Pa o 25600.0 para hPa) */
    uint32_t hum_q22_10_rh;  /* %HR en Q22.10 (dividir entre 1024.0 para %HR) */
} bme280_sample_t;

typedef struct {
    int32_t  temp_centi_c;   /* 0.01 °C */
    uint32_t hum_centi_rh;   /* 0.01 %HR */
    uint8_t  status_raw;
    uint8_t  crc_rx;
} aht20_sample_t;

/* Extensión determinista de signo desde entero sin signo de 12 bits a int16_t */
static inline int16_t sign_extend_12bit(uint16_t u12)
{
    u12 &= 0x0FFFU;
    return (u12 & 0x0800U) ? (int16_t)((int32_t)u12 - 4096) : (int16_t)u12;
}

static esp_err_t bme280_write_reg(bme280_dev_t *ctx, uint8_t reg, uint8_t val)
{
    uint8_t buf[2] = { reg, val };
    return i2c_master_transmit(ctx->dev, buf, sizeof(buf), 50);
}

static esp_err_t bme280_read_regs(bme280_dev_t *ctx, uint8_t start_reg, uint8_t *dst, size_t len)
{
    return i2c_master_transmit_receive(ctx->dev, &start_reg, 1, dst, len, 50);
}

/* Compensación exacta en punto fijo rev. 1.1 (F03 Sección 4.2.3, pp. 25-26) */
static int32_t bme280_compensate_T_int32(bme280_dev_t *ctx, int32_t adc_T)
{
    const bme280_calib_t *c = &ctx->calib;
    int32_t var1 = ((((adc_T >> 3) - ((int32_t)c->dig_T1 << 1))) * ((int32_t)c->dig_T2)) >> 11;
    int32_t diff = (adc_T >> 4) - ((int32_t)c->dig_T1);
    int32_t var2 = (((diff * diff) >> 12) * ((int32_t)c->dig_T3)) >> 14;
    ctx->t_fine = var1 + var2;
    return (ctx->t_fine * 5 + 128) >> 8;
}

static uint32_t bme280_compensate_P_int64(const bme280_dev_t *ctx, int32_t adc_P)
{
    const bme280_calib_t *c = &ctx->calib;
    int64_t var1 = ((int64_t)ctx->t_fine) - 128000;
    int64_t var2 = var1 * var1 * (int64_t)c->dig_P6;
    var2 = var2 + ((var1 * (int64_t)c->dig_P5) << 17);
    var2 = var2 + (((int64_t)c->dig_P4) << 35);
    var1 = ((var1 * var1 * (int64_t)c->dig_P3) >> 8) + ((var1 * (int64_t)c->dig_P2) << 12);
    var1 = (((((int64_t)1) << 47) + var1) * ((int64_t)c->dig_P1)) >> 33;
    if (var1 == 0) {
        return 0; /* Evita excepción de división por cero si NVM inválida */
    }
    int64_t p = 1048576 - adc_P;
    p = (((p << 31) - var2) * 3125) / var1;
    var1 = (((int64_t)c->dig_P9) * (p >> 13) * (p >> 13)) >> 25;
    var2 = (((int64_t)c->dig_P8) * p) >> 19;
    p = ((p + var1 + var2) >> 8) + (((int64_t)c->dig_P7) << 4);
    return (uint32_t)p;
}

static uint32_t bme280_compensate_H_int32(const bme280_dev_t *ctx, int32_t adc_H)
{
    const bme280_calib_t *c = &ctx->calib;
    int32_t v_x1 = ctx->t_fine - ((int32_t)76800);
    v_x1 = (((((adc_H << 14) - (((int32_t)c->dig_H4) << 20) -
               (((int32_t)c->dig_H5) * v_x1)) + ((int32_t)16384)) >> 15) *
            (((((((v_x1 * ((int32_t)c->dig_H6)) >> 10) *
                 (((v_x1 * ((int32_t)c->dig_H3)) >> 11) + ((int32_t)32768))) >> 10) +
               ((int32_t)2097152)) * ((int32_t)c->dig_H2) + 8192) >> 14));
    v_x1 = v_x1 - (((((v_x1 >> 15) * (v_x1 >> 15)) >> 7) * ((int32_t)c->dig_H1)) >> 4);
    v_x1 = (v_x1 < 0) ? 0 : v_x1;
    v_x1 = (v_x1 > 419430400) ? 419430400 : v_x1;
    return (uint32_t)(v_x1 >> 12);
}

/* Inicialización, verificación de chip_id y carga de calibración NVM del BME280 */
esp_err_t bme280_init(i2c_master_bus_handle_t bus, uint8_t addr_7bit, uint32_t scl_hz,
                      uint8_t osrs_t, uint8_t osrs_p, uint8_t osrs_h, uint8_t iir_filter,
                      bme280_dev_t *out_ctx)
{
    memset(out_ctx, 0, sizeof(*out_ctx));
    i2c_device_config_t dev_cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address  = addr_7bit,
        .scl_speed_hz    = scl_hz,
    };
    ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &dev_cfg, &out_ctx->dev));

    uint8_t chip_id = 0;
    esp_err_t err = bme280_read_regs(out_ctx, BME280_REG_CHIP_ID, &chip_id, 1);
    if (err != ESP_OK) {
        return err;
    }
    if (chip_id != BME280_CHIP_ID_VAL) {
        ESP_LOGE(TAG, "ID inesperado en 0x%02X: 0x%02X (%s)", addr_7bit, chip_id,
                 (chip_id == BMP280_CHIP_ID_MP) ? "detectado BMP280 sin humedad" : "desconocido");
        return ESP_ERR_INVALID_VERSION;
    }

    /* Soft reset (0xB6) y espera a que concluya la copia NVM (im_update == 0, t_startup <= 2 ms) */
    err = bme280_write_reg(out_ctx, BME280_REG_RESET, BME280_SOFT_RESET_CMD);
    if (err != ESP_OK) {
        return err;
    }
    vTaskDelay(pdMS_TO_TICKS(5));

    uint8_t status = BME280_STATUS_IM_UPDATE;
    for (int i = 0; i < 10; ++i) {
        err = bme280_read_regs(out_ctx, BME280_REG_STATUS, &status, 1);
        if (err == ESP_OK && (status & BME280_STATUS_IM_UPDATE) == 0) {
            break;
        }
        vTaskDelay(pdMS_TO_TICKS(2));
    }
    if ((status & BME280_STATUS_IM_UPDATE) != 0) {
        return ESP_ERR_TIMEOUT;
    }

    /* Lectura de calib00..calib23 (0x88..0x9F, 24 bytes), dig_H1 (0xA1) y calib26..32 (0xE1..0xE7) */
    uint8_t tp_raw[24] = {0};
    uint8_t h1_raw = 0;
    uint8_t h_raw[7] = {0};
    if ((err = bme280_read_regs(out_ctx, BME280_REG_CALIB_00, tp_raw, sizeof(tp_raw))) != ESP_OK ||
        (err = bme280_read_regs(out_ctx, BME280_REG_CALIB_25, &h1_raw, 1)) != ESP_OK ||
        (err = bme280_read_regs(out_ctx, BME280_REG_CALIB_26, h_raw, sizeof(h_raw))) != ESP_OK) {
        return err;
    }

    bme280_calib_t *c = &out_ctx->calib;
    c->dig_T1 = (uint16_t)((tp_raw[1] << 8) | tp_raw[0]);
    c->dig_T2 = (int16_t)((tp_raw[3] << 8)  | tp_raw[2]);
    c->dig_T3 = (int16_t)((tp_raw[5] << 8)  | tp_raw[4]);
    c->dig_P1 = (uint16_t)((tp_raw[7] << 8) | tp_raw[6]);
    c->dig_P2 = (int16_t)((tp_raw[9] << 8)  | tp_raw[8]);
    c->dig_P3 = (int16_t)((tp_raw[11] << 8) | tp_raw[10]);
    c->dig_P4 = (int16_t)((tp_raw[13] << 8) | tp_raw[12]);
    c->dig_P5 = (int16_t)((tp_raw[15] << 8) | tp_raw[14]);
    c->dig_P6 = (int16_t)((tp_raw[17] << 8) | tp_raw[16]);
    c->dig_P7 = (int16_t)((tp_raw[19] << 8) | tp_raw[18]);
    c->dig_P8 = (int16_t)((tp_raw[21] << 8) | tp_raw[20]);
    c->dig_P9 = (int16_t)((tp_raw[23] << 8) | tp_raw[22]);

    c->dig_H1 = h1_raw;
    c->dig_H2 = (int16_t)((h_raw[1] << 8) | h_raw[0]);
    c->dig_H3 = h_raw[2];
    c->dig_H4 = sign_extend_12bit((uint16_t)(((uint16_t)h_raw[3] << 4) | (h_raw[4] & 0x0FU)));
    c->dig_H5 = sign_extend_12bit((uint16_t)(((uint16_t)h_raw[5] << 4) | ((h_raw[4] >> 4) & 0x0FU)));
    c->dig_H6 = (int8_t)h_raw[6];

    if (c->dig_T1 == 0 || c->dig_P1 == 0) {
        return ESP_ERR_INVALID_CRC; /* Coeficientes de escala nulos (código 20 del selftest F03) */
    }

    out_ctx->osrs_t_code = osrs_t & 0x07U;
    out_ctx->osrs_p_code = osrs_p & 0x07U;
    out_ctx->osrs_h_code = osrs_h & 0x07U;

    /* Estando en sleep mode tras el reset, configurar config (0xF5) con spi3w_en = 0 */
    return bme280_write_reg(out_ctx, BME280_REG_CONFIG, (uint8_t)((iir_filter & 0x07U) << 2));
}

/* Cota superior t_measure,max en ms según Ec. (10.6) (F03 Sección 9.1, p. 51) */
static uint32_t bme280_calc_t_meas_max_ms(uint8_t ot, uint8_t op, uint8_t oh)
{
    static const uint8_t mult[8] = { 0, 1, 2, 4, 8, 16, 16, 16 };
    /* Trabajamos en milésimas de milisegundo (microsegundos) para evitar punto flotante */
    uint32_t t_us = 1250U;
    if (ot > 0) { t_us += 2300U * mult[ot & 7U]; }
    if (op > 0) { t_us += 2300U * mult[op & 7U] + 575U; }
    if (oh > 0) { t_us += 2300U * mult[oh & 7U] + 575U; }
    return (t_us + 999U) / 1000U + 2U; /* Redondeo al techo en ms + 2 ms de guarda */
}

/* Disparo en modo forzado y lectura atómica en ráfaga de 8 bytes (0xF7..0xFE) */
esp_err_t bme280_read_forced(bme280_dev_t *ctx, bme280_sample_t *out)
{
    /* Orden obligatorio (F03 Sec. 5.4.3): escribir ctrl_hum (0xF2) ANTES de ctrl_meas (0xF4) */
    esp_err_t err = bme280_write_reg(ctx, BME280_REG_CTRL_HUM, ctx->osrs_h_code);
    if (err != ESP_OK) {
        return err;
    }
    uint8_t ctrl_meas = (uint8_t)((ctx->osrs_t_code << 5) | (ctx->osrs_p_code << 2) | 0x01U);
    err = bme280_write_reg(ctx, BME280_REG_CTRL_MEAS, ctrl_meas);
    if (err != ESP_OK) {
        return err;
    }

    uint32_t wait_ms = bme280_calc_t_meas_max_ms(ctx->osrs_t_code, ctx->osrs_p_code, ctx->osrs_h_code);
    vTaskDelay(pdMS_TO_TICKS(wait_ms));

    uint8_t status = BME280_STATUS_MEASURING;
    for (int retry = 0; retry < 5; ++retry) {
        err = bme280_read_regs(ctx, BME280_REG_STATUS, &status, 1);
        if (err == ESP_OK && (status & BME280_STATUS_MEASURING) == 0) {
            break;
        }
        vTaskDelay(pdMS_TO_TICKS(2));
    }
    if ((status & BME280_STATUS_MEASURING) != 0) {
        return ESP_ERR_TIMEOUT;
    }

    /* Ráfaga única 0xF7..0xFE para garantizar consistencia por shadowing (F03 Sec. 4.1) */
    uint8_t burst[8] = {0};
    err = bme280_read_regs(ctx, BME280_REG_PRESS_MSB, burst, sizeof(burst));
    if (err != ESP_OK) {
        return err;
    }

    int32_t adc_P = ((int32_t)burst[0] << 12) | ((int32_t)burst[1] << 4) | ((int32_t)burst[2] >> 4);
    int32_t adc_T = ((int32_t)burst[3] << 12) | ((int32_t)burst[4] << 4) | ((int32_t)burst[5] >> 4);
    int32_t adc_H = ((int32_t)burst[6] << 8)  | ((int32_t)burst[7]);

    /* Detección de fallo de hilo de unión / MEMS recortado o canal omitido (F03 Sec. 10.4.2) */
    if (adc_T == 0x00000 || adc_T == 0xFFFFF || adc_T == 0x80000) {
        return ESP_ERR_INVALID_RESPONSE;
    }

    out->temp_centi_c   = bme280_compensate_T_int32(ctx, adc_T); /* Actualiza ctx->t_fine primero */
    out->press_q24_8_pa = bme280_compensate_P_int64(ctx, adc_P);
    out->hum_q22_10_rh  = bme280_compensate_H_int32(ctx, adc_H);
    return ESP_OK;
}

/* Cálculo de CRC-8 del AHT20: polinomio x^8 + x^5 + x^4 + 1 (0x31), semilla 0xFF (F05 p. 8) */
static uint8_t aht20_crc8(const uint8_t *data, size_t len)
{
    uint8_t crc = 0xFFU;
    for (size_t i = 0; i < len; ++i) {
        crc ^= data[i];
        for (int bit = 0; bit < 8; ++bit) {
            crc = (crc & 0x80U) ? (uint8_t)((crc << 1) ^ 0x31U) : (uint8_t)(crc << 1);
        }
    }
    return crc;
}

/* Inicialización del AHT20 tras el encendido (F05 Sección 5.4, Paso 1, p. 8) */
esp_err_t aht20_init(i2c_master_bus_handle_t bus, uint32_t scl_hz, i2c_master_dev_handle_t *out_dev)
{
    i2c_device_config_t dev_cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address  = AHT20_I2C_ADDR,
        .scl_speed_hz    = scl_hz,
    };
    ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &dev_cfg, out_dev));

    /* Espera obligatoria de 40 ms tras estabilizar VDD antes de enviar comandos */
    vTaskDelay(pdMS_TO_TICKS(40));

    uint8_t cmd_status = 0x71U;
    uint8_t status = 0;
    esp_err_t err = i2c_master_transmit_receive(*out_dev, &cmd_status, 1, &status, 1, 50);
    if (err != ESP_OK) {
        return err;
    }

    /* Verificar Bit[3] (CAL Enable == 1); si es 0, enviar 0xBE 0x08 0x00 y esperar 10 ms */
    if ((status & 0x08U) == 0) {
        const uint8_t cmd_init[3] = { 0xBEU, 0x08U, 0x00U };
        err = i2c_master_transmit(*out_dev, cmd_init, sizeof(cmd_init), 50);
        if (err != ESP_OK) {
            return err;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    return ESP_OK;
}

/* Adquisición del AHT20 con verificación Busy[7] y CRC-8 (llamar con periodo >= 2000 ms) */
esp_err_t aht20_read_checked(i2c_master_dev_handle_t dev, aht20_sample_t *out)
{
    const uint8_t cmd_trig[3] = { 0xACU, 0x33U, 0x00U };
    esp_err_t err = i2c_master_transmit(dev, cmd_trig, sizeof(cmd_trig), 50);
    if (err != ESP_OK) {
        return err;
    }

    vTaskDelay(pdMS_TO_TICKS(80)); /* Tiempo de conversión típico/nominal (F05 Sec. 5.4 Paso 3) */

    uint8_t frame[7] = {0};
    for (int poll = 0; poll < 5; ++poll) {
        err = i2c_master_receive(dev, frame, sizeof(frame), 50);
        if (err != ESP_OK) {
            return err;
        }
        if ((frame[0] & 0x80U) == 0) { /* Bit[7] == 0: conversión completada */
            break;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    if ((frame[0] & 0x80U) != 0) {
        return ESP_ERR_TIMEOUT;
    }

    uint8_t calc_crc = aht20_crc8(frame, 6);
    if (calc_crc != frame[6]) {
        ESP_LOGW(TAG, "Fallo CRC-8 en AHT20: calc=0x%02X, rx=0x%02X", calc_crc, frame[6]);
        return ESP_ERR_INVALID_CRC;
    }

    uint32_t s_rh = ((uint32_t)frame[1] << 12) | ((uint32_t)frame[2] << 4) | ((uint32_t)frame[3] >> 4);
    uint32_t s_t  = (((uint32_t)frame[3] & 0x0FU) << 16) | ((uint32_t)frame[4] << 8) | (uint32_t)frame[5];

    out->hum_centi_rh = (uint32_t)((((uint64_t)s_rh * 10000ULL) + 524288ULL) >> 20);
    out->temp_centi_c = (int32_t)((((uint64_t)s_t  * 20000ULL) + 524288ULL) >> 20) - 5000;
    out->status_raw   = frame[0];
    out->crc_rx       = frame[6];
    return ESP_OK;
}

/* Inicialización del bus maestro I2C compartido (ESP-IDF v6.1.1, F19) */
esp_err_t env_bus_init(i2c_port_num_t port, gpio_num_t sda_io, gpio_num_t scl_io,
                       i2c_master_bus_handle_t *out_bus)
{
    i2c_master_bus_config_t bus_cfg = {
        .i2c_port          = port,
        .sda_io_num        = sda_io,
        .scl_io_num        = scl_io,
        .clk_source        = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = false, /* Se exigen resistencias externas dedicadas */
    };
    return i2c_new_master_bus(&bus_cfg, out_bus);
}
```

### 10.3.3 Script reproducible de validación numérica en Python

Antes de compilar y grabar el firmware en el nodo, todo desarrollador embebido debe contrastar su implementación en punto fijo frente al modelo continuo de referencia en doble precisión (**F03**, Apéndice 8.1) y verificar con vectores conocidos el cálculo de CRC-8 del `AHT20`. El siguiente script autónomo ejecuta dicha auditoría bit a bit sin dependencias externas:

```python
"""Validación cruzada en punto fijo (BME280 rev. 1.1) y CRC-8 (AHT20) para el Capítulo 10."""
import math


def s12(u12):
    u12 &= 0xFFF
    return u12 - 0x1000 if (u12 & 0x800) else u12


def s32(val):
    val &= 0xFFFFFFFF
    return val - 0x100000000 if (val & 0x80000000) else val


def u32(val):
    return val & 0xFFFFFFFF


def s64(val):
    val &= 0xFFFFFFFFFFFFFFFF
    return val - (1 << 64) if (val & (1 << 63)) else val


def c_div_s64(num, den):
    q = abs(num) // abs(den)
    return -q if (num < 0) ^ (den < 0) else q


def unpack_dig_h4_h5(reg_e4, reg_e5, reg_e6):
    h4 = s12(((reg_e4 & 0xFF) << 4) | (reg_e5 & 0x0F))
    h5 = s12(((reg_e6 & 0xFF) << 4) | ((reg_e5 >> 4) & 0x0F))
    return h4, h5


def bme280_compensate_fixed(adc_t, adc_p, adc_h, c):
    var1_t = s32((((adc_t >> 3) - (c["dig_T1"] << 1)) * c["dig_T2"]) >> 11)
    diff_t = (adc_t >> 4) - c["dig_T1"]
    var2_t = s32((((diff_t * diff_t) >> 12) * c["dig_T3"]) >> 14)
    t_fine = s32(var1_t + var2_t)
    t_centi = s32((t_fine * 5 + 128) >> 8)

    var1 = s64(t_fine) - 128000
    var2 = s64(var1 * var1 * c["dig_P6"])
    var2 = s64(var2 + ((var1 * c["dig_P5"]) << 17))
    var2 = s64(var2 + (c["dig_P4"] << 35))
    var1 = s64(((var1 * var1 * c["dig_P3"]) >> 8) + ((var1 * c["dig_P2"]) << 12))
    var1 = s64((((1 << 47) + var1) * c["dig_P1"]) >> 33)
    p = s64(1048576 - adc_p)
    p = c_div_s64(((p << 31) - var2) * 3125, var1)
    var1 = s64((c["dig_P9"] * (p >> 13) * (p >> 13)) >> 25)
    var2 = s64((c["dig_P8"] * p) >> 19)
    p_q24_8 = u32(((p + var1 + var2) >> 8) + (c["dig_P7"] << 4))

    vx = s32(t_fine - 76800)
    p1 = (((adc_h << 14) - (c["dig_H4"] << 20) - (c["dig_H5"] * vx)) + 16384) >> 15
    i1 = (vx * c["dig_H6"]) >> 10
    i2 = ((vx * c["dig_H3"]) >> 11) + 32768
    p2 = (((((i1 * i2) >> 10) + 2097152) * c["dig_H2"]) + 8192) >> 14
    vx = s32(p1 * p2)
    vx = s32(vx - (((((vx >> 15) * (vx >> 15)) >> 7) * c["dig_H1"]) >> 4))
    vx = max(0, min(419430400, vx))
    h_q22_10 = u32(vx >> 12)
    return t_centi, p_q24_8, h_q22_10, t_fine


def aht20_crc8(payload):
    crc = 0xFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 0x31) & 0xFF if (crc & 0x80) else (crc << 1) & 0xFF
    return crc


if __name__ == "__main__":
    calib_nvm = {
        "dig_T1": 27504, "dig_T2": 26435, "dig_T3": -1000,
        "dig_P1": 36477, "dig_P2": -10685, "dig_P3": 3024,
        "dig_P4": 2855,  "dig_P5": 140,    "dig_P6": -7,
        "dig_P7": 15500, "dig_P8": -14600, "dig_P9": 6000,
        "dig_H1": 75,    "dig_H2": 362,    "dig_H3": 0,
        "dig_H4": 313,   "dig_H5": 50,     "dig_H6": 30,
    }
    h4_chk, h5_chk = unpack_dig_h4_h5(0x13, 0x29, 0x03)
    assert (h4_chk, h5_chk) == (313, 50)

    burst_rx = [0x65, 0x5A, 0xC0, 0x7D, 0x8F, 0x00, 0x75, 0xA0]
    adc_p_rx = (burst_rx[0] << 12) | (burst_rx[1] << 4) | (burst_rx[2] >> 4)
    adc_t_rx = (burst_rx[3] << 12) | (burst_rx[4] << 4) | (burst_rx[5] >> 4)
    adc_h_rx = (burst_rx[6] << 8) | burst_rx[7]
    tc, pq, hq, tf = bme280_compensate_fixed(adc_t_rx, adc_p_rx, adc_h_rx, calib_nvm)
    print(f"BME280 -> t_fine={tf}, T={tc/100:.2f} C, P={pq/25600:.4f} hPa, RH={hq/1024:.3f} %HR")

    frame_aht = [0x18, 0xA7, 0x0A, 0x45, 0xF7, 0xCF, 0x7C]
    assert aht20_crc8(frame_aht[:6]) == frame_aht[6]
    assert aht20_crc8(frame_aht) == 0x00
    s_rh = (frame_aht[1] << 12) | (frame_aht[2] << 4) | (frame_aht[3] >> 4)
    s_t = ((frame_aht[3] & 0x0F) << 16) | (frame_aht[4] << 8) | frame_aht[5]
    print(f"AHT20  -> CRC=0x{frame_aht[6]:02X} OK, RH={s_rh*100/(1<<20):.2f} %HR, T={s_t*200/(1<<20)-50:.2f} C")
    print(f"Limites Rp (400 kHz, 110 pF): Rp_min={2.9/3e-3:.1f} Ohm, Rp_max_BME={300e-9/(math.log(4)*110e-12):.1f} Ohm")
```

### 10.3.4 Erratas y discrepancias detectadas en las fuentes primarias

La inspección documental exhaustiva de **F03** y **F05** reveló cinco erratas e inconsistencias internas que conviene documentar explícitamente para evitar errores al contrastar los manuales originales:

1. **Errata por copia y pega en el registro `0xFE` del `BME280` (F03, Sección 5.4.9, Tabla 31, p. 31):**
   - El párrafo introductorio de la Sección 5.4.9 (*Register 0xFD…0xFE «hum»*) repite por error el texto de temperatura («*The "temp" register contains the raw temperature measurement output data ut[19:0]*»), y en la columna *Name* de la Tabla 31 el registro `0xFE` figura rotulado como `temp_lsb[7:0]` en lugar de `hum_lsb[7:0]`.
   - Tanto la descripción contigua («*Contains the LSB part uh[7:0] of the raw humidity measurement output data*») como el mapa global de memoria de la Tabla 18 (p. 27) confirman inequívocamente que `0xFE` es `hum_lsb`.
2. **Referencia cruzada errónea en el registro `0xF5` del `BME280` (F03, Sección 5.4.6, Tabla 26, p. 30):**
   - La fila `filter[2:0]` de la Tabla 26 remite a «*See Table 27 for settings*», cuando la Tabla 27 contiene los tiempos `t_sb[2:0]` y los coeficientes del filtro IIR se encuentran en la **Tabla 28** (p. 30). Asimismo, en el listado en C del Apéndice 8.1 (p. 49) aparece un punto y coma errático tras el prototipo `double bme280_compensate_H_double(BME280_S32_t adc_H);` antes de la llave de apertura `{`, y el pie de las páginas interiores 2–59 conserva la cadena `BST-BME280-DS001-23 Revision_1.23_012022` pese a corresponder al documento `BST-BME280-DS001-24` (rev. 1.24, pp. 1 y 60).
3. **Tres tiempos distintos de estabilización posencendido en el manual del `AHT20` (F05, pp. 5, 7 y 8):**
   - La Nota 2 de la Figura 15-1 (p. 5) menciona elevar `SCL` y `SDA` tras `5 ms`; la Sección 5.1 (p. 7) indica que el sensor tarda «*20 milliseconds at most*» en entrar en reposo; mientras que el procedimiento paso a paso de la Sección 5.4 (Paso 1, p. 8, añadido en la revisión V1.1) ordena «*Wait 40ms after power-on*» antes de consultar el estado con `0x71`. En diseño industrial se adopta la cota superior de **40 ms**, que satisface simultáneamente las tres secciones.
4. **Discrepancia menor en la espera de conversión del `AHT20` (F05, p. 8 frente a p. 9):**
   - El Paso 3 de la Sección 5.4 (p. 8) estipula esperar `80 ms` tras `0xAC 0x33 0x00`, mientras que la nota superior de la página 9 indica «*delays more than 75 milliseconds*». Esperar inicialmente 80 ms y verificar `Bit[7] == 0` con reintentos acotados absorbe ambas especificaciones.
5. **Nomenclatura no estándar de modos I2C en el `AHT20` (F05, Tabla 8, p. 7):**
   - La Tabla 8 titula la columna de 0 a 400 kHz como «*I2C High speed mode*». Conforme a la especificación oficial de NXP (**F21**, Tablas 11 y 12, pp. 44–46), el régimen de hasta 400 kHz se denomina **Fast-mode**, reservándose *High-speed mode* (*Hs-mode*) para transferencias de hasta 3,4 Mbit/s (soportadas por el `BME280`, pero no por el `AHT20` ni por el controlador maestro del ESP32-S3).

---

## 10.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 10.4 — Matriz de decisiones de diseño, modos de fallo en campo y mitigaciones verificables.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Resistencias de *pull-up* del bus I2C | Confiar únicamente en el *pull-up* interno del ESP32-S3 (`enable_internal_pullup = true`, $45\ \text{k}\Omega$) o dimensionar solo para $0{,}3\text{--}0{,}7\,V_{DD}$ al límite de 300 ns | Tiempos de subida de varios microsegundos; el `BME280` ($V_{IH,\min} = 0{,}80\,V_{DDIO}$) muestrea niveles indeterminados, provocando fallos intermitentes de `ACK` al subir la humedad o longitud de cable | Dimensionar $R_p$ externo verificando las Ecs. (10.1) y (10.2) con la cota $R_{p,\max}^{\text{BME}}$, y desactivar el *pull-up* interno en `i2c_master_bus_config_t` (**F03**, p. 35; **F19**; **F21**, p. 50) |
| Seccionamiento de energía en bus compartido | Cortar `VDD` del `AHT20` o `VDDIO` del `BME280` con un MOSFET mientras `SCL`/`SDA` siguen polarizados a 3,3 V para el resto del bus | Corriente de fuga entrante por los diodos ESD (`SDA`/`SCL` $> V_{DD} + 0{,}3$ V): bloqueo del ASIC del `AHT20` al reencender (**F05**, Sección 3.1) o daño permanente en los pads del `BME280` (**F03**, Sección 3.2) | Mantener alimentación continua de 3,3 V aprovechando las corrientes durmientes de $0{,}1\ \mu$A (`BME280`) y $\le 0{,}25\ \mu$A (`AHT20`), o aislar las líneas I2C con un conmutador/traductor con entradas tolerantes a apagado |
| Pines `CSB` y `SDO` del `BME280` | Conectar `CSB` a un GPIO del MCU que arranca en bajo o dejar `SDO` sin conectar | Un solo pulso bajo en `CSB` desactiva el interfaz I2C hasta el siguiente ciclo de potencia; `SDO` flotante hace oscilar la dirección entre `0x76` y `0x77` (**F03**, Secciones 6.1–6.2, pp. 32–33) | Cablear en PCB `CSB` directo a `VDDIO` y `SDO` rígidamente a `GND` (`0x76`) o a `VDDIO` (`0x77`) |
| Secuencia de registros y migración desde `BMP280` | Escribir `ctrl_hum` (`0xF2`) después de `ctrl_meas` (`0xF4`), o copiar `t_sb[2:0] = 111` desde un driver de `BMP280` | Humedad cruda congelada en `0x8000` (canal omitido) y tiempo de espera reducido de 4000 ms a 20 ms, multiplicando por $>60$ el consumo medio de batería (**F03**, Tabla 17 y Sección 5.4.3) | Auditar `chip_id == 0x60` al iniciar, preferir *forced mode* gestionado por el MCU y escribir siempre `0xF2` inmediatamente antes de `0xF4` |
| Lectura de registros de datos del `BME280` | Leer `temp`, `press` y `hum` en tres transacciones I2C individuales en lugar de una ráfaga única | Inhabilitación del *shadowing*: mezcla de bytes entre conversiones sucesivas y compensación de $P$ o $RH$ con un `t_fine` desfasado (**F03**, Sección 4.1, p. 23) | Ejecutar exclusivamente una lectura atómica en ráfaga (*burst read*) de 8 bytes desde `0xF7` hasta `0xFE` |
| Desempaquetado de `dig_H4`/`dig_H5` | Leer `0xE4`–`0xE6` como enteros *little-endian* de 16 bits o sin extender el bit de signo 11 | Sesgo severo de humedad o colapso directo de la lectura a $0{,}00$ % HR en lotes cuyo `dig_H5` de fábrica es negativo (**F03**, Tabla 16, p. 24) | Reconstruir ambos campos de 12 bits según la Ec. (10.8) y aplicar extensión explícita de signo de 12 a 16 bits |
| Frecuencia de muestreo y CRC-8 en `AHT20` | Interrogar el `AHT20` varias veces por segundo ignorando el séptimo byte de respuesta | Autocalentamiento $> 0{,}1$ °C con subestimación sistemática de `% HR` (**F05**, Sección 2.4) e ingestión de picos espurios ante ruido capacitivo en `SDA` | Limitar la activación a $\le 10$ % del ciclo ($T_{\text{muestreo}} \ge 2$ s), separar `SCL` y `SDA` con guarda `VDD`/`GND` y exigir validación CRC-8 antes de publicar la muestra |

---

## 10.5 Caso de estudio cuantitativo: diagnóstico de fallos I2C, sobreconsumo por migración desde `BMP280` y corrupción de lecturas en invernadero

### Planteamiento del problema

Un equipo de ingeniería despliega en un invernadero comercial un nodo basado en ESP32-S3 alimentado a $V_{DD} = V_{DDIO} = 3{,}30$ V que conecta, mediante un latiguillo apantallado de $1{,}8$ m (capacitancia total medida por línea $C_b = 180$ pF, incluyendo PCB, conectores y entradas de sensores), un cabezal exterior con un `BME280` (`0x76`) y un `AHT20` (`0x38`). En la primera semana de pruebas aparecen cuatro anomalías simultáneas:

1. **Fallos masivos de comunicación I2C:** el firmware configuró $f_{\text{SCL}} = 400$ kHz sin resistencias externas en la PCB, activando únicamente `enable_internal_pullup = true` ($R_{PU} = 45\ \text{k}\Omega$).
2. **Drenaje anómalo de corriente y humedad nula en el `BME280`:** el programador reutilizó un módulo de `BMP280` en *normal mode* con `osrs_t = ×2`, `osrs_p = ×16`, `t_sb[2:0] = 111` (suponiendo erróneamente $t_{\text{standby}} = 4000$ ms), añadió al final de la función una escritura a `ctrl_hum = 0x01` (`osrs_h = ×1`) **después** de haber escrito `ctrl_meas`, e intercambió por error los nibbles de `0xE5` al desempaquetar `dig_H4` y `dig_H5` (con bytes NVM reales `0xE4 = 0x13`, `0xE5 = 0x29`, `0xE6 = 0x03` y el resto de coeficientes iguales a los del listado de la sección 10.3.3).
3. **Deriva térmica y picos de humedad del 90 % HR en el `AHT20`:** la tarea de telemetría dispara el `AHT20` cada $250$ ms leyendo solo 6 bytes (sin CRC-8). Durante el arranque de ventiladores cercanos, un pulso electromagnético invierte el bit 6 del primer byte de humedad en la trama `[0x18, 0xA7, 0x0A, 0x45, 0xF7, 0xCF, 0x7C]`, transformando `0xA7` en `0xE7`.

El requisito real del proceso agronómico es entregar un vector ambiental validado cada $10$ s ($f_{\text{ODR}} = 0{,}10$ Hz). Se pide cuantificar cada fallo y rediseñar tanto la capa física del bus como la configuración de ambos sensores.

### Resolución paso a paso

#### Paso 1 — Auditoría eléctrica de tiempos de subida y redimensionamiento del bus I2C

Con $R_{PU} = 45\ \text{k}\Omega$ y $C_b = 180$ pF, los tiempos de subida reales del prototipo son:

$$
t_{r,30\text{--}70} = 0{,}8473 \times 45\,000\ \Omega \times 180 \times 10^{-12}\ \text{F} = 6{,}863\ \mu\text{s}, \qquad t_{r,20\text{--}80} = \ln(4) \times 45\,000\ \Omega \times 180 \times 10^{-12}\ \text{F} = 11{,}229\ \mu\text{s}
$$

Ambos superan en más de **22 a 37 veces** el techo de $0{,}300\ \mu\text{s}$ de *Fast-mode* (400 kHz) e incumplen incluso el techo de $1{,}000\ \mu\text{s}$ de *Standard-mode* (100 kHz). Dado que un cabezal meteorológico muestreado cada 10 s apenas transfiere unas decenas de bytes por ciclo, forzar 400 kHz sobre un cable de 1,8 m degrada innecesariamente el margen de ruido (**F05**, Sección 2.7). Reduciendo la velocidad a *Standard-mode* ($f_{\text{SCL}} = 100$ kHz, $t_{r,\max} = 1000$ ns) y evaluando las ecuaciones (10.1) y (10.2) para $C_b = 180$ pF:

$$
R_{p,\min} = \frac{3{,}30 - 0{,}40}{0{,}003} = 966{,}7\ \Omega, \qquad R_{p,\max}^{\text{I2C}} = \frac{1000 \times 10^{-9}}{0{,}8473 \times 180 \times 10^{-12}} = 6{,}557\ \text{k}\Omega, \qquad R_{p,\max}^{\text{BME}} = \frac{1000 \times 10^{-9}}{\ln(4) \times 180 \times 10^{-12}} = 4{,}007\ \text{k}\Omega
$$

Seleccionando resistencias comerciales E24 de **$R_p = 3{,}3\ \text{k}\Omega$** ($\pm 1$ %) hacia `3V3_SENS` y deshabilitando `enable_internal_pullup`, se obtiene $t_{r,30\text{--}70} = 503{,}3$ ns y $t_{r,20\text{--}80} = \mathbf{823{,}5\ \text{ns}} < 1000$ ns, con una corriente máxima de sumidero en cortocircuito a masa de apenas $3{,}30 / 3300 = \mathbf{1{,}00\ \text{mA}} \ll 3$ mA.

#### Paso 2 — Impacto energético y metrológico de los errores en el `BME280`

1. **Sobreconsumo y canal de humedad omitido:** al escribir `ctrl_hum` después de `ctrl_meas`, el registro `osrs_h` no se actualiza y permanece en `000` ($N_H = 0$, devolviendo `0x8000`). Además, en el `BME280` el código `t_sb = 111` fija $t_{\text{standby}} = 20$ ms (Tabla 27 de **F03**), no 4000 ms. Con $N_T = 2, N_P = 16, N_H = 0$, la Ec. (10.5) arroja:

$$
t_{\text{measure,typ}} = 1 + (2 \times 2) + (2 \times 16 + 0{,}5) + 0 = 37{,}50\ \text{ms}, \qquad f_{\text{ODR,err}} = \frac{1000}{37{,}50 + 20{,}0} = 17{,}391\ \text{Hz}
$$

Sustituyendo en la Ec. (10.7) con $I_{DDSB} = 0{,}2\ \mu$A:

$$
I_{DD,\text{err}} = 0{,}2\left(1 - 0{,}0375 \times 17{,}391\right) + \frac{17{,}391}{1000}\Big(205 + 350 \times 4 + 714 \times 32{,}5\Big) = 0{,}070 + 431{,}478 = \mathbf{431{,}55\ \mu\text{A}}
$$

Al migrar a **modo forzado** disparado cada 10 s ($f_{\text{ODR}} = 0{,}10$ Hz) con un perfil equilibrado para invernadero ($N_T = 1$, $N_P = 4$, $N_H = 1$, escribiendo `ctrl_hum` antes de `ctrl_meas`), los tiempos pasan a $t_{\text{measure,typ}} = 1 + 2 + 8{,}5 + 2{,}5 = 14{,}00$ ms y $t_{\text{measure,max}} = 1{,}25 + 2{,}3 + 9{,}775 + 2{,}875 = \mathbf{16{,}20\ \text{ms}}$, desplomando el consumo medio a:

$$
I_{DD,\text{corr}} = 0{,}1\left(1 - 0{,}014 \times 0{,}10\right) + \frac{0{,}10}{1000}\Big(205 + 350 \times 2 + 714 \times 8{,}5 + 340 \times 2{,}5\Big) = 0{,}100 + 0{,}782 = \mathbf{0{,}882\ \mu\text{A}}
$$

Esto supone una **reducción de consumo de 489 veces** en el `BME280` habilitando además la medición real de humedad.

2. **Sesgo por inversión de nibbles en `0xE5`:** con `0xE4 = 0x13`, `0xE5 = 0x29`, `0xE6 = 0x03`, la Ec. (10.8) entrega $\texttt{dig\_H4} = \texttt{0x139} = 313$ y $\texttt{dig\_H5} = \texttt{0x032} = 50$. Para la ráfaga cruda `[0x65, 0x5A, 0xC0, 0x7D, 0x8F, 0x00, 0x75, 0xA0]` ($\texttt{adc\_P} = 415\,148$, $\texttt{adc\_T} = 514\,288$, $\texttt{adc\_H} = 30\,112$), las rutinas exactas producen $\texttt{t\_fine} = 119\,436$, $T = \mathbf{23{,}33\ \text{°C}}$, $P = 25\,698\,086 / 25\,600 = \mathbf{1003{,}83\ \text{hPa}}$ y $RH = 56\,892 / 1024 = \mathbf{55{,}559\ \%\text{ HR}}$ (idéntico hasta la milésima a los $55{,}5588$ % HR de doble precisión). En cambio, al intercambiar los nibbles de `0xE5` ($\texttt{dig\_H4}_{\text{err}} = \texttt{0x132} = 306$, $\texttt{dig\_H5}_{\text{err}} = \texttt{0x039} = 57$), el algoritmo arroja **57,939 % HR**, introduciendo por puro defecto de software un sesgo artificial de **$+2{,}38$ % HR** (casi toda la banda de exactitud $\pm 3$ % HR del transductor).

#### Paso 3 — Corrección del ciclo de activación y filtrado CRC-8 en el `AHT20`

1. **Autocalentamiento y consumo:** muestrear cada $250$ ms con $t_{\text{meas}} = 80$ ms somete al `AHT20` a un ciclo activo del $80 / 250 = \mathbf{32{,}0\ \%}$ (más del triple del techo máximo del 10 % exigido por **F05**, Sección 2.4, p. 5) y a un consumo medio estimado de $0{,}32 \times 23 + 0{,}68 \times 0{,}25 = 7{,}53\ \mu$A. Sincronizándolo al periodo requerido de $10$ s, el ciclo activo cae al **0,80 %** (eliminando el autocalentamiento por encima de $0{,}1$ °C) y el consumo medio baja a **$0{,}43\ \mu$A**.
2. **Detección del pulso electromagnético por CRC-8:** en la trama limpia `[0x18, 0xA7, 0x0A, 0x45, 0xF7, 0xCF, 0x7C]`, se tiene $S_{RH} = \texttt{0xA70A4} = 684\,196 \Rightarrow RH = \mathbf{65{,}25\ \%\text{ HR}}$, $S_T = \texttt{0x5F7CF} = 391\,119 \Rightarrow T = \mathbf{24{,}60\ \text{°C}}$ y $\text{CRC-8} = \texttt{0x7C}$ (válido). Cuando el transitorio de los ventiladores altera un único bit convirtiendo `0xA7` en `0xE7` ($S_{RH,\text{falso}} = \texttt{0xE70A4} = 946\,340$), un controlador de 6 bytes sin verificación reporta falsamente **$RH = 90{,}25$ % HR** ($+25{,}00$ % HR de error instantáneo, capaz de disparar extractores de deshumidificación en falso). Al leer el séptimo byte y evaluar la Ec. (10.15), el CRC calculado sobre la carga corrupta resulta **`0xBD` $\ne$ `0x7C`**, permitiendo descartar inmediatamente la trama y reintentar la lectura sin contaminar la serie temporal.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 10.5: auditoría eléctrica I2C, consumo BME280 y rechazo de ruido CRC-8 en AHT20."""
import math

VDD, CB = 3.30, 180e-12
tr_45k_bme = math.log(4.0) * 45e3 * CB
rp_min = (VDD - 0.40) / 3e-3
rp_max_100k_bme = 1000e-9 / (math.log(4.0) * CB)
tr_3k3_bme = math.log(4.0) * 3300.0 * CB
print(f"1) Prototipo 45k: tr(20-80%)={tr_45k_bme*1e6:.3f} us | Rediseño 100 kHz: Rp in [{rp_min:.1f}, {rp_max_100k_bme:.1f}] Ohm")
print(f"   Con Rp=3.3 kOhm: tr(20-80%)={tr_3k3_bme*1e9:.1f} ns (< 1000 ns), I_sink_max={VDD/3.3:.2f} mA")

# 2) Consumo BME280 erróneo (Normal, t_sb=20ms, x2/x16/x0) vs corregido (Forced 0.1 Hz, x1/x4/x1)
t_bad = 1.0 + 2 * 2 + (2 * 16 + 0.5)
odr_bad = 1000.0 / (t_bad + 20.0)
i_bad = 0.2 * (1.0 - (t_bad / 1000.0) * odr_bad) + (odr_bad / 1000.0) * (205 + 350 * 4 + 714 * 32.5)

t_ok = 1.0 + 2 * 1 + (2 * 4 + 0.5) + (2 * 1 + 0.5)
t_ok_max = 1.25 + 2.3 * 1 + (2.3 * 4 + 0.575) + (2.3 * 1 + 0.575)
odr_ok = 0.10
i_ok = 0.1 * (1.0 - (t_ok / 1000.0) * odr_ok) + (odr_ok / 1000.0) * (205 + 350 * 2 + 714 * 8.5 + 340 * 2.5)
print(f"2) BME280 mal configurado: ODR={odr_bad:.3f} Hz, I_avg={i_bad:.2f} uA")
print(f"   BME280 corregido (0.1 Hz): t_max={t_ok_max:.2f} ms, I_avg={i_ok:.3f} uA (ahorro {i_bad/i_ok:.1f}x)")


# 3) Detección de error de 1 bit en AHT20 mediante CRC-8
def crc8(bs):
    c = 0xFF
    for b in bs:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x31) & 0xFF if (c & 0x80) else (c << 1) & 0xFF
    return c


f_ok = [0x18, 0xA7, 0x0A, 0x45, 0xF7, 0xCF, 0x7C]
f_err = [0x18, 0xE7, 0x0A, 0x45, 0xF7, 0xCF, 0x7C]
rh_ok = ((f_ok[1] << 12) | (f_ok[2] << 4) | (f_ok[3] >> 4)) * 100.0 / (1 << 20)
rh_err = ((f_err[1] << 12) | (f_err[2] << 4) | (f_err[3] >> 4)) * 100.0 / (1 << 20)
print(f"3) AHT20 limpio: CRC=0x{crc8(f_ok[:6]):02X} == 0x{f_ok[6]:02X}, RH={rh_ok:.2f} %HR")
print(f"   AHT20 corrupto (0xA7->0xE7): CRC=0x{crc8(f_err[:6]):02X} != 0x{f_err[6]:02X}, RH falsa={rh_err:.2f} %HR")
```

---

## 10.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de firmware/hardware

**A1.** En un nodo alimentado por batería se desea instalar dos sensores `BME280` y dos sensores `AHT20` directamente sobre un único bus I2C sin multiplexores externos para medir gradientes entre el interior y el exterior de una carcasa. Evalúe la viabilidad de direccionamiento y proponga la solución de hardware mínima si existe conflicto.

*Criterio de verificación:* Los dos `BME280` pueden coexistir sin conflicto conectando el pin `SDO` del primero a `GND` (`0x76`) y el del segundo a `VDDIO` (`0x77`; **F03**, Sección 6.2, pp. 32–33). En cambio, los dos `AHT20` poseen la dirección fija inmutable `0x38` sin pin selector (**F05**, Sección 5.3, p. 8), por lo que colisionarán en el mismo bus. Dado que el ESP32-S3 dispone de **dos controladores I2C independientes** en silicio (**F08**, p. 985; **F19**), la solución sin coste de lista de materiales consiste en asignar el segundo `AHT20` al segundo puerto maestro (`I2C_NUM_1`) en otro par de GPIOs (o emplear un conmutador I2C tipo `PCA9546A` citado en **F21**, Sección 7.2, si un único cable sale de la placa).

**A2.** Para reducir el consumo en sueño profundo a cero absoluto en la rama de sensores, un diseñador coloca un MOSFET canal P en lado alto que corta la alimentación `3V3_SENS` (conectada a `VDD`/`VDDIO` del `BME280` y a `VDD` del `AHT20`), pero deja las resistencias de *pull-up* de `SDA` y `SCL` soldadas al riel permanente `3V3_MCU` porque en el mismo bus reside un monitor de corriente activo. Explique qué ocurre físicamente en ambos sensores durante el apagado.

*Criterio de verificación:* Al caer `3V3_SENS` a 0 V mientras `SDA` y `SCL` permanecen a 3,30 V, se viola el máximo absoluto $V_{\text{pin}} \le V_{DDIO} + 0{,}3$ V del `BME280` (**F03**, Tabla 5, p. 13) y $V_{\text{pin}} \le V_{DD} + 0{,}3$ V del `AHT20` (**F05**, Tabla 6, p. 6). La corriente fluye desde `3V3_MCU` a través de las resistencias $R_p$ y los diodos internos de protección ESD hacia el riel apagado: en el `BME280` infringe la prohibición expresa de la Sección 3.2 (**F03**, p. 14) con riesgo de daño permanente, y en el `AHT20` infringe la secuencia de encendido de la Sección 3.1 (**F05**, p. 6), dejando el ASIC bloqueado al reenergizar `VDD`.

**A3.** Durante la validación de un lote, una unidad supuestamente equipada con `BME280` responde correctamente por I2C en `0x76` pero devuelve `0x58` al leer `0xD0`, y al leer 8 bytes desde `0xF7` entrega lecturas válidas de presión y temperatura pero bytes fijos en `0xFD`–`0xFE`. Diagnostique la causa raíz física y cómo confirmarla visualmente sobre la cápsula.

*Criterio de verificación:* Según la Tabla 17 de **F03** (p. 26), `chip_id = 0x58` identifica inequívocamente un barómetro de producción **`BMP280`** (que carece de transductor de humedad, registro `0xF2` y registros `0xFD`–`0xFE`), en lugar del `0x60` del `BME280`. Visualmente se confirma mediante la Tabla 36 de **F03** (p. 44): el `BME280` genuino presenta huella cuadrada de $2{,}5 \times 2{,}5$ mm y lleva grabado en la segunda línea el carácter de producto `U` (`CCC / UL`).

**A4.** Explique por qué un controlador del `BME280` configurado en *normal mode* no debe ejecutar `bme280_read_regs(ctx, 0xFA, buf_t, 3)` seguido de `bme280_read_regs(ctx, 0xF7, buf_p, 3)` y `bme280_read_regs(ctx, 0xFD, buf_h, 2)`.

*Criterio de verificación:* El mecanismo de *shadowing* se libera en cuanto el esclavo detecta la condición `STOP` de la primera transacción I2C (**F03**, Sección 4.1, p. 23). Si una nueva conversión interna termina entre la lectura de `0xFA`–`0xFC` y la de `0xF7`–`0xF9`, los registros de presión y humedad se sobrescriben con datos de la muestra nueva mientras `t_fine` se calculó con la temperatura de la muestra anterior, introduciendo saltos espurios de presión y humedad en gradientes térmicos rápidos.

**A5.** ¿Por qué el polinomio CRC-8 del `AHT20` emplea semilla inicial `0xFF` en lugar de `0x00`, y qué ocurriría con una semilla `0x00` si el conector del sensor sufre un cortocircuito accidental de `SDA` a `GND` tras el fase de direccionamiento?

*Criterio de verificación:* Con semilla `0x00` y sin `XOR` final, una secuencia compuesta exclusivamente por bytes `0x00` (`[0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]`) produce residuo calculado `0x00 == frame[6]`, dando por válida una línea `SDA` clavada a masa (que además tiene `Bit[7] = 0`, aparentando no estar ocupada, y reportaría falsamente $RH = 0{,}00$ % HR y $T = -50{,}00$ °C). Con semilla `0xFF`, el CRC de seis bytes `0x00` vale `0xAC` $\ne$ `0x00`, rechazando de inmediato el fallo de línea retenida en bajo.

### B. Problemas cuantitativos de cálculo

**B1.** Se diseña en PCB un bus I2C compartido a $V_{DD} = V_{DDIO} = 3{,}30$ V en *Fast-mode* ($f_{\text{SCL}} = 400$ kHz, $t_{r,\max} = 300$ ns) con capacitancia parásita total estimada $C_b = 110$ pF y *pull-ups* internos del ESP32-S3 desactivados. Calcule $R_{p,\min}$, $R_{p,\max}^{\text{I2C}}$ (30 %–70 % $V_{DD}$) y $R_{p,\max}^{\text{BME}}$ (20 %–80 % $V_{DDIO}$), y seleccione un valor comercial de la serie E24.

*Criterio de verificación:* Por la Ec. (10.1), $R_{p,\min} = (3{,}30 - 0{,}40) / 0{,}003 = \mathbf{966{,}7\ \Omega}$. Por la Ec. (10.2), $R_{p,\max}^{\text{I2C}} = 300 \times 10^{-9} / (0{,}8473 \times 110 \times 10^{-12}) = \mathbf{3218{,}8\ \Omega}$ y $R_{p,\max}^{\text{BME}} = 300 \times 10^{-9} / (\ln 4 \times 110 \times 10^{-12}) = \mathbf{1967{,}3\ \Omega}$. Se elige **$R_p = 1{,}5\ \text{k}\Omega$** o **$1{,}8\ \text{k}\Omega$** (que dejan margen frente a la tolerancia de $\pm 1$ % y garantizan $t_{r,20\text{--}80} \le 274$ ns con $I_{\text{sink}} \le 2{,}2$ mA).

**B2.** Al leer el segundo bloque de calibración NVM de un `BME280` se obtienen los bytes `reg[0xE4] = 0x15`, `reg[0xE5] = 0xD4` y `reg[0xE6] = 0xFD`. Reconstruya los valores decimales con signo de `dig_H4` y `dig_H5`.

*Criterio de verificación:* Aplicando la Ec. (10.8): $u_{H4} = (\texttt{0x15} \times 16) + \texttt{0x4} = \texttt{0x154} = 340 < 2048 \Rightarrow \texttt{dig\_H4} = \mathbf{+340}$. Para el segundo coeficiente, $u_{H5} = (\texttt{0xFD} \times 16) + \texttt{0xD} = \texttt{0xFDD} = 4061 \ge 2048 \Rightarrow \texttt{dig\_H5} = 4061 - 4096 = \mathbf{-35}$.

**B3.** Con los coeficientes de temperatura $\texttt{dig\_T1} = 27\,504$, $\texttt{dig\_T2} = 26\,435$ y $\texttt{dig\_T3} = -1000$, una ráfaga entrega `temp_msb = 0x80`, `temp_lsb = 0x4C` y `temp_xlsb = 0x00`. Calcule paso a paso `adc_T`, `var1`, `var2`, `t_fine` y la temperatura compensada $T$ mediante el algoritmo entero de 32 bits.

*Criterio de verificación:* $\texttt{adc\_T} = (\texttt{0x80} \ll 12) \mid (\texttt{0x4C} \ll 4) \mid 0 = \texttt{0x804C0} = \mathbf{525\,504}$. En la Ec. (10.9): $\lfloor \texttt{adc\_T} / 8 \rfloor - 2 \times 27\,504 = 65\,688 - 55\,008 = 10\,680 \Rightarrow \texttt{var1} = \lfloor (10\,680 \times 26\,435) / 2048 \rfloor = \mathbf{137\,854}$. Para el término cuadrático: $\lfloor \texttt{adc\_T} / 16 \rfloor - 27\,504 = 32\,844 - 27\,504 = 5340$; $\lfloor 5340^2 / 4096 \rfloor = 6961$; en aritmética con signo de dos complementos (`>> 14` equivale a piso hacia $-\infty$), $\texttt{var2} = \lfloor (6961 \times (-1000)) / 16\,384 \rfloor = \mathbf{-425}$. Así, $\texttt{t\_fine} = 137\,854 - 425 = \mathbf{137\,429}$ y $T_{\text{centi}} = \lfloor (137\,429 \times 5 + 128) / 256 \rfloor = \mathbf{2684} \Rightarrow T = \mathbf{26{,}84\ \text{°C}}$.

**B4.** Un sensor `AHT20` devuelve los primeros seis bytes `[0x1C, 0x83, 0x33, 0x35, 0xC2, 0x8F]`. Determine: (a) si la conversión terminó y si el sensor está calibrado, (b) el valor hexadecimal del séptimo byte CRC-8 esperado, y (c) los valores físicos de $RH$ y $T$.

*Criterio de verificación:* (a) `0x1C = 0b0001_1100`: `Bit[7] = 0` (libre, conversión terminada) y `Bit[3] = 1` (calibrado). (b) Evaluando el polinomio `0x31` con semilla `0xFF` sobre los 6 bytes se obtiene **`CRC = 0xEE`**. (c) Por las ecuaciones (10.12)–(10.14): $S_{RH} = \texttt{0x83333} = 537\,395 \Rightarrow RH = 537\,395 \times 100 / 1\,048\,576 = \mathbf{51{,}250\ \%\text{ HR}}$; $S_T = \texttt{0x5C28F} = 377\,487 \Rightarrow T = 377\,487 \times 200 / 1\,048\,576 - 50 = \mathbf{22{,}000\ \text{°C}}$.

**B5.** Se configura un `BME280` en modo forzado disparado una vez cada $5$ s ($f_{\text{ODR}} = 0{,}20$ Hz) con sobremuestreos `osrs_t = ×2`, `osrs_p = ×8` y `osrs_h = ×4`. Calcule $t_{\text{measure,typ}}$, $t_{\text{measure,max}}$ y la corriente media absorbida $I_{DD,\text{forced}}$.

*Criterio de verificación:* Con $N_T = 2, N_P = 8, N_H = 4$, la Ec. (10.5) da $t_{\text{measure,typ}} = 1 + 4 + 16{,}5 + 8{,}5 = \mathbf{30{,}00\ \text{ms}}$ y la Ec. (10.6) da $t_{\text{measure,max}} = 1{,}25 + 4{,}6 + 18{,}975 + 9{,}775 = \mathbf{34{,}60\ \text{ms}}$. En la Ec. (10.7), la carga activa por conversión vale $205 + 350(4) + 714(16{,}5) + 340(8{,}5) = 16\,276\ \mu\text{A}\cdot\text{ms}$, resultando $I_{DD,\text{forced}} = 0{,}1(1 - 0{,}030 \times 0{,}20) + 0{,}00020 \times 16\,276 = 0{,}0994 + 3{,}2552 = \mathbf{3{,}355\ \mu\text{A}}$.

---

## 10.7 Resumen de estado

1. Un bus I2C compartido entre el ESP32-S3, el `BME280` (`0x76`/`0x77`) y el `AHT20` (`0x38`) a 3,30 V exige resistencias externas de *pull-up* dimensionadas frente al umbral estricto $[0{,}20\,V_{DDIO},\ 0{,}80\,V_{DDIO}]$ del `BME280`, desacoplo local de 100 nF y ausencia total de polarización en `SDA`/`SCL` cuando se apaga la alimentación del sensor.
2. En el `BME280`, la integridad metrológica depende de verificar `chip_id == 0x60` (descartando sustituciones por `BMP280` `0x58`), escribir `ctrl_hum` (`0xF2`) antes de `ctrl_meas` (`0xF4`), extraer los 8 bytes `0xF7`–`0xFE` en una sola ráfaga para preservar el *shadowing* y extender el signo de 12 bits en `dig_H4`/`dig_H5`.
3. La compensación entera de 32 y 64 bits con `t_fine` reproduce con precisión milimétrica el modelo continuo (`0,01 °C`, formato `Q24.8` en Pa y `Q22.10` en % HR) evitando la penalización en ciclos de reloj de emular coma flotante `double`.
4. El `AHT20` requiere 40 ms de estabilización inicial, verificación única de `Bit[3]` (`0x71` / `0xBE 0x08 0x00`), disparo con `0xAC 0x33 0x00` ($\ge 80$ ms), un ciclo de activación $\le 10$ % ($T_{\text{muestreo}} \ge 2$ s) para acotar el autocalentamiento bajo $0{,}1$ °C y validación obligatoria de su byte CRC-8 (`0x31`, semilla `0xFF`).
5. Asegurada la precisión eléctrica y algorítmica del bus digital, el Capítulo 11 aborda el eslabón físico previo que con mayor frecuencia invalida la calibración de fábrica de ambos sensores: los límites térmicos de soldadura por reflujo, la deriva permanente por retrabajo manual y los protocolos obligatorios de rehidratación de polímeros.
