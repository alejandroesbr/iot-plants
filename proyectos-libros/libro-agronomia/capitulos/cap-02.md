# Capítulo 2 — $ET_o$ con la ecuación FAO Penman-Monteith a partir de datos diarios

**Módulo 1 — Demanda hídrica y balance de agua según FAO-56 (edición revisada 2025)**

**Prerrequisitos:** capítulo 1 (conceptos de $ET_o$, unidades, balance de energía y $\lambda$).

**Fuentes:**

- **FAO-56 Rev. 1:** Santos Pereira, L., Allen, R. G., Paredes, P., López-Urrea, R., Raes, D., Smith, M., Kilic, A. y Salman, M. (2025). *Crop evapotranspiration — Guidelines for computing crop water requirements*. Segunda edición, revisada 2025. FAO Irrigation and Drainage Paper No. 56 Rev. 1. https://doi.org/10.4060/cd6621en. Archivo `fuentes/FAO56_2025_Rev1.pdf`: cap. 2 (pp. 21–61), cap. 3 (pp. 63–111) y cap. 4 (pp. 113–135). Salvo que se indique otra cosa, los números de ecuación entre corchetes, por ejemplo [FAO 3.6], remiten a esta fuente.
- **FAO PPP 217:** Gallardo, M., Thompson, R. B. y Fernández, M. D. (2013), cap. 6 de *Good Agricultural Practices for greenhouse vegetable crops*, FAO Plant Production and Protection Paper 217. Archivo `fuentes/FAO_PPP217_Greenhouse_GAP_2013.pdf`: Tabla 3, p. 114.

**Nota de verificación de fuentes:** antes de redactar se revisó si hacía falta otra fuente. No fue necesario descargar nada. FAO-56 Rev. 1 contiene todas las ecuaciones, coeficientes y procedimientos de datos faltantes y control de calidad que usa este capítulo, y FAO PPP 217 cubre el caso de invernadero. Las implementaciones de la sección 2.3 se validaron contra el Ejemplo 4.2 de FAO-56 Rev. 1.

---

## 2.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Calcular** la $ET_o$ diaria con la ecuación FAO Penman-Monteith [FAO 2.4] y desglosar cada término: $\Delta$, $\gamma$, $R_n$, $G$, $e_s - e_a$ y $u_2$. Se verifica reproduciendo el Ejemplo 4.2 de FAO-56 Rev. 1 con error menor que 0,1 mm/día (problema B1).
2. **Separar** la $ET_o$ en su término radiativo y su término aerodinámico, e interpretar cuál domina en un clima dado (problema B2 y pregunta A2).
3. **Aplicar** los procedimientos de datos faltantes de FAO-56 Rev. 1: radiación estimada a partir de la temperatura, punto de rocío estimado con $T_{\min}$, viento por defecto y el método Penman-Monteith con solo temperatura (PMT). También **comparar** estos resultados con la ecuación de Hargreaves-Samani (problema B3).
4. **Aplicar** los controles de calidad de FAO-56 Rev. 1 a series de radiación, humedad y viento, y decidir cuándo un dato debe corregirse o sustituirse (preguntas A3 y A4).
5. **Delimitar** cuándo la $ET_o$ de campo abierto no sirve dentro de un invernadero, y aplicar las ecuaciones calibradas de FAO PPP 217 solo dentro de su ámbito de validez (problema B5).

### Alcance

- **Incluye:**
  - la superficie de referencia y la ecuación FAO Penman-Monteith en paso diario (y su variante horaria);
  - el cálculo de cada variable meteorológica;
  - los procedimientos de datos faltantes y de control de calidad;
  - el método del tanque evaporímetro;
  - las adaptaciones para invernaderos mediterráneos.
- **No incluye:** los coeficientes de cultivo ni el paso de $ET_o$ a $ET_c$ (capítulo 3). Tampoco las correcciones de aridez para series completas de estaciones no de referencia; se mencionan, pero no se desarrollan, porque requieren pares de estaciones.

---

## 2.2 Fundamento físico y matemático

### 2.2.1 La superficie de referencia

FAO-56 Rev. 1 define la $ET_o$ como la evapotranspiración de un **cultivo hipotético de pasto** con estas características (cap. 2, pp. 27–29 y Recuadro 2.3):

| Propiedad | Valor | Consecuencia en la ecuación |
|---|---|---|
| Altura del cultivo, $h$ | 0,12 m | Fija la resistencia aerodinámica: $r_a = 208/u_2$ s/m, con mediciones a 2 m |
| Resistencia superficial, $r_s$ (paso de 24 h) | 70 s/m | Factor $(1 + 0{,}34\,u_2)$ del denominador |
| $r_s$ en paso horario, de día ($R_n \ge 0$) | 50 s/m | Factor $(1 + 0{,}24\,u_2)$ |
| $r_s$ en paso horario, de noche ($R_n < 0$) | 200 s/m | Factor $(1 + 0{,}96\,u_2)$ |
| Albedo, $\alpha$ | 0,23 | Radiación neta de onda corta: $R_{ns} = 0{,}77\,R_s$ |
| Estado | Pasto verde de estación fría, uniforme, en crecimiento activo y bien regado | Solo el clima determina $ET_o$ |

La ecuación se recomendó como estándar en la consulta de expertos de FAO de mayo de 1990, organizada con la ICID y la OMM. Según FAO-56 Rev. 1, da valores de $ET_o$ coherentes con el uso real de agua de los cultivos en todo el mundo (cap. 2, p. 29).

### 2.2.2 La ecuación FAO Penman-Monteith en paso diario

Con los valores de referencia anteriores, la ecuación combinada de Penman-Monteith se reduce a [FAO 2.4]:

$$
ET_o = \frac{0{,}408\,\Delta\,(R_n - G) + \gamma\,\dfrac{900}{T + 273}\,u_2\,(e_s - e_a)}{\Delta + \gamma\,(1 + 0{,}34\,u_2)}
\tag{2.1}
$$

donde:

- $ET_o$ es la evapotranspiración de referencia, en mm/día;
- $R_n$ es la radiación neta en la superficie del cultivo, en MJ/(m²·día);
- $G$ es la densidad de flujo de calor del suelo, en MJ/(m²·día);
- $T$ es la temperatura media diaria del aire a 2 m, en °C;
- $u_2$ es la velocidad del viento a 2 m, en m/s;
- $e_s$ es la presión de vapor de saturación, en kPa;
- $e_a$ es la presión de vapor real, en kPa;
- $e_s - e_a$ es el déficit de presión de vapor (DPV), en kPa;
- $\Delta$ es la pendiente de la curva de presión de vapor de saturación, en kPa/°C;
- $\gamma$ es la constante psicrométrica, en kPa/°C;
- 0,408 es $1/\lambda$ con $\lambda$ = 2,45 MJ/kg (capítulo 1, Ec. 1.5), que convierte energía en lámina;
- 900 es una constante que resulta de sustituir en la ecuación original de Penman-Monteith la resistencia aerodinámica de referencia ($r_a = 208/u_2$), las propiedades del aire y la conversión a paso diario (derivación en el Recuadro 2.3 de FAO-56 Rev. 1).

#### Lectura física de la ecuación

La Ec. (2.1) es una media ponderada de dos mecanismos que suministran energía a la evaporación:

$$
ET_o = \underbrace{\frac{0{,}408\,\Delta\,(R_n - G)}{\Delta + \gamma(1 + 0{,}34\,u_2)}}_{\text{término radiativo}} + \underbrace{\frac{\gamma\,\frac{900}{T+273}\,u_2\,(e_s - e_a)}{\Delta + \gamma(1 + 0{,}34\,u_2)}}_{\text{término aerodinámico}}
\tag{2.2}
$$

