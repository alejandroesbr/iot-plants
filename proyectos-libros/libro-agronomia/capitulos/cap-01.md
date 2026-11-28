# Capítulo 1 — Evapotranspiración: procesos, unidades y métodos de medición

**Módulo 1 — Demanda hídrica y balance de agua según FAO-56 (edición revisada 2025)**

**Prerrequisitos:** ninguno. Este es el capítulo de entrada del libro.

**Fuente principal:** Santos Pereira, L., Allen, R. G., Paredes, P., López-Urrea, R., Raes, D., Smith, M., Kilic, A. y Salman, M. (2025). *Crop evapotranspiration — Guidelines for computing crop water requirements*. Segunda edición, revisada 2025. FAO Irrigation and Drainage Paper No. 56 Rev. 1. Roma: FAO. https://doi.org/10.4060/cd6621en. En adelante, **FAO-56 Rev. 1**. Salvo que se indique otra cosa, las citas de este capítulo remiten a su capítulo 1 (pp. 1–19) y a su capítulo 3 (p. 65).

**Fuente complementaria para invernaderos:** Gallardo, M., Thompson, R. B. y Fernández, M. D. (2013). Water requirements and irrigation management in Mediterranean greenhouses: the case of the southeast coast of Spain. En *Good Agricultural Practices for greenhouse vegetable crops — Principles for Mediterranean climate areas*, FAO Plant Production and Protection Paper 217, cap. 6, pp. 109–148. Roma: FAO. Archivo: `fuentes/FAO_PPP217_Greenhouse_GAP_2013.pdf`. En adelante, **FAO PPP 217**.

---

## 1.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Distinguir** evaporación, transpiración, $ET_o$, $ET_c$ y $ET_{c,\text{act}}$, y clasificar correctamente cinco situaciones de campo según el concepto que corresponde. Se verifica con la pregunta A1 de la sección 1.6.
2. **Convertir** una tasa de evapotranspiración entre mm/día, m³/(ha·día), L/(s·ha) y MJ/(m²·día) con error relativo menor que 1 %, justificando cada factor de conversión desde su definición física. Se verifica con los problemas B1 y B2.
3. **Calcular** el flujo de calor latente $\lambda ET$ a partir de la ecuación de balance de energía y la razón de Bowen, y expresarlo como lámina de agua. Se verifica con el problema B3.
4. **Plantear** el balance hídrico de la zona radicular, despejar $ET$ y estimar cuánto afecta la incertidumbre del sensor de humedad a esa estimación. Se verifica con el problema B4.
5. **Seleccionar** un método de medición de $ET$ (balance de energía, balance de agua, lisímetro, flujo de savia, teledetección o cálculo meteorológico) según la escala espacial, la resolución temporal y el componente de $ET$ que mide. Se verifica con las preguntas A3 y A4.

### Alcance

- **Incluye:** los procesos físicos de evaporación y transpiración, los tres conceptos de evapotranspiración de FAO-56 Rev. 1, las unidades y sus conversiones, el balance de energía de superficie, el balance hídrico de la zona radicular y una revisión crítica de los métodos de medición y estimación.
- **No incluye:** el cálculo de $ET_o$ con Penman-Monteith (capítulo 2), los coeficientes de cultivo (capítulo 3) ni la programación del riego (capítulo 4). Las ecuaciones de este capítulo son de conservación de masa y energía. No se presentan todavía coeficientes empíricos de cultivo.

---

## 1.2 Fundamento físico

### 1.2.1 Evaporación

La evaporación es el proceso por el cual el agua líquida pasa a vapor (vaporización) y se retira de la superficie evaporante (remoción del vapor). Según FAO-56 Rev. 1 (cap. 1, p. 1), se comporta así:

- **Fuente de energía:** la radiación solar directa y, en menor medida, la temperatura del aire aportan la energía para el cambio de fase.
- **Fuerza impulsora:** la diferencia de presión de vapor entre la superficie evaporante y la atmósfera circundante. Si el aire cercano se satura y no se renueva, la evaporación se frena y puede detenerse. La renovación depende sobre todo de la velocidad del viento.
- **Variables climáticas esenciales:** radiación solar, temperatura del aire, humedad del aire y velocidad del viento.
- **Control por el suelo:** mientras el suelo entrega agua a la superficie tan rápido como la demanda la extrae, la evaporación depende solo del clima. Cuando el intervalo entre lluvias o riegos se alarga y el suelo conduce poca agua hacia la superficie, la capa superficial se seca y la disponibilidad de agua pasa a controlar el proceso. Sin aporte de agua, la evaporación del suelo cae rápidamente y puede cesar casi por completo en pocos días.
- **Sombreamiento:** el grado de cobertura del dosel reduce la fracción de radiación que llega al suelo.

### 1.2.2 Transpiración

La transpiración es la vaporización del agua líquida contenida en los tejidos de la planta y su remoción hacia la atmósfera. El cultivo pierde agua principalmente por los **estomas**, pequeñas aberturas de la hoja por donde pasan gases y vapor de agua. El agua entra por las raíces, sube por la planta, se vaporiza en los espacios intercelulares de la hoja y sale a la atmósfera. La apertura estomática controla ese intercambio. Casi toda el agua absorbida se pierde por transpiración y solo una fracción mínima se usa dentro de la planta (FAO-56 Rev. 1, cap. 1, pp. 1–2).

La transpiración depende de los mismos factores atmosféricos que la evaporación (energía, gradiente de presión de vapor y viento). Además depende de:

- el contenido de agua del suelo y su capacidad de conducir agua a las raíces;
- el encharcamiento y la salinidad del agua del suelo;
- la especie, la etapa de desarrollo, el ambiente y el manejo del cultivo.

### 1.2.3 Evapotranspiración y su partición

Evaporación y transpiración ocurren a la vez, y sin instrumentos específicos no es fácil separarlas. Su suma es la **evapotranspiración** ($ET$). Su partición cambia con la cobertura del cultivo (FAO-56 Rev. 1, cap. 1, Fig. 1.2):

| Momento del ciclo | Fracción de $ET$ debida a evaporación del suelo | Fracción de $ET$ debida a transpiración |
|---|---|---|
| Siembra | cerca de 100 % | cerca de 0 % |
| Cobertura completa del suelo | menos de 10 % | más de 90 % |

La consecuencia práctica es directa. En un cultivo recién establecido, casi toda el agua que se aplica y se pierde se va por evaporación desde el suelo húmedo. Esto explica por qué el goteo localizado y los acolchados reducen las pérdidas en las primeras etapas: el goteo deja seca la mayor parte de la superficie del suelo (FAO-56 Rev. 1, cap. 1, p. 5).

