# Capítulo 3 — Diseño de radiofrecuencia (RF), apilamiento de PCB de 4 capas y verificación de layout

**Módulo 1 — Arquitectura de hardware y diseño de PCB con ESP32-S3**

**Prerrequisitos:** Capítulo 1 (Sección 1.2.2) y Capítulo 2 (Secciones 2.2 y 2.3).

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), secciones 1.3.6 y 1.4.1–1.4.11 (pp. impresas 12–13, 20–34; figuras de apilamiento y zonas de exclusión en pp. PDF 29, 33–34).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), secciones 5.8, 6 y 7 (pp. 69–78).
- Espressif Systems (2026). *ESP32-S3-WROOM-1 & ESP32-S3-WROOM-1U Datasheet* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_WROOM_1_Datasheet.pdf` (**F09**), secciones 7, 8, 10, 11 y 12 (pp. 29–40, 42–47).
- Texas Instruments Incorporated (2022). *ESD Protection Layout Guide* (SLVA680A, rev. abril 2022). Archivo: `fuentes/TI_SLVA680A_ESD_Protection_Layout_Guide.pdf` (**F23**), secciones 1 a 3 (pp. 1–9).

---

## 3.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Diseñar** la red de adaptación en $\Pi$ (`CLC`) en encapsulado `0201` entre el puerto `LNA_IN` del ESP32-S3 (punto conjugado objetivo $35 + j0\ \Omega$) y una línea/antena de $50\ \Omega$, calculando el *stub* inductivo de $15\ \text{mil}$ y $100\ \Omega$ en el pad de masa de $C_{11}$ para lograr simultáneamente adaptación fundamental en $2{,}4\ \text{GHz}$ y rechazo $S_{21} < -35\ \text{dB}$ en los armónicos segundo ($4{,}8\ \text{GHz}$) y tercero ($7{,}2\ \text{GHz}$). Se verifica con la pregunta A1, el problema B3 y el caso de estudio 3.5.
2. **Especificar** el apilamiento (*stack-up*) industrial de 4 capas y dimensionar la guía de onda coplanar con plano de masa (`CPWG`) a $Z_0 = 50\ \Omega$, recalculando el ancho de pista cuando el fabricante de PCB modifica el tejido de preimpregnado (*prepreg*). Se verifica con el problema B2 y el caso de estudio 3.5.
3. **Ejecutar** el cosido de vías térmicas y de retorno en el pad expuesto `EPAD` (distinguiendo la huella estándar de $4{,}0 \times 4{,}0\ \text{mm}$ frente a la de $5{,}7 \times 5{,}7\ \text{mm}$ exclusiva del `ESP32-S3FH4R2`) y aplicar el aislamiento geométrico alrededor del cristal de $40\ \text{MHz}$, las trazas de potencia y las líneas digitales rápidas. Se verifica con las preguntas A2 y A4.
4. **Auditar** la implantación de módulos `ESP32-S3-WROOM-1` (antena PCB integrada) y `ESP32-S3-WROOM-1U` (conector externo U.FL con ganancia certificada $\le 2{,}33\ \text{dBi}$) sobre una placa base, garantizando las cotas de exclusión de cobre/sustrato y el despeje tridimensional $\ge 15\ \text{mm}$ respecto de la envolvente mecánica. Se verifica con la pregunta A3 y los problemas B1 y B4.
5. **Trazar** redes de supresión de descargas electrostáticas (ESD) conforme a IEC 61000-4-2 Nivel 4 ($8\ \text{kV}$, $dI_{\text{ESD}}/dt \approx 4 \times 10^{10}\ \text{A/s}$), eliminando inductancias de derivación (*stubs*) y minimizando la inductancia a masa del diodo TVS para acotar la tensión residual en el SoC. Se verifica con la pregunta A5, el problema B5 y el caso de estudio 3.5.

### Alcance técnico

- **Incluye:** la teoría y síntesis matricial $ABCD$/$S$ de la cadena RF del ESP32-S3 en $2{,}4\ \text{GHz}$, la física del *stub* supresor de segundo armónico, las ecuaciones cuasi-TEM de impedancia `CPWG`, el apilamiento oficial de 4 capas (y restricciones críticas de 2 capas), la geometría del `EPAD` en QFN56 y módulos, las reglas de ubicación y zonas de exclusión (*keep-out*) de módulos en placa base, el presupuesto de enlace con antena externa y la física electromagnética del trazado de protección ESD.
- **No incluye:** el diseño de antenas impresas a medida mediante simuladores de onda completa 3D (se emplean módulos pre-certificados o antenas de $50\ \Omega$ caracterizadas), ni la protección contra transitorios lentos en buses largos de sensores de campo (Secciones 13.2.1 a 13.2.3).

---

## 3.2 Fundamento físico, matemático y normativo

### 3.2.1 Cadena de radiofrecuencia, adaptación conjugada a $35 + j0\ \Omega$ y supresión armónica

El transceptor integrado de $2{,}4\ \text{GHz}$ del ESP32-S3 comparte un único terminal de radiofrecuencia (`LNA_IN`, pin 1 del encapsulado QFN56) para el amplificador de potencia (`PA`) de transmisión y el amplificador de bajo ruido (`LNA`) de recepción a través de un *balun* e interruptor interno [F07, Tabla 2-1, p. 16; Fig. 4-2, p. 43]. Sus prestaciones nominales alcanzan $+21{,}0\ \text{dBm}$ en `802.11b` ($1\ \text{Mbps}$, EVM típica de $-24{,}5\ \text{dB}$ frente al límite de $-10\ \text{dB}$) y $+18{,}0\ \text{dBm}$ en `802.11n HT40 MCS7` (EVM típica de $-29{,}5\ \text{dB}$ frente al límite de $-27\ \text{dB}$), con sensibilidades de recepción desde $-98{,}4\ \text{dBm}$ (`802.11b` $1\ \text{Mbps}$) hasta $-101\ \text{dBm}$ en Bluetooth LE Coded PHY a $500\ \text{kbps}$ [F07, Tablas 6-2, 6-3, 6-4 y 6-15, pp. 70–72, 76].

Un error frecuente al diseñar una PCB discreta con el chip QFN56 consiste en asumir que el pin `LNA_IN` presenta internamente $50\ \Omega$. En realidad, **F01** (Sección 1.3.6, *RF Tuning*, p. 13) especifica que la transferencia óptima de potencia y linealidad del `PA` ocurre cuando la impedancia vista desde el Puerto 1 de la red de adaptación (lado chip) coincide con el **punto conjugado del chip $Z_{\text{chip}}^* = 35 + j0\ \Omega$**, mientras que el Puerto 2 (traza RF y antena) opera sobre una impedancia característica estándar $Z_0 = 50\ \Omega$. Si el amplificador ve una impedancia desadaptada, las reflexiones alteran el punto de carga activa del `PA`, empujándolo prematuramente a saturación no lineal y degradando severamente la magnitud del vector de error (`EVM`) y la máscara espectral [F01, Sección 1.4.11, p. 35]. **Advertencia de seguridad física (F01, p. 13):** si la pila RF se inicializa en firmware, debe existir obligatoriamente una antena o carga de $50\ \Omega$ conectada; transmitir con `LNA_IN` abierto puede causar inestabilidad o daño permanente al circuito RF.

Sea $Z_{\text{ref}} = R_{\text{ref}} + j X_{\text{ref}}$ la impedancia compleja del generador (con $Z_{\text{ref}}^* = 35 + j0\ \Omega$ en el lado chip o $50 + j0\ \Omega$ sobre la línea de $50\ \Omega$) y $Z_{\text{carga}}$ la impedancia presentada por la red conectada. El coeficiente complejo de reflexión de onda de potencia $\Gamma$, la pérdida de retorno $\text{RL}_{\text{dB}}$ y la relación de onda estacionaria $\text{VSWR}$ se definen como:

$$
\Gamma = \frac{Z_{\text{carga}} - Z_{\text{ref}}^*}{Z_{\text{carga}} + Z_{\text{ref}}}, \qquad \text{RL}_{\text{dB}} = -20\log_{10}|\Gamma|, \qquad \text{VSWR} = \frac{1 + |\Gamma|}{1 - |\Gamma|}
\tag{3.1}
$$

donde:

- $\Gamma$ es el coeficiente complejo de reflexión de potencia ($0 \le |\Gamma| \le 1$), adimensional;
- $Z_{\text{carga}}$ es la impedancia compleja vista hacia la red de carga, en $\Omega$;
- $Z_{\text{ref}}$ y $Z_{\text{ref}}^*$ son la impedancia de referencia del puerto y su conjugada compleja, en $\Omega$;
- $\text{RL}_{\text{dB}}$ es la pérdida de retorno (*Return Loss*), en dB ($\text{RL}_{\text{dB}} = -S_{11,\text{dB}}$);
- $\text{VSWR}$ es la relación de onda estacionaria de tensión ($\text{VSWR} \ge 1$), adimensional.

La fracción de potencia disponible realmente transferida a través de la interfaz y la pérdida por desadaptación (*Mismatch Loss*, $\text{ML}_{\text{dB}}$) valen:

$$
\frac{P_{\text{ent}}}{P_{\text{disp}}} = 1 - |\Gamma|^2, \qquad \text{ML}_{\text{dB}} = -10\log_{10}\left(1 - |\Gamma|^2\right)
\tag{3.2}
$$

donde $P_{\text{ent}}$ y $P_{\text{disp}}$ son la potencia activa entregada y la potencia máxima disponible de la fuente (en W), y $\text{ML}_{\text{dB}}$ se expresa en dB.

Para transformar $50\ \Omega$ (Puerto 2) en $35 + j0\ \Omega$ (Puerto 1) en la banda de $2412$ a $2484\ \text{MHz}$ y simultáneamente filtrar las emisiones armónicas del `PA`, **F01** (Sección 1.3.6, Tabla 6, p. 13) prescribe una red pasabajos en $\Pi$ (`CLC`) montada con componentes de encapsulado **`0201`** dispuestos en **zigzag** (orientaciones ortogonales o alternadas para minimizar acoplamiento magnético mutuo; F01, p. 26) inmediatamente pegados a `LNA_IN`:
- Condensador en derivación lado chip $C_{11}$: rango recomendado **$1{,}2 \sim 1{,}8\ \text{pF}$** (serie de referencia Murata `GRM0335C1H1RXBA01D`).
- Inductor serie $L_2$: rango recomendado **$2{,}0 \sim 3{,}0\ \text{nH}$** (serie de referencia `LQP03TN2NXB02D`).
- Condensador en derivación lado antena $C_{12}$: rango recomendado **$1{,}8 \sim 1{,}2\ \text{pF}$** (serie `GRM0335C1H1RXBA01D`).

A frecuencias de microondas ($2{,}4$ a $7{,}3\ \text{GHz}$), cada condensador en derivación $C_k$ presenta en serie su resistencia equivalente $\text{ESR}_k$ y su inductancia parásita total a masa $L_{\text{sh},k}$, por lo que su impedancia de rama es $Z_{\text{sh},k}(\omega) = \text{ESR}_k + j\left(\omega L_{\text{sh},k} - \frac{1}{\omega C_k}\right)$, mientras la rama serie del inductor presenta $Z_{\text{ser}}(\omega) = R_{L2} + j\omega L_2$. Multiplicando las tres matrices de transmisión $ABCD$ ($Y_1 = 1/Z_{\text{sh},1}$, serie $Z_{\text{ser}}$ e $Y_2 = 1/Z_{\text{sh},2}$), los elementos totales $(A, B, C, D)$ y los parámetros de dispersión entre las impedancias reales de referencia $R_1 = 35\ \Omega$ y $R_2 = 50\ \Omega$ son:

$$
\begin{bmatrix} A & B \\ C & D \end{bmatrix} =
\begin{bmatrix} 1 + Z_{\text{ser}} Y_2 & Z_{\text{ser}} \\ Y_1 + Y_2 + Y_1 Z_{\text{ser}} Y_2 & 1 + Y_1 Z_{\text{ser}} \end{bmatrix}
\tag{3.3}
$$

$$
S_{11} = \frac{A R_2 + B - C R_1 R_2 - D R_1}{A R_2 + B + C R_1 R_2 + D R_1}, \qquad S_{21} = \frac{2\sqrt{R_1 R_2}}{A R_2 + B + C R_1 R_2 + D R_1}
\tag{3.4}
$$

donde:

- $A, B, C, D$ son los parámetros complejos de cadena de la red `CLC` a la pulsación $\omega = 2\pi f$;
- $R_1 = 35\ \Omega$ (Puerto 1, lado `LNA_IN`) y $R_2 = 50\ \Omega$ (Puerto 2, lado antena) son las resistencias de terminación;
- $S_{11}$ y $S_{21}$ son los coeficientes complejos de reflexión de entrada y de transmisión directa. **F01** (p. 13) establece como criterio de aceptación que $S_{11}$ se sitúe próximo a $35 + j0\ \Omega$ en $2{,}4\ \text{GHz}$ y que **$|S_{21}|_{\text{dB}} < -35\ \text{dB}$ tanto en $4{,}8\ \text{GHz}$ (2.º armónico) como en $7{,}2\ \text{GHz}$ (3.er armónico)**.

### 3.2.2 Física del *stub* resonante de $15\ \text{mil}$ y $100\ \Omega$ para supresión del segundo armónico

Una simple red `CLC` de orden 3 con $C_{11} \approx 1{,}5\ \text{pF}$ y un condensador `0201` aterrizado directamente al plano `L2_Gnd` ($L_{\text{ESL}} + L_{\text{via}} \approx 0{,}45\ \text{nH}$) ofrece típicamente solo $\approx 24\ \text{dB}$ de atenuación en $4{,}88\ \text{GHz}$, incumpliendo la cota normativa de $-35\ \text{dB}$ exigida por las certificaciones FCC/ETSI y por **F01** (p. 13). Para crear un cero de transmisión (*notch*) exactamente sobre el segundo armónico ($2 f_0 \approx 4{,}82$–$4{,}97\ \text{GHz}$) sin añadir componentes a la lista de materiales, **F01** (Sección 1.4.4, Fig. 19, pp. 26–27) instruye añadir un **tramo corto de pista (*stub*) en el pad de masa de $C_{11}$** antes de su vía a `GND`, con tres parámetros precisos:
- Longitud preferida: $\ell_{\text{stub}} = 15\ \text{mil}$ ($0{,}381\ \text{mm}$).
- Impedancia característica del *stub*: $Z_{\text{stub}} = 100\ \Omega \pm 10\ \%$.
- Plano de referencia: la **tercera capa (`L3_Power`)**, vaciando el cobre de la segunda capa (`L2_Gnd`) justo debajo del *stub* para poder alcanzar la alta impedancia de $100\ \Omega$ con un ancho de pista fabricable.

Como $\ell_{\text{stub}} = 0{,}381\ \text{mm}$ es mucho menor que la longitud de onda guiada en $4{,}88\ \text{GHz}$ ($\lambda_g \approx 34\ \text{mm}$, $\ell_{\text{stub}}/\lambda_g \approx 0{,}011$), la línea cortocircuitada en su extremo por la vía se comporta como una inductancia concentrada pura $L_{\text{stub}}$ que desplaza la frecuencia de autorresonancia serie ($f_{\text{notch}}$) de la rama $C_{11}$:

$$
L_{\text{stub}} \approx \frac{Z_{\text{stub}} \sqrt{\varepsilon_{\text{eff,stub}}}}{c_0}\,\ell_{\text{stub}}, \qquad f_{\text{notch}} = \frac{1}{2\pi \sqrt{\left(L_{\text{ESL}} + L_{\text{stub}} + L_{\text{via}}\right) C_{11}}}
\tag{3.5}
$$

donde:

- $L_{\text{stub}}$ es la inductancia equivalente aportada por el *stub* impreso, en H;
- $Z_{\text{stub}}$ es la impedancia característica del tramo sobre `L3_Power` ($100\ \Omega \pm 10\ \%$), en $\Omega$;
- $\varepsilon_{\text{eff,stub}}$ es la permitividad relativa efectiva de esa microcinta referenciada a `L3_Power`, adimensional;
- $c_0 = 2{,}99792 \times 10^8\ \text{m/s}$ es la velocidad de la luz en el vacío;
- $\ell_{\text{stub}}$ es la longitud física del *stub* ($15\ \text{mil} = 3{,}81 \times 10^{-4}\ \text{m}$), en m;
- $L_{\text{ESL}}$ y $L_{\text{via}}$ son las inductancias serie del cuerpo cerámico `0201` y del cilindro de la vía a masa, en H;
- $f_{\text{notch}}$ es la frecuencia de resonancia serie en la cual la reactancia de la rama $C_{11}$ se anula y cortocircuita el 2.º armónico a masa, en Hz.

Con $Z_{\text{stub}} = 100\ \Omega$, $\varepsilon_{\text{eff,stub}} \approx 3{,}25$ y $\ell_{\text{stub}} = 15\ \text{mil}$, la Ec. (3.5) aporta $L_{\text{stub}} \approx 0{,}23\ \text{nH}$. Sumada a $L_{\text{ESL,0201}} + L_{\text{via}} \approx 0{,}48\ \text{nH}$ ($L_{\text{tot}} \approx 0{,}71\ \text{nH}$), sintoniza $C_{11} = 1{,}5\ \text{pF}$ exactamente en $f_{\text{notch}} = \mathbf{4{,}88\ \text{GHz}}$, hundiendo $|S_{21}|$ por debajo de $-45\ \text{dB}$! Esta ecuación explica también la nota técnica de **F01** (p. 26): *«Note that a stub is not required for package types of 0402 and above»*, puesto que un condensador `0402` ya posee una $L_{\text{ESL}}$ intrínseca $\approx 0{,}40$–$0{,}50\ \text{nH}$ que, sumada a la vía, alcanza por sí sola $\sim 0{,}70\ \text{nH}$ sin necesidad de pista adicional.

### 3.2.3 Apilamiento de 4 capas e impedancia característica `CPWG` de $50\ \Omega$

Para garantizar planos de retorno ininterrumpidos bajo el transceptor de $2{,}4\ \text{GHz}$ y el cristal de $40\ \text{MHz}$, **F01** (Secciones 1.4.1 y 1.4.4, Fig. 18, pp. 20, 26; p. PDF 29) recomienda un apilamiento simétrico de **4 capas**. La Tabla 3.1 recoge la estructura exacta del laminado de referencia de Espressif.

**Tabla 3.1 — Apilamiento de referencia de 4 capas y geometría de línea RF de $50\ \Omega$ (según F01, Sección 1.4.1, p. 20 y Fig. 18, p. 26 / PDF p. 29).**

| Capa / Dieléctrico | Material de referencia | Cobre base / terminado | Espesor terminado (`mil` / `mm`) | Constante dieléctrica (`DK` / $\varepsilon_r$) | Función asignada en el diseño |
|---|---|---|---|---|---|
| `CM` (Máscara sup.) | Máscara antisoldante | — | $0{,}40\ \text{mil}$ ($10{,}2\ \mu\text{m}$) | $4{,}0$ | Recubrimiento dieléctrico superior |
| `L1_Top` (Capa 1) | Cobre electrodepositado | $0{,}33\ \text{oz}$ / $1\ \text{oz}$ | $\ge 0{,}80\ \text{mil}$ ($20{,}3\ \mu\text{m}$) | — | Todos los componentes, traza RF `CPWG` ($W = 12{,}6\ \text{mil}$, $G = 12{,}2\ \text{mil}$), cristal y señales cortas |
| `PP` (Prepreg 1-2) | `7628 TG150 RC50%` | — | $8{,}22\ \text{mil}$ ($0{,}209\ \text{mm}$) | $4{,}6$ | Dieléctrico controlado para impedancia RF de $50\ \Omega$ |
| `L2_Gnd` (Capa 2) | Cobre laminado | $1\ \text{oz}$ | $1{,}20\ \text{mil}$ ($30{,}5\ \mu\text{m}$) | — | Plano `GND` macizo e ininterrumpido (**prohibido trazar señales aquí**; vaciado puntual solo bajo *stub* de $C_{11}$ y conector IPEX) |
| `Core` (Núcleo 2-3) | Laminado FR-4 `TG150` | — | Ajustable (p. ej., $39$–$47\ \text{mil}$) | $4{,}6$ | Rigidez mecánica hasta completar espesor total de placa ($1{,}6\ \text{mm}$ típico) |
| `L3_Power` (Capa 3) | Cobre laminado | $1\ \text{oz}$ | $1{,}20\ \text{mil}$ ($30{,}5\ \mu\text{m}$) | — | Trazas de potencia ($\ge 25\ \text{mil}$ principal, $\ge 20\ \text{mil}$ a `VDD3P3`; F01, p. 22), bus SPI interno y **plano `GND` bajo RF y cristal** |
| `PP` (Prepreg 3-4) | `7628 TG150 RC50%` | — | $8{,}22\ \text{mil}$ ($0{,}209\ \text{mm}$) | $4{,}6$ | Dieléctrico simétrico inferior |
| `L4_Bottom` (Capa 4) | Cobre electrodepositado | $0{,}33\ \text{oz}$ / $1\ \text{oz}$ | $\ge 0{,}80\ \text{mil}$ ($20{,}3\ \mu\text{m}$) | — | Pocas trazas auxiliares de baja frecuencia; **no se recomienda montar componentes** en esta cara |
| `SM` (Máscara inf.) | Máscara antisoldante | — | $0{,}40\ \text{mil}$ ($10{,}2\ \mu\text{m}$) | $4{,}0$ | Recubrimiento dieléctrico inferior |

La línea de transmisión RF en `L1_Top` rodeada de planos coplanares de masa cosidos con vías densas a `L2_Gnd` constituye una **guía de onda coplanar con plano de masa inferior (*Grounded Coplanar Waveguide*, `CPWG`)** de ancho de conductor $W$, holgura lateral a masa $G$ a cada lado y altura dieléctrica $h$ sobre `L2_Gnd`. Definiendo $a = W_{\text{eff}}/2$ y $b = W_{\text{eff}}/2 + G_{\text{eff}}$ (incorporando la corrección de espesor metálico $t$), los módulos elípticos geométricos $k$ y $k_1$ del mapeo conforme cuasi-TEM (formulación analítica de Wadell/Simons) son:

$$
k = \frac{a}{b}, \qquad k_1 = \frac{\tanh\left(\dfrac{\pi a}{2 h}\right)}{\tanh\left(\dfrac{\pi b}{2 h}\right)}, \qquad q = \frac{1}{1 + \dfrac{K(k)\,K(k_1')}{K(k')\,K(k_1)}}
\tag{3.6}
$$

$$
\varepsilon_{\text{eff}} = 1 + (\varepsilon_r - 1)\,q, \qquad Z_0 = \frac{60\pi}{\sqrt{\varepsilon_{\text{eff}}}\left[\dfrac{K(k)}{K(k')} + \dfrac{K(k_1)}{K(k_1')}\right]}
\tag{3.7}
$$

donde:

- $K(m)$ es la integral elíptica completa de primera especie de módulo $m$, y $m' = \sqrt{1 - m^2}$ es el módulo complementario (calculable con convergencia cuadrática exacta en 4 iteraciones mediante la media aritmético-geométrica);
- $q \in (0,\ 1)$ es el factor de llenado dieléctrico parcial;
- $\varepsilon_r$ (`DK`) y $\varepsilon_{\text{eff}}$ son la permitividad relativa del sustrato y la efectiva del modo `CPWG`;
- $Z_0$ es la impedancia característica de la línea de transmisión, en $\Omega$.

Evaluando las ecuaciones (3.6) y (3.7) sobre la geometría exacta de la Figura 18 de **F01** ($W = 12{,}6\ \text{mil}$, $G = 12{,}2\ \text{mil}$, $h = 8{,}22\ \text{mil}$, $\varepsilon_r = 4{,}6$, $t = 0{,}8\ \text{mil}$), se obtiene $\varepsilon_{\text{eff}} = 3{,}35$ y $Z_0 = \mathbf{51{,}3\ \Omega}$ en aire (que desciende a $\approx \mathbf{50{,}0\ \Omega}$ al aplicar los $0{,}4\ \text{mil}$ de máscara antisoldante de $\varepsilon_r = 4{,}0$). Si por razones de costo una casa de fabricación sustituye el preimpregnado `7628` ($8{,}22\ \text{mil}$) por un preimpregnado delgado `2116` ($h = 4{,}50\ \text{mil}$, $\varepsilon_r = 4{,}3$) sin que el ingeniero recalcule `L1_Top`, la impedancia cae a $37{,}4\ \Omega$ ($\text{VSWR} = 1{,}34$), arruinando la adaptación del `PA`.

### 3.2.4 Geometría de `EPAD`, implantación de módulos `WROOM-1`/`1U` y presupuesto de enlace

Tanto en diseño discreto como modular, la integridad térmica y electromagnética depende de tres familias de cotas geométricas verificadas en **F01**, **F07** y **F09**:

1. **Asimetría crítica del `EPAD` en encapsulados QFN56 (`ESP32-S3FH4R2` frente al resto de la serie) [F07, Sección 7, Figs. 7-1 y 7-2, pp. 77–78]:**
   - Todas las variantes QFN56 ($7{,}00 \times 7{,}00\ \text{mm}$, paso $e = 0{,}40\ \text{mm}$) presentan un pad expuesto `EPAD` de **$D_2 \times E_2 = 4{,}00 \times 4{,}00\ \text{mm}$** ($3{,}95$–$4{,}05\ \text{mm}$), **excepto el `ESP32-S3FH4R2`**, cuyo `EPAD` mide **$5{,}70 \times 5{,}70\ \text{mm}$** ($5{,}60$–$5{,}80\ \text{mm}$), dejando apenas $K = 0{,}25\ \text{mm}$ de separación hasta las puntas de los 56 terminales periféricos.
   - El `EPAD` del chip debe coserse al plano `GND` mediante **al menos 9 vías de masa** [F01, Sección 1.4.2, p. 22]. En módulos (`ESP32-S3-WROOM-1` de $18{,}0 \times 25{,}5 \times 3{,}1\ \text{mm}$ y `WROOM-1U` de $18{,}0 \times 19{,}2 \times 3{,}2\ \text{mm}$), el `EPAD` segmentado en cuadrícula de $3{,}7 \times 3{,}7\ \text{mm}$ (9 sub-almohadillas con vías en las calles libres de máscara para evitar fuga de estaño; F01, p. 22; F09, Figs. 11-1 y 11-2, pp. 45–46) optimiza la disipación térmica, advirtiéndose no aplicar exceso de pasta de soldadura para no levantar el módulo ni dejar abiertos los pines perimetrales [F09, p. 41].

2. **Implantación del módulo `ESP32-S3-WROOM-1` y zonas de exclusión de antena [F01, Sección 1.4.7, Figs. 24–26, pp. 28, 30–31 / PDF pp. 33–34]:**
   - **Opción óptima:** situar el módulo en la **esquina de la placa base** de modo que la franja de antena PCB ($6{,}0\ \text{mm}$ finales del módulo) sobresalga completamente fuera del borde del sustrato FR-4, y además el **punto de alimentación (*feed point*) quede pegado al borde exterior** de la placa base (posiciones marcadas con `✓`: esquinas derechas 3 y 4 cuando el *feed point* cae a la derecha en Fig. 24; esquinas izquierdas 1 y 5 cuando cae a la izquierda en Fig. 25).
   - **Opción empotrada con recorte:** si la antena no puede sobresalir del contorno mecánico, debe recortarse o vaciarse de cobre/dieléctrico todas las capas bajo la antena ($6\ \text{mm}$ de fondo, máximo $1\ \text{mm}$ remetido respecto del borde superior), manteniendo **mínimo $15\ \text{mm}$ de despeje lateral** hacia el interior de la placa y máximo $2\ \text{mm}$ hacia la esquina adyacente [F01, Fig. 26, PDF p. 34]. Está prohibido empotrar el módulo en el centro de la PCB rodeado de cobre por sus cuatro lados, y dentro de la carcasa plástica final debe garantizarse un **despeje libre de al menos $15\ \text{mm}$ en todas las direcciones** alrededor de la antena [F01, p. 30].

3. **Módulo `ESP32-S3-WROOM-1U`, conector U.FL y presupuesto de enlace [F09, Sección 10.2, pp. 43–44]:**
   En envolventes metálicas o armarios industriales debe seleccionarse el `ESP32-S3-WROOM-1U`, cuyo conector coaxial de primera generación es compatible con Hirose `U.FL`, I-PEX `MHF I` y Amphenol `AMC` (con vaciado total de cobre en todas las capas bajo un conector IPEX montado en placa discreta; F01, p. 26). Para conservar la validez de los ensayos modulares de certificación de Espressif sin incurrir en re-certificación radiada completa de EMC, la antena externa de $2{,}4\ \text{GHz}$ y $50\ \Omega$ debe tener una ganancia máxima **$G_{\text{TX}} \le 2{,}33\ \text{dBi}$** [F09, p. 44]. En condiciones de línea de vista de distancia $d$ (en m) a frecuencia $f$ (en Hz), la potencia recibida $P_{\text{RX,dBm}}$ y el margen de enlace $M_{\text{enlace,dB}}$ sobre la sensibilidad $S_{\text{RX,dBm}}$ incluyendo pérdidas de inserción de chicote coaxial $L_{\text{cable,dB}}$ y desadaptaciones $\text{ML}_{\text{dB}}$ son:

$$
P_{\text{RX,dBm}} = P_{\text{TX,dBm}} - L_{\text{cable,dB}} - \text{ML}_{\text{dB}} + G_{\text{TX,dBi}} + G_{\text{RX,dBi}} - 20\log_{10}\left(\frac{4\pi d f}{c_0}\right), \qquad M_{\text{enlace,dB}} = P_{\text{RX,dBm}} - S_{\text{RX,dBm}}
\tag{3.8}
$$

donde cada término se expresa en dBm, dB o dBi según su subíndice.

### 3.2.5 Física del trazado de protección ESD en puertos RF, USB y alimentación

Tanto **F01** (pp. 5, 12, 22) como **F09** (Fig. 8-1, diodo `D1` en `VDD33`) exigen dispositivos supresores de sobretensiones transitorias (`TVS`) en la entrada de potencia, conectores externos y puerto de antena. Sin embargo, como demuestra **F23** (TI `SLVA680A`, Sección 2.1, p. 4), un diodo TVS rápido fracasa por completo si el trazado de PCB introduce inductancia parásita en su camino de derivación a tierra.

Bajo una descarga por contacto de Nivel 4 ($8\ \text{kV}$) conforme a la norma **IEC 61000-4-2**, el pulso inyecta una corriente pico $I_{\text{ESD}} = 30\ \text{A}$ con un tiempo de subida del $10\ \%$ al $90\ \%$ de $t_r = 0{,}8\ \text{ns}$ [F23, Fig. 1-1, p. 2], lo que impone una derivada temporal de corriente $dI_{\text{ESD}}/dt = 30\ \text{A} / (0{,}8 \times 10^{-9}\ \text{s}) = 3{,}75 \times 10^{10}\ \text{A/s}$, redondeada en el modelo de diseño de **F23** (p. 4) a **$4 \times 10^{10}\ \text{A/s}$**. Si entre la traza protegida y el terminal del TVS existe una pista o vía en derivación (*stub*) de inductancia $L_2$, y entre el pin `GND` del TVS y el plano de masa de referencia existe una inductancia $L_3$, la tensión pico instantánea $V_{\text{ESD}}$ que alcanza la línea hacia el circuito integrado protegido es [F23, Sección 2.1, Fig. 2-1, p. 4]:

$$
V_{\text{ESD}} = V_{\text{br,TVS}} + I_{\text{ESD}} \cdot R_{\text{DYN}} + \left(L_2 + L_3\right)\frac{dI_{\text{ESD}}}{dt}
\tag{3.9}
$$

donde:

- $V_{\text{ESD}}$ es la tensión máxima de enclavamiento (*clamping*) que aparece en el nodo hacia el ESP32-S3, en V;
- $V_{\text{br,TVS}}$ es la tensión de ruptura en avalancha del TVS, en V;
- $R_{\text{DYN}}$ es la resistencia dinámica del TVS en conducción de avalancha, en $\Omega$;
- $I_{\text{ESD}}$ es la corriente pico del pulso electrostático ($30\ \text{A}$ en Nivel 4), en A;
- $L_2$ es la inductancia parásita de cualquier *stub* o vía entre la pista principal y el pad activo del TVS (**debe ser $L_2 = 0\ \text{H}$** haciendo pasar la pista directamente por encima del pad del TVS, *flow-through*), en H;
- $L_3$ es la inductancia desde el pad `GND` del TVS hasta el plano interno de masa, en H;
- $dI_{\text{ESD}}/dt$ es la pendiente de subida de la descarga ($\approx 4 \times 10^{10}\ \text{A/s}$), en A/s.

La Ec. (3.9) cuantifica una regla vital de layout: apenas **$0{,}25\ \text{nH}$** de inductancia no compensada añaden **$+10\ \text{V}$** al pico visto por el SoC [F23, p. 4], mientras que una derivación en «T» con una vía ordinaria ($L_2 + L_3 \approx 1{,}8\ \text{nH}$, Caso 2 de F23 Fig. 2-5, p. 6) añade **$+72\ \text{V}$** y desvía la corriente destructiva directamente hacia el pin del ESP32-S3 (cuya tolerancia CDM es apenas $\pm 1000\ \text{V}$ en chip QFN56 y **$\pm 500\ \text{V}$** en módulo `WROOM-1`; F07, p. 69; F09, p. 47). Adicionalmente, en el tramo entre el conector exterior y el TVS están prohibidas las esquinas de $90\text{°}$ (donde el campo eléctrico supera $7\ \text{kV}$ para radios $< 2{,}6\ \text{mm}$ en aire y dispara diafonía radiada; deben usarse trazas rectas cortas, curvas amplias o ángulos $\le 45\text{°}$) y queda prohibido enrutar pistas desprotegidas adyacentes [F23, Sección 2.2, Figs. 2-2 a 2-4, pp. 5–6].

---

## 3.3 Implementación práctica paso a paso

### 3.3.1 Flujo de trazado electromagnético y verificación pre-fabricación (DRC/DFM)

Para cerrar el diseño físico de una placa de 4 capas antes de generar archivos Gerber y ODB++, ejecútese secuencialmente el siguiente protocolo verificable:

1. **Definición del apilamiento con el fabricante de PCB:**
   - Solicitar explícitamente la hoja de impedancia controlada de la fábrica antes de enrutar. Si se emplea preimpregnado estándar `7628` ($h = 8{,}22\ \text{mil}$, $\text{DK} = 4{,}6$), fijar en `L1_Top` la guía `CPWG` de RF en $W = 12{,}6\ \text{mil}$ con separación lateral a cobre de masa $G = 12{,}2\ \text{mil}$ [F01, Fig. 18, PDF p. 29]. Si la fábrica utiliza otro espesor de `PP` (p. ej., `2116` o `1080`), recalcular $W$ con las ecuaciones (3.6)–(3.7) para sostener $50\ \Omega \pm 10\ \%$ en RF/SDIO y $90\ \Omega \pm 10\ \%$ diferencial en USB (`GPIO19`/`GPIO20`).
   - Prohibir cualquier pista de señal en `L2_Gnd` y garantizar un plano `GND` auxiliar también en `L3_Power` bajo toda la región del SoC, el cristal de $40\ \text{MHz}$ y la red RF [F01, p. 20].

2. **Trazado de la etapa de radiofrecuencia (`LNA_IN` a antena o conector U.FL):**
   - Montar $C_{11}$, $L_2$ y $C_{12}$ en formato `0201` en disposición zigzag inmediatamente a la salida del pin 1 (`LNA_IN`). Si la antena es impresa en PCB, reservar una segunda huella `CLC` junto al punto de alimentación de la antena [F01, pp. 12, 26].
   - Trazar el *stub* de $15\ \text{mil}$ ($100\ \Omega \pm 10\ \%$) en el pad de tierra de $C_{11}$, abriendo una ventana de vaciado (*cut-out*) exactamente debajo de ese *stub* en `L2_Gnd` para que tome como referencia `L3_Power`, y rematarlo con vía directa al plano `GND` [F01, p. 26].
   - Enrutar la línea de $50\ \Omega$ íntegramente en `L1_Top` **sin vías**, de ancho constante, sin bifurcaciones, usando arcos circulares o chaflanes de $135\text{°}$ si requiere giro, escoltada por vallas densas de vías de costura (*via fence*) a ambos lados y vaciando todas las capas bajo el conector IPEX/U.FL [F01, pp. 26–27]. Alejar de la antena los puertos USB, puentes USB-serie, cristales y trazas `UART` [F01, p. 28].

3. **Distribución en estrella de $3{,}3\ \text{V}$ y cosido térmico del `EPAD`:**
   - Situar el TVS y el condensador de entrada de $\ge 10\ \mu\text{F}$ en el conector de alimentación; ramificar luego en estrella en `L3_Power` con ancho principal $\ge 25\ \text{mil}$, ramales a pines 2 y 3 (`VDD3P3`, con componentes de filtro `0201` a $45\text{°}$ respecto de RF) de $\ge 20\ \text{mil}$ y resto de ramales de $10\ \text{mil}$, empleando al menos dos vías cuando la traza principal cambie de capa [F01, Sección 1.4.2, p. 22].
   - Verificar en la lista de materiales el código exacto del SoC: usar huella `EPAD` de $4{,}0 \times 4{,}0\ \text{mm}$ para toda la familia salvo para `ESP32-S3FH4R2` ($5{,}7 \times 5{,}7\ \text{mm}$) [F07, pp. 77–78], cosiendo como mínimo $3 \times 3 = 9$ vías térmicas rellenas o tentadas fuera de fuga hacia `L2_Gnd` y `L4_Bottom`.

4. **Trazado de supresores TVS en todos los conectores exteriores (conforme a F23):**
   - Colocar cada TVS inmediatamente adyacente al pin del conector exterior (mucho más cerca del conector que del ESP32-S3, haciendo $L_4 \gg L_1$).
   - Hacer pasar la pista desde el conector **a través del pad del TVS** (*flow-through*, $L_2 = 0$) en la misma capa sin vías intermedias (Caso 1 de F23 Fig. 2-5, p. 6), y conectar el pad `GND` del TVS a un plano `GND` superficial cosido con múltiples vías de gran diámetro inmediatamente pegadas al pad ($L_3$ mínima; F23, Sección 2.4, pp. 7–8).

### 3.3.2 Herramienta computacional de diseño RF, `CPWG` y auditoría ESD en Python

El siguiente módulo autónomo en Python 3 (biblioteca estándar, ejecutable con `python3 -I -W error`) implementa las ecuaciones (3.1) a (3.9) para calcular impedancias `CPWG` exactas mediante integrales elípticas por AGM, simular la respuesta en frecuencia $S_{11}(f)$ y $S_{21}(f)$ de la red `CLC` con *stub* de $15\ \text{mil}$ y auditar la tensión pico de enclavamiento ESD.

```python
"""Síntesis y verificación de impedancia CPWG, red RF CLC con stub y layout ESD (capítulo 3)."""
import math

