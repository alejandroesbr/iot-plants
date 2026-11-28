# Capítulo 11 — Incertidumbre del sensor: dispersión entre unidades, temperatura, salinidad y recalibración

**Módulo 3 — Principios de medición de humedad y calibración de sensores**

**Prerrequisitos:**

- **Capítulo 5:** relación $\theta = U D_s/\rho_w$ y propagación de incertidumbre según la GUM (combinación en cuadratura, tipo A y tipo B, factor de cobertura $k$).
- **Capítulo 8:** el SEN0193 opera a 870 kHz y entrega una tensión analógica que un ADC convierte en cuentas.
- **Capítulo 9:**
  - el modelo de mezcla (Ecs. 9.3 a 9.5);
  - la permitividad del agua en función de la temperatura, $\varepsilon_w(T)$ (Ec. 9.7);
  - los umbrales de conductividad eléctrica de AN2.
- **Capítulo 10:**
  - el protocolo multipunto;
  - las métricas RMSE y MBE;
  - la validación cruzada (Ec. 10.17);
  - la regla de "calibrar cada unidad de bajo costo, o al menos verificar cada unidad en dos puntos" (sección 10.3.2).
- **Capítulos 4, 6 y 10:** franco del tomate, con $D_s$ = 1,316 g/cm³, $\theta_{FC}$ = 0,2505 m³/m³, umbral 0,1953 m³/m³, RAW = 33,1 mm y $Z_r$ = 0,60 m.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **ROS** | Rosenbaum, U., Huisman, J. A., Weuthen, A., Vereecken, H. y Bogena, H. R. (2009). *Sensor-to-sensor variability of ECH2O EC-5, TE and 5TE sensors used for wireless sensor networks*. Contribución a la reunión anual de la DBG, Bonn. Zenodo, https://doi.org/10.5281/zenodo.20294190 (CC BY 4.0). **No arbitrada**: el propio documento la declara "nicht begutachtete online Publikation". | `fuentes/Rosenbaum_2009_DBG_SensorToSensor_ECH2O.pdf`. Pp. 1–3. |
| **DN** | Domínguez-Niño, J. M., Bogena, H. R., Huisman, J. A., Schilling, B. y Casadesús, J. (2019). On the accuracy of factory-calibrated low-cost soil water content sensors. *Sensors*, 19(14), 3101. https://doi.org/10.3390/s19143101 (CC BY). | `fuentes/DominguezNino_2019_Sensors_10HS_FactoryCalibration.pdf`. Pp. 1, 3–4, 6–7 y 9. |
| **PER** | Pereira, R. M., Sandri, D. y da Silva Júnior, J. J. (2022). Evaluation of low-cost capacitive moisture sensors in three types of soils in the Cerrado, Brazil. *Rev. Eng. Agric.*, 30, 262–272. https://doi.org/10.13083/reveng.v30i1.14017 (CC BY). | `fuentes/Pereira_2022_REVENG_SEN0193_Cerrado.pdf`. Pp. 262, 267–268 (página impresa = PDF + 261). |
| **ABD** | Abdelmoneim, A. A., Al Kalaany, C. M., Khadra, R., Derardja, B. y Dragonetti, G. (2025). Calibration of low-cost capacitive soil moisture sensors for irrigation management applications. *Sensors*, 25(2), 343. https://doi.org/10.3390/s25020343 (CC BY). | `fuentes/Abdelmoneim_2025_Sensors_SEN0193_Calibration.pdf`. Pp. 1, 5, 7–8, 9–11 (Tabla 1), 11 (Fig. 7) y 13 (Tabla 2). |
| **TCOR** | METER Group. *Correcting temperature sensitivity of ECH2O soil moisture sensors*. Artículo técnico del fabricante (PDF de 2021–2022). | `fuentes/METER_CorrectingTemperatureSensitivity_ECH2O.pdf`. Pp. 1–2 y 11–13. |
| **FAQ** | Decagon Devices. *Frequently Asked Questions about the ECH2O Soil Moisture Probes and Accessories*. Application Note 13390-01 (PDF de 2010). | `fuentes/METER_AN13390_ECH2O_FAQ_2010.pdf`. P. 2. |
| **KIZ** | Kizito, F., Campbell, C. S., Campbell, G. S., Cobos, D. R., Teare, B. L., Carter, B. y Hopmans, J. W. (2008). Frequency, electrical conductivity and temperature analysis of a low-cost capacitance soil moisture sensor. *J. Hydrol.*, 352, 367–378. https://doi.org/10.1016/j.jhydrol.2008.01.021. **Solo el resumen**, que publica el archivo del Critical Zone Observatory. | `fuentes/Kizito_2008_JHydrol_resumen_CZO.html`. Resumen. |
| **KUL** | Kulmány *et al.* (2022), *J. Hydrol. Hydromech.* 70(3):330–340. | `fuentes/Kulmany_2022_JHH_SEN0193_Calibration.pdf`. Pp. 332 y 334–335. |
| **GEN** | Genovez *et al.* (2025), *Braz. Arch. Biol. Technol.* 68, e25240380. | `fuentes/Genovez_2025_BABT_SEN0193_Calibration.pdf`. Tabla 1 (p. 5). |
| **ADLA** | Adla *et al.* (2020), *Sensors* 20(2):363. | `fuentes/Adla_2020_Sensors_LowCost_Capacitive_Resistive.pdf`. Pp. 8, 18–19. |
| **NIDIS** | Cosh, M. *et al.* (2024). Chapter 6, *Soil Moisture Data Quality Guidance*. NOAA/NIDIS. | `fuentes/NIDIS_SoilMoistureDataQuality_Ch6_2024.pdf`. Pp. impresas 40–41 (PDF 11–12). |
| **AN2**, **MAN**, **SOL**, **ZHU** | Como en el capítulo 9. | AN2 p. 3 y pp. 4–5; MAN pp. impresas 8, 13 y 16 (PDF 12, 17 y 20); SOL p. 22 (PDF 26); ZHU, resumen. |

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **Rosenbaum *et al.* (2010)**, *Vadose Zone J.* 9:181–186: es la versión arbitrada de ROS. Tanto el repositorio JuSER como la editorial (Wiley) respondieron con un desafío antibots. No se eludió, así que el capítulo usa la contribución de 2009 de Zenodo y no las cifras de la versión arbitrada.
- **Kizito *et al.* (2008)**: el texto completo es de pago (Elsevier). Solo circulan copias en sitios que exigen registro. Se usa únicamente el resumen público (KIZ).
- **Artículo de *Vadose Zone J.* de 2015** sobre temperatura, histéresis y variabilidad entre sondas 5TE, EC-5 y EC-TM en un Oxisol de Hawái (https://doi.org/10.2136/vzj2015.07.0098): la editorial respondió con un desafío antibots y no se usa.
- **CABI Agriculture and Bioscience (2025)**, sobre las versiones v1.2, v2.0 e impermeable del sensor capacitivo: la ruta del PDF devolvió HTML y no se registró.
- **Placidi *et al.* (2021)**, *Sensors* 21:5110: se descargó y se leyó, pero solo menciona la compensación térmica sin cuantificarla. No se registró.
- **Coeficiente térmico y sensibilidad a la CE del SEN0193:** ninguna fuente obtenida los cuantifica para este modelo. Se marcan con `[VERIFICAR EN FUENTE]` donde se usan.

**Método de verificación.** Los módulos Python de las secciones 11.3.4 y 11.5 hacen lo siguiente:

- recalculan la Tabla 2 de ABD a partir de sus datos brutos (Tabla 1) y descomponen la varianza entre sondas y réplicas con un ANOVA;
- reproducen los coeficientes de calibración publicados por ABD y su RMSE por réplica;
- recalculan F y el CV de la Tabla 4 de PER;
- comparan la calibración universal, la específica por unidad y la normalización en dos puntos, con validación cruzada;
- derivan las sensibilidades térmicas de ADLA, KIZ y TCOR y contrastan el efecto del agua libre (Ecs. 9.3, 9.4 y 9.7) con AN2;
- aplican las correcciones de conductividad de SOL y MAN;
- resuelven el caso de estudio con datos hipotéticos explícitos.

---

## 11.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Cuantificar la dispersión entre unidades de un lote de sondas con la media, la desviación estándar y el coeficiente de variación entre unidades (Ecs. 11.1 y 11.2). La separará del ruido de réplica mediante un ANOVA de un factor (Ecs. 11.3 a 11.6).
2. Detectar unidades atípicas con una puntuación $z$ robusta (Ec. 11.7) a partir de lecturas en dos medios de referencia. Normalizará las aceptadas con un índice de dos puntos (Ec. 11.8).
3. Distinguir los dos mecanismos térmicos de signo opuesto: la caída de $\varepsilon_w$ del agua libre y el aumento de la conductividad y la liberación de agua ligada. Estimará el sesgo del primero con el modelo de mezcla (Ec. 11.10).
4. Convertir una sensibilidad térmica $k_T$ y una amplitud térmica diaria en una incertidumbre típica (Ec. 11.11). Ajustará la corrección por regresión múltiple del fabricante (Ec. 11.12).
5. Referir la conductividad a 25 °C (Ec. 11.13), estimar la conductividad del agua de poro (Ec. 11.14) y decidir si la frecuencia del sensor tolera la salinidad de trabajo.
6. Construir un presupuesto de incertidumbre en el umbral de riego (Ecs. 11.15 y 11.16) y traducirlo a milímetros de agotamiento.
7. Definir criterios de rechazo en la recepción y de recalibración en servicio, con una tolerancia de sesgo ligada al agua fácilmente disponible (Ec. 11.17).

### Alcance

- **Incluye:**
  - sondas capacitivas de bajo costo, con el SEN0193 como ejemplo principal, y sondas comerciales económicas (familia ECH2O y 10HS) como referencia;
  - lotes de 3 a cientos de unidades;
  - suelo mineral y sustrato fertirrigado.
- **No incluye:**
  - el envejecimiento a largo plazo de la electrónica, del que no hay datos cuantitativos en `fuentes/`;
  - la deriva por intrusión de agua en la placa;
  - la histéresis térmica, que trata el artículo de 2015 no obtenido.
- **Relación con capítulos vecinos.**
  - El capítulo 10 entregó la calibración de **una** unidad y su RMSE de validación cruzada.
  - Este capítulo responde qué ocurre cuando se instalan **muchas** unidades, en un suelo que se calienta y se fertiliza, durante varias temporadas.
  - El capítulo 12 pasa al balance gravimétrico en contenedores, que sirve también como referencia de campo para la vigilancia de la sección 11.3.3.

---

## 11.2 Fundamento físico y estadístico

### 11.2.1 Un modelo aditivo del error de una sonda

Para organizar el capítulo se descompone el error de la lectura de una unidad $i$ en el instante $t$ así (criterio editorial; es una forma estándar de presupuesto de error, no una ecuación de las fuentes):

$$
\hat\theta_{i}(t) - \theta(t) = e_{\text{cal}} + b_i + k_T\,[T(t) - T_{\text{cal}}] + b_{EC}(t) + e_{d,i}(t) + \eta_i(t)
$$

donde:

- $\hat\theta_i(t)$ es la humedad que entrega la unidad $i$ y $\theta(t)$ es la verdadera (m³/m³);
- $e_{\text{cal}}$ es el error de forma de la curva de calibración, que cuantifica el RMSE de validación cruzada del capítulo 10;
- $b_i$ es el desplazamiento propio de la unidad $i$: la **dispersión entre unidades**;
- $k_T$ es la sensibilidad térmica (m³/m³ por °C), $T$ la temperatura del suelo y $T_{\text{cal}}$ la de calibración;
- $b_{EC}$ es el sesgo debido a la conductividad eléctrica del medio;
- $e_{d,i}(t)$ es la deriva lenta de la unidad (suciedad, contacto con el suelo, envejecimiento);
- $\eta_i(t)$ es el ruido de repetibilidad.

Cada término se ataca con una herramienta distinta:

| Término | Se estima con | Se reduce con | Sección |
|---|---|---|---|
| $e_{\text{cal}}$ | RMSE de validación cruzada | Calibración específica del suelo | Capítulo 10 |
| $b_i$ | ANOVA de un lote | Rechazo de atípicas y normalización de dos puntos | 11.2.2 a 11.2.4 |
| $k_T\,\Delta T$ | Ciclos térmicos sin riego | Profundidad, lectura diaria o regresión múltiple | 11.2.5 |
| $b_{EC}$ | Calibración con la CE de trabajo | Frecuencia alta o calibración con la solución de riego | 11.2.6 |
| $e_{d,i}(t)$ | Campañas gravimétricas periódicas | Recalibración o reemplazo | 11.3.3 |
| $\eta_i$ | Lecturas repetidas | Promediado | 11.2.2 |

### 11.2.2 Dispersión entre unidades: estadísticos y ANOVA

Sea $x_{ij}$ la lectura de la unidad $i$ ($i = 1 \dots n_u$) en la réplica $j$ ($j = 1 \dots n$) de un mismo medio. La media y la desviación estándar entre unidades en un nivel son:

$$
\bar x = \frac{1}{n_u}\sum_{i=1}^{n_u} x_i, \qquad s = \sqrt{\frac{1}{n_u-1}\sum_{i=1}^{n_u}(x_i - \bar x)^2} \tag{11.1}
$$

y el coeficiente de variación es

$$
CV = 100\,\frac{s}{\bar x} \tag{11.2}
$$

donde:

- $x_i$ es la lectura de la unidad $i$ (cuentas ADC, V o mV, según el sensor);
- $n_u$ es el número de unidades;
- $CV$ se expresa en %.

**Advertencia de lectura.** El CV depende de la escala de salida. En un sensor cuya salida **baja** al humedecerse, como el SEN0193, el mismo desplazamiento en cuentas da un CV mayor en el extremo húmedo, simplemente porque la media es menor. Un CV no se compara entre sensores de salida distinta. Para comparar, la dispersión debe convertirse a m³/m³ con la pendiente de la calibración (criterio editorial).

**ANOVA de un factor.** Si cada unidad se mide $n$ veces, la variabilidad total se separa en una parte entre unidades y otra dentro de unidades:

$$
CM_b = \frac{n\sum_{i=1}^{n_u}(\bar x_i - \bar{\bar x})^2}{n_u-1} \tag{11.3}
$$

$$
CM_w = \frac{\sum_{i=1}^{n_u}\sum_{j=1}^{n}(x_{ij} - \bar x_i)^2}{n_u(n-1)} \tag{11.4}
$$

$$
F = \frac{CM_b}{CM_w}, \qquad \text{con } (n_u-1,\; n_u(n-1)) \text{ grados de libertad} \tag{11.5}
$$

$$
\hat\sigma_u^2 = \frac{CM_b - CM_w}{n}, \qquad \text{fracción entre unidades} = \frac{\hat\sigma_u^2}{\hat\sigma_u^2 + CM_w} \tag{11.6}
$$

donde:

- $\bar x_i$ es la media de la unidad $i$ y $\bar{\bar x}$ la media general;
- $CM_b$ y $CM_w$ son los cuadrados medios entre y dentro de unidades;
- $\hat\sigma_u$ es la desviación estándar atribuible a las diferencias entre unidades;
- $CM_w$ estima la varianza de réplica.

$\hat\sigma_u$ se toma como cero si $CM_b < CM_w$. Las Ecs. 11.3 a 11.6 son el modelo estándar de efectos aleatorios. Es el mismo razonamiento que usan ROS (p. 2) para separar la variabilidad entre sensores del ruido de medición y KUL (p. 334) en su estudio de repetibilidad y reproducibilidad.

**Qué significa "réplica".** Si las $n$ réplicas son lecturas repetidas en el **mismo** medio, $CM_w$ es ruido electrónico. Si son muestras de suelo **distintas**, como en ABD, $CM_w$ incluye el empaque y la heterogeneidad del suelo. Una fracción entre unidades alta con réplicas de suelo es entonces una evidencia **más fuerte** de dispersión, porque el denominador ya es generoso.

### 11.2.3 Evidencia publicada sobre la dispersión entre unidades

| Fuente | Sensor y diseño | Resultado sobre la dispersión |
|---|---|---|
| ROS (pp. 2–3) | 105 EC-5 y 55 TE en cinco líquidos patrón de permitividad 2,2 a 34,82; 105 5TE en dos líquidos. ANOVA con cinco sensores y cinco repeticiones | La variabilidad entre sensores es significativamente mayor que el ruido en los tres tipos. Para el TE, en el líquido de mayor permitividad, el RMSE de $K_a$ es 0,7 con calibración específica y 3,5 con la universal. Concluyen una mejora de cerca de 0,01 a 0,015 cm³/cm³ en el rango húmedo. |
| DN (pp. 3–4, 6–7 y 9) | 16 sondas 10HS en cinco medios de referencia (aire, perlas de vidrio y tres mezclas de 2-isopropoxietanol y agua), permitividad de 1,0 a 34,8, a 25 °C | DE entre sondas de 13,8 mV y CV de 1,41 %. RMSE total de $K_a$: 0,427 (específica) frente a 1,421 (universal), es decir, de 0,642 frente a 1,213 % vol. de humedad equivalente (Tabla 6). En el medio de mayor permitividad: 0,207 frente a 2,324. |
| KUL (pp. 332 y 334) | 3 SEN0193 v1.2 en tres texturas, a 21 °C | La reproducibilidad entre sensores explica el 76 % de la variabilidad en el franco arcilloso y el franco arenoso, y el 58 % en el franco limoso. |
| GEN (Tabla 1, p. 5) | 9 SEN0193 en arena lavada | Sin diferencias significativas entre sensores. |
| PER (pp. 262 y 267) | 6 SEN0193 alimentados a 3,3 V y 3 a 5,0 V; 20 lecturas en aire (26 °C) y en agua destilada (24 °C) | F significativo en los cuatro casos. CV de 3,27 % (aire) y 17,84 % (agua) a 3,3 V, y de 0,21 % y 1,54 % a 5,0 V. |
| ABD (pp. 7, 9–11 y 13) | 12 SEN0193 con el ADC de 12 bits de un ESP32, en un franco limoso; 5 humedades gravimétricas × 3 réplicas de suelo | CV entre sondas de 6,75 a 16,00 % según el nivel (Tabla 2). Publica las 180 lecturas brutas (Tabla 1). |

**Tres regularidades** (síntesis editorial de la tabla):

1. **La dispersión crece en el extremo húmedo.** El CV de ROS aumenta con la permitividad para el TE y el 5TE (p. 2). La Tabla 6 de DN muestra que el RMSE universal crece con la permitividad del medio, mientras que el específico no. El CV de ABD salta del 7–10 % al 16 % a 40 % de humedad gravimétrica. **Explicación (criterio editorial):** si cada unidad tiene una ganancia ligeramente distinta, la diferencia absoluta entre unidades es proporcional a la señal y se hace máxima donde la señal es mayor.
2. **Las sondas de bajo costo dispersan más que las comerciales.** Las sondas comerciales económicas (10HS, EC-5) tienen CV de 1 a 2 % en medios de referencia. Los SEN0193 de PER (a 3,3 V) y de ABD llegan a dos cifras.
3. **El resultado depende del diseño.** GEN no halló diferencias con 9 unidades, mientras que KUL, PER y ABD sí las hallaron. Influyen la potencia de la prueba, el número de unidades, la textura y lo que se usa como réplica. Una ausencia de significancia en un lote **no** autoriza a omitir la verificación en otro lote (criterio editorial).

**El caso de la tensión de alimentación (PER).** PER atribuye la menor dispersión a 5,0 V a una mayor estabilidad (p. 267) y recomienda esa tensión (p. 268). La comparación, sin embargo, mezcla tres factores: 6 unidades frente a 3, dos suelos frente a uno y dos tensiones. **Criterio editorial:** la evidencia sugiere alimentar a 5 V (dentro del rango del regulador) y leer la salida con un ADC adecuado, pero no basta para cuantificar el efecto de la tensión por sí sola. El SEN0193 admite de 3,3 a 5,5 V (ABD, p. 5).

**Reanálisis de ABD.** La Tabla 1 de ABD permite repetir el análisis con las Ecs. 11.3 a 11.6 (módulo de la sección 11.3.4):

| GWC (%) | F | $p$ | $\hat\sigma_u$ (cuentas) | $\sqrt{CM_w}$ (cuentas) | Fracción entre sondas |
|---|---|---|---|---|---|
| 5 | 67,49 | 2,7·10⁻¹⁵ | 172,3 | 36,6 | 95,7 % |
| 10 | 17,90 | 5,7·10⁻⁹ | 180,7 | 76,1 | 84,9 % |
| 20 | 9,85 | 1,9·10⁻⁶ | 132,5 | 77,2 | 74,7 % |
| 30 | 31,93 | 1,2·10⁻¹¹ | 139,8 | 43,5 | 91,2 % |
| 40 | 244,75 | 7,5·10⁻²² | 195,4 | 21,7 | 98,8 % |

- Aun con réplicas de suelo, que incluyen el empaque, entre el 75 % y el 99 % de la varianza es atribuible a las sondas. El orden de magnitud coincide con el 58–76 % de KUL.
- La calibración de ABD tiene una pendiente de −0,025 puntos de humedad gravimétrica por cuenta (p. 11). Con ella, $\hat\sigma_u$ = 195,4 cuentas a 40 % equivale a 4,9 puntos de humedad gravimétrica. Con la $D_s$ = 1,1 g/cm³ declarada (p. 7), son **0,054 m³/m³**: casi la ventana completa entre capacidad de campo y umbral del franco del tomate (0,0552 m³/m³).

### 11.2.4 Rechazo de atípicas y normalización en dos puntos

**Puntuación $z$ robusta.** La media y la DE se contaminan con las propias atípicas que se buscan. Por eso se usan la mediana y la desviación absoluta mediana (MAD):

$$
z_i = \frac{x_i - \operatorname{med}(x)}{1{,}4826\;\operatorname{med}\left(|x - \operatorname{med}(x)|\right)} \tag{11.7}
$$

donde:

- $\operatorname{med}$ es la mediana del lote;
- el factor 1,4826 hace que el denominador estime la DE si los datos son normales.

**Criterio editorial:** se rechaza la unidad con $|z_i| > 3{,}5$ en cualquiera de los dos medios de referencia o en el intervalo entre ambos. El umbral es convencional; un lote pequeño (menos de 8 unidades) no permite aplicarlo con confianza.

Aplicado a las medias de ABD en los extremos, este criterio rechaza tres de las 12 sondas:

- sonda 12: $z$ = −8,5 a 5 % y −10,9 a 40 %;
- sonda 2: $z$ = −12,2 a 40 %;
- sonda 11: $z$ = −14,3 a 40 %.

Sin ellas, el CV entre sondas cae de 6,75–16,00 % a **1,90–6,07 %**.

**Índice de dos puntos.** A cada unidad aceptada se le miden dos referencias: un extremo seco $x_{s,i}$ y uno húmedo $x_{h,i}$. En la práctica pueden ser el aire y el agua, como en la recomendación del fabricante del SEN0193 (GEN, p. 3; capítulo 8), o dos estados del propio suelo. Su lectura se normaliza así:

$$
s_i = \frac{x_{s,i} - x_i}{x_{s,i} - x_{h,i}} \tag{11.8}
$$

donde:

- $s_i$ es adimensional: vale 0 en la referencia seca y 1 en la húmeda;
- $x_i$ es la lectura bruta de la unidad $i$.

La forma de la Ec. 11.8 corresponde a un sensor cuya salida baja al humedecerse. Si la salida sube, se invierte el signo de numerador y denominador.

Después se ajusta **una sola** curva $\theta = f(s)$ para todo el lote, con los datos de pocas unidades calibradas según el capítulo 10. La normalización absorbe el desplazamiento y la ganancia de cada unidad, que es justamente lo que explica la dispersión de la sección 11.2.3. Es la versión simplificada de la calibración en dos pasos de ROS y DN:

- **Paso 1:** relacionar la respuesta de cada unidad con la permitividad usando medios de permitividad conocida.
- **Paso 2:** relacionar la permitividad con la humedad para el suelo concreto, usando solo un subconjunto de unidades (ROS, p. 1; DN, p. 1).

DN usa en el paso 1 el modelo de respuesta del sensor

$$
K_a = \gamma_{DN} + \frac{1}{\alpha_{DN} + \beta_{DN}/\nu} \tag{11.9}
$$

donde:

- $K_a$ es la permitividad aparente;
- $\nu$ es la respuesta del sensor (V);
- $\alpha_{DN}$, $\beta_{DN}$ y $\gamma_{DN}$ son los parámetros ajustados por unidad (DN, Ec. 2, p. 4).

Con tres parámetros por unidad hacen falta al menos tres medios de referencia; DN usó cinco. El índice de dos puntos de la Ec. 11.8 es la variante lineal con dos medios, la única al alcance de un taller sin líquidos patrón (criterio editorial).

**¿Cuánto se gana?** El módulo de la sección 11.3.4 compara tres estrategias sobre los datos de ABD. Evalúa en los niveles intermedios (10, 20 y 30 %) para que los extremos usados en la normalización no se evalúen a sí mismos:

- **universal:** una recta para todo el lote, ajustada dejando fuera la sonda evaluada;
- **específica:** una recta por sonda, ajustada dejando fuera la réplica evaluada;
- **dos puntos:** una recta universal sobre el índice $s$ de la Ec. 11.8, con los extremos de 5 % y 40 % de cada sonda.

| Lote | Universal | Específica | Dos puntos |
|---|---|---|---|
| 12 sondas (RMSE, % grav.) | 4,60 | 2,91 | 3,28 |
| 12 sondas (≈ m³/m³, $D_s$ = 1,1) | 0,051 | 0,032 | 0,036 |
| 9 sondas, sin las atípicas (% grav.) | 2,94 | 2,62 | 2,67 |
| 9 sondas (≈ m³/m³) | 0,032 | 0,029 | 0,029 |

Lectura:

1. Rechazar las atípicas es la medida de mayor rendimiento: baja el RMSE universal de 4,60 a 2,94.
2. Con el lote depurado, la normalización en dos puntos queda a 0,05 puntos de la calibración específica, con mucho menos trabajo.
3. Con el lote depurado, ninguna estrategia baja de unos 2,6 puntos. Ese piso lo marca la variabilidad entre réplicas de suelo (empaque), no la sonda: ninguna estrategia de calibración de unidades lo reduce.

Esto refina la regla del capítulo 10: **verificar cada unidad en dos puntos y rechazar las atípicas captura casi toda la ganancia de calibrar cada unidad** (criterio editorial basado en este reanálisis, con un solo suelo y un solo modelo de sensor).

### 11.2.5 Temperatura: dos mecanismos de signo opuesto

**Mecanismo 1: el agua libre.** La permitividad del agua baja con la temperatura (Ec. 9.7; MAN, Ec. 3, p. 13). SOL la cifra en cerca de 0,5 % por °C (p. 22) y AN2 también (p. 3). Si la curva de calibración supone $\varepsilon_w(T_{\text{cal}})$ y el suelo está a $T$, el modelo de mezcla da un sesgo:

$$
\Delta\theta_{\text{libre}}(T) = \theta_{9.4}\!\left[\varepsilon_{9.3}\big(\theta,\varepsilon_w(T)\big),\;\varepsilon_w(T_{\text{cal}})\right] - \theta \tag{11.10}
$$

donde:

- $\varepsilon_{9.3}$ es la permitividad aparente del suelo calculada con la Ec. 9.3 y el agua a la temperatura real;
- $\theta_{9.4}$ es la humedad que devuelve la Ec. 9.4 si se supone el agua a la temperatura de calibración.

En el franco del tomate ($v_s$ = 1,316/2,65 = 0,497; $\varepsilon_s$ = 5; $\beta$ = 0,5), con $\theta$ = 0,20 y $T_{\text{cal}}$ = 20 °C, el módulo da:

- **+0,0051** m³/m³ a 10 °C;
- **−0,0052** a 30 °C;
- **−0,0106** a 40 °C.

Es decir, unos −0,0005 m³/m³ por °C. AN2 (p. 3) lo confirma por otra vía: un error del 8,5 % en $\varepsilon_w$ produce 1 % de error en $\theta$ a 20 % de humedad, y ±20 °C solo producen ±1,2 %. Con la Ec. 9.7, $\varepsilon_w$ cae un 9,2 % entre 20 y 40 °C.

**Mecanismo 2: la conductividad y el agua ligada.** TCOR (p. 1) explica que la permitividad del suelo tiene una parte real $\varepsilon'$, que disminuye con la temperatura, y una imaginaria $\varepsilon''$, ligada a la conducción, que aumenta con ella. Según cuál domine, la humedad medida baja, sube o no cambia. Concluye que "it is impossible to determine a generic correction factor for temperature that can be applied to all soils". ADLA (p. 18) añade otra causa del efecto positivo en suelos finos: la liberación de agua ligada a las arcillas al calentarse.

**Evidencia cuantitativa de $k_T$:**

| Fuente | Sensor y medio | Dato publicado | $k_T$ (m³/m³ por °C) |
|---|---|---|---|
| FAQ (p. 2) | Familia ECH2O | "0.003 m³ m⁻³ per degree C maximum, with typical of ~0.001" | máx. 0,003; típico 0,001 |
| KIZ (resumen) | ECH2O-TE, 70 MHz | 10 °C de cambio afectan $\theta$ en cerca de 0,02 cm³/cm³ | ≈ 0,002 (en módulo) |
| ADLA (p. 19) | SMEC300, franco limoso, $\theta$ = 9,36 % | +9,34 % de VWC para +36,8 °C | +0,0025 |
| ADLA (p. 19) | SM100, $\theta$ = 7,63 % | +7 % para +30 °C | +0,0023 |
| ADLA (p. 19) | SM100, $\theta$ = 18,38 % | +2,99 % para +30 °C | +0,0010 |
| TCOR (p. 11) | Ejemplo de campo con un ECH2O | $C_1$ = 0,9655; $C_2$ = −5,621·10⁻⁴ por °C (Ec. 11.12) | ≈ +0,0006 (= $-C_2/C_1$) |
| AN2 (p. 3) y Ec. 11.10 | Solo agua libre | −0,5 %/°C en $\varepsilon_w$ | ≈ −0,0005 |
| ZHU (resumen) | Siete sensores TDR y FDR | "0.21 m³/m³" por °C en franco limoso (véase la errata 6) | `[VERIFICAR EN FUENTE: unidades del cambio medio de θ por °C en el resumen de ZHU; 0,21 m³/m³ por °C es físicamente imposible]` |

Lectura:

- Los valores empíricos son de 2 a 5 veces mayores que el efecto del agua libre y, en los suelos finos de ADLA, de signo **opuesto**. Calcular la corrección con la Ec. 9.7 puede empeorar el dato.
- Por eso SOL (p. 22) deja la permitividad sin corregir: "Not correcting the dielectric constant for temperature often gives better water content than correcting it". Si el usuario quiere corregir, propone la forma de la Ec. 11.13 con −0,005 en lugar de 0,019.
- En ADLA, $k_T$ disminuye al aumentar la humedad, en coherencia con un efecto de agua ligada que pesa más en suelo seco.
- **SEN0193:** ninguna fuente obtenida mide su $k_T$ (véase la nota de PER sobre Radi *et al.*, p. 268, cuya fuente no se obtuvo). `[VERIFICAR EN FUENTE: coeficiente térmico del SEN0193 en suelo mineral y en sustrato]`. Hasta medirlo con el protocolo de la sección 11.3.2, el caso de estudio usa el máximo de FAQ como cota.

**De la sensibilidad a la incertidumbre.** Si la temperatura del suelo oscila de forma aproximadamente senoidal con amplitud $A_T$ (°C) alrededor de la temperatura de calibración, el error térmico es $k_T A_T \sin\omega t$. Su desviación estándar es

$$
u_T = \frac{|k_T|\,A_T}{\sqrt 2} \tag{11.11}
$$

donde:

- $u_T$ es la incertidumbre típica térmica (m³/m³);
- $A_T$ es la semiamplitud del ciclo diario a la profundidad del sensor (°C).

La Ec. 11.11 es la varianza de una senoide, $A_T^2/2$: una propiedad matemática, no una ecuación de las fuentes. Si la temperatura media difiere de $T_{\text{cal}}$, aparece además un sesgo $k_T(\bar T - T_{\text{cal}})$.

**Cuándo importa.** Según TCOR (p. 2), un sensor enterrado a más de unos 15 cm, o bajo un dosel cerrado, muestra poca o ninguna sensibilidad apreciable, porque allí la oscilación diaria es pequeña. Las estrategias de corrección se dirigen a sensores en los 15 cm superiores bajo suelo desnudo.

**Corrección por regresión múltiple (TCOR, p. 2):**

$$
\theta_c = C_1\,\hat\theta + C_2\,T + C_3 \tag{11.12}
$$

donde:

- $\theta_c$ es la humedad corregida y $\hat\theta$ la medida (m³/m³);
- $T$ es la temperatura del suelo junto al sensor (°C);
- $C_1$, $C_2$ y $C_3$ son coeficientes empíricos.

Los coeficientes se ajustan con al menos dos (de preferencia tres o más) periodos de 24 h sin lluvia ni riego que cubran el rango de humedad. En cada periodo, la humedad "verdadera" se interpola linealmente entre sus extremos, suponiendo drenaje o evaporación constantes (TCOR, p. 2).

Alternativas sin sensor de temperatura (TCOR, pp. 11–12):

- **una lectura diaria** a una hora cercana al mínimo térmico (el ejemplo usa las 2 AM);
- **un promedio móvil de 24 h**, de 12 h antes a 12 h después.

Ambas borran la dinámica intradiaria. TCOR remite además a un método de calibración con series de campo (Saito *et al.*, 2013; p. 13).

### 11.2.6 Conductividad eléctrica: frecuencia, referencia a 25 °C y agua de poro

**Umbrales de frecuencia (AN2, pp. 4–5; capítulo 9).** El suelo se modela como un condensador en serie con una resistencia; la parte resistiva "adds to the apparent capacitance". El efecto es despreciable hasta cerca de 1 dS/m de CE del agua de poro a 6 MHz, y hasta cerca de 10 dS/m a 70 MHz.

KIZ (resumen) es coherente con esto: a 70 MHz, una sola curva sirvió para varios suelos minerales, con un error de cerca del 2 % en $\theta$ hasta unos 12 dS/m de CE de la solución.

El SEN0193 opera a 870 kHz (capítulo 8), **por debajo de ambos umbrales**. No hay en `fuentes/` una medida de su sesgo en función de la CE: `[VERIFICAR EN FUENTE: sensibilidad del SEN0193 a la CE del agua de poro]`.

**Criterio editorial:** en fertirriego, calibrar el SEN0193 humedeciendo el suelo con la **solución nutritiva de trabajo**, no con agua destilada, y repetir la verificación si cambia la receta.

**Evidencia con sensores de baja frecuencia (ADLA, pp. 8 y 19).** ADLA humedeció suelo con agua salinizada con KCl a 1,70, 3,02, 6,32 y 9,69 mS/cm (1 mS/cm = 1 dS/m). La concordancia entre humedad calibrada y real dio $R^2$ = 0,85 para el SM100 y 0,79 para el SMEC300, frente a 0,63 y 0,13 de los resistivos.

**CE referida a 25 °C (SOL, Ec. 11, p. 22).** La conductividad de las soluciones iónicas aumenta cerca de 2 % por °C. Se refiere a 25 °C con

$$
EC_{25} = \frac{EC_T}{1 + 0{,}019\,(T - 25)} \tag{11.13}
$$

donde:

- $EC_T$ es la CE medida a la temperatura $T$ (dS/m);
- $EC_{25}$ es la CE equivalente a 25 °C (dS/m).

Ejemplo: 1,20 dS/m medidos a 15 °C equivalen a 1,481 dS/m a 25 °C.

**CE del agua de poro (Hilhorst, según MAN, Ec. 2, p. 13):**

$$
EC_p = \frac{\varepsilon_p\,EC_b}{\varepsilon_b - \varepsilon_{EC_b=0}} \tag{11.14}
$$

donde:

- $EC_p$ es la CE del agua de poro y $EC_b$ la del suelo en conjunto (dS/m);
- $\varepsilon_p$ es la permitividad del agua de poro, dada por la Ec. 9.7;
- $\varepsilon_b$ es la permitividad del suelo;
- $\varepsilon_{EC_b=0}$ es un término de desplazamiento empírico: 4,1 según Hilhorst y 6 según METER.

Con $EC_b$ = 0,5 dS/m, $\varepsilon_b$ = 20 y 25 °C se obtienen 2,467 dS/m (desplazamiento 4,1) o 2,802 dS/m (desplazamiento 6). La elección del desplazamiento cambia el resultado un 14 %. Este es el valor que debe compararse con los umbrales de AN2, porque estos se refieren al agua de poro.

**Contaminación de los electrodos de CE (MAN, p. 16).** La grasa de los dedos en los tornillos del 5TE introduce un error del 1 % en suelo de CE baja ($R_{\text{total}}$ = 101 Ω) y del 25 % en suelo de CE alta ($R_{\text{total}}$ = 5 Ω). Por eso la calibración de fábrica no es válida por encima de 8 dS/m sin limpieza ni calibración del usuario. **Criterio editorial:** manipular las sondas por el cuerpo, limpiar los electrodos antes de la verificación de recepción y anotar quién y cómo las instaló.

### 11.2.7 Presupuesto de incertidumbre y tolerancia agronómica

Con términos independientes, la GUM (capítulo 5) combina las incertidumbres típicas en cuadratura:

$$
u_c(\hat\theta) = \sqrt{u_{\text{cal}}^2 + u_u^2 + u_T^2 + u_{EC}^2 + u_{\text{res}}^2} \tag{11.15}
$$

$$
U_{95} = k\,u_c \tag{11.16}
$$

donde:

- $u_{\text{cal}}$ es el RMSE de validación cruzada de la curva. Si se valida dejando fuera **unidades** completas, ya incluye la dispersión entre unidades y $u_u$ no se suma aparte;
- $u_u$ es la dispersión residual entre unidades: $\hat\sigma_u$ en m³/m³ si se usa una curva universal sin normalizar;
- $u_T$ viene de la Ec. 11.11;
- $u_{EC}$ es el sesgo por CE. Se deja fuera **solo** si la calibración se hizo con la CE de trabajo o si la frecuencia del sensor la tolera; en otro caso no puede omitirse;
- $u_{\text{res}} = \delta_{\text{res}}/\sqrt{12}$ viene de la resolución $\delta_{\text{res}}$ (m³/m³ por cuenta), con distribución rectangular;
- $k$ = 2 es el factor de cobertura habitual (capítulo 5).

**Traducción a decisión de riego.** El agotamiento de la zona radical es $D_r = 1000\,Z_r(\theta_{FC} - \theta)$ (capítulo 6), así que una incertidumbre en $\theta$ se traduce en $1000\,Z_r\,U_{95}$ milímetros. Se propone (criterio editorial) que el sesgo sostenido de una sonda no consuma más del 10 % del agua fácilmente disponible:

$$
\delta_{\max} = f_\delta\,\frac{RAW}{1000\,Z_r}, \qquad f_\delta = 0{,}10 \tag{11.17}
$$

donde:

- $\delta_{\max}$ es el sesgo máximo admisible (m³/m³);
- $RAW$ es el agua fácilmente disponible (mm);
- $Z_r$ es la profundidad radical (m).

En el franco del tomate, $\delta_{\max}$ = 0,1 × 33,1/600 = **0,0055 m³/m³**.

---

## 11.3 Implementación práctica

### 11.3.1 Protocolo de recepción de un lote

1. **Preparar.** Alimentar todas las unidades con la misma fuente y la misma tensión; de preferencia 5 V, siguiendo a PER (p. 268). Leerlas con el mismo ADC y el mismo cableado que se usará en campo. Limpiar las superficies sensibles y no tocarlas con los dedos (MAN, p. 16).
2. **Elegir referencias.** Usar aire y agua (como el fabricante del SEN0193) o, mejor, dos estados del suelo de destino (seco al aire y casi saturado), empacados a la densidad de campo (capítulo 10). Registrar la temperatura, porque DN midió a 25 °C y PER a 24–26 °C. Si se usa agua, usar la del riego y anotar su CE.
3. **Medir.** Tomar al menos 20 lecturas por unidad y referencia, como en PER (p. 267). Anotar la media y la DE de repetibilidad.
4. **Comprobar que la dispersión supera al ruido.** Calcular $\hat\sigma_u$ y $\sqrt{CM_w}$ (Ecs. 11.3 a 11.6). Si $\hat\sigma_u$ no supera claramente al ruido, una curva universal es defendible (como en GEN).
5. **Rechazar atípicas.** Calcular $z$ robusto (Ec. 11.7) en la referencia seca, en la húmeda y en el intervalo entre ambas. Rechazar si $|z| > 3{,}5$ (criterio editorial).
6. **Guardar los extremos.** Archivar $x_{s,i}$ y $x_{h,i}$ de cada unidad aceptada, junto a su número de serie, para la Ec. 11.8 y para la vigilancia posterior.
7. **Calibrar un subconjunto.** Calibrar al menos 3 unidades aceptadas en el suelo de destino con el protocolo del capítulo 10. Ajustar $\theta = f(s)$ y validar **dejando fuera una unidad**: ese RMSE es $u_{\text{cal}}$.

### 11.3.2 Protocolo de caracterización térmica

1. Instalar una sonda de humedad junto a un sensor de temperatura del suelo a la profundidad de trabajo.
2. Elegir al menos dos, y de preferencia tres o más, periodos de 24 h sin lluvia ni riego, con temperaturas similares al inicio y al final, que cubran humedades distintas (TCOR, p. 2).
3. En cada periodo, interpolar la humedad linealmente entre los extremos y ajustar la Ec. 11.12 con todos los periodos juntos.
4. Estimar $k_T \approx -C_2/C_1$ y la amplitud $A_T$ a esa profundidad. Calcular $u_T$ antes (Ec. 11.11 con $k_T$) y después de la corrección (con el residuo).
5. Si el sensor está a más de unos 15 cm o bajo dosel cerrado (TCOR, p. 2), documentar la amplitud medida. Si es pequeña, no corregir y declarar $u_T$ con esa amplitud.

### 11.3.3 Protocolo de vigilancia y recalibración en servicio

NIDIS recomienda calibrar en campo con muestras de al menos 5 puntos alrededor de los sensores, del mismo suelo, en 6 a 10 fechas con humedades distintas, de preferencia repartidas en varias estaciones (p. 40). También propone verificaciones posteriores a la instalación repartidas a lo largo de estaciones y años, porque la respuesta del sensor varía con la temperatura y el área mojada (pp. 40–41).

Sobre esa base se proponen estas reglas (criterio editorial):

1. **Campañas.** En cada campaña, tomar al menos 5 cilindros gravimétricos alrededor de la sonda (capítulo 5) y calcular el residuo medio $e = \bar\theta_{\text{grav}} - \hat\theta$. Repetir al inicio de cada ciclo de cultivo y cuando cambien el sustrato, la fertilización o la instalación.
2. **Fuera de control.** Si $|e| > 3\,u_c$, revisar la instalación (contacto, bolsas de aire, raíces, daño mecánico) antes de cualquier recálculo.
3. **Deriva sostenida.** Si dos campañas seguidas superan $\delta_{\max}$ (Ec. 11.17) con el mismo signo, recalibrar la unidad: nuevos extremos de la Ec. 11.8 o nueva curva.
4. **Rechazo en servicio.** Retirar la unidad si, tras recalibrarla, el residuo vuelve a superar $\delta_{\max}$ en la campaña siguiente, o si sus extremos de referencia se alejan de los de recepción más de 3,5 desviaciones robustas del lote.
5. **Documentar.** Registrar cada recalibración: fecha, extremos, coeficientes, campañas que la motivaron y responsable. NIDIS (p. 37, capítulo 10) exige documentar la calibración.

### 11.3.4 Módulo Python

El módulo reúne los datos de ABD, el ANOVA, las estrategias de calibración, las sensibilidades térmicas, las correcciones de CE, el presupuesto y los criterios de vigilancia. Requiere `numpy` y `scipy`.

```python
"""cap11_incertidumbre.py - Dispersion entre unidades, temperatura,
conductividad electrica, presupuesto de incertidumbre y criterios de
rechazo/recalibracion de sondas capacitivas (capitulo 11)."""
import numpy as np
from scipy import stats

# ---------------------------------------------------------------------------
# 1. Datos publicados: Abdelmoneim et al. (2025), Tabla 1 (pp. 9-11).
#    12 SEN0193, ADC de 12 bits (ESP32), 5 humedades gravimetricas (%),
#    3 replicas (muestras de suelo distintas) por sonda y nivel.
# ---------------------------------------------------------------------------
GWC = np.array([5.0, 10.0, 20.0, 30.0, 40.0])
LECTURAS = {
    1: [(2509, 2544, 2469), (2320, 2238, 2241), (1922, 1845, 1856), (1407, 1419, 1456), (1339, 1343, 1343)],
    2: [(2336, 2336, 2295), (1963, 2070, 1968), (1953, 1905, 1818), (1524, 1567, 1393), (895, 937, 957)],
    3: [(2497, 2465, 2511), (2271, 2227, 2293), (1857, 1821, 1808), (1462, 1473, 1354), (1330, 1338, 1339)],
    4: [(2340, 2429, 2378), (2150, 2194, 2180), (1827, 1969, 2032), (1410, 1424, 1447), (1296, 1303, 1269)],
    5: [(2525, 2495, 2497), (2291, 2434, 2320), (2033, 1858, 1713), (1477, 1497, 1424), (1339, 1344, 1346)],
    6: [(2549, 2554, 2525), (2325, 2201, 2342), (2053, 2015, 1845), (1478, 1472, 1477), (1339, 1334, 1327)],
    7: [(2535, 2518, 2539), (2257, 2244, 2285), (1895, 1833, 1842), (1521, 1561, 1535), (1321, 1376, 1385)],
    8: [(2530, 2502, 2624), (2371, 2379, 2191), (1931, 2032, 1934), (1589, 1575, 1584), (1362, 1376, 1348)],
    9: [(2667, 2587, 2669), (2462, 2416, 2217), (2083, 2173, 2079), (1626, 1574, 1511), (1397, 1403, 1395)],
    10: [(2554, 2495, 2587), (2309, 2286, 2184), (1876, 1919, 1874), (1575, 1471, 1495), (1295, 1384, 1378)],
    11: [(2353, 2347, 2369), (2039, 1951, 1872), (1839, 1958, 1968), (1178, 1168, 1218), (855, 863, 857)],
    12: [(2032, 1963, 1939), (1776, 1850, 1649), (1551, 1523, 1456), (1139, 1103, 1126), (976, 989, 953)],
}
X = np.array([LECTURAS[i] for i in sorted(LECTURAS)], dtype=float)  # (sonda, nivel, replica)


def estadisticos_lote(X):
    """Media, DE y CV (%) entre sondas para cada nivel y replica (Ecs. 11.1-11.2)."""
    m = X.mean(axis=0)
    s = X.std(axis=0, ddof=1)
    return m, s, 100.0 * s / m


def componentes_varianza(Y):
    """ANOVA de un factor (sondas) con n replicas por sonda (Ecs. 11.3-11.6).
    Y: matriz (k sondas, n replicas). Devuelve CM, F, p y componentes."""
    k, n = Y.shape
    mi, gm = Y.mean(axis=1), Y.mean()
    cmb = n * ((mi - gm) ** 2).sum() / (k - 1)
    cmw = ((Y - mi[:, None]) ** 2).sum() / (k * (n - 1))
    F = cmb / cmw
    p = stats.f.sf(F, k - 1, k * (n - 1))
    s2u = max((cmb - cmw) / n, 0.0)
    return dict(CMb=cmb, CMw=cmw, F=F, p=p, s_u=np.sqrt(s2u), s_e=np.sqrt(cmw),
                frac_u=100.0 * s2u / (s2u + cmw))


def z_robusto(v):
    """Puntuacion z robusta con mediana y MAD escalada (Ec. 11.7)."""
    v = np.asarray(v, float)
    med = np.median(v)
    mad = 1.4826 * np.median(np.abs(v - med))
    return (v - med) / mad


def _ajuste(x, y):
    return np.polyfit(np.ravel(x), np.ravel(y), 1)


def rmse(e):
    e = np.asarray(e, float)
    return float(np.sqrt(np.mean(e ** 2)))


def indice_dos_puntos(x, x_seco, x_humedo):
    """Indice normalizado de dos puntos: 0 en el extremo seco, 1 en el humedo (Ec. 11.8)."""
    return (x_seco - x) / (x_seco - x_humedo)


def comparar_estrategias(X, sondas, niveles_eval=(1, 2, 3)):
    """RMSE (puntos de humedad gravimetrica, %) en niveles intermedios para:
    universal (deja una sonda fuera), especifica (deja una replica fuera) y
    universal sobre indice de dos puntos (extremos 5 y 40 % de cada sonda)."""
    k, L, n = X.shape
    ev = list(niveles_eval)
    eu, es, e2 = [], [], []
    for j in sondas:
        tr = [i for i in sondas if i != j]
        a, b = _ajuste(X[tr].transpose(0, 2, 1).reshape(-1, L), np.tile(GWC, (len(tr) * n, 1)))
        eu += list((a * X[j][ev] + b - GWC[ev, None]).ravel())
        for r in range(n):
            o = [q for q in range(n) if q != r]
            a2, b2 = _ajuste(X[j][:, o].T, np.tile(GWC, (n - 1, 1)))
            es += list(a2 * X[j][ev, r] + b2 - GWC[ev])
        S = lambda i, x: indice_dos_puntos(x, X[i, 0].mean(), X[i, -1].mean())
        xs = np.concatenate([S(i, X[i]).T.ravel() for i in tr])
        c = np.polyfit(xs, np.tile(GWC, len(tr) * n), 1)
        e2 += list((np.polyval(c, S(j, X[j][ev])) - GWC[ev, None]).ravel())
    return rmse(eu), rmse(es), rmse(e2)


# Pereira et al. (2022), Tabla 4 (p. 267): (condicion, gl_b, SC_b, gl_r, SC_r, F publicado,
# CV publicado %, media de Vout en V, p. 267)
PEREIRA_T4 = [("3,3 V aire", 5, 1.0644, 114, 0.0283, 858.0, 3.27, 2.92),
              ("3,3 V agua", 5, 10.5880, 114, 0.0020, 158302.0, 17.84, 1.67),
              ("5,0 V aire", 2, 0.00331, 57, 0.00059, 159.9, 0.21, 3.78),
              ("5,0 V agua", 2, 0.08275, 57, 0.00037, 6289.0, 1.54, 2.34)]


def verificar_anova_pereira():
    """Recalcula F y el CV total (todas las lecturas) de la Tabla 4 de Pereira."""
    out = []
    for nom, gb, scb, gr, scr, F_pub, cv_pub, media in PEREIRA_T4:
        F = (scb / gb) / (scr / gr)
        cv = 100 * np.sqrt((scb + scr) / (gb + gr)) / media
        out.append((nom, F, F_pub, cv, cv_pub))
    return out


# ---------------------------------------------------------------------------
# 2. Temperatura
# ---------------------------------------------------------------------------
def eps_agua(T):
    """Ec. 9.7 (MAN, Ec. 3, p. 13): permitividad del agua libre."""
    return 80.3 - 0.37 * (T - 20.0)


def eps_mezcla(theta, v_s, eps_s, eps_w, beta=0.5):
    """Ec. 9.3 (SOL, Ec. 12): modelo de mezcla."""
    return (theta * eps_w ** beta + v_s * eps_s ** beta + (1 - theta - v_s) * 1.0) ** (1 / beta)


def theta_mezcla(eps_b, v_s, eps_s, eps_w, beta=0.5):
    """Ec. 9.4 (SOL, Ec. 13 con el signo corregido)."""
    return (eps_b ** beta - v_s * (eps_s ** beta - 1.0) - 1.0) / (eps_w ** beta - 1.0)


def sesgo_agua_libre(theta, T, v_s, eps_s, T_cal=20.0):
    """Sesgo de theta si el suelo esta a T y la curva supone eps_w(T_cal) (Ec. 11.10)."""
    eb = eps_mezcla(theta, v_s, eps_s, eps_agua(T))
    return theta_mezcla(eb, v_s, eps_s, eps_agua(T_cal)) - theta


def u_temperatura(k_T, amplitud):
    """Ec. 11.11: DE de un ciclo senoidal de amplitud A por la sensibilidad k_T."""
    return abs(k_T) * amplitud / np.sqrt(2.0)


def ajustar_correccion_termica(theta_med, T, theta_ref):
    """Regresion multiple de F39: theta_c = C1*theta_m + C2*T + C3 (Ec. 11.12)."""
    A = np.column_stack([theta_med, T, np.ones_like(T)])
    c, *_ = np.linalg.lstsq(A, theta_ref, rcond=None)
    return c


# ---------------------------------------------------------------------------
# 3. Conductividad electrica
# ---------------------------------------------------------------------------
def sigma25(sigma_T, T, a=0.019):
    """SOL, Ec. 11 (p. 22): CE referida a 25 grados C (Ec. 11.13)."""
    return sigma_T / (1.0 + a * (T - 25.0))


def ce_poro(sigma_b, eps_b, T, eps_off=4.1):
    """Hilhorst segun MAN, Ec. 2 (p. 13): CE del agua de poro (Ec. 11.14)."""
    return eps_agua(T) * sigma_b / (eps_b - eps_off)


def riesgo_ce(f_MHz, ce_poro_dSm):
    """Umbrales de AN2 (pp. 4-5): ~1 dS/m a 6 MHz y ~10 dS/m a 70 MHz."""
    if f_MHz >= 70:
        lim = 10.0
    elif f_MHz >= 6:
        lim = 1.0
    else:
        return "fuera de los umbrales publicados: calibrar con la CE de trabajo"
    return "despreciable" if ce_poro_dSm <= lim else "significativo"


# ---------------------------------------------------------------------------
# 4. Presupuesto de incertidumbre (GUM; capitulo 5)
# ---------------------------------------------------------------------------
def presupuesto(terminos, k=2.0):
    """terminos: dict nombre -> u (m3/m3). Devuelve u_c, U y aportes (%) (Ecs. 11.15-11.16)."""
    u = np.array(list(terminos.values()), float)
    uc = float(np.sqrt((u ** 2).sum()))
    aporte = {n: 100.0 * v ** 2 / uc ** 2 for n, v in terminos.items()}
    return uc, k * uc, aporte


# ---------------------------------------------------------------------------
# 5. Criterios de aceptacion y recalibracion (criterio editorial)
# ---------------------------------------------------------------------------
def tolerancia_sesgo(RAW_mm, Zr_m, fraccion=0.10):
    """Sesgo maximo admisible en theta: fraccion de RAW (Ec. 11.17)."""
    return fraccion * RAW_mm / (1000.0 * Zr_m)


def revisar_campanas(residuos, s_campana, tol):
    """Residuos medios por campana (theta_grav - theta_sonda). Accion si
    |e| > 3 s_campana, o si dos campanas seguidas superan tol con el mismo signo."""
    acciones = []
    for i, e in enumerate(residuos):
        if abs(e) > 3 * s_campana:
            acciones.append((i + 1, "fuera de control (>3s)"))
        elif i > 0 and abs(e) > tol and abs(residuos[i - 1]) > tol and np.sign(e) == np.sign(residuos[i - 1]):
            acciones.append((i + 1, "deriva sostenida (>tol dos veces)"))
    return acciones


if __name__ == "__main__":
    m, s, cv = estadisticos_lote(X)
    print("1) Tabla 2 de Abdelmoneim recalculada desde la Tabla 1")
    for j, g in enumerate(GWC):
        print(f"   GWC {g:4.0f} %: media {m[j].round(2)}  DE {s[j].round(2)}  CV {cv[j].round(2)}")
    print("2) ANOVA por nivel (12 sondas x 3 replicas)")
    for j, g in enumerate(GWC):
        r = componentes_varianza(X[:, j, :])
        print(f"   GWC {g:4.0f} %: F = {r['F']:7.2f}  p = {r['p']:.1e}  s_u = {r['s_u']:6.1f}  "
              f"s_e = {r['s_e']:5.1f} cuentas  sondas = {r['frac_u']:5.1f} %")
    a, b = _ajuste(X.mean(axis=2), np.tile(GWC, (12, 1)))
    a1, b1 = _ajuste(X.transpose(0, 2, 1).reshape(-1, 5), np.tile(GWC, (36, 1)))
    print(f"3) Calibracion universal: medias por sonda a = {a:.5f}, b = {b:.3f}; "
          f"180 lecturas a = {a1:.5f}, b = {b1:.3f}")
    for r in range(3):
        e = -0.025 * X[:, :, r].ravel() + 66.967 - np.tile(GWC, 12)
        print(f"   replica {r + 1}: RMSE con coeficientes publicados = {rmse(e):.2f} %")
    z5, z40 = z_robusto(X[:, 0].mean(1)), z_robusto(X[:, -1].mean(1))
    print("4) z robusto en 5 %:", z5.round(1))
    print("   z robusto en 40 %:", z40.round(1))
    rech = [i + 1 for i in range(12) if max(abs(z5[i]), abs(z40[i])) > 3.5]
    ok = [i for i in range(12) if i + 1 not in rech]
    print("   sondas rechazadas (|z| > 3,5):", rech)
    _, _, cv9 = estadisticos_lote(X[ok])
    print(f"   CV sin rechazadas: {cv9.min():.2f} a {cv9.max():.2f} %")
    for nom, idx in (("12 sondas", range(12)), ("9 sondas", ok)):
        u, e, d = comparar_estrategias(X, list(idx))
        print(f"5) {nom}: RMSE universal {u:.2f} | especifica {e:.2f} | dos puntos {d:.2f} (% grav.)")
    print("5b) Pereira, Tabla 4: F recalculado y CV total")
    for nom, F, Fp, cv, cvp in verificar_anova_pereira():
        print(f"   {nom}: F = {F:9.1f} (publicado {Fp:9.1f}); CV total = {cv:5.2f} % (publicado {cvp} %)")
    print("6) Temperatura")
    for nom, dth, dT, th in (("SMEC300", 9.34, 36.8, 9.36), ("SM100", 7.0, 30, 7.63), ("SM100", 2.99, 30, 18.38)):
        print(f"   ADLA {nom} theta {th} %: k_T = {dth / dT / 100:.5f} m3/m3 por grado C")
    print(f"   Kizito (resumen): 0,02/10 = {0.02 / 10:.4f} m3/m3 por grado C")
    print(f"   F39 ejemplo: -C2/C1 = {5.621e-4 / 0.9655:.6f} m3/m3 por grado C")
    print(f"   AN2: 10 % de eps_w -> {1.0 * 10 / 8.5:.2f} % de theta en 20 %")
    v_s = 1.316 / 2.65
    for T in (10.0, 30.0, 40.0):
        print(f"   agua libre, franco del tomate, theta 0,20, T = {T:.0f}: sesgo = "
              f"{sesgo_agua_libre(0.20, T, v_s, 5.0):+.4f} m3/m3")
    print(f"   eps_w(20) = {eps_agua(20):.2f}; eps_w(40) = {eps_agua(40):.2f} ({100 * (eps_agua(40) / eps_agua(20) - 1):.1f} %)")
    print("7) Conductividad")
    print(f"   sigma25(1,20 dS/m a 15 C) = {sigma25(1.2, 15):.3f} dS/m")
    print(f"   CE de poro (sigma_b 0,5; eps_b 20; 25 C): offset 4,1 -> {ce_poro(0.5, 20, 25):.3f}; "
          f"offset 6 -> {ce_poro(0.5, 20, 25, 6.0):.3f} dS/m")
    for f, c in ((70, 3.0), (6, 3.0), (0.87, 3.0)):
        print(f"   {f} MHz con CE de poro {c} dS/m: {riesgo_ce(f, c)}")
```

**Salida (resumen):**

```text
1) Tabla 2 de Abdelmoneim recalculada desde la Tabla 1
   GWC    5 %: media [2452.25 2436.25 2450.17]  DE [165.64 167.6  193.94]  CV [6.75 6.88 7.92]
   GWC   10 %: media [2211.17 2207.5  2145.17]  DE [195.22 177.28 209.34]  CV [8.83 8.03 9.76]
   GWC   20 %: media [1901.67 1904.25 1852.08]  DE [138.86 156.99 160.68]  CV [7.3  8.24 8.68]
   GWC   30 %: media [1448.83 1442.   1418.33]  DE [151.43 154.18 131.98]  CV [10.45 10.69  9.31]
   GWC   40 %: media [1228.67 1249.17 1241.42]  DE [196.6  196.34 196.55]  CV [16.   15.72 15.83]
2) ANOVA por nivel (12 sondas x 3 replicas)
   GWC    5 %: F =   67.49  p = 2.7e-15  s_u =  172.3  s_e =  36.6 cuentas  sondas =  95.7 %
   GWC   10 %: F =   17.90  p = 5.7e-09  s_u =  180.7  s_e =  76.1 cuentas  sondas =  84.9 %
   GWC   20 %: F =    9.85  p = 1.9e-06  s_u =  132.5  s_e =  77.2 cuentas  sondas =  74.7 %
   GWC   30 %: F =   31.93  p = 1.2e-11  s_u =  139.8  s_e =  43.5 cuentas  sondas =  91.2 %
   GWC   40 %: F =  244.75  p = 7.5e-22  s_u =  195.4  s_e =  21.7 cuentas  sondas =  98.8 %
3) Calibracion universal: medias por sonda a = -0.02499, b = 66.967; 180 lecturas a = -0.02477, b = 66.557
   replica 1: RMSE con coeficientes publicados = 4.52 %
   replica 2: RMSE con coeficientes publicados = 4.64 %
   replica 3: RMSE con coeficientes publicados = 4.99 %
4) z robusto en 5 %: [ 0.  -2.9 -0.2 -2.  -0.   0.6  0.4  0.7  2.2  0.6 -2.4 -8.5]
   z robusto en 40 %: [  0.1 -12.2  -0.1  -1.5   0.1  -0.2   0.7   0.7   1.8   0.4 -14.3 -10.9]
   sondas rechazadas (|z| > 3,5): [2, 11, 12]
   CV sin rechazadas: 1.90 a 6.07 %
5) 12 sondas: RMSE universal 4.60 | especifica 2.91 | dos puntos 3.28 (% grav.)
5) 9 sondas: RMSE universal 2.94 | especifica 2.62 | dos puntos 2.67 (% grav.)
5b) Pereira, Tabla 4: F recalculado y CV total
   3,3 V aire: F =     857.5 (publicado     858.0); CV total =  3.28 % (publicado 3.27 %)
   3,3 V agua: F =  120703.2 (publicado  158302.0); CV total = 17.86 % (publicado 17.84 %)
   5,0 V aire: F =     159.9 (publicado     159.9); CV total =  0.22 % (publicado 0.21 %)
   5,0 V agua: F =    6374.0 (publicado    6289.0); CV total =  1.60 % (publicado 1.54 %)
6) Temperatura
   ADLA SMEC300 theta 9.36 %: k_T = 0.00254 m3/m3 por grado C
   ADLA SM100 theta 7.63 %: k_T = 0.00233 m3/m3 por grado C
   ADLA SM100 theta 18.38 %: k_T = 0.00100 m3/m3 por grado C
   Kizito (resumen): 0,02/10 = 0.0020 m3/m3 por grado C
   F39 ejemplo: -C2/C1 = 0.000582 m3/m3 por grado C
   AN2: 10 % de eps_w -> 1.18 % de theta en 20 %
   agua libre, franco del tomate, theta 0,20, T = 10: sesgo = +0.0051 m3/m3
   agua libre, franco del tomate, theta 0,20, T = 30: sesgo = -0.0052 m3/m3
   agua libre, franco del tomate, theta 0,20, T = 40: sesgo = -0.0106 m3/m3
   eps_w(20) = 80.30; eps_w(40) = 72.90 (-9.2 %)
7) Conductividad
   sigma25(1,20 dS/m a 15 C) = 1.481 dS/m
   CE de poro (sigma_b 0,5; eps_b 20; 25 C): offset 4,1 -> 2.467; offset 6 -> 2.802 dS/m
   70 MHz con CE de poro 3.0 dS/m: despreciable
   6 MHz con CE de poro 3.0 dS/m: significativo
   0.87 MHz con CE de poro 3.0 dS/m: fuera de los umbrales publicados: calibrar con la CE de trabajo
```

**Tabla 11.1 — Validación del módulo contra las fuentes.**

| Comprobación | Valor publicado | Calculado | Resultado |
|---|---|---|---|
| ABD, Tabla 2: media, DE y CV de 15 celdas | p. 13 | Las 45 cifras coinciden al centésimo | Coincide |
| ABD, calibración: $a$ y $b$ | −0,025 y 66,967 (p. 11) | −0,02499 y 66,967 con las 60 medias por sonda; −0,02477 y 66,557 con las 180 lecturas | Coincide con las medias (errata 2) |
| ABD, RMSE por réplica | 4,5–4,9 % (p. 11) | 4,52, 4,64 y 4,99 % | La réplica 3 excede el intervalo (errata 3) |
| ABD, CV entre sondas del resumen | 6,5–10,3 % y 10–16 % (p. 1) | 6,75–9,76 % (5–20 %) y 9,31–16,00 % (30–40 %) | No coincide (errata 1) |
| PER, Tabla 4: F | 858; 158 302; 159,9; 6289 (p. 267) | 857,5; 120 703; 159,9; 6374 | La fila de agua a 3,3 V no cuadra (errata 5) |
| PER, Tabla 4: CV | 3,27; 17,84; 0,21; 1,54 % | 3,28; 17,86; 0,22; 1,60 % (CV de todas las lecturas) | Coincide en el redondeo de las medias |
| AN2: ±20 °C → ±1,2 % a 20 % | p. 3 | Regla de AN2: 1,18 %; Ec. 11.10 a 40 °C: −1,06 % | Coherente |
| SOL, Ec. 11 | Forma de la ecuación | 1,20 dS/m a 15 °C → 1,481 dS/m | Aplicación directa |

### 11.3.5 Erratas y discrepancias detectadas en las fuentes

1. **ABD, resumen (p. 1) frente a la Tabla 2 (p. 13).** El resumen da CV de 6,5–10,3 % en humedades bajas y de 10–16 % "above 30%". La Tabla 2, que el módulo reproduce exactamente, da 6,75–9,76 % entre 5 y 20 % y 9,31–16,00 % entre 30 y 40 %. Ni 6,5 ni 10,3 aparecen en la tabla, y el nivel de 30 % incluye un valor menor que 10.
2. **ABD, base del ajuste (p. 8 frente a la Fig. 7, p. 11).** El texto dice que la recta se ajustó a "the 180 readings". Los coeficientes publicados ($a$ = −0,025, $b$ = 66,967) se reproducen exactamente con las 60 medias por sonda. Con las 180 lecturas, $b$ = 66,557. La diferencia es pequeña, pero quien reproduzca el trabajo debe saberla.
3. **ABD, RMSE (p. 11).** Con los coeficientes publicados, el RMSE de la réplica 3 es 4,99 %, fuera del intervalo de 4,5–4,9 % que se declara.
4. **ABD, densidad de las muestras (p. 7).** Se declara una densidad aparente media de 1,1 g/cm³, pero se prepararon muestras de 165 g en recipientes de 282 cm³, es decir, 0,585 g/cm³ si el recipiente estaba lleno. El texto no aclara el volumen ocupado. `[VERIFICAR EN FUENTE: densidad aparente efectiva de las muestras de ABD]`. Este capítulo convierte a m³/m³ con 1,1 g/cm³, la cifra de los autores. Con 0,585 g/cm³, las dispersiones en m³/m³ serían casi la mitad.
5. **PER, Tabla 4 (p. 267).** En la fila de agua a 3,3 V, $CM_b$/$(SC_r/gl_r)$ = 2,1176/(0,0020/114) = 120 703, no 158 302. Para obtener el F publicado, $SC_r$ debería ser cerca de 0,0015. Además, todos los cuadrados medios residuales se imprimen como "0.00000", lo que oculta su valor. El CV de la tabla es el de todas las lecturas (sondas mezcladas), no un CV de repetibilidad: el módulo lo reproduce así.
6. **ZHU, resumen.** Afirma que el cambio medio de $\theta$ por cada 1 °C fue 0,21 m³/m³ en el franco limoso y −0,052 en la arena franca. Un cambio de 0,21 m³/m³ por grado recorrería casi todo el rango de humedad con 2 °C, lo cual es imposible. Probablemente se trata de puntos porcentuales (0,0021 m³/m³ por °C), que caería dentro del rango de la tabla de $k_T$. Queda marcado `[VERIFICAR EN FUENTE]` en la sección 11.2.5.

---

## 11.4 Decisiones técnicas, modos de fallo y mitigación

| Situación o modo de fallo | Síntoma | Evidencia | Mitigación |
|---|---|---|---|
| Lote con unidades atípicas | Una sonda lee "seco" o "húmedo" siempre respecto a sus vecinas | ABD: 3 de 12 con $|z|$ > 8 | Verificación de recepción en dos referencias y rechazo con $|z| > 3{,}5$ (Ec. 11.7) |
| Curva universal sin normalizar | Error de 0,03 a 0,05 m³/m³ entre unidades, mayor en húmedo | ABD; DN, Tabla 6; ROS | Índice de dos puntos (Ec. 11.8) o calibración en dos pasos |
| Dispersión que crece en el extremo húmedo | El CV sube con la humedad | ABD, Tabla 2; ROS (p. 2) | Verificar la referencia húmeda de cada unidad; no extrapolar más allá del punto húmedo calibrado |
| Alimentación a 3,3 V | Dispersión alta entre unidades | PER, Tabla 4 | 5 V dentro del rango del regulador; misma fuente y mismo ADC para todo el lote (criterio editorial) |
| Sensor somero bajo suelo desnudo | Oscilación diaria de $\theta$ sin riego | TCOR (pp. 1–2); FAQ (p. 2) | Instalar a más de 15 cm, lectura diaria cerca del mínimo térmico o regresión múltiple (Ec. 11.12) |
| Corregir la temperatura con la física del agua libre | La corrección empeora el dato en suelos finos | ADLA ($k_T$ positivo); SOL (p. 22) | Corrección empírica por suelo; si no se mide, no corregir |
| Sensor de baja frecuencia en fertirriego | Sobrestimación al subir la CE | AN2 (pp. 4–5); ADLA ($R^2$ de 0,79–0,85 con KCl); SEN0193 a 870 kHz | Calibrar con la solución de trabajo; sensores de 70 MHz o más para CE de poro alta |
| Electrodos de CE contaminados | CE alta errática | MAN (p. 16) | Manipular por el cuerpo y limpiar antes de verificar |
| Deriva en servicio | Residuos gravimétricos con el mismo signo y crecientes | NIDIS (pp. 40–41) | Dos campañas sobre $\delta_{\max}$ → recalibrar; reincidencia → retirar |
| Conclusión de un estudio con pocas unidades | "No hay diferencias" con 3 a 9 unidades | GEN frente a KUL y ABD | Verificar cada lote; no heredar conclusiones de otro lote |
| Densidad o volumen mal reportados | Conversión de % grav. a m³/m³ incierta | ABD, errata 4 | Medir y reportar la densidad del recipiente (capítulo 10) |

---

## 11.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** Un productor compra 10 SEN0193 para el franco del tomate (capítulos 4, 6 y 10). Los leerá con el ADC de 12 bits de un ESP32, alimentados a 5 V, enterrados a 0,10 m en un lomo con poco dosel al inicio del ciclo. Fertirriega, así que el agua de las referencias es la solución de trabajo.

**Todos los datos de medición son hipotéticos:** lecturas, índices de calibración, amplitud térmica y residuos. Los coeficientes $k_T$ = 0,003 (FAQ, p. 2), la tolerancia de la Ec. 11.17 y los datos agronómicos provienen del libro y de las fuentes citadas.

```python
"""cap11_caso.py - Caso de estudio del capitulo 11 (DATOS HIPOTETICOS):
lote de 10 SEN0193 para el franco del tomate."""
import numpy as np
from cap11_incertidumbre import (z_robusto, indice_dos_puntos, rmse, u_temperatura,
                                 presupuesto, tolerancia_sesgo, revisar_campanas)

# Paso 1. Recepcion: medias de 20 lecturas (cuentas ADC, 5 V) en aire y en agua
AIRE = np.array([2585, 2602, 2571, 2596, 2610, 2588, 2412, 2577, 2599, 2583], float)
AGUA = np.array([1268, 1281, 1252, 1290, 1274, 1260, 1102, 1286, 1271, 1176], float)
DE_REP_AIRE = np.array([3, 4, 3, 5, 4, 3, 4, 3, 4, 5], float)   # DE de las 20 lecturas
Z_LIM = 3.5                                                      # criterio editorial

# Paso 2. Calibracion maestra en el franco del tomate con 3 unidades aceptadas
THETA_REF = np.array([0.080, 0.120, 0.160, 0.200, 0.240, 0.300])
S_CAL = {1: [0.170, 0.229, 0.299, 0.360, 0.427, 0.520],
         4: [0.150, 0.219, 0.284, 0.344, 0.414, 0.505],
         8: [0.166, 0.226, 0.290, 0.360, 0.420, 0.520]}

# Datos agronomicos (capitulos 4, 6 y 10)
THETA_FC, THETA_UMBRAL, RAW, ZR = 0.2505, 0.1953, 33.1, 0.60
AMPLITUD_T = 5.0          # amplitud diaria de T a 0,10 m (grados C), hipotetica
K_T_MAX = 0.003           # F40, maximo para ECH2O (m3/m3 por grado C)
K_T_RESIDUAL = 0.0005     # tras la correccion por regresion (F39), hipotetico

# Paso 5. Residuos medios por campana (theta_grav - theta_sonda), 5 cilindros cada una
RESIDUOS = [0.002, -0.004, 0.003, 0.007, 0.009, 0.012]


def main():
    print("Paso 1 - Recepcion del lote")
    span = AIRE - AGUA
    za, zw, zs = z_robusto(AIRE), z_robusto(AGUA), z_robusto(span)
    for i in range(10):
        marca = "RECHAZO" if max(abs(za[i]), abs(zw[i]), abs(zs[i])) > Z_LIM else "acepta"
        print(f"   U{i + 1:02d}: aire {AIRE[i]:.0f} agua {AGUA[i]:.0f} span {span[i]:.0f} | "
              f"z {za[i]:+6.1f} {zw[i]:+6.1f} {zs[i]:+6.1f} -> {marca}")
    ok = [i for i in range(10) if max(abs(za[i]), abs(zw[i]), abs(zs[i])) <= Z_LIM]
    print(f"   DE entre unidades aceptadas en aire: {AIRE[ok].std(ddof=1):.1f} cuentas; "
          f"repetibilidad media: {DE_REP_AIRE[ok].mean():.1f} cuentas")

    print("Paso 2 - Calibracion maestra sobre el indice de dos puntos")
    s_all = np.concatenate([S_CAL[u] for u in S_CAL])
    t_all = np.tile(THETA_REF, len(S_CAL))
    c1, c0 = np.polyfit(s_all, t_all, 1)
    print(f"   theta = {c0:.4f} + {c1:.4f} s")
    e = []
    for u in S_CAL:
        tr = [v for v in S_CAL if v != u]
        b1, b0 = np.polyfit(np.concatenate([S_CAL[v] for v in tr]), np.tile(THETA_REF, len(tr)), 1)
        e += list(b0 + b1 * np.array(S_CAL[u]) - THETA_REF)
    u_cal = rmse(e)
    print(f"   RMSE dejando una unidad fuera = {u_cal:.4f} m3/m3")
    s_umbral = (THETA_UMBRAL - c0) / c1
    x_umbral = AIRE[0] - s_umbral * span[0]
    print(f"   umbral 0,1953 -> s = {s_umbral:.3f}; en U01 = {x_umbral:.0f} cuentas")

    print("Paso 3 - Presupuesto de incertidumbre en el umbral")
    dtheta_dcuenta = c1 / span[ok].mean()
    u_res = dtheta_dcuenta / np.sqrt(12)
    u_T = u_temperatura(K_T_MAX, AMPLITUD_T)
    uc, U, ap = presupuesto({"calibracion": u_cal, "temperatura": u_T, "resolucion": u_res})
    print(f"   u_cal {u_cal:.4f} | u_T {u_T:.4f} | u_res {u_res:.5f} (dtheta/cuenta {dtheta_dcuenta:.6f})")
    print(f"   u_c = {uc:.4f}; U(k=2) = {U:.4f} m3/m3; aportes: " +
          ", ".join(f"{k} {v:.1f} %" for k, v in ap.items()))
    ventana = THETA_FC - THETA_UMBRAL
    print(f"   ventana FC-umbral = {ventana:.4f}; U/ventana = {100 * U / ventana:.0f} %; "
          f"U en Dr = {1000 * ZR * U:.1f} mm frente a RAW = {RAW} mm")

    print("Paso 4 - Tras corregir la temperatura (F39)")
    u_T2 = u_temperatura(K_T_RESIDUAL, AMPLITUD_T)
    uc2, U2, ap2 = presupuesto({"calibracion": u_cal, "temperatura": u_T2, "resolucion": u_res})
    print(f"   u_T {u_T2:.4f}; u_c = {uc2:.4f}; U = {U2:.4f} m3/m3; U/ventana = {100 * U2 / ventana:.0f} %; "
          f"U en Dr = {1000 * ZR * U2:.1f} mm")
    print("   aportes: " + ", ".join(f"{k} {v:.1f} %" for k, v in ap2.items()))

    print("Paso 5 - Vigilancia en servicio")
    tol = tolerancia_sesgo(RAW, ZR)
    print(f"   tolerancia de sesgo (10 % de RAW) = {tol:.4f} m3/m3; limite 3s = {3 * uc2:.4f}")
    for c, msg in revisar_campanas(RESIDUOS, uc2, tol):
        print(f"   campana {c}: {msg}")


if __name__ == "__main__":
    main()
```

**Salida:**

```text
Paso 1 - Recepcion del lote
   U01: aire 2585 agua 1268 span 1317 | z   -0.1   -0.1   -0.2 -> acepta
   U02: aire 2602 agua 1281 span 1321 | z   +1.0   +0.6   +0.1 -> acepta
   U03: aire 2571 agua 1252 span 1319 | z   -1.0   -0.8   -0.1 -> acepta
   U04: aire 2596 agua 1290 span 1306 | z   +0.6   +1.0   -1.0 -> acepta
   U05: aire 2610 agua 1274 span 1336 | z   +1.4   +0.2   +1.2 -> acepta
   U06: aire 2588 agua 1260 span 1328 | z   +0.1   -0.5   +0.6 -> acepta
   U07: aire 2412 agua 1102 span 1310 | z  -10.7   -8.1   -0.7 -> RECHAZO
   U08: aire 2577 agua 1286 span 1291 | z   -0.6   +0.8   -2.2 -> acepta
   U09: aire 2599 agua 1271 span 1328 | z   +0.8   +0.1   +0.6 -> acepta
   U10: aire 2583 agua 1176 span 1407 | z   -0.2   -4.5   +6.5 -> RECHAZO
   DE entre unidades aceptadas en aire: 13.2 cuentas; repetibilidad media: 3.6 cuentas
Paso 2 - Calibracion maestra sobre el indice de dos puntos
   theta = -0.0197 + 0.6192 s
   RMSE dejando una unidad fuera = 0.0060 m3/m3
   umbral 0,1953 -> s = 0.347; en U01 = 2128 cuentas
Paso 3 - Presupuesto de incertidumbre en el umbral
   u_cal 0.0060 | u_T 0.0106 | u_res 0.00014 (dtheta/cuenta 0.000470)
   u_c = 0.0122; U(k=2) = 0.0244 m3/m3; aportes: calibracion 24.4 %, temperatura 75.6 %, resolucion 0.0 %
   ventana FC-umbral = 0.0552; U/ventana = 44 %; U en Dr = 14.6 mm frente a RAW = 33.1 mm
Paso 4 - Tras corregir la temperatura (F39)
   u_T 0.0018; u_c = 0.0063; U = 0.0126 m3/m3; U/ventana = 23 %; U en Dr = 7.5 mm
   aportes: calibracion 92.0 %, temperatura 7.9 %, resolucion 0.0 %
Paso 5 - Vigilancia en servicio
   tolerancia de sesgo (10 % de RAW) = 0.0055 m3/m3; limite 3s = 0.0189
   campana 5: deriva sostenida (>tol dos veces)
   campana 6: deriva sostenida (>tol dos veces)
```

**Paso 1 — Recepción.**

- Las 10 unidades se leen en aire y en la solución de riego.
- **U07** lee unas 170 cuentas menos que el resto en ambos medios ($z$ = −10,7 y −8,1). Su intervalo es normal ($z$ = −0,7): es un desplazamiento puro.
- **U10** es normal en aire, pero lee bajo en la solución ($z$ = −4,5). Su intervalo es anómalo ($z$ = +6,5): es un error de ganancia.
- Ambas se rechazan. La revisión del intervalo es la que caza a U10; con solo el aire habría pasado.
- Entre las 8 aceptadas, la DE en aire es de 13,2 cuentas, frente a una repetibilidad de 3,6: aun depurado, el lote dispersa más que el ruido. Se justifica normalizar.

**Paso 2 — Calibración maestra.**

- Tres unidades aceptadas (U01, U04 y U08) se calibran en el franco del tomate con 6 niveles (capítulo 10).
- La recta sobre el índice $s$ es $\theta = -0{,}0197 + 0{,}6192\,s$.
- Validada dejando fuera una unidad, da $u_{\text{cal}}$ = 0,0060 m³/m³. Por la forma de la validación, este valor incluye la dispersión residual entre unidades.
- El umbral de 0,1953 m³/m³ corresponde a $s$ = 0,347, es decir, a 2128 cuentas en U01.

**Paso 3 — Presupuesto sin corrección térmica.**

- Con $k_T$ = 0,003 (cota de FAQ, a falta del dato del SEN0193) y $A_T$ = 5 °C a 0,10 m, la Ec. 11.11 da $u_T$ = 0,0106 m³/m³.
- La resolución vale 0,00047 m³/m³ por cuenta, así que $u_{\text{res}}$ = 0,00014.
- Combinadas, $u_c$ = 0,0122 y $U_{95}$ = 0,0244 m³/m³: **el 44 % de la ventana** entre capacidad de campo y umbral, es decir, 14,6 mm de agotamiento frente a RAW = 33,1 mm.
- La temperatura aporta el 76 % de la varianza. No se incluye $u_{EC}$ porque las referencias y la calibración se hicieron con la solución de trabajo. Si la receta cambia, el presupuesto deja de ser válido hasta repetir la verificación.

**Paso 4 — Tras la corrección térmica.**

- Con dos semanas de datos sin riego en tres periodos, se ajusta la Ec. 11.12 (sección 11.3.2). El residuo térmico equivale a $k_T$ = 0,0005.
- Resulta $u_T$ = 0,0018, $u_c$ = 0,0063 y $U_{95}$ = 0,0126 m³/m³: el 23 % de la ventana, o 7,5 mm.
- Ahora domina la calibración (92 %). Mejorarla exige más puntos o más unidades calibradas, no más electrónica.
- **Decisión (criterio editorial):** con $U_{95}$ por debajo de la cuarta parte de la ventana, la sonda puede usarse para disparar el riego si se añade un margen de seguridad de $U_{95}$ al umbral. Es decir, regar cuando $\hat\theta \le 0{,}1953 + 0{,}0126$, para no rebasar el umbral real con un 95 % de confianza aproximada.

**Paso 5 — Vigilancia.**

- La tolerancia es $\delta_{\max}$ = 0,0055 m³/m³ y el límite de control, $3u_c$ = 0,0189.
- Los residuos de las campañas 4 a 6 (0,007, 0,009 y 0,012) nunca salen de control, pero superan la tolerancia dos veces seguidas en la campaña 5.
- La sonda subestima de forma sostenida, lo que encaja con suciedad o pérdida de contacto. Se recalibra tras la campaña 5. Si la campaña siguiente vuelve a superar 0,0055, se retira.

---

## 11.6 Autoevaluación técnica

### A. Preguntas conceptuales y de diseño

**A1.** ¿Por qué la dispersión entre unidades crece en el extremo húmedo en ABD, ROS y DN? ¿Qué implica para el punto de verificación que conviene elegir?

*Criterio:* invoca la ganancia propia de cada unidad, que hace la diferencia absoluta proporcional a la señal. Cita la Tabla 2 de ABD (CV del 16 % a 40 %), el CV creciente de ROS (p. 2) y la Tabla 6 de DN (RMSE universal de 2,324 en el medio de mayor permitividad). Concluye que la referencia húmeda es imprescindible.

**A2.** La permitividad del agua baja con la temperatura. ¿Cómo puede entonces un sensor capacitivo indicar **más** humedad cuando el suelo se calienta?

*Criterio:* distingue $\varepsilon'$ y $\varepsilon''$ (TCOR, p. 1) y menciona la liberación de agua ligada en suelos finos (ADLA, p. 18). Compara el orden de magnitud: unos −0,0005 por °C del agua libre (Ec. 11.10; AN2, p. 3) frente a +0,001 a +0,0025 empíricos (ADLA, p. 19).

**A3.** GEN no halló diferencias significativas entre 9 SEN0193 y ABD sí entre 12. Enumera tres razones de diseño que pueden explicarlo sin que ninguno de los dos estudios esté equivocado.

*Criterio:* menciona al menos tres de estas: el número de unidades y la potencia de la prueba; la naturaleza de la réplica (lecturas repetidas frente a muestras de suelo); el medio (arena lavada frente a franco limoso); el lote de fabricación; la electrónica de lectura.

**A4.** ¿Por qué la comparación de PER entre 3,3 V y 5,0 V no permite cuantificar el efecto de la tensión por sí sola?

*Criterio:* señala que el número de unidades (6 frente a 3) y los suelos se confunden con la tensión. Añade que el CV de la Tabla 4 es el de todas las lecturas, dominado por las diferencias entre unidades (errata 5).

**A5.** ¿En qué casos es razonable no corregir la temperatura?

*Criterio:* sensor a más de unos 15 cm o bajo dosel cerrado (TCOR, p. 2); recomendación de SOL de no corregir la permitividad (p. 22); $u_T$ pequeña frente a $u_{\text{cal}}$ en el presupuesto.

**A6.** ¿Por qué en fertirriego conviene calibrar el SEN0193 con la solución nutritiva y no con agua destilada?

*Criterio:* frecuencia de 870 kHz por debajo de los umbrales de AN2 (pp. 4–5); parte resistiva que "adds to the apparent capacitance"; falta de datos propios del SEN0193 (marca `[VERIFICAR]` de la sección 11.2.6).

### B. Problemas de cálculo

**B1.** En el nivel de 20 % de ABD, $CM_b$ = 58 640,1 y $CM_w$ = 5955,1 cuentas², con $n$ = 3. Calcula $\hat\sigma_u$, la fracción entre sondas y su equivalente en m³/m³ (pendiente de 0,025 % por cuenta y $D_s$ = 1,1 g/cm³).

*Criterio de verificación:* $\hat\sigma_u$ = 132,5 cuentas; fracción del 74,7 %; 3,31 puntos de humedad gravimétrica, es decir, 0,0364 m³/m³.

**B2.** Siete unidades leen en aire 2590, 2575, 2602, 2581, 2450, 2596 y 2588 cuentas. Aplica la Ec. 11.7 y decide cuáles se rechazan.

*Criterio de verificación:* mediana 2588; MAD = 8, escalada 11,86; $z$(2450) = −11,6, que se rechaza; las demás quedan entre −1,10 y +1,18 y se aceptan.

**B3.** Con la Ec. 11.10 (franco del tomate, $\varepsilon_s$ = 5, $\beta$ = 0,5, $T_{\text{cal}}$ = 20 °C), calcula el sesgo del agua libre a 35 °C para $\theta$ = 0,20. Compáralo con la regla de AN2.

*Criterio de verificación:* $\varepsilon_w$(35) = 74,75, un 6,9 % menos que a 20 °C. Ec. 11.10: −0,0079 m³/m³. Regla de AN2: −(6,9/8,5) × 1 % ≈ −0,0081 m³/m³. Ambas coinciden en signo y orden de magnitud.

**B4.** Un sensor a 0,05 m tiene $k_T$ = 0,0025 m³/m³ por °C (SMEC300 de ADLA) y una amplitud diaria de 8 °C. Calcula $u_T$ y su efecto en $D_r$ ($Z_r$ = 0,60 m, $k$ = 2).

*Criterio de verificación:* $u_T$ = 0,0141 m³/m³; $1000 \times 0{,}60 \times 2 \times 0{,}0141$ = 17,0 mm, más de la mitad de RAW = 33,1 mm.

**B5.** Con $EC_b$ = 0,8 dS/m, $\varepsilon_b$ = 18 y $T$ = 15 °C, calcula $EC_p$ con los dos desplazamientos de MAN. Indica si a 6 MHz el efecto de la CE sería despreciable según AN2.

*Criterio de verificación:* $\varepsilon_p$ = 82,15; $EC_p$ = 4,728 dS/m con 4,1 y 5,477 dS/m con 6. Ambos superan 1 dS/m, así que a 6 MHz el efecto no es despreciable.

**B6.** Calcula $U_{95}$ en dos casos y exprésala como fracción de la ventana de 0,0552 m³/m³:

- (a) curva universal sin normalizar, con $u_{\text{cal}}$ = 0,012, $u_u$ = 0,020 y $u_T$ = 0,006;
- (b) con normalización en dos puntos, que reduce $u_u$ a 0,004.

*Criterio de verificación:* (a) $u_c$ = 0,0241, $U_{95}$ = 0,0482 (87 % de la ventana): no apta para automatizar. (b) $u_c$ = 0,0140, $U_{95}$ = 0,0280 (51 %).

**B7.** Para un cultivo con RAW = 25 mm y $Z_r$ = 0,40 m, calcula $\delta_{\max}$ (Ec. 11.17). Decide si tres campañas con residuos de +0,004, +0,007 y +0,008 m³/m³ exigen recalibrar según la regla 3 de la sección 11.3.3.

*Criterio de verificación:* $\delta_{\max}$ = 0,00625 m³/m³. Las campañas 2 y 3 lo superan seguidas y con el mismo signo, así que se recalibra tras la campaña 3.

---

## 11.7 Resumen de estado

1. La dispersión entre unidades de bajo costo es el término dominante de un lote:
   - ABD: el 75–99 % de la varianza viene de las sondas, hasta 0,054 m³/m³;
   - KUL: 58–76 %;
   - PER: CV de hasta 17,84 % a 3,3 V.
2. Verificar en dos referencias, rechazar atípicas con $|z| > 3{,}5$ y normalizar (Ecs. 11.7 y 11.8) recupera casi toda la ganancia de calibrar cada unidad. Quedan seis erratas documentadas en ABD, PER y ZHU.
3. La temperatura actúa por dos vías de signo opuesto:
   - agua libre: unos −0,0005 m³/m³ por °C;
   - empírico: +0,001 a +0,0025 (ADLA), con un máximo de 0,003 según FAQ.
   Se corrige con profundidad, lectura diaria o regresión múltiple (Ec. 11.12), no con la física del agua libre.
4. La CE se refiere a 25 °C (Ec. 11.13) y al agua de poro (Ec. 11.14). El SEN0193, a 870 kHz, debe calibrarse con la solución de trabajo; su sensibilidad a la CE y su $k_T$ siguen marcados como `[VERIFICAR]`.
5. El presupuesto (Ecs. 11.15 a 11.17) se traduce en milímetros de agotamiento: en el caso pasa de 14,6 a 7,5 mm. Las campañas gravimétricas vigilan la deriva. El capítulo 12 desarrolla el balance gravimétrico en contenedores, que sirve también de referencia de campo.
