# Capítulo 7 — Etapas de regulación lineal de ultra bajo consumo: análisis de diseño con `MCP1700-3302E/TO`

**Módulo 3 — Gestión energética, regulación de voltaje y metrología de potencia**

**Prerrequisitos:** las Secciones 1.2.1, 1.2.2, 1.2.3 y 1.2.4.

**Fuentes primarias de este capítulo:**

- Microchip Technology Inc. (2020). *MCP1700 — Low Quiescent Current LDO* (DS20001826F, diciembre 2020). Archivo: `fuentes/MCP1700_Datasheet.pdf` (**F06**), pp. 1–16 y 29.
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), sección 1.3.2 (p. 5).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tablas 5-2, 5-3 y 5-7 a 5-11 (pp. 64–68).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), sección 10.3.4.4 (pp. 574–576), Tabla 7.1-1 (p. 528) y Registro 10.51 (p. 623).

---

## 7.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Identificar** la variante `MCP1700-3302E/TO` a partir de su código de pedido, asignar sin error los tres terminales del encapsulado TO-92 y distinguir los parámetros garantizados de las curvas típicas. Se verifica en la sección 7.2.1 y la pregunta A1.
2. **Formular** la ventana de tensión de salida, la tensión mínima de entrada y la reserva frente a la caída (*dropout*) a corriente arbitraria, declarando qué parte del resultado es extrapolación. Se verifica con los problemas B1 y B2.
3. **Calcular** la potencia disipada, la eficiencia instantánea y la eficiencia media ponderada en un ciclo activo/reposo, y la temperatura de unión con $\theta_{JA} = 92$ °C/W. Se verifica con los problemas B2 y B3 y el caso de estudio 7.5.
4. **Dictaminar** de forma cuantitativa si el límite continuo de 250 mA es compatible con los picos de transmisión del ESP32-S3 y con el requisito de 500 mA de la guía de hardware, y dimensionar la capacitancia de reserva que exigiría una excepción de ingeniería. Se verifica con los problemas B4 y B5 y las preguntas A2 y A3.
5. **Comparar** arquitecturas de alimentación particionada y **programar** en C la auditoría del detector de *brownout* y una política de contención de la radio. Se verifica en las secciones 7.3.3 y 7.4 y las preguntas A4 y A5.

### Alcance técnico

- **Incluye:** topología interna del regulador, tolerancias, caída, corriente de reposo y de masa, límites de corriente y protecciones, capacitores de entrada y salida, balance térmico, respuesta ante cargas pulsadas, capacitancia de reserva, arranque, interacción con el *brownout* del SoC y código de auditoría.
- **No incluye:** la selección de un convertidor conmutado ni de un segundo regulador concreto (no hay hoja técnica de ninguno en las fuentes del libro), la medida de corriente con monitor digital (Secciones 8.2.1 a 8.2.4) ni el presupuesto de autonomía completo (Secciones 9.2.3 y 9.2.4, Ecs. (9.4)–(9.8)).

---

## 7.2 Fundamento físico, matemático y normativo

### 7.2.1 Identificación del componente y topología interna

El código `MCP1700-3302E/TO` se descompone según el sistema de identificación de producto de **F06** (p. 29): familia `MCP1700`; tensión estándar `330` (3,3 V); tolerancia `2` (2 % estándar); rango de temperatura `E` ($-40$ a $+125$ °C); encapsulado `TO` (TO-92 de tres terminales). La opción de cinta y carrete (`T`) solo existe para SOT-23 y SOT-89.

La topología (**F06**, p. 2 y sección 4, p. 12) es un regulador lineal de baja caída (LDO) CMOS: una referencia de banda prohibida, un amplificador de error y un transistor de paso PMOS de canal P cuya fuente es la entrada `VIN`. El amplificador compara una fracción de `VOUT` con la referencia y modula la conducción del PMOS. Dos bloques de protección actúan sobre el mismo transistor: sobrecorriente y sobretemperatura.

**Tabla 7.1 — Asignación de terminales según el encapsulado (F06, Tabla 3-1, p. 11).**

| Función | TO-92 | SOT-23 | SOT-89 | DFN 2x2 |
|---|---|---|---|---|
| `GND` | 1 | 1 | 1 | 3 |
| `VIN` | 2 | 3 | 2 | 1 |
| `VOUT` | 3 | 2 | 3 | 6 |

La tabla encierra un modo de fallo de manufactura: una sustitución de TO-92 por SOT-23 realizada solo por «número de terminal» intercambia `VIN` y `VOUT`. La huella CAD debe verificarse contra la vista de encapsulado de la p. 1 de **F06**.

**Tabla 7.2 — Parámetros de diseño del `MCP1700` con $V_R = 3{,}3$ V (F06, pp. 3–5, 13 y 16).**

| Parámetro | Mínimo | Típico | Máximo | Condición declarada |
|---|---|---|---|---|
| Tensión de entrada $V_{IN}$ | 2,3 V | — | 6,0 V | Además debe cumplirse la Ec. (7.2) |
| Máximo absoluto en la entrada | — | — | 6,5 V | Límite de daño, no de operación |
| Corriente de reposo $I_q$ | — | 1,6 $\mu$A | 4 $\mu$A | $I_{OUT} = 0$, $V_{IN} = V_R + 1$ V |
| Corriente de salida | 250 mA | — | — | $V_R \ge 2{,}5$ V |
| Corriente en cortocircuito $I_{SC}$ | — | 408 mA | — | Medida 10 ms después del corto |
| Límite interno de corriente $I_{LIM}$ | — | 550 mA | — | $T_A = +25$ °C (sección 6.5) |
| Salida a 25 °C | $V_R - 2{,}0$ % | $V_R \pm 0{,}4$ % | $V_R + 2{,}0$ % | $I_{OUT} = 100\ \mu$A |
| Salida en todo el rango de $T_J$ | $V_R - 3{,}0$ % | — | $V_R + 3{,}0$ % | $-40$ a $+125$ °C |
| Regulación de carga | $-1{,}5$ % | $\pm 1{,}0$ % | $+1{,}5$ % | 0,1 a 250 mA |
| Regulación de línea | $-1{,}0$ %/V | $\pm 0{,}75$ %/V | $+1{,}0$ %/V | $(V_R + 1)$ V a 6 V |
| Caída $V_{DO}$ | — | 178 mV | 350 mV | $I_{OUT} = 250$ mA |
| Tiempo de subida $T_R$ | — | 500 $\mu$s | — | 10 a 90 % de $V_R$, carga de 50 $\Omega$ |
| PSRR | — | 44 dB | — | 100 Hz, $V_R = 1{,}2$ V, 50 mA |
| Ruido de salida | — | 3 $\mu$V/Hz$^{1/2}$ | — | 1 kHz, 100 mA |
| Apagado térmico $T_{SD}$ | — | 140 °C | — | Reconecta típicamente a 130 °C (p. 12) |
| $\theta_{JA}$ en TO-92 | — | 92 °C/W | — | JESD51-7, placa FR-4 de 4 capas |

Tres precauciones de lectura. Primera: la columna «típico» no es un límite contractual; $I_{SC}$ e $I_{LIM}$ carecen de mínimo y máximo, de modo que ningún cálculo de peor caso puede apoyarse en ellos. Segunda: las curvas de la sección 2 de **F06** (pp. 6–10) son un resumen estadístico de un número limitado de muestras, no ensayado ni garantizado (nota de la p. 6). Tercera: la temperatura de operación de unión es $-40$ a $+125$ °C; los 150 °C son un máximo absoluto.