C0_M_S = 299_792_458.0


def cociente_eliptico_k(k):
    """Calcula K(k)/K(k') con precisión de máquina usando la media aritmético-geométrica (AGM)."""
    if not (0.0 < k < 1.0):
        raise ValueError("El módulo elíptico k debe estar en (0, 1).")
    kp = math.sqrt(1.0 - k * k)

    def agm(a, b):
        for _ in range(25):
            a, b = 0.5 * (a + b), math.sqrt(a * b)
            if abs(a - b) < 1e-15:
                break
        return a

    return agm(1.0, k) / agm(1.0, kp)


def calcular_cpwg(w_mil, g_mil, h_mil, er, t_mil=0.8):
    """Ecs. 3.6 y 3.7: devuelve (Z0_Ohm, er_eff) para línea CPWG sobre plano continuo L2_Gnd."""
    w_eff, g_eff = w_mil, g_mil
    if t_mil > 0.0:
        delta = (t_mil / math.pi) * (1.0 + math.log(4.0 * math.pi * w_mil / t_mil))
        w_eff = w_mil + delta
        g_eff = max(0.5, g_mil - delta)
    a = 0.5 * w_eff
    b = a + g_eff
    rk = cociente_eliptico_k(a / b)
    rk1 = cociente_eliptico_k(math.tanh(math.pi * a / (2.0 * h_mil)) / math.tanh(math.pi * b / (2.0 * h_mil)))
    q = 1.0 / (1.0 + rk / rk1)
    er_eff = 1.0 + (er - 1.0) * q
    z0 = (60.0 * math.pi / math.sqrt(er_eff)) / (rk + rk1)
    return z0, er_eff


