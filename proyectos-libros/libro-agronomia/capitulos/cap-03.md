# Capítulo 3 — $ET_c$ con coeficiente de cultivo simple, dual y el límite superior $K_{c,\max}$

**Módulo 1 — Demanda hídrica y balance de agua según FAO-56 (edición revisada 2025)**

**Prerrequisitos:** capítulo 2 ($ET_o$ diaria y variables $u_2$ y $HR_{\min}$).

**Fuentes:**

- **FAO-56 Rev. 1:** Santos Pereira, L., Allen, R. G., Paredes, P., López-Urrea, R., Raes, D., Smith, M., Kilic, A. y Salman, M. (2025). *Crop evapotranspiration — Guidelines for computing crop water requirements*. Segunda edición, revisada 2025. FAO Irrigation and Drainage Paper No. 56 Rev. 1. https://doi.org/10.4060/cd6621en. Archivo `fuentes/FAO56_2025_Rev1.pdf`: cap. 5 (pp. 137–161), cap. 6 (pp. 163–213) y cap. 7 (pp. 215–253). Las referencias entre corchetes, por ejemplo [FAO 7.4], remiten a sus ecuaciones.
- **FAO PPP 217:** Gallardo, M., Thompson, R. B. y Fernández, M. D. (2013), cap. 6, Tabla 4, p. 115. Archivo `fuentes/FAO_PPP217_Greenhouse_GAP_2013.pdf`.

**Método de verificación:**

- Las ecuaciones que salieron corruptas al extraer el texto (6.2, 6.7, 6.15, 6.16, 6.19, 7.4, Recuadro 6.1 y Tablas 6.1, 6.11, 7.1 y 7.5) se leyeron directamente en las páginas del PDF.
- El módulo Python de la sección 3.3 reproduce los Ejemplos 6.6, 6.7, 7.3 y 7.4 de la fuente.
- El Ejemplo 6.5 no se reproduce: tiene un error aritmético documentado en la sección 3.3.3.

---

## 3.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Construir** la curva de $K_c$ de un cultivo anual con sus cuatro etapas. Esto incluye convertir longitudes térmicas (grados-día) en días y calcular $K_c$ para cualquier día con la Ec. 6.20. Se verifica reproduciendo el Ejemplo 6.7 (problema B1).
2. **Ajustar** $K_{c,\text{mid}}$ y $K_{c,\text{end}}$ (y $K_{cb}$) al clima local con la Ec. 6.16/6.19/7.2, respetando sus rangos de validez. Se verifica reproduciendo el Ejemplo 6.6: 1,07 y 1,30 (problema B2).
3. **Estimar** $K_{c,\text{ini}}$ según la frecuencia y la lámina de mojado, y corregirlo por mojado parcial (Ec. 6.2 a 6.15). Se verifica con el problema B3.
4. **Separar** $K_c$ en $K_{cb} + K_e$. Calcular $K_{c,\max}$ (Ec. 7.4), $f_c$, $f_{ew}$, $K_r$ y $K_e$ con un balance diario de la capa evaporante. Se verifica reproduciendo los Ejemplos 7.3 y 7.4 (problema B4).
5. **Elegir** entre el enfoque simple y el dual según el propósito, el paso de tiempo y el método de riego, y **reconocer** cuándo los $K_c$ tabulados no son transferibles (invernadero, acolchado, estrés). Se verifica con las preguntas A1 a A4.

### Alcance

- **Incluye:**
  - el enfoque $K_c\,ET_o$;
  - las tablas de $K_c$ y $K_{cb}$ y sus condiciones estándar;
  - las etapas por grados-día;
  - los ajustes climáticos;
  - $K_{c,\text{ini}}$;
  - el enfoque dual con $K_{c,\max}$;
  - los coeficientes de invernadero de FAO PPP 217.
- **No incluye:**
  - el coeficiente de estrés $K_s$ y el balance de la zona radicular (capítulo 4);
  - los ajustes por acolchado, cultivo intercalado o vegetación aislada (FAO-56 Rev. 1, cap. 10);
  - el procedimiento de "capa delgada" (*skin layer*) del cap. 7 de la fuente, que es un refinamiento para láminas muy pequeñas. Se menciona, pero no se desarrolla.

---

## 3.2 Fundamento físico y matemático

### 3.2.1 El enfoque del coeficiente de cultivo

La evapotranspiración del cultivo en condiciones estándar se calcula como [FAO 5.1 y 6.1]:

$$
ET_c = K_c\,ET_o
\tag{3.1}
$$

donde $ET_c$ y $ET_o$ están en mm/día y $K_c$ es adimensional.

Como $ET_o$ ya incorpora casi todo el efecto del clima, $K_c$ varía sobre todo con el cultivo y solo de forma limitada con el clima. Por eso los valores estándar son transferibles entre lugares. FAO-56 Rev. 1 (cap. 5, pp. 138–139) atribuye las diferencias entre un cultivo y el pasto de referencia a cuatro características:

| Característica | Término de Penman-Monteith que modifica | Efecto típico |
|---|---|---|
| Altura del cultivo | Resistencia aerodinámica $r_a$ | Cultivos altos y rugosos transfieren más vapor, sobre todo con aire seco y viento |
| Albedo del conjunto suelo-cultivo | Radiación neta $R_n$ | Depende de la cobertura y de la humedad de la superficie |
| Resistencia del dosel | Resistencia superficial $r_s$ | Área foliar, edad de las hojas y control estomático |
| Evaporación del suelo expuesto | $r_s$ del conjunto | Domina con poca cobertura y suelo húmedo |

La influencia del clima en $K_c$ aparece a través del término aerodinámico. En un clima árido y ventoso, el DPV grande amplifica la mayor rugosidad de un cultivo alto. FAO-56 Rev. 1 (cap. 5, p. 141) indica que el $K_c$ de cultivos de 2–3 m de altura puede ser hasta un 30 % mayor en clima árido y ventoso que en clima húmedo y calmo.

### 3.2.2 Enfoque simple frente a enfoque dual

| Criterio (FAO-56 Rev. 1, Tabla 5.2) | Coeficiente simple $K_c$ | Coeficiente dual $K_{cb} + K_e$ |
|---|---|---|
| Propósito | Planificación y diseño del riego; manejo del riego; calendarios básicos; programación en tiempo real con aplicaciones poco frecuentes (riego por superficie o por aspersión) | Investigación; programación en tiempo real; **riego de alta frecuencia (microrriego y aspersión automatizada)**; riego suplementario; balances hídricos detallados |
| Paso de tiempo | Diario, decenal o mensual | Diario |
| Método de solución | Gráfico, calculadora o computadora | Computadora |

El $K_c$ simple promedia en el tiempo el efecto del mojado del suelo. El dual separa la transpiración ($K_{cb}\,ET_o$) de la evaporación del suelo ($K_e\,ET_o$) [FAO 5.2 y 7.1]:

$$
K_c = K_{cb} + K_e, \qquad ET_c = (K_{cb} + K_e)\,ET_o
\tag{3.2}
$$

donde:

- $K_{cb}$ es el coeficiente basal: la razón $ET_c/ET_o$ con la superficie del suelo seca y la transpiración a tasa potencial; incluye una pequeña evaporación difusiva residual;
- $K_e$ es el coeficiente de evaporación del suelo.

### 3.2.3 Etapas de crecimiento

FAO-56 Rev. 1 (cap. 5, pp. 141–145) divide el ciclo de un cultivo anual en cuatro etapas:

