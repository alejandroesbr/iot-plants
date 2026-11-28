# Apéndice — Erratas de las fuentes y marcas pendientes de verificación

**Agronomía Cuantitativa — Ingeniería del Agua, Física de Suelos y Calibración de Sensado en Campo y Contenedores**

Este apéndice se genera con `herramientas/auditoria_fase3.py` a partir de los capítulos 1 a 15. Reúne, sin reescribirlas, las erratas e inconsistencias de fuentes primarias detectadas al validar cada capítulo con Python, y el inventario de marcas `[VERIFICAR EN FUENTE]` que siguen abiertas. Para corregir una errata o cerrar una marca, edite el capítulo y vuelva a ejecutar el script.

## A.1 Marcas `[VERIFICAR EN FUENTE]` pendientes

Total: **11** marcas en 7 capítulos.

| Archivo | Línea | Qué falta verificar |
|---|---|---|
| `cap-08.md` | 366 | volumen de medida del SEN0193 |
| `cap-08.md` | 475 | naturaleza de la variable "Hz" registrada por Kulmány *et al.* (2022) |
| `cap-09.md` | 667 | humedad gravimétrica del suelo secado al aire usado para llenar los baldes en Jiménez *et al.* (2020) |
| `cap-10.md` | 612 | naturaleza de la variable "Hz" registrada por Kulmány *et al.* (2022) |
| `cap-11.md` | 313 | unidades del cambio medio de θ por °C en el resumen de ZHU; 0,21 m³/m³ por °C es físicamente imposible |
| `cap-11.md` | 320 | coeficiente térmico del SEN0193 en suelo mineral y en sustrato |
| `cap-11.md` | 364 | sensibilidad del SEN0193 a la CE del agua de poro |
| `cap-11.md` | 794 | densidad aparente efectiva de las muestras de ABD |
| `cap-12.md` | 287 | forma exacta de la Ec. 3 de MY15 para CF_max, publicada como imagen |
| `cap-13.md` | 263 | estadístico exacto con que ASAE (1996a) construye la Tabla 4; en este capítulo solo se usa la tabla con interpolación lineal en U_s y escalado 1/sqrt(n) |
| `cap-14.md` | 251 | datos de crecimiento de BEL13, si existen en la versión PDF |

Menciones de la marca sin dato pendiente (remiten a marcas de la tabla anterior): `cap-11.md`, línea 44; `cap-11.md`, línea 796.

## A.2 Compendio de erratas por capítulo

### Capítulo 2 — $ET_o$ con la ecuación FAO Penman-Monteith a partir de datos diarios

**Errata señalada en el texto** (`cap-02.md`, línea 306)

**Errata de la fuente.** La Ec. 3.46 impresa en FAO-56 Rev. 1 (p. 92) muestra el coeficiente 0,7. Sin embargo, el Ejemplo 3.12 de la misma fuente (p. 93) calcula $G$ = 0,07 × (18,8 − 14,1) = 0,33 MJ/(m²·día), y la Ec. 3.47, que se usa cuando falta el mes siguiente, emplea 0,14 = 2 × 0,07. Además, la Ec. 3.44 con los valores de la fuente ($c_s$ = 2,1 MJ/(m³·°C), $\Delta z$ ≈ 2 m y $\Delta t$ ≈ 2 meses, unos 60 días) da 2,1 × 2 / 60 ≈ 0,07. Este libro usa 0,07.

**Errata señalada en el texto** (`cap-02.md`, línea 552)

**Erratas de la fuente detectadas durante la validación.** En el Ejemplo 4.2 de FAO-56 Rev. 1 (pp. 119–120):
- falta la división por 2 en la línea de $e_s$, aunque el resultado (1,997 kPa) es correcto;
- se usa $N$ = 16,3 h en el cociente $n/N$, aunque el renglón anterior da $N$ = 16,1 h.

### Capítulo 3 — $ET_c$ con coeficiente de cultivo simple, dual y el límite superior $K_{c,\max}$

**Errata señalada en el texto** (`cap-03.md`, línea 285)

**Erratas del Recuadro 6.1 (p. 187).**
1. El Recuadro dice "If $t_1 < t_w$ then $K_{c,\text{ini}}$ = 1,15". La condición está invertida respecto de la Ec. 6.8 (válida para $t_w < t_1$) y del Ejemplo 6.5 ("since $t_w > t_1$, use Eq. 6.7"). Este libro aplica la Ec. 6.8.
2. La expresión de $REW_{\text{cor}}$ para la Figura 6.1 aparece truncada: "min (max (2.5, 6/(ETo)^0.5),". El Ejemplo 6.5 muestra el límite superior completo: "min(max(2.5, 6/(5^0.5)), 7)".

