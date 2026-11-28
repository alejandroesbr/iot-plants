# Capítulo 14 — Umbrales de riego basados en humedad medida

**Módulo 5 — Reglas de decisión agronómica y transición a telemetría**

**Prerrequisitos:**

- **Capítulo 4:** TAW, RAW, ajuste de $p$ por $ET_c$ y agotamiento $D_r$ (FAO-56 Ecs. 8.3 a 8.8). Franco del tomate: $\theta_{FC}$ = 0,2505, $\theta_{WP}$ = 0,1195, $Z_r$ = 0,60 m y $ET_c$ = 4,465 mm/día.
- **Capítulo 6:** ajuste de van Genuchten del franco: $\theta_r$ = 0,0604; $\theta_s$ = 0,4553; $\alpha$ = 0,0306 cm⁻¹; $n$ = 1,3089.
- **Capítulos 9 a 11:** calibraciones de F2 (Ec. 9.8), presupuesto de incertidumbre con $U_{95}$ = 0,0244 o 0,0126 m³/m³ y tolerancia $\delta_{\max}$ = 0,0055 m³/m³.
- **Capítulos 12 y 13:** consumo por contenedor y uniformidad de emisión (EU).

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **FAO-56** (F1) | Santos Pereira, L. *et al.* (2025). *Crop evapotranspiration*. FAO I&D Paper 56 Rev. 1. | `fuentes/FAO56_2025_Rev1.pdf`. Cap. 8, Ecs. 8.3–8.8 y Fig. 8.2 (p. 264). |
| **NEH 652** (F13) | USDA-NRCS (1997). *National Engineering Handbook, Part 652: Irrigation Guide*. | `fuentes/USDA_NRCS_NEH652_IrrigationGuide.pdf`. Tabla 3–3 (p. 3–7, PDF 58), capacidad de campo (p. 9–4, PDF 245) y tensiómetros (p. 9–14, PDF 255). |
| **VG80, RETC** (F11, F12) | van Genuchten (1980); van Genuchten, Leij y Yates (1991), como en el capítulo 6. | Ec. de retención con $m = 1 - 1/n$. |
| **F2** | Jiménez *et al.* (2020), *DYNA* 87(213):75–79, como en el capítulo 9. | P. 77 (calibración exponencial del 5TE y subestimación por encima de 0,26). |
| **AE437** (F51) | Cardenas-Lailhacar, B., Dukes, M. D. y Shedd, M. L. *Smart Irrigation Controllers: How Do Soil Moisture Sensor (SMS) Systems Work?* (AE437). UF/IFAS EDIS, rev. 2025. https://doi.org/10.32473/edis-ae437-2009 | `fuentes/UF_IFAS_AE437_SMS_Controllers_2025.pdf`. Pp. 1–3. |
| **AE442** (F52) | Dukes, M. D. y Cardenas, B. *Smart Irrigation Controllers: What Makes an Irrigation Controller Smart?* (AE442). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae442-2009 | `fuentes/UF_IFAS_AE442_SmartControllers.pdf`. Pp. 2–3. |
| **AE354** (F53) | Muñoz-Carpena, R., Dukes, M. D. y Cardenas, B. *Automatic Irrigation Based on Soil Moisture for Vegetable Crops* (AE354). UF/IFAS EDIS, rev. 2024. https://doi.org/10.32473/edis-ae354-2005 | `fuentes/UF_IFAS_AE354_AutomaticIrrigation_SoilMoisture_2024.pdf`. Pp. 1–3. |
| **BAY13** (F54) | Bayer, A., Mahbub, I., Chappell, M., Ruter, J. y van Iersel, M. W. (2013). Water use and growth of *Hibiscus acetosella* 'Panama Red' grown with a soil moisture sensor-controlled irrigation system. *HortScience*, 48(8), 980–987. https://doi.org/10.21273/HORTSCI.48.8.980 (acceso libre). | `fuentes/Bayer_2013_HortSci_SensorThresholds_texto_exa.txt`. Por sección. |
| **BEL13** (F55) | Belayneh, B. E., Lea-Cox, J. D. y Lichtenberg, E. (2013). Costs and benefits of implementing sensor-controlled irrigation in a commercial pot-in-pot container nursery. *HortTechnology*, 23(6), 760–769. https://doi.org/10.21273/HORTTECH.23.6.760 | `fuentes/Belayneh_2013_HortTech_SensorControlledNursery_texto_exa.txt`. Por sección. |
| **F3** | Yeager y Steed, *Nursery Irrigation System Checklist*, como en el capítulo 13. | P. 1. |

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **Incrocci *et al.* (2019)**, *Agric. Water Manage.*, sobre riego de vivero en contenedor por sensores con agua dulce y salina: el repositorio institucional (arpi.unipi.it) devolvió 403 a `curl`. No se eludió y no se usa ningún valor.
- **Nemali y van Iersel (2006)**, *Scientia Horticulturae*, el sistema de control en que se basa BAY13: es de pago. Solo se conoce a través de BAY13.
- **Muñoz-Carpena *et al.* (2005)**, *HortTechnology* 15(3):584, que compara tensiómetros y bloques granulares a 10 y 15 kPa: solo se leyó el resumen. Los valores que se usan proceden de AE354, que lo resume.
- **BAY13 y BEL13** son de acceso libre, pero el sitio de ASHS bloquea `curl` (CloudFront). Su texto HTML se leyó con `exa` y se guardó como `.txt`, igual que en los capítulos 9 y 12.
- **AE266** (*Field Devices for Monitoring Soil Water Content*) se descargó para revisarlo, pero no aporta umbrales y no se registró.

**Método de verificación.** Los módulos Python de las secciones 14.3.5 y 14.5 hacen lo siguiente:

- reproducen $\theta_t$ y RAW del franco del tomate y los puntos de 33 y 1500 kPa del ajuste de van Genuchten;
- invierten la curva para obtener $\psi_t$ y contrastan la afirmación de NEH 652 sobre el agotamiento a 80 cbar;
- traducen la consigna de AE437 (50–75 % de la lectura a capacidad de campo) a fracción de TAW;
- reproducen el cruce de 0,275 del 5TE de F2 y calculan su sensibilidad local;
- recalculan los pulsos, las pendientes de contraste y los ahorros de BAY13 y BEL13;
- simulan con datos hipotéticos un control con y sin histéresis y el paso al respaldo FAO-56.

---

## 14.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Traducir $p$ y RAW a una consigna de contenido volumétrico $\theta_t$ (Ec. 14.1) y a una consigna de potencial mátrico $\psi_t$ (Ecs. 14.2 y 14.3), y decidir qué instrumento puede medirla.
2. Convertir consignas expresadas como fracción de la capacidad de campo (AE437) en fracción de TAW (Ec. 14.4) y detectar cuándo implican un estrés severo.
3. Localizar la zona donde el sensor pierde sensibilidad (Ec. 14.5) y situar las consignas fuera de ella, en particular la consigna alta de un controlador bajo demanda.
4. Añadir a la consigna una banda de guarda por incertidumbre (Ec. 14.6) y una banda muerta (histéresis) mayor que el ruido (Ec. 14.7), y calcular la dosis y el número de pulsos (Ec. 14.8).
5. Combinar la consigna de humedad con el balance FAO-56 como respaldo, con una regla explícita de discrepancia y paso a modo de respaldo.

### Alcance

- **Incluye:**
  - controladores por sensor de derivación (*bypass*) y bajo demanda (AE437; AE442);
  - suelos minerales con goteo y contenedores con sustrato;
  - sensores de humedad volumétrica y tensiómetros.
- **No incluye:**
  - los requisitos metrológicos formales y los modos de fallo seguros del nodo electrónico, que son el tema del capítulo 15;
  - el control con modelos predictivos o por estado de la planta.
