# Capítulo 6 — Curvas de retención hídrica y el modelo de van Genuchten

**Módulo 2 — Física del medio poroso, densidad aparente y retención hídrica**

**Prerrequisitos:**

- **Capítulo 5:** $\theta = U D_s/\rho_w$, porosidad total $\phi$ e incertidumbre según la GUM.
- **Capítulo 4:** TAW y $D_r$, que se calcularon con los valores $\theta_{FC}$ = 0,25 y $\theta_{WP}$ = 0,12 m³/m³ tomados como dados.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **VG80** | van Genuchten, M. Th. (1980). A closed-form equation for predicting the hydraulic conductivity of unsaturated soils. *Soil Science Society of America Journal*, 44, 892–898. https://doi.org/10.2136/sssaj1980.03615995004400050002x | `fuentes/vanGenuchten_1980_SSSAJ.pdf`, reimpresión de USDA-ARS. Página de la revista = página del PDF + 890. |
| **RETC** | van Genuchten, M. Th., Leij, F. J. y Yates, S. R. (1991). *The RETC code for quantifying the hydraulic functions of unsaturated soils*. EPA/600/2-91/065. U.S. EPA y USDA-ARS. | `fuentes/EPA_RETC_vanGenuchten_1991.pdf`. Página del informe = página del PDF − 12. |
| **NEH 652** | USDA-NRCS (1997). *National Engineering Handbook, Part 652: Irrigation Guide*, cap. 2 "Soils" (210-vi-NEH). | `fuentes/USDA_NRCS_NEH652_IrrigationGuide.pdf`, pp. 2–4, 2–5 y 2–9 (páginas 19, 20 y 24 del PDF). |
| **F1** | FAO-56 Rev. 1 (2025). | Tabla 7.5 (p. 233, página 270 del PDF) y Ec. 8.3 (p. 256). |
| **GUM** | JCGM 100:2008. | Secciones 5.1.2 y 6.3.3; Tabla G.2. |

VG80 y RETC son PDF escaneados sin capa de texto. Todas las ecuaciones y tablas que se citan aquí se leyeron directamente en la imagen de la página.

**Fuentes nuevas y alcance:**

- VG80, RETC y NEH 652 se buscaron con `exa` y se descargaron con `curl -L` el 28-nov-2026.
- No se incorporó Rosetta (Schaap *et al.*, 2001), porque no está disponible en acceso abierto.
- El papel de "parámetros típicos por textura" lo cumplen las Tablas 3 y 4 de RETC: Rawls *et al.* (1982) y Carsel y Parrish (1988).
- Este capítulo no usa ningún valor de Rosetta.

**Método de verificación.** El módulo Python de la sección 6.3.3 reproduce:

- el ejemplo gráfico de VG80 (Fig. 1 y p. 895);
- las restricciones $m = 1 - 1/n$ y $m = 1 - 2/n$ de la Tabla 1 de RETC;
- la ecuación de la pendiente (VG80, Ec. 23), comparada con una derivada numérica.

Además, se comprobó que el ajuste no lineal converge al mismo mínimo desde cuatro estimaciones iniciales distintas, como recomienda RETC (p. 39). La incertidumbre por propagación lineal se contrastó con Monte Carlo (20 000 muestras).

---

## 6.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Interpretar la curva $\theta(h)$**, es decir, la humedad volumétrica en función de la succión: la meseta cercana a la saturación, el punto de inflexión, la pendiente y la cola seca. También podrá convertir la succión entre kPa, bar y cm de columna de agua. Se verifica con los problemas B1 y B5.
2. **Evaluar el modelo de van Genuchten** con $m = 1 - 1/n$, su inversa $h(\theta)$ y su pendiente $C_w(h)$, y reproducir el método gráfico de VG80. Se verifica con el problema B2.
3. **Ajustar $\theta_r$, $\theta_s$, $\alpha$ y $n$** a pares medidos $(h_i, \theta_i)$ por mínimos cuadrados no lineales. Además, interpretar los errores típicos, los intervalos de confianza y la matriz de correlación de los parámetros. Se verifica con el caso de la sección 6.5 y con A3.
4. **Obtener $\theta_{FC}$ y $\theta_{WP}$** de la curva ajustada, con los criterios de NEH 652 (−10 o −33 kPa y −1500 kPa), y propagar su incertidumbre hasta TAW. Se verifica con el caso de la sección 6.5 y con B3.
5. **Comparar** esos valores con la Tabla 7.5 de FAO-56 y con los parámetros medios por textura de RETC, y explicar por qué difieren. Se verifica con A2 y B1.

### Alcance

- **Incluye:**
  - el modelo de retención de van Genuchten y su relación con el de Brooks y Corey;
  - el ajuste por mínimos cuadrados según RETC;
  - los criterios de capacidad de campo y punto de marchitez;
  - la incertidumbre del ajuste.
- **No incluye:**
  - la conductividad hidráulica no saturada $K(h)$ de Mualem o Burdine (VG80, Ecs. 8 y 9; RETC, secciones 2.2 y 2.3), que solo se menciona;
  - la histéresis entre humedecimiento y secado;
  - los suelos con porosidad bimodal;
  - la medición de $h$ con tensiómetros o placas de presión;
  - el efecto de $D_s$ sobre la curva y la retención en sustratos (capítulo 7).

---

## 6.2 Fundamento físico y matemático

### 6.2.1 Succión, altura de presión y unidades

El agua del suelo no saturado está retenida por fuerzas capilares y de adsorción. Su estado energético se expresa como altura de presión $h$, de dimensión L.

**Convención de signo.** RETC (p. 5) toma $h$ **positiva** en suelo no saturado, es decir, $h$ representa la succión. VG80 (p. 892) adopta la misma convención "para simplificar la notación". Este capítulo la sigue.

**Conversión entre presión y altura:**

$$
h = \frac{|\psi_m|}{\rho_w\,g}
\tag{6.1}
$$

donde:

- $|\psi_m|$ es la succión, valor absoluto del potencial mátrico $\psi_m$ (negativo en suelo no saturado), en Pa;
- $\rho_w$ es la densidad del agua, 1000 kg/m³;
- $g$ es la gravedad estándar, 9,80665 m/s².

Con estos valores, **1 kPa equivale a 10,197 cm** de columna de agua. Por tanto:

- 10 kPa → 102 cm;
- 33 kPa → 336,5 cm;
- 1500 kPa → 15 296 cm (153 m).

**Notación del índice maestro.** El índice expresa $h$ en m y $\alpha$ en 1/m. Las fuentes (VG80, RETC) usan cm y 1/cm, y este capítulo conserva esas unidades para poder cotejar los valores con las fuentes directamente. La conversión es inmediata: $h$[m] = $h$[cm]/100 y $\alpha$[1/m] = 100 $\alpha$[1/cm].

**Unidades de NEH 652.** El manual usa indistintamente bar y atmósfera: 1 bar = 100 kPa y 1 atm = 101,325 kPa. La diferencia, de 1,3 %, es despreciable frente a la incertidumbre del ajuste. Este libro toma 1 bar = 100 kPa.