### 7.2.2 Ventana de salida, caída y tensión mínima de entrada

La tensión de salida de peor caso combina la tolerancia inicial y térmica con la regulación de carga. **F06** no declara cómo se acumulan ambos términos; adoptar el producto de los dos extremos es una hipótesis conservadora de diseño:

$$
V_{OUT,\min} = V_R \,(1 - \epsilon_V)\,(1 - \epsilon_{\text{load}})
\tag{7.1}
$$

donde:

- $V_R$ es la tensión nominal regulada, 3,3 V;
- $\epsilon_V$ es la fracción de tolerancia de salida (0,03 en todo el rango térmico; 0,004 como valor típico a 25 °C), adimensional;
- $\epsilon_{\text{load}}$ es la fracción de regulación de carga (0,015 máxima; 0,010 típica), adimensional.

Con los extremos, $V_{OUT,\min} = 3{,}3 \times 0{,}97 \times 0{,}985 = 3{,}153$ V. Con los valores típicos y signo desfavorable, $3{,}3 \times 0{,}996 \times 0{,}990 = 3{,}254$ V. La regulación de línea no se suma aquí porque se especifica a partir de $V_R + 1$ V, región distinta de la que interesa en un nodo con batería.

La nota 1 de la p. 3 impone dos condiciones simultáneas sobre la entrada:

$$
V_{IN,\min} = \max\left(2{,}3\ \text{V},\; V_R\,(1 + 0{,}03) + V_{DO}\right)
\tag{7.2}
$$

donde $V_{IN,\min}$ es la tensión mínima de entrada que respeta la especificación, en V, y $V_{DO}$ es la caída del transistor de paso a la corriente considerada, en V. Para 250 mA resulta $3{,}399 + 0{,}178 = 3{,}577$ V con la caída típica y $3{,}399 + 0{,}350 = 3{,}749$ V con la máxima.

La caída se define como la diferencia entrada-salida a la cual la salida cae un 2 % respecto del valor medido con $V_{IN} = V_R + 1$ V (nota 5, p. 3). No es, por tanto, el punto donde la regulación «termina» sin error: en el borde de la caída ya se ha perdido un 2 %. Obsérvese además que las pp. 1 y 3 no condicionan igual el valor típico: la portada lo atribuye a $V_{OUT} = 2{,}8$ V y la tabla a $V_R \ge 2{,}5$ V. Las Figuras 2-12 y 2-13 (pp. 7–8) muestran que la caída depende de $V_R$ (lectura gráfica a 250 mA y 25 °C: cerca de 0,18 V con 2,8 V y de 0,12 V con 5,0 V), y no hay curva para 3,3 V.

La Figura 2-12 es aproximadamente lineal con la corriente, comportamiento propio de un PMOS en región óhmica. Esto permite el modelo:

$$
V_{DO}(I_{OUT}) \approx R_{DO}\,I_{OUT}, \qquad R_{DO} = \frac{V_{DO}(250\ \text{mA})}{0{,}250\ \text{A}}
\tag{7.3}
$$

donde $R_{DO}$ es la resistencia equivalente de conducción en caída, en $\Omega$ (0,712 $\Omega$ típica y 1,40 $\Omega$ con la caída máxima), e $I_{OUT}$ es la corriente de salida, en A. Por encima de 250 mA la Ec. (7.3) es una **extrapolación sin respaldo de la hoja técnica**: a 340 mA predice 242 mV típicos y 476 mV con el extremo máximo, pero ninguno de los dos está especificado. [VERIFICAR EN DATASHEET: tensión de caída garantizada del `MCP1700-3302E/TO` a corrientes superiores a 250 mA].

### 7.2.3 Corriente de masa, potencia disipada y eficiencia

En un regulador lineal la corriente de entrada es la de salida más la que el propio circuito deriva a masa. Se define $I_{\text{GND}}$ como la corriente de masa a una carga dada; en vacío coincide con $I_q$. La Figura 2-2 (p. 6, $V_R = 2{,}8$ V) muestra que $I_{\text{GND}}$ crece con la carga hasta valores de unas decenas de microamperios (lectura gráfica: en torno a 41 $\mu$A a 250 mA y 25 °C). La potencia disipada es:

$$
P_D = (V_{IN} - V_{OUT})\,I_{OUT} + V_{IN}\,I_{\text{GND}}
\tag{7.4}
$$

donde $P_D$ es la potencia convertida en calor dentro del encapsulado, en W; $V_{IN}$ y $V_{OUT}$ son las tensiones de entrada y salida, en V; e $I_{\text{GND}}$ es la corriente de masa, en A. **F06** (sección 6.2.1, p. 14) desprecia el segundo sumando frente al primero, simplificación válida a plena carga pero no en reposo.

La eficiencia instantánea del LDO es:

$$
\eta_{\text{LDO}} = \frac{V_{OUT}\,I_{OUT}}{V_{IN}\,(I_{OUT} + I_{\text{GND}})}
\tag{7.5}
$$

donde $\eta_{\text{LDO}}$ es el cociente adimensional entre potencia entregada y potencia tomada de la fuente. Tiene dos factores independientes: $V_{OUT}/V_{IN}$, impuesto por la topología lineal, e $I_{OUT}/(I_{OUT} + I_{\text{GND}})$, que solo se aparta de la unidad cuando la carga es comparable a $I_q$. Con $V_{IN} = 3{,}9$ V, una carga de reposo de 8,35 $\mu$A y $I_{\text{GND}} = 1{,}6\ \mu$A se obtiene $\eta_{\text{LDO}} = 71{,}0$ %; con 88 mA y una corriente de masa leída de 25 $\mu$A, 84,6 %.

El promedio correcto en un ciclo no es la media de las eficiencias, sino el cociente de energías:

$$
\bar{\eta}_{\text{LDO}} = \frac{\sum_k V_{OUT}\,I_k\,t_k}{\sum_k V_{IN,k}\,(I_k + I_{\text{GND},k})\,t_k}
\tag{7.6}
$$

donde $k$ recorre los estados del ciclo; $I_k$ es la corriente de carga del estado, en A; $t_k$ su duración, en s; y $V_{IN,k}$ e $I_{\text{GND},k}$ la tensión de entrada y la corriente de masa durante ese estado.

Una consecuencia que suele invertirse en las discusiones de diseño: para una carga de corriente fija, la corriente extraída de la batería es $I_k + I_{\text{GND},k}$ **con independencia de $V_{IN}$**. Subir la tensión de entrada no aumenta los amperios-hora consumidos, pero sí la energía, que se disipa en el regulador.

### 7.2.4 Balance térmico

La temperatura de unión estacionaria es (**F06**, ecuaciones de la sección 6.2, p. 14):

$$
T_J = T_A + P_D\,\theta_{JA}
\tag{7.7}
$$

y la potencia máxima admisible a una ambiente dada:

$$
P_{D,\max} = \frac{T_{J,\max} - T_A}{\theta_{JA}}
\tag{7.8}
$$

donde $T_J$ y $T_A$ son las temperaturas de unión y ambiente, en °C; $\theta_{JA}$ es la resistencia térmica unión-ambiente, 92 °C/W en TO-92; y $T_{J,\max} = 125$ °C es la máxima de operación continua. A 40 °C ambiente resulta $P_{D,\max} = 0{,}924$ W, el valor que la p. 15 calcula para TO-92; a 60 °C baja a 0,707 W. Despejando de la Ec. (7.4), con $I_{\text{GND}}$ despreciable a plena carga:

$$
V_{IN,\max}(T_A) = V_{OUT,\min} + \frac{T_{J,\max} - T_A}{\theta_{JA}\,I_{OUT}}
\tag{7.9}
$$

donde $V_{IN,\max}(T_A)$ es la entrada máxima compatible con el límite térmico, en V (acotada además por los 6,0 V operativos). Con $V_{OUT} = 3{,}201$ V ($-3$ %), 250 mA y 6,0 V de entrada, $P_D = 0{,}700$ W y la unión se eleva 64,4 °C: admisible a 60 °C ambiente ($T_J = 124{,}4$ °C) con apenas 0,6 °C de margen.

El valor de $\theta_{JA}$ corresponde a la placa normalizada JESD51-7. La p. 15 advierte que la resistencia real depende, entre otros factores, del área y espesor de cobre. En un TO-92 montado con patas largas sobre una placa de dos capas, el valor debe medirse. Además, **F06** no publica impedancia térmica transitoria, por lo que no es posible calcular la excursión de temperatura de un pulso aislado: [VERIFICAR EN DATASHEET: impedancia térmica transitoria $Z_{\theta JA}(t)$ del encapsulado TO-92 del `MCP1700`].

### 7.2.5 Protecciones, capacitores y arranque

**Sobrecorriente** (sección 4.2, p. 12): ante cortocircuito o corriente excesiva el regulador apaga el PMOS durante un intervalo breve y reintenta; si la causa persiste, el ciclo se repite. La duración del intervalo no está publicada. **Sobretemperatura** (sección 4.3): apagado típico a 140 °C y reconexión a 130 °C. Durante un cortocircuito con $V_{IN} = 4{,}3$ V, el valor típico de 408 mA implica 1,75 W y una elevación estacionaria teórica de 161 °C: el componente ciclará térmicamente.

**Capacitores** (secciones 5.1 y 5.2, p. 13):

- Salida: mínimo 1,0 $\mu$F para estabilidad de pequeña señal; cerámico, tantalio o electrolítico de aluminio; ESR entre 0 y 2,0 $\Omega$. **F06** no declara capacitancia máxima: [VERIFICAR EN DATASHEET: capacitancia de salida máxima compatible con arranque y estabilidad].
- Entrada: la impedancia de la fuente debe ser baja (la hoja indica 10 $\Omega$). Para la mayoría de aplicaciones de hasta 100 mA basta 1 $\mu$F cerámico; con cargas mayores el tamaño depende de la fuente.

**Tensión inversa.** El máximo absoluto de la p. 3 limita todas las entradas y salidas al intervalo de $V_{SS} - 0{,}3$ V a $V_{IN} + 0{,}3$ V. Si la batería se desconecta o la entrada se cortocircuita mientras un banco de reserva grande mantiene `VOUT` cargado, se viola ese máximo. **F06** no describe el camino de corriente inversa ni su capacidad de corriente; el diseño con reserva debe impedir que $V_{IN}$ caiga más rápido que $V_{OUT}$ o incorporar un elemento de bloqueo o derivación cuya caída se incluya en la Ec. (7.2).

**Arranque.** El tiempo de subida típico de 500 $\mu$s limita el sobreimpulso con carga ligera. Con una capacitancia grande la subida queda gobernada por la limitación de corriente:

$$
t_{\text{start}} \approx \max\left(T_R,\; \frac{C_{\text{res}}\,V_R}{I_{LIM} - I_{\text{LOAD}}}\right)
\tag{7.10}
$$

donde $t_{\text{start}}$ es el tiempo estimado de carga del riel, en s; $C_{\text{res}}$ es la capacitancia total de salida, en F; $I_{LIM}$ es el límite de corriente (550 mA típicos); e $I_{\text{LOAD}}$ es la corriente de carga durante el arranque, en A. Para cargar 1000 $\mu$F a 3,3 V en 500 $\mu$s harían falta 5,3 A (usando el 80 % de excursión entre 10 y 90 %), imposibles; la Ec. (7.10) da 6,0 ms sin carga. Como la protección «apaga y reintenta», el comportamiento real con grandes capacitancias puede ser escalonado y debe observarse con osciloscopio. Ese retraso se propaga al requisito $t_{\text{STBL}}$ de `CHIP_PU` (Sección 1.2.3, Ecs. (1.7) y (1.8)).

### 7.2.6 Incompatibilidad con los picos de transmisión del ESP32-S3

**F01** (sección 1.3.2, p. 5) recomienda, con fuente única, 3,3 V y **no menos de 500 mA**; **F07** (Tabla 5-2, p. 64) fija $I_{VDD}$ mínima de 0,5 A con la misma salvedad (nota 4). Las corrientes pico de radio se miden a 3,3 V y 25 °C, y las de transmisión con ciclo de trabajo del 100 % (**F07**, sección 5.6.1, p. 66).

**Tabla 7.3 — Corrientes pico del ESP32-S3 frente a los límites del `MCP1700` (F07, Tablas 5-7 y 5-8, pp. 66–67; F06, pp. 3 y 16).**

| Estado de radio | Pico (mA) | Frente a 250 mA continuos | Frente a 550 mA de límite típico |
|---|---|---|---|
| Wi-Fi TX 802.11b, 1 Mbps, 21 dBm | 340 | Excede en 90 mA (136 %) | Margen típico de 210 mA |
| Wi-Fi TX 802.11g, 54 Mbps, 19 dBm | 291 | Excede en 41 mA | Margen típico de 259 mA |
| Wi-Fi TX 802.11n HT40 MCS7, 18 dBm | 286 | Excede en 36 mA | Margen típico de 264 mA |
| Wi-Fi TX 802.11n HT20 MCS7, 18,5 dBm | 283 | Excede en 33 mA | Margen típico de 267 mA |
| Wi-Fi RX (HT20 / HT40) | 88 / 91 | Cumple | Cumple |
| Bluetooth LE TX, 21 dBm | 335 | Excede en 85 mA | Margen típico de 215 mA |
| Bluetooth LE TX, 9 dBm | 193 | Cumple con 57 mA | Cumple |
| Bluetooth LE TX, 0 dBm | 176 | Cumple con 74 mA | Cumple |

El veredicto exige separar tres afirmaciones que suelen mezclarse:

1. **Requisito del SoC:** 250 mA es la mitad de los 500 mA exigidos. Un diseño con el `MCP1700` como fuente única **incumple la recomendación de Espressif**, sin matices.
2. **Capacidad pulsada del regulador:** la sección 6.5 de **F06** (p. 16) declara que 250 mA es una especificación de corriente **media continua máxima**, que mientras la media no la supere pueden aplicarse corrientes pulsadas mayores, y que el límite interno evita daños irreversibles. Un pico de 340 mA no destruye necesariamente el componente.
3. **Calidad de la tensión durante el pulso:** la misma sección no publica duración ni ciclo admisibles, caída, regulación ni límite de corriente mínimo por encima de 250 mA. Que el pulso sea «aplicable» no garantiza que el riel permanezca por encima de 3,0 V.

Si se asume el funcionamiento pulsado, la condición de corriente media sobre una ventana con ráfagas de transmisión sobre un fondo de recepción es:

$$
D_{\text{TX,max}} = \frac{I_{\text{LDO}} - I_{\text{base}}}{I_{\text{pk}} - I_{\text{base}}}
\tag{7.11}
$$