- El **término radiativo** es la energía disponible ($R_n - G$) expresada en mm, multiplicada por la fracción $\Delta/[\Delta + \gamma(1+0{,}34u_2)]$. Esa fracción crece con la temperatura, porque $\Delta$ aumenta de forma exponencial con $T$.
- El **término aerodinámico** representa el poder secante del aire. Es proporcional al viento y al DPV, y domina en climas áridos y ventosos.
- El denominador común incluye la resistencia superficial del pasto mediante el factor $(1 + 0{,}34\,u_2) = 1 + r_s/r_a$.

### 2.2.3 Variante horaria

Para pasos de una hora o menos, FAO-56 Rev. 1 (cap. 2, pp. 29–30) recomienda:

$$
ET_{o,\text{hr}} = \frac{0{,}408\,\Delta\,(R_n - G) + \gamma\,\dfrac{37}{T + 273}\,u_2\,(e_s - e_a)}{\Delta + \gamma\,(1 + c_d\,u_2)}
\tag{2.3}
$$

donde:

- $ET_{o,\text{hr}}$ está en mm/h;
- $R_n$ y $G$ están en MJ/(m²·h);
- $T$, $e_s$ y $e_a$ son valores horarios;
- $c_d$ = 0,24 de día ($R_n \ge 0$) [FAO 2.5a] y $c_d$ = 0,96 de noche ($R_n < 0$) [FAO 2.5b].

El flujo de calor del suelo horario se aproxima como $G_{\text{hr}} = 0{,}1\,R_n$ durante el día [FAO 3.48] y $G_{\text{hr}} = 0{,}5\,R_n$ durante la noche [FAO 3.49].

Según FAO-56 Rev. 1 (cap. 4, p. 121), el cálculo horario es preferible donde el viento, el punto de rocío o la nubosidad cambian mucho a lo largo del día. En la mayoría de las condiciones, sin embargo, el paso diario da resultados exactos. Este libro trabaja en paso diario salvo que se indique otra cosa.

### 2.2.4 Parámetros atmosféricos

**Presión atmosférica** según la elevación [FAO 3.1]:

$$
P = 101{,}3\left(\frac{293 - 0{,}0065\,z}{293}\right)^{5{,}26}
\tag{2.4}
$$

donde $P$ está en kPa y $z$ es la elevación sobre el nivel del mar, en m. La ecuación es una simplificación de la ley de gases ideales para una atmósfera estándar a 20 °C. El valor medio del sitio es suficiente.

**Constante psicrométrica** [FAO 3.3]:

$$
\gamma = \frac{c_p\,P}{\varepsilon\,\lambda} = 0{,}665\times10^{-3}\,P
\tag{2.5}
$$

donde:

- $\gamma$ está en kPa/°C;
- $c_p$ = 1,013 × 10⁻³ MJ/(kg·°C) es el calor específico del aire a presión constante;
- $\varepsilon$ = 0,622 es la razón entre el peso molecular del vapor de agua y el del aire seco;
- $\lambda$ = 2,45 MJ/kg.

**Temperatura media** [FAO 3.4]. Por estandarización, es la media de la máxima y la mínima, no el promedio de lecturas horarias:

$$
T = \frac{T_{\max} + T_{\min}}{2}
\tag{2.6}
$$

donde $T_{\max}$ y $T_{\min}$ son la máxima y la mínima del período de 24 h que empieza a medianoche, en °C. Esta $T$ se usa solo para calcular $\Delta$ y en el factor $900/(T+273)$.

### 2.2.5 Presión de vapor

**Presión de vapor de saturación** a la temperatura $T$ [FAO 3.6]:

$$
e^{\circ}(T) = 0{,}6108\,\exp\!\left(\frac{17{,}27\,T}{T + 237{,}3}\right)
\tag{2.7}
$$

donde $e^{\circ}(T)$ está en kPa y $T$ en °C.

**Presión de vapor de saturación media del día** [FAO 3.7]:

$$
e_s = \frac{e^{\circ}(T_{\max}) + e^{\circ}(T_{\min})}{2}
\tag{2.8}
$$

Como la Ec. (2.7) no es lineal, **no debe calcularse $e_s$ con la temperatura media**. Usar $e^{\circ}(T)$ subestima $e_s$, y por tanto el DPV y la $ET_o$ (FAO-56 Rev. 1, cap. 3, p. 71). El caso de estudio de la sección 2.5 cuantifica este error.

**Pendiente de la curva de saturación**, evaluada a la temperatura media $T$ [FAO 3.8]:

$$
\Delta = \frac{4098\,e^{\circ}(T)}{(T + 237{,}3)^2}
\tag{2.9}
$$

donde $\Delta$ está en kPa/°C.

**Presión de vapor real $e_a$.** Se elige la fórmula según los datos disponibles, en este orden de preferencia:

| Datos disponibles | Ecuación | Observación (FAO-56 Rev. 1, cap. 3, pp. 72–74) |
|---|---|---|
| Punto de rocío $T_{\text{dew}}$ | $e_a = e^{\circ}(T_{\text{dew}})$ [FAO 3.9] | Medida directa del contenido de vapor |
| Psicrómetro | $e_a = e^{\circ}(T_{\text{wet}}) - a_{\text{psy}}\,P\,(T_{\text{dry}} - T_{\text{wet}})$ [FAO 3.11 y 3.12] | $a_{\text{psy}}$ = 0,000662 °C⁻¹ (ventilado, unos 5 m/s), 0,000800 (ventilación natural, unos 1 m/s) o 0,001200 (sin ventilar, interior) |
| $HR_{\max}$ y $HR_{\min}$ | $e_a = \dfrac{e^{\circ}(T_{\min})\,\frac{HR_{\max}}{100} + e^{\circ}(T_{\max})\,\frac{HR_{\min}}{100}}{2}$ [FAO 3.13] | Forma preferida cuando hay humedad relativa |
| Solo $HR_{\max}$ | $e_a = e^{\circ}(T_{\min})\,\dfrac{HR_{\max}}{100}$ [FAO 3.14] | Útil si los errores de $HR_{\min}$ pueden ser grandes; $HR_{\max}$ suele ser más fiable |
| Solo $HR_{\text{media}}$ | $e_a = \dfrac{HR_{\text{media}}}{100}\,e^{\circ}(T)$ [FAO 3.15] o $e_a = \dfrac{HR_{\text{media}}}{100}\,\dfrac{e^{\circ}(T_{\max}) + e^{\circ}(T_{\min})}{2}$ [FAO 3.16] | Último recurso con humedad medida |
| Sin humedad fiable | $e_a = e^{\circ}(T_{\min} - a_T)$ [FAO 2.6 y 2.7] | Ver la sección 2.2.8 |

En la tabla, $HR$ es la humedad relativa en %, y $T_{\text{dry}}$ y $T_{\text{wet}}$ son las temperaturas de bulbo seco y húmedo, en °C.

### 2.2.6 Radiación

#### Radiación extraterrestre y duración del día

La **radiación extraterrestre diaria** se calcula con [FAO 3.18]:

$$
R_a = \frac{24\,(60)}{\pi}\,G_{sc}\,d_r\left[\omega_s \sin\varphi \sin\delta + \cos\varphi \cos\delta \sin\omega_s\right]
\tag{2.10}
$$

Sus componentes son [FAO 3.20, 3.21, 3.22 y 3.31]:

$$
d_r = 1 + 0{,}033\cos\!\left(\frac{2\pi}{365}J\right), \qquad
\delta = 0{,}409\,\sin\!\left(\frac{2\pi}{365}J - 1{,}39\right)
\tag{2.11}
$$

$$
\omega_s = \arccos\left[-\tan\varphi\,\tan\delta\right], \qquad N = \frac{24}{\pi}\,\omega_s
\tag{2.12}
$$

donde:

- $R_a$ es la radiación extraterrestre, en MJ/(m²·día);
- $G_{sc}$ = 0,0820 MJ/(m²·min) es la constante solar;
- $d_r$ es el inverso del cuadrado de la distancia relativa Tierra-Sol, adimensional;
- $\delta$ es la declinación solar, en rad;
- $\omega_s$ es el ángulo horario de puesta del sol, en rad;
- $\varphi$ es la latitud, en rad; es positiva en el hemisferio norte y negativa en el sur; $\varphi = \pi/180 \times$ grados decimales [FAO 3.19];
- $J$ es el día del año, de 1 a 365 o 366;
- $N$ es la duración máxima posible de insolación, en h.