### 6.2.2 Saturación efectiva

RETC, Ec. 6:

$$
S_e = \frac{\theta - \theta_r}{\theta_s - \theta_r}, \qquad 0 \le S_e \le 1
\tag{6.2}
$$

donde:

- $\theta_s$ es la humedad de saturación, en m³/m³;
- $\theta_r$ es la humedad residual, en m³/m³.

**Qué significan $\theta_r$ y $\theta_s$ (RETC, p. 5):**

- **$\theta_r$** se define formalmente como la humedad a la que $d\theta/dh$ y $K$ tienden a cero cuando $h$ crece. Es un parámetro **extrapolado** y puede no coincidir con la humedad mínima real del suelo.
- **$\theta_s$** no debe confundirse con la porosidad total: en suelos de campo suele ser entre un 5 y un 10 % menor, por el aire atrapado o disuelto.
- Ambos se consideran "constantes esencialmente empíricas... sin mucho significado físico".

### 6.2.3 El modelo de van Genuchten

VG80, Ecs. 21 y 22; RETC, Ec. 7:

$$
\theta(h) = \theta_r + \frac{\theta_s - \theta_r}{\left[1 + (\alpha h)^n\right]^m}, \qquad m = 1 - \frac{1}{n}
\tag{6.3}
$$

donde:

- **$\alpha$** (1/cm) es un parámetro de escala. Su inverso se relaciona con la succión de entrada de aire.
- **$n$** (adimensional, $n$ > 1) controla la pendiente. Cuanto mayor es $n$, más estrecha es la distribución de tamaños de poro y más abrupta la curva.
- **$m$** está ligado a $n$ por la restricción de Mualem.

**Por qué la restricción $m = 1 - 1/n$.** Es la que permite obtener una expresión cerrada de la conductividad relativa con el modelo de Mualem (VG80, Ec. 8). RETC (p. 39) la recomienda porque es "la que menos compromete la exactitud del ajuste" en suelos de campo. Con ella, la curva tiene **4 parámetros independientes**: $\theta_r$, $\theta_s$, $\alpha$ y $n$.

**Caso límite de Brooks y Corey.** El modelo de Brooks y Corey (RETC, Ec. 4) es

$$
\theta = \theta_r + (\theta_s - \theta_r)\,(\alpha h)^{-\lambda} \quad \text{para } \alpha h > 1,
$$

con $\theta = \theta_s$ en el resto. Es el límite de la Ec. (6.3) cuando $n \to \infty$ con $\lambda = mn$ constante (RETC, p. 6).

Brooks y Corey presenta una discontinuidad de pendiente en la entrada de aire, $h_a = 1/\alpha$. Van Genuchten la elimina, y por eso describe mejor la zona cercana a la saturación en suelos de textura fina (RETC, pp. 5–6).

### 6.2.4 Inversa y pendiente de la curva

**Inversa** (VG80, Ec. 24). Da la succión que corresponde a una humedad medida:

$$
h(\theta) = \frac{1}{\alpha}\left(S_e^{-1/m} - 1\right)^{1/n}
\tag{6.4}
$$

**Capacidad hídrica.** Es la pendiente de la curva (VG80, Ec. 23, en valor absoluto):

$$
C_w(h) = \left|\frac{d\theta}{dh}\right| = \frac{\alpha\,m\,(\theta_s - \theta_r)}{1 - m}\,S_e^{1/m}\left(1 - S_e^{1/m}\right)^m
\tag{6.5}
$$

donde $C_w$ está en 1/cm.

$C_w(h)$ indica cuánta agua se libera por cada unidad de aumento de la succión. Dos consecuencias prácticas para el sensado:

- Donde $C_w$ es grande, pequeños errores en $h$ apenas afectan a $\theta$, pero el suelo libera mucha agua con poco cambio de succión.
- Donde $C_w$ es pequeña (cola seca), un sensor de $\theta$ distingue mal estados de succión muy distintos.

### 6.2.5 Punto de inflexión y método gráfico de VG80

El punto $P$ se sitúa a mitad de camino entre $\theta_r$ y $\theta_s$, es decir, en $S_e$ = 1/2 (VG80, Ecs. 29a, 29b y 30):

$$
\theta_P = \frac{\theta_s + \theta_r}{2}, \qquad
h_P = \frac{1}{\alpha}\left(2^{1/m} - 1\right)^{1-m}, \qquad
S_P = 1{,}151\,\frac{m}{1-m}\left(1 - 2^{-1/m}\right)
\tag{6.6}
$$

donde $S_P$ es la pendiente adimensional $\left|d\theta/d\log_{10} h\right|/(\theta_s - \theta_r)$ en $P$.

**Inversión empírica** (VG80, Ec. 31). Obtiene $m$ a partir de una $S_P$ leída en una gráfica semilogarítmica:

$$
m = \begin{cases} 1 - \exp(-0{,}8\,S_P) & 0 < S_P \le 1 \\[4pt] 1 - \dfrac{0{,}5755}{S_P} + \dfrac{0{,}1}{S_P^2} + \dfrac{0{,}025}{S_P^3} & S_P > 1 \end{cases}
\tag{6.7}
$$

Con $m$ se obtiene $n = 1/(1 - m)$, y $\alpha$ se despeja de $h_P$. VG80 (p. 895) propone este método para obtener estimaciones iniciales. Para la estimación definitiva prefiere los mínimos cuadrados, porque usan toda la curva medida.

### 6.2.6 Estimación de parámetros por mínimos cuadrados no lineales

**Función objetivo.** RETC minimiza la suma de cuadrados de los residuos (Ec. 58):

$$
O(\mathbf{b}) = \sum_{i=1}^{N}\left\{w_i\left[\theta_i - \hat{\theta}_i(\mathbf{b})\right]\right\}^2
\tag{6.8}
$$

donde:

- $\mathbf{b} = (\theta_r, \theta_s, \alpha, n)$ es el vector de parámetros;
- $\theta_i$ es la humedad observada y $\hat{\theta}_i$ la ajustada;
- $w_i$ son pesos. Con $w_i$ = 1 el método se reduce a mínimos cuadrados ordinarios, apropiados si los errores son normales, de varianza constante y no correlacionados (RETC, p. 35).

RETC usa el método de Marquardt y declara la bondad del ajuste con la SSQ y con $r^2$ entre valores observados y ajustados (Ec. 61).

**Errores típicos de los parámetros.** RETC (p. 38) informa los errores típicos $s(b_j)$, el estadístico $T = b_j/s(b_j)$ (Ec. 62) y los límites de confianza del 95 %. Este libro los calcula con la aproximación lineal estándar:

$$
\mathrm{cov}(\mathbf{b}) \approx s^2\left(\mathbf{J}^\mathsf{T}\mathbf{J}\right)^{-1}, \qquad s^2 = \frac{O(\mathbf{b})}{N - k}, \qquad
\text{IC}_{95} = b_j \pm t_{95}(N-k)\,s(b_j)
\tag{6.9}
$$