### 1.2.4 Tres conceptos de evapotranspiración

FAO-56 Rev. 1 (cap. 1, pp. 6–10) distingue tres conceptos y desaconseja expresamente términos como "ET potencial" por la ambigüedad de sus definiciones.

| Concepto | Símbolo | Definición | Qué la determina |
|---|---|---|---|
| Evapotranspiración del cultivo de referencia | $ET_o$ | $ET$ de una superficie hipotética de pasto de referencia, con características especificadas y sin falta de agua | Solo el clima. Es un **parámetro climático** que se calcula con datos meteorológicos y expresa el poder evaporante de la atmósfera en un lugar y una época |
| Evapotranspiración del cultivo en condiciones estándar | $ET_c$ | $ET$ de un cultivo sano, bien fertilizado, en campos extensos, con humedad óptima del suelo y que alcanza la producción plena en ese clima | Clima y cultivo: $ET_c = K_c \, ET_o$ |
| Evapotranspiración real del cultivo (condiciones no estándar) | $ET_{c,\text{act}}$ | $ET$ de un cultivo bajo manejo y ambiente distintos de los estándar: plagas, salinidad, baja fertilidad, déficit o exceso de agua, densidad subóptima | Clima, cultivo, suelo y manejo: $ET_{c,\text{act}} = K_s \, K_c \, ET_o = K_{c,\text{act}} \, ET_o$ |

Las tres relaciones se escriben así:

$$
ET_c = K_c \, ET_o
\tag{1.1}
$$

$$
ET_{c,\text{act}} = K_s \, K_c \, ET_o = K_{c,\text{act}} \, ET_o
\tag{1.2}
$$

donde:

- $ET_o$ es la evapotranspiración de referencia, en mm/día;
- $K_c$ es el coeficiente de cultivo, adimensional, igual a la razón $ET_c/ET_o$ determinada experimentalmente;
- $K_s$ es el coeficiente de estrés hídrico, adimensional (el capítulo 4 lo desarrolla);
- $K_{c,\text{act}}$ es el coeficiente de cultivo ajustado a las condiciones reales, adimensional;
- $ET_c$ y $ET_{c,\text{act}}$ están en mm/día.

Dos precisiones de la fuente evitan errores frecuentes de interpretación:

1. **El objetivo de $ET_c$ es la producción plena, no la evapotranspiración máxima.** Las reducciones que imponga una política de uso del agua se aplican fuera del cálculo de $ET_c$.
2. **Requerimiento hídrico del cultivo frente a requerimiento de riego.** El requerimiento hídrico del cultivo es numéricamente igual a $ET_c$, pero designa el agua que hay que suministrar, mientras que $ET_c$ designa el agua que se transfiere a la atmósfera. El **requerimiento de riego** es, básicamente, el requerimiento hídrico menos la precipitación efectiva. Incluye además agua adicional para lavar sales y para compensar la falta de uniformidad de la aplicación (FAO-56 Rev. 1, cap. 1, p. 8). Este segundo término se cuantifica en el capítulo 13.

#### Rangos típicos de $ET_o$

FAO-56 Rev. 1 (cap. 1, Tabla 1.2) da rangos típicos de $ET_o$ por región agroclimática. La fuente advierte que sirven para familiarizarse con los órdenes de magnitud y contrastar valores calculados localmente, **no para aplicarlos directamente**.

| Región | Clima | Fresco (temperatura media cerca de 10 °C) | Moderado (cerca de 20 °C) | Cálido (más de 30 °C) |
|---|---|---|---|---|
| Trópicos y subtrópicos | Húmedo y subhúmedo | 2–3 mm/día | 3–5 mm/día | 5–7 mm/día |
| Trópicos y subtrópicos | Árido y semiárido | 2–4 mm/día | 4–6 mm/día | 6–8 mm/día |
| Región templada | Húmedo y subhúmedo | 1–2 mm/día | 2–4 mm/día | 4–7 mm/día |
| Región templada | Árido y semiárido | 1–3 mm/día | 4–7 mm/día | 6–9 mm/día |

#### Límite de aplicación: invernaderos y ambientes protegidos

FAO-56 Rev. 1 (cap. 1, p. 12) señala que la metodología, y en especial la estimación de $ET_o$, **no se aplica a invernaderos ni a otras instalaciones de cultivo protegido**. En ellos, las condiciones aerodinámicas y el intercambio de energía pueden diferir mucho de las de un campo abierto.

FAO PPP 217 (cap. 6, pp. 111–115) documenta cómo se adaptó el enfoque $K_c \, ET_o$ a invernaderos de plástico sin calefacción en clima mediterráneo (Almería, España). Esas adaptaciones se basan en mediciones con lisímetros de drenaje:

- **Demanda evaporativa menor que en campo abierto.** Dentro del invernadero la radiación solar baja en promedio un 40 % y el viento queda en 0,1–0,3 m/s o menos. La demanda evaporativa interior puede ser el 60 % de la exterior. El blanqueo de la cubierta con carbonato de calcio la reduce aún más: la transmisividad típica del plástico, cerca de 60 %, baja a 20–30 % de julio a mediados de septiembre.
- **Sin lluvia.** Como no entra precipitación y el riego por goteo frecuente mantiene el suelo cerca de capacidad de campo, el requerimiento hídrico neto del cultivo puede considerarse igual a $ET_c$.
- **$ET_o$ interior.** La ecuación FAO Penman-Monteith estima bien la $ET_o$ dentro de estos invernaderos si se usa una resistencia aerodinámica fija de 295 s/m. Por su sencillez, para uso práctico la fuente recomienda la ecuación de Hargreaves y el método de radiación de Almería, ambos calibrados localmente. El tanque evaporímetro funciona, pero no se considera práctico porque no se ajusta al blanqueo ni a la edad del plástico.
- **$K_c$ propios.** Los valores máximos de $K_c$ de cultivos tutorados en invernadero (1,3 a 1,6) son mayores que los de campo abierto, y las curvas de tres etapas fijas no sirven porque las fechas y la duración de los ciclos varían. Por eso se usan modelos de $K_c$ en función del tiempo térmico.

**Alcance de validez.** Estas ecuaciones y calibraciones se obtuvieron y probaron en Almería (nota de la Tabla 3 de FAO PPP 217). Fuera de ese clima o con otro tipo de invernadero, deben recalibrarse o sustituirse por medición directa, sea balance gravimétrico (capítulo 12) o lisímetro. El capítulo 2 presenta estas ecuaciones y el capítulo 3 los $K_c$ de invernadero.