| Etapa | Desde | Hasta | Comportamiento de $K_c$ |
|---|---|---|---|
| Inicial | Siembra (o rebrote en perennes) | Cerca de 10 % de cobertura del suelo | Constante, $K_{c,\text{ini}}$; dominado por la evaporación del suelo |
| Desarrollo | 10 % de cobertura | Cobertura efectiva completa ($f_c$ ≈ 0,7–0,8; a menudo coincide con el inicio de la floración) | Lineal de $K_{c,\text{ini}}$ a $K_{c,\text{mid}}$ |
| Media estación | Cobertura efectiva completa | Inicio de la madurez (amarillamiento, senescencia) | Constante y máximo, $K_{c,\text{mid}}$ |
| Final | Inicio de la madurez | Cosecha o senescencia completa | Lineal de $K_{c,\text{mid}}$ a $K_{c,\text{end}}$ |

Referencias útiles de la fuente para la etapa de desarrollo, con el suelo seco:

- $K_c$ ≈ 0,5 corresponde a cerca de 25–40 % de cobertura del suelo;
- $K_c$ ≈ 0,7 corresponde a cerca de 40–60 % de cobertura del suelo.

### 3.2.4 Duración de las etapas en grados-día

**Cambio respecto de la edición de 1998.** FAO-56 Rev. 1 sustituye las longitudes fijas en días por **longitudes térmicas en grados-día** (GDD). Así las etapas pueden extrapolarse entre años, lugares y escenarios de cambio climático (cap. 6, p. 203). Los grados-día del día se calculan con la temperatura media $\bar T = (T_{\max} + T_{\min})/2$ [FAO 6.23a–c]:

$$
GDD =
\begin{cases}
\bar T - T_{\text{base}} & \text{si } T_{\text{base}} < \bar T < T_{\text{upper}} \\
T_{\text{upper}} - T_{\text{base}} & \text{si } \bar T \ge T_{\text{upper}} \\
0 & \text{si } \bar T \le T_{\text{base}}
\end{cases}
\tag{3.3}
$$

donde:

- $GDD$ son los grados-día del día, en °C·día;
- $T_{\text{base}}$ es la temperatura umbral inferior del cultivo, en °C (Tabla 6.10 de la fuente);
- $T_{\text{upper}}$ es la temperatura umbral superior del cultivo, en °C (Tabla 6.10 de la fuente).

Cada etapa termina cuando los GDD acumulados desde la siembra alcanzan el valor tabulado (Tablas 6.11 y 6.12). Para el tomate, por ejemplo, las tablas dan:

| Tomate | $T_{\text{base}}$ / $T_{\text{upper}}$ | GDD inicial | GDD desarrollo | GDD media estación | GDD final | Total |
|---|---|---|---|---|---|---|
| Industria | 7 / 28 °C | 280 | 520 | 880 | 220 | 1900 |
| Mercado (mesa) | 7 / 28 °C | 325 | 660 | 880 | 200 | 2065 |

La fuente advierte que estos valores son aproximados y deben tomarse como punto de partida o como cotas para los valores locales.

### 3.2.5 Valores tabulados y condiciones estándar

Las Tablas 6.1 a 6.5 de FAO-56 Rev. 1 dan $K_{c,\text{ini}}$, $K_{c,\text{mid}}$ y $K_{c,\text{end}}$, además de la altura máxima $h$ y la profundidad radicular máxima $Z_r$. Las Tablas 7.1 a 7.3 dan $K_{cb}$ y la fracción máxima de cobertura $f_c$. Todos estos valores corresponden a condiciones bien definidas:

- **Clima subhúmedo estándar:** $HR_{\min}$ ≈ 45 % y $u_2$ ≈ 2 m/s.
- **Cultivo sin estrés, bien manejado y de alto rendimiento.**
- **Hortalizas, frutales y viñedos con mojado típico de riego por goteo** (láminas pequeñas y frecuentes). Los cultivos extensivos y los pastos se suponen regados por superficie o por aspersión.
- **Sin acolchado**, que se trata en el capítulo 10 de la fuente.

**Ejemplo de valores tabulados (tomate):**

| Tomate (FAO-56 Rev. 1) | $K_{c,\text{ini}}$ | $K_{c,\text{mid}}$ | $K_{c,\text{end}}$ | $K_{cb,\text{ini}}$ | $K_{cb,\text{mid}}$ | $K_{cb,\text{end}}$ | $h$ (m) | $Z_r$ (m) | $f_c$ máx. |
|---|---|---|---|---|---|---|---|---|---|
| Para procesamiento | 0,60 | 1,10 | 0,85 | 0,15 | 1,05 | 0,75 | 0,60 | 0,60–1,20 | 0,90 |
| Mercado fresco | 0,60 | 1,10 | 1,00 | 0,15 | 1,05 | 0,90 | 0,60 | 0,60–1,20 | 0,90 |
| Mercado fresco, con tutorado | 0,60 | 1,15 | 0,90 | 0,15 | 1,10 | 0,80 | 1,50 | 0,60–1,20 | 0,90 |

Fuentes: Tabla 6.1, p. 167, y Tabla 7.1, p. 218.

**Límites de los $K_{cb}$ locales.** FAO-56 Rev. 1 (cap. 7, p. 216) señala que un $K_{cb}$ obtenido localmente no debería desviarse más de 0,2 de los valores tabulados. Una desviación mayor indica que hay que revisar la técnica de medición, el equipo o el manejo.

**Límites de transferibilidad (Recuadro 5.1).** Los $K_c$ no son transferibles, entre otros casos, cuando:

- la $ET_o$ no se calculó con FAO-PM;
- hay acolchado, túneles, cultivo intercalado o **invernadero o casa de malla**;
- hay estrés por salinidad, fertilización o riego deficitario;
- la densidad de plantas o la fecha de siembra no son óptimas;
- el lisímetro estaba mal manejado o el balance de energía no se cerró;
- se usaron índices de vegetación sin calibrar.

### 3.2.6 $K_c$ de la etapa inicial

$K_{c,\text{ini}}$ puede variar entre 0,10 y 1,15. Depende de tres factores:

1. el **intervalo entre mojados**, $t_w$;
2. el **poder evaporante**, medido por $ET_o$;
3. la **lámina infiltrada** por evento.

#### Mojado parcial

Si el riego solo moja una fracción $f_w$ de la superficie, se hacen dos correcciones [FAO 6.3, 6.4 y 6.9]:

$$
K_{c,\text{ini}} = f_w\,K_{c,\text{ini}\,(f_w = 1)}, \qquad I_w = \frac{I}{f_w}
\tag{3.4}
$$

donde:

- $f_w$ es la fracción de superficie mojada (Tabla 7.6: goteo 0,3–0,4; microaspersión en frutales 0,5–0,8; aspersión 1,0);
- $I$ es la lámina promediada sobre todo el campo, en mm;
- $I_w$ es la lámina real sobre la parte mojada, en mm. Es la que decide qué figura o rama usar.

#### Ecuación general de la etapa inicial

La evaporación del suelo desnudo ocurre en dos etapas:

- **Etapa 1, limitada por la energía:** tasa potencial $E_{so} = 1{,}15\,ET_o$ [FAO 6.5]. El factor 1,15 refleja el albedo bajo del suelo húmedo y el calor almacenado.
- **Etapa 2, de tasa decreciente:** la evaporación es proporcional al agua que queda en la capa evaporante.

Integrando sobre un ciclo de secado se obtiene [FAO 6.7]:

$$
K_{c,\text{ini}} = \frac{TEW - (TEW - REW)\,\exp\!\left[\dfrac{-(t_w - t_1)\,E_{so}\left(1 + \dfrac{REW}{TEW - REW}\right)}{TEW}\right]}{t_w\,ET_o}, \qquad t_w > t_1
\tag{3.5}
$$