def analizar_red_clc_rf(f_hz, c11_pf, l_sh1_nh, l2_nh, c12_pf, l_sh2_nh, r_esr=0.15, r1=35.0, r2=50.0):
    """Ecs. 3.3 y 3.4: devuelve (Z_in_Ohm, S11_dB, S21_dB) entre Puerto 1 (35 Ohm) y Puerto 2 (50 Ohm)."""
    w = 2.0 * math.pi * f_hz
    z_sh1 = r_esr + 1j * (w * l_sh1_nh * 1e-9 - 1.0 / (w * c11_pf * 1e-12))
    r_l2 = (2.0 * math.pi * 2.44e9 * l2_nh * 1e-9) / 35.0
    z_ser = r_l2 + 1j * w * l2_nh * 1e-9
    z_sh2 = r_esr + 1j * (w * l_sh2_nh * 1e-9 - 1.0 / (w * c12_pf * 1e-12))
    y1, y2 = 1.0 / z_sh1, 1.0 / z_sh2
    a = 1.0 + z_ser * y2
    b = z_ser
    c = y1 + y2 + y1 * z_ser * y2
    d = 1.0 + y1 * z_ser
    z_in = (a * r2 + b) / (c * r2 + d)
    den = a * r2 + b + c * r1 * r2 + d * r1
    s11_db = 20.0 * math.log10(max(abs((a * r2 + b - c * r1 * r2 - d * r1) / den), 1e-15))
    s21_db = 20.0 * math.log10(max(abs(2.0 * math.sqrt(r1 * r2) / den), 1e-15))
    return z_in, s11_db, s21_db