FAO-56 Rev. 1 advierte que, por encima de 55° de latitud en invierno, las ecuaciones de $R_a$ tienen validez limitada (cap. 3, p. 83).

#### Radiación solar incidente

Si no se mide, la **radiación solar** $R_s$ se estima con la fórmula de Ångström a partir de las horas de sol $n$ [FAO 3.32]:

$$
R_s = \left(a_s + b_s\,\frac{n}{N}\right)R_a
\tag{2.13}
$$

donde $R_s$ está en MJ/(m²·día), $n$ son las horas reales de sol y $n/N$ es la insolación relativa. Sin calibración local, FAO-56 Rev. 1 recomienda $a_s$ = 0,25 y $b_s$ = 0,50.

#### Radiación de cielo despejado

La **radiación de cielo despejado** $R_{so}$ tiene dos formas:

- Aproximación basada solo en la elevación [FAO 3.34]:

$$
R_{so} = (0{,}75 + 2\times10^{-5}\,z)\,R_a
\tag{2.14}
$$

- Forma más exacta [FAO 3.35 a 3.39], que separa el haz directo y el difuso y tiene en cuenta la presión, el ángulo solar y el agua precipitable:

$$
R_{so} = (K_B + K_D)\,R_a, \qquad
K_B = 0{,}98\,\exp\!\left[\frac{-0{,}00146\,P}{K_t\,\sin\beta_{24}} - 0{,}075\left(\frac{W}{\sin\beta_{24}}\right)^{0{,}4}\right]
\tag{2.15}
$$

con $W = 0{,}14\,e_a\,P + 2{,}1$ [FAO 3.37]; $K_D = 0{,}35 - 0{,}36\,K_B$ si $K_B \ge 0{,}15$, o $K_D = 0{,}18 + 0{,}82\,K_B$ si $K_B < 0{,}15$ [FAO 3.38]; y [FAO 3.39]:

$$
\sin\beta_{24} = \sin\!\left[0{,}85 + 0{,}3\,\varphi\,\sin\!\left(\frac{2\pi}{365}J - 1{,}39\right) - 0{,}42\,\varphi^2\right]
\tag{2.16}
$$

donde:

- $K_B$ y $K_D$ son los índices de claridad del haz directo y del difuso, adimensionales;
- $K_t$ es el coeficiente de turbidez: 1,0 para aire limpio, que es el valor recomendado para uso rutinario en zonas agrícolas, y cerca de 0,5 para aire turbio o polvoriento;
- $W$ es el agua precipitable, en mm;
- $\beta_{24}$ es el ángulo solar medio diurno ponderado por $R_a$, en rad, limitado a valores positivos.

#### Radiación neta

La **radiación neta de onda corta** es [FAO 3.41]:

$$
R_{ns} = (1 - \alpha)\,R_s = 0{,}77\,R_s
\tag{2.17}
$$

La **radiación neta de onda larga** saliente es [FAO 3.42]:

$$
R_{nl} = \sigma\left[\frac{T_{\max,K}^4 + T_{\min,K}^4}{2}\right]\left(0{,}34 - 0{,}14\sqrt{e_a}\right)\left(1{,}35\,\frac{R_s}{R_{so}} - 0{,}35\right)
\tag{2.18}
$$

donde:

- $R_{nl}$ está en MJ/(m²·día);
- $\sigma$ = 4,903 × 10⁻⁹ MJ/(K⁴·m²·día) es la constante de Stefan-Boltzmann en paso diario (2,041 × 10⁻¹⁰ MJ/(K⁴·m²·h) en paso horario);
- $T_{K} = T + 273{,}15$ es la temperatura absoluta, en K;
- el factor $(0{,}34 - 0{,}14\sqrt{e_a})$ corrige por la humedad del aire: más vapor implica más radiación atmosférica hacia la superficie y, por tanto, menor $R_{nl}$;
- el factor $(1{,}35\,R_s/R_{so} - 0{,}35)$ corrige por nubosidad, y **$R_s/R_{so}$ debe limitarse a ≤ 1,0**.

La **radiación neta** es [FAO 3.43]:

$$
R_n = R_{ns} - R_{nl}
\tag{2.19}
$$

### 2.2.7 Flujo de calor del suelo y viento

**Flujo de calor del suelo en paso diario.** Bajo el pasto de referencia es pequeño y se desprecia [FAO 3.45]: $G_{\text{día}} \approx 0$. En pasos mensuales, $G_{\text{mes},i} = 0{,}07\,(T_{\text{mes},i+1} - T_{\text{mes},i-1})$ [FAO 3.46], con $G$ en MJ/(m²·día) y temperaturas medias mensuales en °C.

**Errata de la fuente.** La Ec. 3.46 impresa en FAO-56 Rev. 1 (p. 92) muestra el coeficiente 0,7. Sin embargo, el Ejemplo 3.12 de la misma fuente (p. 93) calcula $G$ = 0,07 × (18,8 − 14,1) = 0,33 MJ/(m²·día), y la Ec. 3.47, que se usa cuando falta el mes siguiente, emplea 0,14 = 2 × 0,07. Además, la Ec. 3.44 con los valores de la fuente ($c_s$ = 2,1 MJ/(m³·°C), $\Delta z$ ≈ 2 m y $\Delta t$ ≈ 2 meses, unos 60 días) da 2,1 × 2 / 60 ≈ 0,07. Este libro usa 0,07.

**Ajuste del viento a 2 m.** Si el anemómetro está a otra altura $z$, se usa el perfil logarítmico [FAO 3.50]:

$$
u_2 = u_z\,\frac{4{,}87}{\ln(67{,}8\,z - 5{,}42)}
\tag{2.20}
$$

donde $u_z$ es la velocidad medida a $z$ m sobre el suelo, en m/s. Por ejemplo, a $z$ = 10 m el factor vale 0,748. La ecuación supone una capa límite neutra sobre pasto corto bien regado.

**Límite inferior del viento.** En la ecuación de $ET_o$ debe usarse $u_2 \ge$ 0,5 m/s. Con aire en calma, la flotación del aire caliente sigue renovando el vapor en la superficie, y este límite mejora la estimación (FAO-56 Rev. 1, cap. 3, p. 105).

### 2.2.8 Datos faltantes: el enfoque Penman-Monteith con temperatura (PMT)

FAO-56 Rev. 1 (cap. 3, pp. 96–107) establece que **las temperaturas máxima y mínima diarias son el requisito mínimo** para aplicar la ecuación FAO-PM, porque no hay forma fiable de estimar la temperatura cuando falta. Las demás variables pueden estimarse como sigue.

**Humedad.** Se supone que el punto de rocío se acerca a la mínima diaria, porque al amanecer el aire sobre una superficie bien regada está casi saturado [FAO 2.6 y 2.7]:

$$
T_{\text{dew}} = T_{\min} - a_T, \qquad e_a = e^{\circ}(T_{\min} - a_T)
\tag{2.21}
$$

donde $a_T$ es un factor de corrección sustractivo (°C) que depende del índice de aridez UNEP ($AI$, Recuadro 2.4 de FAO-56 Rev. 1):

| Clima | Índice de aridez $AI$ | $a_T$ |
|---|---|---|
| Hiperárido | $AI$ < 0,05 | 4–6 °C (el límite de 6 °C solo en condiciones de aridez muy estrictas) |
| Árido | 0,05 ≤ $AI$ < 0,20 | 2–3 °C |
| Semiárido | 0,20 ≤ $AI$ < 0,50 | 1–2 °C |
| Subhúmedo seco | 0,50 ≤ $AI$ < 0,65 | 0–1 °C |
| Subhúmedo húmedo y húmedo | $AI$ ≥ 0,65 | 0 °C |