Si todo el ciclo ocurre dentro de la etapa 1 [FAO 6.8]:

$$
K_{c,\text{ini}} = \frac{E_{so}}{ET_o} = 1{,}15, \qquad t_w < t_1
\tag{3.6}
$$

En ambas ecuaciones:

- $TEW$ es el agua evaporable total de la capa superficial, en mm;
- $REW$ es el agua fácilmente evaporable (la que se evapora en la etapa 1), en mm;
- $t_1 = REW/E_{so}$ es la duración de la etapa 1, en días;
- $t_w$ es el intervalo medio entre mojados, en días;
- $K_{c,\text{ini}}$ se limita a ≤ 1,15.

#### Agua evaporable de la capa superficial

El agua evaporable total se calcula así:

$$
TEW = 1000\,(\theta_{FC} - 0{,}5\,\theta_{WP})\,Z_e
\tag{3.7}
$$

- La Ec. (3.7) vale para $ET_o \ge$ 5 mm/día [FAO 6.10].
- Para $ET_o$ < 5 mm/día, la etapa inicial usa la misma expresión multiplicada por $\sqrt{ET_o/5}$ [FAO 6.11]. Esta corrección no se usa en el enfoque dual.

En la Ec. (3.7):

- $\theta_{FC}$ y $\theta_{WP}$ son las humedades volumétricas a capacidad de campo y en el punto de marchitez, en m³/m³;
- $Z_e$ es el espesor de la capa que se seca por evaporación, de 0,10 a 0,15 m (0,15 m si se desconoce, en el cap. 6 de la fuente);
- el factor 0,5 refleja que la capa evaporante puede secarse hasta la mitad entre el secado en estufa y el punto de marchitez.

#### Intervalo y lámina media

El intervalo medio y la lámina media por evento son [FAO 6.12 y 6.13]:

$$
t_w = \frac{L_{\text{ini}}}{n_w + 0{,}5}, \qquad P_{\text{mean}} = \frac{\sum P_n + \sum I_w}{n_w}
\tag{3.8}
$$

donde:

- $L_{\text{ini}}$ es la duración de la etapa inicial, en días;
- $n_w$ es el número de eventos de mojado;
- dos mojados en días consecutivos cuentan como uno, y se ignoran los eventos menores que 0,2 $ET_o$;
- cada $P_n$ e $I_w$ se limita a ≤ $TEW$.

#### Corrección por lámina pequeña

Si la lámina por evento es menor que $TEW$, ambos parámetros se corrigen [FAO 6.14 y 6.15]:

$$
TEW_{\text{cor}} = \min\!\left(TEW,\; P_{\text{mean}} + \frac{W_{\text{ini}}}{n_w}\right), \qquad
REW_{\text{cor}} = REW\,\min\!\left(\frac{P_{\text{mean}} + W_{\text{ini}}/n_w}{TEW},\; 1\right)
\tag{3.9}
$$

donde $W_{\text{ini}}$ es el agua equivalente presente en la capa evaporante al sembrar, en mm, con un máximo igual a $TEW$.

#### Reproducción numérica de las Figuras 6.1 y 6.2 (Recuadro 6.1)

Para todos los casos, $E_{so} = 1{,}15\,ET_o$ y $t_1 = REW_{\text{cor}}/E_{so}$. Los parámetros de cada figura son:

| Figura | Condición | $TEW_{\text{cor}}$ (mm) | $REW_{\text{cor}}$ (mm) |
|---|---|---|---|
| 6.1 | Mojados ligeros, ≤ 10 mm, todas las texturas | 10 | $\min[\max(2{,}5;\ 6/ET_o^{0{,}5});\ 7]$ |
| 6.2a | Mojados ≥ 40 mm, textura gruesa | $\min(15;\ 7\,ET_o^{0{,}5})$ | $\min(6;\ TEW_{\text{cor}} - 0{,}01)$ |
| 6.2b | Mojados ≥ 40 mm, textura media o fina | $\min(28;\ 13\,ET_o^{0{,}5})$ | $\min(9;\ TEW_{\text{cor}} - 0{,}01)$ |

Para láminas intermedias (10–40 mm) se interpola linealmente [FAO 6.2]:

$$
K_{c,\text{ini}} = K_{c,\text{ini}}^{(6.1)} + \frac{I_{nf} - 10}{40 - 10}\left[K_{c,\text{ini}}^{(6.2)} - K_{c,\text{ini}}^{(6.1)}\right]
\tag{3.10}
$$

donde $I_{nf}$ es la lámina infiltrada media por evento, en mm (sobre la parte mojada).

**Erratas del Recuadro 6.1 (p. 187).**

1. El Recuadro dice "If $t_1 < t_w$ then $K_{c,\text{ini}}$ = 1,15". La condición está invertida respecto de la Ec. 6.8 (válida para $t_w < t_1$) y del Ejemplo 6.5 ("since $t_w > t_1$, use Eq. 6.7"). Este libro aplica la Ec. 6.8.
2. La expresión de $REW_{\text{cor}}$ para la Figura 6.1 aparece truncada: "min (max (2.5, 6/(ETo)^0.5),". El Ejemplo 6.5 muestra el límite superior completo: "min(max(2.5, 6/(5^0.5)), 7)".

### 3.2.7 Ajuste climático de $K_{c,\text{mid}}$, $K_{c,\text{end}}$ y $K_{cb}$

Si $HR_{\min}$ difiere de 45 % o $u_2$ difiere de 2 m/s, el valor tabulado se ajusta así [FAO 6.16, 6.19 y 7.2]:

$$
K = K_{(\text{Tab})} + \left[0{,}04\,(u_2 - 2) - 0{,}004\,(HR_{\min} - 45)\right]\left(\frac{h}{3}\right)^{0{,}3}
\tag{3.11}
$$

donde:

- $K$ es $K_{c,\text{mid}}$, $K_{c,\text{end}}$, $K_{cb,\text{mid}}$ o $K_{cb,\text{end}}$;
- $u_2$ es el viento medio a 2 m durante la etapa, en m/s, válido para 1 ≤ $u_2$ ≤ 6 m/s;
- $HR_{\min}$ es la humedad relativa mínima media de la etapa, en %, válida para 20 ≤ $HR_{\min}$ ≤ 80 %;
- $h$ es la altura media de la planta en la etapa, en m: 0,1 < $h$ < 10 m para $K_{c,\text{mid}}$ y 0,1 ≤ $h$ ≤ 15 m para $K_{c,\text{end}}$.

**Restricción para $K_{c,\text{end}}$.** Se ajusta solo si $K_{c,\text{end}(\text{Tab})}$ > 0,45, es decir, en cultivos cosechados "en verde". Si el cultivo se deja secar en el campo, no se ajusta.

**Valores aproximados de $u_2$ y $HR_{\min}$.** Si no hay datos medidos, las Tablas 6.8 y 6.9 de la fuente dan valores típicos.

**Lectura física de la Ec. (3.11).** $K_{c,\text{mid}}$ aumenta con el viento y con la sequedad del aire. El efecto se atenúa en cultivos bajos por el factor $(h/3)^{0{,}3}$. El Recuadro 6.2 lo ilustra con el trigo: $K_{c,\text{mid}}$ va de 1,00 (clima húmedo y calmo) a 1,25 (clima árido y ventoso), un rango del 20 %.