- **Idea central.** Un umbral es una afirmación sobre la **planta** ($K_s$ < 1 por debajo de $\theta_t$, FAO-56 Fig. 8.2) que se ejecuta con una medida del **sensor**. Entre ambas median la calibración, la incertidumbre, la sensibilidad, la ubicación y la uniformidad. El capítulo convierte cada una en un término numérico de la consigna.

---

## 14.2 Fundamento físico

### 14.2.1 De RAW a una consigna de contenido volumétrico

Según FAO-56 (p. 264), la transpiración disminuye cuando el agotamiento supera RAW, es decir, cuando "the water content drops below the threshold $\theta_t$". Combinando las Ecs. 8.3, 8.4 y 8.8 de FAO-56:

$$
\theta_t = \theta_{FC} - p\,(\theta_{FC} - \theta_{WP}) \tag{14.1}
$$

donde:

- $\theta_t$ es la humedad umbral (m³/m³);
- $\theta_{FC}$ y $\theta_{WP}$ son la capacidad de campo y el punto de marchitez (m³/m³);
- $p$ es la fracción de TAW que se puede agotar sin estrés, ajustada con $p = p_{\text{tabla}} + 0{,}04\,(5 - ET_c)$ (FAO-56 Ec. 8.5).

En el franco del tomate:

- $p$ = 0,4214;
- $\theta_t$ = 0,2505 − 0,4214 × 0,131 = **0,1953 m³/m³**;
- RAW = 33,1 mm con $Z_r$ = 0,60 m.

**Relación con el MAD.** NEH 652 (p. 3–7) expresa la misma decisión como agotamiento admisible de manejo (MAD), en porcentaje de la capacidad de agua disponible (AWC). Recomienda:

- 25–40 % para cultivos de alto valor y raíz somera;
- 50 % para raíz profunda;
- 50 % para *nursery stock* en todas las fases (Tabla 3–3).

La Ec. 14.1 sirve igual con MAD/100 en lugar de $p$. **Criterio editorial:** $p$ de FAO-56 es un límite fisiológico (inicio de la reducción de ET), mientras que el MAD puede incluir márgenes de manejo. Conviene declarar cuál se usa.

### 14.2.2 De $\theta_t$ a potencial mátrico

Con la curva de van Genuchten (capítulo 6):

$$
\theta(h) = \theta_r + \frac{\theta_s - \theta_r}{\left[1 + (\alpha h)^n\right]^{m}}, \qquad m = 1 - \frac{1}{n} \tag{14.2}
$$

$$
h(\theta) = \frac{1}{\alpha}\left[S_e^{-1/m} - 1\right]^{1/n}, \qquad S_e = \frac{\theta - \theta_r}{\theta_s - \theta_r} \tag{14.3}
$$

donde:

- $h$ es la succión (cm de columna de agua, positiva), con 1 kPa = 10,197 cm;
- $\psi_m = -h$;
- $S_e$ es la saturación efectiva.

**Resultados en el franco:**

- La Ec. 14.2 reproduce $\theta$(33 kPa) = 0,2505 y $\theta$(1500 kPa) = 0,1195.
- La Ec. 14.3 da $\psi_t$ = **−103 kPa** para $\theta_t$ = 0,1953.

**Consecuencia para el instrumento.** NEH 652 (p. 9–14) limita el rango práctico de los tensiómetros a 0–80 cbar (1 cbar = 1 kPa). Añade que 80 cbar equivalen a "about 30 percent AWC depletion" en suelos medios y finos, y a cerca del 90 % en arenas.

- En el franco del libro, 80 kPa corresponde a $\theta$ = 0,2061: un agotamiento del 33,9 % de TAW, coherente con el ~30 % de NEH 652.
- El umbral fisiológico (42,1 % de TAW, −103 kPa) **queda fuera del rango del tensiómetro**.
- Con tensiómetro, la consigna en este suelo debe ser más húmeda que $\theta_t$, por ejemplo 70–75 kPa, o hay que cambiar a un sensor volumétrico.

**Las consignas en kPa no se trasladan entre suelos.** AE354 (p. 2) cita tensiómetros conmutados a 10 y 15 kPa en arena fina, con un ahorro del 40–50 % en tomate. En el franco del libro, 10 y 15 kPa corresponden a $\theta$ = 0,325 y 0,299, por **encima** de $\theta_{FC}$: con esas consignas se regaría con el suelo drenando.

### 14.2.3 Consignas como fracción de la capacidad de campo

AE437 (p. 3) describe la autocalibración de los controladores comerciales:

1. Saturar el suelo junto a la sonda ("at least 5 gallons").
2. Esperar 24 h sin aportes.
3. Tomar la lectura como capacidad de campo.
4. Fijar la consigna "between 50% and 75% of the field capacity, depending on the SMS brand".

Si la consigna es una fracción $s$ de $\theta_{FC}$, el agotamiento equivalente en fracción de TAW es (derivación algebraica):

$$
p_{eq} = \frac{(1 - s)\,\theta_{FC}}{\theta_{FC} - \theta_{WP}} \tag{14.4}
$$

donde $s$ es la fracción de la lectura a capacidad de campo.

En el franco, $s$ = 0,75 da $p_{eq}$ = 0,478 y $s$ = 0,50 da $p_{eq}$ = **0,956**, casi el punto de marchitez. El $\theta_t$ de FAO-56 equivale a $s$ = 0,780.

**Criterio editorial:** la regla del 50–75 % se publicó para arenas de Florida y céspedes (AE437), con $\theta_{WP}$ muy bajo. En suelos con mucha agua no disponible, el porcentaje de la capacidad de campo no es un indicador de estrés; hay que pasar por la Ec. 14.4. Además, la lectura a las 24 h solo se aproxima a $\theta_{FC}$ si el suelo drena rápido.

### 14.2.4 Sensibilidad del sensor y la zona húmeda

La sensibilidad local de un sensor es la derivada de su salida $x$ respecto de $\theta$. Con la calibración exponencial del 5TE de F2 (Ec. 9.8), $\theta = a\,e^{b x}$ con $a$ = 0,0181 y $b$ = 9,8851:

$$
\frac{dx}{d\theta} = \frac{1}{b\,\theta}, \qquad \delta\theta = b\,\theta\,\delta x \tag{14.5}
$$

donde:

- $x$ es la lectura de fábrica (m³/m³);
- $\delta x$ es un error o una resolución de lectura;
- $\delta\theta$ es su efecto en la humedad real.

**Lectura de la Ec. 14.5:**

- La sensibilidad cae de 1,01 a $\theta$ = 0,10 hasta 0,39 a 0,26 y 0,34 a 0,30.
- Un error de lectura de 0,01 pesa 0,0099 m³/m³ en suelo seco y **0,0257** a 0,26.
- La curva de fábrica y la corregida se cruzan en 0,2754. Por encima, la lectura de fábrica subestima, como F2 (p. 77) describe desde 0,26.

**Evidencia en sustratos (BAY13, *Results and discussion*).** Al final del ensayo, un sensor independiente (ThetaProbe, con su curva para sustratos) se comparó con las humedades de consigna. Las pendientes fueron 0,78, 0,77 y 0,62:

- en Watkinsville, a la consigna de 0,10 el ThetaProbe leía 0,102, pero a 0,45 leía solo 0,319;
- la discrepancia entre sensores crece en la zona húmeda.

**Consecuencias para las consignas (criterio editorial):**