**Errata señalada en el texto** (`cap-03.md`, línea 312)

**Errata menor.** En la definición de $h$ de la Ec. 7.2 (p. 216), el rango de validez se copió por error del de $HR_{\min}$ ("for 20% ≤ RHmin ≤ 80%"). Este libro usa los rangos de $h$ de las Ec. 6.16 y 6.19.

**Errata señalada en el texto** (`cap-03.md`, línea 524)

**Errata del Ejemplo 6.5 (p. 189).** Con los valores que el propio ejemplo imprime ($TEW_{\text{cor}}$ = 10 mm, $REW_{\text{cor}}$ = 2,7 mm, $t_1$ = 0,47 días, $t_w$ = 3,5 días, $E_{so}$ = 5,75 mm/día), la Ec. 6.7 da:

**Errata señalada en el texto** (`cap-03.md`, línea 532)

**Otra errata tipográfica detectada:**
- **Ejemplo 7.3 (p. 234):** la leyenda de la columna 7 dice "(2) − (6)", pero los valores de la tabla son (2) + (6), es decir, el agotamiento aumenta con la evaporación.

### Capítulo 4 — Balance hídrico de la zona radicular: TAW, RAW, $K_s$, láminas y tiempos de riego

**4.3.4 Erratas y convenciones de las fuentes** (`cap-04.md`, línea 534)

**FAO-56 Rev. 1, cap. 8:**

1. **Ec. 8.23 (p. 287).** Está impresa como $p_{\text{salt}} = p - b\,(EC_e - EC_{e,\text{thr}})\,p$. Como $b$ está en %/(dS/m), falta dividir por 100. Con la forma impresa, el Ejemplo 8.4 daría $p_{\text{salt}}$ = 0,4 − 19 × 0,5 × 0,4 = −3,4, un valor sin sentido. Con $b$/100 da 0,362 y $RAW_{\text{salt}}$ = 39,4 mm, que es el valor del ejemplo. Este libro usa la forma con $b$/100 (Ec. 4.13).
2. **Ejemplo 8.2 (p. 265).** El agotamiento final del día 10 es 97,8 + 3,6 = 101,4 mm, no 100,8 mm. Además, la leyenda de la columna 6 cita la "Eq. 8.5" para $K_s$, pero corresponde a la Ec. 8.6.
3. **Ejemplo 8.3 (pp. 274–275).** La leyenda cita la "Eq. 8.5" para $K_s$ (debería ser la Ec. 8.6) y la "Eq. 8.9" para $DP$ (debería ser la Ec. 8.15).
   - **Diferencia de convención en el día 1.** El ejemplo imprime $DP$ = 17 mm (= 40 − 23) y $D_r$ final = 5 mm (la ET del día). Es decir, descuenta la percolación antes que la ET.
   - La Ec. 8.15 y el texto de la p. 267 ("following any ET for that day") dan, en cambio, $DP$ = 40 − 5,5 − 23 = 11,5 mm y $D_r$ final = 0.
   - Este libro sigue la Ec. 8.15. La diferencia (5,5 mm) se compensa en los días siguientes.
4. **Ejemplo 8.4 (p. 290).**
   - Atribuye el umbral y la pendiente a la "Table 8.5", que trata del ascenso capilar. Corresponden a las Tablas 8.7 a 8.10.
   - El encabezado de la columna de $K_s$ con sal cita la "Eq. 8.26", pero es la Ec. 8.25.
   - Usa $EC_e$ = 1,5 dS/m redondeado; la Ec. 8.26 con $LF$ = 0,15 da 1,53 dS/m.

**FAO Mód. 9:**

5. **Ec. 12 (p. 9).** Define $IR_g$ en mm/día, pero el Ejemplo 7 usa litros por planta y día (285 = 7,93 × 6 × 6). La Ec. (4.20) de este libro hace explícita la conversión $I_g\,S_p\,S_r$.
6. **Ejemplo 5 (p. 7).** Los numeradores están intercambiados: para $P_w$ = 50 % imprime "(6 × 6) × 0,6" y para $P_w$ = 60 % imprime "(6 × 6) × 0,5". Los resultados impresos (4,5 y 5,4) son los correctos para 50 % y 60 %.
7. **Ec. 2 y Ec. 7.** La Ec. 2 incluye LR dentro de $IR_n$, pero el Ejemplo 4 aplica la Ec. 7 con $IR_n$ sin LR (7,1 × 0,85). La Ec. (4.18) de este libro evita esa circularidad.