El índice de aridez es $AI = P_t / CEI_{TH}$: el cociente entre la precipitación media anual (mm) y el índice anual de evaporación climática de Thornthwaite (mm), ambos calculados con 20 años o más de datos.

**Radiación a partir de la amplitud térmica** (fórmula de Hargreaves-Samani) [FAO 3.52]:

$$
R_s = k_{Rs}\,\sqrt{T_{\max} - T_{\min}}\;R_a, \qquad R_s \le R_{so}
\tag{2.22}
$$

donde $k_{Rs}$ es un coeficiente empírico en °C⁻⁰·⁵. Su valor original era 0,16 en el interior y 0,19 en zonas costeras. FAO-56 Rev. 1 lo estima ahora por regresión con promedios de largo plazo del sitio (idealmente más de 30 años):

- de la amplitud térmica $TD_{\text{avg}}$ (°C);
- del viento $u_{2,\text{avg}}$ (m/s);
- de la humedad relativa $HR_{\text{avg}}$ (%).

Las regresiones son las siguientes:

| Clima ($AI$) | Ecuación de $k_{Rs}$ |
|---|---|
| Todos (global) | $0{,}3648 - 0{,}0099\,TD_{\text{avg}} + 0{,}0194\,u_{2,\text{avg}} - 0{,}0017\,HR_{\text{avg}}$ [FAO 3.53] |
| Hiperárido y árido ($AI$ < 0,20) | $0{,}2169 - 0{,}0042\,TD_{\text{avg}} + 0{,}0352\,u_{2,\text{avg}} - 0{,}0011\,HR_{\text{avg}}$ [FAO 3.54a] |
| Semiárido (0,20 ≤ $AI$ < 0,50) | $0{,}3880 - 0{,}0095\,TD_{\text{avg}} + 0{,}0224\,u_{2,\text{avg}} - 0{,}0022\,HR_{\text{avg}}$ [FAO 3.54b] |
| Subhúmedo (0,50 ≤ $AI$ < 1,00) | $0{,}3958 - 0{,}0105\,TD_{\text{avg}} + 0{,}0186\,u_{2,\text{avg}} - 0{,}0021\,HR_{\text{avg}}$ [FAO 3.54c] |
| Húmedo ($AI$ ≥ 1,00) | $0{,}5191 - 0{,}0104\,TD_{\text{avg}} + 0{,}0188\,u_{2,\text{avg}} - 0{,}0035\,HR_{\text{avg}}$ [FAO 3.54d] |

Nótese que los límites de clase de $AI$ de esta tabla (0,20, 0,50 y 1,00) no coinciden con los de la tabla de $a_T$ (0,05, 0,20, 0,50 y 0,65). Hay que usar en cada caso los límites de su propia tabla.

**Viento.** En orden de preferencia:

1. Importar datos de una estación cercana con relieve y régimen de vientos similares. Esta opción es válida para estimaciones mensuales o para sumas de varios días.
2. Usar promedios regionales estacionales.
3. Como estimación temporal, $u_2$ = 2 m/s, que es el promedio de unas 2000 estaciones del mundo.

FAO-56 Rev. 1 (Fig. 3.11) muestra que el valor por defecto de 2 m/s puede subestimar mucho la $ET_o$ en sitios ventosos y sobrestimarla en sitios de viento suave. Para clasificar el viento mensual se puede usar su Tabla 3.2:

| Clase | Viento medio mensual a 2 m |
|---|---|
| Ligero | ≤ 1,0 m/s |
| Ligero a moderado | 1–3 m/s |
| Moderado a fuerte | 3–5 m/s |
| Fuerte | ≥ 5,0 m/s |

**Recomendación de la fuente.** FAO-56 Rev. 1 recomienda el **PMT** frente a los métodos empíricos independientes, incluso cuando solo hay $T_{\max}$ y $T_{\min}$. La razón es que la ecuación PM conserva relaciones físicas entre las variables y responde a si el sitio es ventoso o calmo, húmedo o árido (cap. 3, p. 107).

### 2.2.9 Respaldo: ecuación de Hargreaves-Samani

Como procedimiento de respaldo, FAO-56 Rev. 1 incluye la ecuación de Hargreaves-Samani [FAO 3.55]:

$$
ET_{o,HS} = 0{,}0135\,k_{Rs,HS}\,(T_{\max} - T_{\min})^{0{,}5}\,(T + 17{,}8)\,\frac{R_a}{\lambda}
\tag{2.23}
$$

donde:

- $ET_{o,HS}$ está en mm/día;
- $k_{Rs,HS}$ vale 0,17 °C⁻⁰·⁵ en la formulación original, o se estima por regresión [FAO 3.56 y 3.57a–d]; para clima húmedo, $k_{Rs,HS} = 0{,}370 - 0{,}0066\,TD_{\text{avg}} + 0{,}0127\,u_{2,\text{avg}} - 0{,}0024\,HR_{\text{avg}}$;
- $R_a/\lambda$ es la radiación extraterrestre en mm/día, con $\lambda$ = 2,45 MJ/kg;
- 0,0135 es un factor de conversión de unidades y 17,8 un parámetro empírico.

Con el valor por defecto de $k_{Rs,HS}$, la ecuación tiende a **subestimar** la $ET_o$ con vientos fuertes ($u_2$ > 3 m/s) y a **sobrestimarla** con humedad alta (cap. 3, p. 112). Debe verificarse en cada región nueva contra la $ET_o$ de FAO-PM calculada con datos completos y controlados, y calibrarse si hace falta con una regresión lineal [FAO 3.58]:

$$
ET_o = a + b\,ET_{o,HS}
\tag{2.24}
$$

donde $a$ (mm/día) y $b$ (adimensional) se ajustan con datos locales.

### 2.2.10 Método del tanque evaporímetro

La evaporación de un tanque integra los efectos de radiación, temperatura, humedad y viento. FAO-56 Rev. 1 (cap. 4, pp. 127–133) la relaciona con la $ET_o$ mediante un coeficiente empírico [FAO 4.2]:

$$
ET_o = K_p\,E_{\text{pan}}
\tag{2.25}
$$

donde $E_{\text{pan}}$ es la evaporación del tanque, en mm/día, y $K_p$ es el coeficiente de tanque, adimensional. $K_p$ depende del tipo de tanque, de su entorno (cubierta verde o suelo seco, distancia de barlovento), de la humedad y del viento; se toma de las tablas de esa sección de la fuente. Como el agua libre y el dosel difieren, este método es solo una alternativa cuando no hay datos meteorológicos completos.

### 2.2.11 Calidad de los datos meteorológicos

FAO-56 Rev. 1 dedica una sección extensa al control de calidad (cap. 2, pp. 51–61) y advierte que "puede estarse peor con datos erróneos que sin datos". Los controles aplicables a una estación agrometeorológica son:

| Variable | Control | Criterio de la fuente | Acción |
|---|---|---|---|
| $R_s$ diaria | Graficar $R_s$ medida frente a $R_{so}$ de la Ec. (2.15) a lo largo del año | $R_{so}$ debe ser la envolvente superior; en días despejados, $R_s$ se acerca a ella | Si los máximos quedan sistemáticamente por debajo (piranómetro sucio, descalibrado o desnivelado), corregir con un multiplicador lineal derivado de $R_{so}$ |
| $R_s$ estimada | Limitar al cielo despejado | $R_s \le R_{so}$ y $R_s/R_{so} \le 1{,}0$ en la Ec. (2.18) | Recortar |
| $HR_{\max}$ | Revisar si alcanza valores cercanos a 100 % al amanecer en un entorno regado | Valores que caen de forma persistente por debajo de 80–90 % indican falla o deriva del sensor, o aridez del sitio | Corregir (factor u offset) o sustituir $e_a$ con la Ec. (2.21) |
| Humedad en estación no de referencia | Comparar $T_{\min}$ con $T_{\text{dew}}$ | En estaciones rodeadas de terreno seco, $T_{\min} - T_{\text{dew}}$ es grande | Descartar la humedad medida y sintetizar $e_a = e^{\circ}(T_{\min} - a_T)$; esto introduce un error de hasta 1–3 % en $R_n$ |
| $u_2$ | Altura del anemómetro y límite inferior | Ajustar a 2 m con la Ec. (2.20); $u_2 \ge$ 0,5 m/s | Ajustar y recortar |
| Datos en rejilla (reanálisis o satélite) | Artefactos de aridez | Pueden reflejar entornos más secos que la referencia regada | Evaluar y corregir antes de usar (FAO-56 Rev. 1, cap. 2, pp. 45–51) |
| Estaciones de aeropuerto o urbanas | Representatividad | Temperaturas más altas que en zonas agrícolas; viento a 10 m | Ajustar el viento y evaluar el sesgo térmico |