donde $D_{\text{TX,max}}$ es la fracción máxima de tiempo en transmisión, adimensional; $I_{\text{LDO}} = 250$ mA es la corriente media admisible; $I_{\text{base}}$ la corriente de fondo, en A; e $I_{\text{pk}}$ la corriente pico, en A. Con 88 mA y 340 mA, $D_{\text{TX,max}} = 0{,}643$. La media no suele ser la restricción activa; lo es la tensión instantánea.

### 7.2.7 Capacitancia de reserva

Supóngase el caso de diseño en que el regulador aporta como máximo $I_{\text{LDO}}$ y un banco en la salida aporta el déficit durante una ráfaga rectangular. La caída del riel es la suma del salto resistivo y la descarga:

$$
C_{\text{res,min}} = \frac{(I_{\text{pk}} - I_{\text{LDO}})\,t_{\text{burst}}}{\Delta V_{\text{adm}} - (I_{\text{pk}} - I_{\text{LDO}})\,\text{ESR}}, \qquad \Delta V_{\text{adm}} = V_{OUT,\min} - V_{\text{floor}}
\tag{7.12}
$$

donde:

- $C_{\text{res,min}}$ es la capacitancia **efectiva** mínima, en F;
- $t_{\text{burst}}$ es la duración de la ráfaga, en s;
- $\text{ESR}$ es la resistencia serie equivalente del banco, en $\Omega$;
- $\Delta V_{\text{adm}}$ es el hundimiento admisible, en V;
- $V_{\text{floor}}$ es el piso del riel, en V. Se adopta 3,05 V, el calculado para memoria interna de 3,3 V con 25 mA a través de $R_{SPI} = 14\ \Omega$ (**F07**, Tabla 5-3, p. 65, y Sección 1.2.2, Ec. (1.1)); la corriente de 25 mA es un supuesto de diseño.

La Ec. (7.12) supone que el regulador sostiene exactamente $I_{\text{LDO}}$ sin transitorio propio, lo cual es optimista en los primeros microsegundos. Su relación con la ecuación de caída por tiempo de respuesta de la Sección 1.2.2 (Ecs. (1.3) y (1.4)) es de complemento: aquella cubre el escalón completo mientras el lazo responde; esta cubre el déficit que el lazo no puede cubrir mientras dura la ráfaga. El diseño debe cumplir ambas.

**F07** no publica la duración de las ráfagas. Depende de la modulación, la longitud de trama, la agregación y la pila de red, y debe medirse: [VERIFICAR EN FUENTE: duración máxima de ráfaga de transmisión Wi-Fi del ESP32-S3 para la configuración de red usada]. La Tabla 7.4 barre ese parámetro.

**Tabla 7.4 — Capacitancia efectiva mínima según la Ec. (7.12) para 340 mA, 250 mA del LDO y ESR de 50 m$\Omega$ (duraciones supuestas).**

| $t_{\text{burst}}$ supuesto | Salida típica ($\Delta V_{\text{adm}} = 0{,}204$ V) | Peor caso ($\Delta V_{\text{adm}} = 0{,}103$ V) |
|---|---|---|
| 0,2 ms | 90 $\mu$F | 183 $\mu$F |
| 1 ms | 451 $\mu$F | 914 $\mu$F |
| 4 ms | 1805 $\mu$F | 3655 $\mu$F |
| 12 ms | 5415 $\mu$F | 10966 $\mu$F |

Tras la ráfaga el banco se recarga con la corriente sobrante:

$$
t_{\text{recarga}} = \frac{(I_{\text{pk}} - I_{\text{LDO}})\,t_{\text{burst}}}{I_{\text{LDO}} - I_{\text{base}}}
\tag{7.13}
$$

donde $t_{\text{recarga}}$ es el tiempo mínimo de reposición de carga entre ráfagas, en s. Con 1 ms de ráfaga y 88 mA de fondo, $t_{\text{recarga}} = 0{,}556$ ms. Si las ráfagas llegan más juntas, la carga se agota acumulativamente aunque cada una por separado cumpla.

La reserva tiene límites que la ecuación no muestra: arranque lento (Ec. 7.10), tensión inversa al retirar la entrada, volumen, envejecimiento y **corriente de fuga**. Una fuga de unos pocos microamperios en un condensador de polímero o electrolítico duplicaría el presupuesto de sueño; el valor depende de la pieza: [VERIFICAR EN DATASHEET: corriente de fuga del condensador de reserva a 3,3 V y a la temperatura máxima de campo].

---

## 7.3 Implementación práctica paso a paso

### 7.3.1 Esquema de la etapa y reglas de trazado

Secuencia de la fuente hacia la carga para un nodo que use el `MCP1700-3302E/TO` dentro de sus límites:

1. **Fuente de entrada** entre 3,6 y 6,0 V en operación, con protección contra inversión de polaridad cuya caída se descuente del presupuesto de la Ec. (7.2).
2. **Protección ESD** y capacitor de entrada principal de al menos 10 $\mu$F donde la alimentación entra en la placa (**F01**, p. 5).
3. **$C_{IN}$ de 1 $\mu$F o mayor**, cerámico X7R, junto a los terminales 2 (`VIN`) y 1 (`GND`).
4. **Regulador TO-92**, terminal 1 a un retorno de masa sin caídas apreciables respecto del negativo de la carga, como pide la sección 3.1 (p. 11).
5. **$C_{OUT}$** de 1 $\mu$F como mínimo, físicamente junto al terminal 3 (sección 3.2, p. 11), con ESR no superior a 2 $\Omega$.
6. **Banco de reserva** solo si el estudio de la sección 7.2.7 lo justifica, aguas abajo de $C_{OUT}$, con ruta de descarga ante pérdida de entrada.
7. **Desacoplo del SoC** según las Secciones 1.2.1 y 1.2.2, y supervisor en `CHIP_PU` cuando la rampa sea lenta.
8. **Puntos de prueba** en entrada, salida y retorno; puente o resistencia de muestreo para insertar el instrumento de corriente (Secciones 8.2.1 y 8.2.3).

### 7.3.2 Protocolo de caracterización en banco

Los criterios derivan de las definiciones de **F06**; los márgenes de aceptación son decisiones de proyecto.

1. **Reposo:** con salida sin carga y $V_{IN} = 4{,}3$ V, medir la corriente de entrada con un instrumento de resolución mejor que 0,1 $\mu$A. Aceptación: $I_q \le 4\ \mu$A. Descontar fugas de capacitores midiendo la placa con y sin el regulador.
2. **Salida:** registrar `VOUT` a 100 $\mu$A y a 250 mA con pulsos cortos para no calentar (nota 4, p. 3).
3. **Caída:** medir `VOUT` con $V_{IN} = V_R + 1$ V; reducir $V_{IN}$ hasta que la salida baje un 2 % respecto de esa lectura; anotar $V_{IN} - V_{OUT}$ a 100, 200 y 250 mA. Los puntos de 300 y 340 mA se rotulan como caracterización propia sin garantía del fabricante.
4. **Transitorio:** aplicar escalones de la corriente base a la pico con flancos y duraciones representativos; medir con sonda de retorno corto el valle en el terminal del SoC. Como referencia, las Figuras 2-19 a 2-21 (p. 9) muestran, en lectura gráfica aproximada, hundimientos del orden de 0,4 a 0,5 V ante escalones de 100 a 200 mA con 1 $\mu$F o con 22 $\mu$F de 1 $\Omega$ de ESR. Esos ensayos no corresponden a $V_R = 3{,}3$ V ni a bancos de baja ESR, pero indican que la respuesta del lazo, por sí sola, ya consume más que el margen de la Ec. (7.12).
5. **Térmico:** operar al ciclo de peor caso dentro de una cámara a $T_{A}$ máxima y estimar $T_J$ con la Ec. (7.7) y la temperatura de encapsulado medida.
6. **Pérdida de entrada:** abrir `VIN` con el banco de reserva cargado y registrar simultáneamente entrada y salida; aceptación: $V_{OUT} - V_{IN} \le 0{,}3$ V en todo instante.

