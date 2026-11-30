# Capítulo 1 — Arquitectura de alimentación, temporización de arranque y pines de *strapping* del ESP32-S3

**Módulo 1 — Arquitectura de hardware y diseño de PCB con ESP32-S3**

**Prerrequisitos:** ninguno. Este es el capítulo de entrada del libro.

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), secciones 1.2, 1.3.1–1.3.3 y 1.3.9–1.3.11 (pp. impresas 3–9, 14–18).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), secciones 1, 2, 3, 4.1.3 y 5 (pp. 13–35, 41–44, 64–69).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulos 4, 6, 7, 8 y 10 (pp. 408, 496, 506, 526–538, 573–576, 593, 623).
- Espressif Systems (2026). *ESP32-S3-WROOM-1 & ESP32-S3-WROOM-1U Datasheet* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_WROOM_1_Datasheet.pdf` (**F09**), secciones 8 y 9 (pp. 39–41).

---

## 1.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Diseñar** el árbol de distribución de alimentación por dominios del SoC ESP32-S3 (`VDD3P3`, `VDDA`, `VDD3P3_RTC`, `VDD3P3_CPU` y `VDD_SPI`), cuantificando la caída resistiva interna sobre $R_{SPI} = 14\ \Omega$ y dimensionando el banco de condensadores de reserva para sostener ráfagas de transmisión RF de hasta $340\ \text{mA}$ sin violar la cota mínima de la memoria Flash ni disparar el detector de *brownout*. Se verifica con el problema B1 y el caso de estudio 1.5.
2. **Dimensionar** la red de retardo RC o el circuito supervisor de tensión conectado al pin `CHIP_PU`, demostrando analíticamente cuándo una rampa lenta de encendido viola el tiempo de estabilización $t_{\text{STBL}} \ge 50\ \mu\text{s}$ y el ancho de pulso de reinicio $t_{\text{RST}} \ge 50\ \mu\text{s}$. Se verifica con la pregunta A2 y el problema B2.
3. **Configurar** de forma determinista los cuatro pines de *strapping* (`GPIO0`, `GPIO3`, `GPIO45` y `GPIO46`) frente a las resistencias internas débiles $R_{PU} = R_{PD} = 45\ \text{k}\Omega$, respetando los tiempos $t_{\text{SU}} \ge 0\ \text{ms}$ y $t_{\text{H}} \ge 3\ \text{ms}$ y eliminando entradas accidentales en modo descarga o conmutaciones destructivas de `VDD_SPI` a $1{,}8\ \text{V}$. Se verifica con las preguntas A1, A3 y los problemas B3 y B5.
4. **Aislar** periféricos sensibles frente a los *glitches* transitorios de encendido de $60\ \mu\text{s}$ en `GPIO1`–`GPIO20` y frente a la banda prohibida de tensión $(1{,}4\ \text{V},\ 2{,}0\ \text{V}]$ en pines con función ADC durante los primeros $5\ \text{ms}$ del arranque. Se verifica con la pregunta A4 y el problema B4.
5. **Auditar** por firmware en C (ESP-IDF) los registros de causa de reinicio (`RTC_CNTL_RTC_RESET_STATE_REG`), configuración de *brownout* (`RTC_CNTL_RTC_BROWN_OUT_REG`) y pestillos capturados de *strapping* (`GPIO_STRAP_REG`) al inicio de la aplicación. Se verifica en la sección 1.3.2 y la pregunta A5.

### Alcance técnico

- **Incluye:** la topología interna de dominios de potencia y reguladores del encapsulado QFN56 ($7 \times 7\ \text{mm}$), el cálculo eléctrico de desacoplo y caída en `VDD_SPI`, la dinámica diferencial de `CHIP_PU` bajo escalón y rampa lineal, la arquitectura del detector interno de *brownout*, las tablas de verdad de arranque y *eFuses* asociados a los pines de *strapping*, y las restricciones eléctricas en GPIOs y canales ADC durante los primeros milisegundos tras el encendido.
- **No incluye:** el trazado físico de las pistas de memoria Flash/PSRAM, el cálculo de capacitores del cristal de $40\ \text{MHz}$ ni las interfaces de programación `UART0`/USB (capítulo 2); la adaptación de impedancia de radiofrecuencia a $50\ \Omega$ ni el apilamiento de 4 capas (capítulo 3); ni la selección térmica detallada de reguladores LDO externos (capítulo 7).

---

## 1.2 Fundamento físico, matemático y normativo

### 1.2.1 Dominios de alimentación y reguladores internos del ESP32-S3

El ESP32-S3 en encapsulado QFN56 divide su suministro eléctrico en tres grandes categorías funcionales —analógica, RTC y digital— alimentadas a través de siete pines de potencia y un pad central expuesto de retorno a masa (`GND`, pin 57) [F07, Sección 2.5.1, Tabla 2-11, p. 29; Sección 4.1.3.5, Fig. 4-2, p. 43]. La Tabla 1.1 sintetiza la función eléctrica, los límites operativos y la red de desacoplo local exigida por el fabricante para cada pin.

**Tabla 1.1 — Dominios y pines de alimentación del ESP32-S3 (según F01, pp. 5–8; F07, Tablas 2-11, 5-1 y 5-2; F09, Fig. 8-1).**

| Pin(es) QFN56 | Nombre | Dirección | Dominio que alimenta | Rango recomendado | Red local mínima recomendada |
|---|---|---|---|---|---|
| 2, 3 | `VDD3P3` | Entrada | Dominio analógico (etapas de potencia PA y recepción LNA de RF) | $3{,}0$ a $3{,}6\ \text{V}$ | Filtro LC serie ($I_{\text{nom}} \ge 500\ \text{mA}$; $L = 2{,}0\ \text{nH}$ en F09) + $10\ \mu\text{F}$, $1\ \mu\text{F}$, $0{,}1\ \mu\text{F}$ y $10\ \text{nF}$ |
| 55, 56 | `VDDA` | Entrada | Dominio analógico (oscilador de cristal principal, PLL y sintetizador RF) | $3{,}0$ a $3{,}6\ \text{V}$ | $1\ \mu\text{F}$ + dos condensadores de $0{,}1\ \mu\text{F}$ próximos a los pines 55 y 56 (F09, Fig. 8-1) |
| 20 | `VDD3P3_RTC` | Entrada | Dominio RTC (`PMU`, memoria RTC, ULP, 22 pines `RTC_GPIO` `GPIO0`–`GPIO21`, `CHIP_PU`), parte del dominio digital y fuente de `VDD_SPI` | $3{,}0$ a $3{,}6\ \text{V}$ | $0{,}1\ \mu\text{F}$ cerámico inmediato al pin 20 (F01, p. 5) |
| 46 | `VDD3P3_CPU` | Entrada | Dominio digital (núcleos LX7, periféricos digitales y pines `GPIO38`–`GPIO48`, más `GPIO33`–`GPIO37` en modo de $3{,}3\ \text{V}$) | $3{,}0$ a $3{,}6\ \text{V}$ ($\le 3{,}3\ \text{V}$ al quemar *eFuses*) | $0{,}1\ \mu\text{F}$ cerámico inmediato al pin 46 (F01, p. 5; F09, Fig. 8-1) |
| 29 | `VDD_SPI` | Salida / Entrada | Memorias Flash/PSRAM en encapsulado o externas y dominio E/S `SPI IO` (`GPIO26`–`GPIO32`, y `GPIO33`–`GPIO37` en Octal) | Salida: $3{,}3\ \text{V}$ o $1{,}8\ \text{V}$; Entrada: $1{,}8$ a $3{,}6\ \text{V}$ | $0{,}1\ \mu\text{F}$ + $1\ \mu\text{F}$ próximos al pin 29; prohibido añadir capacitancia excesiva (F01, p. 7) |
| 57 (`EPAD`) | `GND` | Retorno | Referencia común eléctrica y disipación térmica del sustrato | $0\ \text{V}$ | Matriz de vías térmicas y de baja inductancia al plano continuo `GND` |

Tres restricciones normativas de las hojas técnicas condicionan el diseño industrial desde la primera revisión del esquemático:

1. **Prohibición de energización parcial:** `VDD3P3_RTC` no puede alimentar el SoC de manera aislada; todos los pines de entrada (`VDD3P3`, `VDDA`, `VDD3P3_RTC` y `VDD3P3_CPU`) deben energizarse simultáneamente [F01, Sección 1.3.2, p. 7].
2. **Techo de tensión durante la grabación de *eFuses*:** aunque el máximo absoluto en pines de potencia es $3{,}6\ \text{V}$ [F07, Tabla 5-1, p. 64] y el rango operativo recomendado abarca de $3{,}0$ a $3{,}6\ \text{V}$, si el dispositivo ejecuta escritura de fusibles electrónicos (*eFuses*, por ejemplo, para activar *Secure Boot v2*, cifrado de Flash o `EFUSE_VDD_SPI_FORCE` durante el aprovisionamiento en fábrica o en campo), la tensión en `VDD3P3_CPU` **no debe exceder $3{,}3\ \text{V}$**, dado que el circuito de programación de *eFuses* es sensible a sobretensiones [F07, Tabla 5-2, Nota 3, p. 64].
3. **Retención de estados de E/S en sueño profundo:** internamente, tres reguladores alimentan los núcleos lógicos y la memoria [F07, Tabla 2-12, p. 29]: el regulador digital ($1{,}1\ \text{V}$, apagado en *Deep-sleep*), el regulador de baja potencia ($1{,}1\ \text{V}$ para el dominio RTC, activo en *Deep-sleep*) y el regulador de Flash ($1{,}8\ \text{V}$). En consecuencia, únicamente los pines pertenecientes al dominio `VDD3P3_RTC` (`GPIO0` a `GPIO21`) pueden mantener control activo o despertar al sistema durante el modo *Deep-sleep* [F01, Sección 1.3.10, p. 15].

### 1.2.2 Caída interna en `VDD_SPI` y respuesta transitoria del banco de desacoplo

Cuando el pin `VDD_SPI` opera como salida para alimentar memorias Flash o PSRAM (configuración recomendada por F01, p. 7), su arquitectura interna en `RTC_CNTL` [F08, Sección 10.3.4.3, Fig. 10.3-7, p. 574] admite dos regímenes:

- **Modo regulado de $1{,}8\ \text{V}$:** el LDO interno (*Flash Voltage Regulator*) regula `VDD_SPI` a $1{,}8\ \text{V}$ con una corriente de salida típica $I_{SPI} = 40\ \text{mA}$ [F07, Tabla 5-3, p. 65]. Las memorias de $1{,}8\ \text{V}$ requieren entre $1{,}65$ y $2{,}00\ \text{V}$ en Flash y entre $1{,}62$ y $1{,}98\ \text{V}$ en PSRAM [F07, Tablas 5-11 y 5-12, pp. 68–69].
- **Modo conmutado de $3{,}3\ \text{V}$ (por defecto):** el conmutador interno (`SDIO_TIEH = 1`) conecta el pin `VDD_SPI` directamente al pin `VDD3P3_RTC` a través de una resistencia serie parásita de canal $R_{SPI} = 14\ \Omega$ típica [F01, p. 7; F07, Tabla 5-3, p. 65].

Bajo una corriente instantánea de lectura, escritura o borrado de memoria $I_{\text{flash}}$, la tensión efectiva entregada al bus de memoria en modo de $3{,}3\ \text{V}$ cae respecto de `VDD3P3_RTC` según:

$$
V_{\text{VDD\_SPI}} = V_{\text{VDD3P3\_RTC}} - I_{\text{flash}} \cdot R_{SPI}
\tag{1.1}
$$

donde:

- $V_{\text{VDD\_SPI}}$ es la tensión disponible en el pin 29 para la memoria Flash/PSRAM, en V;
- $V_{\text{VDD3P3\_RTC}}$ es la tensión instantánea en el pin 20 del SoC, en V;
- $I_{\text{flash}}$ es la corriente demandada por los dispositivos conectados a `VDD_SPI`, en A;
- $R_{SPI}$ es la resistencia interna del interruptor de paso del dominio `VDD_SPI`, cuyo valor típico especificado es $14\ \Omega$.

Para evitar corrupción de instrucciones en caché o fallos de borrado de sectores Flash (que duran entre $70\ \text{ms}$ típicos y $500\ \text{ms}$ máximos por sector de $4\ \text{KB}$; F07, Tabla 5-11, p. 68), la hoja técnica impone la desigualdad estricta [F07, Tabla 5-3, Nota 2, p. 65], combinada con el piso operativo de $3{,}0\ \text{V}$ del propio SoC [F01, p. 7; F07, Tabla 5-2, p. 64]:

$$
V_{\text{VDD3P3\_RTC,min}} > \max\left(3{,}0\ \text{V},\; V_{DD,\text{flash,min}} + I_{\text{flash,max}} \cdot R_{SPI}\right)
\tag{1.2}
$$

donde:

- $V_{\text{VDD3P3\_RTC,min}}$ es la tensión mínima admisible en el pin `VDD3P3_RTC` durante el peor transitorio de carga, en V;
- $V_{DD,\text{flash,min}}$ es la tensión mínima operativa de la memoria Flash o PSRAM, en V ($2{,}7\ \text{V}$ para las memorias de $3{,}3\ \text{V}$ integradas en encapsulado según F07, Tablas 5-11 y 5-12; o $3{,}0\ \text{V}$ en memorias NOR externas de ventana estrecha);
- $I_{\text{flash,max}}$ es la corriente máxima absorbida por la memoria durante operaciones activas, en A.

Esta relación revela una trampa habitual de diseño: si se emplea una memoria Flash externa especificada de $3{,}0$ a $3{,}6\ \text{V}$ ($V_{DD,\text{flash,min}} = 3{,}00\ \text{V}$) que absorbe $I_{\text{flash,max}} = 25\ \text{mA}$, el producto $I_{\text{flash,max}} \cdot R_{SPI}$ vale $0{,}35\ \text{V}$ y la Ec. (1.2) exige $V_{\text{VDD3P3\_RTC,min}} > 3{,}35\ \text{V}$, incompatible con un riel nominal de $3{,}30\ \text{V}$. En tal escenario debe seleccionarse una memoria de rango amplio ($2{,}7$ a $3{,}6\ \text{V}$, donde la cota pasa a $3{,}05\ \text{V}$) o alimentar la memoria externa directamente desde el riel regulado principal de $3{,}3\ \text{V}$.

A esta caída estática se superpone el transitorio dinámico en la red de alimentación cuando el módem conmuta a transmisión de radiofrecuencia. Con una fuente única de $3{,}3\ \text{V}$, Espressif exige una capacidad de corriente continua mínima $I_{VDD} \ge 0{,}5\ \text{A}$ ($500\ \text{mA}$) [F01, p. 5; F07, Tabla 5-2, p. 64], dado que el transmisor Wi-Fi `802.11b` a $1\ \text{Mbps}$ y $+21\ \text{dBm}$ demanda picos de $340\ \text{mA}$ [F07, Tabla 5-7, p. 66] (y Bluetooth LE a $+21{,}0\ \text{dBm}$ alcanza $335\ \text{mA}$, Tabla 5-8, p. 67), además del consumo digital de la CPU (hasta $107{,}9\ \text{mA}$ con doble núcleo a $240\ \text{MHz}$ y periféricos activos, Tabla 5-9, p. 68).

Durante el intervalo $t_{\text{resp}}$ que tarda el lazo de control del regulador de tensión externo en responder a un escalón de corriente $\Delta I_{\text{TX}}$, la carga eléctrica es suministrada íntegramente por el banco local de condensadores de entrada y de riel (al menos $10\ \mu\text{F}$ en la entrada de placa y $10\ \mu\text{F}$ junto a `VDD3P3`; F01, pp. 5, 8). Modelando el banco paralelo mediante su capacitancia efectiva $C_{\text{eff}}$ (descontada la pérdida por polarización continua DC, temperatura y tolerancia) y su resistencia serie equivalente combinada $\text{ESR}_{\text{eq}}$, el hundimiento instantáneo de tensión $\Delta V_{\text{droop}}$ es:

$$
\Delta V_{\text{droop}} = \Delta I_{\text{TX}} \cdot \text{ESR}_{\text{eq}} + \frac{\Delta I_{\text{TX}} \cdot t_{\text{resp}}}{C_{\text{eff}}}
\tag{1.3}
$$

donde:

- $\Delta V_{\text{droop}}$ es la caída transitoria máxima del riel de $3{,}3\ \text{V}$ respecto de su valor estacionario previo al pulso RF, en V;
- $\Delta I_{\text{TX}}$ es la amplitud del escalón de corriente exigido por la ráfaga de transmisión, en A;
- $\text{ESR}_{\text{eq}}$ es la resistencia serie equivalente del conjunto de condensadores de desacoplo en paralelo (más la resistencia de pista desde el banco al pin), en $\Omega$;
- $t_{\text{resp}}$ es el tiempo efectivo de respuesta transitoria del regulador de alimentación, en s;
- $C_{\text{eff}}$ es la capacitancia real efectiva del banco a la tensión de polarización de $3{,}3\ \text{V}$, en F.

Despejando $C_{\text{eff}}$ para que el valle de tensión $V_{\text{DC,min}} - \Delta V_{\text{droop}}$ respete un margen admisible $\Delta V_{\max} = V_{\text{DC,min}} - V_{\text{VDD3P3\_RTC,min}}$ (con $\Delta V_{\max} > \Delta I_{\text{TX}} \cdot \text{ESR}_{\text{eq}}$):

$$
C_{\text{eff,min}} = \frac{\Delta I_{\text{TX}} \cdot t_{\text{resp}}}{\Delta V_{\max} - \Delta I_{\text{TX}} \cdot \text{ESR}_{\text{eq}}}, \qquad C_{\text{nom,min}} = \frac{C_{\text{eff,min}}}{k_{\text{der}}}
\tag{1.4}
$$

donde:

- $C_{\text{eff,min}}$ es la capacitancia efectiva mínima requerida sobre el riel de $3{,}3\ \text{V}$, en F;
- $C_{\text{nom,min}}$ es la capacitancia nominal comercial a instalar en placa, en F;
- $k_{\text{der}} \in (0,\ 1]$ es el factor de reducción combinada por polarización DC (*DC bias*), tolerancia de fabricación y envejecimiento en condensadores cerámicos multicapa (MLCC Clase II X5R/X7R).

### 1.2.3 Dinámica de encendido y reinicio en el pin `CHIP_PU`

El pin `CHIP_PU` (pin 4 del QFN56, denominado `EN` en los módulos `ESP32-S3-WROOM-1`/`1U`) pertenece al dominio eléctrico `VDD3P3_RTC` [F07, Tabla 2-1, p. 16]. Su función es habilitar el SoC en nivel alto y forzar un reinicio completo de chip (*Chip Reset*) en nivel bajo, reduciendo el consumo total a $1\ \mu\text{A}$ típico en estado de apagado [F07, Tabla 5-10, p. 68]. Los umbrales lógicos garantizados sobre `CHIP_PU` son proporcionales a `VDD3P3_RTC` [F01, Sección 1.3.3, p. 8; F07, Tabla 5-4, p. 65]:

$$
-0{,}3\ \text{V} \le V_{\text{CHIP\_PU}} \le V_{IL\_nRST}, \qquad V_{IL\_nRST} = 0{,}25 \cdot V_{\text{VDD3P3\_RTC}}
\tag{1.5}
$$

$$
V_{IH\_nRST} \le V_{\text{CHIP\_PU}} \le V_{\text{VDD3P3\_RTC}} + 0{,}3\ \text{V}, \qquad V_{IH\_nRST} = 0{,}75 \cdot V_{\text{VDD3P3\_RTC}}
\tag{1.6}
$$

donde:

- $V_{IL\_nRST}$ es el umbral superior que garantiza el estado de reinicio activo ($0{,}825\ \text{V}$ para $V_{\text{VDD3P3\_RTC}} = 3{,}30\ \text{V}$), en V;
- $V_{IH\_nRST}$ es el umbral inferior que garantiza la liberación del reinicio y la activación del SoC ($2{,}475\ \text{V}$ para $V_{\text{VDD3P3\_RTC}} = 3{,}30\ \text{V}$), en V.

La secuencia física de arranque exige cumplir simultáneamente dos intervalos mínimos [F01, Fig. 4 y Tabla 2, p. 8; F07, Fig. 2-3 y Tabla 2-13, p. 30]:

1. **Tiempo de estabilización de rieles ($t_{\text{STBL}} \ge 50\ \mu\text{s}$):** lapso mínimo desde que `VDDA`, `VDD3P3`, `VDD3P3_RTC` y `VDD3P3_CPU` alcanzan $2{,}8\ \text{V}$ [F07, Fig. 2-3, p. 30] hasta que `CHIP_PU` se eleva para activar el chip.
2. **Tiempo de pulso de reinicio ($t_{\text{RST}} \ge 50\ \mu\text{s}$):** lapso mínimo durante el cual `CHIP_PU` debe permanecer por debajo de $V_{IL\_nRST}$ para reiniciar de forma determinista toda la lógica interna.

En fuentes con encendido abrupto (aproximable por un escalón ideal de $0$ a $V_{DD}$ en $t = 0$), una red pasiva RC formada por una resistencia $R_{\text{EN}}$ hacia `VDD3P3_RTC` y un condensador $C_{\text{EN}}$ a `GND` (con corriente de entrada despreciable $|I_{IH}| \le 50\ \text{nA}$; F07, Tabla 5-4, p. 65) gobierna la carga exponencial $V_{\text{CHIP\_PU}}(t) = V_{DD}\,(1 - e^{-t/\tau})$, con constante de tiempo $\tau = R_{\text{EN}} C_{\text{EN}}$. El instante en que `CHIP_PU` alcanza una fracción $\eta = V_{\text{th}} / V_{DD}$ es:

$$
t(\eta) = -R_{\text{EN}} C_{\text{EN}} \ln(1 - \eta)
\tag{1.7}
$$

donde:

- $R_{\text{EN}}$ es la resistencia de carga conectada entre `VDD3P3_RTC` y `CHIP_PU`, en $\Omega$;
- $C_{\text{EN}}$ es la capacitancia conectada entre `CHIP_PU` y `GND`, en F;
- $\eta$ es la razón adimensional umbral/alimentación ($\eta = 0{,}25$ para salir de $V_{IL\_nRST}$ en $0{,}2877\,\tau$, y $\eta = 0{,}75$ para alcanzar $V_{IH\_nRST}$ en $1{,}3863\,\tau$).

Con los valores recomendados por Espressif ($R_{\text{EN}} = 10\ \text{k}\Omega$ y $C_{\text{EN}} = 1\ \mu\text{F}$, $\tau = 10\ \text{ms}$; F01, p. 8), un escalón ideal arroja $t(0{,}25) = 2{,}88\ \text{ms}$ y $t(0{,}75) = 13{,}86\ \text{ms}$, cumpliendo con holgura $t_{\text{RST}} \ge 50\ \mu\text{s}$ y $t_{\text{STBL}} \ge 50\ \mu\text{s}$.

Sin embargo, en nodos autónomos alimentados por cosecha solar, supercondensadores o baterías en carga lenta, la tensión del riel no es un escalón sino una rampa finita. Modelando la subida del riel como $V_{\text{rail}}(t) = (V_{DD,\text{nom}}/t_{\text{ramp}})\,t$ para $0 \le t \le t_{\text{ramp}}$ y $V_{\text{rail}}(t) = V_{DD,\text{nom}}$ para $t > t_{\text{ramp}}$, la ecuación diferencial del filtro RC de primer orden, $\tau\,\frac{dV_{\text{CHIP\_PU}}}{dt} + V_{\text{CHIP\_PU}} = V_{\text{rail}}(t)$ con $V_{\text{CHIP\_PU}}(0) = 0$, tiene por solución exacta:

$$
V_{\text{CHIP\_PU}}(t) =
\begin{cases}
\dfrac{V_{DD,\text{nom}}}{t_{\text{ramp}}}\left[t - \tau\left(1 - e^{-t/\tau}\right)\right] & \text{si } 0 \le t \le t_{\text{ramp}} \\[10pt]
V_{DD,\text{nom}} - \dfrac{V_{DD,\text{nom}}\,\tau}{t_{\text{ramp}}}\left(1 - e^{-t_{\text{ramp}}/\tau}\right)e^{-(t - t_{\text{ramp}})/\tau} & \text{si } t > t_{\text{ramp}}
\end{cases}
\tag{1.8}
$$

donde:

- $V_{DD,\text{nom}}$ es la tensión estacionaria nominal del riel de alimentación (típicamente $3{,}30\ \text{V}$), en V;
- $t_{\text{ramp}}$ es el tiempo que emplea la fuente en subir linealmente de $0\ \text{V}$ a $V_{DD,\text{nom}}$, en s;
- $\tau = R_{\text{EN}} C_{\text{EN}}$ es la constante de tiempo de la red RC en `CHIP_PU`, en s.

La Ec. (1.8) demuestra por qué una red RC pasiva fracasa ante fuentes lentas: cuando $t_{\text{ramp}} \gg \tau$, el desfase asintótico entre el riel y `CHIP_PU` se reduce a $(V_{DD,\text{nom}}/t_{\text{ramp}})\,\tau$. Como el umbral de habilitación $V_{IH\_nRST} = 0{,}75\,V_{DD,\text{nom}} = 2{,}475\ \text{V}$ es **menor** que los $2{,}80\ \text{V}$ exigidos para dar por estabilizados los rieles en la Fig. 2-3 de F07, para $\tau = 10\ \text{ms}$ basta que $t_{\text{ramp}}$ supere $46{,}15\ \text{ms}$ (bajo el criterio dinámico $0{,}75\,V_{\text{rail}}(t)$) o $101{,}01\ \text{ms}$ (incluso exigiendo $2{,}475\ \text{V}$ absolutos) para que `CHIP_PU` libere el reinicio **antes** de que los rieles alcancen $2{,}80\ \text{V}$, haciendo $t_{\text{STBL}} < 50\ \mu\text{s}$ (e incluso negativo). Esto fundamenta matemáticamente la directriz de F01 (pp. 8–9): ante subidas o caídas lentas de potencia, conmutaciones frecuentes o sistemas fotovoltaicos, es obligatorio sustituir o complementar la red RC con un **circuito integrado supervisor de tensión (*power monitor / reset IC*) con umbral de disparo en torno a $3{,}0\ \text{V}$**.

### 1.2.4 Jerarquía de reinicios y detector interno de caída de tensión (*Brownout*)

El ESP32-S3 implementa cuatro niveles jerárquicos de reinicio [F07, Sección 4.1.3.2, p. 41; F08, Sección 7.1, pp. 526–528]:

1. **CPU Reset:** reinicia exclusivamente el núcleo `CPU0` (`PROCPU`) o `CPU1` (`APPCPU`) hacia su vector de arranque; si proviene de `CPU0`, reinicia también los registros del controlador de permisos (`PMS`). Conserva los datos en memoria interna.
2. **Core Reset:** reinicia todo el sistema digital excepto el dominio RTC (incluye `CPU0`, `CPU1`, periféricos, Wi-Fi, Bluetooth LE y GPIOs digitales). Se activa, entre otros casos, al despertar de *Deep-sleep* (código `0x05`), por reinicio de sistema por software (`0x03`), por *watchdogs* digitales `MWDT0`/`MWDT1` (`0x07`, `0x08`) o por error CRC de *eFuse* (`0x14`).
3. **System Reset:** reinicia el sistema digital completo **incluyendo** el subsistema RTC (`RWDT` de sistema `0x10`, *Super Watchdog* `0x12`, detección de *glitch* de reloj `0x13` o *brownout* configurado como reinicio de sistema `0x0F`), preservando aún el contenido de la SRAM interna.
4. **Chip Reset:** reinicia físicamente la totalidad del circuito integrado (código `0x01` en el encendido por `CHIP_PU`, o por *brownout* / *Super Watchdog* cuando así se configura). **Propiedad crítica:** únicamente un *Chip Reset* vuelve a muestrear y capturar en los pestillos internos (*latches*) el estado físico de los pines de *strapping* [F07, Sección 3, p. 32; F08, Sección 8.1, p. 534].

Para proteger el nodo frente a caídas de alimentación una vez arrancado, el bloque `RTC_CNTL` incorpora un detector analógico de caída de tensión (*Brownout Detector*, BOD) de ultra bajo consumo, activo permanentemente mientras el chip está energizado [F08, Sección 10.3.4.4, pp. 574–576]. Este comparador vigila simultáneamente los rieles `VDD3P3` (`VDDA1`/`VDDA2`), `VDD3P3_RTC` y `VDD3P3_CPU` frente a un umbral predefinido $V_{\text{BOD}} = 2{,}7\ \text{V}$ por defecto. Al caer cualquiera de esos rieles por debajo de $V_{\text{BOD}}$, el BOD puede apagar de inmediato bloques de alto consumo (amplificador PA, LNA y memoria Flash mediante los bits `RTC_CNTL_BROWN_OUT_PD_RF_ENA` y `RTC_CNTL_BROWN_OUT_CLOSE_FLASH_ENA` del registro `RTC_CNTL_RTC_BROWN_OUT_REG` en `0x6000_80E8`; F08, p. 623) para conceder margen temporal a la lógica digital y ejecutar:

- **`mode0`** (`RTC_CNTL_BROWN_OUT_ENA = 1`): activa un contador de filtrado que dispara una interrupción tras `RTC_CNTL_BROWN_OUT_INT_WAIT` ciclos y, si la subtensión persiste hasta `RTC_CNTL_BROWN_OUT_RST_WAIT` y `RTC_CNTL_BROWN_OUT_RST_ENA = 1`, emite un *System Reset* o un *Chip Reset* según `RTC_CNTL_BROWN_OUT_RST_SEL`, registrando el código `0x0F` en `RTC_CNTL_RTC_RESET_STATE_REG` (`0x6000_8038`).
- **`mode1`** (`RTC_CNTL_BROWN_OUT_ANA_RST_EN = 1`): fuerza un *System Reset* directo desde el comparador analógico.

### 1.2.5 Pines de *strapping*, divisores resistivos e interacción con *eFuses*

Durante cada *Chip Reset*, cuatro pines denominados pines de *strapping* (`GPIO0`, `GPIO3`, `GPIO45` y `GPIO46`) son muestreados por pestillos hardware cuyo contenido queda congelado hasta que el chip se apaga o sufre otro *Chip Reset*, liberando dichos pines para operar como E/S convencionales tras finalizar la ventana de retención [F07, Sección 3, pp. 32–35; F08, Cap. 8, pp. 534–538]. El firmware puede inspeccionar en cualquier momento los bits capturados leyendo el campo de solo lectura `GPIO_STRAPPING[5:0]` del registro `GPIO_STRAP_REG` (`0x6000_4038`; F08, Registro 6.15, p. 506). La Tabla 1.2 resume su configuración eléctrica por defecto y las funciones gobernadas.

**Tabla 1.2 — Pines de *strapping* del ESP32-S3, bits en `GPIO_STRAP_REG` y funciones en el arranque (según F07, Tablas 3-1 a 3-5; F08, Registro 6.15 y Tablas 8.1-1 a 8.5-1).**

| Pin (N.º QFN56) | Dominio | Configuración interna en reset | Valor por defecto | Bit en `GPIO_STRAP_REG` | Función que gobierna al liberar `CHIP_PU` |
|---|---|---|---|---|---|
| `GPIO0` (pin 5) | `VDD3P3_RTC` | *Weak pull-up* ($R_{PU} \approx 45\ \text{k}\Omega$) | `1` | `bit 3` | Selección de modo de arranque junto con `GPIO46` (Tabla 1.3) |
| `GPIO46` (pin 52) | `VDD3P3_CPU` | *Weak pull-down* ($R_{PD} \approx 45\ \text{k}\Omega$) | `0` | `bit 2` | Selección de modo de arranque cuando `GPIO0 = 0`, y control de mensajes ROM en `UART0` si `EFUSE_UART_PRINT_CONTROL` $\in \{1, 2\}$ |
| `GPIO45` (pin 51) | `VDD3P3_CPU` | *Weak pull-down* ($R_{PD} \approx 45\ \text{k}\Omega$) | `0` | `bit 4` | Tensión de `VDD_SPI` cuando `EFUSE_VDD_SPI_FORCE = 0`: `0` $\to 3{,}3\ \text{V}$ (vía $R_{SPI}$); `1` $\to 1{,}8\ \text{V}$ (regulador interno) |
| `GPIO3` (pin 8) | `VDD3P3_RTC` | **Flotante** (sin *pull* interno) | Indefinido | `bit 5` | Origen de señales JTAG solo si `EFUSE_DIS_PAD_JTAG = 0`, `EFUSE_DIS_USB_JTAG = 0` y `EFUSE_STRAP_JTAG_SEL = 1`: `1` $\to$ USB Serial/JTAG; `0` $\to$ pines `MTDI`/`MTCK`/`MTMS`/`MTDO` |

**Tabla 1.3 — Combinaciones documentadas de modo de arranque al liberar el reinicio (según F07, Tabla 3-3, p. 33; F08, Tabla 8.2-1, p. 535).**

| Modo de arranque | `GPIO0` | `GPIO46` | `GPIO1` | `GPIO2` | Comportamiento de la ROM |
|---|---|---|---|---|---|
| *SPI Boot* (por defecto) | `1` | Ignorado | Ignorado | Ignorado | Carga el bootloader de 2.ª etapa desde Flash SPI a SRAM (*Normal Flash Boot*, compatible con *Secure Boot*) o ejecuta *Direct Boot* |
| *Joint Download Boot* | `0` | `0` | Ignorado | Ignorado | Habilita descarga de firmware a Flash o SRAM mediante USB-Serial-JTAG, USB-OTG o `UART0` |
| *SPI Download Boot* | `0` | `1` | `1` | `0` | Habilita descarga por interfaz SPI esclava (`GPIO1` y `GPIO2` no son *strapping*, pero deben reservarse en estos niveles) |

> **Advertencia normativa (F08, Sección 8.1, p. 535):** únicamente deben emplearse las combinaciones documentadas en la Tabla 1.3 (por ejemplo, evitar `GPIO0 = 0` con `GPIO46 = 1` salvo que se implemente deliberadamente *SPI Download Boot* fijando `GPIO1 = 1` y `GPIO2 = 0`), ya que patrones no documentados pueden inducir comportamientos inesperados en la ROM.

Para que los pestillos capturen niveles lógicos inequívocos, toda señal externa conectada a los pines de *strapping* debe cumplir dos requisitos temporales respecto del cruce de `CHIP_PU` por $V_{IH\_nRST}$ [F01, Tabla 8 y Fig. 9, pp. 14–15; F07, Tabla 3-2 y Fig. 3-1, p. 33]:

- **Tiempo de establecimiento ($t_{\text{SU}} \ge 0\ \text{ms}$):** el nivel lógico válido ($V \ge V_{IH} = 0{,}75\,V_{DD}$ o $V \le V_{IL} = 0{,}25\,V_{DD}$) debe estar estabilizado **antes o en el mismo instante** en que `CHIP_PU` alcanza $V_{IH\_nRST}$.
- **Tiempo de retención ($t_{\text{H}} \ge 3\ \text{ms}$):** el nivel debe mantenerse estable al menos **$3\ \text{ms}$ después** de que `CHIP_PU` haya superado $V_{IH\_nRST}$, antes de conmutar el pin para uso general.

Cuando un diseño requiere sobrescribir el estado por defecto de un pin con resistencia interna ($R_{PD} = 45\ \text{k}\Omega$ típ. en `GPIO45`/`GPIO46` o $R_{PU} = 45\ \text{k}\Omega$ típ. en `GPIO0`; F07, Tabla 5-4, p. 65) mediante una resistencia externa $R_{\text{ext,PU}}$ hacia $V_{DD}$ o $R_{\text{ext,PD}}$ hacia `GND`, se forma un divisor resistivo. Exigiendo que la tensión en el pin supere $V_{IH} = 0{,}75\,V_{DD}$ o quede por debajo de $V_{IL} = 0{,}25\,V_{DD}$ (despreciando $|I_{IH}|, |I_{IL}| \le 50\ \text{nA}$):

$$
V_{\text{pin,H}} = V_{DD}\,\frac{R_{PD}}{R_{\text{ext,PU}} + R_{PD}} \ge 0{,}75\,V_{DD} \implies R_{\text{ext,PU}} \le \frac{R_{PD}}{3}
\tag{1.9}
$$

$$
V_{\text{pin,L}} = V_{DD}\,\frac{R_{\text{ext,PD}}}{R_{PU} + R_{\text{ext,PD}}} \le 0{,}25\,V_{DD} \implies R_{\text{ext,PD}} \le \frac{R_{PU}}{3}
\tag{1.10}
$$

donde:

- $R_{PD}$ y $R_{PU}$ son las resistencias internas débiles de *pull-down* y *pull-up* del pad CMOS ($45\ \text{k}\Omega$ típicos en F07, Tabla 5-4, sin valores mínimo ni máximo garantizados por la hoja técnica), en $\Omega$;
- $R_{\text{ext,PU}}$ y $R_{\text{ext,PD}}$ son las resistencias externas empleadas para forzar nivel alto o nivel bajo respectivamente, en $\Omega$.

Con el valor típico de $45\ \text{k}\Omega$, el umbral límite teórico sin margen es $15\ \text{k}\Omega$. Dado que en procesos CMOS de $40\ \text{nm}$ las resistencias integradas en polisilicio o canal débil presentan tolerancias anchas de fabricación y temperatura, una resistencia externa de $4{,}7\ \text{k}\Omega$ a $10\ \text{k}\Omega$ garantiza el nivel lógico incluso si $R_{PD}$ o $R_{PU}$ descendiera un $30\ \%$ respecto de su valor típico (hasta $31{,}5\ \text{k}\Omega$). Recíprocamente, si un circuito periférico conectado a `GPIO0` (como la resistencia compuerta-fuente $R_{GS}$ a masa de un MOSFET externo) actúa como carga involuntaria a `GND` sin añadir *pull-up* externo en `GPIO0`, basta una resistencia $R_{GS} \le 135\ \text{k}\Omega$ para hacer caer $V_{\text{GPIO0}}$ por debajo de $0{,}75\,V_{DD}$ y provocar fallos aleatorios de arranque en frío.

### 1.2.6 *Glitches* de encendido en GPIOs y banda prohibida de arranque en pines ADC

Además de los pines de *strapping*, dos fenómenos transitorios documentados en F01 y F07 afectan la seguridad física de actuadores y la fiabilidad de arranque del SoC:

1. **Pulsos espurios (*glitches*) durante el encendido [F01, Tabla 10, p. 17; F07, Tabla 2-2, pp. 18–19]:**
   - `GPIO1` a `GPIO17`, `XTAL_32K_P` (`GPIO15`) y `XTAL_32K_N` (`GPIO16`) emiten un pulso de salida a nivel bajo (*low-level glitch*) de **$60\ \mu\text{s}$ típicos** durante la energización.
   - `GPIO18` presenta tanto un *glitch* a nivel bajo como un *glitch* a nivel alto, ambos de **$60\ \mu\text{s}$ típicos**.
   - `GPIO19` (`USB_D-`) presenta un *glitch* a nivel bajo ($60\ \mu\text{s}$) y **dos *glitches* a nivel alto** de $60\ \mu\text{s}$ cada uno dentro de una ventana total con retardo de **$3{,}2\ \text{ms}$**; además, en `GPIO20` (`USB_D+`) queda habilitado por defecto el *pull-up* interno del controlador USB (`USB_PU`) y ocurren un *pull-down glitch* ($60\ \mu\text{s}$) más **dos *glitches* a nivel alto** de $60\ \mu\text{s}$ dentro de una ventana de **$2{,}0\ \text{ms}$**.
   - Por tanto, nunca debe conectarse la etapa de disparo de una electroválvula, bomba dosificadora o relé sin enclavamiento directamente a `GPIO18`, `GPIO19` o `GPIO20` (para cargas activas en alto), ni cargas activas en bajo rápidas sin filtrado a `GPIO1`–`GPIO19`. En cambio, pines del dominio `VDD3P3_CPU` libres de memoria Octal y JTAG, como `GPIO38`, `GPIO47` o `GPIO48` (con precaución de que en variantes de $1{,}8\ \text{V}$ como `WROOM-1-N16R16V` `IO47`/`IO48` operan a $1{,}8\ \text{V}$ según F09, p. 41) o `GPIO21`, no figuran en la tabla de *glitches* de encendido.

2. **Banda prohibida de tensión en pines ADC durante los primeros $5\ \text{ms}$ del arranque [F01, Sección 1.3.3, p. 9, y Sección 1.3.11, p. 18]:**
   Cuando se utiliza la función analógica ADC en cualquiera de sus 20 canales (`GPIO1`–`GPIO10` en `ADC1` y `GPIO11`–`GPIO20` en `ADC2`; F01, Tabla 11, p. 18), la guía de diseño establece una restricción estricta: durante los **primeros $5\ \text{ms}$** posteriores al instante en que `CHIP_PU` alcanza $0{,}75 \times V_{DD}$, la tensión presente en los pines ADC debe cumplir:

$$
V_{\text{ADC}}(t) \le 1{,}4\ \text{V} \quad \text{o} \quad V_{\text{ADC}}(t) > 2{,}0\ \text{V}, \qquad \forall\, t \in \left[t_{\text{CHIP\_PU},0{,}75},\; t_{\text{CHIP\_PU},0{,}75} + 5\ \text{ms}\right]
\tag{1.11}
$$

donde:

- $V_{\text{ADC}}(t)$ es la tensión instantánea presente en el pin configurado para medición analógica, en V;
- $t_{\text{CHIP\_PU},0{,}75}$ es el instante en que `CHIP_PU` cruza el umbral $0{,}75 \times V_{\text{VDD3P3\_RTC}}$ en cualquier arranque del SoC, en s.

Si un transductor analógico (como una sonda capacitiva de humedad o un divisor resistivo de termistor/batería) impone una tensión en reposo comprendida dentro del intervalo prohibido $(1{,}4\ \text{V},\ 2{,}0\ \text{V}]$ al energizarse la placa, el arranque del ESP32-S3 puede verse comprometido [F01, p. 9]. Cuando el sensor no garantiza permanecer fuera de esa ventana por sí solo, F01 (p. 18) exige intercalar un interruptor electrónico de alimentación (*high-side load switch* o MOSFET canal P) controlado por GPIO para energizar el circuito externo del sensor **únicamente después** de que el SoC haya completado el arranque.

---

## 1.3 Implementación práctica paso a paso

### 1.3.1 Diseño del esquemático de potencia, supervisión de `CHIP_PU` y *strapping*

A continuación se describe la secuencia reproducible para diseñar e inspeccionar el bloque base de un nodo industrial con ESP32-S3 (aplicable tanto a diseño discreto con chip QFN56 como a integración con módulo `ESP32-S3-WROOM-1`/`1U`, indicando las diferencias):

1. **Entrada principal de alimentación ($3{,}3\ \text{V}$, capacidad continua $\ge 500\ \text{mA}$):**
   - Instalar en el punto de entrada de alimentación a la PCB un diodo supresor de transitorios ESD/TVS unidireccional apto para riel de $3{,}3\ \text{V}$ (tensión inversa de trabajo $V_{RWM} = 3{,}3\ \text{V}$ a $3{,}6\ \text{V}$, respetando el máximo absoluto de $3{,}6\ \text{V}$ de F07, Tabla 5-1) seguido de un condensador de reserva de al menos $10\ \mu\text{F}$ (en módulos `WROOM-1`, F09 Fig. 9-1 emplea $22\ \mu\text{F} + 0{,}1\ \mu\text{F}$ inmediatos al pin `3V3`).
   - Si el regulador primario tiene respuesta lenta ($t_{\text{resp}} \ge 30\ \mu\text{s}$, típico en LDOs de micropotencia) o alta impedancia de fuente, dimensionar la capacitancia efectiva adicional mediante la Ec. (1.4) usando un condensador de polímero o tantalio de bajo ESR para absorber los picos de $340\ \text{mA}$ sin caer por debajo de $3{,}05\ \text{V}$.
   - Fijar la tensión nominal del regulador en $3{,}30\ \text{V}$ ($\pm 1\ \%$) si la línea de producción grabará *eFuses* en placa, cumpliendo la cota $\text{VDD3P3\_CPU} \le 3{,}3\ \text{V}$ [F07, Tabla 5-2, Nota 3].

2. **Desacoplo local por pin (diseño discreto QFN56; ya integrado bajo blindaje si se usa `WROOM-1`):**
   - **Pines 2 y 3 (`VDD3P3`):** colocar red en $\Pi$/LC con $10\ \mu\text{F}$ y $1\ \mu\text{F}$ del lado del riel, inductor serie de RF ($2{,}0\ \text{nH} \pm 0{,}1\ \text{nH}$ con corriente nominal $\ge 500\ \text{mA}$; F01, p. 8; F09, Fig. 8-1) y condensadores de $0{,}1\ \mu\text{F}$ y $10\ \text{nF}$ pegados a los pines 2 y 3.
   - **Pines 55 y 56 (`VDDA`):** ubicar $1\ \mu\text{F}$ más dos condensadores de $0{,}1\ \mu\text{F}$ X7R lo más cerca posible de ambos pines.
   - **Pin 20 (`VDD3P3_RTC`) y Pin 46 (`VDD3P3_CPU`):** colocar un condensador de $0{,}1\ \mu\text{F}$ X7R adyacente a cada pin con vía directa al plano `GND`.
   - **Pin 29 (`VDD_SPI`):** conectar únicamente $0{,}1\ \mu\text{F}$ y $1\ \mu\text{F}$ X7R junto al pin 29 (sin añadir electrolíticos ni cerámicos de decenas de microfaradios; F01, p. 7). Verificar con la Ec. (1.2) la compatibilidad de $V_{DD,\text{flash,min}}$ con la caída $I_{\text{flash,max}} \times 14\ \Omega$.

3. **Circuito de habilitación y reinicio en `CHIP_PU` (pin 4 en QFN56 / pin 3 `EN` en `WROOM-1`):**
   - *Nota crítica sobre módulos:* en el interior del `ESP32-S3-WROOM-1`, la resistencia `R1` de $10\ \text{k}\Omega$ hacia `VDD33` viene marcada como **`10K(NC)` (no poblada)** [F09, Fig. 8-1, p. 39]. En consecuencia, `EN` queda flotante si la placa base no instala la red externa.
   - **Alimentación de red eléctrica o DC-DC rápido ($t_{\text{ramp}} \le 20\ \text{ms}$):** conectar $R_{\text{EN}} = 10\ \text{k}\Omega$ entre `VDD3P3_RTC` (`3V3`) y `CHIP_PU`, y $C_{\text{EN}} = 1\ \mu\text{F}$ X7R entre `CHIP_PU` y `GND` con pista mínima para evitar acoplamiento radiado [F01, p. 8]. Si se añade pulsador manual de reinicio a `GND`, colocar una resistencia serie de $100\ \Omega$ a $470\ \Omega$ en serie con el contacto mecánico para limitar el pico de descarga capacitiva de $C_{\text{EN}}$.
   - **Alimentación por batería, panel solar o ambientes con microcortes:** sustituir la red RC simple por un supervisor de tensión de drenador abierto (*open-drain*) con umbral de disparo $V_{\text{IT-}} \approx 3{,}00\ \text{V}$ (superior a $2{,}80\ \text{V}$ y a $V_{\text{BOD}} = 2{,}70\ \text{V}$) y retardo de liberación $t_d \ge 10\ \text{ms}$ (superior a $t_{\text{STBL}} = 50\ \mu\text{s}$), acompañado de un *pull-up* de $10\ \text{k}\Omega$ a `VDD3P3_RTC` y un condensador de inmunidad a ruido de $10\ \text{nF}$ junto a `CHIP_PU`.

4. **Red determinista de *strapping* y seccionamiento de sensores ADC:**
   - **`GPIO0`:** instalar resistencia externa de *pull-up* de $10\ \text{k}\Omega$ a `VDD3P3_RTC` [F01, p. 15]. Si existe botón o transistor de programación para forzar descarga, no colocar condensador en paralelo mayor que $10\ \text{nF}$ (y preferiblemente omitirlo).
   - **`GPIO45`:** dejar libre de cargas con *pull-up* hacia rieles positivos. En diseños con Flash/PSRAM de $3{,}3\ \text{V}$, añadir un *pull-down* externo de seguridad de $10\ \text{k}\Omega$ si el pin sale a conectores de placa, y programar en producción `EFUSE_VDD_SPI_FORCE = 1` y `EFUSE_VDD_SPI_TIEH = 1` (o `0` si la memoria es de $1{,}8\ \text{V}$) para independizar definitivamente `VDD_SPI` de `GPIO45` [F01, p. 4; F07, Tabla 3-4].
   - **`GPIO46`:** mantener a nivel bajo en el arranque (su *pull-down* interno de $45\ \text{k}\Omega$ basta si no tiene fugas entrantes; si se conecta a un periférico, añadir *pull-down* de $10\ \text{k}\Omega$ para asegurar capacidad de entrar en *Joint Download Boot* cuando `GPIO0 = 0`).
   - **`GPIO3`:** nunca dejarlo en alta impedancia si se quema `EFUSE_STRAP_JTAG_SEL = 1`; si se usa como GPIO ordinario, definir su nivel mediante resistencia externa o habilitando `WPU`/`WPD` en la inicialización de software [F01, p. 15; F07, p. 34].
   - **Sensores analógicos en `ADC1` (`GPIO1`–`GPIO10`):** colocar el filtro cerámico de $0{,}1\ \mu\text{F}$ (`100 nF`) entre el pin ADC y `GND` [F01, p. 18; F07, p. 66] y alimentar los divisores o sondas analógicas mediante un interruptor de carga gobernado por un GPIO libre de *glitches* (p. ej., `GPIO21` o `GPIO38`), activándolo en firmware una vez superados los $5\ \text{ms}$ iniciales de la Ec. (1.11).

### 1.3.2 Auditoría posarranque en firmware (C / ESP-IDF)

Antes de inicializar buses de campo o activar etapas de potencia, el firmware industrial debe auditar qué causa provocó el último arranque y qué valores capturaron los pestillos de *strapping*, verificando que coincidan con el hardware esperado.

**Suposiciones explícitas y modos de fallo del fragmento de firmware:**
- Se asume compilación bajo ESP-IDF v5.x / v6.x sobre objetivo `esp32s3`, empleando las direcciones físicas documentadas en **F08**: `GPIO_STRAP_REG` en `0x60004038` (Cap. 4, Tabla 4.3-3, p. 408 y Registro 6.15, p. 506), `RTC_CNTL_RTC_RESET_STATE_REG` en `0x60008038` (Registro 10.12, p. 593) y `RTC_CNTL_RTC_BROWN_OUT_REG` en `0x600080E8` (Registro 10.51, p. 623).
- **Advertencia lógica:** `GPIO_STRAP_REG` refleja el valor retenido en el último *Chip Reset* (`0x01` o *brownout* configurado como *Chip Reset*), **no** el nivel instantáneo actual de los pines ni cambios ocurridos durante un *Core Reset* (como el despertar de *Deep-sleep*, código `0x05`).
- **Advertencia física:** si el registro reporta reiteradamente causa `0x0F` (*Brown-out system reset*), deshabilitar el detector de *brownout* por software (`RTC_CNTL_BROWN_OUT_ENA = 0`) es una práctica peligrosa que conduce a corrupción silenciosa de la tabla de particiones o de `nvs` durante borrados Flash por debajo de $2{,}7\ \text{V}$.

```c
/* Auditoría temprana de arranque, strapping y brownout en ESP32-S3 (Capítulo 1).
 * Fuentes: ESP32-S3 TRM v1.8 (F08), Tabla 4.3-3 (p. 408), Reg. 6.15 (p. 506),
 *          Tabla 7.1-1 (p. 528), Reg. 10.12 (p. 593) y Reg. 10.51 (p. 623).
 */