### 2.2.12 Invernaderos: ecuaciones calibradas de FAO PPP 217

El capítulo 1 explicó que FAO-56 Rev. 1 no cubre ambientes protegidos. FAO PPP 217 (Tabla 3, p. 114) recoge ecuaciones **calibradas y probadas en invernaderos de plástico de Almería**, España. Fuera de esas condiciones no deben usarse sin recalibración.

| Método | Ecuación | Calibración | Comentario |
|---|---|---|---|
| Penman-Monteith | Ec. (2.1) con $u_2$ sustituido por $208/r_a$ y $r_a$ = 295 s/m | $r_a$ = 295 s/m, equivalente a $u_2$ ≈ 0,705 m/s | En la tabla original aparece "u2=208*ra"; por coherencia con la nota de la misma tabla ($r_a = 208/u_2$), debe leerse $u_2 = 208/r_a$. Requiere radiación, temperatura y humedad interiores |
| Tanque FAO-24 | $ET_o = K_p\,E_o$ | $K_p$ = 0,79 | Funciona, pero no se considera práctico: no se ajusta al blanqueo ni a la edad del plástico |
| Hargreaves | $ET_o = 0{,}0023\,R_a\,\tau\,(T_{\max} - T_{\min})^{1/2}\,(T + 17{,}8)$ | $\tau$ = razón entre la radiación interior y la exterior | $R_a$ en mm/día; temperaturas interiores |
| Radiación de Almería | $ET_o = (0{,}288 + 0{,}0019\,J)\,R_o\,\tau$ si $J \le 220$; $ET_o = (1{,}339 - 0{,}00288\,J)\,R_o\,\tau$ si $J > 220$ | $\tau$ = transmisividad de la cubierta | $R_o$ es la radiación solar exterior diaria en mm/día. Ambas ramas coinciden en $J$ = 220 (0,706 y 0,705) |

En estas ecuaciones:

- $\tau$ es la transmisividad de la cubierta, adimensional;
- $R_o$ es la radiación solar diaria exterior, expresada en mm/día (MJ/(m²·día) × 0,408);
- $J$ es el día juliano.

Para uso práctico, la fuente recomienda los métodos de Hargreaves y de radiación de Almería por sus pocos requisitos de datos. El de Almería, además, incorpora las características de cada invernadero a través de $\tau$.

---

## 2.3 Implementación práctica

### 2.3.1 Protocolo de cálculo diario de $ET_o$

1. **Datos del sitio:** latitud $\varphi$ (grados decimales, negativa en el hemisferio sur), elevación $z$ (m), altura del anemómetro (m) y día del año $J$.
2. **Datos del día:** $T_{\max}$, $T_{\min}$, humedad ($T_{\text{dew}}$, $HR_{\max}$ y $HR_{\min}$, o psicrómetro), $u_z$ y $R_s$ (o las horas de sol $n$).
3. **Control de calidad** según la sección 2.2.11. Registrar toda sustitución en una columna de procedencia del dato ("medido", "estimado PMT", "corregido").
4. **Parámetros:** $P$ (Ec. 2.4), $\gamma$ (Ec. 2.5), $T$ (Ec. 2.6), $\Delta$ (Ec. 2.9).
5. **Vapor:** $e_s$ (Ec. 2.8, nunca con $T$ media), $e_a$ (según la tabla de la sección 2.2.5) y el DPV.
6. **Radiación:** $R_a$ y $N$ (Ec. 2.10–2.12), $R_s$ (medida, Ec. 2.13 o Ec. 2.22), $R_{so}$ (Ec. 2.14 o 2.15), $R_{ns}$, $R_{nl}$ y $R_n$ (Ec. 2.17–2.19). $G$ = 0.
7. **Viento:** $u_2$ (Ec. 2.20), con mínimo de 0,5 m/s.
8. **$ET_o$** con la Ec. (2.1). Reportar también los términos radiativo y aerodinámico de la Ec. (2.2).
9. **Verificación de plausibilidad:** comparar con los rangos típicos de la Tabla 1.2 (capítulo 1). Si el valor cae fuera, revisar unidades y datos de entrada.

### 2.3.2 Implementación en Python

El siguiente módulo implementa las ecuaciones de este capítulo. **Validación:** reproduce el Ejemplo 4.2 de FAO-56 Rev. 1 (Uccle, Bélgica, 6 de julio). La fuente obtiene 3,88 mm/día y el código, 3,880 mm/día.

```python
"""ETo diaria FAO Penman-Monteith (FAO-56 Rev. 1, caps. 2-4). Unidades SI según el capítulo 2."""
import math

SIGMA = 4.903e-9  # MJ/(K^4·m2·día)

def presion_atm(z):                 # Ec. 2.4 [FAO 3.1], kPa
    return 101.3 * ((293 - 0.0065 * z) / 293) ** 5.26

def gamma_psi(P):                   # Ec. 2.5 [FAO 3.3], kPa/°C
    return 0.665e-3 * P

def e0(T):                          # Ec. 2.7 [FAO 3.6], kPa
    return 0.6108 * math.exp(17.27 * T / (T + 237.3))

def pendiente(T):                   # Ec. 2.9 [FAO 3.8], kPa/°C
    return 4098 * e0(T) / (T + 237.3) ** 2

def ea_hr(tmax, tmin, hrmax, hrmin):  # [FAO 3.13], kPa
    return (e0(tmin) * hrmax / 100 + e0(tmax) * hrmin / 100) / 2

def u2_desde_uz(uz, z):             # Ec. 2.20 [FAO 3.50], m/s
    return uz * 4.87 / math.log(67.8 * z - 5.42)

def ra_n(lat_deg, J):               # Ec. 2.10-2.12, MJ/(m2·día) y h
    phi = math.radians(lat_deg)
    dr = 1 + 0.033 * math.cos(2 * math.pi * J / 365)
    dec = 0.409 * math.sin(2 * math.pi * J / 365 - 1.39)
    ws = math.acos(-math.tan(phi) * math.tan(dec))
    ra = 24 * 60 / math.pi * 0.0820 * dr * (ws * math.sin(phi) * math.sin(dec)
                                            + math.cos(phi) * math.cos(dec) * math.sin(ws))
    return ra, 24 / math.pi * ws

def rso_elevacion(ra, z):           # Ec. 2.14 [FAO 3.34]
    return (0.75 + 2e-5 * z) * ra

def rso_kb_kd(ra, P, ea, lat_deg, J, kt=1.0):  # Ec. 2.15-2.16 [FAO 3.35-3.39]
    phi = math.radians(lat_deg)
    sinb = math.sin(0.85 + 0.3 * phi * math.sin(2 * math.pi * J / 365 - 1.39) - 0.42 * phi ** 2)
    w = 0.14 * ea * P + 2.1
    kb = 0.98 * math.exp(-0.00146 * P / (kt * sinb) - 0.075 * (w / sinb) ** 0.4)
    kd = 0.35 - 0.36 * kb if kb >= 0.15 else 0.18 + 0.82 * kb
    return (kb + kd) * ra

def radiacion_neta(rs, rso, tmax, tmin, ea, albedo=0.23):  # Ec. 2.17-2.19
    rns = (1 - albedo) * rs
    rel = min(rs / rso, 1.0)                                  # límite Rs/Rso <= 1
    rnl = (SIGMA * ((tmax + 273.15) ** 4 + (tmin + 273.15) ** 4) / 2
           * (0.34 - 0.14 * math.sqrt(ea)) * (1.35 * rel - 0.35))
    return rns - rnl, rns, rnl

def eto_fao_pm(rn, g, t, u2, es, ea, d, gam):  # Ec. 2.1-2.2 [FAO 2.4]
    u2 = max(u2, 0.5)                           # límite inferior de la fuente
    den = d + gam * (1 + 0.34 * u2)
    rad = 0.408 * d * (rn - g) / den
    aer = gam * 900 / (t + 273) * u2 * (es - ea) / den
    return rad + aer, rad, aer

def krs_humedo(td_avg, u2_avg, hr_avg):         # [FAO 3.54d]
    return 0.5191 - 0.0104 * td_avg + 0.0188 * u2_avg - 0.0035 * hr_avg

def krs_hs_humedo(td_avg, u2_avg, hr_avg):      # [FAO 3.57d]
    return 0.370 - 0.0066 * td_avg + 0.0127 * u2_avg - 0.0024 * hr_avg

def eto_hs(tmax, tmin, ra, k_hs=0.17):           # Ec. 2.23 [FAO 3.55]
    t = (tmax + tmin) / 2
    return 0.0135 * k_hs * math.sqrt(tmax - tmin) * (t + 17.8) * ra / 2.45

if __name__ == "__main__":
    # Validación: FAO-56 Rev. 1, Ejemplo 4.2 (Uccle, 50°48'N, 100 m, 6 de julio)
    tmax, tmin, hrmax, hrmin, z, lat, J, n = 21.5, 12.3, 84, 63, 100, 50.8, 187, 9.25
    P = presion_atm(z); gam = gamma_psi(P); t = (tmax + tmin) / 2; d = pendiente(t)
    es = (e0(tmax) + e0(tmin)) / 2; ea = ea_hr(tmax, tmin, hrmax, hrmin)
    ra, N = ra_n(lat, J); rs = (0.25 + 0.50 * n / N) * ra
    rn, _, _ = radiacion_neta(rs, rso_elevacion(ra, z), tmax, tmin, ea)
    eto, rad, aer = eto_fao_pm(rn, 0.0, t, u2_desde_uz(10 / 3.6, 10), es, ea, d, gam)
    print(f"ETo = {eto:.2f} mm/día (FAO: 3.88); radiativo {rad:.2f}, aerodinámico {aer:.2f}")
```