### 7.3.3 Auditoría de *brownout* y contención de radio en C

El detector interno vigila `VDD3P3`, `VDD3P3_RTC` y `VDD3P3_CPU` con umbral por defecto de 2,7 V y puede desconectar bloques de consumo como LNA y PA (**F08**, sección 10.3.4.4, p. 574). El módulo siguiente lee, sin modificar, el registro `RTC_CNTL_RTC_BROWN_OUT_REG` (`0x6000_80E8`; **F08**, p. 623) y la causa de reinicio (`0x6000_8038`; **F08**, Tabla 7.1-1, p. 528).

**Suposiciones y modos de fallo:**

- El contador de *brownouts* consecutivos lo persiste el llamador en un almacenamiento que sobreviva al reinicio; su elección se trata en la Sección 14.2.3. Si el almacenamiento se pierde, la política vuelve a su estado menos restrictivo.
- La política no ajusta la potencia de transmisión: solo informa. La función de ESP-IDF que la limite no consta en las fuentes: [VERIFICAR EN FUENTE: API de ESP-IDF para limitar la potencia de transmisión Wi-Fi y Bluetooth LE].
- El bit `RTC_CNTL_BROWN_OUT_RST_SEL` tiene descripciones opuestas en **F08** (véase 7.3.5), por lo que el código lo reporta como bit crudo.
- El código no se ha compilado contra ESP-IDF; la sintaxis solo se revisó con cabeceras sustitutas.

```c
/* Auditoria de brownout y politica de contencion de radio (Capitulo 7).
 * Fuentes: F08, Tabla 7.1-1 (p. 528), seccion 10.3.4.4 y Registro 10.51 (p. 623).
 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "esp_err.h"
#include "esp_log.h"

#define S3_RTC_CNTL_BASE              0x60008000UL
#define S3_RTC_RESET_STATE_REG        (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE + 0x0038UL))
#define S3_RTC_BROWN_OUT_REG          (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE + 0x00E8UL))

#define S3_RST_CAUSE_MASK             0x3FU
#define S3_RST_CAUSE_BROWNOUT         0x0FU
#define S3_BOD_ENA_BIT                (1UL << 30)
#define S3_BOD_ANA_RST_EN_BIT         (1UL << 28)
#define S3_BOD_RST_SEL_BIT            (1UL << 27)
#define S3_BOD_RST_ENA_BIT            (1UL << 26)
#define S3_BOD_RST_WAIT_SHIFT         16U
#define S3_BOD_RST_WAIT_MASK          0x3FFU
#define S3_BOD_PD_RF_ENA_BIT          (1UL << 15)
#define S3_BOD_CLOSE_FLASH_ENA_BIT    (1UL << 14)

/* Umbrales de politica: decisiones de proyecto, no valores de fabricante. */
#define BOD_STREAK_BACKOFF            1U
#define BOD_STREAK_INHIBIT            3U

typedef struct {
    uint8_t  reset_cause_pro;
    bool     bod_enabled;
    bool     bod_mode0_reset;
    bool     bod_analog_reset;
    bool     rst_sel_raw;
    bool     rf_power_down;
    bool     flash_power_down;
    uint16_t rst_wait_cycles;
} s3_power_audit_t;

typedef enum {
    RADIO_NORMAL = 0,    /* Perfil de radio de produccion */
    RADIO_BACKOFF = 1,   /* Aplazar transmision y reducir su duracion */
    RADIO_INHIBIT = 2    /* No encender radio: solo medir y almacenar */
} radio_policy_t;

static const char *TAG = "PWR_AUDIT";

/* Funcion pura: permite pruebas en el anfitrion con valores sinteticos. */
void s3_decode_power_audit(uint32_t rst_state, uint32_t bod, s3_power_audit_t *out)
{
    out->reset_cause_pro  = (uint8_t)(rst_state & S3_RST_CAUSE_MASK);
    out->bod_enabled      = (bod & S3_BOD_ENA_BIT) != 0U;
    out->bod_mode0_reset  = (bod & S3_BOD_RST_ENA_BIT) != 0U;
    out->bod_analog_reset = (bod & S3_BOD_ANA_RST_EN_BIT) != 0U;
    out->rst_sel_raw      = (bod & S3_BOD_RST_SEL_BIT) != 0U;
    out->rf_power_down    = (bod & S3_BOD_PD_RF_ENA_BIT) != 0U;
    out->flash_power_down = (bod & S3_BOD_CLOSE_FLASH_ENA_BIT) != 0U;
    out->rst_wait_cycles  =
        (uint16_t)((bod >> S3_BOD_RST_WAIT_SHIFT) & S3_BOD_RST_WAIT_MASK);
}

/* streak: contador persistido por el llamador. cycle_ok: true solo si el
 * ciclo anterior completo una transmision sin reinicio. */
radio_policy_t s3_radio_policy(const s3_power_audit_t *a, bool cycle_ok, uint32_t *streak)
{
    if (a->reset_cause_pro == S3_RST_CAUSE_BROWNOUT) {
        if (*streak < UINT32_MAX) {
            (*streak)++;
        }
    } else if (cycle_ok) {
        *streak = 0U;
    }
    if (*streak >= BOD_STREAK_INHIBIT) {
        return RADIO_INHIBIT;
    }
    return (*streak >= BOD_STREAK_BACKOFF) ? RADIO_BACKOFF : RADIO_NORMAL;
}

esp_err_t s3_power_audit_read(s3_power_audit_t *out)
{
    if (out == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    s3_decode_power_audit(S3_RTC_RESET_STATE_REG, S3_RTC_BROWN_OUT_REG, out);
    ESP_LOGI(TAG, "causa=0x%02X bod=%d rf_pd=%d flash_pd=%d wait=%u",
             (unsigned)out->reset_cause_pro, (int)out->bod_enabled,
             (int)out->rf_power_down, (int)out->flash_power_down,
             (unsigned)out->rst_wait_cycles);
    if (!out->bod_enabled && !out->bod_analog_reset) {
        ESP_LOGE(TAG, "Sin deteccion de brownout: riesgo de escritura Flash corrupta");
        return ESP_ERR_INVALID_STATE;
    }
    return ESP_OK;
}
```

Una política como `RADIO_INHIBIT` tiene un modo de fallo propio: un nodo con la batería agotada puede quedar mudo indefinidamente. La salida de ese estado debe condicionarse a una medida de tensión recuperada o a un temporizador largo, y nunca a desactivar el detector.

La política no cura la causa. Si la fuente no cumple los 500 mA, reducir la frecuencia de transmisión disminuye la probabilidad de caída, pero cada ráfaga conserva la misma corriente pico.

### 7.3.4 Calculadora de diseño reproducible

El script reproduce las cifras de la sección 7.2 y las Tablas 7.3 y 7.4.

