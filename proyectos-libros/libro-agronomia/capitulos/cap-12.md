# Capítulo 12 — Balance gravimétrico directo en contenedores

**Módulo 4 — Hidráulica aplicada a contenedores, viveros y uniformidad de riego**

**Prerrequisitos:**

- **Capítulo 4:** balance hídrico de la zona radicular, láminas y tiempos de riego.
- **Capítulo 5:** relación masa-volumen ($\rho_w$ = 1 g/mL, es decir, 1 g de agua = 1 mL) y propagación de incertidumbre según la GUM.
- **Capítulo 7:** propiedades del sustrato (porosidad total $TP$, capacidad de contenedor $CC$, espacio de aire $AS$, con $TP = CC + AS$), dependencia de $CC$ con la altura del contenedor (Ec. 7.7) y envejecimiento de la corteza (ALT18).
- **Capítulo 3:** coeficiente de cultivo y límite $K_{c,\max}$, del orden de 1,2 en FAO-56.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **F4** | Criscione, K. *Measuring Nursery Plant Water Use in Containers* (SPES-750P). Virginia Cooperative Extension. | `fuentes/VTech_Container_Irrigation.pdf`. Pp. 1–2. |
| **LF** | Owen, J. S., LeBude, A. V., Fulcher, A., Stanley, J. y Oki, L. R. (2019). *Leaching Fraction: A Tool to Schedule Irrigation for Container-Grown Nursery Crops* (SPES-128P). Virginia Cooperative Extension. | `fuentes/VCE_SPES128P_LeachingFraction_2019.pdf`. Pp. 1, 3–7. |
| **EP458** | Million, J. y Yeager, T. (2012). *Measuring the Irrigation Requirement of Container-Grown Nursery Plants* (ENH1197). UF/IFAS EDIS. https://doi.org/10.32473/edis-ep458-2012. Copia de archivo. | `fuentes/UF_IFAS_ENH1197_IrrigationRequirement_2012.pdf`. Pp. 1–4. |
| **MY15** | Million, J. B. y Yeager, T. H. (2015). Capture of sprinkler irrigation water by container-grown ornamental plants. *HortScience*, 50(3), 442–446. https://doi.org/10.21273/HORTSCI.50.3.442 (acceso libre). | `fuentes/Million_Yeager_2015_HortSci_CaptureFactor_texto_exa.txt`. Texto HTML sin paginar: se cita por sección. |
| **LIS21** | McCauley, D., Levin, A. y Nackley, L. (2021). Reviewing mini-lysimeter controlled irrigation in container crop systems. *HortTechnology*, 31(6), 634–641. https://doi.org/10.21273/HORTTECH04826-21 (acceso abierto). | `fuentes/McCauley_2021_HortTech_MiniLysimeter_texto_exa.txt`. Por sección. |
| **KRE21** | Kremer, C., Faúndez, C., Beyá-Marshall, V., Franck, N. y Muñoz-Aravena, V. (2021). Transpiration-use efficiency of young cactus pear plants (*Opuntia ficus-indica* L.). *Int. J. Agric. Nat. Resour.*, 48(2), 115–124. https://doi.org/10.7764/ijanr.v48i2.2255 (CC BY 4.0). | `fuentes/Kremer_2021_IJANR_Opuntia_GrowthCorrection.pdf`. Pp. 116–118 (página impresa = PDF + 114). |
| **WAR09** | Warsaw, A. L., Fernandez, R. T., Cregg, B. M. y Andresen, J. A. (2009). Water conservation, growth, and water use efficiency of container-grown woody ornamentals irrigated based on daily water use. *HortScience*, 44(5), 1308–1318. https://doi.org/10.21273/HORTSCI.44.5.1308 (acceso libre). | `fuentes/Warsaw_2009_HortSci_DailyWaterUse_texto_exa.txt`. Por sección. |
| **F5** | FAO (2013). *Good Agricultural Practices for greenhouse vegetable crops*, PPP 217: cap. 6 (Gallardo, Thompson y Fernández) y cap. 12 (Savvas, Gianquinto, Tuzel y Gruda, *Soilless culture*). | `fuentes/FAO_PPP217_Greenhouse_GAP_2013.pdf`. Pp. 128–129 y 340 (página impresa = PDF − 16). |
| **NCSU**, **ALT18** | Como en el capítulo 7. | NCSU pp. 6–7, 18 y 24; ALT18 Tabla 1 (p. 1886). |

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **PDF de ASHS (HortScience y HortTechnology).** El sitio de la editorial devuelve un error de CloudFront a `curl` tanto en el PDF como en el HTML. No se eludió el bloqueo. Como los artículos son de acceso libre o abierto, su texto HTML se leyó con `exa` y se guardó como `.txt`, igual que ZHU en el capítulo 9. Las ecuaciones de MY15 se publican como imagen y no se recuperaron.
- **UT Extension PB 1836** (*Nursery Irrigation*, citada por F4): el enlace de F4 devuelve "Not Found". Existe un enlace alternativo citado por LF, pero no se usó.
- **Beeson (2011)**, *Agric. Water Manage.* 98:967–976 (lisímetros de pesada en sustratos de baja densidad), y **Misra *et al.* (2011)**, *J. Hydrol.* 406:113–118 (calibración de celdas de carga): son de pago. Solo se usan a través de la revisión LIS21, que los resume.
- **White y Vasilcik (1972)**, *HortScience* 7:243, sobre la magnitud del crecimiento frente al consumo diario: solo se vio un fragmento en la búsqueda y no se usa.

**Método de verificación.** Los módulos Python de las secciones 12.3.5 y 12.5 hacen lo siguiente:

- reproducen los cuatro ejemplos resueltos de EP458 (ET, factor de captura, DU y tiempo de riego) y los dos de LF (fracción por volumen y ajuste de tiempo);
- comprueban la coherencia entre milímetros y litros por contenedor de WAR09;
- calculan $CC = TP - AS$ con NCSU y WAR09 y las medias de la Tabla 1 de ALT18;
- contrastan la premisa del CF máximo de MY15 con sus valores medidos y la conversión de onzas de F4;
- resuelven el caso de estudio con datos hipotéticos explícitos.

---

## 12.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Plantear el balance de masa de un contenedor (Ecs. 12.1 y 12.2) y medir con F4 el consumo real (ET) en mL por contenedor y día, con el protocolo de saturar, drenar 1 h, pesar y repesar a las 24 h.
2. Convertir el consumo a lámina (mm/día) sobre el área superior del contenedor y sobre el área asignada (Ecs. 12.3 y 12.4). Explicará por qué los "coeficientes de cultivo" de contenedor superan con creces a $K_{c,\max}$.
3. Medir el agua disponible hasta el marchitamiento (Ec. 12.5) y compararla con la capacidad de contenedor del sustrato.
4. Medir la fracción de lixiviación por volumen y por peso (Ecs. 12.6 y 12.7) y ajustar el tiempo de riego hacia una fracción objetivo (Ec. 12.8).
5. Medir el factor de captura del dosel bajo aspersión (Ec. 12.9) y combinarlo con la uniformidad para calcular el requerimiento de riego y su tiempo (Ecs. 12.11 a 12.13).
6. Corregir el balance por el aumento de masa fresca de la planta y por la deriva térmica de las celdas de carga (Ec. 12.14).

### Alcance

- **Incluye:**
  - contenedores de vivero y macetas de invernadero bajo aspersión, microaspersión o goteo;
  - pesada manual (báscula) y automática (minilisímetros con celda de carga);
  - sustratos orgánicos e inertes.
- **No incluye:**
  - el diseño hidráulico del sistema de riego y el procedimiento completo de la prueba de uniformidad, que corresponden al capítulo 13 (aquí solo se usa la DU como dato);
  - la transformación del consumo en consignas de humedad para sensores, que corresponde al capítulo 14.