### 1.2.5 Unidades de la evapotranspiración

#### Lámina de agua

La $ET$ se expresa normalmente en milímetros por unidad de tiempo (hora, día, década, mes, ciclo o año). Representa la altura de la lámina de agua que pierde una superficie cultivada. La equivalencia con volumen se obtiene así:

$$
1\ \text{mm} \times 10\,000\ \text{m}^2/\text{ha} = 0{,}001\ \text{m} \times 10\,000\ \text{m}^2/\text{ha} = 10\ \text{m}^3/\text{ha}
\tag{1.3}
$$

Por tanto, 1 mm/día equivale a 10 m³/(ha·día) y también a 1 L/(m²·día) (FAO-56 Rev. 1, cap. 1, p. 3).

#### Equivalente en energía

La energía necesaria para vaporizar el agua es el **calor latente de vaporización**, $\lambda$. FAO-56 Rev. 1 (cap. 3, p. 65, Ec. 3.2) lo da en función de la temperatura:

$$
\lambda = 2{,}501 - 2{,}361 \times 10^{-3} \, T
\tag{1.4}
$$

donde:

- $\lambda$ es el calor latente de vaporización, en MJ/kg;
- $T$ es la temperatura, en °C.

Como $\lambda$ varía poco en el rango normal de temperaturas, la ecuación FAO Penman-Monteith usa un valor único, **$\lambda$ = 2,45 MJ/kg**, que corresponde a unos 20 °C.

Con ese valor y una densidad del agua $\rho_w$ = 1000 kg/m³, vaporizar 1 mm de lámina sobre 1 m² (es decir, 0,001 m³ o 1 kg de agua) requiere 2,45 MJ. De ahí sale la conversión:

$$
ET\ [\text{mm/día}] = \frac{\lambda ET\ [\text{MJ}/(\text{m}^2 \cdot \text{día})]}{\lambda\ [\text{MJ/kg}]} \cdot \frac{1000\ \text{mm/m}}{\rho_w\ [\text{kg/m}^3]} \approx 0{,}408 \times \lambda ET
\tag{1.5}
$$

donde:

- $\lambda ET$ es el flujo de calor latente, es decir, la $ET$ expresada como energía por unidad de área y tiempo, en MJ/(m²·día);
- el factor 0,408 m²·mm/MJ es igual a 1/2,45 y vale para $\rho_w$ = 1000 kg/m³ y unos 20 °C.

**Comprobación dimensional:** (MJ/m²·día) / (MJ/kg) = kg/(m²·día). Al dividir por $\rho_w$ (kg/m³) se obtiene m/día, y al multiplicar por 1000 mm/m, mm/día.

#### Tabla de conversión

Factores de conversión para la evapotranspiración, según FAO-56 Rev. 1 (cap. 1, Tabla 1.1). El factor energético supone agua con densidad de 1000 kg/m³ a 20 °C.

| Para convertir de ↓ a → | mm/día | m³/(ha·día) | L/(s·ha) | MJ/(m²·día) |
|---|---|---|---|---|
| 1 mm/día | 1 | 10 | 0,116 | 2,45 |
| 1 m³/(ha·día) | 0,1 | 1 | 0,012 | 0,245 |
| 1 L/(s·ha) | 8,640 | 86,40 | 1 | 21,17 |
| 1 MJ/(m²·día) | 0,408 | 4,082 | 0,047 | 1 |

El factor 8,640 se deduce así: 1 L/s durante un día (86 400 s) son 86 400 L, es decir, 86,4 m³ sobre 1 ha, que según la Ec. (1.3) equivalen a 8,64 mm.

**Ejemplo 1.1 (adaptado de FAO-56 Rev. 1, Ejemplo 1.1).** Un lago recibe 15 MJ/(m²·día) de energía solar neta, y el 80 % se usa en vaporizar agua. La evaporación posible es:

$$
E = 0{,}8 \times 15\ \text{MJ}/(\text{m}^2\cdot\text{día}) \times 0{,}408\ \text{mm}\cdot\text{m}^2/\text{MJ} = 4{,}9\ \text{mm/día}
$$

### 1.2.6 Factores que afectan la evapotranspiración

| Grupo | Factores (FAO-56 Rev. 1, cap. 1, pp. 4–5) | Concepto de $ET$ en el que actúan |
|---|---|---|
| Clima | Radiación, temperatura del aire, humedad del aire, velocidad del viento | $ET_o$ |
| Cultivo | Especie, variedad, etapa de desarrollo; resistencia a la transpiración, altura, rugosidad, reflectancia (albedo), cobertura del suelo, enraizamiento | $ET_c$ mediante $K_c$ |
| Manejo y ambiente | Salinidad, baja fertilidad, horizontes endurecidos, plagas y enfermedades, mal manejo del suelo, densidad de plantas, contenido de agua del suelo (déficit o encharcamiento), cortavientos, goteo localizado, acolchados, antitranspirantes | $ET_{c,\text{act}}$ mediante $K_s$ o ajuste de $K_c$ |

### 1.2.7 Balance de energía en la superficie

Evaporar agua exige mucha energía, y la cantidad de energía disponible limita la $ET$. Por conservación de la energía, lo que llega a una superficie evaporante debe igualar lo que sale en el mismo período. FAO-56 Rev. 1 (cap. 1, p. 11, Ec. 1.1) lo expresa así:

$$
R_n - G - \lambda ET - H = 0
\tag{1.6}
$$

donde:

- $R_n$ es la radiación neta, en MJ/(m²·día); cuando es positiva aporta energía a la superficie;
- $G$ es el flujo de calor hacia el suelo, en MJ/(m²·día); cuando es positivo retira energía de la superficie;
- $\lambda ET$ es el flujo de calor latente, en MJ/(m²·día); cuando es positivo retira energía;
- $H$ es el flujo de calor sensible hacia el aire, en MJ/(m²·día); cuando es positivo retira energía.

**Supuestos y limitaciones de la Ec. (1.6):**

1. Considera solo flujos verticales e ignora la **advección**, es decir, la energía que llega horizontalmente con aire seco o caliente en el borde de un campo rodeado de terreno seco. Por eso solo vale para superficies extensas de vegetación homogénea.
2. Desprecia la energía almacenada en la planta y la que se usa en metabolismo y fotosíntesis, porque son una fracción pequeña de la radiación neta diaria.
3. $R_n$ y $G$ se miden o estiman con relativa facilidad. $H$, en cambio, exige medir con exactitud gradientes de temperatura sobre la superficie.

