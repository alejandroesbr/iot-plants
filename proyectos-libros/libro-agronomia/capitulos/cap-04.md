# Capítulo 4 — Balance hídrico de la zona radicular: TAW, RAW, $K_s$, láminas y tiempos de riego

**Módulo 1 — Demanda hídrica y balance de agua según FAO-56 (edición revisada 2025)**

**Prerrequisitos:**

- Capítulo 3: $ET_c$, $K_c$, $K_{cb}$ y $K_e$.
- Capítulo 5, para medir $\theta$. Mientras tanto, este capítulo usa valores tabulados de $\theta_{FC}$ y $\theta_{WP}$.

**Fuentes:**

- **FAO-56 Rev. 1:** Santos Pereira, L. *et al.* (2025). *Crop evapotranspiration*. FAO Irrigation and Drainage Paper No. 56 Rev. 1. Archivo `fuentes/FAO56_2025_Rev1.pdf`, cap. 8, pp. 255–291. Las referencias entre corchetes, por ejemplo [FAO 8.6], remiten a sus ecuaciones.
- **FAO Mód. 9:** Savva, A. P. y Frenken, K. (2002). *Irrigation Manual. Module 9: Localized irrigation systems: planning, design, operation and maintenance*. FAO-SAFR, Harare. https://www.fao.org/4/ai598e/ai598e.pdf. Archivo `fuentes/FAO_IrrigationManual_Module9_Localized_2002.pdf`, cap. 2, pp. 3–15. Se descargó con `exa` y `curl -L` el 28-nov-2026 porque FAO-56 Rev. 1 no da las ecuaciones para pasar de lámina neta a lámina bruta ni a tiempo de riego por goteo. Las referencias del tipo [M9 Ec. 12] remiten a este documento.

**Método de verificación:**

- Las ecuaciones que salieron corruptas al extraer el texto se leyeron en la página del PDF: Ec. 8.18 a 8.25 de FAO-56; Ec. 3, 4, 12 y 18 y Tablas 4, 5 y 6 del Mód. 9.
- El módulo Python de la sección 4.3 reproduce los Ejemplos 8.1, 8.2 y 8.4 de FAO-56 y los Ejemplos 2, 4, 5, 6 y 7 del Mód. 9.
- Las erratas encontradas se documentan en la sección 4.3.4.

---

## 4.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Calcular TAW y RAW** a partir de $\theta_{FC}$, $\theta_{WP}$, $Z_r$ y $p$, incluido el ajuste de $p$ por la tasa de $ET_c$. Se verifica reproduciendo la tabla del Ejemplo 8.1 de FAO-56 (problema B1).
2. **Llevar el balance diario del agotamiento $D_r$** con lluvia, riego, ascenso capilar y percolación profunda, y **calcular $K_s$** por estrés hídrico. Se verifica reproduciendo el Ejemplo 8.2 (problema B2).
3. **Cuantificar el estrés salino:**
   - el coeficiente $K_s$ salino;
   - las correcciones de $\theta_{WP}$, TAW y $p$;
   - el $K_s$ combinado de salinidad y agua.

   Se verifica reproduciendo la tabla del Ejemplo 8.4 (problema B3).
4. **Programar el riego por goteo**:
   - la fecha, según el criterio de no superar RAW;
   - la lámina neta y la bruta, con eficiencia de aplicación y requerimiento de lixiviación;
   - el tiempo de riego a partir del caudal del emisor y del marco de plantación.

   Se verifica reproduciendo los Ejemplos 2, 4 y 7 del Mód. 9 (problema B4) y con el caso de la sección 4.5.
5. **Distinguir** las convenciones y símbolos que FAO-56 y el Mód. 9 usan de forma distinta ($K_s$, $K_r$, $p$) y **evitar contar dos veces** la reducción por mojado parcial. Se verifica con las preguntas A2 y A3.

### Alcance

- **Incluye:**
  - el balance de un solo depósito para la zona radicular [FAO 8.7];
  - las funciones de producción de FAO-33 y FAO-29 tal como las recoge FAO-56;
  - el diseño agronómico del riego localizado: necesidades, lixiviación, área mojada, frecuencia, duración y uniformidad de diseño.
- **No incluye:**
  - el diseño hidráulico de laterales, terciarias y principal (pérdidas de carga, Mód. 9, cap. 3);
  - el cálculo del ascenso capilar con nivel freático [FAO 8.9–8.14], que solo se presenta en forma general;
  - la medición de $\theta$ con sensores (capítulos 5 y 8 a 11);
  - la prueba de uniformidad en campo (capítulo 13).

---

## 4.2 Fundamento físico y matemático

### 4.2.1 Del cultivo estándar al cultivo real

Cuando falta agua en el suelo o hay sales, la transpiración baja. FAO-56 Rev. 1 lo representa multiplicando el coeficiente de transpiración por un coeficiente de estrés $K_s$ [FAO 8.1 y 8.2]:

$$
ET_{c,\text{act}} = (K_s\,K_{cb} + K_e)\,ET_o \qquad \text{o bien} \qquad ET_{c,\text{act}} = K_s\,K_c\,ET_o
\tag{4.1}
$$

donde:

- $ET_{c,\text{act}}$ es la evapotranspiración real, en mm/día;
- $K_s$ es el coeficiente de estrés hídrico o salino: $K_s$ = 1 sin estrés y $K_s$ < 1 con estrés.

$K_s$ actúa solo sobre la transpiración. Por eso la forma dual es más exacta. La forma simple es aceptable cuando la evaporación del suelo es una parte pequeña de $ET_c$ (cap. 8, p. 255). Con salinidad, la fuente recomienda aplicar $K_s$ solo con el enfoque dual (p. 285).

### 4.2.2 Agua total y agua fácilmente disponible

**Agua total disponible.** Es el agua retenida entre la capacidad de campo y el punto de marchitez permanente en la profundidad radicular [FAO 8.3]:

$$
TAW = 1000\,(\theta_{FC} - \theta_{WP})\,Z_r
\tag{4.2}
$$

donde:

- $TAW$ está en mm;
- $\theta_{FC}$ y $\theta_{WP}$ son humedades volumétricas, en m³/m³ (valores típicos en la Tabla 7.5 de FAO-56);
- $Z_r$ es la profundidad radicular efectiva, en m (Tablas 6.1 a 6.3);
- 1000 convierte m de agua en mm.

**Agua fácilmente disponible.** Es la fracción de TAW que el cultivo extrae sin estrés [FAO 8.4]:

$$
RAW = p\,TAW
\tag{4.3}
$$

**Fracción de agotamiento $p$.** La Tabla 8.1 de FAO-56 da $p$ para hortalizas con $ET_c$ ≈ 5 mm/día; por ejemplo, tomate 0,40, lechuga 0,30, pepino 0,45 y fresa 0,25. Se ajusta a la demanda real [FAO 8.5]:

$$
p = p_{\text{Tab}} + 0{,}04\,(5 - ET_c), \qquad 0{,}1 \le p \le 0{,}8
\tag{4.4}
$$

donde $ET_c$ está en mm/día.

**Otras correcciones de $p$ que indica la fuente (pp. 256–257):**

- **Por textura:** se reduce un 5–10 % en suelos finos y se aumenta un 5–10 % en suelos gruesos.
- **Por método de riego:** los valores tabulados corresponden a intervalos largos (riego por superficie). El usuario puede reducirlos para riego frecuente.
- **Por gestión:** el agotamiento permitido de gestión (MAD) es parecido a RAW, pero incluye criterios económicos. MAD < RAW si se quiere evitar riesgos; MAD > RAW si el déficit es deliberado.

### 4.2.3 Coeficiente de estrés hídrico

El agotamiento $D_r$ es el agua consumida respecto de la capacidad de campo: $D_r$ = 0 a capacidad de campo y $D_r$ = TAW en el punto de marchitez. El estrés empieza cuando $D_r$ supera RAW y crece linealmente hasta TAW [FAO 8.6]:

$$
K_s =
\begin{cases}
1 & \text{si } D_r \le RAW \\[4pt]
\dfrac{TAW - D_r}{TAW - RAW} = \dfrac{TAW - D_r}{(1 - p)\,TAW} & \text{si } D_r > RAW
\end{cases}
\tag{4.5}
$$

### 4.2.4 Balance diario de la zona radicular

La zona radicular se trata como un depósito. El agotamiento al final del día $i$ es [FAO 8.7]:

$$
D_{r,i} = D_{r,i-1} - (P - RO)_i - I_i - CR_i + ET_{c,\text{act},i} + DP_i, \qquad 0 \le D_{r,i} \le TAW
\tag{4.6}
$$

donde:

- $P$ es la precipitación y $RO$ la escorrentía, en mm;
- $I$ es la lámina de riego infiltrada, en mm, **expresada sobre toda la superficie del campo**;
- $CR$ es el ascenso capilar desde el nivel freático, en mm; se calcula con las Ec. 8.9 a 8.14 de FAO-56 y vale cero si no hay nivel freático cercano;
- $DP$ es la percolación profunda, en mm.

**Reglas de la fuente (pp. 267–275):**

- **Lluvia despreciable:** las lluvias diarias menores que 0,2 $ET_o$ se evaporan y pueden ignorarse.
- **Agotamiento inicial** a partir de una humedad medida $\theta_{i-1}$ [FAO 8.8]:

  $$
  D_{r,i-1} = 1000\,(\theta_{FC} - \theta_{i-1})\,Z_r
  \tag{4.7}
  $$

  Tras una lluvia intensa o un riego abundante se puede suponer $D_r$ ≈ 0.
- **Percolación profunda.** El agua que supera la capacidad de campo se pierde el mismo día, después de descontar la ET de ese día [FAO 8.15]:

  $$
  DP_i = (P_i - RO_i) + I_i - ET_{c,\text{act},i} - D_{r,i-1} \ge 0
  \tag{4.8}
  $$

  Mientras $D_{r,i} > 0$, se toma $DP_i$ = 0.
- **Raíces en crecimiento.** El agotamiento se actualiza con la humedad del subsuelo que se incorpora (Ejemplo 8.3):

  $$
  D_{r,i} = D_{r,i-1} + 1000\,(\theta_{FC} - \theta_{\text{sub},i-1})\,\Delta Z_{r,i}
  $$

  donde:
  - $\Delta Z_{r,i}$ es lo que creció la profundidad radicular el día $i$, en m;
  - $\theta_{\text{sub},i-1}$ es la humedad del subsuelo que se incorpora, en m³/m³.
- **Criterio de riego:**
  - Para no tener estrés, hay que regar antes de que se agote RAW, o justo cuando se agota, de modo que siempre $D_{r,i} \le RAW$.
  - Para no lavar nutrientes, la lámina neta debe ser $I_i \le D_{r,i}$, salvo que se necesite lixiviar sales (p. 274).

### 4.2.5 Respuesta del rendimiento al estrés hídrico

La función lineal de FAO-33 relaciona la caída del rendimiento con el déficit de evapotranspiración [FAO 8.18]:

$$
1 - \frac{Y_a}{Y_m} = K_y\left(1 - \frac{ET_{c,\text{act}}}{ET_c}\right)
\tag{4.9}
$$

donde:

- $Y_a$ es el rendimiento real y $Y_m$ el máximo, en kg/ha;
- $K_y$ es el factor de respuesta del rendimiento.

La Tabla 8.7 da los valores estacionales de $K_y$; por ejemplo, tomate 1,05–1,35 y pepino 0,95. $K_y$ > 1 significa que el rendimiento cae proporcionalmente más que la ET.

### 4.2.6 Estrés salino

**Rendimiento frente a salinidad** (FAO-29) [FAO 8.19]:

$$
\frac{Y_a}{Y_m} = 1 - \left(EC_e - EC_{e,\text{thr}}\right)\frac{b}{100}, \qquad EC_e > EC_{e,\text{thr}}
\tag{4.10}
$$

donde:

- $EC_e$ es la conductividad eléctrica media del extracto de saturación en la zona radicular, en dS/m;
- $EC_{e,\text{thr}}$ es el umbral a partir del cual baja el rendimiento, en dS/m;
- $b$ es la pérdida de rendimiento por unidad de $EC_e$ sobre el umbral, en %/(dS/m).

Para el tomate, la Tabla 8.8 (p. 281) da $EC_{e,\text{thr}}$ = 0,9–2,5 dS/m, $b$ = 9,0–9,9 %/(dS/m) y tolerancia moderadamente sensible (MS).

**Salinidad sin estrés hídrico** ($D_r \le RAW$). Combinando (4.9) y (4.10) [FAO 8.20]:

$$
K_s = 1 - \frac{b}{K_y\,100}\left(EC_e - EC_{e,\text{thr}}\right)
\tag{4.11}
$$

**Salinidad con estrés hídrico.** Las sales elevan el punto de marchitez efectivo [FAO 8.21 y 8.22]:

$$
\theta_{WP,\text{salt}} = \theta_{WP} + \frac{b}{100}\left(\frac{EC_e - EC_{e,\text{thr}}}{10}\right)(\theta_{FC} - \theta_{WP}), \qquad
TAW_{\text{salt}} = 1000\,(\theta_{FC} - \theta_{WP,\text{salt}})\,Z_r
\tag{4.12}
$$

También reducen la fracción agotable [FAO 8.23 corregida y 8.24]:

$$
p_{\text{salt}} = p - \frac{b}{100}\left(EC_e - EC_{e,\text{thr}}\right)p, \qquad RAW_{\text{salt}} = p_{\text{salt}}\,TAW_{\text{salt}}
\tag{4.13}
$$