- **Relación con capítulos vecinos.**
  - El capítulo 11 terminó proponiendo campañas gravimétricas como referencia de campo para vigilar sondas.
  - En contenedor, la referencia más directa es pesar el contenedor entero: no hay que muestrear, no se destruye nada y se integra todo el volumen de raíces.

---

## 12.2 Fundamento físico

### 12.2.1 Balance de masa del contenedor

La masa de un contenedor en producción se descompone así:

$$
m(t) = m_c + m_s + m_w(t) + m_p(t) \tag{12.1}
$$

donde:

- $m$ es la masa total (g);
- $m_c$ es la masa del contenedor vacío y $m_s$ la del sustrato seco, ambas constantes a corto plazo;
- $m_w$ es la masa de agua retenida;
- $m_p$ es la masa fresca de la planta (parte aérea y raíces).

Entre dos pesadas en $t_1$ y $t_2$, la conservación de masa con riego $I$, drenaje $D$ y consumo $ET$ da:

$$
ET = \frac{(m_1 - m_2) + \rho_w\,(I - D) + \Delta m_p}{\rho_w} \tag{12.2}
$$

donde:

- $ET$ es el agua evaporada y transpirada entre ambas pesadas (mL);
- $m_1$ y $m_2$ son las masas en $t_1$ y $t_2$ (g);
- $I$ y $D$ son el riego que entró y el drenaje que salió (mL);
- $\Delta m_p = m_p(t_2) - m_p(t_1)$ es el aumento de masa fresca de la planta (g);
- $\rho_w$ = 1 g/mL (LF, p. 5; EP458, p. 2).

**Lectura de la Ec. 12.2.**

- Si no hay riego ni drenaje entre pesadas, el consumo es la pérdida de masa más lo que creció la planta. El crecimiento **enmascara** consumo, porque la planta retiene parte del agua y del carbono en su propia masa.
- KRE21 (Ec. 1, p. 117) escribe la misma relación para la transpiración: $A_{ti} = M_{ai} - M_{bi} - E_i + G_f$, donde $E_i$ es la evaporación medida en macetas sin planta y $G_f$ el factor de crecimiento.
- Según LIS21 (sección *Mini-lysimeter systems*), el balance es válido "during most periods during which ET is the only water flux". **No** es válido durante el riego y el drenaje, que deben medirse aparte. Una opción es un contenedor dentro de otro que recoja el drenaje.

### 12.2.2 El protocolo de 1 h y 24 h y sus variantes

**F4 (p. 2):**

1. Esperar un periodo soleado sin lluvia prevista durante varios días.
2. Regar abundantemente "to fill the substrate pores with water".
3. Dejar drenar "approximately one hour".
4. Pesar ($m_{1h}$).
5. Repesar a las 24 h ($m_{24}$).

La diferencia es el agua consumida en 24 h y el volumen necesario para volver a llenar el sustrato (Ec. 12.2 con $I = D = 0$).

**Por qué 1 h.** La primera pesada debe hacerse cuando el drenaje gravitacional ha terminado; el sustrato está entonces en su capacidad de contenedor (NCSU, p. 6). LF (p. 5) usa la misma espera de una hora para medir el lixiviado. Si se pesa antes, el drenaje que aún sale se contabiliza como consumo y el ET se sobrestima (criterio editorial).

**Variantes publicadas:**

| Fuente | Primera pesada | Segunda pesada | Qué mide |
|---|---|---|---|
| F4 (p. 2) | 1 h tras el riego | 24 h después | Consumo de 24 h |
| EP458 (p. 2) | Temprano, tras el riego y el drenaje, "before appreciable water loss" | Al final del día | Consumo diurno, la mayor parte del diario |
| WAR09 (*Materials and methods*) | 1 h tras el riego | ~24 h después, antes del siguiente riego | Consumo diario (DWU), con sensor de humedad × 9,7 L de sustrato |
| LIS21 (*Irrigation control*) | Riego nocturno; peso a capacidad de contenedor | Peso a capacidad de contenedor del día siguiente | Consumo diario; el aumento de peso se atribuye al crecimiento |

EP458 (p. 2) pide registrar las masas "to nearest 0.01 kg" y que los contenedores estén bien regados, para que el ET no quede limitado por falta de agua.

### 12.2.3 De volumen a lámina: área del contenedor y área asignada

El consumo se expresa en lámina dividiendo el volumen por un área:

$$
L = 10\,\frac{V}{A} \tag{12.3}
$$

donde:

- $L$ es la lámina (mm);
- $V$ es el volumen (mL = cm³);
- $A$ es el área de referencia (cm²);
- el factor 10 convierte cm en mm.

EP458 (p. 2) y MY15 (introducción) usan el **área superior del contenedor**, $A_c = \pi d^2/4$. Ese es el área sobre la que debe caer el agua de aspersión para entrar al contenedor.

Para comparar con la $ET_o$ de FAO-56, sin embargo, la superficie que reparte la energía disponible es el **área asignada** a cada contenedor, $A_a$, que depende del marco de plantación. MY15 (*Expt. 2*) define la razón de áreas

$$
AR = \frac{A_a}{A_c} \tag{12.4}
$$

donde:

- $A_a$ es el área asignada por contenedor (cm²), por ejemplo $s^2$ en un marco cuadrado de lado $s$;
- $AR$ es adimensional y nunca es menor que 1.

La misma ET en mL da una lámina $AR$ veces mayor sobre $A_c$ que sobre $A_a$.

**Consecuencia:** el cociente $ET/ET_o$ calculado sobre el área del contenedor no es un $K_c$ de FAO-56 y puede superar con creces a $K_{c,\max}$.

- WAR09 (*Materials and methods* y *Results*) estimó $K_C$ como riego total del tratamiento de 100 % DWU entre la ETP acumulada. Obtuvo de 1,6 a 3,8, de 1,6 a 3,7 y de 3,1 a 6,8 en tres años, y clasificó las especies como de consumo bajo ($K_C$ < 2), moderado y alto ($K_C$ ≥ 3).
- Esos valores, muy superiores al techo físico de cerca de 1,2 para una superficie continua (capítulo 3), solo tienen sentido sobre el área del contenedor, o sobre la lámina aplicada por un aspersor que también moja los pasillos.
- **Criterio editorial:** reportar siempre el área de referencia junto al consumo y usar $A_a$ para comparar con $ET_o$.

### 12.2.4 Agua disponible hasta el marchitamiento

F4 (p. 2) propone, tras la pesada de 24 h, suspender el riego hasta que las plantas empiecen a marchitarse y volver a pesar. La diferencia con la pesada de 1 h es

$$
AW = \frac{m_{1h} - m_{\text{march}}}{\rho_w}, \qquad aw = \frac{AW}{V_s} \tag{12.5}
$$

donde:

- $AW$ es el agua disponible hasta el marchitamiento (mL);
- $m_{\text{march}}$ es la masa al inicio del marchitamiento (g);
- $V_s$ es el volumen de sustrato (mL);
- $aw$ es la fracción volumétrica equivalente.

Según F4 (p. 2), $AW$ es el agua que la planta puede usar, "the middle ground between the volume of water at maximum substrate water storage and at plant wilt". $AW/ET$ da los días de autonomía de la planta sin riego.

**Comparación con el sustrato.**

- El agua a capacidad de contenedor es $CC \cdot V_s$, pero no toda está disponible: parte queda retenida a tensiones que la planta no vence.
- La $CC$ del porómetro se mide en un núcleo de 7,6 cm y baja en contenedores más altos (NCSU, p. 6; Ec. 7.7).
- $CC$ cambia con la edad de la corteza: sube de 29,9 % a 50,8 % entre corteza fresca y envejecida (ALT18, Tabla 1; capítulo 7).
- Por eso la pesada directa en el propio contenedor es la medida operativa del agua disponible, y debe repetirse con cada lote de sustrato y conforme envejece (criterio editorial).

### 12.2.5 Fracción de lixiviación