#### Razón de Bowen

La razón de Bowen es el cociente entre el flujo de calor sensible y el de calor latente (FAO-56 Rev. 1, cap. 1, p. 12):

$$
BR = \frac{H}{\lambda ET}
\tag{1.7}
$$

Sustituyendo $H = BR \cdot \lambda ET$ en la Ec. (1.6) y despejando:

$$
\lambda ET = \frac{R_n - G}{1 + BR}
\tag{1.8}
$$

donde $BR$ es adimensional y se obtiene de los gradientes verticales de temperatura y presión de vapor sobre la superficie.

Este método (BREB, *Bowen Ratio Energy Balance*) funciona mejor cuando el suelo no limita la $ET$: entonces $\lambda ET$ es mayor que $H$ y el error relativo es pequeño. A medida que el agua escasea, $BR$ crece y el error relativo de la $ET$ aumenta.

### 1.2.8 Balance hídrico de la zona radicular

La $ET$ también puede obtenerse midiendo los demás términos del balance de agua en la zona radicular durante un período (FAO-56 Rev. 1, cap. 1, p. 15, Ec. 1.2):

$$
ET = I + P - RO - DP + CR - \Delta SF - \Delta SW
\tag{1.9}
$$

donde, todos en mm acumulados en el período:

- $I$ es la lámina de riego aplicada;
- $P$ es la precipitación;
- $RO$ es la escorrentía superficial;
- $DP$ es la percolación profunda, el agua que sale por debajo de la zona radicular;
- $CR$ es el ascenso capilar desde un nivel freático somero;
- $\Delta SF$ es el flujo subsuperficial neto, $SF_{\text{out}} - SF_{\text{in}}$, despreciable salvo en pendientes pronunciadas;
- $\Delta SW$ es el cambio de contenido de agua del suelo en la zona radicular; es positivo si el suelo gana agua.

Si la humedad se mide como humedad volumétrica $\theta$ (m³/m³) en una zona radicular de espesor $Z_r$ (m), el cambio de almacenamiento expresado como lámina es:

$$
\Delta SW = (\theta_{\text{final}} - \theta_{\text{inicial}}) \cdot Z_r \cdot 1000
\tag{1.10}
$$

donde:

- $\theta_{\text{final}}$ y $\theta_{\text{inicial}}$ son la humedad volumétrica media del perfil al final y al inicio del período, en m³/m³;
- $Z_r$ es la profundidad de la zona radicular, en m;
- el factor 1000 mm/m convierte el resultado a mm.

La Ec. (1.10) es una relación geométrica: un volumen de agua por volumen de suelo, multiplicado por un espesor, da una altura de agua. El capítulo 5 explica cómo obtener $\theta$ a partir de la humedad gravimétrica y la densidad aparente.

**Limitación temporal (FAO-56 Rev. 1, cap. 1, p. 15).** El balance hídrico da estimaciones fiables en períodos del orden de una semana o diez días. Solo da valores diarios exactos con sensores de humedad apropiados y muy exactos, junto con software de modelación adecuado. Además, tras un riego grande, el drenaje puede tardar un día o más y enmascarar el aumento de la evaporación. El caso de estudio de la sección 1.5 cuantifica por qué ocurre.

### 1.2.9 Métodos de medición y estimación

FAO-56 Rev. 1 (cap. 1, pp. 10–19) advierte que medir $ET$ es difícil, costoso y exigente en exactitud, y que en general requiere personal de investigación bien entrenado. Estos métodos no sirven para el manejo rutinario, pero siguen siendo indispensables para evaluar los métodos indirectos. Los resultados pueden ser muy exactos, pero solo si se entiende la física que los gobierna: turbulencia y transferencia de calor, agua y energía. Si no, aparecen sesgos sutiles.

| Método | Principio | Qué componente mide | Escala espacial y temporal | Requisitos y limitaciones según la fuente |
|---|---|---|---|---|
| Razón de Bowen (BREB) | Ec. (1.8) a partir de gradientes de temperatura y presión de vapor | $ET$ total | Parcela homogénea; subdiaria | Distancia de *fetch* suficiente para que la capa límite en equilibrio supere la altura del instrumento (requisito frecuentemente violado). Instrumentos por encima de la subcapa de rugosidad. $R_n$ y $G$ representativos, con varios radiómetros y placas de flujo en cultivos heterogéneos o ralos |
| Covarianza de remolinos (EC) | Covarianza estadística entre la velocidad vertical del viento y la humedad o temperatura en los remolinos turbulentos | $H$, $\lambda ET$ y CO₂ | Parcela homogénea; subdiaria | Sensores de respuesta rápida, normalmente de 5 a 20 Hz, típicamente 10 Hz. Muchas correcciones. Falta de cierre del balance de energía: $H + \lambda ET$ suele subestimar $R_n - G$, a menudo hasta en un 30 %. El cierre no sirve por sí solo como control de calidad |
| Escintilómetro | Fluctuaciones del índice de refracción del aire a lo largo de un trayecto óptico; $H$ medido y $\lambda ET$ como residuo de la Ec. (1.6) | $H$ (y $\lambda ET$ por residuo) | Transecto de hasta varios km; subdiaria | Su costo puede igualar o superar al de BREB y EC. La exactitud depende de que $R_n$ y $G$ sean representativos a lo largo del transecto |
| Balance hídrico del suelo | Ec. (1.9) | $ET$ total | Parcela; semanal o decadal (diario solo con sensores muy exactos) | $DP$, $CR$ y $SF$ son difíciles de medir en períodos cortos |
| Balance de masa de cuenca | Entradas menos salidas de una cuenca o valle | $ET$ total integrada | Cuenca; estacional | La exactitud está limitada por la de la precipitación; puede requerir corrección de la subcaptación de los pluviómetros |
| Lisímetro de pesada | Cambio de masa del sistema suelo-planta aislado | $ET$ total | Punto representativo de la parcela; horaria o menor | Exactitud de unas pocas centésimas de mm. *Fetch* mínimo de 50 m. Vegetación dentro y fuera idéntica en altura e índice de área foliar. Sesgos: efecto de borde (*clothesline*), efecto *bloom* en lisímetros pequeños, radiación desde paredes calientes |
| Lisímetro de drenaje (sin pesada) | Entradas menos drenaje recogido | $ET$ total | Punto; semanal o mayor | Baja resolución temporal |
| Lisímetro de nivel freático constante | Agua transferida desde el nivel freático | $ET$ total | Punto; diaria o mayor | Útil para estudiar el aporte freático o el agua subterránea salina |
| Flujo de savia: pulso de calor | Velocidad de un pulso de calor en el xilema | Solo transpiración | Planta; subhoraria | Tallos leñosos de más de unos 40 mm de diámetro. Requiere conocer el área de albura |
| Flujo de savia: disipación térmica (Granier) | Calentamiento continuo de una aguja en la albura | Solo transpiración | Árbol; subhoraria | Puede necesitar coeficientes de calibración por especie. Supone flujo radialmente uniforme |
| Flujo de savia: balance de calor del tejido | Balance de energía de un segmento de rama envuelto con un hilo calefactor | Solo transpiración | Rama; subhoraria | El método más directo y con menos supuestos, pero el más difícil de implementar. Solo en ramas de menos de 50 mm de diámetro |
| Teledetección por índices de vegetación | $K_{c,\text{act}}$ estimado a partir de un índice de vegetación, multiplicado por $ET_o$ | Sobre todo transpiración | Campo o región; según la frecuencia de las imágenes | No capta bien la evaporación tras riego o lluvia, ni el estrés hídrico breve (el índice puede parecer normal aunque los estomas se cierren) |
| Teledetección por balance de energía (RSSEB) | Ec. (1.6) resuelta con imágenes térmicas | $ET_{c,\text{act}}$ total | Píxel de 30 m con Landsat; revisita de 8 días | Detecta la $ET$ reducida por déficit o mal manejo. Complementa y verifica el enfoque $K_c \, ET_o$ |
| Cálculo con datos meteorológicos | Ec. FAO Penman-Monteith para $ET_o$, después $K_c$ y $K_s$ | $ET_o$, $ET_c$ y $ET_{c,\text{act}}$ estimadas | Estación meteorológica; diaria u horaria | Es el método estándar recomendado (consulta de expertos de 1990). Otros métodos empíricos solo valen en las condiciones en que se desarrollaron |
| Tanque evaporímetro | Evaporación de agua libre multiplicada por un coeficiente empírico | $ET_o$ estimada | Punto; diaria | Las diferencias entre agua libre y dosel exigen coeficientes de tanque (capítulo 2) |

