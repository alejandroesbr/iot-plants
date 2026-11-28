# Capítulo 10 — Protocolo de calibración multipunto: empaque por densidad aparente, selección de modelos y validación cruzada

**Módulo 3 — Principios de medición de humedad y calibración de sensores**

**Prerrequisitos:**

- **Capítulo 5:** relación $\theta = U D_s/\rho_w$, densidad aparente $D_s$, secado a 105 °C y propagación de incertidumbre.
- **Capítulo 8:** la gravimetría como referencia y la forma lineal de Topp, $\theta = 0{,}115\sqrt{\varepsilon_a} - 0{,}176$ (Ec. 8.13).
- **Capítulo 9:**
  - el modelo de mezcla (Ecs. 9.3 a 9.5);
  - por qué falla la curva de fábrica;
  - las Ecs. 9.8 y 9.9, que son las calibraciones de F2.
- **Capítulos 4 y 6:** franco del tomate, con $\theta_{FC}$ = 0,2505, umbral 0,1953 m³/m³, RAW = 33,1 mm y $Z_r$ = 0,60 m.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **F2** | Jiménez *et al.* (2020), DYNA 87(213):75–79. | `fuentes/DYNA_Ultisol_Capacitive.pdf`. Pp. 76–78 (protocolo, Ecs. 1–4, Tabla 1 de clases de $c$, Tabla 2). |
| **AN13393** | Cobos, D. R. y Chambers, C. *Calibrating ECH2O Soil Moisture Sensors*. Decagon, Application Note 13393-04, revisada el 17-nov-2010 (retirada del catálogo). | `fuentes/METER_AN13393_Calibrating_ECH2O_2010.pdf`. Pp. 1, 3–5. |
| **MA** | METER Group. *Method A: Soil-specific calibrations for METER soil moisture sensors*. Artículo web, sin fecha. | `fuentes/METER_MethodA_SoilSpecificCalibration.pdf`. Pp. 2, 6–7 y 10 (secciones 1.4, 4.2–4.9 y 5). |
| **MB** | METER Group. *Method B: Soil-specific calibrations for METER soil moisture sensors*. Artículo web, sin fecha. | `fuentes/METER_MethodB_SoilSpecificCalibration.pdf`. Secciones 1.4–1.5. |
| **NIDIS** | Cosh, M., Rivera, L., Ayres, E., Sehgal, V., Becker, E., Caldwell, T. y Gaur, N. (2024). Chapter 6: Producing representative soil moisture data. En *Soil Moisture Data Quality Guidance*. NOAA/NIDIS. | `fuentes/NIDIS_SoilMoistureDataQuality_Ch6_2024.pdf`. Pp. 31 y 36–37 (página impresa = PDF + 29). |
| **GEN** | Genovez, J. G. F. *et al.* (2025). Enhancing the accuracy of the low-cost capacitive soil moisture sensor SEN0193 for Internet of Things applications. *Braz. Arch. Biol. Technol.*, 68, e25240380. https://doi.org/10.1590/1678-4324-2025240380 (CC BY). | `fuentes/Genovez_2025_BABT_SEN0193_Calibration.pdf`. Pp. 2–4 y 6–10. |
| **KUL** | Kulmány *et al.* (2022), *J. Hydrol. Hydromech.* 70(3):330–340. | `fuentes/Kulmany_2022_JHH_SEN0193_Calibration.pdf`. Pp. 332–335. |
| **ADLA** | Adla *et al.* (2020), *Sensors* 20(2):363. | `fuentes/Adla_2020_Sensors_LowCost_Capacitive_Resistive.pdf`. Pp. 6–7, 9 y 11. |
| **AN1**, **AN2**, **MAN** | Como en el capítulo 9. | Como en el capítulo 9. |

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **Sakaki *et al.* (2008)**, *Water Resour. Res.* 44, y **Sakaki *et al.* (2011)**, *Vadose Zone J.* 10. Proponen el "modelo α de dos puntos", que solo necesita las lecturas en seco, en saturación y la porosidad. Ambos son de pago (AGU y Wiley), así que no se usan sus ecuaciones ni sus valores de α. Solo se menciona su existencia, según el resumen público.
- **Caldwell *et al.* (2018)** y **Rowlandson *et al.* (2018)**, citados por NIDIS (p. 36) para el método de mezcla por lotes y la sensibilidad al rango calibrado: no se buscaron copias abiertas en esta sesión.
- **Copia de AN13393 alojada por Onset:** apareció en la búsqueda con una tolerancia de densidad del 25 % en lugar del 20 %, pero no se descargó. Se usa la versión de METER (20 %).
- **Validación cruzada:** ninguna fuente de `fuentes/` la prescribe para sensores de humedad. Se aplica como procedimiento estadístico estándar, marcado como criterio editorial.

**Método de verificación.** Los módulos Python de las secciones 10.3.3 y 10.5 hacen lo siguiente:

- recalculan el empaque de F2 y los valores de $r = c/d$ de su Tabla 2;
- clasifican los valores de $c$ con la Tabla 1 de F2;
- comprueban la forma de la ecuación exponencial de KUL contra sus propios coeficientes;
- ajustan seis modelos con validación cruzada dejando uno fuera, sobre dos conjuntos de datos hipotéticos explícitos;
- comparan los coeficientes ajustados con los teóricos del modelo de mezcla.

---

## 10.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Dimensionar un recipiente de calibración y calcular la masa de suelo secado al aire que reproduce la densidad aparente de campo (Ecs. 10.1 y 10.2). La densidad del recipiente deberá quedar dentro de ±0,2 g/cm³ de la de campo (NIDIS, p. 37).
2. Planificar de 6 a 8 niveles de humedad, desde el suelo secado al aire hasta cerca de la saturación, y calcular el agua de cada paso (Ec. 10.3).
3. Calcular la humedad de referencia de cada punto por pesaje del recipiente completo (Ec. 10.4, método A de METER).
4. Ajustar los modelos lineal, de raíz, polinómicos de grado 2 y 3, potencial y exponencial. Los evaluará con MBE, MAE, RMSE, $R^2$, $d$ y $c$ (Ecs. 10.11 a 10.16).
5. Elegir el modelo con el RMSE de validación cruzada (Ec. 10.17), y no con $R^2$ ni con $c$. Justificará por qué un polinomio de grado 3 puede ajustar mejor y predecir peor.
6. Cuantificar el error del método rápido de dos puntos frente al multipunto, y traducirlo a milímetros de agotamiento en el umbral de riego.

### Alcance

**Este capítulo cubre:** el diseño y el ajuste de una calibración de laboratorio con suelo reempacado, para una sola unidad de sensor y una temperatura.

**Quedan para el capítulo 11:**

- la dispersión entre unidades del mismo modelo;
- la corrección por temperatura y conductividad eléctrica;
- los criterios de recalibración.

**Quedan para el Módulo 4:** los sustratos en contenedor. Aquí se mencionan solo como caso de secado a baja temperatura.

**Sobre el número de puntos.** Las fuentes recomiendan **4 a 6 puntos**:

- METER (AN13393, p. 4; MA, p. 7) dice que el procedimiento "generally yields 4 to 6 calibration points";
- NIDIS (p. 36) pide "at least a 4-6 point calibration".

El rango de **6 a 8 puntos** del índice maestro es un criterio editorial más exigente, y se justifica en la sección 10.2.5. Consiste en añadir puntos intermedios en el rango de decisión (entre $\theta_{FC}$ y el umbral) y conservar grados de libertad para la validación cruzada.

---

## 10.2 Fundamento físico y matemático

### 10.2.1 Qué es calibrar y en qué dirección se ajusta

Calibrar es ajustar $\hat{\theta} = f(x)$, donde:

- $x$ es la lectura del sensor: $\varepsilon_a$, mV, cuentas o la humedad de fábrica $\theta_{\text{fab}}$;
- $\theta_{\text{ref}}$ es la humedad de referencia gravimétrica.