1. La consigna baja (inicio) suele estar en la zona de buena sensibilidad.
2. La consigna alta (fin) de un controlador bajo demanda (AE442, p. 2) está cerca de $\theta_{FC}$, donde la sensibilidad baja. Si el sensor subestima allí, el riego **no se detiene** y el suelo drena. Hay que situarla por debajo del inicio de la zona de baja sensibilidad, verificada con la calibración propia, y limitar cada riego con un tiempo o volumen máximo.
3. Un sensor que subestima la humedad alta también hace creer que el suelo está más seco. En un controlador de derivación, eso adelanta riegos innecesarios.

### 14.2.5 Banda de guarda por incertidumbre

Si la medida tiene una incertidumbre expandida $U_{95}$ (capítulo 11), regar cuando la lectura baje de $\theta_t$ deja a la planta por debajo del umbral con una probabilidad de hasta el 50 %. Para que la humedad real no baje de $\theta_t$ con un nivel de confianza ligado a $k$:

$$
\theta_{on} = \theta_t + U_{95} \tag{14.6}
$$

donde:

- $\theta_{on}$ es la consigna de inicio (m³/m³);
- $U_{95} = k\,u_c$, con $k$ = 2 (criterio editorial basado en la GUM, capítulo 5).

El precio es una RAW efectiva menor: $1000\,(\theta_{FC} - \theta_{on})\,Z_r$.

En el franco:

- con $U_{95}$ = 0,0244 (sonda sin corregir por temperatura, capítulo 11), $\theta_{on}$ = 0,2197 y la RAW efectiva cae de 33,1 a 18,5 mm;
- con $U_{95}$ = 0,0126 (sonda mejorada), $\theta_{on}$ = 0,2079 y la RAW efectiva es 25,6 mm.

**Mejorar la medida devuelve 7,1 mm de agua utilizable por ciclo.** Ese es el argumento económico de la metrología del capítulo 15.

### 14.2.6 Banda muerta, dosis y pulsos

**Dos modos de control:**

- **Bajo demanda (AE442, p. 2):** inicia el riego en el umbral bajo y lo termina en el alto.
- **Derivación (AE437, p. 1):** solo permite o anula riegos programados por el temporizador, con un único umbral.

**Por qué hace falta histéresis.** Con un solo umbral y una lectura ruidosa, el controlador conmuta cada vez que el ruido cruza la consigna (*chattering*). La banda muerta $\Delta\theta_b = \theta_{off} - \theta_{on}$ debe superar la diferencia probable entre dos lecturas sucesivas sin cambio real (criterio editorial):

$$
\Delta\theta_{b,\min} = z\,\sigma\sqrt{2} \tag{14.7}
$$

donde:

- $\sigma$ es la desviación típica del ruido de lectura;
- $z$ = 3 da una probabilidad de conmutación espuria del orden de 0,1 %.

Con $\sigma$ = 0,004, $\Delta\theta_{b,\min}$ = 0,017 m³/m³.

**Dosis de la banda:**

$$
D = 1000\,\Delta\theta_b\,Z_r \;\text{(mm)}, \qquad V = 1000\,\Delta\theta_b\,V_s \;\text{(mL)} \tag{14.8}
$$

donde $V_s$ es el volumen de sustrato del contenedor (L). El número de pulsos es $\lceil V/V_{\text{pulso}} \rceil$.

**Experiencias publicadas con pulsos:**

- **BAY13:** pulsos de 45 mL en contenedores de 3,8 L (0,0118 m³/m³ por pulso), repetidos a los 10 min si la humedad no superaba el umbral (invernadero), y de 60 mL en vivero (0,0158).
- **BEL13:** micropulsos de 2 min con 3 min de pausa ("so that ... could be sensed more effectively by the sensors"), con estacas de 3 gal/h. Cada pulso aporta 378,5 mL, 0,0067 m³/m³ en un contenedor de 15 gal (56,8 L).
- **Por qué pulsar.** Los pulsos cortos con pausa dan tiempo al agua a llegar al sensor y evitan que el controlador sobrepase la banda.

### 14.2.7 Umbrales y respuesta del cultivo en contenedor

**BAY13 (*Abstract* y *Conclusions*)** mantuvo *Hibiscus acetosella* en contenedores de 3,8 L con ocho umbrales, de 0,10 a 0,45 m³/m³. Usó sensores EC-5 o 10HS con calibraciones propias por sustrato, por ejemplo $\theta = -0{,}4745 + 1{,}7647\,V$ en invernadero.

- **Crecimiento:** el peso seco aéreo pasó de 7,3 a 58,8 g en invernadero, y el riego total de 1,9 a 41,6 L por planta.
- **Eficiencia:** la eficiencia en el uso del agua bajó para umbrales por encima de 0,35. Con 0,35 m³/m³ las plantas fueron comercializables en los tres ensayos.
- **Pasar de 0,45 a 0,35** ahorró 18 L por planta con 4 g menos de peso seco en invernadero.

**BEL13 (*Results and discussion*)** usó en un vivero comercial una consigna de 0,46 m³/m³, "about at the midpoint of water availability" de su sustrato de corteza y papel, con cuatro sensores por fila.

- El agua aplicada bajó de 0,92 a 0,34 gal/árbol·día en cornejo (−63 %) y de 1,72 a 1,13 en arce (−34 %).
- BEL13 no publica en el texto disponible una comparación de crecimiento entre filas, por lo que el ahorro no se puede asociar a un efecto sobre la calidad [VERIFICAR EN FUENTE: datos de crecimiento de BEL13, si existen en la versión PDF].

**Lectura conjunta (criterio editorial).** En sustratos, el umbral es también una herramienta de **manejo del crecimiento**, no solo de prevención del estrés. Cada sustrato tiene su escala: 0,35 en el hibisco de BAY13 frente a 0,46 en BEL13. Un umbral publicado solo es trasladable con la curva de retención y la calibración del propio sustrato.

### 14.2.8 El balance FAO-56 como respaldo

El agotamiento estimado por el sensor ($D_{r,s} = 1000\,(\theta_{FC} - \theta_{\text{lect}})\,Z_r$) y el del balance diario de FAO-56 ($D_{r,m}$, Ec. 8.7) deben coincidir dentro de su incertidumbre conjunta.

**Regla de discrepancia (criterio editorial):**

1. Declarar discrepancia si $|D_{r,s} - D_{r,m}| > \max(2U_{95} \cdot 1000\,Z_r;\ 0{,}25\,\mathrm{RAW})$.
2. Si se repite dos días seguidos, pasar a **modo de respaldo**: regar cuando $D_{r,m}$ alcance la RAW efectiva, con la dosis de la banda, y emitir una alarma de mantenimiento.
3. Tras la intervención, reinicializar $D_{r,m}$ con una medida gravimétrica o con la lectura validada (FAO-56 Ec. 8.8).

**Fallos que detecta la regla:**

- sensor bloqueado o desconectado;
- deriva lenta, como en el capítulo 11;
- pérdida de contacto con el suelo.

AE354 (pp. 2–3) recoge fallos reales de este tipo: aire atrapado y crecimiento orgánico en tensiómetros, y respuesta lenta de los bloques granulares que impidió anular riegos.

---

## 14.3 Implementación práctica

### 14.3.1 Protocolo A — Construcción de las consignas