Para el lector de este libro, el método más importante es el **lisímetro de pesada**, porque su principio (medir la $ET$ como pérdida de masa) es el mismo del balance gravimétrico en contenedores (capítulo 12) y de la calibración gravimétrica de sensores (capítulos 8 y 10).

---

## 1.3 Implementación práctica

### 1.3.1 Procedimiento A — Conversión y verificación de unidades

Este procedimiento se usará en todo el libro cada vez que se reciba un dato de $ET$ o de riego.

1. **Identificar la magnitud y la unidad de origen.** Puede ser una lámina (mm por período), un volumen por área (m³/ha), un caudal por área (L/(s·ha)) o una energía por área (MJ/m²).
2. **Normalizar el período a 1 día** antes de convertir. Por ejemplo, 35 mm/semana equivalen a 5 mm/día.
3. **Aplicar el factor de la Tabla 1.1** o, mejor, deducirlo desde la Ec. (1.3) o la Ec. (1.5). Si se usa el factor energético con una temperatura alejada de 20 °C, calcular $\lambda$ con la Ec. (1.4) y declarar cuál de los dos criterios se usó.
4. **Pasar al área real.** El volumen diario de una parcela es el producto de la lámina, 10 m³/(ha·mm) y el área en ha.
5. **Comprobar la conversión inversa** y aceptar el resultado solo si recupera el valor de origen con error menor que 1 %.

```python
"""Conversión de unidades de evapotranspiración (FAO-56 Rev. 1, Tabla 1.1 y Ec. 3.2)."""

RHO_W = 1000.0  # densidad del agua [kg/m3]

def lambda_vap(t_c: float) -> float:
    """Calor latente de vaporización [MJ/kg] en función de la temperatura [°C] (Ec. 1.4)."""
    return 2.501 - 2.361e-3 * t_c

def energia_a_lamina(lambda_et: float, t_c: float | None = None) -> float:
    """Convierte λET [MJ/(m2·día)] a ET [mm/día].
    Sin temperatura usa λ = 2,45 MJ/kg (criterio de FAO-PM, unos 20 °C)."""
    lam = 2.45 if t_c is None else lambda_vap(t_c)
    return lambda_et / lam * 1000.0 / RHO_W

def lamina_a_volumen(et_mm_dia: float, area_ha: float) -> float:
    """ET [mm/día] -> volumen [m3/día] sobre un área [ha] (Ec. 1.3)."""
    return et_mm_dia * 10.0 * area_ha

def lamina_a_caudal(et_mm_dia: float, area_ha: float) -> float:
    """ET [mm/día] -> caudal continuo equivalente [L/s]."""
    return lamina_a_volumen(et_mm_dia, area_ha) * 1000.0 / 86400.0

if __name__ == "__main__":
    print(f"{energia_a_lamina(0.8 * 15):.1f} mm/día")  # Ejemplo 1.1 -> 4.9 mm/día
```

### 1.3.2 Procedimiento B — Balance hídrico de campo durante un período

1. **Definir el volumen de control.** Superficie de la parcela y profundidad de la zona radicular $Z_r$. Si la profundidad radicular del cultivo no se ha medido, tomarla de los rangos de profundidad radicular efectiva máxima de FAO-56 Rev. 1, Tablas 6.1 a 6.3 (según se indica en su cap. 8, p. 256). El capítulo 4 explica cómo elegir el valor dentro del rango.
2. **Medir las entradas.** Riego $I$ con un caudalímetro (volumen dividido por el área, en mm) y precipitación $P$ con un pluviómetro en la parcela.
3. **Estimar las salidas difíciles.** Para $RO$, comprobar que no hay escorrentía (pendiente baja, riego localizado). Para $DP$, usar un lisímetro de drenaje, una sonda bajo la zona radicular o, en contenedores, el drenaje recogido. Para $CR$ y $\Delta SF$, justificar que son nulos (nivel freático profundo, terreno plano) o medirlos.
4. **Medir $\theta$ al inicio y al final** en varios puntos y profundidades. Calcular $\Delta SW$ con la Ec. (1.10) usando la media ponderada por espesor de capa.
5. **Despejar $ET$** con la Ec. (1.9) y dividir por el número de días.
6. **Estimar la incertidumbre** de $\Delta SW$ (sección 1.5, paso 4). Si es comparable a la $ET$ del período, alargar el período o mejorar la medición de $\theta$.

### 1.3.3 Procedimiento C — Resolución de balanza para medir $ET$ por pesada