donde:

- $\mathbf{J}$ es la matriz jacobiana de los residuos respecto de los $k$ parámetros libres;
- $N - k$ son los grados de libertad;
- $t_{95}$ sale de la Tabla G.2 de la GUM.

**Criterio editorial.** La Ec. (6.9) es la formulación habitual de la regresión no lineal. RETC remite a Daniel y Wood (1971), que no está en las fuentes.

**Incertidumbre de una predicción.** La incertidumbre de $\theta(h)$ en un punto, y la de TAW, se obtienen propagando $\mathrm{cov}(\mathbf{b})$ con la ley de la GUM (5.1.2) en forma matricial: $u^2 = \mathbf{g}^\mathsf{T}\,\mathrm{cov}(\mathbf{b})\,\mathbf{g}$, donde $\mathbf{g}$ es el gradiente de la magnitud respecto de los parámetros. Esta forma incluye las correlaciones entre parámetros, que la Ec. (5.12) del capítulo 5 no contemplaba.

**Recomendaciones prácticas de RETC (pp. 37–39):**

1. **Datos:** bastan de 6 a 10 puntos bien distribuidos en un amplio rango de humedades. Unos pocos datos mal distribuidos producen problemas de unicidad e intervalos de confianza grandes.
2. **Correlación:** revisar la matriz de correlación entre parámetros. Si la correlación entre dos parámetros supera 0,98–0,99, fijar uno de ellos.
3. **Parámetros fijos:** fijar $\theta_r$ (por ejemplo, en cero) es "especialmente apropiado" cuando hay pocos datos a succiones altas.
4. **$\theta_s$ en suelos inalterados:** en datos de campo, a menudo es mejor no fijar $\theta_s$ en la humedad "saturada" medida.
5. **Estimaciones iniciales:** repetir el ajuste con estimaciones iniciales distintas para comprobar que se alcanza el mismo mínimo global.

### 6.2.7 Capacidad de campo y punto de marchitez

**Definiciones de FAO-56** (p. 256):

- La **capacidad de campo** es el agua que un suelo bien drenado retiene contra la gravedad, o la que queda cuando el drenaje descendente "ha disminuido notablemente".
- El **punto de marchitez** es la humedad a la que las plantas se marchitan de forma permanente.

FAO-56 **no asigna una succión** a ninguno de los dos.

**Criterio de laboratorio de NEH 652** (pp. 2–4, 2–5 y Fig. 2–1, p. 2–9):

| Textura | Capacidad de campo | Punto de marchitez permanente |
|---|---|---|
| Gruesa (arenosa) | 0,1 bar = 10 kPa | 15 bar = 1500 kPa |
| Media y fina | 1/3 bar ≈ 33 kPa | 15 bar = 1500 kPa |

El manual advierte que el punto de marchitez "no corresponde a una tensión única de 15 atmósferas para todas las plantas y suelos". También señala que algunos suelos volcánicos y orgánicos retienen volúmenes importantes de agua por debajo de 0,1 bar.

**Valores derivados de la curva:**

$$
\theta_{FC} = \theta(h_{FC}), \qquad \theta_{WP} = \theta(15\,296\ \text{cm}), \qquad TAW = 1000\,(\theta_{FC} - \theta_{WP})\,Z_r
\tag{6.10}
$$

donde $h_{FC}$ = 102 cm en suelos gruesos y 336,5 cm en suelos medios y finos. TAW es la Ec. 8.3 de FAO-56 (Ec. 4.1 del capítulo 4), en mm.

VG80 (p. 894) sitúa el punto de marchitez en $h$ = 15 000 cm, unos 1471 kPa. En el suelo del caso de la sección 6.5 la diferencia con 15 296 cm es de 0,0004 m³/m³, despreciable.

### 6.2.8 Parámetros típicos por textura y comparación con FAO-56

RETC (p. 40) ofrece dos tablas de valores medios por clase textural USDA, destinadas a dar **estimaciones iniciales** del ajuste:

- **Tabla 3** (Rawls *et al.*, 1982): convertida desde Brooks y Corey con $\alpha = 1/h_a$, $n = \lambda + 1$ y $\theta_s$ igual a la porosidad efectiva.
- **Tabla 4** (Carsel y Parrish, 1988): incluye la clase limo.

**Parámetros de Carsel y Parrish** (RETC, Tabla 4, p. 41), con $\theta_{FC}$ y $\theta_{WP}$ calculados con la Ec. (6.3):

| Textura | $\theta_r$ (m³/m³) | $\theta_s$ (m³/m³) | $\alpha$ (1/cm) | $n$ | $K_s$ (cm/d) | $\theta$(10 kPa) | $\theta$(33 kPa) | $\theta$(1500 kPa) |
|---|---|---|---|---|---|---|---|---|
| Arena | 0,045 | 0,43 | 0,145 | 2,68 | 712,8 | 0,049 | 0,046 | 0,045 |
| Arena franca | 0,057 | 0,41 | 0,124 | 2,28 | 350,2 | 0,071 | 0,060 | 0,057 |
| Franco arenoso | 0,065 | 0,41 | 0,075 | 1,89 | 106,1 | 0,121 | 0,084 | 0,066 |
| Franco | 0,078 | 0,43 | 0,036 | 1,56 | 24,96 | 0,241 | 0,164 | 0,088 |
| Limo | 0,034 | 0,46 | 0,016 | 1,37 | 6,00 | 0,352 | 0,257 | 0,090 |
| Franco limoso | 0,067 | 0,45 | 0,020 | 1,41 | 10,80 | 0,328 | 0,239 | 0,104 |
| Franco arcillo arenoso | 0,100 | 0,39 | 0,059 | 1,48 | 31,44 | 0,220 | 0,169 | 0,111 |
| Franco arcilloso | 0,095 | 0,41 | 0,019 | 1,31 | 6,24 | 0,331 | 0,269 | 0,149 |
| Franco arcillo limoso | 0,089 | 0,43 | 0,010 | 1,23 | 1,68 | 0,388 | 0,337 | 0,196 |
| Arcillo arenoso | 0,100 | 0,38 | 0,027 | 1,23 | 2,88 | 0,312 | 0,267 | 0,170 |
| Arcillo limoso | 0,070 | 0,36 | 0,005 | 1,09 | 0,48 | 0,351 | 0,337 | 0,266 |
| Arcilla | 0,068 | 0,38 | 0,008 | 1,09 | 4,80 | 0,365 | 0,347 | 0,270 |

**Comparación con FAO-56** (Tabla 7.5). Se toma como capacidad de campo 10 kPa para las texturas gruesas y 33 kPa para las demás. Rawls se calculó con los parámetros de la Tabla 3 de RETC.