1. **Medio y cultivo.** Obtener $\theta_{FC}$, $\theta_{WP}$ (o la curva de retención) y $Z_r$, o el agua disponible del contenedor (capítulo 12). Elegir $p$ (FAO-56) o el MAD (NEH 652, Tabla 3–3) y declarar cuál se usa.
2. **Umbral fisiológico.** Calcular $\theta_t$ con la Ec. 14.1 y $\psi_t$ con la Ec. 14.3. Si $\psi_t$ queda fuera del rango del instrumento, por ejemplo más allá de 80 kPa para un tensiómetro (NEH 652, p. 9–14), cambiar de instrumento o subir la consigna.
3. **Guarda.** Sumar $U_{95}$ del presupuesto de incertidumbre del capítulo 11 (Ec. 14.6).
4. **Banda.** Medir el ruido $\sigma$ con la sonda en reposo durante 24 h, sin riego y de noche. Fijar $\Delta\theta_b \ge \Delta\theta_{b,\min}$ (Ec. 14.7) y $\theta_{off} \le \theta_{FC} - U_{95}$.
5. **Sensibilidad.** Comprobar con la calibración propia que $\theta_{off}$ está en la zona de sensibilidad aceptable (Ec. 14.5). Si no, bajar $\theta_{off}$ y limitar cada riego por tiempo o volumen.
6. **Dosis y pulsos.** Calcular $D$ o $V$ (Ec. 14.8) y el número de pulsos. Usar pulsos con pausa (BAY13; BEL13).

### 14.3.2 Protocolo B — Ubicación y número de sensores

1. Con un solo sensor para varias zonas, colocarlo en la **más seca** o más necesitada de agua (AE437, p. 2; AE442, p. 2), y ajustar los tiempos de las demás zonas.
2. En goteo, situar el sensor en una planta del cuarto inferior de caudales (capítulo 13), o corregir la dosis por EU: con la sonda en un emisor medio, el cuarto inferior recibe $(EU/100)\,D$.
3. En contenedores, insertar el sensor a una profundidad fija, con la cara perpendicular a la superficie para evitar la "sombra" de agua (BEL13, *Sensor placement*). Usar varias plantas: BEL13 promedió cuatro; en el vivero de BAY13 había dos sensores por parcela y el riego solo se activaba cuando ambos estaban por debajo del umbral (*Materials and methods*).
4. En suelo, colocarlo en la zona radicular activa y lejos de bordes y caminos. AE437 (p. 2) da reglas de distancia para céspedes.
5. AE354 (p. 2) advierte que la variabilidad espacial fue problemática con tensiómetros a 30 cm de los emisores. La posición respecto del bulbo húmedo forma parte de la consigna.

### 14.3.3 Protocolo C — Puesta en marcha y respaldo

1. Durante una semana, registrar en paralelo la lectura, el balance FAO-56 y al menos dos medidas gravimétricas o por pesada.
2. Ajustar el sesgo de la lectura si la diferencia media supera $\delta_{\max}$ (capítulo 11).
3. Activar la regla de discrepancia de la sección 14.2.8, el tiempo máximo por riego y el modo de respaldo.
4. Revisar las consignas en cada cambio de fase del cultivo (el MAD de NEH 652 cambia por fase en varios cultivos) y, en sustrato, con el envejecimiento (capítulo 7).

### 14.3.4 Decisión de la lógica de control

| Situación | Lógica | Razón (fuente) |
|---|---|---|
| Riego residencial o con turnos impuestos por normativa | Derivación con un umbral | Anula riegos innecesarios sin cambiar el programa (AE437, AE442) |
| Producción con sustrato y alta frecuencia | Bajo demanda con banda y pulsos | BAY13 y BEL13 |
| Suelo arenoso con goteo de alta frecuencia | Bajo demanda o derivación en tensión a 10–15 kPa | AE354, válido para arena fina |
| Franco o arcilla con umbral más allá de 80 kPa | Sensor volumétrico, no tensiómetro | Sección 14.2.2 |
| Sensor de bajo coste sin calibrar | No automatizar | Capítulos 9–11; capítulo 15 |

### 14.3.5 Módulo Python