Un lisímetro de pesada, y también un contenedor pesado en vivero (capítulo 12), convierte una pérdida de masa $\Delta m$ (kg) en una lámina de $ET$:

$$
ET = \frac{\Delta m}{\rho_w \, A} \cdot 1000
\tag{1.11}
$$

donde:

- $ET$ es la lámina evapotranspirada, en mm;
- $\Delta m$ es la pérdida de masa del sistema en el período, sin drenaje ni aportes, en kg;
- $\rho_w$ es la densidad del agua, 1000 kg/m³;
- $A$ es el área de referencia, en m²: la del lisímetro o, en contenedores, la del contenedor o la del dosel (el capítulo 12 discute cuál usar);
- el factor 1000 mm/m convierte a mm.

Para decidir qué balanza hace falta:

1. **Fijar la resolución deseada de $ET$**, $\delta_{ET}$ (mm). Por ejemplo, 0,01 mm, que es el orden de exactitud que FAO-56 Rev. 1 atribuye a los lisímetros de pesada de precisión.
2. **Calcular la resolución de masa necesaria:** $\delta_m = \delta_{ET} \cdot \rho_w \cdot A / 1000$.
3. **Ejemplo con un lisímetro de 1 m².** $\delta_m$ = 0,01 × 1000 × 1 / 1000 = 0,01 kg = 10 g, pero sobre una masa total de cientos o miles de kilogramos.
4. **Ejemplo con un contenedor** de 0,20 m de diámetro ($A$ = 0,0314 m²). $\delta_m$ = 0,01 × 1000 × 0,0314 / 1000 = 0,000314 kg, es decir, unos 0,3 g. Una balanza con resolución de 0,1 g es suficiente. Esto justifica el requisito de laboratorio del perfil del lector.
5. **Ejemplo de conversión en contenedor.** Si ese contenedor pierde 250 g en 24 horas, la Ec. (1.11) da $ET$ = 0,250 / (1000 × 0,0314) × 1000 = 7,96 mm/día, referida al área del contenedor.

---

## 1.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo conocido | Consecuencia | Mitigación |
|---|---|---|---|
| Uso del término "ET potencial" | Definiciones ambiguas, desaconsejadas por FAO-56 Rev. 1 | Comparaciones incoherentes entre informes | Usar solo $ET_o$, $ET_c$ y $ET_{c,\text{act}}$, con su definición |
| Aplicar $ET_o$ y $K_c$ de campo abierto dentro de un invernadero | FAO-56 Rev. 1 no cubre ambientes protegidos. Dentro, la radiación y el viento son mucho menores y los $K_c$ de cultivos tutorados son mayores | Demanda sobrestimada si se usa la $ET_o$ exterior. $K_c$ subestimados si se usan los de campo abierto | Usar las ecuaciones calibradas para invernadero (FAO PPP 217, Tabla 3) solo en condiciones comparables a Almería. En otros casos, medir directamente por balance gravimétrico (capítulo 12) |
| Usar la Ec. (1.6) en el borde de un campo rodeado de terreno seco | Advección local de aire seco o caliente | $ET$ real mayor que la que predice el balance vertical | Medir lejos del borde, con *fetch* suficiente |
| Factor 0,408 con temperaturas muy distintas de 20 °C | $\lambda$ varía con $T$ (Ec. 1.4) | Error pequeño: en el caso de la sección 1.5, cerca de 0,5 % a 26 °C | Declarar el criterio. Para el cálculo de FAO-PM, mantener 2,45 MJ/kg por coherencia con la fuente |
| BREB con el suelo seco | $BR$ crece y el error relativo de la $ET$ aumenta | $ET$ poco fiable en períodos de déficit | Preferir otro método en estrés hídrico o reportar la incertidumbre |
| Covarianza de remolinos sin corrección de cierre | $H + \lambda ET$ subestima $R_n - G$, a menudo hasta en un 30 % | $ET$ subestimada | Medir $R_n$ y $G$ e identificar y corregir el error de cierre |
| Balance hídrico en períodos diarios con sensores de baja exactitud | El error de $\Delta SW$ es comparable a la $ET$ diaria | $ET$ diaria sin significado | Agregar a una semana o diez días, o calibrar los sensores (capítulos 10 y 11) |
| Ignorar la percolación profunda tras riegos grandes | El drenaje dura uno o más días y se confunde con $ET$ | $ET$ sobrestimada | Medir el drenaje, regar con láminas que no superen la capacidad de retención, cerrar el balance tras el drenaje |
| Lisímetro con vegetación distinta de la del entorno | Efecto *clothesline*, efecto *bloom*, radiación desde las paredes | $ET$ y $K_c$ sobrestimados | Vegetación idéntica dentro y fuera, *fetch* de 50 m o más, bordes delgados |
| Flujo de savia para estimar el riego de un cultivo joven | No mide la evaporación del suelo | Subestima la $ET$ cuando el suelo está húmedo y descubierto | Combinar con una estimación de la evaporación o usar otro método |
| Índice de vegetación para detectar estrés breve | El índice no cambia aunque los estomas se cierren | No detecta el déficit | Usar balance de energía térmico (RSSEB) o mediciones en suelo y planta |
| Confundir requerimiento hídrico con requerimiento de riego | Se omiten la precipitación efectiva, el lavado de sales y la desuniformidad | Lámina bruta mal dimensionada | Calcular el requerimiento de riego por separado (capítulos 4 y 13) |

---

## 1.5 Caso de estudio: comparación entre balance de energía y balance hídrico

### Planteamiento

Una parcela hortícola de 0,25 ha, en campo abierto, plana y con nivel freático profundo, se riega por goteo. Durante 7 días con cobertura completa del suelo se cuenta con dos estimaciones independientes de la $ET$.

**Advertencia:** los datos son hipotéticos y se eligieron con fines didácticos. No son mediciones publicadas ni deben usarse como valores de referencia.

| Dato | Valor | Unidad | Origen |
|---|---|---|---|
| Radiación neta media diaria, $R_n$ | 14,2 | MJ/(m²·día) | Radiómetro neto |
| Flujo de calor al suelo medio, $G$ | 0,4 | MJ/(m²·día) | Placas de flujo |
| Razón de Bowen media, $BR$ | 0,25 | adimensional | Sistema BREB |
| Temperatura media del aire, $T$ | 26 | °C | Estación |
| Riego acumulado, $I$ | 28 | mm | Caudalímetro |
| Precipitación acumulada, $P$ | 6 | mm | Pluviómetro |
| Escorrentía, $RO$ | 0 | mm | Terreno plano y riego localizado |
| Percolación profunda estimada, $DP$ | 3 | mm | Lisímetro de drenaje |
| Ascenso capilar, $CR$, y flujo subsuperficial, $\Delta SF$ | 0 | mm | Nivel freático profundo, terreno plano |
| $\theta$ media inicial del perfil | 0,245 | m³/m³ | Sondas de humedad |
| $\theta$ media final del perfil | 0,232 | m³/m³ | Sondas de humedad |
| Profundidad de la zona radicular, $Z_r$ | 0,40 | m | Excavación de raíces |