```python
"""Capitulo 7: ventana de salida, caida, eficiencia, termica y reserva del MCP1700-3302E."""
V_R, I_CONT, I_PK, I_BASE = 3.3, 0.250, 0.340, 0.088
THETA_JA, TJ_MAX = 92.0, 125.0

v_min_peor = V_R * (1 - 0.03) * (1 - 0.015)
v_min_tip = V_R * (1 - 0.004) * (1 - 0.010)
assert abs(v_min_peor - 3.1530) < 1e-4 and abs(v_min_tip - 3.2539) < 1e-4

vin_min = [max(2.3, V_R * 1.03 + vdo) for vdo in (0.178, 0.350)]
assert [round(v, 3) for v in vin_min] == [3.577, 3.749]
r_do = [vdo / I_CONT for vdo in (0.178, 0.350)]
assert [round(r, 3) for r in r_do] == [0.712, 1.4]
assert [round(r * I_PK, 3) for r in r_do] == [0.242, 0.476]  # extrapolacion

def eta(vin, i_out, i_gnd):
    return V_R * i_out / (vin * (i_out + i_gnd))

assert round(100 * eta(3.9, 8.35e-6, 1.6e-6), 1) == 71.0
assert round(100 * eta(3.9, 0.088, 25e-6), 1) == 84.6

pd = (6.0 - V_R * 0.97) * I_CONT + 6.0 * 4e-6
assert round(pd, 3) == 0.700 and round(pd * THETA_JA, 1) == 64.4
assert round(60 + pd * THETA_JA, 1) == 124.4
assert round((TJ_MAX - 40) / THETA_JA, 3) == 0.924
assert round((TJ_MAX - 60) / THETA_JA, 3) == 0.707
p_sc = 4.3 * 0.408
assert round(p_sc, 2) == 1.75 and round(p_sc * THETA_JA) == 161

d_max = (I_CONT - I_BASE) / (I_PK - I_BASE)
assert round(d_max, 3) == 0.643

def c_res(t_burst, v_out, esr=0.050, floor=3.05):
    di = I_PK - I_CONT
    margen = (v_out - floor) - di * esr
    assert margen > 0
    return di * t_burst / margen

tabla = [(round(c_res(t, v_min_tip) * 1e6), round(c_res(t, v_min_peor) * 1e6))
         for t in (0.2e-3, 1e-3, 4e-3, 12e-3)]
assert tabla == [(90, 183), (451, 914), (1805, 3655), (5415, 10966)], tabla
t_rec = (I_PK - I_CONT) * 1e-3 / (I_CONT - I_BASE)
assert round(t_rec * 1e3, 3) == 0.556

assert round(1000e-6 * V_R * 0.8 / 500e-6, 1) == 5.3
assert round(1000e-6 * V_R / 0.550 * 1e3, 1) == 6.0
for fila in tabla:
    print("C_res min (uF) tipico/peor:", fila)
print(f"Vout min={v_min_peor:.3f} V  Vin min={vin_min}  Dmax TX={d_max:.3f}")
```

### 7.3.5 Erratas y discrepancias detectadas en las fuentes

1. **F06, p. 14 frente a pp. 4 y 15:** la sección 6.2.1 estima $\theta_{JA}$ del SOT-23 en 230 °C/W, mientras la tabla térmica y el ejemplo usan 212 °C/W. No afecta al TO-92.
2. **F06, p. 1 frente a p. 3:** la caída típica de 178 mV se condiciona a $V_{OUT} = 2{,}8$ V en la portada y a $V_R \ge 2{,}5$ V en la tabla.
3. **F06, pp. 3 y 16 frente a p. 12:** la tabla exige un mínimo de 250 mA continuos; la sección 6.5 permite pulsos superiores sin acotar amplitud ni duración y cita 550 mA típicos de límite; la sección 4.2 describe un corte con reintento ante corriente excesiva sin indicar el umbral ni el tiempo.
4. **F08, p. 576 frente a p. 623:** la sección 10.3.4.4 asigna a `bod_mode0_rst_sel` el valor 0 al reinicio de chip y 1 al de sistema; el Registro 10.51 declara lo contrario. La discrepancia ya se registró en la Sección 1.3.4.

---

## 7.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 7.5 — Arquitecturas de alimentación para un nodo ESP32-S3 con exigencia de bajo consumo.**

| Arquitectura | Cumple 500 mA de F01 | Corriente de reposo añadida | Riesgo principal | Dictamen |
|---|---|---|---|---|
| A. `MCP1700` como fuente única | No | $I_q$ de 1,6 $\mu$A | *Brownout* en transmisión; sin garantía por encima de 250 mA | No apta para producción con Wi-Fi |
| B. `MCP1700` con banco de reserva | No | $I_q$ más fuga del banco | Duración de ráfaga no controlada; arranque lento; tensión inversa | Solo excepción documentada y ensayada en todo el rango |
| C. Solo Bluetooth LE a 9 dBm o menos | No (pico de 193 mA o menor) | $I_q$ | Configuración de radio errónea o calibración que supere el pico supuesto; CPU y memoria deben sumarse si se miden aparte | Aceptable como desviación justificada tras medir; no válida con Wi-Fi |
| D. Regulador único de al menos 500 mA y baja $I_q$ | Sí | Depende de la pieza | Mayor $I_q$ que la del `MCP1700` | Preferida. [VERIFICAR EN DATASHEET: regulador sustituto, corriente, caída y corriente de reposo] |
| E. Dos rieles: `MCP1700` para periféricos siempre encendidos y regulador principal para el SoC | Sí, en el riel del SoC | Suma de ambas $I_q$ | Secuencia de rieles, niveles lógicos con un dominio apagado, doble coste | Útil si los sensores deben vivir sin el SoC; no reduce la $I_q$ del riel del SoC |

Dos variantes se descartan. Poner dos LDO en paralelo para sumar corriente no tiene soporte en **F06**: no hay mecanismo declarado de reparto y las tolerancias de salida harían conducir a uno antes que al otro. Alimentar dominios separados del chip desnudo desde reguladores distintos exige cumplir la secuencia y las diferencias admisibles entre rieles, y en un módulo con un único terminal de 3,3 V ni siquiera es posible.

La opción C tiene una trampa: **F07** define los picos de la Tabla 5-8 como consumo en modo activo con radio, pero no publica corrientes para niveles intermedios ni para Wi-Fi con potencia reducida. No debe interpolarse.

**Tabla 7.6 — Modos de fallo de la etapa de regulación.**