### Capítulo 5 — Relaciones masa-volumen en suelos minerales y sustratos

**5.3.4 Erratas e inconsistencias de las fuentes** (`cap-05.md`, línea 430)

1. **GLOSOLAN-SOP-22, sección 9 (p. 9 del SOP).** Las dos fórmulas de densidad aparente terminan en "× 100". Con masa en g y volumen en cm³, ese factor da un número cien veces mayor, incompatible con g/cm³ y con la instrucción del propio SOP de informar al 0,01 g/cm³. Este libro usa la Ec. (5.2) sin ese factor. En la porosidad, en cambio, "× 100" sí es correcto porque la expresa en %.
2. **GLOSOLAN, Tabla 1 (p. 10 del SOP).**
   - Para "Sandy clays, silty clay loams, some clay loams" escribe "<1,58" en la columna de densidad que restringe las raíces. La tabla de NRCS de la que proviene dice ">1,58", que es lo coherente con el resto de la columna. Este libro usa ">1,58".
   - Para "Silts, silt loams" el valor ideal es "<1,30" en GLOSOLAN y "<1,40" en NRCS; este libro usa el de NRCS, la fuente original.
3. **GLOSOLAN, p. 10.** Cita "Arshad, Lowery y Grossman, 2015" en el texto, pero la lista de referencias da 1996.
4. **NRCS, tabla 4.** Llama a 2,65 g/cm³ "average bulk density of rock". Por la forma en que se usa en $\phi = 1 - D_s/2{,}65$, se trata de la densidad de los sólidos minerales, es decir, la densidad de partícula $D_p$. NRCS también expresa $\theta$ en "g/cm³" cuando, con $\rho_w$ = 1, son cm³/cm³.
5. **F2, p. 76.** Describe "100-cm³ steel cylinders (5 cm in diameter by 5 cm in height)", pero $\pi \times 2{,}5^2 \times 5$ = 98,17 cm³. Si se usara el volumen nominal, $D_s$ quedaría sesgada un −1,8 %. La Ec. 1 de F2 omite $\rho_w$ (sección 5.2.5).
6. **F2, comprobación del balde.** El volumen útil (4,66 L) por $D_s$ (1,43 g/cm³) da 6664 g de suelo seco, y F2 usó 7024 g de suelo **secado al aire**. Si ambas cifras son exactas, la diferencia (5,4 %) correspondería al agua higroscópica del suelo secado al aire. F2 no informa esa humedad, de modo que este cálculo es una inferencia y no un dato de la fuente.

### Capítulo 6 — Curvas de retención hídrica y el modelo de van Genuchten

**6.3.4 Erratas e inconsistencias de las fuentes** (`cap-06.md`, línea 443)

1. **VG80, p. 896.** El texto dice que $\alpha$ de la arenisca Hygiene "was found to be 0.079 (1/cm)", pero la Tabla 1 (p. 897) da 0,0079.
   - El propio texto afirma que la curva se vuelve abrupta hacia $h$ = −125 cm y que $\alpha$ es "aproximadamente el inverso" de esa succión: 1/125 = 0,008.
   - Con $\alpha$ = 0,0079, la Ec. (6.6) da $h_P$ = 128 cm; con 0,079 daría 12,8 cm.
   - El valor correcto es el de la tabla.
2. **VG80, p. 895.** El ejemplo ilustrativo lee en la gráfica $h_P$ ≈ 355 cm, mientras que el valor exacto con $\alpha$ = 0,005 y $n$ = 2 es 346 cm. No es una errata: es la imprecisión propia del método gráfico, que solo pretende dar valores iniciales. De hecho, 355 cm devuelve $\alpha$ = 0,0049 ≈ 0,005.
3. **RETC, Tabla 1.** Algunos valores de $m$ entre paréntesis difieren en la tercera cifra de los calculados con el $n$ impreso: 0,816 frente a 0,817 (Weld) y 0,185 frente a 0,184 (Sarpy). Se atribuye al redondeo de $n$ en la tabla, no a un error de cálculo.
4. **RETC, Ec. 61 ($r^2$).** Algunas sumas aparecen sin el peso $w_i$: $\sum\hat{y}_i\sum y_i$ en el numerador y el segundo corchete del denominador. Con $w_i$ = 1, que es el caso de este libro, la expresión es exacta. Con pesos distintos de 1, conviene usar la forma ponderada completa.
5. **NEH 652, Fig. 2–1.** La tabla de la figura dice "Course" en lugar de "Coarse" (textura gruesa). El manual usa bar y atmósfera como equivalentes (sección 6.2.1).
6. **FAO-56, Tabla 7.5.** Escribe "Silt clay loam" en lugar de "Silty clay loam". FAO-56 no asigna succiones a $\theta_{FC}$ ni a $\theta_{WP}$, por lo que sus rangos no son comparables punto a punto con valores derivados de una curva sin fijar antes ese criterio.