| Textura | $\theta_{FC}$ FAO-56 | $\theta_{FC}$ Carsel y Parrish | $\theta_{FC}$ Rawls | $\theta_{WP}$ FAO-56 | $\theta_{WP}$ Carsel y Parrish | $\theta_{WP}$ Rawls |
|---|---|---|---|---|---|---|
| Arena (10 kPa) | 0,07–0,17 | **0,049** | 0,103 | 0,02–0,07 | 0,045 | 0,024 |
| Franco (33 kPa) | 0,20–0,30 | **0,164** | 0,219 | 0,07–0,17 | 0,088 | 0,110 |
| Franco limoso (33 kPa) | 0,22–0,36 | 0,239 | 0,275 | 0,09–0,21 | 0,104 | 0,132 |
| Arcilla (33 kPa) | 0,32–0,40 | 0,347 | 0,309 | 0,20–0,24 | **0,270** | 0,224 |

Las celdas en negrita caen fuera del rango de FAO-56.

**Lectura de la comparación (criterio editorial).** Los parámetros medios por clase no deben usarse para obtener $\theta_{FC}$ y $\theta_{WP}$ de un suelo concreto, por tres razones:

1. **Son medias de parámetros, no de curvas.** La Tabla 3 usa medias geométricas de $\alpha$ y $n$ (RETC, p. 40). Como el modelo es no lineal, evaluarlo con los parámetros medios no da la curva media de la clase.
2. **Dos tablas de la misma fuente no coinciden.** En el franco, Carsel y Parrish dan $\theta_{FC}$ = 0,164 y Rawls 0,219.
3. **Sirven para lo que dice RETC:** como estimaciones iniciales del ajuste.

---

## 6.3 Implementación práctica

### 6.3.1 Diseño de la medición de la curva

1. **Muestras.** Usar cilindros inalterados, tomados según el capítulo 5, con $D_s$ conocida. La estructura condiciona la parte húmeda de la curva.
2. **Puntos de succión.** Elegir de 6 a 10 succiones repartidas en escala logarítmica, desde la saturación hasta 1500 kPa (RETC, p. 37). Por ejemplo: 0, 1, 3, 6, 10, 33, 100, 300 y 1500 kPa. Hacen falta **al menos dos puntos por encima de 100 kPa**, o $\theta_r$ y $\theta_{WP}$ quedarán mal definidos (sección 6.5, paso 5).
3. **Medida de $\theta$ en cada punto.** Pesar la muestra en equilibrio y, al final, secarla a 105 °C (capítulo 5). Así se obtiene $\theta_i = U_i\,D_s/\rho_w$.
4. **Ajuste.**
   - Partir de la fila de la Tabla 4 de RETC que corresponda a la textura.
   - Ajustar los 4 parámetros con $m = 1 - 1/n$ y $w_i$ = 1.
   - Revisar los residuos, el $r^2$, los intervalos de confianza y la matriz de correlación.
5. **Diagnóstico.**
   - Si $|\rho(\theta_r, n)|$ > 0,98, o si el intervalo de confianza de $\theta_r$ incluye valores negativos, fijar $\theta_r$ y repetir el ajuste (RETC, pp. 38–39).
   - Repetir el ajuste desde al menos tres estimaciones iniciales distintas.
6. **Resultados.** Calcular $\theta_{FC}$, $\theta_{WP}$ y TAW con la Ec. (6.10), y su incertidumbre con la Ec. (6.9) y la ley de propagación de la GUM.

### 6.3.2 Por qué no basta con dos puntos

Medir solo $\theta$ a 33 y a 1500 kPa da $\theta_{FC}$ y $\theta_{WP}$, pero no la forma de la curva. Sin la curva no se puede:

- convertir la lectura de un sensor de $\theta$ en la succión que siente la raíz;
- evaluar $C_w(h)$ ni identificar la zona de baja sensibilidad;
- estimar la incertidumbre de los valores interpolados.

### 6.3.3 Implementación en Python y validación

Requiere `numpy` y `scipy`. El solver `least_squares` con el método `trf` y cotas sustituye al método de Marquardt de RETC: los dos minimizan la Ec. (6.8).

```python
"""Curva de retención de van Genuchten y ajuste no lineal (capítulo 6)."""
import math
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import t as t_student

G0, RHO_W = 9.80665, 1000.0                   # m/s2, kg/m3
CM_POR_KPA = 1000.0 / (RHO_W * G0) * 100.0    # Ec. 6.1: 10,197 cm por kPa
NOMBRES = ["theta_r", "theta_s", "alpha", "n"]

def kpa_a_cm(p_kpa):
    """Succión en kPa (positiva) a altura de presión h en cm (positiva)."""
    return np.asarray(p_kpa, float) * CM_POR_KPA

def vg_theta(h_cm, tr, ts, alpha, n):
    """Ec. 6.3 (VG80 Ec. 21; RETC Ec. 7) con m = 1 - 1/n; alpha en 1/cm."""
    m = 1.0 - 1.0 / n
    return tr + (ts - tr) / (1.0 + (alpha * np.asarray(h_cm, float)) ** n) ** m

def vg_h(theta, tr, ts, alpha, n):
    """Ec. 6.4 (VG80 Ec. 24): inversa h(theta), cm."""
    m = 1.0 - 1.0 / n
    se = (theta - tr) / (ts - tr)
    return (se ** (-1.0 / m) - 1.0) ** (1.0 / n) / alpha

def vg_capacidad(h_cm, tr, ts, alpha, n):
    """Ec. 6.5 (VG80 Ec. 23): C(h) = |dtheta/dh|, 1/cm."""
    m = 1.0 - 1.0 / n
    s = ((vg_theta(h_cm, tr, ts, alpha, n) - tr) / (ts - tr)) ** (1.0 / m)
    return alpha * m * (ts - tr) / (1.0 - m) * s * (1.0 - s) ** m

def punto_inflexion(tr, ts, alpha, n):
    """Ec. 6.6 (VG80 Ecs. 29a, 29b, 30): theta_P, h_P (cm), S_P."""
    m = 1.0 - 1.0 / n
    return ((ts + tr) / 2.0, (2.0 ** (1.0 / m) - 1.0) ** (1.0 - m) / alpha,
            1.151 * m / (1.0 - m) * (1.0 - 2.0 ** (-1.0 / m)))

def m_desde_sp(sp):
    """Ec. 6.7 (VG80 Ec. 31)."""
    if sp <= 1.0:
        return 1.0 - math.exp(-0.8 * sp)
    return 1.0 - 0.5755 / sp + 0.1 / sp ** 2 + 0.025 / sp ** 3

def ajustar_vg(h_cm, theta_obs, p0, fijar_tr=None):
    """Ecs. 6.8 y 6.9: mínimos cuadrados no lineales con w_i = 1."""
    h, y = np.asarray(h_cm, float), np.asarray(theta_obs, float)
    libres = [i for i in range(4) if not (i == 0 and fijar_tr is not None)]
    lo, hi = np.array([0.0, 0.2, 1e-5, 1.01]), np.array([0.3, 0.7, 1.0, 10.0])

    def completa(q):
        p = np.array(p0, float)
        if fijar_tr is not None:
            p[0] = fijar_tr
        p[libres] = q
        return p

    sol = least_squares(lambda q: vg_theta(h, *completa(q)) - y, np.array(p0, float)[libres],
                        bounds=(lo[libres], hi[libres]), x_scale="jac",
                        xtol=1e-12, ftol=1e-12, gtol=1e-12)
    p, r = completa(sol.x), sol.fun
    ssq, gl = float(r @ r), y.size - len(libres)
    cov = np.linalg.inv(sol.jac.T @ sol.jac) * ssq / gl
    ee = np.sqrt(np.diag(cov))
    t95 = t_student.ppf(0.975, gl)
    return {"p": dict(zip(NOMBRES, p)), "libres": [NOMBRES[i] for i in libres],
            "ee": ee, "t95": t95, "gl": gl, "ssq": ssq, "cov": cov,
            "corr": cov / np.outer(ee, ee),
            "r2": np.corrcoef(y, y + r)[0, 1] ** 2,      # RETC Ec. 61 con w_i = 1
            "rmse": math.sqrt(ssq / y.size)}

def u_funcion(f, res, eps=1e-7):
    """GUM 5.1.2 en forma matricial: u^2 = g' cov g, con g por diferencias centrales."""
    p = np.array([res["p"][k] for k in NOMBRES])
    g = []
    for k in res["libres"]:
        i = NOMBRES.index(k); d = np.zeros(4); d[i] = eps * max(abs(p[i]), 1e-3)
        g.append((f(p + d) - f(p - d)) / (2 * d[i]))
    g = np.array(g)
    return math.sqrt(g @ res["cov"] @ g)

if __name__ == "__main__":
    # 1) VG80, Fig. 1 y p. 895: theta_r = 0,10; theta_s = 0,50; alpha = 0,005 1/cm; n = 2
    tp, hp, sp = punto_inflexion(0.10, 0.50, 0.005, 2.0)
    print(round(tp, 2), round(hp, 1), round(math.log10(hp), 2), round(sp, 3), round(m_desde_sp(0.85), 3))
    # 2) Ec. 6.5 frente a derivada numérica
    p = (0.10, 0.50, 0.005, 2.0); dh = 1e-3
    print(f"{(vg_theta(hp - dh, *p) - vg_theta(hp + dh, *p)) / (2 * dh):.6e}  {vg_capacidad(hp, *p):.6e}")
    # 3) Restricciones de RETC, Tabla 1 (m entre paréntesis)
    print([round(1 - 1 / n, 3) for n in (3.59, 5.05)], [round(1 - 2 / n, 3) for n in (3.98, 4.51)])
    # 4) Errata de VG80 p. 896 (arenisca Hygiene): ¿qué alpha da h_P cerca de 125 cm?
    print(round(punto_inflexion(0.153, 0.250, 0.0079, 10.4)[1], 1),
          round(punto_inflexion(0.153, 0.250, 0.079, 10.4)[1], 1))
    # 5) Carsel y Parrish, franco: theta a 33 y 1500 kPa
    print([round(float(vg_theta(kpa_a_cm(x), 0.078, 0.43, 0.036, 1.56)), 3) for x in (33, 1500)])
```