**Errata menor.** En la definición de $h$ de la Ec. 7.2 (p. 216), el rango de validez se copió por error del de $HR_{\min}$ ("for 20% ≤ RHmin ≤ 80%"). Este libro usa los rangos de $h$ de las Ec. 6.16 y 6.19.

### 3.2.8 Curva de $K_c$ y valor diario

**Construcción.** La curva se dibuja con segmentos rectos:

- horizontal en la etapa inicial ($K_{c,\text{ini}}$) y en la media estación ($K_{c,\text{mid}}$);
- diagonal en la etapa de desarrollo (de $K_{c,\text{ini}}$ a $K_{c,\text{mid}}$) y en la etapa final (de $K_{c,\text{mid}}$ a $K_{c,\text{end}}$).

**Valor del día $i$** [FAO 6.20]:

$$
K_{c,i} = K_{c,\text{prev}} + \frac{i - \sum L_{\text{prev}}}{L_{\text{stage}}}\left(K_{c,\text{next}} - K_{c,\text{prev}}\right)
\tag{3.12}
$$

donde:

- $i$ es el número de día dentro del ciclo;
- $L_{\text{stage}}$ es la duración de la etapa en curso, en días;
- $\sum L_{\text{prev}}$ es la suma de las duraciones de las etapas anteriores, en días;
- $K_{c,\text{prev}}$ y $K_{c,\text{next}}$ son los valores al principio y al final de la etapa.

La misma ecuación sirve para la curva de $K_{cb}$.

### 3.2.9 Enfoque dual: $K_{c,\max}$, $K_r$, $f_{ew}$ y $K_e$

**Límite superior $K_{c,\max}$.** Representa el máximo de evapotranspiración de cualquier superficie cultivada, impuesto por la energía disponible ($R_n - G - H$). Con $ET_o$ de pasto vale entre 1,05 y 1,30 aproximadamente [FAO 7.4]:

$$
K_{c,\max} = \max\left(\left\{1{,}2 + \left[0{,}04\,(u_2 - 2) - 0{,}004\,(HR_{\min} - 45)\right]\left(\frac{h}{3}\right)^{0{,}3}\right\},\; \left\{K_{cb} + 0{,}05\right\}\right)
\tag{3.13}
$$

donde $h$ es la altura media máxima en el período de cálculo, en m.

- El término $K_{cb}$ + 0,05 implica que mojar el suelo siempre aumenta $K_c$ al menos 0,05, incluso con cobertura completa.
- El coeficiente 1,2 corresponde a intervalos de mojado mayores que 3–4 días. **Con mojados diarios o cada dos días puede reducirse a cerca de 1,1**, porque el suelo tiene menos tiempo de acumular calor (FAO-56 Rev. 1, cap. 7, p. 231).

**Coeficiente de evaporación** [FAO 7.3]:

$$
K_e = \min\left[K_r\,(K_{c,\max} - K_{cb}),\; f_{ew}\,K_{c,\max}\right]
\tag{3.14}
$$

- Con estrés hídrico, $K_{cb}$ se sustituye por $K_s\,K_{cb}$ (capítulo 4).

**Coeficiente de reducción de la evaporación** [FAO 7.5 y 7.6]:

$$
K_r =
\begin{cases}
1 & \text{si } D_{e,i-1} \le REW \\[4pt]
\dfrac{TEW - D_{e,i-1}}{TEW - REW} & \text{si } D_{e,i-1} > REW
\end{cases}
\qquad TEW = 1000\,(\theta_{FC} - 0{,}5\,\theta_{WP})\,Z_e
\tag{3.15}
$$

donde:

- $D_{e,i-1}$ es el agotamiento acumulado de la capa evaporante al final del día anterior, en mm;
- $Z_e$ = 0,10–0,15 m;
- la Tabla 7.5 de la fuente da valores típicos por textura con $Z_e$ = 0,10 m; por ejemplo, franco: $\theta_{FC}$ 0,20–0,30, $\theta_{WP}$ 0,07–0,17, $REW$ 8–10 mm, $TEW$ 16–22 mm.

**Fracción de suelo expuesto y mojado** [FAO 7.7 y 7.8]:

$$
f_{ew} = \min(1 - f_c,\; f_w), \qquad
f_c = \left(\frac{K_{cb} - K_{c,\min}}{K_{c,\max} - K_{c,\min}}\right)^{1 + 0{,}5\,h}
\tag{3.16}
$$

donde:

- $f_c$ es la fracción de suelo cubierta por vegetación, con 0 ≤ $f_c$ ≤ 0,99;
- $K_{c,\min}$ ≈ 0,15–0,20 es el $K_c$ del suelo desnudo seco;
- la diferencia $K_{cb} - K_{c,\min}$ debe limitarse a ≥ 0,01 por estabilidad numérica;
- la Ec. 7.8 debe usarse con cautela y validarse con observaciones de campo.

**Corrección para riego por goteo.** En goteo, gran parte del suelo mojado está bajo el dosel y a la sombra. La fuente sugiere reducir el $f_w$ tabulado a entre la mitad y un tercio, o multiplicarlo por $[1 - (2/3)\,f_c]$ (cap. 7, p. 233).

**Balance diario de la capa evaporante** [FAO 7.9 y 7.10]:

$$
D_{e,i} = D_{e,i-1} - (P_i - RO_i) - \frac{I_i}{f_w} + \frac{E_i}{f_{ew}} + T_{ew,i} + DP_{e,i}, \qquad 0 \le D_{e,i} \le TEW
\tag{3.17}
$$

donde:

- $E_i = K_e\,ET_o$ es la evaporación del día, en mm;
- $P_i$ es la precipitación y $RO_i$ la escorrentía del día, en mm;
- $I_i$ es la lámina de riego infiltrada del día, en mm;
- $T_{ew,i}$ es la transpiración extraída de la capa evaporante, que en general se ignora (p. 247);
- $DP_{e,i} = (P_i - RO_i) + I_i/f_w - D_{e,i-1} \ge 0$ es la percolación desde la capa superficial cuando se supera la capacidad de campo.

---

## 3.3 Implementación práctica

### 3.3.1 Protocolo del enfoque simple

1. **Elegir el cultivo y la variedad** en las Tablas 6.1 a 6.5. Anotar $K_{c,\text{ini}}$, $K_{c,\text{mid}}$, $K_{c,\text{end}}$, $h$ y $Z_r$. Verificar que el manejo local coincide con las condiciones estándar (sección 3.2.5).
2. **Determinar las etapas.** Acumular GDD desde la siembra con la Ec. (3.3) y los umbrales de la Tabla 6.10, y fijar el fin de cada etapa con la Tabla 6.11 o 6.12. Si hay observaciones fenológicas locales (10 % de cobertura, floración, inicio de senescencia), prevalecen sobre la tabla.
3. **Ajustar $K_{c,\text{ini}}$** a la frecuencia y la lámina de mojado (Ec. 3.4 a 3.10) y al mojado parcial ($f_w$).
4. **Ajustar $K_{c,\text{mid}}$ y $K_{c,\text{end}}$** al clima con la Ec. (3.11), usando $u_2$ y $HR_{\min}$ medios de cada etapa y respetando los rangos de validez.
5. **Construir la curva** y calcular $K_{c,i}$ con la Ec. (3.12).
6. **Calcular** $ET_{c,i} = K_{c,i}\,ET_{o,i}$ y acumular por decena, mes o ciclo.

### 3.3.2 Protocolo del enfoque dual (riego de alta frecuencia)