NIDIS (p. 37, punto 4) lo exige así: la ecuación "must be developed between volumetric soil moisture (measured using gravimetric soil moisture and bulk density of the soil sample) and the response variable of the sensor".

**La dirección importa.** Se ajusta $\theta$ en función de $x$, porque en campo se conoce $x$ y se quiere $\theta$. F2 (p. 76) hace lo mismo: relaciona la humedad medida $Y$ con la estimada por el sensor $X$, y sus Ecs. 5 y 6 dan $\theta$ en función de $\theta_{\text{fab}}$. Ajustar $x = g(\theta)$ e invertir después no da la misma curva, porque los mínimos cuadrados minimizan el error en la variable dependiente (criterio editorial).

**Dos familias de procedimientos:**

1. **Lotes con suelo reempacado.** Es el método de METER (AN13393, MA, MB) y el que NIDIS (p. 36) recomienda. Se añade agua en pasos discretos, se mezcla, se reempaca a la misma densidad y se mide.
2. **Secado continuo.** Es el de F2 y KUL. El recipiente se satura, se deja secar y se mide a intervalos:
   - F2: 51 días, a diario, partiendo de capacidad de campo tras saturar por capilaridad (p. 76);
   - KUL: 13 tiempos de medida (p. 332).

   No exige reempacar, pero los puntos no se controlan. Tampoco cubre la franja entre saturación y capacidad de campo, porque F2 empieza a medir después del drenaje.

### 10.2.2 Empaque por densidad aparente

La densidad aparente del recipiente debe igualar la de campo. Si no, el modelo de mezcla (Ec. 9.4) predice un sesgo. Las fuentes dan estas tolerancias:

| Fuente | Tolerancia |
|---|---|
| NIDIS (p. 37) | "within +/- 0.2 g/cm³ of the field-based bulk density"; en suelos expansivos, calibrar a varias densidades |
| AN13393 (p. 5); MA (p. 10) | Repetir la calibración si la densidad difiere "by more than about 20%" |

**Masa de suelo seco.** Para un volumen de recipiente $V_c$:

$$
m_s = D_s\,V_c \tag{10.1}
$$

donde:

- $m_s$ es la masa de suelo seco en estufa (g);
- $D_s$ es la densidad aparente objetivo (g/cm³);
- $V_c$ es el volumen que ocupará el suelo en el recipiente (cm³).

**Corrección por humedad de secado al aire.** El suelo se empaca secado al aire, no secado en estufa (MA, sección 3), así que conserva una humedad residual $U_{ad}$. Esa humedad se mide en una submuestra (MA, sección 4.2):

$$
m_{ad} = m_s\,(1 + U_{ad}) \tag{10.2}
$$

donde:

- $m_{ad}$ es la masa de suelo secado al aire que debe pesarse (g);
- $U_{ad}$ es su humedad gravimétrica (g/g).

**Ejemplo de F2.** Para $D_s$ = 1,43 g/cm³ en 4,66 L, la Ec. 10.1 da $m_s$ = 6663,8 g. F2 pesó 7024 g de suelo secado al aire (p. 76), lo que según la Ec. 10.2 implica $U_{ad}$ = 0,054 g/g. F2 no informa ese valor. Es la errata 7 del capítulo 9, que sigue pendiente de verificar, y muestra por qué la Ec. 10.2 debe documentarse.

**Agua por paso.** Para subir la humedad en $\Delta\theta$:

$$
m_{w} = \Delta\theta\,V_c\,\rho_w \tag{10.3}
$$

donde:

- $m_w$ es la masa de agua que se añade (g);
- $\Delta\theta$ es el incremento de humedad buscado (m³/m³);
- $\rho_w$ = 1 g/cm³.

La regla de METER, "about 1 mL of water for every 10 mL of soil volume" para subir la humedad en cerca de un 10 % (MA, p. 6; AN13393, p. 4), es la Ec. 10.3 con $\Delta\theta$ = 0,10. En 3534 cm³ equivale a 353 g.

**Humedad de referencia por pesaje del recipiente (método A).** METER propone dos métodos:

- **Método A:** pesar el recipiente completo. Es el "recommended for higher accuracy" (MA, p. 1).
- **Método B:** submuestrear con un cilindro volumétrico. Usa de 10 a 14 recipientes de secado (MB, sección 1.5).

Con el método A, conocidas la tara y $m_s$:

$$
\theta_k = \frac{m_{\text{tot},k} - m_{\text{tara}} - m_s}{\rho_w\,V_c} \tag{10.4}
$$

donde:

- $\theta_k$ es la humedad de referencia del punto $k$ (m³/m³);
- $m_{\text{tot},k}$ es la masa del recipiente con suelo y agua (g);
- $m_{\text{tara}}$ es la masa del recipiente vacío (g).

La Ec. 10.4 incluye de forma automática el agua perdida por evaporación entre pasos, porque se basa en la masa *medida* y no en la añadida. Es la ventaja del método A.

**Requisitos de MA y AN13393:**

- **Báscula:** capacidad de 10 kg y resolución de 0,1 g o mejor (MA, p. 2, sección 1.4). Para las submuestras, 0,01 g (MA, sección 1.7).
- **Recipiente:** suficientemente grande para el volumen de influencia completo del sensor, incluida su electrónica (MA, sección 1.2.1). AN13393 (p. 3) concreta un radio de suelo continuo de al menos 5 cm desde la cara sensora (10 cm para el 10HS).
- **Reinserción:** repetir la inserción y la lectura "once or twice" para comprobar que la calidad de inserción es repetible (MA, p. 6).
- **Tiempo:** hasta 1 h por punto (MA, p. 7).
- **Secado:** a 105 °C durante 24 h. En suelos con mucha materia orgánica, de 60 a 70 °C durante al menos 48 h, para no perder compuestos orgánicos volátiles (AN13393, p. 4).

**Propagación de la incertidumbre (criterio editorial; capítulo 5).** Con la resolución de 0,1 g y $V_c$ = 3534 cm³, la contribución de la báscula a $\theta_k$ es de unos 0,00003 m³/m³, despreciable.

Domina la incertidumbre de $V_c$: medir mal 2 mm de altura en 20 cm (1 %) da un error relativo de 1 % en $\theta$ y, además, cambia la densidad aparente del empaque.

### 10.2.3 Modelos de calibración

Se ajustan seis familias. En todas, $x$ es la lectura del sensor y $a$, $b$ y $a_j$ son coeficientes ajustados.

**Lineal:**

$$
\hat{\theta} = a\,x + b \tag{10.5}
$$

Es el modelo de METER para el EC-5 en suelo mineral (AN1, Ec. 2) y la base del piecewise lineal de ADLA (Ec. 1, p. 11).

**Raíz:**

$$
\hat{\theta} = a\sqrt{x} + b \tag{10.6}
$$

Cuando $x = \varepsilon_a$, este modelo es la Ec. 9.4 con $\beta$ = 0,5. Despejando se obtiene:

- $a = 1/(\sqrt{\varepsilon_w} - 1)$;
- $b = -[1 + v_s(\sqrt{\varepsilon_s} - 1)]/(\sqrt{\varepsilon_w} - 1)$.

Es, por tanto, el único modelo de la lista con justificación física (derivación propia), y coincide con la forma lineal de Topp (Ec. 8.13).

**Polinómico de grado $g$:**

$$
\hat{\theta} = \sum_{j=0}^{g} a_j\,x^j \tag{10.7}
$$

- KUL usa el cúbico (Ec. 5, p. 334);
- Topp es un cúbico en $\varepsilon_a$;
- las ecuaciones de sustrato de METER son cuadráticas y cúbicas (capítulo 9).

**Potencial:**

$$
\hat{\theta} = a\,x^{b} \tag{10.8}
$$

**Exponencial:**

$$
\hat{\theta} = a\,e^{b\,x} \tag{10.9}
$$