**Resultados de la validación:**

| Comprobación | Fuente | Este código | Estado |
|---|---|---|---|
| VG80, Fig. 1: $\theta_P$ | 0,30 (a mitad entre 0,10 y 0,50) | 0,30 | ✔ |
| VG80, p. 895: $\log_{10} h_P$ | ≈ 2,55 (lectura gráfica), $h_P$ ≈ 355 cm | 2,54; $h_P$ = 346,4 cm | ✔ (lectura gráfica) |
| VG80, p. 895: $S_P$ | ≈ 0,85 | 0,863 | ✔ |
| VG80, Ec. 31 con $S_P$ = 0,85 | $m$ ≈ 0,5 | 0,493 | ✔ |
| VG80, Ec. 23 frente a la derivada numérica en $h_P$ | Coincidencia | 4,3303 × 10⁻⁴ en ambos casos (1/cm) | ✔ |
| RETC, Tabla 1: $m = 1 - 1/n$ (Touchet, G.E. n.º 2) | 0,721; 0,802 | 0,721; 0,802 | ✔ |
| RETC, Tabla 1: $m = 1 - 2/n$ (Touchet, G.E. n.º 2) | 0,497; 0,557 | 0,497; 0,557 | ✔ |
| VG80, p. 896: arenisca Hygiene, curva abrupta hacia $h$ = −125 cm | $\alpha$ = 0,0079 (Tabla 1) | $h_P$ = 128 cm con 0,0079; 12,8 cm con 0,079 | ✔ Tabla 1 (ver 6.3.4) |

### 6.3.4 Erratas e inconsistencias de las fuentes

1. **VG80, p. 896.** El texto dice que $\alpha$ de la arenisca Hygiene "was found to be 0.079 (1/cm)", pero la Tabla 1 (p. 897) da 0,0079.
   - El propio texto afirma que la curva se vuelve abrupta hacia $h$ = −125 cm y que $\alpha$ es "aproximadamente el inverso" de esa succión: 1/125 = 0,008.
   - Con $\alpha$ = 0,0079, la Ec. (6.6) da $h_P$ = 128 cm; con 0,079 daría 12,8 cm.
   - El valor correcto es el de la tabla.
2. **VG80, p. 895.** El ejemplo ilustrativo lee en la gráfica $h_P$ ≈ 355 cm, mientras que el valor exacto con $\alpha$ = 0,005 y $n$ = 2 es 346 cm. No es una errata: es la imprecisión propia del método gráfico, que solo pretende dar valores iniciales. De hecho, 355 cm devuelve $\alpha$ = 0,0049 ≈ 0,005.
3. **RETC, Tabla 1.** Algunos valores de $m$ entre paréntesis difieren en la tercera cifra de los calculados con el $n$ impreso: 0,816 frente a 0,817 (Weld) y 0,185 frente a 0,184 (Sarpy). Se atribuye al redondeo de $n$ en la tabla, no a un error de cálculo.
4. **RETC, Ec. 61 ($r^2$).** Algunas sumas aparecen sin el peso $w_i$: $\sum\hat{y}_i\sum y_i$ en el numerador y el segundo corchete del denominador. Con $w_i$ = 1, que es el caso de este libro, la expresión es exacta. Con pesos distintos de 1, conviene usar la forma ponderada completa.
5. **NEH 652, Fig. 2–1.** La tabla de la figura dice "Course" en lugar de "Coarse" (textura gruesa). El manual usa bar y atmósfera como equivalentes (sección 6.2.1).
6. **FAO-56, Tabla 7.5.** Escribe "Silt clay loam" en lugar de "Silty clay loam". FAO-56 no asigna succiones a $\theta_{FC}$ ni a $\theta_{WP}$, por lo que sus rangos no son comparables punto a punto con valores derivados de una curva sin fijar antes ese criterio.

---