El coeficiente combinado, para $D_r > RAW_{\text{salt}}$, es [FAO 8.25]:

$$
K_s = \left(\frac{TAW_{\text{salt}} - D_r}{TAW_{\text{salt}} - RAW_{\text{salt}}}\right)\left(1 - \frac{b}{K_y\,100}\left(EC_e - EC_{e,\text{thr}}\right)\right)
\tag{4.14}
$$

**Límites de validez (p. 289):**

- Las Ec. (4.10), (4.11) y (4.14) representan efectos promediados en semanas o meses. No predicen la $ET_{c,\text{act}}$ de un día concreto ni la toxicidad de iones específicos.
- Deben restringirse a $EC_e < EC_{e,\text{thr}} + 50/b$.
- Si no se conoce $K_y$, se puede suponer $K_y$ = 1.

**$EC_e$ en régimen estacionario.** Con la fórmula de lavado de FAO-29, que supone una extracción de agua del 40-30-20-10 % por cuartos de la zona radicular [FAO 8.26]:

$$
EC_e = \frac{1 + LF}{LF}\,\frac{EC_{iw}}{5}
\tag{4.15}
$$

donde:

- $EC_{iw}$ es la conductividad del agua de riego, en dS/m;
- $LF$ es la fracción de lavado real.

Con $LF$ de 0,15 a 0,20, la Ec. (4.15) da $EC_e$ ≈ 1,5 $EC_{iw}$ (1,53 y 1,20 veces, respectivamente).

### 4.2.7 De lámina neta a lámina bruta en riego localizado

**Equivalencia de símbolos con el Mód. 9:**

| Mód. 9 | Este libro | Motivo |
|---|---|---|
| $IR_n$, $IR_g$ | $I_n$, $I_g$ | Láminas neta y bruta, en mm |
| $K_s$ (Ec. 4: agua almacenada en la zona radicular / agua aplicada) | $C_s$ | Evitar la confusión con el $K_s$ de estrés de FAO-56 |
| $K_r$ (reducción por cobertura del suelo, Tabla 1) | No se usa | Distinto del $K_r$ de evaporación del cap. 7 de FAO-56 (ver abajo) |
| $P$ (agotamiento permitido) | MAD | Distinto del $p$ de FAO-56 |
| $R$ (lluvia) | $P_e$ | Precipitación efectiva |

**Por qué no se aplica el $K_r$ del Mód. 9.** El Mód. 9 reduce $ET_c$ con un factor $K_r$ según la cobertura del suelo, para descontar la menor evaporación de un suelo mojado solo en parte. En este libro esa reducción ya está incluida:

- con el enfoque simple, porque los $K_c$ de hortalizas de FAO-56 Rev. 1 suponen mojado típico de goteo (capítulo 3, sección 3.2.5);
- con el enfoque dual, porque $f_{ew}$ y $f_w$ limitan $K_e$.

Aplicar además $K_r$ contaría dos veces la misma reducción. Es un criterio editorial de este libro y combina dos fuentes con supuestos distintos.

**Eficiencia de aplicación** [M9 Ec. 4]:

$$
E_a = C_s\,\frac{EU}{100}
\tag{4.16}
$$

donde:

- $C_s$ es la razón entre el agua almacenada en la zona radicular y el agua aplicada: 0,87 en arena gruesa o suelo superficial ligero sobre subsuelo de grava; 0,91 en arena; 0,95 en limo; 1,00 en franco y arcilla;
- $EU$ es la uniformidad de emisión de diseño, en %; no debería ser menor que el 90 %.

Como alternativa, Rainbird International (1980), citado en el Mód. 9 (p. 4), recomienda $E_a$ = 0,85 en clima cálido y seco, 0,90 en clima moderado y 0,95 en clima húmedo cuando el área mojada por un emisor no supera 60 cm de diámetro.

**Requerimiento de lixiviación.** Con riego de alta frecuencia, el Mód. 9 adopta la relación de Keller y Bliesner (1990) [M9 Ec. 6 y 7]:

$$
LR_t = \frac{EC_w}{2\,\max EC_e}, \qquad LR = LR_t\,\frac{I_n}{E_a}
\tag{4.17}
$$

donde:

- $EC_w$ es la conductividad del agua de riego, en dS/m;
- $\max EC_e$ es la $EC_e$ que reduce el rendimiento a cero, en dS/m. La Tabla 2 del Mód. 9 da 12,5 dS/m para el tomate (mínimo 2,5), 10 para el pepino y 9 para la lechuga.

**Lámina bruta.** Combinando la Ec. 3 y la Ec. 7 del Mód. 9, con $I_n$ ya neto de la precipitación efectiva (la que resta el balance (4.6)):

$$
I_g = \frac{I_n}{E_a}\,(1 + LR_t)
\tag{4.18}
$$

Para que haya lixiviación, el agua neta debe haber cubierto antes el agotamiento. Por eso la Ec. (4.18) se aplica sobre la lámina que repone $D_r$.

### 4.2.8 Área mojada, emisores y tiempo de riego

**Porcentaje de área mojada** [M9 Ec. 10]:

$$
P_w = \frac{100\,N_p\,S_{\text{em}}\,W}{S_p\,S_r}
\tag{4.19}
$$

donde:

- $P_w$ es el porcentaje de área mojada, en %;
- $N_p$ es el número de emisores por planta;
- $S_{\text{em}}$ es la separación entre emisores, en m;
- $W$ es el ancho de la franja mojada, en m;
- $S_p$ es la separación entre plantas en la fila y $S_r$ entre filas, en m.

Valores orientativos de la fuente:

- **Ancho de la franja mojada $W$:** Tabla 4 del Mód. 9 (emisor de 4 L/h). Por ejemplo, en suelo medio (de franco arenoso a franco) y homogéneo de 0,75 m de profundidad, $S_{\text{em}}' \times W$ = 0,7 × 0,9 m.
- **$P_w$ recomendado:**
  - para cultivos muy espaciados, al menos 33 % y como máximo 67 %;
  - en zonas de baja pluviometría, 50–60 %;
  - para cultivos en hileras con laterales separados menos de 1,8 m, $P_w$ suele acercarse al 100 % (p. 6).

**Número de emisores y separación** [M9 Ec. 8 y 9]:

$$
N_p = \frac{S_p\,S_r\,(P_w/100)}{A_w}, \qquad S_{\text{em}} = \frac{S_p}{N_p}
$$

donde $A_w$ es el área mojada por un emisor, en m² (Tabla 3 del Mód. 9: arenoso 0,5–2; franco 2–6; arcilla 6–15).

**Duración del riego** [M9 Ec. 12]. Con la lámina bruta convertida a volumen por planta:

$$
T_a = \frac{I_g\,S_p\,S_r}{N_p\,q}
\tag{4.20}
$$

donde:

- $T_a$ es la duración del riego, en h;
- $I_g$ es la lámina bruta, en mm (1 mm sobre 1 m² equivale a 1 L);
- $q$ es el caudal nominal del emisor, en L/h.

Criterios de diseño de la fuente (ASAE, 1990, citado en el Mód. 9, p. 9): el sistema debe diseñarse para operar el mayor tiempo posible, pero sin superar el 90 % del tiempo disponible ni 22 h/día.

**Uniformidad de emisión de diseño** [M9 Ec. 18]:

$$
EU = 100\left(1 - \frac{1{,}27\,C_v}{\sqrt{N_p}}\right)\frac{q_m}{q_a}
\tag{4.21}
$$

donde:

- $EU$ es la uniformidad de emisión de diseño, en %;
- $C_v$ es el coeficiente de variación de fabricación del emisor;
- $q_m$ es el caudal mínimo de la subunidad, a la presión mínima, en L/h;
- $q_a$ es el caudal medio de diseño, en L/h.

Clasificación de $C_v$ según ASAE (Tabla 5 del Mód. 9):

| Tipo de emisor | $C_v$ | Clasificación |
|---|---|---|
| Puntual | < 0,05 | Excelente |
| Puntual | 0,05–0,07 | Promedio |
| Puntual | 0,07–0,11 | Marginal |
| Puntual | 0,11–0,15 | Pobre |
| Puntual | > 0,15 | Inaceptable |
| Lineal (cinta) | < 0,10 | Buena |
| Lineal (cinta) | 0,10–0,20 | Promedio |
| Lineal (cinta) | > 0,20 | De marginal a inaceptable |

Rangos de EU recomendados (Tabla 6 del Mód. 9):

| Tipo de emisor y cultivo | EU con pendiente < 2 % | EU con pendiente > 2 % |
|---|---|---|
| Puntual, cultivos perennes, separación > 4 m | 90–95 % | 85–90 % |
| Puntual, cultivos perennes o semipermanentes, separación < 4 m | 85–90 % | 80–90 % |
| Lineal, cultivos anuales o perennes | 80–90 % | 70–85 % |

---

## 4.3 Implementación práctica

### 4.3.1 Protocolo de programación del riego

1. **Caracterizar el suelo.** Obtener $\theta_{FC}$ y $\theta_{WP}$ del suelo, medidos (capítulos 5 y 6) o de la Tabla 7.5 de FAO-56. Obtener $Z_r$ para la etapa (Tablas 6.1 a 6.3).
2. **Calcular TAW y RAW.** Calcular TAW (4.2), ajustar $p$ (4.4) y calcular RAW (4.3). Con salinidad, calcular también $TAW_{\text{salt}}$ y $RAW_{\text{salt}}$ (4.12 y 4.13).
3. **Iniciar el balance.** Fijar el agotamiento inicial: $D_r$ = 0 tras un riego abundante, o la Ec. (4.7) a partir de una humedad medida.
4. **Llevar el balance cada día.** Calcular $ET_c$ (capítulo 3), $K_s$ (4.5 o 4.14) y $ET_{c,\text{act}}$ (4.1), y actualizar $D_r$ (4.6) y $DP$ (4.8).
5. **Decidir el riego.** Regar el día $i$ si $D_{r,i-1} - P_{e,i} + ET_{c,i} > RAW$ (o el umbral MAD que se haya adoptado). La lámina neta es $I_n = D_{r,i-1} - P_{e,i}$, es decir, se lleva la zona radicular a capacidad de campo.
6. **Pasar a lámina bruta y tiempo.** Calcular $E_a$ (4.16), $LR_t$ (4.17), $I_g$ (4.18) y $T_a$ (4.20). Comprobar que $T_a$ por subunidad, multiplicado por el número de subunidades, no supera 22 h/día.
7. **Verificar el diseño.** Comprobar $P_w$ (4.19) y la EU de diseño (4.21) con el $C_v$ del fabricante.

### 4.3.2 Riego localizado y volumen de suelo mojado

Con goteo, solo una fracción $P_w$ del suelo almacena el agua de riego. El Ejemplo 6 del Mód. 9 calcula la reserva por planta sobre el **área mojada** ($S_p\,S_r\,P_w$) y adopta un agotamiento del 20 % para goteo. Por eso en goteo conviene comparar dos estimaciones:

- **TAW de campo completo:** la Ec. (4.2), que corresponde a la hipótesis de FAO-56 de mojado de toda la superficie.
- **TAW del volumen mojado:** $TAW_w = TAW\,(P_w/100)$, expresada como lámina equivalente sobre todo el campo.

Para programar, este libro recomienda $TAW_w$, porque es más conservadora. Es un criterio editorial basado en el Ejemplo 6 del Mód. 9.

### 4.3.3 Implementación en Python y validación