LF (p. 1) define la fracción de lixiviación como el cociente entre el volumen que sale por el fondo y el volumen aplicado. Propone dos métodos.

**Por volumen (LF, pp. 4–5):** un contenedor vacío junto a la planta recoge lo aplicado y un balde estanco bajo la maceta recoge el lixiviado una hora después de terminar el riego:

$$
LF_v = \frac{V_L}{V_{A,\text{vacío}}} \tag{12.6}
$$

donde:

- $V_L$ es el lixiviado (mL);
- $V_{A,\text{vacío}}$ es el agua recogida por el contenedor vacío (mL).

Como el dosel puede canalizar agua que caería fuera, $LF_v$ "can exceed 1.0" (LF, p. 4). En ese caso no sirve para ajustar el tiempo de riego (LF, p. 7).

**Por peso (LF, pp. 5–6):** se pesan el balde vacío y la maceta antes del riego, y ambos una hora después. Así se mide lo que realmente entró:

$$
LF_p = \frac{W_L}{W_L + W_R} \tag{12.7}
$$

donde:

- $W_L$ es la masa de lixiviado (g);
- $W_R$ es el aumento de masa de la maceta, es decir, el agua retenida (g).

$LF_p \le 1$ siempre, y la ecuación incorpora el factor de captura (LF, p. 5).

**Objetivos y ajuste.**

- **Según la CE del agua aplicada (LF, Tabla 1, p. 3):**
  - 0,3 si supera 2,0 dS/m;
  - 0,2 a 1,5 dS/m;
  - 0,1 por debajo de 1,0 dS/m.
  
  Entre los escalones la tabla no da valor. Se toma el superior (criterio editorial).
- **Objetivo habitual:** de 0,15 a 0,30. Al empezar conviene una LF cercana a 0,5, medida cada dos semanas (LF, pp. 6–7).
- **En invernaderos mediterráneos con sustrato:** se usan LF de 20 a 40 % (F5, cap. 6, p. 128). En sistemas abiertos sin suelo no debería pasar de 25–35 % (F5, cap. 12, p. 340).
- **Volumen inicial por riego:** F5 (p. 128) lo cifra en el 5 a 10 % del agua disponible del sustrato más la fracción de lixiviación.

El ajuste del tiempo de riego (LF, p. 7) es

$$
T_A = t\,(LF_T - LF_M) \tag{12.8}
$$

donde:

- $T_A$ es la corrección del tiempo (min), negativa si sobra agua;
- $t$ es la duración del último riego (min);
- $LF_T$ es la fracción objetivo;
- $LF_M$ es la media medida en al menos tres plantas de la zona (LF, p. 6).

La regla es proporcional y "works best when LFM and LFT do not differ widely" (LF, p. 7).

**Limitación:** tras trasplantar, antes de que las raíces colonicen el contenedor, la regla tiende a dejar el sustrato demasiado húmedo (LF, p. 7).

### 12.2.6 Interceptación por dosel: el factor de captura

Bajo aspersión, el dosel puede desviar agua hacia el contenedor o fuera de él. MY15 y EP458 (p. 2) definen el factor de captura:

$$
CF = \frac{V_p}{V_o} \tag{12.9}
$$

donde:

- $V_p$ es el agua que entra al contenedor con planta, medida por el aumento de masa del conjunto contenedor-balde (mL);
- $V_o$ es la que entraría al mismo contenedor sin planta, igual a la lámina recogida en vasos multiplicada por $A_c$ (mL).

Si $CF > 1$, el dosel canaliza agua que caería entre contenedores; si $CF < 1$, la desvía.

**Evidencia (MY15):**

- **Por especie y forma del dosel** (*Expt. 1*):
  - En 11 especies de tamaño comercial, CF fue de 1,2 a 4,2.
  - Los valores más bajos corresponden a cubresuelos de dosel colgante (*Agapanthus*) y a portes globosos (azalea: 1,5 y 1,8 en contenedores de 16 y 27 cm).
  - Los más altos, de 2,3 a 4,2, a arbustos erguidos y extendidos (*Ligustrum*, *Podocarpus*, *Viburnum*).
- **Por tamaño de la planta** (*Expt. 2*): CF crece con el índice de tamaño, que es la media de altura y anchura. La captura aumenta cuando ese índice se acerca al diámetro del contenedor.
- **Por separación** (*Expt. 2*): si queda menos de un diámetro entre contenedores, el área disponible limita CF.
- **Por tipo de aspersor** (*Expt. 3*): los aspersores *wobbler* aumentaron CF un 7 % en contenedores de 27 cm, sin un efecto consistente.

EP458 (p. 1) recuerda que CF "is not applicable for drip and directed-spray irrigation systems".

**CF máximo.** MY15 (*Expt. 2*) indica que el CF teórico máximo es $AR$. Añade que limitar la captura "to 80% of the water that would fall between containers if no plant was there" dio resultados razonables, y que su Ec. 3 simplifica esa premisa. La ecuación se publica como imagen. La lectura literal de la premisa sería

$$
CF_{\max} = 1 + f\,(AR - 1), \qquad f = 0{,}8 \tag{12.10}
$$

donde $f$ es la fracción del agua que cae fuera del contenedor que el dosel puede captar.

Sin embargo, la Ec. 12.10 da 2,12 para $AR$ = 2,4 y 2,36 para $AR$ = 2,7, mientras que MY15 reporta CF medidos de 2,2 y 2,5 para esos casos. La forma publicada debe ser otra. `[VERIFICAR EN FUENTE: forma exacta de la Ec. 3 de MY15 para CF_max, publicada como imagen]`. En este capítulo la Ec. 12.10 se usa solo como cota orientativa.

### 12.2.7 Requerimiento de riego: consumo, captura, uniformidad y lixiviación

**Uniformidad (EP458, p. 4).** La uniformidad de distribución del cuarto inferior es

$$
DU = \frac{\bar v_{25\,\%}}{\bar v} \tag{12.11}
$$

donde $\bar v_{25\,\%}$ es la media del 25 % de vasos con menos agua y $\bar v$ la media de todos. El procedimiento completo de la prueba se trata en el capítulo 13.

**Requerimiento (EP458, p. 4).** La lámina que debe aplicar el aspersor, medida en vasos fuera del dosel, es

$$
R = \frac{ET_c}{CF\cdot DU} \tag{12.12}
$$

donde:

- $R$ es la lámina por aplicar (cm);
- $ET_c$ es el consumo del contenedor expresado sobre $A_c$ (cm).

El tiempo de riego es $R$ dividido por la tasa de aplicación del sistema.

**Lixiviación.** LF (Fig. 2, p. 3) describe el riego como reposición del consumo $V_T$ más un volumen de lavado $V_L$. Con la definición $LF = V_L/V_A$, el agua que debe **entrar** al contenedor es (derivación algebraica):

$$
V_A = \frac{ET}{1 - LF} \tag{12.13}
$$

Para combinarla con la Ec. 12.12 se sustituye $ET_c$ por $V_A/A_c$.

**Criterio editorial sobre DU y LF.** Dividir por DU ya hace que el contenedor medio reciba agua de más. Esa agua sale como lixiviado: con DU = 0,80, el exceso equivale a una LF del 20 % en el punto medio. Aplicar a la vez las Ecs. 12.12 y 12.13 puede duplicar el margen. Se recomienda:

1. calcular el tiempo con la Ec. 12.12;
2. verificar la LF por peso (Ec. 12.7) en plantas del cuarto más seco y del más húmedo;
3. añadir la Ec. 12.13 solo si la LF medida en las plantas del cuarto seco no alcanza la objetivo.

### 12.2.8 Correcciones por crecimiento y por la balanza

**Crecimiento de la planta.**