## 6.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Usar los parámetros medios por textura (RETC, Tablas 3 y 4) como valores definitivos | Medias de parámetros de un modelo no lineal | $\theta_{FC}$ fuera del rango de FAO-56 (franco: 0,164 frente a 0,20–0,30) | Usarlos solo como estimaciones iniciales; medir la curva del sitio |
| Elegir mal la succión de capacidad de campo | Aplicar 10 kPa a un franco | TAW sobrestimada (123,5 frente a 78,6 mm en el caso de 6.5) | Aplicar NEH 652: 10 kPa en suelos gruesos, 33 kPa en medios y finos |
| No medir por encima de 100 kPa | $\theta_r$ y $n$ fuertemente correlacionados | $U_{95}$($\theta_{WP}$) de 0,086 m³/m³ y TAW ± 56 mm | Incluir al menos 300 y 1500 kPa; si no es posible, fijar $\theta_r$ |
| Fijar $\theta_r$ = 0 sin justificación | Curva forzada | SSQ 2,4 veces mayor; TAW +8,7 mm en el caso de 6.5 | Fijar solo si la correlación de $\theta_r$ con otro parámetro supera 0,98 o faltan datos secos |
| Tomar $\theta_s$ igual a la porosidad | Aire atrapado | $\theta_s$ sobrestimada (RETC: 5–10 % menor) | Ajustar $\theta_s$; comprobar $\theta_s/\phi$ ≈ 0,90–0,95 |
| Una sola estimación inicial | Mínimo local | Parámetros sin sentido físico | Repetir desde al menos 3 estimaciones iniciales (RETC, p. 39) |
| Declarar solo el $r^2$ | $r^2$ ≈ 0,99 incluso con un ajuste mal condicionado | Falsa confianza | Informar también la SSQ, la RMSE, los IC del 95 % y la matriz de correlación |
| Usar $k$ = 2 con pocos grados de libertad | $N - k$ = 5 | IC demasiado estrecho | Usar $t_{95}(N - k)$ de la Tabla G.2 de la GUM |
| Ajustar a datos de humedecimiento y aplicarlos al secado | Histéresis | $\theta(h)$ sesgada | Medir en la rama de secado, que es la del ciclo de riego |
| Suelo agregado o bimodal | El modelo unimodal no ajusta (RETC, p. 10) | Residuos sistemáticos | Revisar el patrón de residuos; queda fuera del alcance de este libro |
| Convertir $h$ con unidades mezcladas | kPa, bar, atm y cm confundidos | $\alpha$ errónea en un factor de 10 o 100 | Usar la Ec. (6.1) y declarar las unidades de $\alpha$ |
| Suelos volcánicos u orgánicos | Retención importante por debajo de 0,1 bar (NEH 652) | $\theta_{FC}$ sobrestimada con el criterio estándar | Medir la curva completa y no aplicar automáticamente 10 o 33 kPa |

---

## 6.5 Caso de estudio: curva de retención del suelo franco del tomate

### Planteamiento

Para el suelo franco de los capítulos 4 y 5 ($Z_r$ = 0,60 m, $\phi$ = 0,503 medida en el capítulo 5) se miden 9 pares $(h, \theta)$ en cilindros inalterados. Se quieren obtener la curva, $\theta_{FC}$, $\theta_{WP}$ y TAW con su incertidumbre, y contrastarlos con los valores que el capítulo 4 tomó de la tabla: $\theta_{FC}$ = 0,25, $\theta_{WP}$ = 0,12 y TAW = 78,0 mm.

**Advertencia:** los datos de medición son hipotéticos. Los procedimientos y las ecuaciones provienen de VG80, RETC, NEH 652 y la GUM.

| $h$ (kPa) | 0 | 1 | 3 | 6 | 10 | 33 | 100 | 300 | 1500 |
|---|---|---|---|---|---|---|---|---|---|
| $\theta$ medida (m³/m³) | 0,452 | 0,443 | 0,396 | 0,362 | 0,321 | 0,254 | 0,193 | 0,161 | 0,118 |

### Paso 1 — Estimaciones iniciales y ajuste

Se parte de valores cercanos a la Tabla 4 de RETC: (0,05; 0,45; 0,02 1/cm; 1,5). Con 9 puntos y 4 parámetros quedan 5 grados de libertad, de modo que $t_{95}(5)$ = 2,571.

| Parámetro | Estimación | Error típico | IC del 95 % |
|---|---|---|---|
| $\theta_r$ (m³/m³) | 0,0604 | 0,0172 | 0,016 a 0,105 |
| $\theta_s$ (m³/m³) | 0,4553 | 0,0042 | 0,445 a 0,466 |
| $\alpha$ (1/cm) | 0,0306 (3,06 1/m) | 0,0039 | 0,021 a 0,041 |
| $n$ | 1,309 ($m$ = 0,236) | 0,036 | 1,217 a 1,401 |

**Bondad del ajuste:**

- SSQ = 11,85 × 10⁻⁵;
- RMSE = 0,0036 m³/m³;
- $r^2$ = 0,999;
- residuos entre −0,0043 y +0,0056 m³/m³, alternando de signo, sin tendencia sistemática.

**Convergencia.** El ajuste llega al mismo mínimo (SSQ = 11,854 × 10⁻⁵) desde cuatro estimaciones iniciales muy distintas: de (0; 0,40; 0,005; 1,2) a (0,15; 0,50; 0,2; 3,0).

### Paso 2 — Diagnóstico de correlación

| | $\theta_r$ | $\theta_s$ | $\alpha$ | $n$ |
|---|---|---|---|---|
| $\theta_r$ | 1 | −0,29 | −0,67 | **0,96** |
| $\theta_s$ | | 1 | 0,68 | −0,36 |
| $\alpha$ | | | 1 | −0,81 |
| $n$ | | | | 1 |

La correlación más alta es la de $\theta_r$ con $n$ (0,96). No supera el umbral de 0,98 de RETC, de modo que se mantienen los 4 parámetros libres.

**Coherencia con el capítulo 5.** $\theta_s/\phi$ = 0,4553/0,503 = 0,905, dentro del rango "5 a 10 % menor que la porosidad" que indica RETC.

### Paso 3 — Forma de la curva

**Punto de inflexión** (Ec. 6.6):

- $\theta_P$ = 0,258 m³/m³;
- $h_P$ = 296 cm (29,0 kPa);
- $S_P$ = 0,337.

**Método gráfico.** Como comprobación, la Ec. (6.7) con $S_P$ = 0,337 devuelve $m$ = 0,2361, frente al valor ajustado de 0,2360.

**Curva ajustada y pendiente:**

| $h$ (kPa) | 0 | 1 | 3 | 10 | 33 | 100 | 300 | 1000 | 1500 |
|---|---|---|---|---|---|---|---|---|---|
| $\theta$ (m³/m³) | 0,455 | 0,437 | 0,399 | 0,325 | 0,250 | 0,196 | 0,158 | 0,127 | 0,120 |
| $C_w$ (10⁻³ (m³/m³) por kPa) | — | 20,8 | 16,7 | 6,7 | 1,7 | 0,42 | 0,10 | 0,02 | 0,01 |