### Capítulo 7 — Densidad aparente, agua disponible y sustratos en contenedor

**7.3.4 Erratas e inconsistencias de las fuentes** (`cap-07.md`, línea 323)

1. **NGO21, Tabla 3, nota (p. 1938).** Dice "CV is the ratio of mean to SD", cuando el coeficiente de variación es la desviación típica dividida por la media. Los valores de la tabla siguen la definición correcta: Mountview, 0,0082/0,0579 = 14,2 %, frente a 14,10 % impreso.
2. **NGO21, Tabla 4.** Con la Ec. (7.5) y la $\theta_w$ calculada a partir de la curva sin compactar, $\alpha_c$ difiere hasta un 2,3 % del valor tabulado. Probablemente los autores usaron la $\theta_w$ medida. No es una errata, pero indica que $\alpha_c$ es sensible a $\theta_w$.
3. **ALT18, Tabla 1.** La media de AS de la corteza envejecida aparece como "31.8.0 ± 2.1"; el valor correcto es 31,8 (media de los seis valores = 31,77).
4. **ALT18, resumen (p. 1883).** Afirma que el envejecimiento "increased container capacity (CC) 21.4%", pero las medias de la Tabla 1 dan 50,8 − 29,9 = **20,9** puntos. La cifra de AS (−17,2 puntos) sí coincide. La diferencia puede venir de medias estimadas por el modelo estadístico en lugar de medias aritméticas; este libro usa las de la Tabla 1.
5. **ALT18, Tabla 4.** La cabecera indica "cm³·cm⁻³" para EAW, WBC y ">100 hPa", pero los valores están en % del volumen (11,79 significa 0,1179 m³/m³). Además, EAW y WBC no se reproducen a partir de los parámetros tabulados (diferencias de 0,8 a 2,0 puntos), aunque $\theta$(100 hPa) sí. Probablemente se calcularon con los datos medidos y no con la curva ajustada. Este libro usa la columna ">100 hPa" y no EAW ni WBC.
6. **NEH 652 (pp. 2–16 y 9–6).** Define la densidad aparente con el volumen del suelo **cerca de la capacidad de campo**. El método del cilindro de GLOSOLAN toma el volumen del suelo en el estado en que se muestrea. En suelos que se contraen y se expanden, los dos criterios dan valores distintos.

### Capítulo 8 — Métodos de medición de humedad: gravimetría de referencia, sensores resistivos, capacitivos y TDR

**8.3.4 Erratas e inconsistencias de las fuentes** (`cap-08.md`, línea 462)

1. **IAEA, p. 2.** El ejemplo dice que con $D_s$ = 1,6 Mg/m³ y $U$ = 0,14 la humedad volumétrica es 0,23 m³/m³. El producto da **0,224**, que se redondea a 0,22.
2. **IAEA, Tabla 1.2 (fila TDR, p. 9).** Escribe "bulk permittivity (BEC)". En el resto de la guía, BEC es la conductividad eléctrica aparente (*bulk electrical conductivity*), no la permitividad.
3. **IAEA, pp. 59–60.** La frase que define $\varepsilon_w$ y la medición de la temperatura del agua aparece duplicada.
4. **IAEA, portada interior.** Dice "IAEA, VIENNA, 2005", mientras el copyright y la impresión son de 2008 ("Printed by the IAEA in Austria February 2008"). Este libro cita 2008.
5. **F5, lista de acrónimos y p. 125.** Expande TDR como "time domain refractometer" o "refractometry" y FDR como "frequency domain refractometer". Los términos correctos son *reflectometry* y *reflectometer*, como en IAEA y F2.
6. **DFR, bandas de calibración.** El texto da los límites 430 y 350, pero el código calcula `intervals = (520 − 260)/3 = 86` en aritmética entera, lo que da 434 y 346. Además:
   - usa desigualdades estrictas, de modo que las lecturas 260, 346, 434 y 520 no se clasifican;
   - llama "Humidity: 0%RH" y "100%RH" a los extremos, cuando %RH designa la humedad relativa del aire, no la humedad del suelo.