def auditar_clamping_esd(v_br_v, r_dyn_ohm, l2_stub_nh, l3_gnd_nh, i_esd_a=30.0, di_dt_a_s=4.0e10):
    """Ec. 3.9 (F23, SLVA680A p. 4): devuelve (V_ESD_total_V, sobretension_inductiva_V)."""
    v_ind = (l2_stub_nh + l3_gnd_nh) * 1e-9 * di_dt_a_s
    return v_br_v + i_esd_a * r_dyn_ohm + v_ind, v_ind
```

### 3.3.3 Lista de verificación programática de reglas de diseño (*Layout Audit Script*)

En entornos industriales de integración continua de hardware, los parámetros geométricos extraídos del fichero de placa se contrastan contra las cotas normativas de **F01**, **F07**, **F09** y **F23** antes de liberar la fabricación:

```yaml
# Reglas cuantitativas obligatorias de verificacion pre-Gerber para ESP32-S3 (Capitulo 3)
stackup_y_rf:
  capas_recomendadas: 4
  l2_gnd_pistas_senal_permitidas: 0
  rf_z0_objetivo_ohm: 50.0
  rf_z0_tolerancia_pct: 10.0
  rf_vias_en_traza_permitidas: 0
  clc_encapsulado: "0201"
  c11_stub_longitud_mil: 15.0
  c11_stub_z0_ohm: 100.0
  s21_max_4g8_7g2_db: -35.0