- **Método de consigna fija:** se riega hasta recuperar un peso de referencia. LIS21 (*Irrigation control*) advierte que ese peso "must be redefined periodically to account for increases in plant biomass".
- **Método de reposición diaria:** se compara cada día el peso a capacidad de contenedor con el del día anterior y el aumento se atribuye al crecimiento (LIS21). Así se evita recalibrar, siempre que el crecimiento de un día sea despreciable.
- **Corrección a posteriori (KRE21, p. 117):** la masa fresca se estimó con plantas extraídas periódicamente, se ajustó un modelo exponencial frente al tiempo ($R^2$ = 0,99; p. 118) y se sumó el incremento de cada intervalo como $G_f$. La evaporación se midió con macetas sin planta.

**Celdas de carga (LIS21, *Considerations for system accuracy*):**

- **Calibración:** calibrar en seis puntos, cargando de cero a la capacidad y descargando de nuevo, lo que además revela la histéresis.
- **Montaje:** calibrar con la celda ya montada y con el cable definitivo, centrar la carga y alimentar con tensión de excitación estable.
- **Temperatura:**
  - Las celdas "routinely exceed their specification for temperature sensitivity, deviating by as much as 5 g·°C⁻¹".
  - La deriva se corrige con la pendiente del peso frente a la temperatura bajo carga constante.
  - Pesa más en periodos cortos (menos de 1 día) o con consumos pequeños.
  - Se reduce pintando de blanco, aislando o enterrando la celda.

**Incertidumbre de una determinación (GUM; capítulo 5).** Se combinan dos pesadas con resolución $q$ y una deriva térmica no corregida de $k_T$ g/°C con una variación de temperatura $\Delta T$ entre ellas:

$$
u(ET) = \sqrt{2\left(\frac{q}{\sqrt{12}}\right)^2 + \left(\frac{k_T\,\Delta T}{\sqrt 3}\right)^2} \tag{12.14}
$$

donde:

- la resolución se trata como distribución rectangular de anchura $q$;
- la deriva térmica, como rectangular de semiamplitud $k_T\Delta T$ (criterio editorial).

La variabilidad **entre contenedores**, en cambio, se evalúa como tipo A con varios contenedores.

---

## 12.3 Implementación práctica

### 12.3.1 Protocolo A — Consumo de 24 h (F4, EP458)

1. Elegir al menos 5 contenedores representativos por especie y sustrato, incluidos los de consumo alto y bajo conocido (F4, p. 2). Etiquetarlos y medir su diámetro superior en dos direcciones (MY15).
2. Elegir un periodo soleado sin lluvia prevista. Regar hasta saturar y drenar 1 h, sobre una rejilla o separador para que el agua drenada no se reabsorba (LF, p. 5).
3. Pesar con resolución de 0,01 kg o mejor (EP458, p. 2): $m_{1h}$.
4. Devolver los contenedores a su posición y marco habituales: la separación cambia el consumo y la captura.
5. Pesar a las 24 h: $m_{24}$.
6. Calcular ET (Ec. 12.2), su media, la DE y el error estándar entre contenedores. Convertir a lámina sobre $A_c$ y sobre $A_a$ (Ecs. 12.3 y 12.4) y registrar la $ET_o$ del día.

### 12.3.2 Protocolo B — Agua disponible (F4)

1. Tras el protocolo A, suspender el riego.
2. Revisar las plantas al menos dos veces al día. Al primer signo de marchitamiento, pesar: $m_{\text{march}}$.
3. Calcular $AW$ y $aw$ (Ec. 12.5) y la autonomía $AW/ET$.
4. Regar de inmediato. Repetir la prueba con sustrato nuevo y con sustrato envejecido.

### 12.3.3 Protocolo C — Fracción de lixiviación por peso (LF)

1. Pesar el balde estanco vacío y la maceta antes del riego.
2. Encajar la maceta en el balde con un separador, para que el lixiviado no se reabsorba.
3. Ejecutar un riego normal. Si el riego es cíclico, esperar a que termine el último ciclo.
4. Una hora después, separar, pesar el balde (lixiviado $W_L$) y la maceta (retenido $W_R$) y calcular $LF_p$ (Ec. 12.7).
5. Medir al menos 3 plantas por zona, cerca de un aspersor y en el borde (LF, p. 6). Hacerlo en días despejados y cálidos, nunca tras una lluvia que sature (LF, p. 6).
6. Ajustar el tiempo de riego con la Ec. 12.8 y volver a medir a los 3–5 días (LF, p. 7).

### 12.3.4 Protocolo D — Factor de captura (EP458, MY15)

1. Colocar cada contenedor dentro de otro similar forrado con plástico. Sellar el espacio entre ambos para que solo entre agua a través del sustrato; MY15 usó papel de aluminio.
2. Pesar el conjunto justo antes de regar.
3. Colocar vasos colectores sobre el dosel, cerca de los contenedores de ensayo.
4. Aplicar de 0,4 a 0,6 pulgadas (de 1,0 a 1,5 cm) (EP458, p. 3).
5. Pesar el conjunto antes de que haya un ET apreciable y medir el volumen de los vasos.
6. Calcular la lámina aplicada (vasos), la captada (aumento de masa entre $A_c$) y CF (Ec. 12.9). Repetir conforme crecen las plantas, porque CF aumenta con el tamaño (MY15).

### 12.3.5 Módulo Python