```python
"""cap14_umbrales.py - Umbrales de riego basados en humedad medida (capitulo 14):
consigna de theta y de potencial matrico a partir de RAW, sensibilidad del sensor,
banda de guarda por incertidumbre, histeresis y respaldo con el balance FAO-56."""
import math
import numpy as np

CM_POR_KPA = 10.1972                  # 1 kPa = 10,197 cm de columna de agua


# --- FAO-56 cap. 8 ---------------------------------------------------------------------
def p_ajustada(p_tabla, etc):
    """FAO-56 Ec. 8.5: p = p_tabla + 0,04 (5 - ETc), limitada a [0,1; 0,8]."""
    return min(0.8, max(0.1, p_tabla + 0.04 * (5.0 - etc)))


def theta_umbral(theta_fc, theta_wp, p):
    """Ec. 14.1 (FAO-56 Ecs. 8.3, 8.4 y 8.8): theta_t = theta_FC - p (theta_FC - theta_WP)."""
    return theta_fc - p * (theta_fc - theta_wp)


def agotamiento_mm(theta_fc, theta, zr_m):
    """FAO-56 Ec. 8.8: Dr = 1000 (theta_FC - theta) Zr."""
    return 1000.0 * (theta_fc - theta) * zr_m


# --- van Genuchten (F11, F12) ----------------------------------------------------------
def vg_theta(h_cm, tr, ts, a, n):
    """Ec. 14.2: theta(h) de van Genuchten con m = 1 - 1/n (h en cm, positivo)."""
    m = 1.0 - 1.0 / n
    return tr + (ts - tr) / (1.0 + (a * h_cm) ** n) ** m


def vg_h(theta, tr, ts, a, n):
    """Ec. 14.3: inversa de la Ec. 14.2; devuelve h en cm."""
    m = 1.0 - 1.0 / n
    se = (theta - tr) / (ts - tr)
    return (se ** (-1.0 / m) - 1.0) ** (1.0 / n) / a


def p_equivalente(fraccion_cc, theta_fc, theta_wp):
    """Ec. 14.4: fraccion de TAW agotada cuando la consigna es una fraccion s de theta_FC."""
    return (1.0 - fraccion_cc) * theta_fc / (theta_fc - theta_wp)


# --- Sensibilidad del sensor ---------------------------------------------------------
def sensibilidad_exp(theta, b):
    """Ec. 14.5: con theta = a e^(b x), dx/dtheta = 1/(b theta)."""
    return 1.0 / (b * theta)


def cruce_exp(a, b, x0=0.3):
    """Punto donde a e^(b x) = x (cruce entre curva corregida y lectura de fabrica)."""
    x = x0
    for _ in range(100):
        f, df = a * math.exp(b * x) - x, a * b * math.exp(b * x) - 1.0
        x -= f / df
    return x


# --- Consignas con incertidumbre e histeresis -----------------------------------------
def consigna_encendido(theta_t, U):
    """Ec. 14.6: theta_on = theta_t + U (el riego empieza antes del umbral real)."""
    return theta_t + U


def banda_minima(sigma_ruido, z=3.0):
    """Ec. 14.7: banda muerta minima para que el ruido no conmute: z sigma sqrt(2)."""
    return z * sigma_ruido * math.sqrt(2.0)


def dosis(theta_on, theta_off, zr_m=None, v_sust_L=None):
    """Ec. 14.8: dosis de la banda, en mm (Zr) o en mL por contenedor (V_s)."""
    d = theta_off - theta_on
    if zr_m is not None:
        return 1000.0 * d * zr_m
    return 1000.0 * d * v_sust_L


def pulsos(theta_on, theta_off, v_sust_L, v_pulso_mL):
    """Numero de pulsos para recorrer la banda: ceil(Delta V_s / V_pulso)."""
    return math.ceil((theta_off - theta_on) * v_sust_L * 1000.0 / v_pulso_mL - 1e-9)


# --- Simulacion de control todo o nada ---------------------------------------------------
def simular_contenedor(theta0, et_dia_mL, v_sust_L, v_pulso_mL, theta_on, theta_off,
                       sigma, semilla=14, paso_min=10, dias=1):
    """Contenedor con ET diurna senoidal y lectura con ruido gaussiano. Si theta_off es
    None, el control usa un solo umbral (sin histeresis)."""
    rng = np.random.default_rng(semilla)
    n = int(dias * 24 * 60 / paso_min)
    t_h = (np.arange(n) * paso_min / 60.0) % 24.0
    forma = np.clip(np.sin(math.pi * (t_h - 6.0) / 12.0), 0.0, None)
    et = et_dia_mL * forma / forma.sum() * dias
    theta, regando, pulsos_n, arranques, minimo, ultimo = theta0, False, 0, 0, theta0, False
    for k in range(n):
        theta -= et[k] / (v_sust_L * 1000.0)
        minimo = min(minimo, theta)
        lectura = theta + rng.normal(0.0, sigma)
        if theta_off is None:
            activar = lectura < theta_on
        else:
            if not regando and lectura < theta_on:
                regando = True
            elif regando and lectura >= theta_off:
                regando = False
            activar = regando
        if activar:
            if not ultimo:
                arranques += 1
            theta += v_pulso_mL / (v_sust_L * 1000.0)
            pulsos_n += 1
        ultimo = activar
    return pulsos_n, arranques, minimo, theta


if __name__ == "__main__":
    print("1) FAO-56 y franco del tomate (capitulos 4 y 6)")
    p = p_ajustada(0.40, 4.465)
    tt = theta_umbral(0.2505, 0.1195, p)
    print(f"   p = {p:.4f}; theta_t = {tt:.4f}; RAW = {agotamiento_mm(0.2505, tt, 0.60):.1f} mm; "
          f"TAW = {agotamiento_mm(0.2505, 0.1195, 0.60):.1f} mm")
    vg = (0.0604, 0.4553, 0.0306, 1.3089)
    print(f"   vG: theta(33 kPa) = {vg_theta(33 * CM_POR_KPA, *vg):.4f}; "
          f"theta(1500 kPa) = {vg_theta(1500 * CM_POR_KPA, *vg):.4f}")
    h_t = vg_h(tt, *vg)
    print(f"   psi_t = -{h_t / CM_POR_KPA:.1f} kPa ({h_t:.0f} cm)")
    print("2) F13 (NEH 652, p. 9-14): 80 cbar en el franco")
    th80 = vg_theta(80 * CM_POR_KPA, *vg)
    print(f"   theta(80 kPa) = {th80:.4f}; agotamiento = {100 * (0.2505 - th80) / 0.131:.1f} % de TAW "
          f"(NEH: ~30 % en suelos medios y finos)")
    for kpa in (10, 15, 25):
        th = vg_theta(kpa * CM_POR_KPA, *vg)
        print(f"   {kpa} kPa: theta = {th:.4f}; agotamiento = {100 * (0.2505 - th) / 0.131:+.1f} % de TAW")
    print("3) F51: consigna = 50-75 % de la lectura a capacidad de campo")
    for s in (0.50, 0.75):
        print(f"   s = {s:.2f}: theta = {s * 0.2505:.4f}; p equivalente = {p_equivalente(s, 0.2505, 0.1195):.3f}")
    print(f"   theta_t / theta_FC del tomate = {tt / 0.2505:.3f}")
    print("4) F2 (via capitulo 9): sensibilidad del 5TE con la calibracion exponencial")
    a, b = 0.0181, 9.8851
    print(f"   cruce lectura = real en {cruce_exp(a, b):.4f}")
    for th in (0.10, 0.20, 0.26, 0.30):
        S = sensibilidad_exp(th, b)
        print(f"   theta = {th:.2f}: dx/dtheta = {S:.3f}; error de lectura 0,01 -> {0.01 / S:.4f} m3/m3")
    print("5) F54: pulsos y contraste ThetaProbe")
    print(f"   45 mL / 3,8 L = {45 / 3800:.4f}; 60 mL / 3,8 L = {60 / 3800:.4f} m3/m3 por pulso")
    for nom, c0, c1 in (("invernadero", 0.07, 0.78), ("Tifton", -0.03, 0.77), ("Watkinsville", 0.04, 0.62)):
        print(f"   {nom}: ThetaProbe a 0,10 = {c0 + c1 * 0.10:.3f}; a 0,45 = {c0 + c1 * 0.45:.3f}")
    for nom, tot, ahorro, pct in (("invernadero", 41.6, 18, 45), ("Tifton", 33.6, 21, 66), ("Watkinsville", 23.0, 8, 33)):
        print(f"   {nom}: {ahorro} L de {tot} L = {100 * ahorro / tot:.1f} % (publicado {pct} %)")
    for nom, g, tot, pct in (("Tifton", 19.8, 35.9, 55), ("Watkinsville", 8.3, 50.6, 15)):
        print(f"   {nom}: {g} g de {tot} g = {100 * g / tot:.1f} % (publicado {pct} %)")
    print("6) F55: micropulsos y ahorro")
    vp = 3 * 3785.41 / 60 * 2
    print(f"   pulso = 3 gal/h x 2 min = {vp:.1f} mL; en 15 gal ({15 * 3.78541:.1f} L) -> "
          f"{vp / (15 * 3785.41):.4f} m3/m3")
    for nom, g, s in (("cornejo", 0.92, 0.34), ("arce", 1.72, 1.13)):
        print(f"   {nom}: {g} -> {s} gal/arbol dia = {100 * (1 - s / g):.0f} % menos")
    print("7) Banda minima y consigna con incertidumbre (capitulo 11)")
    for U in (0.0244, 0.0126):
        on = consigna_encendido(tt, U)
        print(f"   U = {U}: theta_on = {on:.4f}; RAW efectiva = {agotamiento_mm(0.2505, on, 0.60):.1f} mm")
    print(f"   banda minima con sigma 0,004: {banda_minima(0.004):.4f} m3/m3")
```

**Salida:**

```text
1) FAO-56 y franco del tomate (capitulos 4 y 6)
   p = 0.4214; theta_t = 0.1953; RAW = 33.1 mm; TAW = 78.6 mm
   vG: theta(33 kPa) = 0.2505; theta(1500 kPa) = 0.1195
   psi_t = -102.9 kPa (1049 cm)
2) F13 (NEH 652, p. 9-14): 80 cbar en el franco
   theta(80 kPa) = 0.2061; agotamiento = 33.9 % de TAW (NEH: ~30 % en suelos medios y finos)
   10 kPa: theta = 0.3252; agotamiento = -57.1 % de TAW
   15 kPa: theta = 0.2985; agotamiento = -36.6 % de TAW
   25 kPa: theta = 0.2665; agotamiento = -12.2 % de TAW
3) F51: consigna = 50-75 % de la lectura a capacidad de campo
   s = 0.50: theta = 0.1253; p equivalente = 0.956
   s = 0.75: theta = 0.1879; p equivalente = 0.478
   theta_t / theta_FC del tomate = 0.780
4) F2 (via capitulo 9): sensibilidad del 5TE con la calibracion exponencial
   cruce lectura = real en 0.2754
   theta = 0.10: dx/dtheta = 1.012; error de lectura 0,01 -> 0.0099 m3/m3
   theta = 0.20: dx/dtheta = 0.506; error de lectura 0,01 -> 0.0198 m3/m3
   theta = 0.26: dx/dtheta = 0.389; error de lectura 0,01 -> 0.0257 m3/m3
   theta = 0.30: dx/dtheta = 0.337; error de lectura 0,01 -> 0.0297 m3/m3
5) F54: pulsos y contraste ThetaProbe
   45 mL / 3,8 L = 0.0118; 60 mL / 3,8 L = 0.0158 m3/m3 por pulso
   invernadero: ThetaProbe a 0,10 = 0.148; a 0,45 = 0.421
   Tifton: ThetaProbe a 0,10 = 0.047; a 0,45 = 0.317
   Watkinsville: ThetaProbe a 0,10 = 0.102; a 0,45 = 0.319
   invernadero: 18 L de 41.6 L = 43.3 % (publicado 45 %)
   Tifton: 21 L de 33.6 L = 62.5 % (publicado 66 %)
   Watkinsville: 8 L de 23.0 L = 34.8 % (publicado 33 %)
   Tifton: 19.8 g de 35.9 g = 55.2 % (publicado 55 %)
   Watkinsville: 8.3 g de 50.6 g = 16.4 % (publicado 15 %)
6) F55: micropulsos y ahorro
   pulso = 3 gal/h x 2 min = 378.5 mL; en 15 gal (56.8 L) -> 0.0067 m3/m3
   cornejo: 0.92 -> 0.34 gal/arbol dia = 63 % menos
   arce: 1.72 -> 1.13 gal/arbol dia = 34 % menos
7) Banda minima y consigna con incertidumbre (capitulo 11)
   U = 0.0244: theta_on = 0.2197; RAW efectiva = 18.5 mm
   U = 0.0126: theta_on = 0.2079; RAW efectiva = 25.6 mm
   banda minima con sigma 0,004: 0.0170 m3/m3
```