Es la forma de F2 (Ecs. 5 y 6, pp. 77–78). KUL (Ec. 6, p. 334) imprime $e^{a+bx}$, que es otra parametrización, pero sus coeficientes solo son coherentes con $a\,e^{bx}$ (errata 1, sección 10.3.4).

**Dos puntos:**

$$
\hat{\theta} = \theta_{\text{seco}} + \left(\theta_{\text{sat}} - \theta_{\text{seco}}\right)\frac{x - x_{\text{seco}}}{x_{\text{sat}} - x_{\text{seco}}} \tag{10.10}
$$

donde $x_{\text{seco}}$ y $x_{\text{sat}}$ son las lecturas en el medio seco y saturado, y $\theta_{\text{seco}}$ y $\theta_{\text{sat}}$ sus humedades. Hay dos variantes:

- **Del fabricante del SEN0193:** usa el aire (0 %) y el agua (100 %) como extremos, sin el suelo (GEN, p. 3; capítulo 8).
- **Específica del suelo:** usa el suelo seco y el saturado (GEN, p. 3).

**Ajuste.** Todos los modelos se ajustan por mínimos cuadrados sobre $\theta$. Linealizar la exponencial o la potencial tomando logaritmos minimiza el error relativo, no el absoluto, y da otros coeficientes. El módulo usa la linealización solo como valor inicial (criterio editorial).

### 10.2.4 Métricas de desempeño

Sean $P_i = \hat{\theta}_i$ los valores estimados y $O_i = \theta_{\text{ref},i}$ los observados, con $i = 1, \ldots, N$, $\bar{O}$ la media de los observados y $\bar{P}$ la de los estimados.

**Sesgo medio:**

$$
\text{MBE} = \frac{1}{N}\sum_{i=1}^{N}\left(P_i - O_i\right) \tag{10.11}
$$

Un valor positivo indica sobreestimación. GEN (Ec. 1, p. 4) escribe la diferencia al revés, pero interpreta el signo como aquí (errata 2).

**Error absoluto medio** (ADLA, Tabla 3, p. 9):

$$
\text{MAE} = \frac{1}{N}\sum_{i=1}^{N}\left|P_i - O_i\right| \tag{10.12}
$$

**Raíz del error cuadrático medio** (F2, Ec. 2, p. 76; ADLA, p. 9):

$$
\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\left(P_i - O_i\right)^2} \tag{10.13}
$$

**Coeficiente de determinación** (GEN, Ec. 2, p. 4):

$$
R^2 = 1 - \frac{\sum_{i}\left(O_i - P_i\right)^2}{\sum_{i}\left(O_i - \bar{O}\right)^2} \tag{10.14}
$$

**Índice de concordancia de Willmott** (F2, Ec. 3, p. 76):

$$
d = 1 - \frac{\sum_{i}\left(P_i - O_i\right)^2}{\sum_{i}\left(\left|P_i - \bar{O}\right| + \left|O_i - \bar{O}\right|\right)^2} \tag{10.15}
$$

**Índice de desempeño** (F2, Ec. 4 y Tabla 1, p. 77):

$$
c = r\,d \tag{10.16}
$$

donde $r$ es el coeficiente de correlación de Pearson entre $P$ y $O$. Las clases de F2 (Tabla 1, p. 77) son:

| $c$ | Clase |
|---|---|
| > 0,85 | Excelente |
| 0,76 a 0,85 | Muy bueno |
| 0,66 a 0,75 | Bueno |
| 0,61 a 0,65 | Moderado |
| 0,51 a 0,60 | Tolerable |
| 0,41 a 0,50 | Malo |
| ≤ 0,40 | Pésimo |

**Advertencia sobre $R^2$, $d$ y $c$ (criterio editorial, verificado con F2).**

- $r$ no penaliza el sesgo, y $d$ lo penaliza poco.
- En F2 (Tabla 2), el 5TE con curva de fábrica tiene $c$ = 0,785, "Muy bueno", con un RMSE de 0,065 m³/m³, el doble de la especificación genérica de ±0,03 (MAN, p. 8).
- El EC-5 de fábrica alcanza $c$ = 0,910, "Excelente", con un RMSE de 0,045.

Para decidir riegos, las métricas que se leen en m³/m³ (RMSE, MAE y MBE) son las que importan. $c$ y $R^2$ son complementarias.

### 10.2.5 Validación cruzada y número de puntos

El RMSE de ajuste (Ec. 10.13 sobre los mismos datos) **siempre baja** al añadir parámetros: un polinomio de grado $N-1$ pasa por los $N$ puntos con RMSE nulo. Para comparar modelos con distinto número de parámetros $p$ se usa la **validación cruzada dejando uno fuera** (criterio editorial; procedimiento estadístico estándar):

$$
\text{RMSE}_{\text{CV}} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\left(\hat{\theta}_{(-i)}(x_i) - \theta_{\text{ref},i}\right)^2} \tag{10.17}
$$

donde $\hat{\theta}_{(-i)}$ es el modelo ajustado sin el punto $i$ y evaluado en $x_i$. Cuando se omite un extremo, el modelo tiene que extrapolar. Por eso la Ec. 10.17 penaliza a los modelos que se disparan fuera del rango, como los polinomios de grado alto.

**Por qué de 6 a 8 puntos (criterio editorial):**

1. **Grados de libertad.**
   - Con $N$ puntos y $p$ parámetros quedan $N - p$ grados de libertad.
   - Un cúbico ($p$ = 4) con 5 puntos tiene uno solo.
   - Con 3 puntos, una cuadrática ($p$ = 3) **interpola**: su residuo es nulo y no informa del error.

   GEN (p. 10) observó que las calibraciones polinómica y exponencial con 3 a 5 puntos tienen "moisture intervals with small errors, but other intervals can reach up to 17.64% and 16.97%". La lineal, en cambio, no superó el 9,75 %.

   Para la validación cruzada de un cúbico se necesitan al menos 6 puntos ($N - 1 \ge p + 1$).
2. **Rango de decisión.** El paso de METER ($\Delta\theta \approx$ 0,10) da de 4 a 6 puntos entre el suelo seco al aire y la saturación de un suelo mineral, con porosidad cercana a 0,5. Entre $\theta_{FC}$ y el umbral de riego del franco del tomate (0,2505 y 0,1953) cabe a lo sumo un punto. Reducir el paso a la mitad en ese tramo añade 2 o 3 puntos donde se toman las decisiones.
3. **Cobertura del rango.** NIDIS (p. 36) advierte, citando a Rowlandson *et al.* (2018), que las curvas "are very sensitive to the range of moisture values they are calibrated for". Hay que cubrir todo el rango esperado, incluidos el suelo seco al aire y la saturación cercana.

### 10.2.6 Método de dos puntos frente a multipunto

| Fuente | Resultado |
|---|---|
| NIDIS (p. 36) | Recomienda al menos 4 a 6 puntos porque la relación "is often not linear in the way a two-point calibration would assume it to be" |
| GEN (Tabla 3, p. 7; SEN0193, arena lavada, 9 sensores, 8 niveles) | MBE de dos puntos del fabricante: 30,1 % (gruesa), 34,3 % (media) y 41,6 % (fina). Dos puntos específicos del suelo: de 14,0 a 15,5 %. $R^2$ de 0,43–0,51 frente a 0,73–0,76 |
| GEN (Tabla 4, p. 9) | Lineal con 4 o 5 puntos: MBE de 1,22 a 3,68 %, $R^2$ de 0,89 a 0,92. Con 3 puntos: MBE de 5,52 a 7,97 % |
| GEN (p. 10, conclusiones) | Recomienda dos puntos específicos del suelo para una precisión básica, y lineal de 4 o 5 puntos "for enhanced accuracy" |
| Sakaki *et al.* (2008, 2011), según su resumen público | Modelo α de dos puntos para arenas. No se usa porque es de pago |

**Límites de GEN (criterio editorial):**