1. **Seguir los pasos 1, 2 y 5 del protocolo simple**, pero con $K_{cb}$ (Tablas 7.1 a 7.3) y el ajuste climático de la Ec. 7.2.
2. **Caracterizar la capa evaporante:** textura, $\theta_{FC}$, $\theta_{WP}$, $Z_e$, $TEW$ y $REW$ (Tabla 7.5 o mediciones; capítulos 5 y 6 de este libro).
3. **Fijar $f_w$** según el sistema de riego (Tabla 7.6). En goteo, aplicar el factor $[1 - (2/3)\,f_c]$.
4. **Cada día $i$:**
   1. calcular $K_{cb,i}$ y $h_i$;
   2. calcular $K_{c,\max}$ (Ec. 3.13); con mojados cada 1–2 días, coeficiente base de cerca de 1,1;
   3. calcular $f_c$ y $f_{ew}$ (Ec. 3.16);
   4. restar a $D_e$ el agua que entra ese día;
   5. calcular $K_r$, $K_e$ y $E_i$ (Ec. 3.14 y 3.15);
   6. actualizar $D_e$ (Ec. 3.17).
5. **Calcular** $ET_{c,i} = (K_{cb,i} + K_{e,i})\,ET_{o,i}$. Si hay estrés, usar $K_s\,K_{cb}$ (capítulo 4).

### 3.3.3 Implementación en Python y validación

```python
"""Coeficientes de cultivo FAO-56 Rev. 1, caps. 6 y 7 (simple y dual)."""
import math

def ajuste_clima(k_tab, u2, hrmin, h):
    """Ec. 3.11 [FAO 6.16, 6.19, 7.2] con los rangos de validez de la fuente."""
    u2 = min(max(u2, 1.0), 6.0); hrmin = min(max(hrmin, 20.0), 80.0)
    return k_tab + (0.04 * (u2 - 2) - 0.004 * (hrmin - 45)) * (h / 3) ** 0.3

def kc_dia(i, L, k_ini, k_mid, k_end):
    """Ec. 3.12 [FAO 6.20]; L = (L_ini, L_dev, L_mid, L_late) en días."""
    l1, l2, l3, l4 = L
    if i <= l1: return k_ini
    if i <= l1 + l2: return k_ini + (i - l1) / l2 * (k_mid - k_ini)
    if i <= l1 + l2 + l3: return k_mid
    return k_mid + (i - l1 - l2 - l3) / l4 * (k_end - k_mid)

def gdd(tmax, tmin, tbase, tupper):
    """Ec. 3.3 [FAO 6.23a-c]."""
    t = (tmax + tmin) / 2
    return 0.0 if t <= tbase else (tupper - tbase if t >= tupper else t - tbase)

def kc_ini_ec67(tw, eto, tew, rew):
    """Ec. 3.5-3.6 [FAO 6.7-6.8], Kc ini con fw = 1, limitado a 1,15."""
    eso = 1.15 * eto; t1 = rew / eso
    if tw < t1: return 1.15
    num = tew - (tew - rew) * math.exp(-(tw - t1) * eso * (1 + rew / (tew - rew)) / tew)
    return min(num / (tw * eto), 1.15)

def kc_ini_figuras(tw, eto, inf_mm, textura):
    """Recuadro 6.1 + Ec. 3.10 [FAO 6.2]. textura: 'gruesa' o 'media' (media o fina)."""
    k61 = kc_ini_ec67(tw, eto, 10.0, min(max(2.5, 6 / eto ** 0.5), 7.0))
    if textura == "gruesa":
        tew = min(15.0, 7 * eto ** 0.5); rew = min(6.0, tew - 0.01)
    else:
        tew = min(28.0, 13 * eto ** 0.5); rew = min(9.0, tew - 0.01)
    k62 = kc_ini_ec67(tw, eto, tew, rew)
    f = min(max((inf_mm - 10) / 30, 0.0), 1.0)
    return k61 + f * (k62 - k61), k61, k62

def kc_max(u2, hrmin, h, kcb, base=1.2):
    """Ec. 3.13 [FAO 7.4]; base 1,2 (o cerca de 1,1 con mojados cada 1-2 días)."""
    u2 = min(max(u2, 1.0), 6.0); hrmin = min(max(hrmin, 20.0), 80.0)
    return max(base + (0.04 * (u2 - 2) - 0.004 * (hrmin - 45)) * (h / 3) ** 0.3, kcb + 0.05)

def fc_desde_kcb(kcb, kcmax, h, kcmin=0.15):
    """Ec. 3.16 [FAO 7.8]; fc en [0, 0,99]."""
    d = max(kcb - kcmin, 0.01)
    return min((d / (kcmax - kcmin)) ** (1 + 0.5 * h), 0.99)

def paso_ke(de_prev, kcb, kcmax, few, fw, tew, rew, eto, p=0.0, ro=0.0, i_riego=0.0):
    """Un día del balance de la capa evaporante [FAO 7.3, 7.6, 7.9, 7.10], con T_ew = 0."""
    de0 = max(de_prev - (p - ro) - i_riego / fw, 0.0)       # el exceso es DP_e
    kr = 1.0 if de0 <= rew else max((tew - de0) / (tew - rew), 0.0)
    ke = min(kr * (kcmax - kcb), few * kcmax)
    e = ke * eto
    return ke, e, min(de0 + e / few, tew), kr

if __name__ == "__main__":
    # Ejemplo 6.6 (Taipéi y Moca): fuente 1,07 y 1,30
    print(round(ajuste_clima(1.20, 1.3, 75, 2), 2), round(ajuste_clima(1.20, 4.6, 44, 2), 2))
    # Ejemplo 6.7 (frijol seco): fuente 0,15 / 0,77 / 1,19 / 0,56
    print([round(kc_dia(i, (25, 25, 30, 20), 0.15, 1.19, 0.35), 2) for i in (20, 40, 70, 95)])
    # Ejemplo 7.4 (algodón): fuente Kc max 1,30 y fc 0,53
    print(round(kc_max(3, 20, 1, 0.9), 2), round(fc_desde_kcb(0.9, 1.30, 1), 2))
    # Ejemplo 7.3 (suelo franco desnudo tras lluvia): fuente Ke = 1,05; 1,05; 1,01; 0,57; ...
    de = 0.0
    for dia in range(1, 11):
        ke, e, de, kr = paso_ke(de, 0.15, 1.20, 1.0, 1.0, 20, 9, 4.5)
        print(dia, round(kr, 2), round(ke, 2), round(de, 2), round((0.15 + ke) * 4.5, 1))
    # Ejemplo 6.5 (hortalizas, textura gruesa, 20 mm cada 3,5 días, ETo = 5)
    kc, k61, k62 = kc_ini_figuras(3.5, 5.0, 20, "gruesa")
    print(round(k61, 2), round(k62, 2), round(kc, 2), round(kc * 5, 1))  # ver errata
```

**Resultados de la validación frente a FAO-56 Rev. 1:**

| Ejemplo | Fuente | Este código | Estado |
|---|---|---|---|
| 6.6, $K_{c,\text{mid}}$ maíz en Taipéi y Moca | 1,07 / 1,30 | 1,07 / 1,30 | ✔ |
| 6.7, $K_c$ frijol en los días 20, 40, 70 y 95 | 0,15 / 0,77 / 1,19 / 0,56 | 0,15 / 0,77 / 1,19 / 0,56 | ✔ |
| 7.3, suelo desnudo durante 10 días ($K_r$, $K_e$, $D_e$, $ET_c$) | Tabla completa (p. 234) | Idéntico en las 10 filas | ✔ |
| 7.4, $K_{c,\max}$ y $f_c$ del algodón | 1,30 / 0,53 | 1,30 / 0,53 | ✔ |
| 6.5, $K_{c,\text{ini}}$ de hortalizas | Fig. 6.1: 0,57; Fig. 6.2a: 0,75; interpolado 0,63; $ET_c$ 3,2 mm/día | 0,53 / 0,75 / 0,61; 3,0 mm/día | ✘ Errata de la fuente |