| Modo de fallo | Causa raíz | Síntoma observable | Mitigación verificable |
|---|---|---|---|
| Reinicios con código `0x0F` al asociarse a la red | Pico de 340 mA sobre fuente de 250 mA y banco insuficiente | Reinicio cíclico; consumo medio elevado; batería agotada | Arquitectura D; medir valle en el SoC con margen sobre 3,05 V |
| Funciona en banco y falla con batería a media carga | $V_{IN}$ inferior a la Ec. (7.2); regulador en caída | Salida que sigue a la batería; fallos solo en frío o a carga alta | Corte de radio por tensión; ensayo con fuente programable y resistencia serie |
| Salida inestable u oscilante | $C_{OUT}$ ausente, lejano, con capacitancia efectiva menor de 1 $\mu$F o ESR mayor de 2 $\Omega$; fuente de alta impedancia | Rizado periódico; errores I2C | $C_{IN}$ y $C_{OUT}$ junto a los terminales; verificar en frío |
| Apagado intermitente en ambiente caliente | $T_J$ sobre 140 °C típicos por Ec. (7.7) | Riel que cae y vuelve con constante de tiempo térmica | Limitar $V_{IN}$ por Ec. (7.9); ampliar cobre |
| Ciclado ante cortocircuito | Protección de corriente y térmica alternándose | Consumo pulsante; calentamiento | Fusible o limitador aguas arriba; registrar eventos |
| Daño al retirar la batería | $V_{OUT} > V_{IN} + 0{,}3$ V por banco de reserva | Regulador degradado o en corto tras mantenimiento | Camino de descarga o bloqueo; ensayo 6 de 7.3.2 |
| Autonomía menor que la calculada | Fugas de capacitores, flujo de soldadura o carga residual mayor que $I_q$ | Corriente de reposo muy superior a 10 $\mu$A | Medir la placa por tramos; lavar y secar según proceso |
| Huella incorrecta | Confusión entre asignaciones TO-92 y SOT-23 | Calentamiento inmediato; salida nula o igual a la entrada | Revisión de huella contra Tabla 7.1; prueba con fuente limitada |

---

## 7.5 Caso de estudio cuantitativo: dictamen de un nodo de invernadero alimentado con `MCP1700-3302E/TO`

### Planteamiento del problema

Un prototipo usa el `MCP1700-3302E/TO` como fuente única de un ESP32-S3 con Wi-Fi, un `BME280` y un `AHT20`. Los siguientes datos son **supuestos de diseño declarados**, no especificaciones de ninguna celda ni medidas de red:

- Tensión de entrada de 3,6 a 4,2 V bajo carga; ambiente máximo de 60 °C.
- Ciclo de $T_{\text{cycle}} = 900$ s: 2,4 s a 100 mA de carga media, 0,1 s acumulados en ráfagas de 340 mA y 897,5 s en sueño.
- Corriente de reposo de la carga: 8 $\mu$A del SoC (**F07**, Tabla 5-10, p. 68), 0,1 $\mu$A típicos del `BME280` y 0,25 $\mu$A máximos del `AHT20` (Sección 9.2.2), en total 8,35 $\mu$A.
- Corriente de masa leída de la Figura 2-2: 25 $\mu$A a 100 mA y 41 $\mu$A para la fase de 340 mA (esta última, extrapolada).
- Ráfaga individual supuesta de 1 ms; banco instalado de 100 $\mu$F efectivos y ESR de 50 m$\Omega$.

Se pide dictaminar la viabilidad, cuantificar eficiencia y temperatura, y proponer la corrección.

### Resolución paso a paso

#### Paso 1 — Presupuesto estático de tensión

Con la Ec. (7.2) a 250 mA, la entrada mínima especificada es 3,749 V con caída máxima. El mínimo supuesto de 3,6 V **ya incumple** el presupuesto garantizado antes de considerar la radio. A 340 mA, la extrapolación de la Ec. (7.3) exige para mantener 3,05 V:

$$
V_{IN} \ge 3{,}05 + 1{,}40 \times 0{,}340 = 3{,}526\ \text{V}
$$

El margen aparente de 74 mV a 3,6 V descansa en un dato no especificado.

#### Paso 2 — Banco de reserva

Con salida de peor caso (3,153 V) la Ec. (7.12) exige 914 $\mu$F; con salida típica, 451 $\mu$F. Los 100 $\mu$F instalados producen, durante 1 ms:

$$
\Delta V = 0{,}090 \times 0{,}050 + \frac{0{,}090 \times 0{,}001}{100 \times 10^{-6}} = 0{,}0045 + 0{,}900 = 0{,}9045\ \text{V}
$$

El valle típico sería $3{,}254 - 0{,}905 = 2{,}349$ V, por debajo del umbral de 2,7 V del detector. En realidad el regulador puede entregar más de 250 mA mientras no alcance su límite, pero ese comportamiento no está garantizado: el diseño carece de base documental para afirmar que el riel se sostiene.

#### Paso 3 — Eficiencia y reparto de carga

La carga extraída por ciclo es $\sum (I_k + I_{\text{GND},k})\,t_k$:

- Fase media: $(100 + 0{,}025) \times 2{,}4 = 240{,}06$ mC.
- Ráfagas: $(340 + 0{,}041) \times 0{,}1 = 34{,}00$ mC.
- Sueño: $(8{,}35 + 1{,}6)\ \mu\text{A} \times 897{,}5\ \text{s} = 8{,}93$ mC.

El total es 282,99 mC, es decir $I_{\text{avg}} = 314{,}4\ \mu$A. El sueño representa el 3,2 % de la carga y la $I_q$ del regulador (1,44 mC) apenas el 0,5 %: en este perfil, elegir regulador por su $I_q$ no es la variable dominante. Con $V_{IN} = 3{,}9$ V constantes, la Ec. (7.6) da $\bar{\eta}_{\text{LDO}} = 84{,}2$ %.

#### Paso 4 — Térmica

La corriente media del ciclo es insignificante térmicamente. El peor caso razonable es un fallo de firmware que mantenga la transmisión continua: con 4,2 V, salida de 3,201 V y 340 mA, $P_D = 0{,}340$ W y $T_J = 60 + 0{,}340 \times 92 = 91{,}2$ °C. La temperatura no es el límite en este caso; lo es la corriente, que además supera la media admisible de 250 mA.

#### Paso 5 — Arranque con el banco corregido

Si se intentara la excepción con 1000 $\mu$F efectivos, la Ec. (7.10) con 91 mA de carga durante el arranque da $t_{\text{start}} = 7{,}19$ ms, frente a los 500 $\mu$s típicos. La red de `CHIP_PU` y el supervisor deben recalcularse.

#### Paso 6 — Dictamen