potencia_cristal_y_usb:
  ancho_min_riel_principal_mil: 25.0
  ancho_min_vdd3p3_rf_mil: 20.0
  vias_minimas_epad_qfn56: 9
  distancia_min_cristal_a_chip_mm: 2.0
  usb_z_diferencial_ohm: 90.0
modulo_y_esd:
  despeje_min_antena_en_carcasa_mm: 15.0
  ganancia_max_antena_wroom1u_dbi: 2.33
  tvs_inductancia_stub_l2_nh: 0.0
```

### 3.3.4 Discrepancias y advertencias críticas entre hojas técnicas de chip y de módulo

1. **Reducción a la mitad de la inmunidad ESD CDM y límite de reflujo único en módulos `WROOM-1`/`1U` (F09, Sección 12, p. 47 frente a F07, Tabla 5-13, p. 69):**
   - Mientras el SoC QFN56 soporta `CDM ±1000 V`, clasificación `MSL 3` y **tres ciclos de reflujo a $260\ \text{°C}$** (`F07`, p. 69), el módulo `ESP32-S3-WROOM-1`/`1U` está especificado a **`CDM ±500 V`** y **un único ciclo de soldadura por reflujo con pico de $235$ a $250\ \text{°C}$** (`F09`, Secciones 12.2–12.3, p. 47). Por ello, el módulo debe montarse siempre en la cara de la última pasada de horno (`L1_Top`, coherente con la recomendación de F01 p. 20 de no poblar componentes en `L4_Bottom`).
2. **Incompatibilidad de huella `EPAD` en `ESP32-S3FH4R2` (F07, Figs. 7-1 y 7-2, pp. 77–78):**
   - A pesar de compartir la denominación comercial «QFN56 ($7 \times 7\ \text{mm}$)», el encapsulado de Forehope Electronic utilizado exclusivamente en `ESP32-S3FH4R2` amplía el `EPAD` de $4{,}0 \times 4{,}0\ \text{mm}$ a **$5{,}7 \times 5{,}7\ \text{mm}$**. Si en una PCB de 2 capas se enruta `VDD33` por la capa superior entre los pads periféricos y un `EPAD` dibujado de $4{,}0\ \text{mm}$ (siguiendo el consejo de 2 capas de F01, p. 22) y luego compras sustituye el chip por `ESP32-S3FH4R2`, el metal expuesto del nuevo `EPAD` puentea y cortocircuita el riel de $3{,}3\ \text{V}$ a `GND` si la máscara antisoldante sufre cualquier rasguño.
3. **Redondeo de $dI_{\text{ESD}}/dt$ y errata tipográfica en F23 (pp. 2 y 4):**
   - En la p. 2 de `SLVA680A` se duplica accidentalmente un párrafo completo sobre baja impedancia, y en la Sección 2.1 (p. 4) el cociente $30\ \text{A} / 0{,}8\ \text{ns} = 3{,}75 \times 10^{10}\ \text{A/s}$ se redondea a una cifra significativa como $4 \times 10^{10}\ \text{A/s}$ (criterio conservador que adoptamos en los cálculos de diseño de este capítulo).

---

## 3.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 3.2 — Matriz de decisiones de layout RF/PCB, modos de fallo electromagnético y mitigaciones.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Red `CLC` y *stub* en `LNA_IN` | Omitir el *stub* de $15\ \text{mil}$ en $C_{11}$ al usar componentes `0201`, o copiar los valores de un módulo ajeno sin adaptar al propio apilamiento | Rechazo insuficiente del 2.º armónico ($S_{21} \approx -24\ \text{dB} > -35\ \text{dB}$ en $4{,}88\ \text{GHz}$, fallo en cámara EMC) y EVM degradada por desadaptación respecto de $35 + j0\ \Omega$ | Incluir el *stub* de $15\ \text{mil}$ ($100\ \Omega$ sobre `L3_Power` con vaciado en `L2_Gnd`) en $C_{11}$ `0201` y ajustar $C_{11}, L_2, C_{12}$ con VNA hasta $S_{21} < -35\ \text{dB}$ en $4{,}8$ y $7{,}2\ \text{GHz}$ (F01, pp. 13, 26) |
| Cambio de laminado en fábrica | Diseñar `CPWG` de $12{,}6\ \text{mil}$ para prepreg `7628` ($8{,}22\ \text{mil}$) y fabricar sin recalcular sobre prepreg `2116` ($4{,}5\ \text{mil}$) | La impedancia cae a $\approx 37\ \Omega$, generando ondas estacionarias y saturación prematura del `PA` | Especificar apilamiento cerrado en notas de fabricación y recalcular $W$ con Ecs. (3.6)–(3.7) ante cualquier cambio de espesor dieléctrico |
| Plano de referencia `L2_Gnd` | Cruzar la traza RF o las líneas del cristal de $40\ \text{MHz}$ sobre una ranura o pista de señal trazada en `L2_Gnd` | La corriente de retorno de alta frecuencia rodea la ranura creando un bucle radiante: caída drástica de sensibilidad RX y espurios en el PLL | Mantener `L2_Gnd` 100 % continuo sin ninguna traza de señal y añadir plano `GND` de blindaje en `L3_Power` bajo RF y cristal (F01, pp. 20, 24, 26, 34) |
| Ubicación de `WROOM-1` en placa base | Colocar el módulo en el centro de la PCB o con el *feed point* alejado del borde, o encerrar la antena a $2\ \text{mm}$ de una pared plástica gruesa | Desintonía severa de la antena PCB, lóbulo radiado bloqueado y pérdida de $> 10\ \text{dB}$ de alcance efectivo | Situar la antena fuera del borde en esquina con el *feed point* junto a la arista (`✓` en Figs. 24–25 de F01) y mantener $\ge 15\ \text{mm}$ de despeje libre en carcasa (F01, pp. 30–31) |
| Trazado de diodo TVS de protección ESD | Conectar el TVS mediante una derivación lateral en «T» de $2\ \text{mm}$ y una vía simple a masa (`Caso 2` de F23) | Sobretensión inductiva $L\,dI/dt > 70\ \text{V}$ durante descargas de $8\ \text{kV}$ que destruye el óxido de compuerta del SoC pese a existir el TVS | Trazar la señal en paso directo (*flow-through*, $L_2 = 0$) sobre el pad del TVS pegado al conector, sin esquinas de $90\text{°}$ y con múltiples vías anchas a `GND` (F23, pp. 4–8) |

---

## 3.5 Caso de estudio cuantitativo: auditoría y corrección integral de una PCB de 4 capas que falla pre-certificación EMC/ESD

### Planteamiento del problema

Una empresa de agrotecnología somete a ensayos de pre-certificación una placa discreta con ESP32-S3 (QFN56) y conector coaxial U.FL externo hacia una antena dipolo impermeable. El laboratorio reporta tres fallos bloqueantes:

1. **Emisión fuera de banda en el segundo armónico ($4{,}88\ \text{GHz}$):** la red de adaptación usa componentes `0201` dentro de la Tabla 6 de **F01** ($C_{11} = 1{,}5\ \text{pF}$, $L_2 = 2{,}7\ \text{nH}$, $C_{12} = 1{,}6\ \text{pF}$; $\text{ESR}_{\text{cap}} = 0{,}15\ \Omega$, $Q_{L2} = 35$), pero el diseñador conectó el pad de masa de $C_{11}$ directamente a una vía hacia `L2_Gnd` ($L_{\text{ESL}} + L_{\text{via}} = 0{,}48\ \text{nH}$, y $0{,}28\ \text{nH}$ en $C_{12}$) **omitiendo el *stub* de $15\ \text{mil}$**.
2. **Desadaptación de línea RF por cambio de preimpregnado:** el layout copió literalmente las cotas $W = 12{,}6\ \text{mil}$ y $G = 12{,}2\ \text{mil}$ de la Figura 18 de **F01**, pero el fabricante ensambló la placa de 4 capas usando preimpregnado `2116` de espesor terminado $h = 4{,}50\ \text{mil}$ y $\text{DK} = 4{,}3$ (cobre terminado $t = 0{,}8\ \text{mil}$).
3. **Destrucción del puerto USB en ensayo ESD de contacto de $8\ \text{kV}$ (IEC 61000-4-2 Nivel 4):** el diodo TVS de `USB_D+`/`USB_D-` ($V_{\text{br,TVS}} = 5{,}5\ \text{V}$, $R_{\text{DYN}} = 0{,}25\ \Omega$) se ubicó a un lado de la pista diferencial mediante una ramificación en «T» con vía ($L_2 = 1{,}15\ \text{nH}$) y retorno a masa por pista fina ($L_3 = 0{,}65\ \text{nH}$). El ingeniero busca reducir $V_{\text{ESD}}$ por debajo de $24{,}0\ \text{V}$ rediseñando únicamente el trazado.

Se pide cuantificar cada defecto y calcular las dimensiones exactas corregidas para la Revisión B.

### Resolución paso a paso

#### Paso 1 — Simulación de la red `CLC` sin *stub* frente a la incorporación del *stub* de $15\ \text{mil}$

Evaluando las ecuaciones (3.3), (3.4) y (3.5) a $f_0 = 2{,}44\ \text{GHz}$, $2 f_0 = 4{,}88\ \text{GHz}$ y $3 f_0 = 7{,}32\ \text{GHz}$:

- **Diseño original sin *stub* ($L_{\text{sh},1} = 0{,}48\ \text{nH}$):** la resonancia serie de $C_{11} = 1{,}5\ \text{pF}$ ocurre en $f_{\text{notch,orig}} = 1 / (2\pi\sqrt{0{,}48\ \text{nH} \times 1{,}5\ \text{pF}}) = \mathbf{5{,}93\ \text{GHz}}$ (desplazada más de $1\ \text{GHz}$ por encima del segundo armónico). En consecuencia, en $4{,}88\ \text{GHz}$ la atenuación es apenas $|S_{21}| = \mathbf{-24{,}79\ \text{dB}}$ ($-23{,}47\ \text{dB}$ en $4{,}80\ \text{GHz}$), **incumpliendo por más de $10\ \text{dB}$** el umbral de $-35\ \text{dB}$ de **F01** (p. 13).
- **Rediseño con *stub* de $\ell_{\text{stub}} = 15\ \text{mil}$ ($0{,}381\ \text{mm}$) y $Z_{\text{stub}} = 100\ \Omega$ sobre `L3_Power` ($\varepsilon_{\text{eff,stub}} = 3{,}25$):**
  $$L_{\text{stub}} = \frac{100 \times \sqrt{3{,}25}}{2{,}99792 \times 10^8} \times 3{,}81 \times 10^{-4} = \mathbf{0{,}229\ \text{nH}}$$
  La inductancia total de la rama $C_{11}$ sube a $0{,}48 + 0{,}229 = 0{,}709\ \text{nH}$, desplazando el cero de transmisión exactamente a $f_{\text{notch,corr}} = \mathbf{4{,}88\ \text{GHz}}$. Evaluando la matriz $ABCD$ completa:
  - En **$2{,}44\ \text{GHz}$:** $Z_{\text{in}} = 34{,}61 - j4{,}61\ \Omega$ (adaptada a $35 + j0\ \Omega$), $S_{11} = \mathbf{-23{,}57\ \text{dB}}$ y pérdida de inserción mínima $S_{21} = \mathbf{-0{,}35\ \text{dB}}$.
  - En **$4{,}80$ / $4{,}88\ \text{GHz}$:** $S_{21}$ cae a **$-44{,}41\ \text{dB}$** y **$-58{,}87\ \text{dB}$**, superando con creces el requisito $<-35\ \text{dB}$.
  - En **$7{,}20$ / $7{,}32\ \text{GHz}$:** $S_{21} = \mathbf{-43{,}98\ \text{dB}}$ y **$-47{,}90\ \text{dB} < -35\ \text{dB}$**.

#### Paso 2 — Corrección de la guía `CPWG` para preimpregnado `2116` ($h = 4{,}50\ \text{mil}$, $\text{DK} = 4{,}3$)

Evaluando las ecuaciones (3.6) y (3.7) con el ancho no corregido $W = 12{,}6\ \text{mil}$ y $G = 12{,}2\ \text{mil}$ sobre $h = 4{,}50\ \text{mil}$, la impedancia real fabricada cayó a **$Z_0 = 37{,}35\ \Omega$** ($|\Gamma| = 0{,}145$, $\text{VSWR} = 1{,}34$, pérdida de retorno mediocre de $16{,}8\ \text{dB}$). Fijando una holgura coplanar limpia $G = 10{,}0\ \text{mil}$ y resolviendo numéricamente $Z_0(W) = 50{,}0\ \Omega$ para el nuevo dieléctrico, se obtiene el ancho corregido **$W_{\text{corr}} = 7{,}47\ \text{mil}$** ($0{,}190\ \text{mm}$, perfectamente fabricable en clase industrial estándar de $4\ \text{mil}$), restaurando $Z_0 = 50{,}00\ \Omega$ exactos.

#### Paso 3 — Eliminación de sobretensión inductiva ESD en el conector USB

Aplicando la Ec. (3.9) con $I_{\text{ESD}} = 30\ \text{A}$ y $dI_{\text{ESD}}/dt = 4 \times 10^{10}\ \text{A/s}$ (**F23**, p. 4):
- **Trazado defectuoso ($L_2 + L_3 = 1{,}15 + 0{,}65 = 1{,}80\ \text{nH}$):**
  $$V_{\text{ESD,mal}} = 5{,}5 + (30 \times 0{,}25) + \left(1{,}80 \times 10^{-9} \times 4 \times 10^{10}\right) = 5{,}5 + 7{,}5 + \mathbf{72{,}0\ \text{V}} = \mathbf{85{,}0\ \text{V}}$$
  El término inductivo ($72\ \text{V}$) representa el $84{,}7\ \%$ de la sobretensión destructiva aplicada a `GPIO19`/`GPIO20`.
- **Trazado corregido en paso directo (*flow-through*, $L_2 = 0\ \text{nH}$) y pad `GND` cosido con 4 vías inmediatas ($L_3 = 0{,}25\ \text{nH}$; Fig. 2-8 de F23):**
  $$V_{\text{ESD,corr}} = 5{,}5 + 7{,}5 + \left(0{,}25 \times 10^{-9} \times 4 \times 10^{10}\right) = 13{,}0 + \mathbf{10{,}0\ \text{V}} = \mathbf{23{,}0\ \text{V}} < 24{,}0\ \text{V}$$
  Sin cambiar la referencia del TVS, el rediseño de PCB reduce el pico transitorio en **$62{,}0\ \text{V}$** (casi cuatro veces), quedando además amortiguado hacia el SoC por las resistencias serie de $22/33\ \Omega$ situadas junto a `GPIO19`/`GPIO20` (Sección 2.2.5).

### Script reproducible del caso de estudio

```python
"""Caso de estudio 3.5: corrección de stub de 2.º armónico, ancho CPWG y trazado ESD."""
import math