- **La referencia no es gravimétrica.** Es un EC-5 calibrado por el "field capacity method" (p. 2), y la humedad se expresa como grado de saturación (0 a 100 %), no como $\theta$.
- **Los medios son arenas lavadas** de tres tamaños, en cilindros de 45 mm de diámetro con 100 g de arena (p. 3).
- **Lectura válida:** sus cifras comparan métodos entre sí, pero no son errores absolutos en m³/m³ trasladables a un suelo agrícola.

---

## 10.3 Implementación práctica

### 10.3.1 Protocolo de 6 a 8 puntos (método A adaptado)

**Material:**

- **Recipiente rígido** con tara conocida. Debe dejar al menos 5 cm de suelo continuo alrededor de la cara sensora (AN13393, p. 3).
- **Báscula** de 10 kg con 0,1 g de resolución; **balanza** de 0,01 g para submuestras (MA, sección 1.4 y p. 2).
- **Estufa** a 105 °C, o de 60 a 70 °C en suelos orgánicos (AN13393, p. 4).
- **Tamiz** de 2 a 5 mm (MA, sección 3.2.1).
- **Cilindro volumétrico** para medir la densidad de campo (MA, sección 2.3).

**Pasos:**

1. **Densidad de campo.** Tome de 3 a 5 cilindros sin perturbar a la profundidad del sensor y calcule $D_s$ con su incertidumbre (capítulo 5).
2. **Preparación.** Seque el suelo al aire en capa fina, rompa los terrones y tamícelo (MA, sección 3). Tome una submuestra de 5 a 10 g, pésela, séquela en estufa y obtenga $U_{ad}$ (MA, sección 4.2).
3. **Dimensionado.** Calcule $V_c$ con la geometría del recipiente, $m_s$ con la Ec. 10.1 y $m_{ad}$ con la Ec. 10.2.
4. **Plan de humedades.** Defina de 6 a 8 niveles de $\theta$ desde $\theta_0$ (secado al aire) hasta cerca de la porosidad, con pasos de 0,05 a 0,06 entre $\theta_{FC}$ y el umbral, y de 0,07 a 0,10 fuera de ese tramo. Calcule $m_w$ con la Ec. 10.3.
5. **Empaque.** Agregue $m_{ad}$ por capas, compactando cada una hasta la altura marcada (AN13393, p. 2; MA, sección 4.1.2). En suelos finos, registre la altura de cada nivel, porque el volumen cambia al mojarse (MA, sección 4.3.3).
6. **Pesada.** Pese el recipiente completo ($m_{\text{tot},k}$).
7. **Lectura.** Inserte el sensor en línea recta, sin huecos de aire (MA, sección 4.4.2; capítulo 9). Registre la **salida cruda**, no la de fábrica (MA, sección 4.6.3). Reinsértelo 2 o 3 veces y promedie (MA, p. 6).
8. **Siguiente nivel.** Vacíe el suelo, añada el agua del siguiente nivel, mezcle hasta homogeneizar y reempaque a la *misma altura*, lo que mantiene $D_s$ (AN13393, p. 4; MA, sección 4.8.3). Repita desde el paso 6.
9. **Cálculo.** Obtenga $\theta_k$ con la Ec. 10.4. Ajuste los modelos y elija con $\text{RMSE}_{\text{CV}}$ (sección 10.3.3).
10. **Documentación.** Registre el sensor, la fecha, el operador, $D_s$, la temperatura, la tabla de datos, el modelo elegido y sus métricas. NIDIS (p. 37, punto 7) exige documentar cada calibración, con certificados como los de Oklahoma Mesonet. Además, haga la calibración a una temperatura cercana a la del suelo en campo (punto 5).

### 10.3.2 Cuándo basta el procedimiento de METER y cuándo no

**La premisa de METER.** METER afirma que la salida "is very similar among sensors of the same type", de modo que se puede calibrar con un sensor y aplicar la ecuación a los demás (MA, sección 1.3.1). NIDIS (p. 30) coincide para sensores de la misma marca y modelo.

**Lo que no se puede extrapolar a sondas de bajo costo** (capítulo 8):

- KUL halló que del 58 al 76 % de la variabilidad se debía a diferencias entre sensores (p. 334).
- Sus ajustes por sensor (Tabla 5, p. 335) alcanzan $R^2$ de 0,81 a 0,97, frente a 0,77 a 0,89 en el ajuste conjunto de los tres sensores (Tabla 4).
- GEN, en cambio, no encontró diferencias significativas entre 9 SEN0193 (Tabla 1, p. 5).

El capítulo 11 trata esta discrepancia. Hasta entonces, la regla es **calibrar cada unidad de bajo costo**, o al menos verificar cada unidad en dos puntos frente a la calibración de referencia (criterio editorial).

### 10.3.3 Implementación en Python y validación

El módulo implementa las Ecs. 10.1 a 10.17, los seis modelos y la validación cruzada dejando uno fuera.

**Datos hipotéticos tipo F2.** Se construyeron 8 pares así:

- lecturas de fábrica de 0,11 a 0,25 (el rango de F2, p. 77);
- $\theta_{\text{ref}}$ igual a la Ec. 5 de F2 (Ec. 9.8) más residuos de ±0,002 a ±0,006 fijados a mano.

**No son datos de F2**, que no publica sus pares. Sirven para reproducir su procedimiento.