```python
"""cap12_balance.py - Balance gravimetrico directo en contenedores (capitulo 12):
ET por pesada, lamina por area, agua disponible, fraccion de lixiviacion,
factor de captura, requerimiento de riego, crecimiento e incertidumbre."""
import math
import numpy as np

RHO_W = 1.0          # g/mL (F42, p. 5; F43, p. 2)
CM_POR_PULG = 2.54


# --- Geometria y conversiones ------------------------------------------------
def area_circulo(d_cm):
    """Area superior de un contenedor o colector circular (cm2)."""
    return math.pi * (d_cm / 2.0) ** 2


def lamina_mm(V_mL, A_cm2):
    """Ec. 12.3: lamina equivalente (mm) de un volumen sobre un area."""
    return 10.0 * V_mL / A_cm2


# --- Balance de masa -----------------------------------------------------------
def et_pesada(m1_g, m2_g, I_mL=0.0, D_mL=0.0, dG_g=0.0):
    """Ec. 12.2: ET (mL) entre dos pesadas, con riego I, drenaje D
    y aumento de masa fresca de la planta dG."""
    return ((m1_g - m2_g) + RHO_W * (I_mL - D_mL) + dG_g) / RHO_W


def agua_disponible(m_1h_g, m_marchitez_g, V_sust_mL):
    """Ec. 12.5: agua disponible hasta el marchitamiento (mL y fraccion vol.)."""
    aw = (m_1h_g - m_marchitez_g) / RHO_W
    return aw, aw / V_sust_mL


# --- Fraccion de lixiviacion -----------------------------------------------------
def lf_volumen(V_lix_mL, V_aplicado_vacio_mL):
    """Ec. 12.6 (F42, p. 5): metodo por volumen; puede exceder 1 si CF > 1."""
    return V_lix_mL / V_aplicado_vacio_mL


def lf_peso(W_lix_g, W_ret_g):
    """Ec. 12.7 (F42, p. 6): metodo por peso; aplicado = lixiviado + retenido."""
    return W_lix_g / (W_lix_g + W_ret_g)


def ajuste_tiempo(t_min, lf_obj, lf_med):
    """Ec. 12.8 (F42, p. 7): T_A = t (LF_T - LF_M), en minutos."""
    return t_min * (lf_obj - lf_med)


def lf_recomendada(ec_agua_dSm):
    """Tabla 1 de F42 (p. 3). Entre 1,0 y 1,5 o entre 1,5 y 2,0 dS/m la tabla
    no da valor: se toma el escalon superior (criterio editorial)."""
    if ec_agua_dSm < 1.0:
        return 0.1
    if ec_agua_dSm <= 1.5:
        return 0.2
    return 0.3


# --- Captura por dosel y requerimiento -----------------------------------------
def factor_captura(V_planta_mL, V_sin_planta_mL):
    """Ec. 12.9 (F44; F43, p. 2): CF = Vp / Vo."""
    return V_planta_mL / V_sin_planta_mL


def cf_max(AR, f=0.8):
    """Ec. 12.10: CF maximo si el dosel capta una fraccion f del agua que cae
    fuera del contenedor (lectura editorial de la premisa de F44)."""
    return 1.0 + f * (AR - 1.0)


def du_cuarto_inferior(vols):
    """Ec. 12.11 (F43, p. 4): media del 25 % mas bajo / media total."""
    v = np.sort(np.asarray(vols, float))
    n = max(1, int(round(0.25 * len(v))))
    return v[:n].mean() / v.mean()


def requerimiento(et_lamina, CF, DU):
    """Ec. 12.12 (F43, p. 4): lamina que debe aplicar el aspersor."""
    return et_lamina / CF / DU


def aplicado_con_lf(et, lf):
    """Ec. 12.13: agua que debe entrar al contenedor para reponer ET y lixiviar LF."""
    return et / (1.0 - lf)


# --- Crecimiento e incertidumbre -----------------------------------------------
def masa_fresca(t_d, a_g, b_1d):
    """Modelo exponencial de masa fresca (forma usada por F46, p. 118)."""
    return a_g * np.exp(b_1d * t_d)


def u_et(resolucion_g, n_pesadas=2, k_T_gC=0.0, dT_C=0.0):
    """Ec. 12.14: incertidumbre tipica del ET por pesada (g = mL)."""
    u_res = resolucion_g / math.sqrt(12.0)
    u_term = abs(k_T_gC) * dT_C / math.sqrt(3.0)
    return math.sqrt(n_pesadas * u_res ** 2 + u_term ** 2)


if __name__ == "__main__":
    print("1) F43: ET del contenedor (p. 2)")
    A = area_circulo(11 * CM_POR_PULG)
    V = et_pesada(11450, 10300)
    print(f"   area = {A:.1f} cm2; ET = {V:.0f} mL; lamina = {V / A:.3f} cm = "
          f"{V / A / CM_POR_PULG:.3f} pulg")
    print("2) F43: factor de captura (pp. 2-3)")
    Ac, Ab = area_circulo(10 * CM_POR_PULG), area_circulo(9.6)
    d_ap = 95 / Ab
    d_cap = et_pesada(10600, 11850) * -1 / Ac
    print(f"   colector {Ab:.1f} cm2 -> {d_ap:.3f} cm aplicados; contenedor {Ac:.1f} cm2 -> "
          f"{d_cap:.3f} cm captados; CF = {d_cap / d_ap:.2f}")
    print("3) F43: DU y tasa (p. 4)")
    Ab2 = area_circulo(9.0)
    tasa = 76 / Ab2 / 40 * 60 / CM_POR_PULG
    print(f"   tasa = {tasa:.3f} pulg/h; DU = {61 / 76:.3f}")
    req = requerimiento(0.74, 1.9, 0.80)
    print(f"   requerimiento = {req:.3f} pulg; tiempo = {req / 0.70 * 60:.1f} min")
    print("4) F42: LF por volumen y ajuste de tiempo (pp. 5 y 7)")
    ta = ajuste_tiempo(90, 0.30, 0.65)
    print(f"   LF = {lf_volumen(250, 1000):.2f}; T_A = {ta:.1f} min; "
          f"truncado {math.trunc(ta)} -> {90 + math.trunc(ta)} min; redondeo hacia abajo {math.floor(ta)}")
    print("5) F47: coherencia mm <-> L por contenedor")
    for mm, L in ((2095, 117), (2438, 137), (1943, 109)):
        a = L / 1000 / (mm / 1000)
        print(f"   {mm} mm = {L} L -> area {a:.4f} m2 (d = {200 * math.sqrt(a / math.pi):.1f} cm); "
              f"19 mm -> {19 * a:.3f} L")
    print(f"   sustrato 85:15: CC + AS = {43 + 38} % frente a TP = 82 %")
    print("6) F9 (NCSU): CC = TP - AS para corteza de pino")
    print(f"   CC de {75 - 24} a {80 - 19} % (TP 75-80, AS 19-24)")
    print("7) F15 (ALT18) Tabla 1: medias por edad")
    fresca = dict(AS=[38.9, 50.5, 54.2, 48.8, 52.4], CC=[40.7, 29.3, 19.3, 31.4, 28.6])
    vieja = dict(AS=[29.9, 22.5, 33.2, 36.7, 36.3, 32.0], CC=[52.1, 59.9, 50.3, 44.7, 45.3, 52.4])
    for k in ("AS", "CC"):
        print(f"   {k}: fresca {np.mean(fresca[k]):.2f}; envejecida {np.mean(vieja[k]):.2f}; "
              f"cambio {np.mean(vieja[k]) - np.mean(fresca[k]):+.2f} puntos")
    print("8) F44: CF max de la premisa del 80 % frente a CF medidos (L. japonicum, tamano medio)")
    for AR, cf in ((2.4, 2.2), (4.2, 2.6), (2.7, 2.5), (3.8, 2.9)):
        print(f"   AR {AR}: CF_max = {cf_max(AR):.2f}; CF medido = {cf}")
    print("9) F4: onza fluida frente a onza de masa")
    print(f"   1 fl oz (EE. UU.) de agua = {29.5735 * RHO_W:.2f} g; 1 oz = 28.35 g; razon {29.5735 / 28.3495:.3f}")
```

**Salida:**

```text
1) F43: ET del contenedor (p. 2)
   area = 613.1 cm2; ET = 1150 mL; lamina = 1.876 cm = 0.738 pulg
2) F43: factor de captura (pp. 2-3)
   colector 72.4 cm2 -> 1.312 cm aplicados; contenedor 506.7 cm2 -> 2.467 cm captados; CF = 1.88
3) F43: DU y tasa (p. 4)
   tasa = 0.705 pulg/h; DU = 0.803
   requerimiento = 0.487 pulg; tiempo = 41.7 min
4) F42: LF por volumen y ajuste de tiempo (pp. 5 y 7)
   LF = 0.25; T_A = -31.5 min; truncado -31 -> 59 min; redondeo hacia abajo -32
5) F47: coherencia mm <-> L por contenedor
   2095 mm = 117 L -> area 0.0558 m2 (d = 26.7 cm); 19 mm -> 1.061 L
   2438 mm = 137 L -> area 0.0562 m2 (d = 26.7 cm); 19 mm -> 1.068 L
   1943 mm = 109 L -> area 0.0561 m2 (d = 26.7 cm); 19 mm -> 1.066 L
   sustrato 85:15: CC + AS = 81 % frente a TP = 82 %
6) F9 (NCSU): CC = TP - AS para corteza de pino
   CC de 51 a 61 % (TP 75-80, AS 19-24)
7) F15 (ALT18) Tabla 1: medias por edad
   AS: fresca 48.96; envejecida 31.77; cambio -17.19 puntos
   CC: fresca 29.86; envejecida 50.78; cambio +20.92 puntos
8) F44: CF max de la premisa del 80 % frente a CF medidos (L. japonicum, tamano medio)
   AR 2.4: CF_max = 2.12; CF medido = 2.2
   AR 4.2: CF_max = 3.56; CF medido = 2.6
   AR 2.7: CF_max = 2.36; CF medido = 2.5
   AR 3.8: CF_max = 3.24; CF medido = 2.9
9) F4: onza fluida frente a onza de masa
   1 fl oz (EE. UU.) de agua = 29.57 g; 1 oz = 28.35 g; razon 1.043
```

**Tabla 12.1 — Validación del módulo contra las fuentes.**