C0 = 299_792_458.0


def k_ratio(k):
    kp = math.sqrt(1.0 - k * k)
    a1, b1, a2, b2 = 1.0, k, 1.0, kp
    for _ in range(20):
        a1, b1 = 0.5 * (a1 + b1), math.sqrt(a1 * b1)
        a2, b2 = 0.5 * (a2 + b2), math.sqrt(a2 * b2)
    return a1 / a2


def cpwg_z0(w_mil, g_mil, h_mil, er, t_mil=0.8):
    d = (t_mil / math.pi) * (1.0 + math.log(4.0 * math.pi * w_mil / t_mil))
    a, b = 0.5 * (w_mil + d), 0.5 * (w_mil + d) + (g_mil - d)
    rk = k_ratio(a / b)
    rk1 = k_ratio(math.tanh(math.pi * a / (2.0 * h_mil)) / math.tanh(math.pi * b / (2.0 * h_mil)))
    er_eff = 1.0 + (er - 1.0) / (1.0 + rk / rk1)
    return (60.0 * math.pi / math.sqrt(er_eff)) / (rk + rk1)


def clc_s(f_hz, l_sh1_nh):
    w = 2.0 * math.pi * f_hz
    z1 = 0.15 + 1j * (w * l_sh1_nh * 1e-9 - 1.0 / (w * 1.5e-12))
    zs = ((2.0 * math.pi * 2.44e9 * 2.7e-9) / 35.0) + 1j * w * 2.7e-9
    z2 = 0.15 + 1j * (w * 0.28e-9 - 1.0 / (w * 1.6e-12))
    y1, y2 = 1.0 / z1, 1.0 / z2
    A, B, C, D = 1.0 + zs * y2, zs, y1 + y2 + y1 * zs * y2, 1.0 + y1 * zs
    r1, r2 = 35.0, 50.0
    den = A * r2 + B + C * r1 * r2 + D * r1
    s11 = 20.0 * math.log10(abs((A * r2 + B - C * r1 * r2 - D * r1) / den))
    s21 = 20.0 * math.log10(abs(2.0 * math.sqrt(r1 * r2) / den))
    return s11, s21