```python
"""cap10_calibracion.py — Capítulo 10: empaque por densidad aparente,
ajuste de modelos de calibración, métricas y validación cruzada.
Requiere numpy y scipy."""
import numpy as np
from scipy.optimize import curve_fit

RHO_W = 1.0  # g/cm3

# --- Ecs. 10.1 a 10.4: diseño del recipiente de calibración ---
def masa_seca_objetivo(Ds, V_cm3):
    """Ec. 10.1: masa de suelo seco en estufa para alcanzar Ds en V (g)."""
    return Ds * V_cm3

def masa_secada_aire(m_seca, U_ad):
    """Ec. 10.2: masa de suelo secado al aire que contiene m_seca (g)."""
    return m_seca * (1.0 + U_ad)

def agua_para_paso(d_theta, V_cm3):
    """Ec. 10.3: agua (g) que sube theta en d_theta en el volumen V."""
    return d_theta * V_cm3 * RHO_W

def theta_recipiente(m_total, m_tara, m_seca, V_cm3):
    """Ec. 10.4 (método A de METER): theta por pesaje del recipiente."""
    return (m_total - m_tara - m_seca) / (RHO_W * V_cm3)

# --- Ecs. 10.5 a 10.10: modelos theta = f(x) ---
def _lin(x, a, b):      return a * x + b
def _raiz(x, a, b):     return a * np.sqrt(x) + b
def _pot(x, a, b):      return a * np.power(x, b)
def _exp(x, a, b):      return a * np.exp(b * x)

MODELOS = {
    "lineal":       dict(f=_lin, p=2),
    "raiz":         dict(f=_raiz, p=2),
    "polinomio 2":  dict(f=None, grado=2, p=3),
    "polinomio 3":  dict(f=None, grado=3, p=4),
    "potencial":    dict(f=_pot, p=2),
    "exponencial":  dict(f=_exp, p=2),
}

def ajustar(nombre, x, y):
    """Mínimos cuadrados sobre theta (no sobre log theta). Devuelve una
    función predictora y sus coeficientes."""
    m = MODELOS[nombre]
    x = np.asarray(x, float); y = np.asarray(y, float)
    if m["f"] is None:
        c = np.polyfit(x, y, m["grado"])
        return (lambda z, c=c: np.polyval(c, z)), c
    if nombre == "potencial":
        b0, la0 = np.polyfit(np.log(x), np.log(y), 1); p0 = (np.exp(la0), b0)
    elif nombre == "exponencial":
        b0, la0 = np.polyfit(x, np.log(y), 1); p0 = (np.exp(la0), b0)
    else:  # lineal y raíz: solución exacta de mínimos cuadrados
        c = np.polyfit(np.sqrt(x) if nombre == "raiz" else x, y, 1)
        return (lambda z, c=c, f=m["f"]: f(np.asarray(z, float), *c)), c
    c, _ = curve_fit(m["f"], x, y, p0=p0, maxfev=20000)
    return (lambda z, c=c, f=m["f"]: f(np.asarray(z, float), *c)), c

def dos_puntos(x_seco, th_seco, x_sat, th_sat):
    """Ec. 10.11: recta por dos puntos extremos."""
    a = (th_sat - th_seco) / (x_sat - x_seco)
    return lambda z: th_seco + a * (np.asarray(z, float) - x_seco)

# --- Ecs. 10.12 a 10.17: métricas (P = estimado, O = referencia) ---
def mbe(P, O):  return float(np.mean(np.asarray(P) - np.asarray(O)))  # + = sobreestima
def mae(P, O):  return float(np.mean(np.abs(np.asarray(P) - np.asarray(O))))
def rmse(P, O): return float(np.sqrt(np.mean((np.asarray(P) - np.asarray(O))**2)))
def r2(P, O):
    O = np.asarray(O); return float(1 - np.sum((O - P)**2) / np.sum((O - O.mean())**2))
def willmott_d(P, O):
    P = np.asarray(P); O = np.asarray(O); Om = O.mean()
    return float(1 - np.sum((P - O)**2) / np.sum((np.abs(P - Om) + np.abs(O - Om))**2))
def indice_c(P, O):
    return float(np.corrcoef(P, O)[0, 1] * willmott_d(P, O))

CLASES_C = [(0.85, "Excelente"), (0.75, "Muy bueno"), (0.65, "Bueno"),
            (0.60, "Moderado"), (0.50, "Tolerable"), (0.40, "Malo")]
def clase_c(c):
    """F2, Tabla 1 (fronteras: >0,85; 0,76–0,85; ...; ≤0,40)."""
    for lim, nombre in CLASES_C:
        if c > lim:
            return nombre
    return "Pésimo"

def rmse_loocv(nombre, x, y):
    """Ec. 10.18: RMSE de validación cruzada dejando uno fuera."""
    x = np.asarray(x, float); y = np.asarray(y, float); e = []
    for i in range(x.size):
        k = np.arange(x.size) != i
        f, _ = ajustar(nombre, x[k], y[k])
        e.append(float(f(x[i])) - y[i])
    return float(np.sqrt(np.mean(np.square(e))))

def tabla_modelos(x, y, nombres=tuple(MODELOS)):
    filas = []
    for n in nombres:
        f, c = ajustar(n, x, y); P = f(x)
        filas.append((n, MODELOS[n]["p"], rmse(P, y), mae(P, y), r2(P, y),
                      willmott_d(P, y), indice_c(P, y), rmse_loocv(n, x, y)))
    return filas

def imprimir(filas):
    print("   modelo        p  RMSE    MAE     R2      d       c       RMSE_CV")
    for n, p, a, b, c, d, e, g in filas:
        print(f"   {n:<12} {p}  {a:.4f}  {b:.4f}  {c:.4f}  {d:.4f}  {e:.4f}  {g:.4f}")


# Datos hipotéticos construidos con F2 Ec. 5 más residuos fijados (sección 10.3.3)
X_F2 = np.array([0.11, 0.13, 0.15, 0.17, 0.19, 0.21, 0.23, 0.25])
TH_F2 = np.array([0.058, 0.062, 0.085, 0.091, 0.120, 0.150, 0.172, 0.209])

if __name__ == "__main__":
    print("1) F2: empaque de los baldes (p. 76)")
    ms = masa_seca_objetivo(1.43, 4660)
    print(f"   masa seca para 1,43 g/cm3 en 4,66 L = {ms:.1f} g; "
          f"7024 g implican U_ad = {7024/ms - 1:.4f} g/g")
    print(f"   METER: 1 mL por 10 mL de suelo -> d_theta = {100/1000:.2f}; "
          f"agua para +0,10 en 3534 cm3 = {agua_para_paso(0.10, 3534):.0f} g")

    print("2) F2, Tabla 2 (p. 78): r = c/d y clase de c (Tabla 1)")
    for n, c, d in (("5TE fábrica", 0.785, 0.791), ("5TE calibrado", 0.984, 0.991),
                    ("EC-5 fábrica", 0.910, 0.914), ("EC-5 calibrado", 0.991, 0.995)):
        print(f"   {n:<15} r = {c/d:.4f}  clase = {clase_c(c)}")

    print("3) KUL, Tabla 4, franco arcilloso conjunto (p. 335): forma de la Ec. 6")
    for f in (300.0, 400.0, 500.0):
        lin = 50.29 - 0.0836 * f
        pol = -45.89 + 0.6351*f - 0.0017*f**2 + 1.32e-6*f**3
        e1 = 137.48 * np.exp(-0.0056 * f)
        print(f"   f = {f:.0f}: lineal {lin:.2f}; cúbico {pol:.2f}; "
              f"a*exp(b f) {e1:.2f}; exp(a + b f) = e^{137.48 - 0.0056*f:.1f}")

    print("4) Datos hipotéticos tipo F2 (8 puntos): ajuste y validación cruzada")
    filas = tabla_modelos(X_F2, TH_F2)
    imprimir(filas)
    f_exp, c_exp = ajustar("exponencial", X_F2, TH_F2)
    print(f"   exponencial: a = {c_exp[0]:.4f}, b = {c_exp[1]:.4f} "
          f"(F2 Ec. 5: 0,0181 y 9,8851)")
    f_lin, _ = ajustar("lineal", X_F2, TH_F2)
    f_p3, _ = ajustar("polinomio 3", X_F2, TH_F2)
    for z in (0.10, 0.30):
        print(f"   extrapolación x = {z}: exp {float(f_exp(z)):.4f}; lineal "
              f"{float(f_lin(z)):.4f}; cúbico {float(f_p3(z)):.4f}; "
              f"F2 Ec. 5 {0.0181*np.exp(9.8851*z):.4f}")

    print("5) Dos puntos frente a multipunto con los mismos datos")
    g2 = dos_puntos(X_F2[0], TH_F2[0], X_F2[-1], TH_F2[-1])
    P2 = g2(X_F2)
    print(f"   dos puntos: RMSE {rmse(P2, TH_F2):.4f}; MBE {mbe(P2, TH_F2):+.4f}; "
          f"error máximo {np.max(np.abs(P2 - TH_F2)):.4f} en x = "
          f"{X_F2[np.argmax(np.abs(P2 - TH_F2))]}")
    Pe = f_exp(X_F2)
    print(f"   exponencial: RMSE {rmse(Pe, TH_F2):.4f}; error máximo "
          f"{np.max(np.abs(Pe - TH_F2)):.4f}")

    print("6) Cuadrática con 3 puntos (Genovez et al.): interpola sin residuo")
    k = [0, 4, 7]
    f3, _ = ajustar("polinomio 2", X_F2[k], TH_F2[k])
    P3 = f3(X_F2)
    print(f"   RMSE en sus 3 puntos = {rmse(f3(X_F2[k]), TH_F2[k]):.2e}; "
          f"RMSE en los 8 = {rmse(P3, TH_F2):.4f}")
```

**Resultados (salida del módulo):**

**Tabla 10.1 — Modelos sobre los datos hipotéticos tipo F2 (N = 8; $x$ = humedad de fábrica del 5TE).**