**Errata del Ejemplo 6.5 (p. 189).** Con los valores que el propio ejemplo imprime ($TEW_{\text{cor}}$ = 10 mm, $REW_{\text{cor}}$ = 2,7 mm, $t_1$ = 0,47 días, $t_w$ = 3,5 días, $E_{so}$ = 5,75 mm/día), la Ec. 6.7 da:

$$
K_{c,\text{ini}} = \frac{10 - 7{,}3\,\exp\!\left[-(3{,}5-0{,}47)(5{,}75)(1 + 2{,}7/7{,}3)/10\right]}{3{,}5 \times 5} = \frac{10 - 7{,}3 \times 0{,}092}{17{,}5} = 0{,}53
$$

y no 0,57. La rama de la Figura 6.2a, calculada con el mismo procedimiento, sí reproduce el 0,75 de la fuente, lo que confirma que el error es aritmético y no de la ecuación. En consecuencia, el $K_{c,\text{ini}}$ interpolado es 0,61 (no 0,63) y la $ET_c$ es 3,0 mm/día (no 3,2).

**Otra errata tipográfica detectada:**

- **Ejemplo 7.3 (p. 234):** la leyenda de la columna 7 dice "(2) − (6)", pero los valores de la tabla son (2) + (6), es decir, el agotamiento aumenta con la evaporación.

---

## 3.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Usar $K_c$ tabulados sin ajuste en clima húmedo y calmo | Las tablas suponen $HR_{\min}$ ≈ 45 % y $u_2$ ≈ 2 m/s | $K_{c,\text{mid}}$ sobrestimado (−0,06 en el caso de la sección 3.5) | Aplicar la Ec. (3.11) con datos medios de la etapa |
| Aplicar la Ec. (3.11) fuera de rango (por ejemplo, $u_2$ = 0,5 m/s o $HR_{\min}$ = 90 %) | Extrapolación de una relación empírica | Ajuste sin respaldo | Recortar a los límites de la fuente (el código lo hace) |
| Ajustar $K_{c,\text{end}}$ de un cultivo que se seca en el campo | La Ec. 6.19 solo vale si $K_{c,\text{end}}$ > 0,45 | $K_{c,\text{end}}$ mal estimado | No ajustar si $K_{c,\text{end}(\text{Tab})}$ ≤ 0,45 |
| Etapas en días copiadas de otra región | La duración depende de la temperatura | Curva desplazada en el tiempo | Usar GDD (Ec. 3.3) con temperaturas locales y verificar con la fenología |
| $K_{c,\text{ini}}$ tabulado con un riego muy distinto del estándar | $K_{c,\text{ini}}$ varía entre 0,10 y 1,15 | Error grande al inicio del ciclo | Calcular $K_{c,\text{ini}}$ con las Ec. (3.4) a (3.10) o usar el enfoque dual |
| Usar la lámina media del campo en lugar de $I_w$ con goteo | Se subestima la lámina real sobre la parte mojada | Se elige mal la rama (Fig. 6.1 o 6.2) | Usar $I_w = I/f_w$ |
| Enfoque simple para goteo diario de hortalizas | Promedia mal la evaporación de mojados frecuentes | Error en $ET_c$ diaria al inicio | Usar el enfoque dual, recomendado por la Tabla 5.2 para microrriego |
| $K_{c,\max}$ con base 1,2 y mojados diarios | La fuente indica cerca de 1,1 en ese caso | $K_e$ sobrestimado | Usar base 1,1 con mojados cada 1–2 días |
| $f_w$ de goteo sin corrección por sombreo | El bulbo húmedo queda bajo el dosel | $K_e$ sobrestimado | Multiplicar por $[1 - (2/3)\,f_c]$ o medir $f_w$ en el campo |
| $K_{cb}$ local que se aparta más de 0,2 del tabulado | Error de medición o manejo atípico | Coeficiente no fiable | Revisar la técnica antes de usarlo |
| $K_c$ de campo abierto en invernadero | Ambiente no estándar (Recuadro 5.1) | En tomate tutorado, el $K_c$ máximo de invernadero (1,4) supera al de campo (1,15) | Usar $K_c$ de invernadero (FAO PPP 217, Tabla 4) solo en su ámbito, o medir |
| $K_c$ estimado con NDVI sin calibrar | Coeficientes $a$ y $b$ de las Ec. 5.4 y 5.5 no locales | Sesgo sistemático | Calibrar con lisímetro o balance; usar reflectancia, no números digitales |
| Acolchado plástico u orgánico | Las tablas no lo incluyen | $K_{c,\text{ini}}$ y $K_e$ sobrestimados | Aplicar los ajustes de FAO-56 Rev. 1, cap. 10 |

### Coeficientes de invernadero (FAO PPP 217, Tabla 4, Almería)

| Cultivo tutorado | $K_c$ inicial | $K_c$ máximo | $K_c$ final |
|---|---|---|---|
| Pimiento | 0,2 | 1,3 | 0,9 |
| Tomate | 0,2 | 1,4 | 1,0 |
| Melón | 0,2 | 1,3 | 1,1 |
| Pepino | 0,2 | 1,2 | — |
| Berenjena | 0,2 | 1,2 | 0,9 |
| Judía verde | 0,2 | 1,4 | 1,2 |

En cultivos no tutorados (melón, sandía, calabacín), el $K_c$ máximo es de 1,0 a 1,1, parecido al de campo abierto. Según la fuente, el $K_c$ máximo más alto de los cultivos tutorados se explica por varios factores:

- doseles altos y abiertos;
- poda regular;
- índices de área foliar altos;
- mucha radiación difusa en el invernadero, lo que hace más uniforme la penetración de la luz.

Estos $K_c$ se usan con la $ET_o$ interior del capítulo 2 y con curvas por tiempo térmico, no con etapas fijas.

---

## 3.5 Caso de estudio: tomate de mesa con riego por goteo

### Planteamiento

Tomate para mercado fresco, sin tutorado alto, en campo abierto, en suelo franco y regado por goteo.

**Advertencia:** los datos de clima y manejo son hipotéticos y se eligieron con fines didácticos. Los coeficientes son los de FAO-56 Rev. 1.

| Dato | Valor | Origen |
|---|---|---|
| $K_{c,\text{ini}}$ / $K_{c,\text{mid}}$ / $K_{c,\text{end}}$ | 0,60 / 1,10 / 1,00 | Tabla 6.1 |
| $K_{cb,\text{ini}}$ / $K_{cb,\text{mid}}$ / $K_{cb,\text{end}}$ | 0,15 / 1,05 / 0,90 | Tabla 7.1 |
| $h$ máxima / $f_c$ máxima | 0,60 m / 0,90 | Tablas 6.1 y 7.1 |
| $T_{\text{base}}$ / $T_{\text{upper}}$ | 7 / 28 °C | Tabla 6.10 |
| GDD por etapa (mercado) | 325 / 660 / 880 / 200 | Tabla 6.11 |
| Temperaturas del ciclo (hipotéticas, constantes) | $T_{\max}$ 28 °C, $T_{\min}$ 16 °C | — |
| $ET_o$ media (hipotética) | 4,3 mm/día | Orden de magnitud del caso del capítulo 2 |
| $u_2$ / $HR_{\min}$ en media estación y etapa final | 1,5 m/s / 65 % | — |
| Riego | Goteo, $f_w$ = 0,35 (Tabla 7.6: 0,3–0,4), 6 mm promediados sobre el campo cada 2 días | — |
| Suelo franco, capa evaporante | $\theta_{FC}$ = 0,25; $\theta_{WP}$ = 0,12; $Z_e$ = 0,10 m; $REW$ = 9 mm | Dentro de los rangos de la Tabla 7.5 |