#include <stdint.h>
#include <stdbool.h>
#include "esp_log.h"
#include "esp_err.h"

/* Direcciones físicas verificadas en F08 (Tabla 4.3-3 y resúmenes de registros) */
#define S3_GPIO_BASE_ADDR                  0x60004000UL
#define S3_RTC_CNTL_BASE_ADDR              0x60008000UL

#define S3_GPIO_STRAP_REG                  (*(volatile const uint32_t *)(S3_GPIO_BASE_ADDR + 0x0038UL))
#define S3_RTC_RESET_STATE_REG             (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE_ADDR + 0x0038UL))
#define S3_RTC_BROWN_OUT_REG               (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE_ADDR + 0x00E8UL))

/* Máscaras de bits de GPIO_STRAP_REG (F08, Reg. 6.15, p. 506) */
#define S3_STRAP_GPIO46_BIT                (1UL << 2)
#define S3_STRAP_GPIO0_BIT                 (1UL << 3)
#define S3_STRAP_GPIO45_BIT                (1UL << 4)
#define S3_STRAP_GPIO3_BIT                 (1UL << 5)

/* Códigos de reinicio en RTC_CNTL_RESET_CAUSE_PROCPU [5:0] (F08, Tabla 7.1-1, p. 528) */
#define S3_RESET_CODE_CHIP_RESET           0x01U
#define S3_RESET_CODE_SW_SYS               0x03U
#define S3_RESET_CODE_DEEPSLEEP            0x05U
#define S3_RESET_CODE_BROWNOUT             0x0FU
#define S3_RESET_CODE_RWDT_SYS             0x10U
#define S3_RESET_CODE_SUPER_WDT            0x12U
#define S3_RESET_CODE_GLITCH               0x13U
#define S3_RESET_CODE_EFUSE_CRC            0x14U