| Modelo | $p$ | RMSE | MAE | $R^2$ | $d$ | $c$ | RMSE$_{\text{CV}}$ |
|---|---|---|---|---|---|---|---|
| Lineal | 2 | 0,0101 | 0,0076 | 0,9604 | 0,9898 | 0,9700 | 0,0151 |
| Raíz | 2 | 0,0128 | 0,0099 | 0,9365 | 0,9833 | 0,9516 | 0,0195 |
| Polinomio de grado 2 | 3 | 0,0039 | 0,0033 | 0,9941 | 0,9985 | 0,9956 | 0,0056 |
| Polinomio de grado 3 | 4 | **0,0038** | 0,0032 | 0,9944 | 0,9986 | 0,9958 | 0,0073 |
| Potencial | 2 | 0,0063 | 0,0051 | 0,9845 | 0,9962 | 0,9887 | 0,0088 |
| Exponencial | 2 | 0,0043 | 0,0037 | 0,9930 | 0,9982 | 0,9948 | **0,0053** |

Lecturas:

1. **El cúbico tiene el menor RMSE de ajuste, pero no el menor de validación cruzada.** La exponencial, con 2 parámetros, gana en $\text{RMSE}_{\text{CV}}$. Sus coeficientes (0,0194 y 9,538) son cercanos a los de F2 (0,0181 y 9,885). Es coherente con que F2 la eligiera.
2. **Todas las $c$ superan 0,95, es decir, son "Excelentes".** $c$ no discrimina entre modelos cuyo RMSE casi se triplica (0,0038 frente a 0,0101).
3. **Extrapolación** en $x$ = 0,30, fuera del rango calibrado:

   | Modelo | $\hat{\theta}$ (m³/m³) |
   |---|---|
   | Exponencial | 0,339 |
   | Cúbico | 0,298 |
   | Lineal | 0,249 |
   | F2, Ec. 5 | 0,351 |

   Fuera del rango calibrado, los modelos discrepan hasta en 0,10 m³/m³. F2 calibró de capacidad de campo hacia abajo, así que su ecuación no está respaldada por encima de cerca de 0,24. F2 (p. 78) observa dispersión justo en ese tramo.
4. **Dos puntos (Ec. 10.10) con los extremos del mismo conjunto:**
   - RMSE de 0,0182;
   - MBE de +0,0151;
   - error máximo de 0,0317 en $x$ = 0,17, a mitad del rango, donde la curvatura es mayor.

   La exponencial tiene un error máximo de 0,0070. Confirma la advertencia de NIDIS sobre la no linealidad.
5. **Una cuadrática ajustada a solo 3 puntos** (los dos extremos y uno central) tiene residuo cero en esos puntos (2 × 10⁻¹⁷): no hay forma de estimar su error sin datos adicionales.

**Tabla 10.2 — Validación contra las fuentes.**

| Comprobación | Fuente | Calculado | Estado |
|---|---|---|---|
| Humedad del suelo secado al aire implícita en el empaque | F2, p. 76: 7024 g, 4,66 L, 1,43 g/cm³ | $m_s$ = 6663,8 g, con lo que $U_{ad}$ = 0,0541 g/g | No informado por F2 (errata 7 del capítulo 9) |
| Regla de METER | MA, p. 6: 1 mL por 10 mL equivale a +10 % | $\Delta\theta$ = 0,10; 353 g en 3534 cm³ | ✔ |
| $r = c/d$ en la Tabla 2 de F2 | F2, p. 78 | 0,9924; 0,9929; 0,9956; 0,9960 | ✔ coherente con $\sqrt{R^2}$ (capítulo 9) |
| Clases de $c$ en la Tabla 2 de F2 | F2, Tabla 1 y p. 78 | 5TE de fábrica "Muy bueno"; los otros tres "Excelente" | ✔ coincide con el texto de F2 |
| Forma exponencial de KUL | KUL, Ec. 6 y Tabla 4 | $a e^{bf}$: 25,6; 14,6; 8,4 % (frente a 25,2; 16,9; 8,5 % de la lineal). $e^{a+bf}$: $e^{135}$ | Errata 1 |
| Exponencial ajustada frente a F2 | F2, Ec. 5 | $a$ = 0,0194, $b$ = 9,538 | ✔ esperable (datos construidos con F2 más residuos) |

### 10.3.4 Erratas e inconsistencias de las fuentes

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

---

## 10.4 Decisiones técnicas, modos de fallo y mitigación

**Tabla 10.3 — Decisiones y modos de fallo de la calibración.**

| Decisión o situación | Modo de fallo | Evidencia | Mitigación |
|---|---|---|---|
| Densidad del recipiente distinta de la de campo | Sesgo en toda la curva | Tolerancia de ±0,2 g/cm³ (NIDIS) o ~20 % (AN13393); 0,05 m³/m³ entre 0,8 y 1,8 g/cm³ (capítulo 9) | Ecs. 10.1 y 10.2; empacar por capas hasta una altura marcada |
| No corregir la humedad del suelo secado al aire | $D_s$ real menor que la objetivo | En F2, 7024 g implican $U_{ad}$ = 0,054 sin documentar | Medir $U_{ad}$ en una submuestra (MA, sección 4.2) |
| Calcular $\theta$ con el agua añadida y no con la pesada | Ignora la evaporación entre pasos | — | Método A: Ec. 10.4 con $m_{\text{tot}}$ medida |
| Secar a 105 °C un suelo orgánico o un sustrato | Pérdida de volátiles, $U$ sobreestimada | AN13393, p. 4 | Secar de 60 a 70 °C durante al menos 48 h |
| Usar la salida de fábrica en vez de la cruda | Se arrastran conversiones intermedias | MA, sección 4.6.3 | Registrar la salida cruda |
| Solo 2 o 3 puntos | La no linealidad no se ve; sin grados de libertad | Dos puntos: RMSE de 0,018 a 0,034 frente a 0,004 (secciones 10.3.3 y 10.5); GEN | De 6 a 8 puntos, con más densidad en el rango de decisión |
| Elegir el modelo por $R^2$ o $c$ | Sobreajuste | Cúbico: RMSE de ajuste similar al de la raíz, pero $\text{RMSE}_{\text{CV}}$ 6 veces mayor (sección 10.5) | Elegir por $\text{RMSE}_{\text{CV}}$ (Ec. 10.17) y, a igualdad, el de menos parámetros |
| Calibrar solo en secado desde capacidad de campo | Sin datos entre capacidad de campo y saturación | F2: dispersión por encima de 0,24 | Añadir puntos húmedos por lotes, o limitar el uso al rango calibrado |
| Extrapolar fuera del rango calibrado | Discrepancias de hasta 0,10 m³/m³ entre modelos | Tabla 10.1 en $x$ = 0,30 | Restringir el dominio en el software y marcar "fuera de rango" |
| Aplicar a todas las sondas de bajo costo la calibración de una sola | Dispersión entre unidades | KUL: 58–76 % de la varianza (p. 334) | Calibrar cada unidad o verificarla en dos puntos (capítulo 11) |
| Huecos de aire al reinsertar | Lecturas bajas y erráticas | AN2, p. 5; MA, sección 4.4.2 | Insertar en línea recta, 2 o 3 reinserciones y promedio (MA, p. 6) |
| Calibración sin documentar | No reproducible ni auditable | NIDIS, p. 37, punto 7 | Ficha de calibración con datos, modelo y métricas |

---

## 10.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** Se calibra un sensor que reporta $\varepsilon_a$ (de tipo 5TE) en el franco del tomate antes de automatizar el riego. Los datos son hipotéticos y consistentes con los capítulos 5 a 9:

- **Recipiente:** cilindro rígido de 15 cm de diámetro con 20 cm de suelo, con lo que $V_c$ = 3534,3 cm³. El radio interior (7,5 cm) deja unos 5,8 cm a cada lado del cuerpo de 3,4 cm de ancho del 5TE (MAN, p. 9). Cumple los 5 cm de AN13393.
- **Tara:** 850,0 g.
- **Suelo:** $D_s$ = 1,316 g/cm³ (capítulo 5); $U_{ad}$ = 0,020 g/g, medida en una submuestra.
- **Puntos:** 7, con lecturas medias de 3 reinserciones.