**Erratas de la fuente detectadas durante la validación.** En el Ejemplo 4.2 de FAO-56 Rev. 1 (pp. 119–120):

- falta la división por 2 en la línea de $e_s$, aunque el resultado (1,997 kPa) es correcto;
- se usa $N$ = 16,3 h en el cociente $n/N$, aunque el renglón anterior da $N$ = 16,1 h.

El código usa $N$ = 16,10 h, el valor de la Ec. (2.12), y aun así reproduce 3,88 mm/día.

### 2.3.3 Protocolo para series con datos faltantes

1. **Clasificar cada día** según los datos que tiene: completo, sin $R_s$, sin humedad fiable, sin viento, o solo con $T_{\max}$ y $T_{\min}$.
2. **Determinar el clima del sitio** con el índice de aridez $AI$ (Recuadro 2.4 de FAO-56 Rev. 1) y fijar $a_T$ y la ecuación de $k_{Rs}$ que corresponde.
3. **Calcular los promedios de largo plazo** $TD_{\text{avg}}$, $u_{2,\text{avg}}$ y $HR_{\text{avg}}$ con datos del sitio o de una estación cercana de clima similar.
4. **Estimar lo que falta** con PMT: $R_s$ con la Ec. (2.22) recortada a $R_{so}$; $e_a$ con la Ec. (2.21); $u_2$ de una estación vecina, de un promedio regional o, como último recurso, 2 m/s.
5. **Calcular $ET_o$** con la Ec. (2.1) y marcar la procedencia de cada día.
6. **Si existe un período con datos completos**, calcular la $ET_o$ completa y la PMT en ese período y reportar el sesgo y la RMSE. Si el sesgo es sistemático, documentarlo; FAO-56 Rev. 1 muestra pendientes de regresión entre 0,93 y 1,00 en sus ejemplos (Fig. 3.12).
7. **Usar Hargreaves-Samani** solo como respaldo, verificado y, si hace falta, calibrado con la Ec. (2.24).

### 2.3.4 Ejemplo breve de invernadero (dentro del ámbito de FAO PPP 217)

Se trata de un invernadero de plástico en Almería, el día juliano $J$ = 100. La radiación solar exterior es de 20 MJ/(m²·día) y la transmisividad de la cubierta es $\tau$ = 0,60. Los datos son hipotéticos.

1. $R_o$ = 20 × 0,408 = 8,16 mm/día.
2. Como $J \le 220$: $ET_o$ = (0,288 + 0,0019 × 100) × 8,16 × 0,60 = 0,478 × 4,896 = 2,34 mm/día.

**Advertencia:** el mismo cálculo en un invernadero tropical de montaña, con otra cubierta y otro manejo, no está respaldado por la fuente. En ese caso se mide directamente (capítulo 12) o se recalibra el método.

---

## 2.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Calcular $e_s$ con la temperatura media | No linealidad de la Ec. (2.7) | $e_s$ y DPV subestimados, y $ET_o$ subestimada (−0,17 mm/día, −3,9 %, en el caso de la sección 2.5) | Usar siempre la Ec. (2.8) con $T_{\max}$ y $T_{\min}$ |
| Usar el viento medido a 10 m sin ajustar | Viento sobrestimado | Término aerodinámico sobrestimado | Ajustar con la Ec. (2.20) (factor 0,748 a 10 m) |
| $u_2$ muy bajo o nulo | Se ignora la convección libre | $ET_o$ subestimada en días calmos | Aplicar $u_2 \ge$ 0,5 m/s |
| $R_s/R_{so}$ > 1 | Reflexión en nubes o error del piranómetro | El factor de nubosidad supera su rango y $R_{nl}$ se sobrestima | Limitar $R_s/R_{so}$ a ≤ 1,0 |
| Piranómetro sucio o descalibrado | Deriva de $R_s$ | $R_n$ y $ET_o$ subestimadas de forma sistemática | Comparar con la envolvente de $R_{so}$ y corregir con un multiplicador |
| Sensor de humedad con deriva | $HR_{\max}$ persistentemente por debajo de 80–90 % en un entorno regado | $e_a$ subestimado, DPV sobrestimado y $ET_o$ sobrestimada | Recalibrar o sustituir por $e_a = e^{\circ}(T_{\min} - a_T)$ |
| Estación rodeada de terreno seco | Aridez local | $ET_o$ sobrestimada respecto de la referencia regada | Usar $T_{\text{dew}} = T_{\min} - a_T$ y evaluar las correcciones de aridez de FAO-56 Rev. 1, cap. 2 |
| Viento por defecto de 2 m/s en un sitio ventoso o calmo | Valor no representativo | Subestimación en sitios ventosos y sobrestimación en sitios calmos | Preferir estaciones vecinas o promedios regionales; marcar los días estimados |
| Hargreaves-Samani con $k_{Rs,HS}$ por defecto | No responde al viento ni a la humedad | Subestima con $u_2$ > 3 m/s y sobrestima con humedad alta | Preferir PMT; si se usa HS, calibrar con la Ec. (2.24) |
| Usar la $ET_o$ exterior para un invernadero | Radiación y viento interiores mucho menores | Demanda sobrestimada | Usar las ecuaciones de FAO PPP 217 solo en su ámbito; en otro caso, medir directamente |
| Confundir J o el signo de la latitud | Error en $R_a$ | $R_a$ de otra época o del otro hemisferio | Verificar contra las Tablas A2.6 y A2.7 del Anexo 2 de FAO-56 Rev. 1 |
| Latitudes mayores de 55° en invierno | Validez limitada de $R_a$ | Error en la radiación | Consultar las Smithsonian Tables, como indica la fuente |