**Sensibilidad para el sensado.** Entre 300 y 1500 kPa, $\theta$ solo baja 0,038 m³/m³. Es una cifra comparable al error de muchos sensores de bajo costo (capítulos 9 a 11). En esa zona seca, un sensor de $\theta$ apenas distingue estados de succión muy distintos.

### Paso 4 — $\theta_{FC}$, $\theta_{WP}$ y TAW con su incertidumbre

El franco es de textura media, así que según NEH 652 la capacidad de campo se toma a 33 kPa (336,5 cm) y el punto de marchitez a 1500 kPa (15 296 cm).

| Magnitud | Valor | $u$ | $U_{95}$ ($t_{95}(5)$ = 2,571) | Capítulo 4 (tabulado) |
|---|---|---|---|---|
| $\theta_{FC}$ (m³/m³) | 0,2505 | 0,0031 | 0,008 | 0,25 |
| $\theta_{WP}$ (m³/m³) | 0,1195 | 0,0044 | 0,011 | 0,12 |
| TAW ($Z_r$ = 0,60 m) | 78,6 mm | 3,6 mm | 9,2 mm | 78,0 mm |

- **Cálculo de $u$(TAW).** Se propagó la covarianza completa de los parámetros. Una simulación de Monte Carlo con 20 000 muestras de la distribución normal multivariante de los parámetros da TAW = 78,55 mm con desviación típica 3,41 mm, lo que confirma la aproximación lineal (3,6 mm).
- **Resultado:** TAW = 78,6 ± 9,2 mm (95 %). Los valores tabulados del capítulo 4 quedan dentro del intervalo, de modo que la curva medida los confirma para este suelo hipotético y además les asigna una incertidumbre.

### Paso 5 — Qué pasa si faltan datos secos

Se repite el ajuste solo con los puntos hasta 100 kPa: 7 puntos, 3 grados de libertad y $t_{95}(3)$ = 3,182.

| Indicador | Ajuste completo | Solo hasta 100 kPa |
|---|---|---|
| $\theta_r$ (IC del 95 %) | 0,060 (0,016 a 0,105) | 0,055 (−0,189 a 0,300) |
| $\rho(\theta_r, n)$ | 0,96 | **0,987** (> 0,98) |
| $\theta_{WP}$ ± $U_{95}$ | 0,120 ± 0,011 | 0,116 ± 0,086 |
| TAW ± $U_{95}$ | 78,6 ± 9,2 mm | 80,1 ± 56 mm |

La estimación puntual parece buena: 0,116 frente al valor medido de 0,118. Pero sin datos secos la incertidumbre se multiplica por 8: el intervalo de $\theta_r$ incluye valores negativos y la correlación supera el umbral de RETC.

Con esos datos, lo correcto es fijar $\theta_r$ o volver al laboratorio. Una estimación puntual sin intervalo habría ocultado el problema.

### Paso 6 — Dos variantes que no deben usarse

| Variante | $\theta_{FC}$ | $\theta_{WP}$ | TAW (mm) | Comentario |
|---|---|---|---|---|
| Ajuste de referencia (capacidad de campo a 33 kPa) | 0,2505 | 0,1195 | 78,6 | — |
| Capacidad de campo a 10 kPa (criterio de suelos arenosos) | 0,3253 | 0,1195 | 123,5 | Criterio incorrecto para un franco: +57 % de TAW |
| $\theta_r$ fijado en 0 sin justificación | 0,2561 | 0,1105 | 87,3 | SSQ 28,99 × 10⁻⁵ (2,4 veces mayor); sesgo en la cola seca |

### Paso 7 — Enlace con el capítulo 5

La humedad medida por gravimetría en el capítulo 5 fue $\theta$ = 0,2137 m³/m³. Con la inversa (Ec. 6.4):

- **Succión equivalente:** $h$ = 690 cm, es decir, **67,7 kPa**.
- **Agotamiento:** con el $\theta_{FC}$ ajustado, $D_r$ = 1000 × (0,2505 − 0,2137) × 0,60 = **22,1 mm**, frente a los 21,8 mm calculados con el valor tabulado.

```python
"""Caso 6.5 (datos hipotéticos). Requiere el módulo de la sección 6.3.3."""
P = np.array([0, 1, 3, 6, 10, 33, 100, 300, 1500.0])                 # kPa
th = np.array([0.452, 0.443, 0.396, 0.362, 0.321, 0.254, 0.193, 0.161, 0.118])
h, z = kpa_a_cm(P), 0.60
h_fc, h_wp = float(kpa_a_cm(33)), float(kpa_a_cm(1500))

def informe(etq, res):
    p = res["p"]; q = list(p.values())
    taw = lambda v: 1000 * (float(vg_theta(h_fc, *v)) - float(vg_theta(h_wp, *v))) * z
    fc, wp = float(vg_theta(h_fc, *q)), float(vg_theta(h_wp, *q))
    u_wp = u_funcion(lambda v: float(vg_theta(h_wp, *v)), res)
    u_t = u_funcion(taw, res)
    print(etq, {k: round(float(v), 4) for k, v in p.items()},
          f"SSQ={res['ssq'] * 1e5:.2f}e-5 r2={res['r2']:.4f} RMSE={res['rmse']:.4f}")
    print("   ee:", np.round(res["ee"], 4), " t95:", round(res["t95"], 3))
    print(f"   FC={fc:.4f} WP={wp:.4f}+/-{res['t95'] * u_wp:.3f}  TAW={taw(q):.1f}+/-{res['t95'] * u_t:.1f} mm")
    return res

r = informe("Completo", ajustar_vg(h, th, (0.05, 0.45, 0.02, 1.5)))
print("   corr:\n", np.round(r["corr"], 2))
q = list(r["p"].values())
print("   theta_P, h_P, S_P:", [round(float(x), 3) for x in punto_inflexion(*q)],
      "m(S_P):", round(m_desde_sp(punto_inflexion(*q)[2]), 4))
for p0 in [(0.0, 0.40, 0.005, 1.2), (0.15, 0.50, 0.2, 3.0), (0.01, 0.48, 0.001, 1.1)]:
    print("   inicio", p0, "-> SSQ", round(ajustar_vg(h, th, p0)["ssq"] * 1e5, 3))
informe("Hasta 100 kPa", ajustar_vg(h[P <= 100], th[P <= 100], (0.05, 0.45, 0.02, 1.5)))
informe("theta_r = 0", ajustar_vg(h, th, (0.0, 0.45, 0.02, 1.5), fijar_tr=0.0))
print("FC a 10 kPa:", round(float(vg_theta(kpa_a_cm(10), *q)), 4))
hx = float(vg_h(0.2137, *q))
print(f"theta=0,2137 -> h={hx:.0f} cm = {hx / CM_POR_KPA:.1f} kPa; "
      f"Dr={1000 * (float(vg_theta(h_fc, *q)) - 0.2137) * z:.1f} mm; theta_s/phi={q[1] / 0.503:.3f}")
```

---

## 6.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué RETC recomienda $m = 1 - 1/n$ y no $m$ y $n$ independientes, si el caso general ajusta mejor?