| Comprobación | Valor publicado | Calculado | Resultado |
|---|---|---|---|
| EP458 ET (p. 2): área y lámina | 616 cm²; 1,87 cm; 0,74 pulg | 613,1 cm²; 1,876 cm; 0,738 pulg | Coincide; EP458 redondea el radio a 14,0 cm (diferencia del 0,5 %) |
| EP458 CF (pp. 2–3) | 72,4 cm²; 1,31 cm; 2,47 cm; CF = 1,9 | 72,4; 1,312; 2,467; 1,88 | Coincide |
| EP458 DU y tasa (p. 4) | 0,70 pulg/h; DU = 80 % | 0,705; 0,803 | Coincide |
| EP458 requerimiento (p. 4) | 0,49 pulg; 42 min | 0,487 pulg; 41,7 min | Coincide |
| LF por volumen (p. 4) | 250/1000 = 0,25 | 0,25 | Coincide |
| LF ajuste de tiempo (p. 7) | −31,5 → 31 min; 59 min | −31,5; truncado −31 → 59 min | Coincide; se trunca, no se redondea hacia abajo (errata 3) |
| WAR09: mm frente a L | 19 mm = 1,07 L; 2095 mm = 117 L | Área de 0,0558–0,0562 m² ($d$ ≈ 26,7 cm); 19 mm → 1,061–1,068 L | Coherente |
| WAR09: $TP = CC + AS$ | 82 = 43 + 38 | 81 | Discrepancia de 1 punto (errata 4) |
| NCSU: corteza de pino (p. 24) | TP 75–80; AS 19–24 | CC de 51 a 61 % | Derivado |
| ALT18, Tabla 1: medias | 29,9 y 50,8 (CC); 49,0 y 31,8 (AS) | 29,86 y 50,78; 48,96 y 31,77 | Coincide (capítulo 7) |
| MY15: CF máximo con la premisa del 80 % | CF medido 2,2 (AR 2,4) y 2,5 (AR 2,7) | Ec. 12.10: 2,12 y 2,36 | No coincide: `[VERIFICAR]` |
| F4: onza fluida | "each fluid ounce of water equals 1 ounce by weight" | 1 fl oz = 29,57 g = 1,043 oz | Errata 2 |

### 12.3.6 Erratas y discrepancias detectadas en las fuentes

1. **F4, orden de la resta (p. 2).** El texto indica "subtract the weight of the recently irrigated container from the new weight". Restar la pesada de 1 h de la de 24 h da un número **negativo**. El consumo es $m_{1h} - m_{24}$ (Ec. 12.2). La instrucción del marchitamiento ("subtract the weight of the container after 1 hour of drainage ... by the weight ... once a plant has wilted") tiene la misma ambigüedad. El cálculo correcto es $m_{1h} - m_{\text{march}}$.
2. **F4, onzas (p. 2).** "Each fluid ounce of water equals 1 ounce by weight" no es exacto: una onza fluida estadounidense de agua pesa 29,57 g, es decir, 1,043 onzas de masa (28,35 g). Usar la equivalencia de F4 subestima el volumen un 4,3 %. En unidades del SI el problema desaparece: 1 g = 1 mL.
3. **LF, ajuste de tiempo (p. 7).** "TA = –31.5 rounding down to 31 min": lo que se hace es truncar hacia cero, porque redondear hacia abajo daría −32. El efecto es de 1 minuto, pero conviene una regla explícita. **Criterio editorial:** redondear la corrección hacia el lado de menos riego solo si la LF medida supera a la objetivo.
4. **WAR09, propiedades del sustrato (*Materials and methods*).** Se reportan AS = 38 %, CC = 43 % y TP = 82 %, pero $CC + AS$ = 81 %. La diferencia de 1 punto probablemente se debe al redondeo. Este capítulo usa CC = 43 %.
5. **MY15, CF máximo.** La premisa textual de capturar el 80 % del agua que cae fuera del contenedor, leída como Ec. 12.10, queda por debajo de dos CF medidos que el propio artículo reporta. No es posible verificar la forma publicada (sección 12.2.6).

Las discrepancias de ALT18 ("21.4%" frente a 20,9 puntos de CC y la errata tipográfica "31.8.0") ya se documentaron en el capítulo 7.

---

## 12.4 Decisiones técnicas, modos de fallo y mitigación

| Situación o modo de fallo | Síntoma | Evidencia | Mitigación |
|---|---|---|---|
| Pesar antes de que termine el drenaje | ET sobrestimado | F4 y LF esperan 1 h | Esperar 1 h; comprobar que no gotea |
| Restar en el orden equivocado | ET negativo | F4, errata 1 | Ec. 12.2: $m_1 - m_2$ |
| Lámina sobre $A_c$ comparada con $ET_o$ | "$K_c$" de 3 a 7 | WAR09: 1,6 a 6,8 | Expresar sobre $A_a$ (Ec. 12.4) para comparar con FAO-56 |
| Ignorar la captura del dosel bajo aspersión | Riego excesivo o insuficiente según la especie | MY15: CF 1,2 a 4,2; EP458 | Medir CF (protocolo D) y agrupar especies por CF |
| LF por volumen > 1 | Ajuste de tiempo absurdo | LF (pp. 4 y 7) | Usar el método por peso |
| Peso de consigna fijo con planta que crece | Riego insuficiente progresivo | LIS21 | Redefinir la consigna o reponer el consumo diario medido |
| Celda de carga a la intemperie | Oscilación diaria del peso sin riego | LIS21: hasta 5 g/°C | Calibración térmica, pintura blanca, caja aislada o celda enterrada |
| Calibración de la celda en vacío o sin el cable final | Sesgo de cero o de ganancia | LIS21 | Calibrar montada, en seis puntos de carga y descarga |
| Sustrato que envejece | CC sube y AS baja; el agua disponible cambia | ALT18 (capítulo 7) | Repetir el protocolo B por lote y por temporada |
| Tras trasplante | Sustrato demasiado húmedo con riego por LF | LF (p. 7) | No reducir el riego por LF hasta que las raíces colonicen |
| Sumar DU y LF sin criterio | Lixiviación doble | Sección 12.2.7 (criterio editorial) | Verificar la LF en el cuarto seco antes de añadir la Ec. 12.13 |
| Agua salina | Acumulación de sales | LF, Tabla 1; F5 | LF objetivo según la CE del agua |

---

## 12.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** Un vivero produce un arbusto de porte erguido en contenedores de 10,2 L con corteza:turba 85:15. Se toman de WAR09 el sustrato (CC 43 %), el volumen de sustrato de 9,7 L y un diámetro de 26,7 cm, coherente con su equivalencia entre mm y L. Los contenedores están en marco cuadrado de 50 cm bajo aspersión con tasa de 1,4 cm/h y DU = 0,80. El agua de riego tiene 1,2 dS/m.

**Todas las masas, volúmenes, la $ET_o$ del día y el modelo de masa fresca son hipotéticos.**