```python
"""Balance de la zona radicular (FAO-56 Rev. 1, cap. 8) y riego localizado (FAO Mód. 9)."""
import math

# --- FAO-56 Rev. 1, cap. 8 ---------------------------------------------------
def taw(theta_fc, theta_wp, zr):
    """Ec. 4.2 [FAO 8.3], mm."""
    return 1000 * (theta_fc - theta_wp) * zr

def p_ajustado(p_tab, etc):
    """Ec. 4.4 [FAO 8.5], limitado a 0,1 <= p <= 0,8."""
    return min(max(p_tab + 0.04 * (5 - etc), 0.1), 0.8)

def ks_agua(dr, taw_mm, raw_mm):
    """Ec. 4.5 [FAO 8.6]."""
    return 1.0 if dr <= raw_mm else max((taw_mm - dr) / (taw_mm - raw_mm), 0.0)

def paso_dr(dr_prev, etc, taw_mm, raw_mm, p=0.0, ro=0.0, i_riego=0.0, cr=0.0, ks_sal=1.0):
    """Ec. 4.6 y 4.8 [FAO 8.7, 8.15], con 0 <= Dr <= TAW.
    Lluvia y riego ocurren temprano en el día: Ks se evalúa tras el aporte.
    Devuelve (Dr_i, ETc_act_i, Ks_i, DP_i)."""
    entrada = (p - ro) + i_riego + cr
    ks = ks_agua(max(dr_prev - entrada, 0.0), taw_mm, raw_mm) * ks_sal
    eta = ks * etc
    dr = dr_prev - entrada + eta
    return min(max(dr, 0.0), taw_mm), eta, ks, max(-dr, 0.0)

# Salinidad; b en %/(dS/m)
def rel_rend_sal(ece, thr, b):
    """Ec. 4.10 [FAO 8.19]: Ya/Ym."""
    return 1.0 if ece <= thr else 1 - (ece - thr) * b / 100

def ks_sal(ece, thr, b, ky):
    """Ec. 4.11 [FAO 8.20]."""
    return 1.0 if ece <= thr else 1 - b / (ky * 100) * (ece - thr)

def theta_wp_sal(theta_fc, theta_wp, ece, thr, b):
    """Ec. 4.12 [FAO 8.21]."""
    return theta_wp + b / 100 * max(ece - thr, 0) / 10 * (theta_fc - theta_wp)

def p_sal(p, ece, thr, b):
    """Ec. 4.13 [FAO 8.23 con b/100; ver errata]."""
    return p - b / 100 * max(ece - thr, 0) * p

def ks_sal_agua(dr, taw_s, raw_s, ece, thr, b, ky):
    """Ec. 4.14 [FAO 8.25]; para Dr <= RAWsalt rige la Ec. 4.11."""
    f = ks_sal(ece, thr, b, ky)
    return f if dr <= raw_s else max((taw_s - dr) / (taw_s - raw_s), 0.0) * f

def ece_desde_lf(ec_iw, lf):
    """Ec. 4.15 [FAO 8.26]."""
    return (1 + lf) / lf * ec_iw / 5

# --- FAO Irrigation Manual, Mód. 9 -------------------------------------------
def ea_localizado(c_s, eu):
    """Ec. 4.16 [M9 Ec. 4]."""
    return c_s * eu

def lrt(ec_w, max_ece):
    """Ec. 4.17 [M9 Ec. 6]."""
    return ec_w / (2 * max_ece)

def lamina_bruta(i_n, ea, ec_w=0.0, max_ece=1.0):
    """Ec. 4.18 [M9 Ec. 3 y 7], mm."""
    return i_n / ea * (1 + lrt(ec_w, max_ece))

def tiempo_riego(i_g, sp, sr, np_, q):
    """Ec. 4.20 [M9 Ec. 12], h; i_g en mm, sp y sr en m, q en L/h."""
    return i_g * sp * sr / (np_ * q)

def pw(np_, se, w, sp, sr):
    """Ec. 4.19 [M9 Ec. 10], %."""
    return 100 * np_ * se * w / (sp * sr)

def eu_diseno(cv, np_, qm, qa):
    """Ec. 4.21 [M9 Ec. 18], %."""
    return 100 * (1 - 1.27 * cv / math.sqrt(np_)) * qm / qa

if __name__ == "__main__":
    # Ejemplo 8.1 (FAO-56): TAW y RAW de cebolla, tomate y maíz en tres suelos
    suelos = ((0.15, 0.06), (0.32, 0.15), (0.35, 0.23))
    for cult, zr, p in (("cebolla", 0.4, 0.30), ("tomate", 0.8, 0.40), ("maíz", 1.0, 0.50)):
        print(cult, [(round(taw(f, w, zr)), round(p * taw(f, w, zr))) for f, w in suelos])
    # Ejemplo 8.2: tomate, TAW 160, RAW 64, Dr0 55 mm, ETc 5,5 mm/día durante 10 días
    dr, T = 55.0, taw(0.32, 0.12, 0.8)
    for dia in range(1, 11):
        dr, eta, ks, dp = paso_dr(dr, 5.5, T, 0.40 * T)
        print(dia, round(ks, 2), round(eta, 1), round(dr, 1))
    # Ejemplo 8.4: frijol, ECe 1,5 dS/m, umbral 1,0, b 19, Ky 1,15, TAW 110, p 0,4
    ece, thr, b, ky = 1.5, 1.0, 19, 1.15
    ts = taw(0.22, theta_wp_sal(0.22, 0.11, ece, thr, b), 1.0)
    rs = p_sal(0.40, ece, thr, b) * ts
    print(round(ts, 1), round(rs, 1),
          [round(ks_sal_agua(d, ts, rs, ece, thr, b, ky), 2) for d in (0, 40, 44, 50, 60, 80, 100, 110)])
    # Mód. 9, Ejemplos 2, 4 y 7: cítricos, ETc 7,1 mm/día, Kr 0,85, Ea 0,86, ECw 2, maxECe 8
    i_n = 7.1 * 0.85
    print(round(i_n / 0.86, 2), round(0.13 * i_n / 0.86, 2), round(i_n / 0.86 + 0.13 * i_n / 0.86, 2))
    print([round(285 / (6 * q), 2) for q in (8, 6, 4)])
```

**Resultados de la validación:**

| Ejemplo | Fuente | Este código | Estado |
|---|---|---|---|
| FAO 8.1, TAW/RAW de cebolla, tomate y maíz en tres suelos | 36/11, 68/20, 48/14; 72/29, 136/54, 96/38; 90/45, 170/85, 120/60 | Idéntico | ✔ |
| FAO 8.2, $K_s$ en los días 1 a 10 | 1,00, 1,00, 0,98, 0,92, 0,87, 0,82, 0,77, 0,73, 0,69, 0,65 | Idéntico | ✔ |
| FAO 8.2, $D_r$ al final del día 10 | 100,8 mm | 101,4 mm | ✘ Errata de la fuente (4.3.4) |
| FAO 8.4, $TAW_{\text{salt}}$ / $RAW_{\text{salt}}$ | 109 / 39,4 mm | 109,0 / 39,4 mm | ✔ (con $b$/100 en la Ec. 8.23) |
| FAO 8.4, $K_s$ con sal para $D_r$ = 0…110 mm | 0,92, 0,92, 0,91, 0,86, 0,78, 0,65, 0,51, 0,38, 0,25, 0,12, 0,00 | Idéntico | ✔ |
| Mód. 9, Ej. 2 y 4: $I_g$ sin y con LR | 7,02 y 7,93 mm/día (LR = 0,91) | 7,02 y 7,93 mm/día (LR = 0,91) | ✔ |
| Mód. 9, Ej. 5: emisores por planta | 4,5 y 5,4 | 4,5 y 5,4 | ✔ (numeradores intercambiados, 4.3.4) |
| Mód. 9, Ej. 6: frecuencia de riego | 2,39 días | 2,39 días | ✔ |
| Mód. 9, Ej. 7: $T_a$ con 8, 6 y 4 L/h | 5,94 / 7,92 / 11,88 h | 5,94 / 7,92 / 11,88 h | ✔ |

### 4.3.4 Erratas y convenciones de las fuentes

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

---