7. **DFR, tensión de salida.** La wiki indica "0 ~ 3.0VDC" y la página de producto "1.2 ~ 2.5V". Debe medirse en la unidad que se use.
8. **KUL, p. 331.**
   - Da 99 mm × 16 mm para el SEN0193, frente a 98 mm × 23 mm de DFR.
   - Describe la salida como una frecuencia de 260 Hz (húmedo) a 680 Hz (seco), lo que no concuerda con la salida analógica de DFR ni con la excitación de 870 kHz de NAN. Las cifras en Hz de KUL deben interpretarse como su variable de lectura, no como la frecuencia del oscilador. [VERIFICAR EN FUENTE: naturaleza de la variable "Hz" registrada por Kulmány *et al.* (2022)]

### Capítulo 9 — Permitividad dieléctrica y principio capacitivo: por qué la curva de fábrica falla según el suelo y el sustrato

**9.3.4 Erratas e inconsistencias de las fuentes** (`cap-09.md`, línea 649)

1. **SOL, Ec. 13 (p. 22).** Imprime el numerador como $\varepsilon_b^{\beta} + \phi(\varepsilon_s^{\beta} - \varepsilon_a^{\beta}) - \varepsilon_a^{\beta}$.
   - Al despejar la Ec. 12 del mismo manual, el término de sólidos se resta.
   - La Ec. 14 del propio SOL (p. 23) y la Ec. 2 de AN2 (p. 2) llevan el signo correcto (−), y solo con él se reproduce la Ec. 14 (0,3125).
   - La Ec. 9.4 usa el signo −.
2. **MAN, Ec. 9 (lana de roca, p. 16).** Imprime +1,68 × 10⁻³ $\varepsilon_a^2$.
   - Con ese signo, $\varepsilon_a$ = 20 daría $\theta$ = 2,01 m³/m³, lo cual es imposible.
   - V6 (p. 12) y AN1 (Ec. 16) dan el coeficiente negativo.
3. **AN2, Tabla 3 (p. 8).** Lista 11 combinaciones de suelo y conductividad, pero el texto habla de "11 of the 12 calibration curves". La leyenda de la Fig. 1 (p. 7) enumera 12: falta en la tabla la arena a 0,16 dS/m.
4. **AN2, p. 4.** Afirma que "the resistance of the resistor is proportional to the bulk electrical conductivity". La resistencia es *inversamente* proporcional a la conductividad. El razonamiento posterior (más sales, más interferencia) sigue siendo válido.
5. **ZHU, Tabla 1.**
   - Las resoluciones aparecen en m³/m³ con valores de 0,08 (5TE, 10HS), 0,1 (TDR300), más de 0,1 (CS616) y 1,0 (CS620).
   - MAN (p. 8) da 0,0008 m³/m³ para el 5TE, y una resolución de 1,0 m³/m³ es imposible.
   - Las cifras parecen expresadas en % de humedad volumétrica con la unidad equivocada.
6. **ZHU, Tabla 5.** La fila del CS620 está rotulada "Loamy sand", pero el texto describe su desempeño "poor in both experiments in silt loam soil" y no presenta resultados en arenoso franco. Se trata como franco limoso y no se usa en la Tabla 9.3.
7. **F2, p. 76.** Cada balde recibió 7024 g de suelo secado al aire en 4,66 L útiles "to maintain soil density (1.43 g cm-3)". Pero 7024/4660 = 1,507 g/cm³.
   - La cifra es coherente si el suelo secado al aire tenía un 5,4 % de humedad gravimétrica. F2 no lo dice.
   - [VERIFICAR EN FUENTE: humedad gravimétrica del suelo secado al aire usado para llenar los baldes en Jiménez *et al.* (2020)]
8. **MAN, p. 13.** Dice que $\varepsilon_p$ "can be calculated from soil moisture", pero la Ec. 3 usa la temperatura del suelo. Es una errata de redacción.

### Capítulo 10 — Protocolo de calibración multipunto: empaque por densidad aparente, selección de modelos y validación cruzada

**10.3.4 Erratas e inconsistencias de las fuentes** (`cap-10.md`, línea 604)

1. **KUL, Ec. 6 (p. 334).** Imprime el modelo exponencial como $\text{GWC} = e^{a + b \cdot \text{freq}}$.
   - Con los coeficientes de la Tabla 4 (franco arcilloso: $a$ = 137,48, $b$ = −0,0056), esa forma da $e^{135}$.
   - La forma $a\,e^{b \cdot \text{freq}}$ da de 8,4 a 25,6 % de humedad gravimétrica entre 300 y 500 Hz, en línea con sus modelos lineal y cúbico.
   - Se concluye que la forma usada fue $a\,e^{bx}$.