---

## 2.5 Caso de estudio: $ET_o$ con datos completos, PMT y Hargreaves-Samani

### Planteamiento

Se dispone de una estación agrometeorológica sobre pasto regado, en clima húmedo, a 4,0°N de latitud y 1000 m de elevación. El día de cálculo es el 15 de febrero ($J$ = 46).

**Advertencia:** los datos son hipotéticos y se eligieron con fines didácticos. No describen una estación real.

| Variable | Valor |
|---|---|
| $T_{\max}$ / $T_{\min}$ | 29,0 °C / 18,0 °C |
| $HR_{\max}$ / $HR_{\min}$ | 92 % / 55 % |
| Viento medido a 10 m | 2,5 m/s |
| $R_s$ medida | 19,5 MJ/(m²·día) |
| Promedios de largo plazo: $TD_{\text{avg}}$, $u_{2,\text{avg}}$, $HR_{\text{avg}}$ | 10,5 °C; 1,6 m/s; 78 % |
| Índice de aridez | $AI$ ≥ 1,00 (húmedo), por lo que $a_T$ = 0 °C |

### Parte A — $ET_o$ con datos completos

**Paso A1. Parámetros.**

- $P = 101{,}3\,[(293 - 6{,}5)/293]^{5{,}26}$ = 90,02 kPa.
- $\gamma$ = 0,665 × 10⁻³ × 90,02 = 0,05987 kPa/°C.
- $T$ = (29,0 + 18,0)/2 = 23,5 °C.
- $\Delta$ = 0,1745 kPa/°C.

**Paso A2. Vapor.**

- $e^{\circ}(29{,}0)$ = 4,006 kPa y $e^{\circ}(18{,}0)$ = 2,064 kPa, de modo que $e_s$ = 3,035 kPa.
- $e_a$ = [2,064 × 0,92 + 4,006 × 0,55]/2 = 2,051 kPa.
- DPV = 0,984 kPa.

**Paso A3. Viento.** $u_2$ = 2,5 × 0,748 = 1,870 m/s.

**Paso A4. Radiación.**

- $R_a$ = 36,39 MJ/(m²·día) y $N$ = 11,87 h.
- $R_{so}$ = (0,75 + 0,02) × 36,39 = 28,02 MJ/(m²·día).
- $R_s/R_{so}$ = 0,696.
- $R_{ns}$ = 0,77 × 19,5 = 15,02 MJ/(m²·día).
- Para $R_{nl}$: $\sigma T_{\max,K}^4$ = 40,87 y $\sigma T_{\min,K}^4$ = 35,23 MJ/(m²·día), con media 38,05; $(0{,}34 - 0{,}14\sqrt{2{,}051})$ = 0,1395; $(1{,}35 \times 0{,}696 - 0{,}35)$ = 0,5895. Por tanto, $R_{nl}$ = 38,05 × 0,1395 × 0,5895 = 3,13 MJ/(m²·día).
- $R_n$ = 15,02 − 3,13 = 11,89 MJ/(m²·día), y $G$ = 0.

**Paso A5. $ET_o$.**

- $1 + 0{,}34\,u_2$ = 1,636.
- Término radiativo: 0,408 × 11,89 × 0,6405 = 3,11 mm/día.
- Término aerodinámico: 0,2198 × (900/296,5 × 1,870) × 0,984 = 0,2198 × 5,676 × 0,984 = 1,23 mm/día.
- **$ET_o$ = 4,33 mm/día.** El término radiativo aporta el 72 %, lo esperable en un clima húmedo con viento ligero a moderado.
- Verificación de plausibilidad: el valor está dentro del rango de 3–5 mm/día de la Tabla 1.2 para trópicos húmedos de temperatura moderada.

### Parte B — Enfoque PMT (solo $T_{\max}$ y $T_{\min}$)

Se supone que fallaron el piranómetro, el higrómetro y el anemómetro.

1. **Radiación.** $k_{Rs}$ con [FAO 3.54d] = 0,5191 − 0,0104 × 10,5 + 0,0188 × 1,6 − 0,0035 × 78 = 0,1670. Entonces $R_s$ = 0,1670 × $\sqrt{11}$ × 36,39 = 20,16 MJ/(m²·día), que es ≤ $R_{so}$ = 28,02. ✔
2. **Humedad.** $e_a = e^{\circ}(18{,}0 - 0)$ = 2,064 kPa (frente a 2,051 kPa medido).
3. **Viento.** $u_2$ = 2,0 m/s, el valor por defecto.
4. **Radiación neta.** $R_{nl}$ = 3,28 MJ/(m²·día) y $R_n$ = 0,77 × 20,16 − 3,28 = 12,24 MJ/(m²·día).
5. **Resultado.** **$ET_{o,\text{PMT}}$ = 4,45 mm/día**, con una diferencia de +0,12 mm/día (+2,7 %) respecto de la Parte A.

**Atribución del error.** Si en el PMT se usa el viento medido (1,87 m/s), la $ET_o$ baja a 4,41 mm/día. El resto de la diferencia viene sobre todo de la radiación estimada (20,16 frente a 19,5 MJ/(m²·día)). La humedad estimada aporta poco: con $R_s$ y $u_2$ medidos pero $e_a$ = 2,064 kPa, la $ET_o$ es 4,32 mm/día.

### Parte C — Hargreaves-Samani

- Con $k_{Rs,HS}$ por regresión [FAO 3.57d] = 0,370 − 0,0693 + 0,0203 − 0,1872 = 0,1338: $ET_{o,HS}$ = 0,0135 × 0,1338 × 3,317 × 41,3 × (36,39/2,45) = **3,68 mm/día**, es decir, −0,66 mm/día (−15 %).
- Con el valor por defecto $k_{Rs,HS}$ = 0,17: $ET_{o,HS}$ = **4,67 mm/día**, es decir, +0,34 mm/día (+7,8 %).

### Parte D — Error por usar la temperatura media para $e_s$

Con $e_s = e^{\circ}(23{,}5)$ = 2,896 kPa en lugar de 3,035 kPa, la $ET_o$ baja a 4,16 mm/día (−0,17 mm/día, −3,9 %). Así se confirma el sesgo que advierte FAO-56 Rev. 1.

### Interpretación

1. En este día, PMT reprodujo la $ET_o$ completa con +2,7 % de error. Hargreaves-Samani se desvió entre −15 % y +8 % según el $k_{Rs,HS}$ elegido. Esto ilustra por qué la fuente recomienda PMT. Un solo día no basta, sin embargo, para evaluar un método: la evaluación formal requiere una serie y las métricas del paso 6 de la sección 2.3.3.
2. El error más importante de PMT procede de la radiación. Si se dispone de horas de sol, la Ec. (2.13) usa información directa de la nubosidad de ese día. La Ec. (2.22), en cambio, la infiere de la amplitud térmica. Este es un argumento físico; FAO-56 Rev. 1 no da una comparación cuantitativa general entre ambas, por lo que la elección debe validarse con datos locales.
3. El sesgo por usar la temperatura media para $e_s$ (−3,9 %) es mayor que el error de PMT en este caso. Una fórmula mal aplicada puede pesar más que la falta de sensores.