*Criterio de verificación:*
- La restricción permite la expresión cerrada de $K_r$ de Mualem (VG80, Ec. 8).
- Reduce los parámetros de 5 a 4, lo que mejora la unicidad y estrecha los intervalos de confianza.
- RETC (p. 39) la considera la que menos compromete el ajuste en suelos de campo.
- Los parámetros independientes solo se justifican con datos poco dispersos y de amplio rango.

**A2.** Un técnico calcula TAW de un franco con los parámetros de Carsel y Parrish y obtiene un valor mucho menor que con FAO-56. ¿Qué está pasando?

*Criterio de verificación:*
- Con esos parámetros, $\theta_{FC}$(33 kPa) = 0,164, fuera del rango 0,20–0,30 de FAO-56. TAW = (0,164 − 0,088) × 0,60 × 1000 ≈ 46 mm.
- La causa: son parámetros medios de una clase, y en un modelo no lineal no reproducen la curva media.
- RETC los presenta como estimaciones iniciales.
- Hay que medir la curva o, al menos, $\theta$ a 33 y a 1500 kPa.

**A3.** El ajuste de una curva da $r^2$ = 0,998, pero el intervalo de confianza de $\theta_r$ va de −0,19 a 0,30. ¿Es aceptable el ajuste para calcular TAW?

*Criterio de verificación:*
- No. El $r^2$ mide la concordancia en los puntos medidos, no la identificabilidad de los parámetros.
- Un intervalo así indica que faltan datos secos y que la correlación entre $\theta_r$ y $n$ es alta (> 0,98).
- $\theta_{WP}$ y TAW heredan esa incertidumbre (TAW ± 56 mm en el caso de 6.5).
- Remedio: medir a 300 y 1500 kPa, o fijar $\theta_r$ (RETC, pp. 38–39).

**A4.** ¿Por qué un sensor de humedad volumétrica es menos útil para decidir el riego en la parte seca de la curva de un franco?

*Criterio de verificación:*
- $C_w(h)$ es muy pequeña: entre 300 y 1500 kPa, $\theta$ solo cambia 0,038 m³/m³ en el caso de 6.5.
- El error del sensor, de magnitud similar, impide distinguir las succiones.
- Conviene fijar el umbral de riego en la zona de mayor pendiente, o medir la succión directamente.

### B. Problemas de cálculo

**B1.** Con los parámetros de Carsel y Parrish de la clase franco ($\theta_r$ = 0,078; $\theta_s$ = 0,43; $\alpha$ = 0,036 1/cm; $n$ = 1,56), calcule $\theta$ a 33 kPa y a 1500 kPa, y compárelos con la Tabla 7.5 de FAO-56.

*Criterio de verificación:*
- $h$ = 336,5 cm → $\theta$ = 0,164;
- $h$ = 15 296 cm → $\theta$ = 0,088;
- $\theta_{FC}$ queda por debajo del rango de FAO-56 (0,20–0,30); $\theta_{WP}$ sí cae dentro (0,07–0,17).

**B2.** Para la curva de la Fig. 1 de VG80 ($\theta_r$ = 0,10; $\theta_s$ = 0,50; $\alpha$ = 0,005 1/cm; $n$ = 2), calcule $\theta_P$, $h_P$ y $S_P$, y recupere $m$ con la Ec. (6.7).

*Criterio de verificación:*
- $\theta_P$ = 0,30; $h_P$ = 200 × √3 = 346,4 cm (34,0 kPa);
- $S_P$ = 1,151 × 1 × 0,75 = 0,863;
- $m$ = 1 − exp(−0,690) = 0,499, que da $n$ ≈ 2,0.

**B3.** Con la curva ajustada en 6.5, ¿a qué succión equivale $\theta$ = 0,2137 m³/m³ y cuál es $D_r$?

*Criterio de verificación:*
- $S_e$ = (0,2137 − 0,0604)/(0,4553 − 0,0604) = 0,388;
- $h$ = (0,388^(−1/0,236) − 1)^(1/1,309)/0,0306 ≈ 690 cm = 67,7 kPa;
- $D_r$ = 1000 × (0,2505 − 0,2137) × 0,60 = 22,1 mm.

**B4.** En la Tabla 1 de VG80, la arenisca Hygiene tiene $\theta_r$ = 0,153; $\theta_s$ = 0,250; $n$ = 10,4. Calcule $h_P$ con $\alpha$ = 0,0079 y con $\alpha$ = 0,079 1/cm, y decida cuál es coherente con la afirmación del texto de que la curva se vuelve abrupta hacia $h$ = −125 cm.

*Criterio de verificación:*
- $m$ = 0,9038; $h_P$ = (2^(1/0,9038) − 1)^(0,0962)/$\alpha$;
- con 0,0079 → 128 cm (coherente);
- con 0,079 → 12,8 cm;
- la errata está en el texto de la p. 896.

**B5.** Convierta a altura de presión (cm) las succiones de NEH 652: 0,1 bar, 1/3 bar y 15 bar. ¿Qué succión, en kPa, corresponde a los 15 000 cm que usa VG80 como punto de marchitez?

*Criterio de verificación:*
- con 1 bar = 100 kPa y 10,197 cm/kPa: 102 cm, 340 cm (o 336,5 cm si se toma 33 kPa) y 15 296 cm;
- 15 000 cm equivalen a 1471 kPa;
- en el caso de 6.5, la diferencia en $\theta$ es de 0,0004 m³/m³.

---

## 6.7 Resumen de estado

1. Curva de van Genuchten: $\theta(h) = \theta_r + (\theta_s - \theta_r)[1 + (\alpha h)^n]^{-m}$ con $m = 1 - 1/n$, $h$ positiva en cm y 1 kPa = 10,197 cm. Errata corregida: $\alpha$ de la arenisca Hygiene es 0,0079, no 0,079 (VG80, p. 896).
2. Ajuste: mínimos cuadrados no lineales con 6 a 10 puntos hasta 1500 kPa, errores típicos e IC con $t_{95}(N - k)$, matriz de correlación (fijar $\theta_r$ si $|\rho|$ > 0,98) y varias estimaciones iniciales (RETC).
3. $\theta_{FC} = \theta$(10 kPa en suelos gruesos; 33 kPa en medios y finos) y $\theta_{WP} = \theta$(1500 kPa), según NEH 652. Las tablas medias por textura de RETC solo sirven como estimaciones iniciales: el franco de Carsel y Parrish queda fuera del rango de FAO-56.
4. Caso del franco (hipotético): $\theta_{FC}$ = 0,2505, $\theta_{WP}$ = 0,1195, TAW = 78,6 ± 9,2 mm. Sin datos por encima de 100 kPa, la incertidumbre de TAW crece hasta ± 56 mm. $\theta$ = 0,2137 equivale a 67,7 kPa.
5. El capítulo 7 estudia cómo $D_s$ (compactación y estructura) y la naturaleza del sustrato modifican la curva y el agua disponible. Lo hace con las propiedades de NCSU del capítulo 5 y los parámetros obtenidos aquí.