2. **GEN, Ec. 1 (p. 4).** Define el MBE como $\frac{1}{n}\sum(\text{Actual}_i - \text{Obtained}_i)$, pero dice que los valores positivos indican sobreestimación. Con esa definición, un MBE positivo sería subestimación. La Ec. 10.11 usa $P - O$, coherente con la interpretación de GEN.
3. **GEN, Tabla 3 (p. 7).** Expresa los $R^2$ de la calibración del fabricante como "0.51 ± 0.05%"; el % sobra. El título de sección "SEN0198 precision validation" (p. 4) es una errata de SEN0193.
4. **KUL, Tabla 5 (p. 335).** Los coeficientes $b$ de las exponenciales están redondeados a −0,01, así que esas ecuaciones no son reproducibles con la precisión publicada. Además, KUL calibra la humedad *gravimétrica* (GWC, %), no la volumétrica, y su variable "freq" en Hz sigue pendiente de aclarar: [VERIFICAR EN FUENTE: naturaleza de la variable "Hz" registrada por Kulmány *et al.* (2022)] (heredada del capítulo 8).
5. **F2, p. 76.**
   - Dice que se hizo un "linear regression analysis" entre $Y$ y $X$, pero las calibraciones publicadas son exponenciales (Ecs. 5 y 6).
   - Los $R^2$ del texto (0,985 y 0,991) difieren levemente de los de las figuras (0,9852 y 0,992).

### Capítulo 11 — Incertidumbre del sensor: dispersión entre unidades, temperatura, salinidad y recalibración

**11.3.5 Erratas y discrepancias detectadas en las fuentes** (`cap-11.md`, línea 789)

1. **ABD, resumen (p. 1) frente a la Tabla 2 (p. 13).** El resumen da CV de 6,5–10,3 % en humedades bajas y de 10–16 % "above 30%". La Tabla 2, que el módulo reproduce exactamente, da 6,75–9,76 % entre 5 y 20 % y 9,31–16,00 % entre 30 y 40 %. Ni 6,5 ni 10,3 aparecen en la tabla, y el nivel de 30 % incluye un valor menor que 10.
2. **ABD, base del ajuste (p. 8 frente a la Fig. 7, p. 11).** El texto dice que la recta se ajustó a "the 180 readings". Los coeficientes publicados ($a$ = −0,025, $b$ = 66,967) se reproducen exactamente con las 60 medias por sonda. Con las 180 lecturas, $b$ = 66,557. La diferencia es pequeña, pero quien reproduzca el trabajo debe saberla.
3. **ABD, RMSE (p. 11).** Con los coeficientes publicados, el RMSE de la réplica 3 es 4,99 %, fuera del intervalo de 4,5–4,9 % que se declara.
4. **ABD, densidad de las muestras (p. 7).** Se declara una densidad aparente media de 1,1 g/cm³, pero se prepararon muestras de 165 g en recipientes de 282 cm³, es decir, 0,585 g/cm³ si el recipiente estaba lleno. El texto no aclara el volumen ocupado. `[VERIFICAR EN FUENTE: densidad aparente efectiva de las muestras de ABD]`. Este capítulo convierte a m³/m³ con 1,1 g/cm³, la cifra de los autores. Con 0,585 g/cm³, las dispersiones en m³/m³ serían casi la mitad.
5. **PER, Tabla 4 (p. 267).** En la fila de agua a 3,3 V, $CM_b$/$(SC_r/gl_r)$ = 2,1176/(0,0020/114) = 120 703, no 158 302. Para obtener el F publicado, $SC_r$ debería ser cerca de 0,0015. Además, todos los cuadrados medios residuales se imprimen como "0.00000", lo que oculta su valor. El CV de la tabla es el de todas las lecturas (sondas mezcladas), no un CV de repetibilidad: el módulo lo reproduce así.
6. **ZHU, resumen.** Afirma que el cambio medio de $\theta$ por cada 1 °C fue 0,21 m³/m³ en el franco limoso y −0,052 en la arena franca. Un cambio de 0,21 m³/m³ por grado recorrería casi todo el rango de humedad con 2 °C, lo cual es imposible. Probablemente se trata de puntos porcentuales (0,0021 m³/m³ por °C), que caería dentro del rango de la tabla de $k_T$. Queda marcado `[VERIFICAR EN FUENTE]` en la sección 11.2.5.