typedef struct {
    uint8_t reset_cause_procpu;
    uint8_t reset_cause_appcpu;
    bool    strap_gpio0;
    bool    strap_gpio3;
    bool    strap_gpio45;
    bool    strap_gpio46;
    bool    bod_enabled;
    bool    bod_rst_enabled;
    bool    bod_rst_is_chip_reset;
} s3_boot_audit_t;

static const char *TAG = "BOOT_AUDIT";

esp_err_t s3_audit_boot_and_strapping(s3_boot_audit_t *out, bool expect_vdd_spi_3v3)
{
    if (out == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    const uint32_t rst_reg   = S3_RTC_RESET_STATE_REG;
    const uint32_t strap_reg = S3_GPIO_STRAP_REG;
    const uint32_t bod_reg   = S3_RTC_BROWN_OUT_REG;

    out->reset_cause_procpu    = (uint8_t)(rst_reg & 0x3FU);
    out->reset_cause_appcpu    = (uint8_t)((rst_reg >> 6) & 0x3FU);
    out->strap_gpio46          = (strap_reg & S3_STRAP_GPIO46_BIT) != 0U;
    out->strap_gpio0           = (strap_reg & S3_STRAP_GPIO0_BIT)  != 0U;
    out->strap_gpio45          = (strap_reg & S3_STRAP_GPIO45_BIT) != 0U;
    out->strap_gpio3           = (strap_reg & S3_STRAP_GPIO3_BIT)  != 0U;

    /* Bits verificados en F08, Reg. 10.51 (p. 623): bit 30 ENA, bit 26 RST_ENA, bit 27 RST_SEL */
    out->bod_enabled           = (bod_reg & (1UL << 30)) != 0U;
    out->bod_rst_enabled       = (bod_reg & (1UL << 26)) != 0U;
    out->bod_rst_is_chip_reset = (bod_reg & (1UL << 27)) != 0U;

    ESP_LOGI(TAG, "PROCPU_RST=0x%02X APPCPU_RST=0x%02X | STRAP[IO0=%d IO45=%d IO46=%d IO3=%d]",
             out->reset_cause_procpu, out->reset_cause_appcpu,
             out->strap_gpio0, out->strap_gpio45, out->strap_gpio46, out->strap_gpio3);

    if (!out->bod_enabled) {
        ESP_LOGE(TAG, "PELIGRO: Detector de brownout deshabilitado; riesgo de corrupcion Flash");
        return ESP_ERR_INVALID_STATE;
    }

    if (out->reset_cause_procpu == S3_RESET_CODE_BROWNOUT) {
        ESP_LOGW(TAG, "ALERTA DE POTENCIA: Reinicio previo por brownout (0x0F < 2,7 V)");
    }

    if (expect_vdd_spi_3v3 && out->strap_gpio45) {
        ESP_LOGW(TAG, "ADVERTENCIA HARDWARE: GPIO45 capturado en 1 al arrancar; "
                      "seguro solo si EFUSE_VDD_SPI_FORCE=1 y EFUSE_VDD_SPI_TIEH=1");
    }

    return ESP_OK;
}
```

### 1.3.3 Herramienta de cálculo y verificación eléctrica en Python

El siguiente módulo en Python 3 (biblioteca estándar, sin dependencias externas, ejecutable con `python3 -W error`) implementa las ecuaciones (1.1) a (1.10) para verificar márgenes de `VDD_SPI`, bancos de condensadores de desacoplo, curvas exactas de `CHIP_PU` bajo rampa finita y divisores en pines de *strapping*.

```python
"""Verificación eléctrica de alimentación, CHIP_PU y strapping del ESP32-S3 (capítulo 1)."""
import math

R_SPI_TYP_OHM = 14.0        # F07, Tabla 5-3 (p. 65)
R_PULL_TYP_OHM = 45_000.0   # F07, Tabla 5-4 (p. 65): R_PU = R_PD = 45 kOhm típ.
V_RAIL_STBL_TH = 2.80       # F07, Fig. 2-3 (p. 30): umbral de rieles para medir t_STBL
T_STBL_MIN_S = 50e-6        # F07, Tabla 2-13 (p. 30): 50 us mín.
T_RST_MIN_S = 50e-6         # F07, Tabla 2-13 (p. 30): 50 us mín.


def margen_vdd_spi_3v3(v_rtc_min, i_flash_max, v_flash_min=2.70, r_spi=R_SPI_TYP_OHM):
    """Ecs. 1.1 y 1.2: devuelve (v_spi_min, piso_v_rtc_requerido, cumple)."""
    caida = i_flash_max * r_spi
    v_spi_min = v_rtc_min - caida
    piso_req = max(3.00, v_flash_min + caida)
    return v_spi_min, piso_req, v_rtc_min > piso_req


def banco_desacoplo_rf(delta_i_tx, t_resp_s, delta_v_max, esr_eq_ohm, k_derating=0.55):
    """Ecs. 1.3 y 1.4: capacitancia efectiva y nominal mínima ante ráfaga RF."""
    caida_esr = delta_i_tx * esr_eq_ohm
    if delta_v_max <= caida_esr:
        raise ValueError("La caída en ESR iguala o supera el margen delta_v_max admisible.")
    c_eff_min = (delta_i_tx * t_resp_s) / (delta_v_max - caida_esr)
    return c_eff_min, c_eff_min / k_derating


def v_chip_pu_rampa(t, v_dd_nom, t_ramp, tau_rc):
    """Ec. 1.8: tensión exacta en CHIP_PU para rampa lineal de 0 a v_dd_nom en t_ramp."""
    if t <= 0.0:
        return 0.0
    if t_ramp <= 0.0:
        return v_dd_nom * (1.0 - math.exp(-t / tau_rc))
    if t <= t_ramp:
        return (v_dd_nom / t_ramp) * (t - tau_rc * (1.0 - math.exp(-t / tau_rc)))
    v_fin_rampa = (v_dd_nom / t_ramp) * (t_ramp - tau_rc * (1.0 - math.exp(-t_ramp / tau_rc)))
    return v_dd_nom - (v_dd_nom - v_fin_rampa) * math.exp(-(t - t_ramp) / tau_rc)


def biseccion(fn, a, b, tol=1e-12):
    """Búsqueda determinista de raíz en [a, b] con tolerancia temporal tol."""
    fa = fn(a)
    for _ in range(100):
        m = 0.5 * (a + b)
        if b - a < tol:
            return m
        fm = fn(m)
        if fa * fm <= 0.0:
            b = m
        else:
            a, fa = m, fm
    return 0.5 * (a + b)


def auditar_rc_chip_pu(r_en_ohm, c_en_f, t_ramp_s, v_dd_nom=3.30):
    """Evalúa t_RST y t_STBL de una red RC frente a una rampa lineal de duración t_ramp_s."""
    tau = r_en_ohm * c_en_f
    if t_ramp_s <= 0.0:
        t_2v8 = 0.0
        t_vil = -tau * math.log(1.0 - 0.25)
        t_vih = -tau * math.log(1.0 - 0.75)
    else:
        t_2v8 = t_ramp_s * (V_RAIL_STBL_TH / v_dd_nom)
        cota_sup = t_ramp_s + 10.0 * tau
        t_vil = biseccion(lambda t: v_chip_pu_rampa(t, v_dd_nom, t_ramp_s, tau) - 0.25 * v_dd_nom, 0.0, cota_sup)
        t_vih = biseccion(lambda t: v_chip_pu_rampa(t, v_dd_nom, t_ramp_s, tau) - 0.75 * v_dd_nom, 0.0, cota_sup)
    t_stbl = t_vih - t_2v8
    cumple = (t_vil >= T_RST_MIN_S) and (t_stbl >= T_STBL_MIN_S)
    return {"tau_ms": tau * 1e3, "t_2v8_ms": t_2v8 * 1e3, "t_vih_ms": t_vih * 1e3,
            "t_stbl_ms": t_stbl * 1e3, "cumple": cumple}
```

### 1.3.4 Erratas y discrepancias detectadas en las fuentes primarias

Durante la inspección cruzada de **F01**, **F07**, **F08** y **F09** se identificaron tres discrepancias documentales que el ingeniero debe conocer al consultar los manuales originales:

1. **Inversión del bit `RTC_CNTL_BROWN_OUT_RST_SEL` en el texto del TRM frente al diagrama y al mapa de registros (F08, p. 576 frente a pp. 575 y 623):**
   - En la sección 10.3.4.4 (*Brownout Detector*, p. 576), la lista descriptiva afirma para `bod_mode0_rst_sel` (`RTC_CNTL_BROWN_OUT_RST_SEL`): «`0`: resets the chip; `1`: resets the system».
   - Sin embargo, tanto el esquema lógico de la Figura 10.3-9 (p. 575, donde la entrada `0` del multiplexor conduce a *System Reset* y la entrada `1` a *Chip Reset*) como la definición oficial del Registro 10.51 `RTC_CNTL_RTC_BROWN_OUT_REG (0x00E8)` (p. 623: «`1`: Chip reset `0`: System reset») establecen exactamente la polaridad opuesta.
   - **Criterio adoptado en este libro:** se toma como verdadera la definición del Registro 10.51 y de la Figura 10.3-9 (`0` = *System Reset*, valor de reset del registro; `1` = *Chip Reset*).

2. **Discrepancia entre el valor dibujado en el esquemático periférico del `WROOM-1` y el texto adjunto para el condensador de `EN` (F09, Sección 9, Fig. 9-1, p. 41):**
   - En la Figura 9-1 (*Peripheral Schematics*), el condensador `C1` conectado entre el pin `EN` y `GND` aparece rotulado como `0.1uF` junto a `R1 = TBD`.
   - En el segundo punto del texto inmediatamente inferior a la misma figura (p. 41), así como en F01 (Sección 1.3.3, p. 8), Espressif indica: «The recommended setting for the RC delay circuit is usually $R = 10\ \text{k}\Omega$ and $C = 1\ \mu\text{F}$». Con $0{,}1\ \mu\text{F}$ y $10\ \text{k}\Omega$, la constante de tiempo cae de $10\ \text{ms}$ a $1{,}0\ \text{ms}$ ($t_{0{,}75} = 1{,}39\ \text{ms}$), reduciendo diez veces la tolerancia frente a rebotes de alimentación al encender. Este libro adopta $10\ \text{k}\Omega$ y $1\ \mu\text{F}$ para fuentes rápidas, o supervisor activo para fuentes lentas.

3. **Erratas tipográficas menores en F01 y F07:**
   - En F01 (Sección 1.3.2, p. 7) aparece impreso «When using `VDDVDD_SPI_SPI` as the power supply pin...» por duplicación tipográfica de `VDD_SPI`.
   - En F07 (Tabla 3-5, p. 35) se imprime «USB Serieal/JTAG Controller» en lugar de «USB Serial/JTAG Controller». Ninguna de las dos altera valores numéricos.

---

## 1.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 1.4 — Matriz de decisiones de hardware, modos de fallo en campo y mitigaciones verificables.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Alimentación de memoria (`VDD_SPI` y `GPIO45`) | Conectar el *pull-up* de un sensor, transceptor o LED a `GPIO45` en un módulo con Flash de $3{,}3\ \text{V}$ sin quemar `EFUSE_VDD_SPI_FORCE` | Al liberar `CHIP_PU`, el pestillo captura `GPIO45 = 1`, conmutando `VDD_SPI` al LDO interno de $1{,}8\ \text{V}$. La Flash de $3{,}3\ \text{V}$ ($V_{CC,\min} = 2{,}7\ \text{V}$) no responde y el SoC entra en bucle de reinicio en ROM | Reservar `GPIO45` sin cargas hacia positivo, añadir *pull-down* de $10\ \text{k}\Omega$ si sale a conector y quemar `EFUSE_VDD_SPI_FORCE = 1` + `EFUSE_VDD_SPI_TIEH = 1` en producción (F01, p. 4; F09, p. 39) |
| Caída resistiva en `VDD_SPI` ($R_{SPI} = 14\ \Omega$) | Alimentar desde `VDD_SPI` una Flash externa especificada de $3{,}0$ a $3{,}6\ \text{V}$ con picos de $25$–$35\ \text{mA}$ sobre un riel de $3{,}30\ \text{V}$ | Caída de $350$ a $490\ \text{mV}$ en $R_{SPI}$ durante borrado de sectores o ráfaga Wi-Fi, hundiendo `VDD_SPI` por debajo de $3{,}0\ \text{V}$ y corrompiendo escrituras OTA o NVS | Emplear memorias calificadas de $2{,}7$ a $3{,}6\ \text{V}$ verificando la Ec. (1.2), o alimentar la Flash externa directamente desde el riel principal de $3{,}3\ \text{V}$ con desacoplo propio |
| Supervisión de `CHIP_PU` en nodos solares | Usar únicamente la red pasiva $R = 10\ \text{k}\Omega$, $C = 1\ \mu\text{F}$ en un nodo fotovoltaico cuya tensión sube en cientos de milisegundos al amanecer | `CHIP_PU` supera $V_{IH\_nRST}$ antes de que los rieles lleguen a $2{,}8\ \text{V}$ ($t_{\text{STBL}} < 0$); el SoC queda bloqueado en un estado metaestable sin arrancar hasta un corte manual | Instalar un supervisor de tensión (*reset IC*) con umbral de $3{,}0\ \text{V}$ e histéresis definida que retenga `CHIP_PU` bajo $V_{IL\_nRST}$ hasta que el riel supere $3{,}0\ \text{V}$ (F01, pp. 8–9) |
| Pin de arranque `GPIO0` | Omitir *pull-up* externo confiando solo en $R_{PU} = 45\ \text{k}\Omega$, o colocar $C \ge 1\ \mu\text{F}$ antirrebote en paralelo con el botón de `BOOT` | Cualquier resistencia a masa $\le 135\ \text{k}\Omega$, humedad superficial en PCB o retardo RC en `GPIO0` mayor que el de `CHIP_PU` hace muestrear `GPIO0 = 0`, dejando el nodo atrapado en *Download Boot* tras un reinicio remoto | Colocar *pull-up* externo de $10\ \text{k}\Omega$ a `VDD3P3_RTC`, eliminar condensadores grandes en `GPIO0` ($\le 10\ \text{nF}$) y, en unidades selladas sin actualización por cable, evaluar `EFUSE_DIS_DOWNLOAD_MODE` (F01, p. 15; F08, p. 536) |
| Grabación de *eFuses* en fábrica | Ajustar el riel principal a $3{,}45$–$3{,}60\ \text{V}$ para ganar margen frente a caídas de cable y programar claves de *Secure Boot* en línea | Estrés eléctrico o fallo irreversible en la matriz de fusibles por superar el límite de $3{,}3\ \text{V}$ en `VDD3P3_CPU` durante el pulso de programación | Mantener `VDD3P3_CPU` estrictamente en $3{,}30\ \text{V}$ ($\le 3{,}3\ \text{V}$) durante toda operación de escritura de *eFuses* (F07, Tabla 5-2, Nota 3, p. 64) |
| Actuadores y sensores en `GPIO1`–`GPIO20` | Conectar un MOSFET de electroválvula a `GPIO19`/`GPIO20` o una sonda analógica con salida de $1{,}65\ \text{V}$ fija a `GPIO4` (`ADC1_CH3`) | Dos pulsos espurios en alto de $60\ \mu\text{s}$ en `GPIO19`/`GPIO20` activan brevemente el actuador; la tensión de $1{,}65\ \text{V} \in (1{,}4\ \text{V},\ 2{,}0\ \text{V}]$ en el pin ADC durante los primeros $5\ \text{ms}$ perturba el arranque del SoC | Asignar actuadores críticos a GPIOs sin *glitches* (`GPIO21`, `GPIO38`, `GPIO47`/`48`) con *pull-down* de compuerta, y conmutar la alimentación de sensores ADC tras completar el arranque (F01, pp. 17–18) |

---

## 1.5 Caso de estudio cuantitativo: nodo agroindustrial con fallo intermitente de arranque y *brownout* en campo

### Planteamiento del problema

Un integrador despliega un lote piloto de nodos de telemetría basados en `ESP32-S3FN8` (Flash Quad SPI de $8\ \text{MB}$ a $3{,}3\ \text{V}$ en encapsulado, $V_{CC,\min} = 2{,}70\ \text{V}$ según F07, Tabla 1-1 y Tabla 5-11) con las siguientes características de diseño inicial:

1. **Regulación y desacoplo:** riel nominal $V_{DD,\text{nom}} = 3{,}30\ \text{V}$ con tolerancia estática combinada (referencia, línea y carga) de $\pm 1{,}5\ \%$, por lo que la tensión estacionaria mínima antes de transmitir es $V_{\text{DC,min}} = 3{,}30 \times (1 - 0{,}015) = 3{,}2505\ \text{V}$. En el banco de laboratorio se alimentó desde un convertidor síncrono rápido ($t_{\text{resp,lab}} = 10\ \mu\text{s}$), pero para la versión autónoma de campo se sustituyó por un LDO de bajo consumo más lento ($t_{\text{resp,campo}} = 50\ \mu\text{s}$, capaz de entregar la corriente estacionaria pero con ancho de banda reducido). El banco total de desacoplo en el riel de $3{,}3\ \text{V}$ consta de dos condensadores cerámicos MLCC `0603` de $22\ \mu\text{F}$ nominales ($44\ \mu\text{F}$ nominales en total), con factor de reducción por polarización DC y tolerancia $k_{\text{der}} = 0{,}55$ y $\text{ESR}_{\text{eq}} = 25\ \text{m}\Omega$.
2. **Carga dinámica:** el nodo despierta de sueño profundo y transmite tramas Wi-Fi `802.11b` a $+21\ \text{dBm}$ ($\Delta I_{\text{TX}} = 340\ \text{mA}$; F07, Tabla 5-7) mientras accede a la Flash interna ($I_{\text{flash,max}} = 25\ \text{mA}$, supuesto conservador de lectura/escritura activa).
3. **Circuito de arranque:** red pasiva recomendada $R_{\text{EN}} = 10\ \text{k}\Omega$ y $C_{\text{EN}} = 1\ \mu\text{F}$ ($\tau = 10\ \text{ms}$) en `CHIP_PU`. Al amanecer, con batería descargada y panel solar cubierto de rocío, el riel de $3{,}3\ \text{V}$ sube linealmente en $t_{\text{ramp}} = 200\ \text{ms}$.

En campo se observan dos fallos graves: (a) nodos que sufren reinicios con código `0x0F` al iniciar la conexión Wi-Fi, y (b) nodos que quedan bloqueados sin ejecutar firmware tras amaneceres nublados. Se pide diagnosticar cuantitativamente ambas causas y rediseñar las etapas afectadas.

### Resolución paso a paso

#### Paso 1 — Piso admisible en `VDD3P3_RTC` por caída en `VDD_SPI`

Con $R_{SPI} = 14\ \Omega$ (F07, Tabla 5-3) e $I_{\text{flash,max}} = 0{,}025\ \text{A}$, la caída interna de la Ec. (1.1) vale:

$$
\Delta V_{\text{SPI}} = 0{,}025\ \text{A} \times 14\ \Omega = 0{,}350\ \text{V}
$$

Aplicando la Ec. (1.2) con $V_{DD,\text{flash,min}} = 2{,}70\ \text{V}$ (F07, Tabla 5-11):

$$
V_{\text{VDD3P3\_RTC,min}} = \max(3{,}00\ \text{V},\; 2{,}70\ \text{V} + 0{,}350\ \text{V}) = 3{,}050\ \text{V}
$$

El margen máximo de hundimiento dinámico desde $V_{\text{DC,min}} = 3{,}2505\ \text{V}$ sin comprometer ni al SoC ($3{,}00\ \text{V}$) ni a la Flash interna ($3{,}050\ \text{V}$) es:

$$
\Delta V_{\max} = 3{,}2505\ \text{V} - 3{,}0500\ \text{V} = 0{,}2005\ \text{V}\ (200{,}5\ \text{mV})
$$

#### Paso 2 — Auditoría del banco de condensadores en laboratorio frente a campo

La capacitancia real efectiva de los dos MLCC de $22\ \mu\text{F}$ es $C_{\text{eff,actual}} = 44\ \mu\text{F} \times 0{,}55 = 24{,}2\ \mu\text{F}$, y la caída óhmica instantánea en $\text{ESR}_{\text{eq}} = 25\ \text{m}\Omega$ es $0{,}340\ \text{A} \times 0{,}025\ \Omega = 8{,}50\ \text{mV}$. Evaluando las ecuaciones (1.3) y (1.4):

- **En laboratorio ($t_{\text{resp,lab}} = 10\ \mu\text{s}$):**
  - Capacitancia mínima requerida: $C_{\text{eff,min}} = (0{,}340 \times 10 \times 10^{-6}) / (0{,}2005 - 0{,}0085) = 17{,}71\ \mu\text{F}$ ($32{,}20\ \mu\text{F}$ nominales).
  - Caída real con $24{,}2\ \mu\text{F}$: $\Delta V_{\text{droop,lab}} = 8{,}50\ \text{mV} + 140{,}50\ \text{mV} = 149{,}00\ \text{mV}$, dejando el valle en **$3{,}1015\ \text{V} > 3{,}050\ \text{V}$**. En el banco de pruebas el prototipo aparentaba ser completamente estable.

- **En campo ($t_{\text{resp,campo}} = 50\ \mu\text{s}$):**
  - Capacitancia mínima requerida: $C_{\text{eff,min}} = (0{,}340 \times 50 \times 10^{-6}) / 0{,}1920 = \mathbf{88{,}54}\ \mu\text{F}$ ($160{,}98\ \mu\text{F}$ nominales si se usaran solo MLCC con $k_{\text{der}} = 0{,}55$).
  - Caída real con los $24{,}2\ \mu\text{F}$ instalados: $\Delta V_{\text{droop,campo}} = 8{,}50\ \text{mV} + 702{,}48\ \text{mV} = \mathbf{710{,}98\ \text{mV}}$.
  - Tensión de valle resultante: $V_{\text{valle}} = 3{,}2505 - 0{,}7110 = \mathbf{2{,}5395\ \text{V}}$. Este valor no solo viola los $3{,}050\ \text{V}$ de `VDD_SPI`, sino que cae $160{,}5\ \text{mV}$ **por debajo del umbral $V_{\text{BOD}} = 2{,}70\ \text{V}$** del detector de *brownout* (F08, p. 574), explicando con exactitud los reinicios con código `0x0F`.

- **Corrección del banco de reserva:** se añade en paralelo un condensador sólido de polímero conductor de aluminio de $100\ \mu\text{F}$ / $6{,}3\ \text{V}$ (libre de pérdida por polarización DC; tomando conservadoramente $k_{\text{tol}} = 0{,}90$ por tolerancia de $\pm 10\ \%$, aporta $90{,}0\ \mu\text{F}$ efectivos) junto a los dos MLCC ($24{,}2\ \mu\text{F}$), reduciendo $\text{ESR}_{\text{eq}}$ del conjunto paralelo a $\approx 15\ \text{m}\Omega$ y elevando $C_{\text{eff,total}} = 114{,}2\ \mu\text{F}$. La nueva caída en campo baja a:

$$
\Delta V_{\text{droop,corr}} = 0{,}340 \times 0{,}015 + \frac{0{,}340 \times 50 \times 10^{-6}}{114{,}2 \times 10^{-6}} = 5{,}10\ \text{mV} + 148{,}86\ \text{mV} = 153{,}96\ \text{mV}
$$

Con ello, $V_{\text{valle,corr}} = 3{,}2505 - 0{,}1540 = \mathbf{3{,}0965\ \text{V}}$, recuperando margen positivo sobre $3{,}050\ \text{V}$ y quedando $396{,}5\ \text{mV}$ por encima del umbral de *brownout*.

#### Paso 3 — Diagnóstico de la rampa solar lenta en `CHIP_PU` ($t_{\text{ramp}} = 200\ \text{ms}$)

Evaluando la Ec. (1.8) con $\tau = 10\ \text{ms}$, $V_{DD,\text{nom}} = 3{,}30\ \text{V}$ y $t_{\text{ramp}} = 200\ \text{ms}$:

- Instante en que los rieles de alimentación alcanzan los $2{,}80\ \text{V}$ exigidos por la Fig. 2-3 de F07:
  $$t_{2{,}8\text{V}} = 200\ \text{ms} \times \frac{2{,}80}{3{,}30} = 169{,}70\ \text{ms}$$
- Instante en que `CHIP_PU` alcanza $2{,}475\ \text{V}$ ($0{,}75 \times 3{,}30\ \text{V}$): resolviendo $V_{\text{CHIP\_PU}}(t) = 2{,}475\ \text{V}$ en la Ec. (1.8), resulta $t = \mathbf{160{,}00\ \text{ms}}$ (cuando el riel apenas va por $2{,}640\ \text{V}$). Peor aún, frente al umbral relativo instantáneo $0{,}75\,V_{\text{rail}}(t)$, `CHIP_PU` lo cruza en $t = \mathbf{39{,}21\ \text{ms}}$ (cuando el riel apenas mide $0{,}647\ \text{V}$).
- En ambos criterios el tiempo efectivo de estabilización es negativo ($t_{\text{STBL}} = -9{,}70\ \text{ms}$ o $-130{,}49\ \text{ms}$), violando flagrantemente $t_{\text{STBL}} \ge +0{,}050\ \text{ms}$ ($50\ \mu\text{s}$).
- **Corrección de supervisión:** se reemplaza la red RC por un supervisor de voltaje con umbral fijo $V_{\text{IT}} = 3{,}00\ \text{V}$ y tiempo de retardo interno $t_d = 20\ \text{ms}$. En la misma rampa de $200\ \text{ms}$, el riel cruza $2{,}80\ \text{V}$ en $169{,}70\ \text{ms}$, alcanza $3{,}00\ \text{V}$ en $181{,}82\ \text{ms}$ y el supervisor libera `CHIP_PU` en $201{,}82\ \text{ms}$, garantizando un tiempo real de estabilización $t_{\text{STBL}} = 201{,}82 - 169{,}70 = \mathbf{+32{,}12\ \text{ms}} \gg 50\ \mu\text{s}$ con independencia de la lentitud del amanecer.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 1.5: diagnóstico de brownout RF y fallo de rampa lenta en CHIP_PU."""
import math

V_NOM = 3.30
V_DC_MIN = V_NOM * (1.0 - 0.015)          # 3,2505 V
R_SPI = 14.0                              # Ohm (F07, Tabla 5-3)
I_FLASH = 0.025                           # A
V_FLOOR = max(3.00, 2.70 + I_FLASH * R_SPI)
DV_ADM = V_DC_MIN - V_FLOOR               # 0,2005 V

DI_TX = 0.340                             # A (F07, Tabla 5-7: 802.11b @ 21 dBm)
C_EFF_MLCC = 44e-6 * 0.55                 # 24,2 uF efectivos

for escenario, t_resp in [("Laboratorio (10 us)", 10e-6), ("Campo LDO lento (50 us)", 50e-6)]:
    c_req = (DI_TX * t_resp) / (DV_ADM - DI_TX * 0.025)
    dv = DI_TX * 0.025 + (DI_TX * t_resp) / C_EFF_MLCC
    v_valle = V_DC_MIN - dv
    print(f"{escenario}: C_eff_min={c_req*1e6:.2f} uF | dV={dv*1e3:.2f} mV | V_valle={v_valle:.4f} V")

# Banco corregido: polímero 100 uF (90 uF mín.) + 2x22 uF MLCC (24,2 uF) = 114,2 uF, ESR = 15 mOhm
c_corr = 90e-6 + C_EFF_MLCC
dv_corr = DI_TX * 0.015 + (DI_TX * 50e-6) / c_corr
print(f"Campo corregido (114,2 uF): dV={dv_corr*1e3:.2f} mV | V_valle={V_DC_MIN - dv_corr:.4f} V")

# Rampa solar de 200 ms con red RC (tau = 10 ms) frente a supervisor de 3,00 V + 20 ms
t_ramp, tau = 0.200, 0.010
t_2v8 = t_ramp * (2.80 / V_NOM)
# Bisección para hallar V_CHIP_PU(t) = 2,475 V en [0, t_ramp]
a, b = 0.0, t_ramp
for _ in range(80):
    m = 0.5 * (a + b)
    vm = (V_NOM / t_ramp) * (m - tau * (1.0 - math.exp(-m / tau)))
    if vm < 0.75 * V_NOM:
        a = m
    else:
        b = m
t_pu_rc = 0.5 * (a + b)
t_pu_sup = t_ramp * (3.00 / V_NOM) + 0.020
print(f"RC en rampa 200 ms: t_2.8V={t_2v8*1e3:.2f} ms, t_PU={t_pu_rc*1e3:.2f} ms -> t_STBL={(t_pu_rc-t_2v8)*1e3:.2f} ms")
print(f"Supervisor 3,0V+20ms: t_PU={t_pu_sup*1e3:.2f} ms -> t_STBL={(t_pu_sup-t_2v8)*1e3:.2f} ms")
```

---

## 1.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de hardware

**A1.** Un ingeniero conecta el pin de interrupción de salida en colector abierto de un reloj RTC externo (con resistencia de *pull-up* de $4{,}7\ \text{k}\Omega$ a $3{,}3\ \text{V}$) al pin `GPIO45` de un módulo `ESP32-S3-WROOM-1-N8` (Flash de $8\ \text{MB}$ a $3{,}3\ \text{V}$, sin PSRAM y con *eFuses* de fábrica sin quemar). Explique qué tensión aparece en `GPIO45` durante el reinicio, qué tensión entrega `VDD_SPI` y por qué el mismo esquemático sí arrancaría en un módulo con PSRAM de $3{,}3\ \text{V}$ preconfigurado por Espressif.

*Criterio de verificación:* El divisor entre los $4{,}7\ \text{k}\Omega$ externos y $R_{PD} \approx 45\ \text{k}\Omega$ internos fija $V_{\text{GPIO45}} \approx 3{,}30 \times 45 / 49{,}7 = 2{,}99\ \text{V} > 0{,}75\,V_{DD}$ (`GPIO45 = 1`). Con `EFUSE_VDD_SPI_FORCE = 0`, `VDD_SPI` conmuta a $1{,}8\ \text{V}$ (Tabla 3-4 de F07) e inhabilita la Flash de $3{,}3\ \text{V}$. En los módulos de Espressif con PSRAM integrada, la nota de la Figura 8-1 de F09 (p. 39) documenta que la tensión de `VDD_SPI` ya viene fijada mediante *eFuse* (`EFUSE_VDD_SPI_FORCE = 1`), por lo que el nivel de `GPIO45` es ignorado.

**A2.** ¿Por qué el esquemático de una placa base para `ESP32-S3-WROOM-1` no puede dejar el pin `EN` (`CHIP_PU`) sin componentes externos asumiendo que el módulo ya incorpora su propia red de arranque?

*Criterio de verificación:* En el esquemático interno del módulo (F09, Fig. 8-1, p. 39), la resistencia `R1` conectada a `CHIP_PU` está marcada como `10K(NC)` (no montada), y la Tabla 2-1 de F07 confirma que `CHIP_PU` es una entrada analógica sin *pull-up* interno. Dejar `EN` al aire viola la prohibición expresa de F01 (p. 8, «`CHIP_PU` must not be left floating»), exponiendo el nodo a reinicios aleatorios por ruido electromagnético o bloqueo en la franja indeterminada $(0{,}25\,V_{DD},\ 0{,}75\,V_{DD})$.

**A3.** Un nodo entra en sueño profundo (*Deep-sleep*) cada 15 minutos y debe mantener cerrada una válvula biestable mediante nivel alto constante en un pin digital, además de despertar por flanco de un pluviómetro de lengüeta magnética (*reed switch*). Se proponen `GPIO42` para retener la señal y `GPIO38` para el despertar. Evalúe la viabilidad del diseño.

*Criterio de verificación:* Ambas asignaciones son inviables. Según la Tabla 9 de F01 (p. 16) y la Tabla 2-1 de F07, `GPIO38` y `GPIO42` (`MTMS`) pertenecen al dominio `VDD3P3_CPU`, cuyo regulador digital se apaga en *Deep-sleep*. Únicamente los 22 pines del dominio `VDD3P3_RTC` (`GPIO0`–`GPIO21`) operan y pueden despertar o retener estado controlado desde el subsistema RTC durante *Deep-sleep* (F01, p. 15).

**A4.** Se desea accionar mediante un MOSFET canal N (activo en nivel alto) una bomba peristáltica de fertirrigación desde `GPIO20`. Describa los dos defectos de hardware que ocurrirán en cada encendido o reinicio del sistema.

*Criterio de verificación:* Primero, por defecto `GPIO20` habilita en reset y posreset la resistencia de *pull-up* del transceptor USB (`USB_PU`; F01, Tabla 9, p. 16), polarizando la compuerta del MOSFET en alto hasta que el firmware reconfigure `IO_MUX_MCU_SEL`. Segundo, durante el encendido `GPIO20` emite dos *glitches* activos de salida en nivel alto de $60\ \mu\text{s}$ cada uno dentro de una ventana de $2{,}0\ \text{ms}$ (F01, Tabla 10, p. 17; F07, Tabla 2-2, p. 19), provocando inyecciones espurias de reactivo ante cada reinicio.

**A5.** Un desarrollador lee el registro `GPIO_STRAP_REG` (`0x6000_4038`) tras despertar de *Deep-sleep* para comprobar la posición actual de un microinterruptor conectado a `GPIO3`. Explique el error conceptual y qué registro debe leer en su lugar.

*Criterio de verificación:* Los pestillos reflejados en `GPIO_STRAP_REG` solo muestrean los pines durante un *Chip Reset* y conservan ese valor hasta que el chip se apaga (F07, p. 32; F08, p. 534). El despertar desde *Deep-sleep* ejecuta un *Core Reset* (código `0x05`; F08, Tabla 7.1-1, p. 528), que no actualiza `GPIO_STRAP_REG`. Para leer el nivel físico actual de `GPIO3` debe habilitarse la entrada (`IE`) y consultarse `GPIO_IN_REG` (`0x6000_403C`, bit 3; F08, Registro 6.16, p. 506).

### B. Problemas cuantitativos de cálculo

**B1.** Un diseño con ESP32-S3 alimenta desde `VDD_SPI` (en modo por defecto de $3{,}3\ \text{V}$) una memoria Flash más una PSRAM Octal cuyo consumo simultáneo pico es $I_{\text{flash,max}} = 35\ \text{mA}$, ambas especificadas con $V_{CC,\min} = 2{,}70\ \text{V}$. Calcule la caída de tensión en $R_{SPI}$ y la tensión mínima admisible en `VDD3P3_RTC`.

*Criterio de verificación:* Por la Ec. (1.1), $\Delta V_{\text{SPI}} = 0{,}035\ \text{A} \times 14\ \Omega = 0{,}490\ \text{V}$ ($490\ \text{mV}$). Por la Ec. (1.2), $V_{\text{VDD3P3\_RTC,min}} = \max(3{,}00,\ 2{,}70 + 0{,}49) = \mathbf{3{,}19\ \text{V}}$. Esto deja apenas $110\ \text{mV}$ de margen total respecto de $3{,}30\ \text{V}$ para tolerancia DC del regulador y rizado RF, por lo que conviene alimentar ambas memorias directamente desde el riel regulado de $3{,}3\ \text{V}$.

**B2.** Compare el comportamiento ante un escalón ideal de $0$ a $3{,}30\ \text{V}$ de las dos variantes de red RC en `EN` que aparecen en la Figura 9-1 de F09 ($R_{\text{EN}} = 10\ \text{k}\Omega$ con $C_1 = 0{,}1\ \mu\text{F}$ en el dibujo frente a $C_{\text{EN}} = 1{,}0\ \mu\text{F}$ en el texto). Calcule para ambas $\tau$, el tiempo de permanencia bajo $V_{IL\_nRST}$ y el tiempo hasta alcanzar $V_{IH\_nRST}$.

*Criterio de verificación:* Con $0{,}1\ \mu\text{F}$: $\tau = 1{,}0\ \text{ms}$, $t(0{,}25) = 0{,}288\ \text{ms}$ y $t(0{,}75) = 1{,}386\ \text{ms}$. Con $1{,}0\ \mu\text{F}$: $\tau = 10{,}0\ \text{ms}$, $t(0{,}25) = 2{,}877\ \text{ms}$ y $t(0{,}75) = 13{,}863\ \text{ms}$. Ambas superan $50\ \mu\text{s}$ frente a un escalón limpio, pero $0{,}1\ \mu\text{F}$ ofrece diez veces menos filtrado ante rebotes de inserción de conector o rampas de milisegundos.

**B3.** Se reutiliza `GPIO0` después del arranque para comandar la compuerta de un MOSFET que incorpora una resistencia compuerta-fuente a masa $R_{GS}$. Calcule la tensión en `GPIO0` durante el reinicio para $R_{GS} = 100\ \text{k}\Omega$ y $R_{GS} = 47\ \text{k}\Omega$: (a) confiando solo en $R_{PU} = 45\ \text{k}\Omega$ interno, y (b) añadiendo el *pull-up* externo recomendado de $10\ \text{k}\Omega$ a $3{,}30\ \text{V}$. Indique en qué casos se cumple $V_{\text{GPIO0}} \ge V_{IH}$.

*Criterio de verificación:* El umbral requerido es $V_{IH} = 0{,}75 \times 3{,}30 = 2{,}475\ \text{V}$.
- (a) Sin *pull-up* externo: para $100\ \text{k}\Omega$, $V = 3{,}30 \times 100 / 145 = \mathbf{2{,}276\ \text{V}}$ ($0{,}690\,V_{DD}$, **incumple**); para $47\ \text{k}\Omega$, $V = 3{,}30 \times 47 / 92 = \mathbf{1{,}686\ \text{V}}$ ($0{,}511\,V_{DD}$, **incumple**).
- (b) Con $10\ \text{k}\Omega$ externo en paralelo con $45\ \text{k}\Omega$ ($R_{PU,\text{eq}} = 8{,}182\ \text{k}\Omega$): para $100\ \text{k}\Omega$, $V = \mathbf{3{,}050\ \text{V}}$ ($0{,}924\,V_{DD}$, **cumple**); para $47\ \text{k}\Omega$, $V = \mathbf{2{,}811\ \text{V}}$ ($0{,}852\,V_{DD}$, **cumple**).

**B4.** Para medir el nivel de un riel de $3{,}30\ \text{V}$ se conecta permanentemente un divisor resistivo simétrico ($R_1 = 10\ \text{k}\Omega$ a $3{,}30\ \text{V}$ y $R_2 = 10\ \text{k}\Omega$ a `GND`) al pin `GPIO4` (`ADC1_CH3`). Determine la tensión en `GPIO4` durante el arranque, verifique si cumple la Ec. (1.11) y proponga una relación de divisor que sí la cumpla utilizando la atenuación `ATTEN0` ($0$ a $850\ \text{mV}$, error $\pm 5\ \text{mV}$; F07, Tabla 5-6).

*Criterio de verificación:* El divisor $10\ \text{k}\Omega / 10\ \text{k}\Omega$ fija $V_{\text{GPIO4}} = 1{,}65\ \text{V}$, que cae exactamente en medio de la banda prohibida $(1{,}4\ \text{V},\ 2{,}0\ \text{V}]$ durante los primeros $5\ \text{ms}$ tras subir `CHIP_PU`, incumpliendo la Ec. (1.11). Redimensionando, por ejemplo, a $R_1 = 33\ \text{k}\Omega$ y $R_2 = 10\ \text{k}\Omega$, la tensión a plena escala pasa a $3{,}30 \times 10 / 43 = \mathbf{0{,}767\ \text{V}} \le 1{,}4\ \text{V}$: cumple de forma pasiva la Ec. (1.11) desde $t = 0$ y aprovecha además el rango de máxima exactitud del ADC (`ATTEN0`, $\pm 5\ \text{mV}$ frente a $\pm 50\ \text{mV}$ en `ATTEN3`).

**B5.** En una placa prototipo con $R_{\text{EN}} = 10\ \text{k}\Omega$ y $C_{\text{EN}} = 1{,}0\ \mu\text{F}$ en `CHIP_PU`, alguien suelda un condensador antirrebote $C_{\text{boot}} = 2{,}2\ \mu\text{F}$ entre `GPIO0` y `GND` junto a un *pull-up* externo de $10\ \text{k}\Omega$. Ante un encendido por escalón ideal desde $0\ \text{V}$ hasta $3{,}30\ \text{V}$ con ambos condensadores descargados, calcule la tensión presente en `GPIO0` en el instante exacto en que `CHIP_PU` alcanza $V_{IH\_nRST}$ y dictamine si el chip arrancará desde Flash.

*Criterio de verificación:* `CHIP_PU` alcanza $V_{IH\_nRST} = 2{,}475\ \text{V}$ en $t_{\text{CHIP\_PU}} = 10\ \text{ms} \times \ln(4) = 13{,}863\ \text{ms}$. En `GPIO0`, la resistencia equivalente de carga es $10\ \text{k}\Omega \parallel 45\ \text{k}\Omega = 8{,}182\ \text{k}\Omega$ y la constante de tiempo vale $\tau_0 = 8{,}182\ \text{k}\Omega \times 2{,}2\ \mu\text{F} = 18{,}000\ \text{ms}$. En $t = 13{,}863\ \text{ms}$, $V_{\text{GPIO0}} = 3{,}30 \times (1 - e^{-13{,}863/18{,}000}) = \mathbf{1{,}772\ \text{V}} < 2{,}475\ \text{V}$ (`GPIO0` recién alcanzaría $V_{IH}$ en $24{,}953\ \text{ms}$). Se incumple $t_{\text{SU}} \ge 0\ \text{ms}$ y el SoC corre alto riesgo de capturar `GPIO0 = 0` y quedar detenido en modo descarga.

---

## 1.7 Resumen de estado

1. El ESP32-S3 segrega su alimentación en dominios analógicos (`VDD3P3`, `VDDA`), RTC (`VDD3P3_RTC`, único activo en *Deep-sleep* con $7$–$8\ \mu\text{A}$), digital (`VDD3P3_CPU`, limitado a $\le 3{,}3\ \text{V}$ al quemar *eFuses*) y memoria (`VDD_SPI`, con caída interna $I_{\text{flash}} \times 14\ \Omega$ en modo $3{,}3\ \text{V}$ o LDO de $40\ \text{mA}$ en $1{,}8\ \text{V}$).
2. La fuente principal de $3{,}3\ \text{V}$ debe suministrar $\ge 500\ \text{mA}$ y apoyarse en un banco de desacoplo cuya capacitancia efectiva (corregida por polarización DC) absorba los escalones de $340\ \text{mA}$ de Wi-Fi TX sin caer del piso impuesto por `VDD_SPI` ni del umbral de *brownout* ($2{,}7\ \text{V}$).
3. El arranque fiable exige $t_{\text{STBL}} \ge 50\ \mu\text{s}$ (sobre $2{,}8\ \text{V}$) y $t_{\text{RST}} \ge 50\ \mu\text{s}$ (bajo $0{,}25\,\text{VDD3P3\_RTC}$); la red RC ($10\ \text{k}\Omega$, $1\ \mu\text{F}$) solo es válida para fuentes rápidas ($t_{\text{ramp}} \ll 46\ \text{ms}$), siendo obligatorio un supervisor activo de $\sim 3{,}0\ \text{V}$ en nodos solares o de rampa lenta.
4. Los cuatro pines de *strapping* (`GPIO0`, `GPIO3`, `GPIO45`, `GPIO46`) se capturan únicamente en *Chip Reset* con $t_{\text{SU}} \ge 0\ \text{ms}$ y $t_{\text{H}} \ge 3\ \text{ms}$; además, el diseño debe evitar los *glitches* de $60\ \mu\text{s}$ en `GPIO1`–`GPIO20` y la banda prohibida $(1{,}4\ \text{V},\ 2{,}0\ \text{V}]$ en pines ADC durante los primeros $5\ \text{ms}$.
5. Con la red de potencia, el circuito de reinicio y la configuración de arranque asegurados, el Capítulo 2 aborda la conexión eléctrica de memorias Flash/PSRAM, el diseño de los osciladores de cristal de $40\ \text{MHz}$ y $32{,}768\ \text{kHz}$, y las interfaces de programación por `UART0` y USB nativo.