```python
"""cap10_caso.py — Caso del capítulo 10: calibración de 7 puntos de un
sensor que reporta eps_a en el franco del tomate (datos hipotéticos)."""
import numpy as np
from cap10_calibracion import (masa_seca_objetivo, masa_secada_aire,
                               theta_recipiente, ajustar, tabla_modelos,
                               imprimir, dos_puntos, rmse, mbe)
from scipy.optimize import brentq

# Recipiente cilíndrico de 15 cm de diámetro y 20 cm de suelo
V = np.pi * 7.5**2 * 20.0                      # cm3
DS, U_AD, TARA = 1.316, 0.020, 850.0           # g/cm3, g/g, g
m_seca = masa_seca_objetivo(DS, V)
m_aire = masa_secada_aire(m_seca, U_AD)

# Pesos totales medidos (recipiente + suelo + agua) y lecturas eps_a medias
M_TOTAL = np.array([5594.2, 5801.1, 5999.2, 6205.4, 6417.7, 6662.0, 6907.9])
EPS = np.array([3.45, 5.30, 8.10, 10.80, 14.95, 19.10, 25.65])

TH_FC, TH_UMBRAL = 0.2505, 0.1953
topp = lambda e: 4.3e-6*e**3 - 5.5e-4*e**2 + 2.92e-2*e - 5.3e-2

if __name__ == "__main__":
    print(f"V = {V:.1f} cm3; masa seca = {m_seca:.1f} g; "
          f"masa secada al aire = {m_aire:.1f} g")
    th = theta_recipiente(M_TOTAL, TARA, m_seca, V)
    print("theta de referencia:", np.round(th, 4))
    print("agua añadida entre puntos (g):", np.round(np.diff(M_TOTAL), 1))
    print(f"porosidad = {1 - DS/2.65:.4f}")
    filas = tabla_modelos(EPS, th)
    imprimir(filas)
    mejor = min(filas, key=lambda r: r[-1])[0]
    f, c = ajustar(mejor, EPS, th)
    print(f"menor RMSE_CV: {mejor}; coeficientes {np.round(c, 5)}")
    g, cr = ajustar("raiz", EPS, th)
    print(f"raiz: a = {cr[0]:.4f}, b = {cr[1]:.4f} (cap. 8, Ec. 8.13: 0,115 y -0,176)")
    P_topp = topp(EPS)
    print(f"Topp en estos datos: RMSE {rmse(P_topp, th):.4f}; MBE {mbe(P_topp, th):+.4f}")
    e_umb = brentq(lambda e: float(f(e)) - TH_UMBRAL, 3, 30)
    e_umb_t = brentq(lambda e: topp(e) - TH_UMBRAL, 3, 30)
    print(f"eps_a del umbral 0,1953: calibrada {e_umb:.2f}; Topp {e_umb_t:.2f}")
    print(f"con eps_a = {e_umb_t:.2f}, la calibrada da theta = {float(f(e_umb_t)):.4f}")
    d2 = dos_puntos(EPS[0], th[0], EPS[-1], th[-1])
    print(f"dos puntos: RMSE {rmse(d2(EPS), th):.4f}; MBE {mbe(d2(EPS), th):+.4f}; "
          f"theta(e_umb) = {float(d2(e_umb)):.4f}")
    e_umb_2 = brentq(lambda e: float(d2(e)) - TH_UMBRAL, 3, 30)
    print(f"umbral con dos puntos: eps_a = {e_umb_2:.2f}; theta real = "
          f"{float(f(e_umb_2)):.4f}; Dr al regar = "
          f"{1000*(TH_FC - float(f(e_umb_2)))*0.60:.1f} mm")
    print(f"umbral con Topp: Dr al regar = "
          f"{1000*(TH_FC - float(f(e_umb_t)))*0.60:.1f} mm (RAW 33,1)")
    for n in ("polinomio 3", "raiz"):
        h, _ = ajustar(n, EPS[1:], th[1:])
        print(f"{n} sin el punto seco, predicción en eps {EPS[0]}: "
              f"{float(h(EPS[0])):.4f} (real {th[0]:.4f})")
    # Coeficientes teóricos de la Ec. 9.4 con beta = 0,5 y eps_s = 4
    vs = DS / 2.65
    for ew in (80.0, 78.45):
        s = np.sqrt(ew) - 1
        print(f"teórico eps_w = {ew}: a = {1/s:.4f}; b = {-(1 + vs)/s:.4f}")
```

### Paso 1 — Masas (Ecs. 10.1 y 10.2)

$$
m_s = 1{,}316 \times 3534{,}3 = 4651{,}1\ \text{g}; \qquad m_{ad} = 4651{,}1 \times 1{,}020 = 4744{,}2\ \text{g}
$$

### Paso 2 — Humedad de referencia (Ec. 10.4)

| Punto | $m_{\text{tot}}$ (g) | Agua añadida desde el punto anterior (g) | $\theta_{\text{ref}}$ (m³/m³) | $\varepsilon_a$ |
|---|---|---|---|---|
| 1 | 5594,2 | — (secado al aire) | 0,0263 | 3,45 |
| 2 | 5801,1 | 206,9 | 0,0849 | 5,30 |
| 3 | 5999,2 | 198,1 | 0,1409 | 8,10 |
| 4 | 6205,4 | 206,2 | 0,1993 | 10,80 |
| 5 | 6417,7 | 212,3 | 0,2593 | 14,95 |
| 6 | 6662,0 | 244,3 | 0,3285 | 19,10 |
| 7 | 6907,9 | 245,9 | 0,3980 | 25,65 |

Lecturas de la tabla:

- Los pasos de unos 200 g equivalen a $\Delta\theta \approx$ 0,06, la mitad del paso de METER. Así caen dos puntos (4 y 5) junto al umbral (0,1953) y a la capacidad de campo (0,2505).
- El punto 7 está a 0,105 m³/m³ de la porosidad (0,503), que es "cerca de saturación" sin escurrimiento.
- **Ejemplo del punto 4:** $\theta$ = (6205,4 − 850,0 − 4651,1)/3534,3 = 0,1993.

### Paso 3 — Ajuste y selección

**Tabla 10.4 — Modelos para el franco del tomate (N = 7; $x$ = $\varepsilon_a$).**

| Modelo | $p$ | RMSE | MAE | $R^2$ | $c$ | RMSE$_{\text{CV}}$ |
|---|---|---|---|---|---|---|
| Lineal | 2 | 0,0185 | 0,0161 | 0,9773 | 0,9829 | 0,0326 |
| **Raíz** | 2 | 0,0043 | 0,0041 | 0,9988 | 0,9991 | **0,0063** |
| Polinomio de grado 2 | 3 | 0,0053 | 0,0043 | 0,9982 | 0,9986 | 0,0105 |
| Polinomio de grado 3 | 4 | 0,0045 | 0,0040 | 0,9987 | 0,9990 | 0,0373 |
| Potencial | 2 | 0,0178 | 0,0149 | 0,9790 | 0,9849 | 0,0313 |
| Exponencial | 2 | 0,0432 | 0,0376 | 0,8770 | 0,9052 | 0,1031 |

- **Modelo elegido:** raíz, $\hat{\theta} = 0{,}1163\sqrt{\varepsilon_a} - 0{,}1865$.
- **Contraste con la teoría.** La Ec. 9.4, con $\beta$ = 0,5, $\varepsilon_s$ = 4 y $v_s$ = 1,316/2,65, predice:
  - $a$ = 0,1259 y $b$ = −0,1884 con $\varepsilon_w$ = 80;
  - $a$ = 0,1273 y $b$ = −0,1905 con $\varepsilon_w$ = 78,45.

  La forma lineal de Topp (Ec. 8.13) da 0,115 y −0,176. La calibración cae dentro de la familia que la física predice.