**Tabla 14.1 — Validación del módulo contra las fuentes.**

| Comprobación | Valor publicado o previo | Calculado | Resultado |
|---|---|---|---|
| FAO-56: $p$, $\theta_t$, RAW y TAW (capítulo 4) | 0,421; 0,1953; 33,1 mm; 78,6 mm | 0,4214; 0,1953; 33,1; 78,6 | Coincide |
| van Genuchten: 33 y 1500 kPa (capítulo 6) | 0,2505; 0,1195 | 0,2505; 0,1195 | Coincide |
| $\psi_t$ del tomate | — | −102,9 kPa | Derivado (Ec. 14.3) |
| NEH 652 (p. 9–14): 80 cbar en suelos medios | ~30 % de AWC | 33,9 % de TAW en el franco | Coherente |
| AE354: 10 y 15 kPa (arena fina) | Consigna operativa en arena | En el franco: $\theta$ 0,325 y 0,299, por encima de $\theta_{FC}$ | No trasladable |
| AE437: 50–75 % de la capacidad de campo | — | $p_{eq}$ = 0,956 y 0,478 en el franco | Derivado (Ec. 14.4) |
| F2: cruce del 5TE (capítulo 9) | Subestima desde ~0,26 | 0,2754 | Coincide |
| BAY13: aporte por pulso | 45 y 60 mL en 3,8 L | 0,0118 y 0,0158 m³/m³ | Derivado |
| BAY13: ahorros de 0,45 → 0,35 | 45, 66 y 33 % | 43,3; 62,5 y 34,8 % con los totales del resumen | Discrepancias de 2–4 puntos (errata 3) |
| BAY13: reducción de crecimiento | 55 % y 15 % | 55,2 % y 16,4 % | Coincide en Tifton; 1,4 puntos en Watkinsville |
| BEL13: ahorro | 0,92 → 0,34 y 1,72 → 1,13 gal | −63 % y −34 % | Derivado |
| BEL13: pulso | 2 min a 3 gal/h | 378,5 mL; 0,0067 m³/m³ en 15 gal | Derivado |

### 14.3.6 Erratas y discrepancias detectadas en las fuentes

1. **NEH 652 (p. 9–14).** Dice que "near 0 centibars is considered field capacity". Una succión cercana a 0 corresponde a saturación: en el franco del libro, $\theta$(0) = 0,455 frente a $\theta_{FC}$ = 0,2505 a 33 kPa (capítulo 6). La propia NEH 652 (p. 9–4, PDF 245) asume la capacidad de campo a 1/10 bar en arenas y a 1/3 bar en suelos medios y finos. Se interpreta como una simplificación para arenas, donde 10 kPa ya es una lectura baja del tensiómetro.
2. **AE437 (p. 3).** Afirma que, tras 24 h, la lectura "should be close to field capacity". Es razonable en las arenas de Florida, pero no en suelos de drenaje lento, donde la lectura a 24 h queda por encima de $\theta_{FC}$ y la consigna resultante es demasiado húmeda (criterio editorial; ver la sección 14.2.3).
3. **BAY13, ahorros relativos.** Con los totales de riego del resumen, pasar de 0,45 a 0,35 ahorra el 43,3 % (invernadero), el 62,5 % (Tifton) y el 34,8 % (Watkinsville). El texto publica 45, 66 y 33 %. Las diferencias pueden venir de medias por parcela que no se publican en el texto disponible; no se pueden resolver sin las tablas.
4. **AE354 frente a la extrapolación.** Los 10–15 kPa son correctos para arena fina. El error está en trasladarlos a otros suelos sin la curva de retención, no en la fuente.

---

## 14.4 Decisiones técnicas, modos de fallo y mitigación

| Situación o modo de fallo | Síntoma | Evidencia | Mitigación |
|---|---|---|---|
| Consigna en kPa copiada de otro suelo | Riego con el suelo drenando o estrés | Sección 14.2.2: 10 kPa = 0,325 en el franco | Recalcular con la curva propia (Ec. 14.2) |
| Umbral más allá del rango del tensiómetro | El tensiómetro pierde la columna y no dispara | NEH 652: 0–80 cbar; $\psi_t$ = −103 kPa | Sensor volumétrico o consigna más húmeda |
| Consigna del 50 % de la capacidad de campo en un franco | Estrés severo antes de regar | $p_{eq}$ = 0,956 | Usar la Ec. 14.4 |
| Consigna alta en la zona de baja sensibilidad | El riego no se detiene | F2: subestimación desde 0,26; BAY13: pendiente 0,62 | $\theta_{off}$ más baja y límite de tiempo o volumen |
| Sin banda de guarda | La humedad real baja de $\theta_t$ | Sección 14.2.5 | $\theta_{on} = \theta_t + U_{95}$ |
| Un solo umbral con lectura ruidosa | Muchos arranques de válvula | Caso 14.5 B: 23 frente a 11 | Banda $\ge z\sigma\sqrt 2$ |
| Pulsos largos sin pausa | El sensor sobrepasa la banda y hay lixiviación | BEL13: micropulsos | Pulsos de pocos minutos con pausa |
| Sensor en una planta no representativa | Parte de la zona en déficit | AE437; capítulo 13 | Zona más seca, cuarto inferior o corrección por EU |
| Sensor bloqueado o desconectado | La lectura no cambia y no se riega | Caso 14.5 A | Regla de discrepancia y respaldo FAO-56 |
| Umbral de sustrato publicado aplicado a otro sustrato | Crecimiento o consumo distinto del esperado | BAY13 (0,35) frente a BEL13 (0,46) | Calibración y curva del sustrato propio |
| Bloque granular con riegos frecuentes | No anula riegos | AE354 (p. 3) | Sensor de respuesta rápida |

---

## 14.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario A.** Tomate en el franco del libro con goteo (EU = 90 %, capítulo 13) y una sonda capacitiva con la calibración del capítulo 11 ($U_{95}$ = 0,0126). Se supone un ruido de lectura de $\sigma$ = 0,004 y un sesgo residual de +0,003. Para poner a prueba el respaldo, la ET real es un 5 % mayor que la del modelo y la sonda queda bloqueada en 0,24 desde el día 9.

**Escenario B.** Contenedor de 3,8 L con el umbral de 0,35 de BAY13, pulsos de 45 mL, un consumo de 400 mL/día y el mismo ruido. Se comparan tres días con un solo umbral y con histéresis.

**El ruido, el sesgo, la falla, los consumos y la evolución diaria son hipotéticos.**