```python
"""Caso 2.5 (datos hipotéticos). Requiere las funciones del módulo de la sección 2.3.2."""
import math
lat, z, J = 4.0, 1000, 46
tmax, tmin, hrmax, hrmin, uz, rs_med = 29.0, 18.0, 92, 55, 2.5, 19.5
td_avg, u2_avg, hr_avg = 10.5, 1.6, 78

P = presion_atm(z); gam = gamma_psi(P); t = (tmax + tmin) / 2; d = pendiente(t)
es = (e0(tmax) + e0(tmin)) / 2; ea = ea_hr(tmax, tmin, hrmax, hrmin)
u2 = u2_desde_uz(uz, 10); ra, N = ra_n(lat, J); rso = rso_elevacion(ra, z)

# A: datos completos
rn, _, _ = radiacion_neta(rs_med, rso, tmax, tmin, ea)
eto_a, rad, aer = eto_fao_pm(rn, 0, t, u2, es, ea, d, gam)

# B: PMT (solo temperaturas)
rs_e = min(krs_humedo(td_avg, u2_avg, hr_avg) * math.sqrt(tmax - tmin) * ra, rso)
ea_e = e0(tmin - 0.0)                                   # a_T = 0 en clima húmedo
rn_e, _, _ = radiacion_neta(rs_e, rso, tmax, tmin, ea_e)
eto_b, _, _ = eto_fao_pm(rn_e, 0, t, 2.0, es, ea_e, d, gam)

# C: Hargreaves-Samani
eto_c1 = eto_hs(tmax, tmin, ra, krs_hs_humedo(td_avg, u2_avg, hr_avg))
eto_c2 = eto_hs(tmax, tmin, ra, 0.17)

print(f"A completo: {eto_a:.2f} mm/día (radiativo {rad:.2f}, aerodinámico {aer:.2f})")
print(f"B PMT:      {eto_b:.2f} mm/día ({eto_b - eto_a:+.2f})")
print(f"C HS:       {eto_c1:.2f} (k por regresión) / {eto_c2:.2f} (k = 0,17) mm/día")
```

---

## 2.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué FAO-56 Rev. 1 define la $ET_o$ sobre una superficie hipotética y no sobre un lisímetro real de pasto?

*Criterio de verificación:* las características de la superficie de referencia no pueden reproducirse de forma consistente y exacta en un lisímetro (capítulo 1). Una definición hipotética permite comparar valores entre sitios y épocas, y que la $ET_o$ dependa solo del clima.

**A2.** En un valle árido y ventoso, ¿qué término de la Ec. (2.2) esperaría que domine y por qué? ¿Qué variable medida tendría entonces más peso en el error de la $ET_o$?

*Criterio de verificación:* el término aerodinámico, por el DPV alto y el viento. Las variables críticas son $u_2$ y la humedad ($e_a$), por lo que cobra importancia el control de $HR_{\max}$ y de la aridez de la estación.

**A3.** En una estación regada, el sensor de humedad registra $HR_{\max}$ entre 70 y 75 % durante todo un año, en un clima subhúmedo. ¿Qué concluye y qué hace?

*Criterio de verificación:* posible deriva o falla del sensor, porque en un entorno regado $HR_{\max}$ debería acercarse a 100 % y la fuente considera sospechosos los valores persistentes por debajo de 80–90 %. Hay que recalibrar o reemplazar el sensor, y mientras tanto usar $e_a = e^{\circ}(T_{\min} - a_T)$ con $a_T$ según el $AI$.

**A4.** Al graficar la $R_s$ diaria de un año frente a $R_{so}$, los días despejados quedan sistemáticamente un 10 % por debajo de la envolvente. Proponga la corrección.

*Criterio de verificación:* el patrón indica suciedad o descalibración del piranómetro. Se corrige multiplicando la serie por un factor derivado de los días despejados (cerca de 1/0,90) y se registra la corrección.

**A5.** Un técnico usa la ecuación de radiación de Almería en un invernadero de vidrio con calefacción en otro continente. ¿Es válido? Justifique.

*Criterio de verificación:* no. Las ecuaciones de FAO PPP 217 se calibraron y probaron en invernaderos de plástico sin calefacción de Almería. En otras condiciones hay que recalibrar o medir directamente.

### B. Problemas de cálculo

**B1.** Reproduzca el Ejemplo 4.2 de FAO-56 Rev. 1 con el código de la sección 2.3.2.

*Criterio de verificación:* $u_2$ = 2,078 m/s; $P$ = 100,1 kPa; $\Delta$ = 0,122 kPa/°C; $\gamma$ = 0,0666 kPa/°C; $e_s$ = 1,997 kPa; $e_a$ = 1,409 kPa; $R_a$ = 41,09 MJ/(m²·día); $R_s$ = 22,07; $R_{so}$ = 30,90; $R_n$ = 13,28 o 13,29; **$ET_o$ = 3,88 mm/día**. La diferencia con la fuente debe ser menor que 0,1 mm/día.

**B2.** Con los datos de la Parte A de la sección 2.5, recalcule la $ET_o$ con un viento medido a 10 m de 5,0 m/s. Calcule la nueva fracción del término aerodinámico.

*Criterio de verificación:* $u_2$ = 3,74 m/s; **$ET_o$ = 4,88 mm/día**. La fracción aerodinámica sube del 28 % al 44 %. Hay que reportar ambos términos.

**B3.** Para el caso 2.5, calcule $R_{so}$ con la forma $K_B + K_D$ (Ec. 2.15, $K_t$ = 1,0) y repita la Parte A. ¿Cuánto cambia la $ET_o$?

*Criterio de verificación:* $R_{so}$ = 26,62 MJ/(m²·día), menor que 28,02, de modo que $R_s/R_{so}$ = 0,733. $R_{nl}$ sube de 3,13 a 3,39 MJ/(m²·día) y la **$ET_o$ baja a 4,27 mm/día** (−0,07). La respuesta debe explicar el signo: con un cielo que parece más despejado, se pierde más onda larga.

**B4.** Una estación semiárida ($AI$ = 0,35) tiene $T_{\min}$ = 14 °C y no tiene datos de humedad. Calcule $e_a$ con los extremos del rango de $a_T$.

*Criterio de verificación:* $a_T$ entre 1 y 2 °C, por lo que $e_a = e^{\circ}(13)$ = 1,498 kPa o $e^{\circ}(12)$ = 1,403 kPa. Hay que justificar la elección según la aridez del entorno inmediato de la estación.

**B5.** Para un invernadero de plástico en Almería con $J$ = 250, radiación exterior de 18 MJ/(m²·día) y $\tau$ = 0,45 (blanqueo de primavera tardía o principios de otoño, según FAO PPP 217), calcule la $ET_o$ interior.

*Criterio de verificación:* $R_o$ = 7,344 mm/día; como $J$ > 220, el coeficiente es 1,339 − 0,00288 × 250 = 0,619; $ET_o$ = 0,619 × 7,344 × 0,45 = **2,05 mm/día**.

---

## 2.7 Resumen de estado

1. La $ET_o$ se calcula con la ecuación FAO Penman-Monteith [FAO 2.4] para un pasto hipotético de 0,12 m, $r_s$ = 70 s/m y albedo 0,23. Es la suma de un término radiativo y uno aerodinámico, ponderados por $\Delta$, $\gamma$ y $u_2$.
2. Reglas críticas: $e_s$ con $T_{\max}$ y $T_{\min}$ (nunca con la media), $R_s/R_{so} \le 1$, $u_2 \ge$ 0,5 m/s ajustado a 2 m, y $G \approx 0$ en paso diario. El código del capítulo reproduce el Ejemplo 4.2 de la fuente (3,88 mm/día).
3. Con solo $T_{\max}$ y $T_{\min}$, el enfoque PMT ($R_s$ por $k_{Rs}$, $T_{\text{dew}} = T_{\min} - a_T$, viento regional o 2 m/s) es preferible a Hargreaves-Samani, que debe calibrarse localmente.
4. El control de calidad (envolvente de $R_{so}$ y $HR_{\max}$ cercana a 100 %) es obligatorio. Dentro de invernaderos solo valen ecuaciones calibradas para ese ambiente (FAO PPP 217, Almería).
5. El capítulo 3 convierte esta $ET_o$ en la evapotranspiración del cultivo con coeficientes de cultivo simples y duales, $ET_c = K_c\,ET_o$ y $K_c = K_{cb} + K_e$, acotados por $K_{c,\max}$.