### Capítulo 12 — Balance gravimétrico directo en contenedores

**12.3.6 Erratas y discrepancias detectadas en las fuentes** (`cap-12.md`, línea 591)

1. **F4, orden de la resta (p. 2).** El texto indica "subtract the weight of the recently irrigated container from the new weight". Restar la pesada de 1 h de la de 24 h da un número **negativo**. El consumo es $m_{1h} - m_{24}$ (Ec. 12.2). La instrucción del marchitamiento ("subtract the weight of the container after 1 hour of drainage ... by the weight ... once a plant has wilted") tiene la misma ambigüedad. El cálculo correcto es $m_{1h} - m_{\text{march}}$.
2. **F4, onzas (p. 2).** "Each fluid ounce of water equals 1 ounce by weight" no es exacto: una onza fluida estadounidense de agua pesa 29,57 g, es decir, 1,043 onzas de masa (28,35 g). Usar la equivalencia de F4 subestima el volumen un 4,3 %. En unidades del SI el problema desaparece: 1 g = 1 mL.
3. **LF, ajuste de tiempo (p. 7).** "TA = –31.5 rounding down to 31 min": lo que se hace es truncar hacia cero, porque redondear hacia abajo daría −32. El efecto es de 1 minuto, pero conviene una regla explícita. **Criterio editorial:** redondear la corrección hacia el lado de menos riego solo si la LF medida supera a la objetivo.
4. **WAR09, propiedades del sustrato (*Materials and methods*).** Se reportan AS = 38 %, CC = 43 % y TP = 82 %, pero $CC + AS$ = 81 %. La diferencia de 1 punto probablemente se debe al redondeo. Este capítulo usa CC = 43 %.
5. **MY15, CF máximo.** La premisa textual de capturar el 80 % del agua que cae fuera del contenedor, leída como Ec. 12.10, queda por debajo de dos CF medidos que el propio artículo reporta. No es posible verificar la forma publicada (sección 12.2.6).

Las discrepancias de ALT18 ("21.4%" frente a 20,9 puntos de CC y la errata tipográfica "31.8.0") ya se documentaron en el capítulo 7.

### Capítulo 13 — Uniformidad de aplicación en microrriego

**13.3.5 Erratas y discrepancias detectadas en las fuentes** (`cap-13.md`, línea 675)

1. **MK78 y NEH 652, media de una planta.** La planta del lateral final en la posición final tiene caudales de 2,39 y 2,07 gph, cuya media es **2,23**, pero ambas fuentes imprimen 2,18. Con el valor correcto, el cuarto inferior suma 9,12 gph (2,28), el valor ajustado es 2,31 y la EU sigue siendo del 87 %. El error no cambia la conclusión, pero muestra por qué conviene recalcular.
2. **MK78 y NEH 652, volumen de un emisor.** Para el lateral a 1/3, posición a 1/3, emisor A, se lee "295 mL" con "3,10 gph", pero 295/63 = 4,68 gph. El caudal en gph coincide con 195 mL, que es el valor probable. En el lateral a 2/3, posición final, MK78 (OCR) muestra "266" donde NEH 652 da 166 mL; este último coincide con 2,62 gph.
3. **NEH 652, MLIP del colector G.** NEH 652 da 48 psi y MK78 45 psi. Con 48, la media sería 46,5 psi y no los 46,1 que ambas fuentes usan, así que el valor correcto es el de MK78.
4. **NEH 652, ERF con exponente (p. 9–171).** Imprime "ERF = 0.14". El valor correcto es $(42/46{,}1)^{0{,}5}$ = 0,95, como afirma el propio texto ("essentially equal results").
5. **NEH 652, $D_{aw}$ (p. 9–169).** Define $D_{aw}$ como lámina sobre el área mojada, pero la calcula con el área total de 22 × 22 ft² y obtiene 0,21 pulgadas. MK78 (p. 136) calcula $D_{aw}$ con 140 ft² mojados (0,73 pulgadas) y llama $D_a$ al valor de 0,21.
6. **DCF.** El formulario da 1,015 (aproximado) y 1,012 (con exponente). NEH 652 aplica 1,012; en MK78 el OCR muestra 1,013. La diferencia no afecta a la EU.
7. **F6, Ejemplo 2.** $E_a$ = 0,95 × 0,90 = 0,855 se redondea a 0,86, y la lámina bruta pasa de 7,06 a 7,02 mm/día (0,6 %).
8. **AE094, nombres de clase.** La Tabla 1 llama "Good" al intervalo 80–90 %, pero el texto (p. 4) califica el 88 % de "Very Good", igual que AE193. Este capítulo usa las clases de la Tabla 1.