```python
"""cap12_caso.py - Caso de estudio del capitulo 12 (DATOS HIPOTETICOS):
arbusto en contenedor de 10,2 L con corteza:turba 85:15 bajo aspersion."""
import numpy as np
from cap12_balance import (area_circulo, lamina_mm, et_pesada, agua_disponible, lf_peso,
                           ajuste_tiempo, lf_recomendada, factor_captura, cf_max,
                           requerimiento, aplicado_con_lf, masa_fresca, u_et)

D_CONT, V_SUST, CC_VOL = 26.7, 9700.0, 0.43     # cm, mL (F47) y CC del sustrato (F47)
SEP = 50.0                                      # cm entre centros, marco cuadrado
ETO = 5.2                                       # mm/dia del dia de ensayo
M_1H = np.array([11820, 11655, 11910, 11740, 11785], float)
M_24 = np.array([10690, 10610, 10745, 10655, 10700], float)
M_MARCH = np.array([9940, 9810, 10050, 9905, 9930], float)
FM_A, FM_B, DIA = 180.0, 0.012, 60              # masa fresca = 180 e^(0,012 t) g
W_LIX = np.array([520, 470, 495], float)        # prueba de LF por peso (g)
W_RET = np.array([1090, 1120, 1075], float)
T_RIEGO, EC_AGUA = 50.0, 1.2                    # min del ultimo riego; dS/m
D_VASO, V_VASO = 9.6, 101.0                     # colector (cm) y volumen medio (mL)
GANANCIA_CF = np.array([1795, 1690, 1880], float)
DU, TASA = 0.80, 1.4                            # DU del sector y tasa (cm/h)


def main():
    Ac = area_circulo(D_CONT)
    Aa = SEP ** 2
    AR = Aa / Ac
    print(f"Geometria: A_c = {Ac:.1f} cm2; A_a = {Aa:.0f} cm2; AR = {AR:.2f}")

    print("Paso 1 - ET de 24 h (F4)")
    dG = masa_fresca(DIA + 1, FM_A, FM_B) - masa_fresca(DIA, FM_A, FM_B)
    et_bruto = et_pesada(M_1H, M_24)
    et = et_pesada(M_1H, M_24, dG_g=dG)
    print(f"   ET bruto por contenedor: {et_bruto.astype(int)} mL")
    print(f"   crecimiento diario dG = {dG:.2f} g ({100 * dG / et_bruto.mean():.2f} % del ET)")
    print(f"   ET corregido: media {et.mean():.1f} mL; DE {et.std(ddof=1):.1f}; "
          f"EE {et.std(ddof=1) / np.sqrt(len(et)):.1f} mL")

    print("Paso 2 - Lamina y coeficiente")
    l_c, l_a = lamina_mm(et.mean(), Ac), lamina_mm(et.mean(), Aa)
    print(f"   sobre A_c: {l_c:.2f} mm/dia -> ET/ETo = {l_c / ETO:.2f}")
    print(f"   sobre A_a: {l_a:.2f} mm/dia -> ET/ETo = {l_a / ETO:.2f}")

    print("Paso 3 - Agua disponible hasta el marchitamiento (F4)")
    aw, fr = agua_disponible(M_1H, M_MARCH, V_SUST)
    print(f"   AW = {aw.astype(int)} mL; media {aw.mean():.0f} mL = {fr.mean():.3f} del volumen")
    print(f"   agua a CC = {CC_VOL * V_SUST:.0f} mL; AW/CC = {aw.mean() / (CC_VOL * V_SUST):.2f}; "
          f"autonomia = {aw.mean() / et.mean():.2f} dias")

    print("Paso 4 - Fraccion de lixiviacion por peso (F42)")
    lf = lf_peso(W_LIX, W_RET)
    lf_t = lf_recomendada(EC_AGUA)
    ta = ajuste_tiempo(T_RIEGO, lf_t, lf.mean())
    print(f"   LF = {lf.round(3)}; LF_M = {lf.mean():.3f}; LF_T = {lf_t}; "
          f"T_A = {ta:.1f} min -> {T_RIEGO + ta:.1f} min")

    print("Paso 5 - Factor de captura y requerimiento (F43, F44)")
    d_ap = V_VASO / area_circulo(D_VASO)
    d_cap = GANANCIA_CF / Ac
    cf = factor_captura(d_cap, d_ap)
    print(f"   aplicado {d_ap:.3f} cm; captado {d_cap.round(3)} cm; CF = {cf.round(2)}; "
          f"media {cf.mean():.2f}; CF_max(AR) = {cf_max(AR):.2f}")
    et_cm = et.mean() / Ac
    r0 = requerimiento(et_cm, cf.mean(), DU)
    r1 = requerimiento(aplicado_con_lf(et_cm, lf_t), cf.mean(), DU)
    print(f"   sin LF: {r0:.3f} cm -> {60 * r0 / TASA:.1f} min; con LF {lf_t}: {r1:.3f} cm -> "
          f"{60 * r1 / TASA:.1f} min")
    print(f"   sin corregir por captura (CF = 1): {60 * requerimiento(aplicado_con_lf(et_cm, lf_t), 1.0, DU) / TASA:.1f} min")

    print("Paso 6 - Deriva del peso de consigna por crecimiento")
    dG30 = masa_fresca(DIA + 30, FM_A, FM_B) - masa_fresca(DIA, FM_A, FM_B)
    print(f"   en 30 dias la planta gana {dG30:.0f} g = {100 * dG30 / aw.mean():.1f} % del AW")

    print("Paso 7 - Incertidumbre de una determinacion")
    u_man = u_et(10.0)
    u_aut = u_et(1.0, k_T_gC=5.0, dT_C=12.0)
    print(f"   bascula manual (10 g): u = {u_man:.1f} mL ({100 * u_man / et.mean():.2f} %)")
    print(f"   celda de carga, 5 g/C y 12 C sin corregir: u = {u_aut:.1f} mL ({100 * u_aut / et.mean():.2f} %)")


if __name__ == "__main__":
    main()
```

**Salida:**

```text
Geometria: A_c = 559.9 cm2; A_a = 2500 cm2; AR = 4.47
Paso 1 - ET de 24 h (F4)
   ET bruto por contenedor: [1130 1045 1165 1085 1085] mL
   crecimiento diario dG = 4.46 g (0.41 % del ET)
   ET corregido: media 1106.5 mL; DE 46.3; EE 20.7 mL
Paso 2 - Lamina y coeficiente
   sobre A_c: 19.76 mm/dia -> ET/ETo = 3.80
   sobre A_a: 4.43 mm/dia -> ET/ETo = 0.85
Paso 3 - Agua disponible hasta el marchitamiento (F4)
   AW = [1880 1845 1860 1835 1855] mL; media 1855 mL = 0.191 del volumen
   agua a CC = 4171 mL; AW/CC = 0.44; autonomia = 1.68 dias
Paso 4 - Fraccion de lixiviacion por peso (F42)
   LF = [0.323 0.296 0.315]; LF_M = 0.311; LF_T = 0.2; T_A = -5.6 min -> 44.4 min
Paso 5 - Factor de captura y requerimiento (F43, F44)
   aplicado 1.395 cm; captado [3.206 3.018 3.358] cm; CF = [2.3  2.16 2.41]; media 2.29; CF_max(AR) = 3.77
   sin LF: 1.079 cm -> 46.2 min; con LF 0.2: 1.349 cm -> 57.8 min
   sin corregir por captura (CF = 1): 132.3 min
Paso 6 - Deriva del peso de consigna por crecimiento
   en 30 dias la planta gana 160 g = 8.6 % del AW
Paso 7 - Incertidumbre de una determinacion
   bascula manual (10 g): u = 4.1 mL (0.37 %)
   celda de carga, 5 g/C y 12 C sin corregir: u = 34.6 mL (3.13 %)
```

**Paso 1 — Consumo de 24 h.**

- Los cinco contenedores pierden de 1045 a 1165 g.
- Con un crecimiento hipotético de 4,46 g/día (0,4 % del consumo), el ET medio corregido es 1106,5 mL/día.
- La DE entre contenedores (46,3 mL) es diez veces mayor que la incertidumbre de una pesada manual (4,1 mL; paso 7). Lo que limita la estimación es el número de contenedores, no la báscula.

**Paso 2 — Lámina.**

- Sobre el área del contenedor (559,9 cm²), el consumo es 19,76 mm/día y el cociente con $ET_o$ = 5,2 mm/día da 3,80, dentro del rango de WAR09.
- Sobre el área asignada (2500 cm², $AR$ = 4,47) es 4,43 mm/día y el cociente baja a 0,85, plausible para un dosel que no cubre el suelo.

**Paso 3 — Agua disponible.**

- $AW$ = 1855 mL (0,191 del volumen), el 44 % del agua a capacidad de contenedor (4171 mL).
- La autonomía es de 1,68 días: un día de riego perdido en pleno verano lleva a la planta al marchitamiento antes del segundo día.

**Paso 4 — Fracción de lixiviación.**