- **El cúbico sobreajusta.** Su RMSE de ajuste (0,0045) casi iguala al de la raíz, pero su $\text{RMSE}_{\text{CV}}$ es 6 veces mayor (0,0373). Sin el punto seco, el cúbico predice 0,0444 en $\varepsilon_a$ = 3,45, frente a 0,0263 real, mientras que la raíz predice 0,0318. Los polinomios de grado alto se disparan en los extremos.
- **La exponencial, la mejor en el caso tipo F2, aquí es la peor** ($\text{RMSE}_{\text{CV}}$ = 0,103). En F2, $x$ era la humedad de fábrica, ya linealizada por el fabricante. Aquí $x$ es $\varepsilon_a$, cuya relación con $\theta$ es cóncava, de tipo raíz. **El mejor modelo depende de qué variable entrega el sensor** (criterio editorial). GEN (p. 10) llega a una conclusión análoga.

### Paso 4 — Consecuencias en el umbral de riego

El umbral es $\theta_{\text{umbral}}$ = 0,1953 m³/m³.

| Ecuación usada en el controlador | $\varepsilon_a$ de disparo | $\theta$ real al regar (raíz) | $D_r$ al regar (mm) | Respecto de RAW = 33,1 mm |
|---|---|---|---|---|
| Calibrada (raíz) | 10,79 | 0,1953 | 33,1 | Correcto |
| Topp (fábrica) | 10,36 | 0,1877 | 37,7 | Sobrepasa RAW en 4,6 mm: estrés |
| Dos puntos (suelo seco y punto 7) | 13,54 | 0,2413 | 5,5 | Riegos 6 veces más frecuentes, con drenaje |

- **Topp** tiene un sesgo pequeño en este suelo (MBE de +0,0086; RMSE de 0,0098). Aun así retrasa el riego hasta un agotamiento un 14 % mayor que RAW.
- **Los dos puntos** subestiman en el centro del rango (MBE de −0,0278), y el controlador regaría con el suelo casi en capacidad de campo.

### Paso 5 — Decisión

1. Adoptar el modelo de raíz con dominio limitado a 3,45 ≤ $\varepsilon_a$ ≤ 25,65, el rango calibrado.
2. Declarar en la ficha de calibración:
   - $\text{RMSE}_{\text{CV}}$ = 0,0063 m³/m³;
   - $D_s$ = 1,316 g/cm³;
   - la temperatura de calibración;
   - la unidad de sensor.
3. Verificar en campo con 2 o 3 muestras gravimétricas por temporada (capítulo 11).

---

## 10.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué la Ec. 10.4 (método A) es preferible a sumar el agua añadida para calcular $\theta_k$?

*Criterio:* menciona la evaporación entre pasos y que la Ec. 10.4 usa la masa medida (MA, método A "recommended for higher accuracy").

**A2.** Un colega elige el cúbico porque tiene el mayor $R^2$. Rebata con la Tabla 10.4.

*Criterio:* compara el $\text{RMSE}_{\text{CV}}$ (0,0373 frente a 0,0063), explica los grados de libertad y la extrapolación en los extremos, y prefiere el modelo de menos parámetros si los RMSE son parecidos.

**A3.** ¿Por qué una $c$ "Excelente" no garantiza una calibración útil para riego?

*Criterio:* explica que $r$ ignora el sesgo y $d$ lo penaliza poco. Da el ejemplo de F2: el EC-5 de fábrica tiene $c$ = 0,910 con RMSE de 0,045.

**A4.** ¿Por qué la exponencial funciona en F2 y falla en el franco del tomate?

*Criterio:* distingue la variable $x$ (humedad de fábrica frente a $\varepsilon_a$), vincula el modelo de raíz con la Ec. 9.4 y concluye que el modelo depende de la salida del sensor.

**A5.** Diseñe el plan de humedades para un arenoso con $\theta_{FC}$ = 0,12, umbral de 0,08 y porosidad de 0,42.

*Criterio:*

- de 6 a 8 niveles desde el suelo secado al aire hasta cerca de 0,35–0,40;
- al menos 2 o 3 puntos entre 0,08 y 0,12;
- pasos calculados con la Ec. 10.3.

### B. Problemas de cálculo

**B1.** Un recipiente de 10 cm de diámetro tiene 15 cm de suelo. La densidad de campo es 1,45 g/cm³ y $U_{ad}$ = 0,03 g/g. Calcule $V_c$, $m_s$, $m_{ad}$ y el agua para subir la humedad en 0,08.

*Respuesta:* $V_c$ = 1178,1 cm³; $m_s$ = 1708,2 g; $m_{ad}$ = 1759,5 g; $m_w$ = 94,2 g.

**B2.** Con estimados $P$ = (0,12; 0,19; 0,27; 0,31) y observados $O$ = (0,10; 0,18; 0,25; 0,33), calcule MBE, MAE, RMSE, $R^2$, $d$ y $c$.

*Respuesta:* MBE = +0,0075; MAE = 0,0175; RMSE = 0,0180; $R^2$ = 0,955; $d$ = 0,987; $r$ = 0,989; $c$ = 0,977, "Excelente".

**B3.** Una calibración tiene $r$ = 0,97 y $d$ = 0,80. Calcule $c$ y su clase según F2.

*Respuesta:* $c$ = 0,776, "Muy bueno".

**B4.** Validación cruzada a mano. Con los puntos (0; 0), (1; 1) y (2; 3) y un modelo lineal, calcule $\text{RMSE}_{\text{CV}}$.

*Respuesta:*

- sin el primer punto, la recta predice −1 en $x$ = 0 (error −1);
- sin el segundo, predice 1,5 en $x$ = 1 (error +0,5);
- sin el tercero, predice 2 en $x$ = 2 (error −1);
- $\text{RMSE}_{\text{CV}} = \sqrt{(1 + 0{,}25 + 1)/3}$ = 0,866.

**B5.** Para el franco del tomate, ¿qué $\theta$ marca la calibración de dos puntos en $\varepsilon_a$ = 10,79, y qué error comete?

*Respuesta:* 0,1492 frente a 0,1953 real, una subestimación de 0,046 m³/m³.

**B6.** ¿Cuántos grados de libertad residuales tiene un cúbico ajustado a 6 puntos? ¿Y en cada ajuste de la validación cruzada?

*Respuesta:* 2 y 1, respectivamente. Por eso el criterio editorial pide al menos 6 puntos para el cúbico y prefiere 7 u 8.

---

## 10.7 Resumen de estado

1. Calibrar es ajustar $\hat{\theta} = f(x)$ contra gravimetría (NIDIS, p. 37) en suelo reempacado. La densidad del recipiente debe quedar a ±0,2 g/cm³ de la de campo (NIDIS) o a menos del 20 % (METER), con la corrección por $U_{ad}$ (Ecs. 10.1 y 10.2). La referencia se obtiene pesando el recipiente completo (Ec. 10.4, método A).
2. Las fuentes piden de 4 a 6 puntos (METER, NIDIS). Este libro exige de 6 a 8, con más densidad entre $\theta_{FC}$ y el umbral, para tener grados de libertad y poder hacer validación cruzada. El método de dos puntos produjo errores de 0,03 a 0,05 m³/m³ en el centro del rango y no detecta la no linealidad.
3. Se ajustan seis modelos (Ecs. 10.5 a 10.10) y se elige por $\text{RMSE}_{\text{CV}}$ (Ec. 10.17), no por $R^2$ ni por $c$, que no penalizan el sesgo. El modelo de raíz, derivado del modelo de mezcla, ganó con $\varepsilon_a$; la exponencial, con la humedad de fábrica de F2.
4. En el caso del tomate, la ecuación de Topp retrasa el riego hasta $D_r$ = 37,7 mm (RAW = 33,1 mm), y la de dos puntos lo adelanta a 5,5 mm. Se documentaron 5 erratas, entre ellas la forma exponencial de KUL y el signo del MBE en GEN.
5. El capítulo 11 cuantifica lo que este protocolo de una sola unidad no ve: la dispersión entre sondas de bajo costo (KUL frente a GEN), los efectos de la temperatura y la conductividad eléctrica, y los criterios de recalibración y rechazo de sondas.