El prototipo **no es liberable**: incumple el requisito de 500 mA de **F01**, la entrada mínima de la Ec. (7.2) y el margen de la Ec. (7.12). La corrección adoptada es la arquitectura D, con el `MCP1700` reservado, si se desea, para un dominio de sensores de baja corriente (arquitectura E). El ensayo de aceptación de la nueva fuente es el protocolo 7.3.2 con escalones hasta 500 mA y entrada barrida hasta la tensión de corte del nodo.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 7.5: dictamen de un nodo con MCP1700-3302E/TO como fuente unica."""
fases = [  # (corriente de carga A, corriente de masa A, duracion s)
    (0.100, 25e-6, 2.4),
    (0.340, 41e-6, 0.1),   # i_gnd extrapolada
    (8.35e-6, 1.6e-6, 897.5),
]
T = sum(t for _, _, t in fases)
assert abs(T - 900.0) < 1e-9
q = [(i + g) * t for i, g, t in fases]
q_tot = sum(q)
assert [round(x * 1e3, 2) for x in q] == [240.06, 34.0, 8.93]
assert round(q_tot * 1e3, 2) == 282.99
assert round(q_tot / T * 1e6, 1) == 314.4
assert round(100 * q[2] / q_tot, 1) == 3.2
q_iq = 1.6e-6 * 897.5
assert round(q_iq * 1e3, 2) == 1.44 and round(100 * q_iq / q_tot, 1) == 0.5

VIN, VOUT = 3.9, 3.3
eta = sum(VOUT * i * t for i, _, t in fases) / (VIN * q_tot)
assert round(100 * eta, 1) == 84.2

assert round(3.3 * 1.03 + 0.350, 3) == 3.749
v_req = 3.05 + 1.40 * 0.340
assert round(v_req, 3) == 3.526 and round((3.6 - v_req) * 1e3) == 74

dv = 0.090 * 0.050 + 0.090 * 1e-3 / 100e-6
assert round(dv, 4) == 0.9045
v_tip = 3.3 * 0.996 * 0.990
assert round(v_tip - dv, 3) == 2.349 and v_tip - dv < 2.7

pd = (4.2 - 3.3 * 0.97) * 0.340
assert round(pd, 3) == 0.340 and round(60 + pd * 92, 1) == 91.2

t_start = 1000e-6 * 3.3 / (0.550 - 0.091)
assert round(t_start * 1e3, 2) == 7.19
print(f"Q={q_tot*1e3:.2f} mC  Iavg={q_tot/T*1e6:.1f} uA  eta={100*eta:.1f}%")
print(f"valle={v_tip-dv:.3f} V  Tj={60+pd*92:.1f} C  t_start={t_start*1e3:.2f} ms")
```

---

## 7.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico

**A1.** Compras sustituye el `MCP1700-3302E/TO` por un `MCP1700T-3302E/TT` y manufactura adapta la placa soldando las tres patas «en el mismo orden numérico». ¿Qué ocurre?

*Criterio de verificación:* En SOT-23 el terminal 2 es `VOUT` y el 3 es `VIN`, al revés que en TO-92 (Tabla 7.1). Conectar por número intercambia entrada y salida, lo que somete `VOUT` a una tensión superior a la de `VIN` y viola el máximo absoluto de $V_{IN} + 0{,}3$ V. Además cambia $\theta_{JA}$ de 92 a 212 °C/W.

**A2.** Un colega afirma: «la hoja técnica permite pulsos por encima de 250 mA y el límite es de 550 mA, así que 340 mA está resuelto». Refute o acote la afirmación.

*Criterio de verificación:* La permisividad de la sección 6.5 se refiere a que el límite interno evita daño mientras la media no exceda 250 mA. Los 550 mA son típicos a 25 °C, sin mínimo; la caída y la regulación no están especificadas por encima de 250 mA; y **F01** exige 500 mA de capacidad. La respuesta debe distinguir supervivencia del componente de integridad del riel.

**A3.** Se propone resolver el problema colocando 4700 $\mu$F a la salida. Enumere tres efectos adversos que deban ensayarse antes de aceptar.

*Criterio de verificación:* Cualesquiera tres entre: arranque prolongado por la Ec. (7.10) (unos 28 ms sin carga a 550 mA) con impacto en `CHIP_PU`; posible reintento repetido de la protección de corriente; tensión inversa al retirar la entrada; fuga que consuma el presupuesto de sueño; capacitancia máxima no especificada.

**A4.** El registro de campo muestra reinicios `0x0F` y un ingeniero propone poner a cero `RTC_CNTL_BROWN_OUT_ENA`. Indique por qué es inaceptable y qué acción corresponde.

*Criterio de verificación:* El detector protege la ejecución y la escritura en memoria no volátil cuando algún riel cae bajo 2,7 V; deshabilitarlo transforma un reinicio visible en corrupción posible. Corresponde medir el valle, revisar entrada mínima y fuente, y aplicar contención de radio mientras se corrige el hardware.

**A5.** ¿Por qué `s3_radio_policy()` solo reinicia el contador cuando `cycle_ok` es verdadero y no en cualquier reinicio distinto de `0x0F`?

*Criterio de verificación:* Un despertar de sueño profundo o un reinicio por software sin haber transmitido no demuestra que la fuente soporte la ráfaga; borrar el contador en esos casos permitiría oscilar entre inhibición y fallo.

### B. Problemas cuantitativos

**B1.** Calcule $V_{OUT,\min}$ y $V_{IN,\min}$ especificado a 250 mA para un diseño que solo opere a 25 °C usando tolerancia de $\pm 2$ % y regulación de carga máxima.

*Criterio de verificación:* $V_{OUT,\min} = 3{,}3 \times 0{,}98 \times 0{,}985 = 3{,}185$ V. La nota 1 de **F06** usa literalmente el 3 %, de modo que $V_{IN,\min}$ especificado sigue siendo 3,749 V; relajarlo al 2 % ($3{,}366 + 0{,}350 = 3{,}716$ V) es una desviación que debe declararse.

**B2.** Con $V_{IN} = 5{,}0$ V, salida de 3,3 V, 150 mA, $I_{\text{GND}} = 30\ \mu$A supuesta y TO-92 a 50 °C, halle $P_D$, $T_J$ y $\eta_{\text{LDO}}$.

*Criterio de verificación:* $P_D = 1{,}7 \times 0{,}150 + 5{,}0 \times 30 \times 10^{-6} = 0{,}2552$ W; $T_J = 50 + 0{,}2552 \times 92 = 73{,}5$ °C; $\eta_{\text{LDO}} = 65{,}99$ %, aproximadamente 66,0 %.

**B3.** ¿Cuál es la entrada máxima admisible por temperatura a 85 °C ambiente con 250 mA y salida de 3,201 V?

*Criterio de verificación:* Ec. (7.9): $3{,}201 + 40/(92 \times 0{,}250) = 3{,}201 + 1{,}739 = 4{,}94$ V.

**B4.** Para ráfagas de 335 mA y 2 ms (supuestas), ESR de 20 m$\Omega$ y salida típica de 3,254 V sobre un piso de 3,05 V, calcule $C_{\text{res,min}}$.

*Criterio de verificación:* $\Delta I = 85$ mA; $\Delta V_{\text{adm}} = 0{,}2039$ V; margen $0{,}2039 - 0{,}0017 = 0{,}2022$ V; $C = 0{,}085 \times 0{,}002 / 0{,}2022 = 841\ \mu$F efectivos.

**B5.** Con 91 mA de fondo y ráfagas de 291 mA de 3 ms, determine el tiempo mínimo de recarga y el ciclo de trabajo máximo por corriente media.

*Criterio de verificación:* $t_{\text{recarga}} = 41 \times 3 / (250 - 91) = 0{,}774$ ms. $D_{\text{TX,max}} = 159/200 = 0{,}795$.

---

## 7.7 Resumen de estado

1. El `MCP1700-3302E/TO` es un LDO PMOS de 3,3 V en TO-92 (1 `GND`, 2 `VIN`, 3 `VOUT`) con $I_q$ de 1,6 $\mu$A típicos y 4 $\mu$A máximos, 250 mA continuos, caída de 178 mV típicos y 350 mV máximos a 250 mA y $\theta_{JA}$ de 92 °C/W.
2. La salida de peor caso es 3,153 V y la entrada mínima especificada a plena carga 3,749 V; la corriente de batería de un LDO es la de la carga más la de masa, y la eficiencia de ciclo es un cociente de energías.
3. Como fuente única incumple los 500 mA que exige Espressif: los picos de 283 a 340 mA de Wi-Fi superan los 250 mA, y la tolerancia a pulsos de la hoja técnica no garantiza la tensión del riel.
4. Un banco de reserva requiere cientos o miles de microfaradios según la duración de ráfaga, con costes en arranque, fuga y tensión inversa; la solución preferida es un regulador de al menos 500 mA (por verificar en hoja técnica) o el particionado de rieles, sin desactivar nunca el *brownout*.
5. Fijada la etapa de regulación, el Capítulo 8 instrumenta la corriente y la potencia reales del nodo con el monitor `INA219` en el Capítulo 8 (Sección 8.2, Ecs. (8.1)–(8.16)).