## 4.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Usar $p$ de la Tabla 8.1 sin ajuste con $ET_c$ alta | La tabla vale para $ET_c$ ≈ 5 mm/día | RAW sobrestimada y estrés no previsto | Ajustar con la Ec. (4.4) y considerar la textura |
| Usar $p$ tabulado (pensado para riego por superficie) en goteo de alta frecuencia | La fuente indica que $p$ es menor con riegos frecuentes | Intervalos demasiado largos | Reducir $p$ o adoptar MAD (por ejemplo, 20 % en el Ej. 6 del Mód. 9) |
| TAW de campo completo en goteo | Solo se moja la fracción $P_w$ | Reserva sobrestimada y riegos tardíos | Usar $TAW_w = TAW\,P_w/100$ (sección 4.3.2) |
| Lámina neta mayor que $D_r$ | Percolación profunda (Ec. 4.8) | Lavado de nitratos y pérdida de agua | $I_n \le D_r$, salvo lixiviación planificada |
| No contar la lluvia o contar lluvias menores que 0,2 $ET_o$ | Balance sesgado | Riegos innecesarios o $D_r$ subestimado | Restar $P - RO$; ignorar las lluvias < 0,2 $ET_o$ |
| Arrancar el balance con $D_r$ = 0 sin riego previo | Agotamiento inicial desconocido | Error que se arrastra todo el ciclo | Medir $\theta$ y aplicar la Ec. (4.7) (capítulos 5 y 14) |
| Ignorar la salinidad del agua | $K_s$ salino < 1 aunque $D_r$ < RAW | Pérdida de rendimiento sin señal hídrica | Calcular $EC_e$ (Ec. 4.15 o medida) y aplicar las Ec. (4.11) a (4.14) |
| Aplicar la Ec. 8.23 tal como está impresa | Falta /100 | $p_{\text{salt}}$ negativo | Usar la Ec. (4.13) |
| Aplicar el $K_r$ del Mód. 9 sobre un $K_c$ de FAO-56 Rev. 1 | Doble reducción por mojado parcial | $ET_c$ subestimada | No aplicar $K_r$ (sección 4.2.7) |
| Confundir el $K_s$ del Mód. 9 con el $K_s$ de FAO-56 | Mismo símbolo, conceptos distintos | Errores de eficiencia o de estrés | Usar $C_s$ para el del Mód. 9 |
| EU de diseño supuesta (90 %) sin datos del emisor | $C_v$ y $q_m/q_a$ reales peores | Zonas subregadas | Pedir $C_v$ al fabricante; verificar con la Ec. (4.21) y con la prueba de campo (capítulo 13) |
| $T_a$ total mayor que 22 h/día en punta | Sistema infradimensionado | Déficit acumulado en verano | Más subunidades, emisor de mayor caudal o más horas de bombeo |
| Usar la Ec. (4.9) o (4.14) para un día concreto | Las funciones son estacionales | Predicciones diarias falsas | Usarlas para promedios de semanas o del ciclo |

---

## 4.5 Caso de estudio: programación del riego del tomate de mesa por goteo

### Planteamiento

Se continúa el tomate de la sección 3.5 durante 30 días de media estación.

**Advertencia:** los datos de suelo, clima, lluvia, agua y equipo son hipotéticos. Los coeficientes provienen de FAO-56 Rev. 1 y del Mód. 9.

| Dato | Valor | Origen |
|---|---|---|
| $ET_o$ | 4,3 mm/día (constante) | Hipotético, como en la sección 3.5 |
| $K_{c,\text{mid}}$ ajustado | 1,038 | Sección 3.5, paso 2 |
| Suelo franco | $\theta_{FC}$ = 0,25 y $\theta_{WP}$ = 0,12 m³/m³ | Dentro de la Tabla 7.5 |
| $Z_r$ | 0,60 m | Límite inferior de la Tabla 6.1 (0,60–1,20 m), adoptado para goteo |
| $p_{\text{Tab}}$ (tomate) | 0,40 | Tabla 8.1 |
| Lluvia | 12 mm el día 10, sin escorrentía | Hipotético |
| Marco y emisores | $S_p$ = 0,40 m, $S_r$ = 1,50 m, un emisor de 4 L/h por planta ($S_{\text{em}}$ = 0,40 m) | Hipotético |
| Franja mojada | $W$ = 0,9 m (suelo medio, homogéneo, 0,75 m) | Tabla 4 del Mód. 9 |
| Agua de riego | $EC_w$ = 1,0 dS/m | Hipotético |
| $\max EC_e$ (tomate) | 12,5 dS/m | Tabla 2 del Mód. 9 |
| $C_s$ (franco) y EU de diseño | 1,00 y 90 % | Mód. 9, p. 4 |

### Paso 1 — TAW, $p$ y RAW

- $ET_c$ = 1,038 × 4,3 = **4,465 mm/día**.
- TAW = 1000 × (0,25 − 0,12) × 0,60 = **78,0 mm**.
- $p$ = 0,40 + 0,04 × (5 − 4,465) = **0,421**.
- RAW = 0,421 × 78,0 = **32,9 mm**.

### Paso 2 — Área mojada y reserva efectiva del goteo

- $P_w$ = 100 × 1 × 0,40 × 0,9 / (0,40 × 1,50) = **60 %**, dentro del rango de 50–60 % que el Mód. 9 propone para zonas de baja pluviometría.
- $TAW_w$ = 78,0 × 0,60 = **46,8 mm**.
- $RAW_w$ = 0,421 × 46,8 = **19,7 mm**.
- Con el criterio de agotamiento del 20 % del Mód. 9: 0,20 × 46,8 = 9,4 mm.

### Paso 3 — Sin riego: aparición del estrés

Partiendo de capacidad de campo y sin aportes (balance de campo completo):

| Día | $D_r$ inicial (mm) | $K_s$ | $ET_{c,\text{act}}$ (mm/día) | $D_r$ final (mm) |
|---|---|---|---|---|
| 8 | 31,3 | 1,000 | 4,46 | 35,7 |
| 9 | 35,7 | 0,937 | 4,18 | 39,9 |
| 10 | 39,9 | 0,844 | 3,77 | 43,7 |
| 15 | 55,4 | 0,501 | 2,24 | 57,6 |
| 20 | 64,6 | 0,298 | 1,33 | 65,9 |
| 30 | 73,3 | 0,105 | 0,47 | 73,7 |

- El estrés empieza el día 9, cuando $D_r$ supera RAW = 32,9 mm.
- En 30 días, $ET_{c,\text{act}}$ suma 73,7 mm, frente a 133,9 mm sin estrés: un déficit relativo del 45 %.
- Con $K_y$ = 1,05–1,35 (Tabla 8.7), la Ec. (4.9) indicaría una pérdida de rendimiento del 47–61 % si ese déficit se mantuviera todo el ciclo.

### Paso 4 — Tres estrategias de riego (30 días, lluvia de 12 mm el día 10)

| Estrategia | Umbral | Riegos | Riego neto total | $DP$ | $D_r$ al día 30 | $ET_{c,\text{act}}$ |
|---|---|---|---|---|---|---|
| A. RAW de campo completo | 32,9 mm | Días 8, 18 y 25 (31,3 + 32,6 + 31,3 mm) | 95,2 mm | 0,0 mm | 26,8 mm | 133,9 mm |
| C. RAW del volumen mojado | 19,7 mm | 6 riegos de 17,9 mm (días 5, 9, 15, 19, 23 y 27) | 107,2 mm | 3,1 mm | 17,9 mm | 133,9 mm |
| B. Reposición diaria | $D_r$ del día anterior | 29 riegos de 4,46 mm (sin riego el día 10) | 120,5 mm | 3,1 mm | 4,5 mm | 133,9 mm |