- Con el riego actual de 50 min, la LF medida por peso es 0,311.
- Para 1,2 dS/m, la Tabla 1 de LF exige 0,2 (escalón superior). La Ec. 12.8 propone acortar 5,6 min, hasta 44,4 min.

**Paso 5 — Captura y requerimiento.**

- CF medio = 2,29, por debajo de la cota orientativa de 3,77 de la Ec. 12.10.
- La Ec. 12.12 da 1,079 cm, es decir, 46,2 min.
- Con la Ec. 12.13 añadida (LF = 0,2) serían 57,8 min. Sin considerar la captura, 132,3 min.

**Paso 6 — Deriva del peso de consigna.**

- En 30 días la planta gana 160 g de masa fresca, el 8,6 % del agua disponible.
- Un sistema que riegue hasta recuperar el peso del día 60 dejaría la planta cada vez más seca. Hay que redefinir la consigna (LIS21).

**Paso 7 — Incertidumbre.**

- Con báscula de 10 g, $u(ET)$ = 4,1 mL (0,37 %).
- Con una celda de carga de 1 g de resolución, pero 5 g/°C de deriva y 12 °C entre pesadas sin corregir, $u(ET)$ = 34,6 mL (3,1 %): la resolución fina no compensa la temperatura.

**Decisión (criterio editorial).**

- El tiempo calculado por consumo y captura (46,2 min) coincide con el que propone la LF por peso (44,4 min). Ambos métodos describen el mismo sistema.
- Se programan 46 min y se verifica la LF por peso en una planta cercana a un aspersor y en otra del borde.
- Si la planta del borde queda por debajo de 0,2, se alarga el riego hacia los 57,8 min de la Ec. 12.13.
- El CF se vuelve a medir cada 3 semanas, porque crece con la planta.

---

## 12.6 Autoevaluación técnica

### A. Preguntas conceptuales y de diseño

**A1.** WAR09 reporta "coeficientes de cultivo" de contenedor de 1,6 a 6,8. ¿Por qué no contradicen el límite $K_{c,\max}$ de FAO-56?

*Criterio:* distingue el área del contenedor del área asignada (Ec. 12.4). Muestra que el cociente se multiplica por $AR$ y que la energía disponible se reparte sobre $A_a$. Cita el caso (3,80 frente a 0,85).

**A2.** ¿Qué error se comete si la primera pesada se hace a los 15 minutos del riego y no a la hora?

*Criterio:* el drenaje pendiente se contabiliza como consumo y el ET se sobrestima. Cita la espera de 1 h de F4 (p. 2) y LF (p. 5), y la capacidad de contenedor como estado de referencia (NCSU, p. 6).

**A3.** ¿Por qué la LF por volumen puede superar 1 y la LF por peso no?

*Criterio:* el método por volumen compara con un contenedor vacío e ignora la captura del dosel. El método por peso mide lo que entró como $W_L + W_R$ (Ec. 12.7). Cita LF (pp. 4–5 y 7).

**A4.** ¿En qué sistemas de riego carece de sentido medir CF?

*Criterio:* goteo y microaspersión dirigida, que entregan el agua directamente al contenedor (EP458, p. 1).

**A5.** ¿Por qué un control por peso de consigna fija falla a lo largo de una temporada, y qué alternativa propone LIS21?

*Criterio:* el crecimiento suma masa que no es agua. Alternativas: redefinir la consigna o reponer el consumo diario medido al alba, atribuyendo el aumento al crecimiento (LIS21, *Irrigation control*).

**A6.** ¿Cómo separaría la evaporación del sustrato de la transpiración con pesadas?

*Criterio:* macetas sin planta en las mismas condiciones (KRE21, p. 117). Menciona que la corteza gruesa evapora sobre todo por la superficie (F4, p. 1).

### B. Problemas de cálculo

**B1.** Un contenedor de 20 cm de diámetro pesa 8450 g una hora después del riego y 7630 g 24 h después. Está en un marco cuadrado de 40 cm. Calcula ET, la lámina sobre $A_c$ y la lámina sobre $A_a$.

*Criterio de verificación:* ET = 820 mL; $A_c$ = 314,2 cm² → 26,1 mm; $A_a$ = 1600 cm² → 5,13 mm.

**B2.** En una prueba por peso, el lixiviado pesa 300 g y la maceta retiene 900 g. El agua tiene 2,3 dS/m y el último riego duró 40 min. Calcula $LF_p$, $LF_T$ y el nuevo tiempo.

*Criterio de verificación:* $LF_p$ = 0,25; $LF_T$ = 0,3 (Tabla 1 de LF); $T_A$ = +2,0 min → 42 min.

**B3.** Un vaso de 10 cm de diámetro recoge 110 mL. Un contenedor de 25 cm gana 1500 g en el mismo riego. Calcula CF.

*Criterio de verificación:* lámina aplicada 1,401 cm; captada 3,056 cm; CF = 2,18.

**B4.** Con $ET_c$ = 1,6 cm, CF = 1,8, DU = 0,75 y una tasa de 1,2 cm/h, calcula $R$ y el tiempo de riego. ¿Cuánto sería sin considerar CF?

*Criterio de verificación:* $R$ = 1,185 cm → 59,3 min; con CF = 1, 2,133 cm → 106,7 min.

**B5.** La masa fresca de una planta sigue $250\,e^{0{,}015t}$ g. Calcula el crecimiento entre los días 40 y 41 como porcentaje de un ET de 900 mL/día, y el crecimiento acumulado entre los días 40 y 60.

*Criterio de verificación:* 6,88 g/día (0,76 %); 159,4 g en 20 días.

**B6.** Un minilisímetro con resolución de 1 g tiene una deriva de 3 g/°C, y entre el alba y la tarde la temperatura sube 8 °C. Calcula $u(ET)$ con la Ec. 12.14. ¿Qué término domina?

*Criterio de verificación:* $u_{\text{res}}$ combinado = 0,41 g; $u_T$ = 13,86 g; $u(ET)$ = 13,86 g. Domina la temperatura.

**B7.** Una maceta con 5,0 L de sustrato pesa 6200 g a la hora del riego y 5350 g al marchitarse. Con un ET de 400 mL/día, calcula $AW$, $aw$ y la autonomía.

*Criterio de verificación:* $AW$ = 850 mL; $aw$ = 0,170; 2,1 días.

---

## 12.7 Resumen de estado

1. El balance $ET = (m_1 - m_2) + I - D + \Delta m_p$ (Ec. 12.2) con el protocolo de F4 mide el consumo real en mL por contenedor. El módulo reproduce los ejemplos de EP458 y LF, y se documentan cuatro erratas en F4, LF y WAR09.
2. La lámina depende del área: sobre el contenedor da cocientes con $ET_o$ de 3 a 7 (WAR09: 1,6 a 6,8); sobre el área asignada, valores comparables con FAO-56 (Ec. 12.4). En el caso, 3,80 frente a 0,85.
3. Las pruebas complementarias son:
   - el agua disponible hasta el marchitamiento (Ec. 12.5);
   - la fracción de lixiviación por peso (Ec. 12.7), con su ajuste proporcional $T_A = t(LF_T - LF_M)$;
   - el factor de captura (Ec. 12.9), que va de 1,2 a 4,2 según especie y tamaño.
   
   Con ellas, $R = ET/(CF \cdot DU)$ (Ec. 12.12) da el tiempo de riego. La forma exacta del CF máximo de MY15 queda como `[VERIFICAR]`.
4. El crecimiento de la planta (KRE21, LIS21) y la deriva térmica de las celdas de carga (hasta 5 g/°C) son las dos correcciones obligadas al automatizar el pesaje. En el caso, la deriva térmica pesa más que la resolución de la báscula.
5. El capítulo 13 desarrolla la prueba de uniformidad (DU y EU), que aquí entró como dato en la Ec. 12.12, y el diagnóstico de sus causas con la lista de F3.