### Paso 1 — $ET$ por balance de energía

Con la Ec. (1.8):

$$
\lambda ET = \frac{14{,}2 - 0{,}4}{1 + 0{,}25} = \frac{13{,}8}{1{,}25} = 11{,}04\ \text{MJ}/(\text{m}^2\cdot\text{día})
$$

Conversión a lámina con los dos criterios de la Ec. (1.5):

- **Con $\lambda$ = 2,45 MJ/kg (factor 0,408):** $ET$ = 11,04 × 0,408 = 4,50 mm/día.
- **Con $\lambda(T)$ de la Ec. (1.4):** $\lambda$ = 2,501 − 0,002361 × 26 = 2,4396 MJ/kg, y $ET$ = 11,04 / 2,4396 = 4,53 mm/día.

La diferencia entre ambos criterios es cerca de 0,5 %, muy inferior a la incertidumbre de los métodos de campo. En adelante se usa 4,53 mm/día.

### Paso 2 — Volumen y caudal equivalentes

- Volumen diario: $V$ = 4,53 mm/día × 10 m³/(ha·mm) × 0,25 ha = 11,3 m³/día.
- Caudal continuo equivalente: 11,3 m³/día × 1000 L/m³ / 86 400 s/día = 0,131 L/s.
- Comprobación con la Tabla 1.1: 4,53 × 0,116 L/(s·ha) × 0,25 ha = 0,131 L/s. ✔
- Volumen en 7 días: 11,3 × 7 = 79,2 m³.

### Paso 3 — $ET$ por balance hídrico

Cambio de almacenamiento con la Ec. (1.10):

$$
\Delta SW = (0{,}232 - 0{,}245)\ \text{m}^3/\text{m}^3 \times 0{,}40\ \text{m} \times 1000\ \text{mm/m} = -5{,}2\ \text{mm}
$$

El signo negativo indica que el suelo perdió agua. Con la Ec. (1.9):

$$
ET = 28 + 6 - 0 - 3 + 0 - 0 - (-5{,}2) = 36{,}2\ \text{mm en 7 días} = 5{,}17\ \text{mm/día}
$$

### Paso 4 — Discrepancia e incertidumbre

- **Discrepancia entre métodos:** 5,17 − 4,53 = 0,65 mm/día, es decir, cerca de 14 % respecto del balance de energía.
- **Hipótesis de trabajo:** supóngase que cada lectura de $\theta$ tiene una incertidumbre estándar de ±0,02 m³/m³ y que las lecturas inicial y final son independientes. Este valor es un supuesto del ejercicio, no una especificación de sensor. La exactitud real de cada sensor se determina por calibración en los capítulos 10 y 11.
- **Propagación a $\Delta SW$:** la incertidumbre de una diferencia de dos lecturas independientes es

$$
u(\Delta SW) = \sqrt{2} \times 0{,}02\ \text{m}^3/\text{m}^3 \times 0{,}40\ \text{m} \times 1000\ \text{mm/m} = 11{,}3\ \text{mm}
$$

- **Efecto sobre la $ET$ media del período:** 11,3 mm / 7 días = ±1,6 mm/día.

### Paso 5 — Interpretación

1. Con la incertidumbre supuesta de $\theta$, la discrepancia de 0,65 mm/día está dentro de la incertidumbre del balance hídrico (±1,6 mm/día). Los dos métodos **no se contradicen**, pero el balance hídrico casi no discrimina.
2. Si el mismo cálculo se hiciera en **un solo día**, la incertidumbre sería ±11,3 mm/día, más del doble de la propia $ET$. Esto cuantifica la advertencia de FAO-56 Rev. 1: el balance hídrico solo da $ET$ diaria fiable con sensores muy exactos.
3. Las dos vías para reducir la incertidumbre son **alargar el período**, porque el error de $\Delta SW$ se reparte entre más días, y **mejorar la exactitud de $\theta$** mediante calibración específica. Esta segunda vía motiva los módulos 2 y 3 del libro.
4. La percolación profunda también tiene incertidumbre: un error de 3 mm en $DP$ desplaza la $ET$ en 0,43 mm/día. En riegos localizados conviene medirla, no suponerla.

```python
"""Caso de estudio 1.5: balance de energía frente a balance hídrico (datos hipotéticos)."""
import math

# Balance de energía (Ec. 1.8 y 1.4)
Rn, G, BR, T = 14.2, 0.4, 0.25, 26.0          # MJ/(m2·día), MJ/(m2·día), -, °C
lam_et = (Rn - G) / (1 + BR)                   # MJ/(m2·día)
lam = 2.501 - 2.361e-3 * T                     # MJ/kg
et_eb = lam_et / lam                           # mm/día (rho_w = 1000 kg/m3)

# Balance hídrico (Ec. 1.9 y 1.10)
I, P, RO, DP, CR, dSF = 28, 6, 0, 3, 0, 0      # mm en 7 días
Zr, th0, th1, dias = 0.40, 0.245, 0.232, 7
dSW = (th1 - th0) * Zr * 1000                  # mm
et_wb = (I + P - RO - DP + CR - dSF - dSW) / dias

# Incertidumbre (supuesto didáctico: u(theta) = 0,02 m3/m3 por lectura)
u_theta = 0.02
u_et = math.sqrt(2) * u_theta * Zr * 1000 / dias

print(f"lambda*ET = {lam_et:.2f} MJ/(m2·día); ET balance de energía = {et_eb:.2f} mm/día")
print(f"dSW = {dSW:.1f} mm; ET balance hídrico = {et_wb:.2f} mm/día")
print(f"Discrepancia = {et_wb - et_eb:.2f} mm/día; u(ET) balance hídrico = ±{u_et:.1f} mm/día")
```

---

## 1.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** Clasifique cada situación como $ET_o$, $ET_c$ o $ET_{c,\text{act}}$:

- (a) pasto de referencia regado, calculado con datos de una estación;
- (b) maíz sano, bien fertilizado y sin déficit hídrico en un campo de 50 ha;
- (c) el mismo maíz con salinidad en el suelo;
- (d) un huerto joven con plagas;
- (e) tomate con riego óptimo en un lote extenso.