### Paso 1 — Duración de las etapas

- GDD diarios: $\bar T$ = 22 °C, entre 7 y 28 °C, de modo que $GDD$ = 22 − 7 = 15 °C·día.
- GDD acumulados al final de cada etapa: 325, 985, 1865 y 2065. Divididos por 15 dan 21,7, 65,7, 124,3 y 137,7 días.
- Redondeando hacia arriba (la etapa termina el día en que se alcanza el umbral): fin de etapas en los días 22, 66, 125 y 138.
- **Duración de las etapas: 22, 44, 59 y 13 días; ciclo de 138 días.**

### Paso 2 — Ajuste climático

- Factor de altura: $(0{,}60/3)^{0{,}3}$ = 0,6170.
- Término climático: $[0{,}04\,(1{,}5-2) - 0{,}004\,(65-45)] \times 0{,}6170 = (-0{,}02 - 0{,}08) \times 0{,}6170$ = −0,0617.
- Coeficientes ajustados:
  - $K_{c,\text{mid}}$ = 1,10 − 0,0617 = **1,038**;
  - $K_{c,\text{end}}$ = 1,00 − 0,0617 = **0,938** (se ajusta porque 1,00 > 0,45);
  - $K_{cb,\text{mid}}$ = **0,988**;
  - $K_{cb,\text{end}}$ = **0,838**.

El clima, más húmedo que el estándar y con viento ligero, reduce los coeficientes un 5,6 %.

### Paso 3 — $K_{c,\text{ini}}$ con el enfoque simple

1. Lámina sobre la parte mojada: $I_w$ = 6/0,35 = 17,1 mm, entre 10 y 40 mm, así que se interpola.
2. $t_w$ = 2 días y $ET_o$ = 4,3 mm/día.
3. Figura 6.1: $REW_{\text{cor}}$ = min[max(2,5; 6/4,3⁰·⁵ = 2,89); 7] = 2,89 mm; $K_{c,\text{ini}}^{(6.1)}$ = 0,854.
4. Figura 6.2b (textura media): $TEW_{\text{cor}}$ = min(28; 13 × 4,3⁰·⁵ = 26,96) = 26,96 mm; $REW_{\text{cor}}$ = 9 mm; $K_{c,\text{ini}}^{(6.2)}$ = 1,147.
5. Interpolación: $K_{c,\text{ini}}$ = 0,854 + (17,1 − 10)/30 × (1,147 − 0,854) = 0,924 (con $f_w$ = 1).
6. Mojado parcial: $K_{c,\text{ini}}$ = 0,35 × 0,924 = **0,32**.

### Paso 4 — $K_{c,\text{ini}}$ con el enfoque dual (etapa inicial)

1. $TEW$ = 1000 × (0,25 − 0,5 × 0,12) × 0,10 = **19 mm**, dentro del rango de 16–22 mm para suelo franco; $REW$ = 9 mm.
2. Con $h$ ≈ 0,10 m y riego cada 2 días (coeficiente base 1,1):
   - $K_{c,\max}$ = max(1,1 + (−0,10) × (0,10/3)⁰·³; 0,15 + 0,05) = max(1,064; 0,20) = **1,064**.
3. $K_{cb}$ = 0,15. La diferencia $K_{cb} - K_{c,\min}$ se limita a 0,01, de modo que $f_c$ = 0,009, $f_w$ corregido por goteo = 0,35 × (1 − 0,006) = 0,348 y $f_{ew}$ = 0,348.
4. Balance diario (Ec. 3.17):
   - El día de riego, $D_e$ vuelve a 0 (17,2 mm sobre la parte mojada superan el agotamiento previo).
   - $K_r$ = 1, porque $D_e$ nunca supera $REW$ = 9 mm: llega a 9,15 mm al final del día sin riego, y $K_r$ se evalúa con el $D_e$ del día anterior.
   - $K_e$ queda limitado por la energía del suelo expuesto: $K_e$ = min[1 × (1,064 − 0,15); 0,348 × 1,064] = min(0,914; 0,370) = **0,370**.
   - $E$ = 0,370 × 4,3 = 1,59 mm/día sobre el campo, que equivalen a 1,59/0,348 = 4,57 mm/día sobre la fracción expuesta y mojada.
5. $K_c$ dual medio de la etapa inicial = 0,15 + 0,370 = **0,52**.

### Paso 5 — Comparación y temporada

| Estimación de $K_{c,\text{ini}}$ | Valor | Comentario |
|---|---|---|
| Tabla 6.1 (estándar, supone mojado de goteo típico) | 0,60 | Sin información del intervalo ni de la lámina reales |
| Ec. 6.7 + interpolación × $f_w$ | 0,32 | Multiplica por $f_w$ todo el $K_{c,\text{ini}}$, incluida la parte "basal" |
| Dual, $K_{cb} + K_e$ | 0,52 | Limitado por $f_{ew}\,K_{c,\max}$; procedimiento recomendado para microrriego (Tabla 5.2) |

La diferencia entre 0,32 y 0,52 muestra la sensibilidad de la etapa inicial al procedimiento:

- El simple multiplica por $f_w$ todo el $K_{c,\text{ini}}$ calculado como si el suelo estuviera desnudo y mojado por completo.
- El dual conserva la transpiración basal ($K_{cb}$ = 0,15) y limita la evaporación a la fracción expuesta y mojada.

Para goteo de alta frecuencia, la fuente recomienda el enfoque dual.

**$ET_c$ de la temporada (138 días, $ET_o$ = 4,3 mm/día):**

- Curva simple con $K_{c,\text{ini}}$ = 0,60 (tabla): **531 mm**.
- Curva simple con $K_{c,\text{ini}}$ = 0,32 (calculado): 479 mm (−10 %).
- Enfoque dual diario durante toda la temporada: **528 mm**, de los cuales 103 mm son evaporación del suelo. $K_c$ medio = 0,89.

Para estos supuestos, el dual y el simple con el $K_{c,\text{ini}}$ tabulado coinciden a nivel estacional (diferencia menor que 1 %). En cambio, difieren en la distribución diaria al inicio del ciclo, que es cuando se programan los primeros riegos.

**Límite energético en media estación:** $K_{c,\max}$ = max(1,2 − 0,0617; 0,988 + 0,05) = **1,138**. La $ET_c$ máxima posible tras mojar toda la superficie sería 1,138 × 4,3 = 4,89 mm/día, frente a 4,46 mm/día con $K_{c,\text{mid}}$.