Las tres estrategias evitan el estrés ($K_s$ = 1). La diferencia de riego total no es ahorro de agua: es agua que queda por reponer en el suelo ($D_r$ final).

- **Comprobación del balance de la estrategia A:** 95,2 + 12,0 − 0 + 26,8 = 134,0 ≈ 133,9 mm (redondeo).
- **Percolación en B y C:** los 12 mm de lluvia caen sobre un perfil casi lleno y percolan 3,1 mm.
- **Estrategia recomendada para goteo: C**, con $T_a$ de unas 3 h. A cambio de un riego algo más frecuente, respeta la reserva del volumen mojado. La estrategia A supone que todo el suelo almacena agua, algo que el goteo no garantiza.

### Paso 5 — Lámina bruta y tiempo de riego

1. **Eficiencia de aplicación:** $E_a$ = 1,00 × 90/100 = **0,90**.
2. **Relación de lixiviación:** $LR_t$ = 1,0 / (2 × 12,5) = **0,040**.
3. **Láminas brutas y tiempos** (Ec. 4.18 y 4.20):

| Estrategia | $I_n$ (mm) | $I_g$ (mm) | Volumen por planta (L) | $T_a$ con 4 L/h |
|---|---|---|---|---|
| A (un evento) | 31,3 | 36,1 | 21,7 | 5,42 h |
| C (un evento) | 17,9 | 20,6 | 12,4 | 3,10 h |
| B (diario) | 4,465 | 5,159 | 3,10 | 0,774 h = 46 min |

Para la estrategia B: $I_g$ = 4,465/0,90 × 1,040 = 5,159 mm; volumen = 5,159 × 0,40 × 1,50 = 3,10 L; $T_a$ = 3,10/4 = 0,774 h.

4. **Restricción horaria.** Con la estrategia C y 3,10 h por subunidad, en un día cabrían hasta 7 subunidades (7 × 3,10 = 21,7 h < 22 h). Con la B, hasta 28 subunidades de 46 min.

### Paso 6 — Uniformidad de diseño

- Con emisores de $C_v$ = 0,05 (límite entre excelente y promedio), $N_p$ = 1 y $q_m/q_a$ = 0,95: EU = 100 × (1 − 0,0635) × 0,95 = **89,0 %**. Queda por debajo del 90 % supuesto.
- Para alcanzar EU = 90 % hay que limitar la variación de caudal en la subunidad a $q_m/q_a$ ≥ 90/93,65 = **0,961**.
- Si no se logra, hay que recalcular $E_a$ = 0,89 y las láminas brutas aumentan un 1,1 %.

### Paso 7 — Efecto de la salinidad

Se supone una $EC_e$ medida (hipotética) de 1,8 dS/m. Con los extremos del rango de la Tabla 8.8 para el tomate y $K_y$ = 1,05:

| Hipótesis | $Y_a/Y_m$ (4.10) | $K_s$ sin estrés hídrico (4.11) |
|---|---|---|
| $EC_{e,\text{thr}}$ = 2,5; $b$ = 9,0 | 1,000 | 1,000 |
| $EC_{e,\text{thr}}$ = 0,9; $b$ = 9,9 | 0,911 | 0,915 |

En la hipótesis desfavorable (umbral 0,9 dS/m; $b$ = 9,9):

- $\theta_{WP,\text{salt}}$ = 0,12 + 0,099 × 0,09 × 0,13 = 0,1212 m³/m³;
- $TAW_{\text{salt}}$ = 77,3 mm;
- $p_{\text{salt}}$ = 0,384;
- $RAW_{\text{salt}}$ = **29,7 mm**, frente a 32,9 mm sin sal;
- con $D_r$ = 35 mm, $K_s$ = 0,813 con sal y 0,953 sin sal;
- límite de validez: $EC_e$ < 0,9 + 50/9,9 = 5,95 dS/m. Se cumple.

**Conclusión:** con agua de 1,0 dS/m, la incertidumbre del umbral del tomate (0,9 o 2,5 dS/m) pesa más que el propio cálculo. Medir $EC_e$ y elegir un valor local del umbral es más útil que refinar la ecuación.

```python
"""Caso 4.5 (datos hipotéticos). Requiere el módulo de la sección 4.3.3."""
eto = 4.3
etc = 1.0383 * eto                       # Kc mid ajustado, sección 3.5
T = taw(0.25, 0.12, 0.60); p = p_ajustado(0.40, etc); R = p * T
pw_pct = pw(1, 0.40, 0.9, 0.40, 1.50); Tw, Rw = T * pw_pct / 100, p * T * pw_pct / 100
ea, ecw, maxece = ea_localizado(1.00, 0.90), 1.0, 12.5
print(f"TAW {T:.1f}  p {p:.3f}  RAW {R:.1f}  Pw {pw_pct:.0f} %  RAWw {Rw:.1f} mm")

def simular(taw_mm, raw_mm, estrategia, lluvia={10: 12.0}, dias=30):
    dr, riego, dp_tot, eta_tot, eventos = 0.0, 0.0, 0.0, 0.0, []
    for d in range(1, dias + 1):
        P = lluvia.get(d, 0.0)
        P = P if P >= 0.2 * eto else 0.0                     # lluvia < 0,2 ETo: se ignora
        I = 0.0
        if estrategia == "umbral" and dr - P + etc > raw_mm:  # regar antes de superar RAW
            I = max(dr - P, 0.0)
            ig = lamina_bruta(I, ea, ecw, maxece)
            eventos.append((d, round(I, 1), round(ig, 1), round(tiempo_riego(ig, 0.40, 1.50, 1, 4.0), 2)))
        elif estrategia == "diario":
            I = max(dr - P, 0.0)
        dr, eta, ks, dp = paso_dr(dr, etc, taw_mm, raw_mm, p=P, i_riego=I)
        riego += I; dp_tot += dp; eta_tot += eta
    return round(riego, 1), round(dp_tot, 1), round(dr, 1), round(eta_tot, 1), eventos

for nombre, args in (("A", (T, R, "umbral")), ("C", (Tw, Rw, "umbral")), ("B", (T, R, "diario"))):
    print(nombre, simular(*args))
ig = lamina_bruta(etc, ea, ecw, maxece)
print(f"Diario: Ig {ig:.3f} mm, Ta {tiempo_riego(ig, 0.40, 1.50, 1, 4.0) * 60:.0f} min")
print(f"EU con Cv 0,05 y qm/qa 0,95: {eu_diseno(0.05, 1, 0.95, 1.0):.1f} %")
ws = theta_wp_sal(0.25, 0.12, 1.8, 0.9, 9.9); ts = taw(0.25, ws, 0.60); rs = p_sal(p, 1.8, 0.9, 9.9) * ts
print(f"RAWsalt {rs:.1f} mm; Ks(Dr=35) con sal {ks_sal_agua(35, ts, rs, 1.8, 0.9, 9.9, 1.05):.3f}")
```