*Criterio de verificación:* (a) $ET_o$; (b) $ET_c$; (c) $ET_{c,\text{act}}$; (d) $ET_{c,\text{act}}$; (e) $ET_c$. La justificación debe citar el factor que define cada concepto: solo clima, condiciones estándar o desviación de ellas.

**A2.** Un informe técnico reporta la "ET potencial" de una finca bajo invernadero calculada con Penman-Monteith. Señale los dos problemas metodológicos.

*Criterio de verificación:* (1) el término "ET potencial" es ambiguo y FAO-56 Rev. 1 lo desaconseja; (2) la metodología de $ET_o$ de FAO-56 Rev. 1 no se aplica a invernaderos. Para obtener la máxima puntuación debe añadirse que FAO PPP 217 documenta una versión de Penman-Monteith adaptada (resistencia aerodinámica fija de 295 s/m) que solo está validada en invernaderos de plástico mediterráneos, y que con datos meteorológicos exteriores la demanda se sobrestima.

**A3.** Se quiere medir el agua que consume un árbol frutal adulto aislado, sin interesar la evaporación del suelo. ¿Qué método de la sección 1.2.9 elegiría y qué calibración requiere?

*Criterio de verificación:* flujo de savia por pulso de calor o disipación térmica, porque el tronco supera unos 40 mm de diámetro. Requiere calibración para cada nueva aplicación, idealmente con lisímetro de pesada o haciendo pasar agua por secciones del tallo. Debe mencionarse que no mide la evaporación del suelo.

**A4.** Explique por qué un sistema de covarianza de remolinos con buenos datos puede presentar falta de cierre del balance de energía, y por qué el cierre no sirve por sí solo como control de calidad.

*Criterio de verificación:* debe nombrar al menos tres causas citadas por la fuente (advección horizontal, almacenamiento de calor en el dosel, energía de la fotosíntesis, divergencia de flujo, errores del anemómetro sónico, separación entre sensores, errores en $R_n$ o $G$). Debe concluir que puede haber error de cierre con datos buenos, y viceversa.

**A5.** ¿Por qué el goteo reduce la evaporación del suelo en un huerto joven más que en uno adulto con cobertura completa?

*Criterio de verificación:* en el huerto joven, la mayor parte de la $ET$ procede de la evaporación del suelo y el goteo deja seca la mayor parte de la superficie. Con cobertura completa, la transpiración supera el 90 % de la $ET$ y el margen de ahorro en evaporación es menor.

### B. Problemas de cálculo

**B1.** Una parcela de 3,5 ha tiene una $ET_c$ de 6,2 mm/día. Calcule el volumen diario en m³ y el caudal continuo equivalente en L/s.

*Criterio de verificación:* 217 m³/día y 2,51 L/s. Comprobación con la Tabla 1.1: 6,2 × 0,116 × 3,5 = 2,52 L/s. La diferencia con 2,51 L/s se debe al redondeo del factor 0,116.

**B2.** Una superficie recibe una energía disponible de 9,8 MJ/(m²·día), toda usada en evaporar, a 12 °C. Calcule la lámina con el factor 0,408 y con $\lambda(T)$, y el error relativo entre ambos.

*Criterio de verificación:* 4,00 mm/día con el factor 0,408. Con la Ec. (1.4), $\lambda$ = 2,4727 MJ/kg y la lámina es 3,96 mm/día. El error relativo es cerca de 0,9 %.

**B3.** Con $R_n$ = 16,0 MJ/(m²·día), $G$ = 0,8 MJ/(m²·día) y $BR$ = 0,6, calcule $\lambda ET$, $H$ y $ET$ en mm/día con $\lambda$ = 2,45 MJ/kg. Verifique que se cumple la Ec. (1.6).

*Criterio de verificación:* $\lambda ET$ = 9,50 MJ/(m²·día), $H$ = 5,70 MJ/(m²·día), $ET$ = 3,88 mm/día. La suma $R_n - G - \lambda ET - H$ debe dar 0.

**B4.** En 10 días, una parcela recibe $I$ = 40 mm y $P$ = 0 mm, con $RO$ = $CR$ = $\Delta SF$ = 0 y $DP$ = 5 mm. La humedad media del perfil ($Z_r$ = 0,60 m) pasa de 0,280 a 0,255 m³/m³. Calcule la $ET$ media diaria. Después, suponiendo una incertidumbre de ±0,015 m³/m³ por lectura independiente, calcule la incertidumbre de esa $ET$ media.

*Criterio de verificación:* $\Delta SW$ = −15,0 mm; $ET$ = 50,0 mm en 10 días, es decir, 5,00 mm/día. La incertidumbre es $\sqrt{2}$ × 0,015 × 600 / 10 = ±1,27 mm/día.

**B5.** Un contenedor de 0,25 m de diámetro pierde 410 g en 24 horas, sin drenaje. Calcule la $ET$ en mm/día referida al área del contenedor y la resolución de balanza necesaria para detectar 0,01 mm.

*Criterio de verificación:* $A$ = 0,0491 m²; $ET$ = 8,35 mm/día; resolución necesaria de unos 0,49 g, por lo que basta una balanza de 0,1 g.

---

## 1.7 Resumen de estado

1. La $ET$ es la suma de evaporación y transpiración. Su partición pasa de casi toda evaporación en la siembra a más de 90 % de transpiración con cobertura completa.
2. FAO-56 Rev. 1 define $ET_o$ (solo clima), $ET_c = K_c \, ET_o$ (condiciones estándar) y $ET_{c,\text{act}} = K_s \, K_c \, ET_o$ (condiciones reales). Para invernaderos, FAO PPP 217 da adaptaciones validadas solo en Almería; fuera de ahí se mide directamente.
3. Las conversiones básicas son 1 mm/día = 10 m³/(ha·día) = 1 L/(m²·día) = 2,45 MJ/(m²·día), con $\lambda$ = 2,45 MJ/kg (o la Ec. 1.4 si se quiere en función de $T$).
4. Las ecuaciones físicas son el balance de energía $R_n - G - \lambda ET - H = 0$ y el balance hídrico $ET = I + P - RO - DP + CR - \Delta SF - \Delta SW$. Este último solo da valores diarios fiables con sensores de humedad muy exactos.
5. El capítulo 2 calcula $ET_o$ con la ecuación FAO Penman-Monteith a partir de datos meteorológicos diarios, que es el método estándar para el término climático de las Ec. (1.1) y (1.2).