```python
"""Caso 3.5 (datos hipotéticos). Requiere el módulo de la sección 3.3.3."""
import math
gd = gdd(28, 16, 7, 28)                                    # 15 °C·día
fin = [math.ceil(c / gd) for c in (325, 985, 1865, 2065)]   # 22, 66, 125, 138
L = (fin[0], fin[1] - fin[0], fin[2] - fin[1], fin[3] - fin[2])
u2, hr, h, eto = 1.5, 65, 0.60, 4.3
kcm, kce = ajuste_clima(1.10, u2, hr, h), ajuste_clima(1.00, u2, hr, h)
kcbm, kcbe = ajuste_clima(1.05, u2, hr, h), ajuste_clima(0.90, u2, hr, h)

fw, I = 0.35, 6.0
k_ini, k61, k62 = kc_ini_figuras(2, eto, I / fw, "media")
print(f"L = {L}; Kc mid {kcm:.3f}, Kc end {kce:.3f}; Kc ini simple {k_ini * fw:.2f}")

tew, rew = 1000 * (0.25 - 0.5 * 0.12) * 0.10, 9.0
de, etc_dual, evap = 0.0, 0.0, 0.0
for d in range(1, sum(L) + 1):
    kcb = kc_dia(d, L, 0.15, kcbm, kcbe); hd = kc_dia(d, L, 0.10, 0.60, 0.60)
    kmx = kc_max(u2, hr, hd, kcb, base=1.1)                # mojado cada 2 días
    fc = fc_desde_kcb(kcb, kmx, hd); fwd = fw * (1 - 2 / 3 * fc)
    few = max(min(1 - fc, fwd), 0.01)
    ke, e, de, kr = paso_ke(de, kcb, kmx, few, fwd, tew, rew, eto, i_riego=I if d % 2 == 1 else 0.0)
    etc_dual += (kcb + ke) * eto; evap += e
etc_simple = sum(kc_dia(i, L, 0.60, kcm, kce) * eto for i in range(1, sum(L) + 1))
print(f"ETc temporada: simple {etc_simple:.0f} mm, dual {etc_dual:.0f} mm (evaporación {evap:.0f} mm)")
```

---

## 3.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué $K_c$ es transferible entre lugares mientras que $ET_c$ no lo es? ¿Qué condición de cálculo de $ET_o$ rompe esa transferibilidad?

*Criterio de verificación:* $ET_o$ incorpora casi todo el efecto climático, así que $K_c$ varía sobre todo con el cultivo. Calcular $ET_o$ con un método distinto de FAO-PM rompe la transferibilidad (Recuadro 5.1, punto 1).

**A2.** Un productor riega lechuga por goteo cada día. ¿Qué enfoque (simple o dual) elegiría para programar el riego diario y por qué? ¿Qué coeficiente base usaría en $K_{c,\max}$?

*Criterio de verificación:* el dual, porque la Tabla 5.2 lo recomienda para microrriego de alta frecuencia y programación diaria. Coeficiente base cerca de 1,1, por los mojados diarios.

**A3.** Explique por qué en un clima árido y ventoso el $K_{c,\text{mid}}$ de un maíz de 2 m aumenta más que el de una lechuga de 0,3 m con el mismo ajuste climático.

*Criterio de verificación:* por el factor $(h/3)^{0{,}3}$ y la mayor rugosidad del cultivo alto, que amplifica el término aerodinámico con un DPV alto. Numéricamente, (2/3)⁰·³ = 0,885 frente a (0,3/3)⁰·³ = 0,501.

**A4.** Un técnico usa $K_c$ de la Tabla 6.1 para tomate tutorado dentro de un invernadero de plástico en Almería. Identifique los dos errores.

*Criterio de verificación:* (1) el invernadero está fuera de las condiciones de transferibilidad (Recuadro 5.1); (2) la $ET_o$ debe ser la interior. Corrección: usar los $K_c$ de FAO PPP 217 (máximo de 1,4 para tomate) con curvas por tiempo térmico y la $ET_o$ interior del capítulo 2.

### B. Problemas de cálculo

**B1.** Reproduzca el Ejemplo 6.7: frijol con etapas de 25, 25, 30 y 20 días y $K_c$ de 0,15, 1,19 y 0,35. Calcule $K_c$ en los días 20, 40, 70 y 95.

*Criterio de verificación:* 0,15; 0,77; 1,19; 0,56.

**B2.** Reproduzca el Ejemplo 6.6: maíz con $K_{c,\text{mid}(\text{Tab})}$ = 1,20 y $h$ = 2 m, en Taipéi ($u_2$ = 1,3 m/s, $HR_{\min}$ = 75 %) y en Moca ($u_2$ = 4,6 m/s, $HR_{\min}$ = 44 %).

*Criterio de verificación:* 1,07 y 1,30.

**B3.** Hortalizas en suelo de textura gruesa reciben aspersión de 20 mm cada 3,5 días con $ET_o$ = 5 mm/día (datos del Ejemplo 6.5). Calcule $K_{c,\text{ini}}$ y $ET_c$, y compare con la fuente.

*Criterio de verificación:* rama de la Fig. 6.1, 0,53; rama de la Fig. 6.2a, 0,75; valor interpolado, 0,61; $ET_c$ = 3,0 mm/día. Debe identificarse la errata de la fuente (0,57, 0,63 y 3,2).

**B4.** Reproduzca las 10 filas del Ejemplo 7.3: suelo franco desnudo tras lluvia, $TEW$ = 20 mm, $REW$ = 9 mm, $K_{cb}$ = 0,15, $K_{c,\max}$ = 1,20 y $ET_o$ = 4,5 mm/día.

*Criterio de verificación:*
- $K_e$ = 1,05, 1,05, 1,01, 0,57, 0,33, 0,19, 0,11, 0,06, 0,03, 0,02;
- $D_e$ final = 19,88 mm;
- $ET_c$ del día 4 = 3,3 mm.

**B5.** Para el tomate de la sección 3.5, calcule $K_{c,\max}$ en media estación en un clima árido ($u_2$ = 3 m/s, $HR_{\min}$ = 25 %) con coeficiente base 1,2. Compárelo con el caso húmedo.

*Criterio de verificación:* término climático [0,04 + 0,08] × 0,617 = 0,074. $K_{c,\max}$ = max(1,274; $K_{cb,\text{mid}}$ + 0,05), donde $K_{cb,\text{mid}}$ ajustado al clima árido es 1,05 + 0,074 = 1,124 y $K_{cb,\text{mid}}$ + 0,05 = 1,174. Por tanto, **$K_{c,\max}$ = 1,27**, frente a 1,14 en el caso húmedo.

---

## 3.7 Resumen de estado

1. $ET_c = K_c\,ET_o$. Los $K_c$ tabulados de FAO-56 Rev. 1 (Tablas 6.1–6.5 y 7.1–7.3) valen para un clima subhúmedo estándar ($HR_{\min}$ ≈ 45 %, $u_2$ ≈ 2 m/s), cultivos sin estrés y, en hortalizas, mojado típico de goteo. No valen para invernaderos ni con acolchado.
2. Las etapas se fijan ahora con grados-día (Ec. 6.23 y Tablas 6.10–6.12). La curva se arma con tres valores y la Ec. 6.20. $K_{c,\text{mid}}$ y $K_{c,\text{end}}$ (> 0,45) se ajustan al clima con la Ec. 6.16/6.19.
3. $K_{c,\text{ini}}$ depende del intervalo, la lámina y $ET_o$ (Ec. 6.7, Recuadro 6.1) y se corrige por $f_w$. En goteo de alta frecuencia conviene el enfoque dual $K_{cb} + K_e$, acotado por $K_{c,\max}$ (Ec. 7.4; coeficiente base de cerca de 1,1 con mojados cada 1–2 días).
4. Se documentaron erratas de la fuente: condición invertida en el Recuadro 6.1, resultado 0,57 → 0,53 en el Ejemplo 6.5, leyenda del Ejemplo 7.3 y rango de $h$ en la Ec. 7.2.
5. El capítulo 4 introduce el balance hídrico de la zona radicular: TAW, RAW, agotamiento $D_r$ y el coeficiente de estrés $K_s$ que convierte $ET_c$ en $ET_{c,\text{act}}$. Con ese balance se programan la fecha, la lámina y el tiempo de riego.