```python
"""cap14_caso.py - Caso de estudio del capitulo 14 (DATOS HIPOTETICOS):
A) tomate en franco con goteo y sonda capacitiva calibrada;
B) contenedor de 3,8 L con sustrato de corteza y pulsos de 45 mL."""
import numpy as np
from cap14_umbrales import (p_ajustada, theta_umbral, agotamiento_mm, vg_h, CM_POR_KPA,
                            consigna_encendido, banda_minima, dosis, pulsos, simular_contenedor)

FC, WP, ZR, ETC = 0.2505, 0.1195, 0.60, 4.465      # capitulos 4 y 6
VG = (0.0604, 0.4553, 0.0306, 1.3089)
U_SONDA, SIGMA = 0.0126, 0.004                      # capitulo 11 (U, k = 2); ruido supuesto
EU = 0.90                                           # capitulo 13


def parte_a():
    p = p_ajustada(0.40, ETC)
    tt = theta_umbral(FC, WP, p)
    on = consigna_encendido(tt, U_SONDA)
    off = FC - U_SONDA
    D = dosis(on, off, zr_m=ZR)
    print("A) Tomate en franco")
    print(f"   theta_t = {tt:.4f} (psi = -{vg_h(tt, *VG) / CM_POR_KPA:.0f} kPa); theta_on = {on:.4f} "
          f"(psi = -{vg_h(on, *VG) / CM_POR_KPA:.0f} kPa); theta_off = {off:.4f} (psi = -{vg_h(off, *VG) / CM_POR_KPA:.0f} kPa)")
    print(f"   banda = {off - on:.4f} >= minima {banda_minima(SIGMA):.4f}; dosis = {D:.1f} mm; "
          f"intervalo = {D / ETC:.1f} dias")
    print(f"   sonda en emisor medio: el cuarto inferior recibe {EU * D:.1f} mm "
          f"(deficit {D * (1 - EU):.1f} mm por ciclo)")
    # Respaldo FAO-56: la ET real es un 5 % mayor que la del modelo; la sonda se bloquea el dia 9
    rng = np.random.default_rng(14)
    th, dr_mod, alarma, respaldo = FC, 0.0, 0, False
    lim = max(2 * U_SONDA * 1000 * ZR, 0.25 * agotamiento_mm(FC, tt, ZR))
    print(f"   limite de discrepancia = {lim:.1f} mm")
    for dia in range(1, 21):
        th -= 1.05 * ETC / (1000 * ZR)
        dr_mod += ETC
        th_pre = th
        lect = 0.24 if dia >= 9 else th + 0.003 + rng.normal(0, SIGMA)
        dr_s = agotamiento_mm(FC, lect, ZR)
        alarma = alarma + 1 if abs(dr_s - dr_mod) > lim else 0
        respaldo = respaldo or alarma >= 2
        regar = (dr_mod >= agotamiento_mm(FC, on, ZR)) if respaldo else (lect < on)
        marca = ""
        if regar:
            th += D / (1000 * ZR)
            dr_mod = max(dr_mod - D, 0.0)
            marca = "RIEGO"
        if dia in (4, 5, 8, 9, 10, 11, 12, 15, 16, 20) or regar:
            print(f"   dia {dia:2d}: real {th_pre:.4f}; lectura {lect:.4f}; Dr sonda {dr_s:5.1f}; "
                  f"Dr modelo {dr_mod:5.1f}; {'respaldo' if respaldo else 'sonda'} {marca}")
    print(f"   humedad real final = {th:.4f}; umbral {tt:.4f}")


def parte_b():
    v_s, v_p, on = 3.8, 45.0, 0.35                  # F54
    off = round(on + banda_minima(SIGMA) + 0.003, 2)
    print("B) Contenedor de 3,8 L (umbral de F54)")
    print(f"   theta_off = {off:.2f}; dosis de la banda = {dosis(on, off, v_sust_L=v_s):.0f} mL; "
          f"pulsos = {pulsos(on, off, v_s, v_p)}")
    for nombre, toff in (("un solo umbral", None), ("histeresis", off)):
        n, arr, mn, fin = simular_contenedor(0.40, 400.0, v_s, v_p, on, toff, SIGMA, dias=3)
        print(f"   {nombre}: {n} pulsos ({n * v_p:.0f} mL); {arr} arranques de valvula; "
              f"theta minima {mn:.4f}; final {fin:.4f}")


if __name__ == "__main__":
    parte_a()
    parte_b()
```

**Salida:**

```text
A) Tomate en franco
   theta_t = 0.1953 (psi = -103 kPa); theta_on = 0.2079 (psi = -77 kPa); theta_off = 0.2379 (psi = -42 kPa)
   banda = 0.0300 >= minima 0.0170; dosis = 18.0 mm; intervalo = 4.0 dias
   sonda en emisor medio: el cuarto inferior recibe 16.2 mm (deficit 1.8 mm por ciclo)
   limite de discrepancia = 15.1 mm
   dia  4: real 0.2192; lectura 0.2105; Dr sonda  24.0; Dr modelo  17.9; sonda 
   dia  5: real 0.2114; lectura 0.2130; Dr sonda  22.5; Dr modelo  22.3; sonda 
   dia  7: real 0.1958; lectura 0.1989; Dr sonda  30.9; Dr modelo  13.3; sonda RIEGO
   dia  8: real 0.2180; lectura 0.2230; Dr sonda  16.5; Dr modelo  17.7; sonda 
   dia  9: real 0.2102; lectura 0.2400; Dr sonda   6.3; Dr modelo  22.2; sonda 
   dia 10: real 0.2024; lectura 0.2400; Dr sonda   6.3; Dr modelo   8.6; respaldo RIEGO
   dia 11: real 0.2246; lectura 0.2400; Dr sonda   6.3; Dr modelo  13.1; respaldo 
   dia 12: real 0.2167; lectura 0.2400; Dr sonda   6.3; Dr modelo  17.6; respaldo 
   dia 14: real 0.2011; lectura 0.2400; Dr sonda   6.3; Dr modelo   8.5; respaldo RIEGO
   dia 15: real 0.2233; lectura 0.2400; Dr sonda   6.3; Dr modelo  13.0; respaldo 
   dia 16: real 0.2155; lectura 0.2400; Dr sonda   6.3; Dr modelo  17.4; respaldo 
   dia 18: real 0.1999; lectura 0.2400; Dr sonda   6.3; Dr modelo   8.4; respaldo RIEGO
   dia 20: real 0.2142; lectura 0.2400; Dr sonda   6.3; Dr modelo  17.3; respaldo 
   humedad real final = 0.2142; umbral 0.1953
B) Contenedor de 3,8 L (umbral de F54)
   theta_off = 0.37; dosis de la banda = 76 mL; pulsos = 2
   un solo umbral: 24 pulsos (1080 mL); 23 arranques de valvula; theta minima 0.3464; final 0.3684
   histeresis: 24 pulsos (1080 mL); 11 arranques de valvula; theta minima 0.3485; final 0.3684
```

**Paso A1 — Consignas.**

- $\theta_t$ = 0,1953 (−103 kPa), $\theta_{on}$ = 0,2079 (−77 kPa) y $\theta_{off}$ = $\theta_{FC} - U_{95}$ = 0,2379 (−42 kPa).
- La banda (0,030) supera la mínima (0,017).
- La dosis es de 18,0 mm y el intervalo de 4,0 días.
- La consigna de inicio queda a −77 kPa, dentro del rango de un tensiómetro, pero muy cerca de su límite práctico.

**Paso A2 — Uniformidad.** Con la sonda en un emisor medio, el cuarto inferior recibe 16,2 mm por ciclo, es decir, 1,8 mm menos. Sin lluvia ni lavado, ese déficit se acumula. Por eso conviene situar la sonda en el cuarto inferior (protocolo B).

**Paso A3 — Funcionamiento normal.**