# Paso 1: Red CLC sin stub (0,48 nH) frente a stub de 15 mil y 100 Ohm (+0,229 nH)
l_stub_nh = (100.0 * math.sqrt(3.25) / C0) * (15.0 * 25.4e-6) * 1e9
for f_ghz in (2.44, 4.88, 7.32):
    _, s21_mal = clc_s(f_ghz * 1e9, 0.48)
    s11_ok, s21_ok = clc_s(f_ghz * 1e9, 0.48 + l_stub_nh)
    print(f"f={f_ghz:.2f} GHz -> Sin stub S21={s21_mal:.2f} dB | Con stub S11={s11_ok:.2f} dB, S21={s21_ok:.2f} dB")

# Paso 2: CPWG en prepreg 2116 (h=4,50 mil, DK=4,3)
z_mal = cpwg_z0(12.6, 12.2, 4.50, 4.3)
lo, hi = 4.0, 15.0
for _ in range(50):
    mid = 0.5 * (lo + hi)
    if cpwg_z0(mid, 10.0, 4.50, 4.3) > 50.0:
        lo = mid
    else:
        hi = mid
w_ok = 0.5 * (lo + hi)
print(f"CPWG prepreg 2116 -> W=12.6 mil da Z0={z_mal:.2f} Ohm | Corregido (G=10 mil): W={w_ok:.2f} mil -> Z0={cpwg_z0(w_ok, 10.0, 4.50, 4.3):.2f} Ohm")