---

## 4.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué FAO-56 recomienda aplicar $K_s$ sobre $K_{cb}$ (forma dual) y no sobre $K_c$, especialmente con salinidad?

*Criterio de verificación:* $K_s$ representa la reducción de la transpiración; la evaporación del suelo no depende del estrés radicular. Con sales, la fuente recomienda aplicar $K_s$ solo con el enfoque dual (pp. 255 y 285).

**A2.** Un diseñador aplica el $K_r$ de la Tabla 1 del Mód. 9 (cobertura del 50 %) sobre el $K_c$ de FAO-56 Rev. 1 de un pimiento regado por goteo. ¿Qué error comete?

*Criterio de verificación:* cuenta dos veces la reducción por mojado parcial. Los $K_c$ de hortalizas de FAO-56 Rev. 1 ya suponen mojado de goteo; en el enfoque dual, $f_{ew}$ ya limita $K_e$.

**A3.** En una ficha técnica aparecen "$K_s$ = 0,95" y "$P$ = 20 %" en el contexto del Mód. 9. ¿Qué significan y cómo se escriben en este libro?

*Criterio de verificación:*
- $K_s$ es la razón entre el agua almacenada y el agua aplicada del Mód. 9 (limo = 0,95). Aquí se escribe $C_s$.
- $P$ es el agotamiento permitido de gestión. Aquí se escribe MAD; no es el $p$ de FAO-56.

**A4.** En goteo, ¿por qué la estrategia "regar cuando $D_r$ = RAW de campo completo" puede provocar estrés aunque el balance diga $K_s$ = 1?

*Criterio de verificación:* el goteo solo moja la fracción $P_w$. La reserva real es $TAW_w = TAW\,P_w/100$ y el estrés aparece antes de lo que indica el balance de campo completo.

### B. Problemas de cálculo

**B1.** Reproduzca el Ejemplo 8.1: TAW y RAW de cebolla ($Z_r$ = 0,4 m; $p$ = 0,30), tomate (0,8 m; 0,40) y maíz (1,0 m; 0,50) en arena franca (0,15/0,06), limo (0,32/0,15) y arcilla limosa (0,35/0,23).

*Criterio de verificación:* tomate 72/29, 136/54 y 96/38 mm; maíz 90/45, 170/85 y 120/60 mm.

**B2.** Reproduzca el Ejemplo 8.2: tomate con TAW = 160 mm, RAW = 64 mm, $D_r$ inicial de 55 mm y $ET_c$ = 5,5 mm/día durante 10 días sin aportes.

*Criterio de verificación:*
- $K_s$ = 1,00, 1,00, 0,98, 0,92, 0,87, 0,82, 0,77, 0,73, 0,69, 0,65;
- $D_r$ final = 101,4 mm. Debe identificarse la errata del 100,8 impreso.

**B3.** Reproduzca el Ejemplo 8.4: frijol en franco limoso ($\theta_{FC}$ = 0,22; $\theta_{WP}$ = 0,11; $Z_r$ = 1,0 m; $p$ = 0,40), con $EC_e$ = 1,5 dS/m, umbral 1,0 dS/m, $b$ = 19 %/(dS/m) y $K_y$ = 1,15.

*Criterio de verificación:*
- $TAW_{\text{salt}}$ = 109 mm y $RAW_{\text{salt}}$ = 39,4 mm, usando $b$/100 en la Ec. 8.23;
- $K_s$ con sal: 0,92 ($D_r$ = 0), 0,86 (44 mm), 0,65 (60 mm) y 0,12 (100 mm).

**B4.** Reproduzca los Ejemplos 2, 4 y 7 del Mód. 9: cítricos con $ET_c$ = 7,1 mm/día, $K_r$ = 0,85, suelo limoso ($C_s$ = 0,95), EU = 90 %, $EC_w$ = 2 dS/m, $\max EC_e$ = 8 dS/m, marco de 6 × 6 m y 6 emisores por árbol.

*Criterio de verificación:*
- $E_a$ = 0,86;
- $I_g$ = 7,02 mm/día sin LR y 7,93 mm/día con LR ($LR_t$ = 0,13; LR = 0,91 mm/día);
- 285 L por árbol y día;
- $T_a$ = 5,94, 7,92 y 11,88 h con emisores de 8, 6 y 4 L/h.

**B5.** Para el tomate de la sección 4.5 con la estrategia C, suponga que el agua de riego sube a $EC_w$ = 2,5 dS/m. Calcule el nuevo $LR_t$, la $I_g$ de un evento y $T_a$ con 4 L/h.

*Criterio de verificación:*
- $LR_t$ = 2,5/25 = 0,100;
- $I_g$ = 17,9/0,90 × 1,100 = 21,9 mm (17,93 sin redondear da 21,91 mm);
- volumen = 21,9 × 0,60 = 13,1 L; $T_a$ = 13,1/4 = 3,29 h.

---

## 4.7 Resumen de estado

1. $ET_{c,\text{act}} = (K_s K_{cb} + K_e)\,ET_o$, con TAW = $1000(\theta_{FC}-\theta_{WP})Z_r$, RAW = $p\,$TAW ($p$ ajustado con $ET_c$) y $K_s$ lineal entre RAW y TAW (FAO-56 Ec. 8.3 a 8.6).
2. El balance diario de $D_r$ (Ec. 8.7, con los límites 0 ≤ $D_r$ ≤ TAW y la percolación de la Ec. 8.15) fija la fecha de riego ($D_r \le$ RAW) y la lámina neta ($I_n \le D_r$). En goteo se recomienda la reserva del volumen mojado, $TAW\,P_w/100$.
3. La salinidad se integra con las Ec. 8.19 a 8.26. La Ec. 8.23 requiere $b$/100, lo que confirma el Ejemplo 8.4. Para el tomate, el umbral tabulado (0,9–2,5 dS/m) es la mayor fuente de incertidumbre.
4. Lámina bruta y tiempo según el Mód. 9 de FAO: $E_a = C_s\,EU/100$, $I_g = (I_n/E_a)(1 + LR_t)$ y $T_a = I_g S_p S_r/(N_p q)$, con EU de diseño verificada con $C_v$ (Ec. 18). Se documentaron siete erratas o convenciones distintas entre las dos fuentes.
5. El capítulo 5 abre el Módulo 2: medir $\theta$ en suelo y sustrato (gravimetría, $\theta = U\,D_s/\rho_w$, densidad aparente). Esas medidas sustituyen los valores tabulados de $\theta_{FC}$, $\theta_{WP}$ y el agotamiento inicial que aquí se supusieron.