- El día 7, la lectura (0,1989) dispara el riego cuando la humedad real es 0,1958, apenas por encima de $\theta_t$.
- El día anterior, el ruido había retrasado el disparo. **La banda de guarda absorbió ese retraso**: sin ella, la planta habría pasado el umbral.
- En la salida, "Dr modelo" se muestra después del riego del día.

**Paso A4 — Falla y respaldo.**

- Desde el día 9, la lectura queda fija en 0,24 ($D_{r,s}$ = 6,3 mm), mientras que el modelo llega a 22,2 mm.
- La discrepancia supera el límite (15,1 mm) los días 9 y 10, y el día 10 el sistema pasa a respaldo y riega.
- Hasta el día 20 riega cada 4 días. La humedad real antes de cada riego (0,2024; 0,2011; 0,1999) se mantiene sobre $\theta_t$ aunque el modelo subestima la ET un 5 %. La guarda también cubre el error del modelo durante el periodo analizado.

**Paso B — Histéresis.**

- Con un solo umbral, el contenedor recibe 24 pulsos en 3 días con 23 arranques de válvula.
- Con la banda de 0,35 a 0,37 (76 mL, 2 pulsos), recibe el mismo agua con **11 arranques**.
- La humedad mínima es similar (0,346 frente a 0,349). La histéresis no ahorra agua aquí, pero divide por dos el desgaste de válvulas y el consumo eléctrico de los solenoides.

**Decisión (criterio editorial).**

- En el franco, programar $\theta_{on}$ = 0,208 y $\theta_{off}$ = 0,238, con un máximo de 18 mm por riego.
- Situar la sonda en el cuarto inferior de emisores y mantener activo el respaldo FAO-56.
- En el contenedor, usar una banda de 0,02 m³/m³ con pulsos de 45 mL separados 10 min.

---

## 14.6 Autoevaluación técnica

### A. Preguntas conceptuales y de diseño

**A1.** ¿Por qué un tensiómetro no puede ejecutar el umbral FAO-56 del tomate en el franco del libro? ¿Qué alternativas hay?

*Criterio:* $\psi_t$ = −103 kPa queda fuera del rango práctico de 0–80 cbar (NEH 652, p. 9–14). Alternativas: sensor volumétrico, o consigna más húmeda (≤ 80 kPa, es decir, ≤ 34 % de TAW).

**A2.** Un fabricante recomienda fijar la consigna en el 50 % de la lectura a capacidad de campo. ¿Qué implica en un franco con $\theta_{FC}$ = 0,25 y $\theta_{WP}$ = 0,12?

*Criterio:* aplica la Ec. 14.4: $p_{eq}$ ≈ 0,96, casi el punto de marchitez. La regla procede de arenas (AE437).

**A3.** ¿Por qué la consigna alta de un controlador bajo demanda es más delicada que la baja?

*Criterio:* está cerca de $\theta_{FC}$, donde la sensibilidad cae (Ec. 14.5; F2, p. 77; BAY13). Si el sensor subestima, el riego no se detiene: hace falta un límite de tiempo o volumen.

**A4.** ¿Qué compensa la banda de guarda y qué coste tiene?

*Criterio:* compensa la incertidumbre de medida, con riegos más frecuentes y una RAW efectiva menor (sección 14.2.5). Cuantifica el coste en mm.

**A5.** ¿Para qué sirve el balance FAO-56 si ya hay sensor?

*Criterio:* detecta fallos y derivas con la regla de discrepancia y permite seguir regando en modo de respaldo (sección 14.2.8; AE354, fallos reales).

**A6.** ¿Se puede usar el umbral de 0,35 m³/m³ de BAY13 en otro vivero?

*Criterio:* no sin la curva y la calibración del sustrato propio. BEL13 usó 0,46 en otro sustrato, que era el punto medio de su agua disponible.

### B. Problemas de cálculo

**B1.** Con $p_{\text{tabla}}$ = 0,50, $ET_c$ = 7,0 mm/día, $\theta_{FC}$ = 0,30, $\theta_{WP}$ = 0,15 y $Z_r$ = 0,5 m, calcula $p$, $\theta_t$ y RAW.

*Criterio de verificación:* $p$ = 0,42; $\theta_t$ = 0,237; RAW = 31,5 mm.

**B2.** Con la curva de van Genuchten del franco, calcula $\psi_m$ para $\theta$ = 0,22 y $\theta$ a 50 kPa. ¿Qué fracción de TAW está agotada a 50 kPa?

*Criterio de verificación:* $\psi_m$ = −59,2 kPa; $\theta$(50 kPa) = 0,2283; agotamiento del 16,9 % de TAW.

**B3.** Un controlador fija la consigna en el 60 % de la lectura a capacidad de campo. Con $\theta_{FC}$ = 0,30 y $\theta_{WP}$ = 0,15, ¿qué $p_{eq}$ implica?

*Criterio de verificación:* $p_{eq}$ = 0,80.

**B4.** Con la calibración del 5TE de F2, ¿qué error de humedad produce un error de lectura de 0,015 a $\theta$ = 0,25?

*Criterio de verificación:* $\delta\theta$ = 9,8851 × 0,25 × 0,015 = 0,0371 m³/m³.

**B5.** Con el umbral de B1 y $U_{95}$ = 0,02, calcula $\theta_{on}$ y la RAW efectiva.

*Criterio de verificación:* $\theta_{on}$ = 0,257; RAW efectiva = 21,5 mm (frente a 31,5).

**B6.** El ruido de una sonda es $\sigma$ = 0,006. Calcula la banda mínima con $z$ = 3. Para una banda de 0,30 a 0,33 en un contenedor de 5 L con pulsos de 60 mL, ¿cuántos pulsos hacen falta?

*Criterio de verificación:* $\Delta\theta_{b,\min}$ = 0,0255; $V$ = 150 mL → 3 pulsos.

**B7.** Un emisor de 2 L/h funciona en pulsos de 3 min sobre 10 L de sustrato. ¿Cuánto sube $\theta$ por pulso si todo el agua queda retenida?

*Criterio de verificación:* 100 mL → 0,010 m³/m³ por pulso.

---

## 14.7 Resumen de estado

1. La consigna fisiológica es $\theta_t = \theta_{FC} - p(\theta_{FC} - \theta_{WP})$ (0,1953 en el franco). Con van Genuchten equivale a −103 kPa, fuera del rango de los tensiómetros (0–80 cbar). Las consignas en kPa (10–15 kPa en arena, AE354) y en porcentaje de la capacidad de campo (50–75 %, AE437) no se trasladan sin la curva de retención.
2. La sensibilidad del sensor cae en la zona húmeda (F2: de 1,01 a 0,39 entre 0,10 y 0,26; BAY13: pendientes de 0,62 a 0,78 frente a otro sensor). La consigna alta debe quedar por debajo de esa zona, con un límite de tiempo o volumen.
3. La guarda $\theta_{on} = \theta_t + U_{95}$ reduce la RAW efectiva a 25,6 mm con $U_{95}$ = 0,0126, o a 18,5 mm con 0,0244. La banda muerta $\ge 3\sigma\sqrt 2$ evita conmutaciones: en el caso, 11 arranques frente a 23.
4. En contenedor, los umbrales son también herramientas de manejo del crecimiento (BAY13: 0,35 comercializable, con 18 L/planta de ahorro frente a 0,45; BEL13: 0,46 y −63 % de agua). El balance FAO-56, con regla de discrepancia, mantuvo el riego tras una falla de la sonda.
5. El capítulo 15 convierte estos requisitos en una especificación metrológica: exactitud, resolución, deriva, muestreo, modos de falla seguros y lista de aceptación antes de pasar el control de válvulas a nodos electrónicos.