# Paso 3: Clamping ESD 8 kV (30 A, 4e10 A/s)
v_mal = 5.5 + 30.0 * 0.25 + 1.80e-9 * 4e10
v_ok = 5.5 + 30.0 * 0.25 + 0.25e-9 * 4e10
print(f"ESD 8 kV -> T-stub (1,80 nH): {v_mal:.1f} V | Flow-through (0,25 nH): {v_ok:.1f} V")
```

---

## 3.6 Autoevaluación técnica

### A. Preguntas de diseño y auditoría de PCB

**A1.** Un diseñador reemplaza los componentes `0201` de la red `CLC` de `LNA_IN` por encapsulados `0402` para facilitar el ensamblaje en una línea SMT antigua, pero mantiene exactamente el mismo *stub* inductivo de $15\ \text{mil}$ y $100\ \Omega$ en el pad de tierra de $C_{11}$ que vio en el diseño de referencia de `0201`. Explique qué ocurrirá con la frecuencia de rechazo armónico y qué indica al respecto la guía oficial.

*Criterio de verificación:* Un condensador `0402` posee una inductancia serie interna $L_{\text{ESL}}$ sustancialmente mayor que un `0201`. Al sumarle además los $\approx 0{,}23\ \text{nH}$ del *stub* de $15\ \text{mil}$ en la Ec. (3.5), la frecuencia de resonancia serie $f_{\text{notch}}$ caerá muy por debajo de $4{,}88\ \text{GHz}$, perdiendo el rechazo sobre el segundo armónico y pudiendo incluso deteriorar la banda fundamental. Por ello, F01 (Sección 1.4.4, p. 26) especifica explícitamente que **no se requiere *stub* para encapsulados `0402` y superiores**, recomendando usar `0201` en zigzag.

**A2.** Durante una escasez de componentes, el departamento de compras propone montar el SoC `ESP32-S3FH4R2` sobre un lote de PCBs ya fabricadas originalmente para `ESP32-S3FN8`. ¿Es compatible la huella física de cobre de la PCB?

*Criterio de verificación:* **No sin verificar/modificar el `EPAD`.** Según F07 (Sección 7, Figs. 7-1 y 7-2, pp. 77–78), `ESP32-S3FN8` utiliza el `EPAD` estándar de $4{,}00 \times 4{,}00\ \text{mm}$, mientras que `ESP32-S3FH4R2` es la única variante con un `EPAD` expandido de $5{,}70 \times 5{,}70\ \text{mm}$ ($K = 0{,}25\ \text{mm}$ a los pines). Si existen vías no cubiertas, pistas en `L1_Top` bajo el cuerpo del chip o desajuste de abertura de plantilla de pasta (*stencil*), se producirán cortocircuitos o flotación del encapsulado en reflujo.

**A3.** En una placa base rectangular se coloca un módulo `ESP32-S3-WROOM-1` en el centro del borde superior con la antena sobresaliendo hacia afuera (posición `2` en las Figuras 24 y 25 de F01). Explique por qué Espressif marca como recomendadas (`✓`) las esquinas (`3` en Fig. 24 o `1` en Fig. 25) y desaconseja la posición central `2` aunque la antena esté fuera de la placa.

*Criterio de verificación:* Según F01 (Sección 1.4.7, pp. 28, 30–31), no basta con que el elemento radiante sobresalga del borde superior: el **punto de alimentación (*feed point*)** de la antena PCB también debe situarse lo más cerca posible del borde lateral de la placa base para evitar que el plano de masa extendido de la placa base en ese flanco altere la distribución de corrientes de imagen y desintonice el diagrama de radiación.

**A4.** En las pruebas de un nodo se observa que el rizado de la fuente de $3{,}3\ \text{V}$ durante los paquetes TX es muy bajo y la potencia media transmitida es correcta (`TX performance is not bad`), pero la sensibilidad de recepción (`RX sensitivity`) es $12\ \text{dB}$ peor que la hoja técnica. A partir de la matriz de diagnóstico de F01 (Sección 1.4.11), identifique las causas probables de layout.

*Criterio de verificación:* Según F01 (p. 35), un buen desempeño en TX confirma que la adaptación de impedancia de $50\ \Omega$ es correcta; la caída aislada de sensibilidad RX proviene de acoplamiento de interferencias de alta frecuencia hacia la antena o la traza RF, típicamente armónicos del cristal de $40\ \text{MHz}$ ubicado demasiado cerca de la antena, o cruce/proximidad de líneas `UART` (`TX`/`RX`), `USB` o `SDIO` sin blindaje de masa respecto de la traza RF.

**A5.** ¿Por qué en una línea de alta velocidad protegida contra descargas de $8\ \text{kV}$ (IEC 61000-4-2) está prohibido realizar giros en ángulo recto ($90\text{°}$) en el tramo de pista comprendido entre el conector exterior y el diodo TVS?

*Criterio de verificación:* Según F23 (Sección 2.2, Figs. 2-3 y 2-4, pp. 5–6), durante un impacto de $8\ \text{kV}$ una esquina de $90\text{°}$ concentra un campo eléctrico de al menos $7\ \text{kV}$ (capaz de producir ionización/arco en aire para radios $< 2{,}6\ \text{mm}$) y multiplica la radiación EMI y la diafonía hacia pistas vecinas en la banda espectral del pulso ESD. Deben usarse trazas rectas mínimas, curvas de gran radio o ángulos $\le 45\text{°}$.

### B. Problemas cuantitativos de cálculo

**B1.** Un módulo `ESP32-S3-WROOM-1` correctamente adaptado a $50\ \Omega$ en espacio libre se introduce en una caja plástica gruesa dejando apenas $1{,}5\ \text{mm}$ de separación a la antena (violando los $\ge 15\ \text{mm}$ de F01, p. 30), lo que desplaza la impedancia de entrada de la antena en $2{,}44\ \text{GHz}$ a $Z_{\text{ant}} = 18 - j24\ \Omega$. Calcule $|\Gamma|$, $\text{VSWR}$, la pérdida de retorno $\text{RL}_{\text{dB}}$, el porcentaje de potencia reflejada hacia el `PA` y la pérdida por desadaptación $\text{ML}_{\text{dB}}$.

*Criterio de verificación:* Por las ecuaciones (3.1) y (3.2) con $Z_{\text{ref}} = 50\ \Omega$: $\Gamma = (-32 - j24)/(68 - j24)$, $|\Gamma| = 40 / \sqrt{5200} = \mathbf{0{,}5547}$; $\text{VSWR} = \mathbf{3{,}49}$; $\text{RL}_{\text{dB}} = \mathbf{5{,}12\ \text{dB}}$; potencia reflejada $|\Gamma|^2 = \mathbf{30{,}77\ \%}$ (capaz de distorsionar severamente la EVM del `PA`); y $\text{ML}_{\text{dB}} = -10\log_{10}(1 - 0{,}3077) = \mathbf{1{,}60\ \text{dB}}$ (adicionales a la absorción dieléctrica del plástico).

**B2.** Sobre el apilamiento oficial de 4 capas de la Tabla 3.1 ($h = 8{,}22\ \text{mil}$, $\varepsilon_r = 4{,}6$, $t = 0{,}8\ \text{mil}$, $G = 12{,}2\ \text{mil}$), un diseñador traza por costumbre la línea RF con el mismo ancho que las señales digitales ($W = 8{,}0\ \text{mil}$ en lugar de $12{,}6\ \text{mil}$). Calcule la impedancia característica resultante con las ecuaciones (3.6)–(3.7) y determine si cumple la tolerancia del $\pm 10\ \%$ en torno a $50\ \Omega$.

*Criterio de verificación:* Evaluando las ecuaciones (3.6)–(3.7) con $W = 8{,}0\ \text{mil}$, se obtiene **$Z_0 = 63{,}86\ \Omega$**, lo que representa una desviación de $+27{,}7\ \%$ respecto de $50\ \Omega$ y **viola ampliamente** la banda admisible de $[45,\ 55]\ \Omega$.

**B3.** Empleando la Ec. (3.5) con $Z_{\text{stub}} = 100\ \Omega$, $\varepsilon_{\text{eff,stub}} = 3{,}25$ y asumiendo $L_{\text{ESL}} + L_{\text{via}} = 0{,}45\ \text{nH}$, calcule la inductancia total requerida y la longitud teórica $\ell_{\text{stub}}$ en `mil` para fijar $f_{\text{notch}} = 4{,}88\ \text{GHz}$ en los dos extremos del rango recomendado de $C_{11}$ de la Tabla 6 de F01 ($1{,}2\ \text{pF}$ y $1{,}8\ \text{pF}$).

*Criterio de verificación:* Para $C_{11} = 1{,}2\ \text{pF}$: $L_{\text{tot}} = \mathbf{0{,}886\ \text{nH}}$, $L_{\text{stub}} = 0{,}436\ \text{nH}$ y $\ell_{\text{stub}} = \mathbf{28{,}6\ \text{mil}}$. Para $C_{11} = 1{,}8\ \text{pF}$: $L_{\text{tot}} = \mathbf{0{,}591\ \text{nH}}$, $L_{\text{stub}} = 0{,}141\ \text{nH}$ y $\ell_{\text{stub}} = \mathbf{9{,}2\ \text{mil}}$. El punto central $C_{11} \approx 1{,}5\ \text{pF}$ corresponde precisamente a los $\approx 15\ \text{mil}$ prescritos por F01 (p. 26).

**B4.** Se enlaza una estación meteorológica equipada con `ESP32-S3-WROOM-1U` en modo `802.11n HT20 MCS0` ($P_{\text{TX}} = +19{,}5\ \text{dBm}$, sensibilidad $S_{\text{RX}} = -92{,}6\ \text{dBm}$; F07, Tablas 6-2 y 6-4) usando un chicote U.FL-SMA con pérdida $L_{\text{cable}} = 0{,}8\ \text{dB}$ ($\text{ML}_{\text{dB}} \approx 0\ \text{dB}$) y la antena externa de máxima ganancia cubierta por la certificación modular ($G_{\text{TX}} = 2{,}33\ \text{dBi}$; F09, p. 44) hacia una pasarela a $d = 500\ \text{m}$ en línea de vista a $2{,}44\ \text{GHz}$ con $G_{\text{RX}} = 2{,}0\ \text{dBi}$. Calcule la $\text{EIRP}$, las pérdidas en espacio libre, $P_{\text{RX}}$ y el margen de desvanecimiento.

*Criterio de verificación:* $\text{EIRP} = 19{,}5 - 0{,}8 + 2{,}33 = \mathbf{+21{,}03\ \text{dBm}}$; pérdidas de espacio libre $\text{FSPL} = 20\log_{10}(4\pi \times 500 \times 2{,}44 \times 10^9 / c_0) = \mathbf{94{,}17\ \text{dB}}$; potencia recibida $P_{\text{RX}} = 21{,}03 - 94{,}17 + 2{,}0 = \mathbf{-71{,}14\ \text{dBm}}$; margen de enlace $M_{\text{enlace}} = -71{,}14 - (-92{,}60) = \mathbf{+21{,}46\ \text{dB}}$.

**B5.** Un supresor TVS rápido presenta $V_{\text{br,TVS}} = 5{,}0\ \text{V}$ y $R_{\text{DYN}} = 0{,}20\ \Omega$. Determine mediante la Ec. (3.9) la inductancia parásita total máxima admisible $L_2 + L_3$ (en $\text{nH}$) para que, ante un pulso IEC 61000-4-2 Nivel 4 ($8\ \text{kV}$, $I_{\text{ESD}} = 30\ \text{A}$, $dI_{\text{ESD}}/dt = 4 \times 10^{10}\ \text{A/s}$), el pico en el nodo del TVS no supere $25{,}0\ \text{V}$.

*Criterio de verificación:* La componente resistiva y de avalancha suma $5{,}0 + 30 \times 0{,}20 = 11{,}0\ \text{V}$, dejando un presupuesto inductivo máximo de $25{,}0 - 11{,}0 = 14{,}0\ \text{V}$. Despejando de la Ec. (3.9), $L_2 + L_3 \le 14{,}0 / (4 \times 10^{10}) = \mathbf{0{,}350\ \text{nH}}$, valor imposible de cumplir si existe cualquier *stub* o vía en serie ($L_2 > 0$), exigiendo ruteo *flow-through* y cosido múltiple inmediato a `GND`.

---

## 3.7 Resumen de estado

1. El puerto `LNA_IN` del ESP32-S3 exige adaptación conjugada a $35 + j0\ \Omega$ hacia la línea de $50\ \Omega$ mediante una red `CLC` en encapsulado `0201` en zigzag ($C_{11}, C_{12} \in [1{,}2,\ 1{,}8]\ \text{pF}$, $L_2 \in [2{,}0,\ 3{,}0]\ \text{nH}$) dotada de un *stub* de $15\ \text{mil}$ y $100\ \Omega$ (referenciado a `L3_Power`) en el pad de tierra de $C_{11}$ para asegurar $S_{21} < -35\ \text{dB}$ en $4{,}8$ y $7{,}2\ \text{GHz}$.
2. El apilamiento industrial de 4 capas reserva `L2_Gnd` como plano continuo ininterrumpido (con `CPWG` de $W = 12{,}6\ \text{mil}$ y $G = 12{,}2\ \text{mil}$ sobre prepreg `7628` de $8{,}22\ \text{mil}$), enruta potencia en estrella en `L3_Power` ($\ge 25\ \text{mil}$ / $\ge 20\ \text{mil}$) y cose el `EPAD` con $\ge 9$ vías (advirtiendo el `EPAD` especial de $5{,}7 \times 5{,}7\ \text{mm}$ en `ESP32-S3FH4R2`).
3. En diseños basados en módulos, `ESP32-S3-WROOM-1` debe montarse en esquina con la antena fuera del borde, el *feed point* junto a la arista y $\ge 15\ \text{mm}$ de despeje dentro de la carcasa (respetando un único reflujo a $235$–$250\ \text{°C}$ y `CDM ±500 V`), mientras que `WROOM-1U` admite antenas externas de $50\ \Omega$ hasta $2{,}33\ \text{dBi}$ bajo su certificación modular.
4. Bajo descargas ESD de $8\ \text{kV}$ ($dI_{\text{ESD}}/dt \approx 4 \times 10^{10}\ \text{A/s}$), cada $0{,}25\ \text{nH}$ añade $10\ \text{V}$ al nodo protegido, obligando a situar los TVS pegados al conector en topología *flow-through* ($L_2 = 0$), sin esquinas de $90\text{°}$ y con múltiples vías cortas al plano `GND`.
5. Concluida en este Módulo 1 la arquitectura física y electromagnética del hardware con ESP32-S3, el libro avanza hacia el Módulo 2 (Secciones 4.2.1 a 4.2.4) para dotar al nodo de tolerancia lógica a fallos y actualizaciones remotas resilientes.