### Capítulo 14 — Umbrales de riego basados en humedad medida

**14.3.6 Erratas y discrepancias detectadas en las fuentes** (`cap-14.md`, línea 537)

1. **NEH 652 (p. 9–14).** Dice que "near 0 centibars is considered field capacity". Una succión cercana a 0 corresponde a saturación: en el franco del libro, $\theta$(0) = 0,455 frente a $\theta_{FC}$ = 0,2505 a 33 kPa (capítulo 6). La propia NEH 652 (p. 9–4, PDF 245) asume la capacidad de campo a 1/10 bar en arenas y a 1/3 bar en suelos medios y finos. Se interpreta como una simplificación para arenas, donde 10 kPa ya es una lectura baja del tensiómetro.
2. **AE437 (p. 3).** Afirma que, tras 24 h, la lectura "should be close to field capacity". Es razonable en las arenas de Florida, pero no en suelos de drenaje lento, donde la lectura a 24 h queda por encima de $\theta_{FC}$ y la consigna resultante es demasiado húmeda (criterio editorial; ver la sección 14.2.3).
3. **BAY13, ahorros relativos.** Con los totales de riego del resumen, pasar de 0,45 a 0,35 ahorra el 43,3 % (invernadero), el 62,5 % (Tifton) y el 34,8 % (Watkinsville). El texto publica 45, 66 y 33 %. Las diferencias pueden venir de medias por parcela que no se publican en el texto disponible; no se pueden resolver sin las tablas.
4. **AE354 frente a la extrapolación.** Los 10–15 kPa son correctos para arena fina. El error está en trasladarlos a otros suelos sin la curva de retención, no en la fuente.

### Capítulo 15 — Requisitos metrológicos mínimos antes de automatizar válvulas

**15.3.7 Erratas y discrepancias detectadas en las fuentes** (`cap-15.md`, línea 578)

1. **NID7 (p. 45).** Atribuye a la GUM y al VIM una clasificación «Type A (systematic) and Type B (random)». La GUM (3.3.4) dice lo contrario: la clasificación «is not meant to indicate that there is any difference in the nature of the components». Los tipos A y B describen el método de evaluación (estadístico o no), no el carácter sistemático o aleatorio. El propio texto aclara después que usa otra clasificación (tipos I y II), que es la que adopta este capítulo.
2. **SWAT, Tablas 4 y 5.** La Tabla 4 da RZWD = 18,0 in para las zonas 3 y 4, mientras que la Tabla 5 usa profundidades de 20,0 y 28,0 in. Las RZWWS publicadas (0,90 y 2,00 in) solo cuadran con la Tabla 5: con 18,0 in saldrían 0,810 y 1,287 in.
3. **SWAT, Apéndice 13.2.** La ecuación del balance usa $I_a$ y $R_b$, que no figuran en la lista de símbolos (13.1), donde aparecen $I$, $I_n$, $R$ y $R_n$. Además, define $R_N = 0{,}8\,R$ y luego escribe $0{,}8\,R_b$ dentro del balance. Se interpreta $0{,}8\,R_b$ como $R_n$.
4. **SJR (p. 25) y AE437.** La consigna del 75 % de la lectura a 24 h y la hipótesis de que esa lectura es la capacidad de campo tienen las limitaciones discutidas en el capítulo 14 (sección 14.2.3; errata 2 de la sección 14.3.6).

## A.3 Comprobación de delimitadores LaTeX

| Archivo | Delimitadores `$$` | Balanceados | Líneas con `$` impar |
|---|---|---|---|
| `cap-01.md` | 32 | sí | — |
| `cap-02.md` | 50 | sí | — |
| `cap-03.md` | 36 | sí | — |
| `cap-04.md` | 46 | sí | — |
| `cap-05.md` | 26 | sí | — |
| `cap-06.md` | 22 | sí | — |
| `cap-07.md` | 18 | sí | — |
| `cap-08.md` | 26 | sí | — |
| `cap-09.md` | 20 | sí | — |
| `cap-10.md` | 36 | sí | — |
| `cap-11.md` | 36 | sí | — |
| `cap-12.md` | 28 | sí | — |
| `cap-13.md` | 26 | sí | — |
| `cap-14.md` | 16 | sí | — |
| `cap-15.md` | 20 | sí | — |
