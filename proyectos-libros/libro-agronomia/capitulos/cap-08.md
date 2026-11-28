# Capítulo 8 — Métodos de medición de humedad: gravimetría de referencia, sensores resistivos, capacitivos y TDR

**Módulo 3 — Principios de medición de humedad y calibración de sensores**

**Prerrequisitos:**

- **Capítulo 5:** $U$, $D_s$, $\theta = U D_s/\rho_w$, cilindros de volumen conocido, secado a 105 °C y propagación de incertidumbre GUM.
- **Capítulo 6:** franco del tomate, con $\theta_{FC}$ = 0,2505 y $\theta_{WP}$ = 0,1195.
- **Capítulo 4:** RAW con $p$ = 0,421 y $Z_r$ = 0,60 m.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **IAEA** | IAEA (2008). *Field Estimation of Soil Water Content: A Practical Guide to Methods, Instrumentation and Sensor Technology*. Training Course Series 30 (IAEA-TCS-30). Viena. | `fuentes/IAEA_TCS30_FieldEstimation_SoilWater_2008.pdf`. Página impresa = página del PDF − 9. Se usan: prólogo (PDF p. 4), pp. 2, 7–10, 23–37, 59–60, 71, 75–77 y 123–125. |
| **F2** | Jiménez *et al.* (2020), DYNA 87(213):75–79. | P. 75. |
| **F5** | Gallardo, Thompson y Fernández (2013), FAO PPP 217. | Pp. 125–128. |
| **ADLA** | Adla, S., Rai, N. K., Karumanchi, S. H., Tripathi, S., Disse, M. y Pande, S. (2020). Laboratory calibration and performance evaluation of low-cost capacitive and very low-cost resistive soil moisture sensors. *Sensors*, 20(2), 363. https://doi.org/10.3390/s20020363 (CC BY). | `fuentes/Adla_2020_Sensors_LowCost_Capacitive_Resistive.pdf`, copia del repositorio de TU Delft. Pp. 3–4, 7, 14, 16 y 18 de 27. |
| **KUL** | Kulmány, I. M. *et al.* (2022). Calibration of an Arduino-based low-cost capacitive soil moisture sensor for smart agriculture. *J. Hydrol. Hydromech.*, 70(3), 330–340. https://doi.org/10.2478/johh-2022-0014 (CC BY-NC-ND). | `fuentes/Kulmany_2022_JHH_SEN0193_Calibration.pdf`. Pp. 330–334. |
| **CHO** | Chowdhury, S., Sen, S. y Janardhanan, S. (2022). *Comparative Analysis and Calibration of Low Cost Resistive and Capacitive Soil Moisture Sensor*. arXiv:2210.03019 (CC BY-NC-ND). Preprint sin revisión por pares. | `fuentes/Chowdhury_2022_arXiv_Resistive_vs_Capacitive.pdf`. Sección de conclusiones. |
| **NAN** | Nandi, R. y Shrestha, D. (2024). Assessment of low-cost and higher-end soil moisture sensors across various moisture ranges and soil textures. *Sensors*, 24(18), 5886. https://doi.org/10.3390/s24185886 (CC BY). | `fuentes/Nandi_Shrestha_2024_Sensors_PMC11435841.html`, texto completo de PMC. Se cita por secciones (2.1.1–2.1.4, 2.3 y Tabla 1). |
| **DFR** | DFRobot. *Gravity: Analog Capacitive Soil Moisture Sensor, SKU:SEN0193*. Wiki, revisión del 17-dic-2025, y página de producto. | `fuentes/DFRobot_SEN0193_Wiki_2025.html`, `..._Wiki_Calibracion_2025.html`, `..._Wiki_Deteccion_2025.html` y `..._Producto_2025.html` (descargados el 28-nov-2026). |
| **GUM** | JCGM 100:2008. | Como en los capítulos 5 y 6. |

**Búsquedas y fuentes no obtenidas** (búsquedas con `exa` el 28-nov-2026):

- **Topp, Davis y Annan (1980)**, *Water Resour. Res.* 16:574–582: no está en acceso abierto (Wiley/AGU). Su ecuación y su error de estimación (0,013) se toman de la reproducción en IAEA (Ec. 4.3, p. 59; Tabla 4.1, p. 71). NAN (Ec. 3) la reproduce con los mismos coeficientes.
- **Norma del secado:** ASTM D2216 e ISO 11461 son de pago. NAN (sección 2.3) cita ANSI/ASABE S633 para el secado a 105 °C, pero esa norma no está en `fuentes/`. El protocolo de este capítulo se basa en IAEA (p. 24) y en F2.
- **Abdelmoneim *et al.* (2025)**, *Sensors* 25:343, sobre el SEN0193: MDPI devolvió "Access Denied" y PMC exige una verificación del navegador. No se usa.
- **Saleh *et al.* (2016)**, IEEE IMCET, sobre la corrosión de sensores resistivos: es de pago. No se usa.

**Método de verificación.** El módulo Python de la sección 8.3.3 reproduce:

- el ejemplo de hoja de cálculo de IAEA (p. 35): $\theta$ = 0,1955 m³/m³ y $D_s$ = 1,425 g/cm³;
- el volumen de medida del TDR de la Tabla 1.4 de IAEA: 320 cm³;
- la equivalencia entre la ecuación polinómica de Topp y su forma lineal (IAEA, p. 59);
- los cocientes de error entre sensores resistivos y capacitivos de ADLA.

Las páginas de IAEA se verificaron mapeando el número impreso con la página del PDF.

---

## 8.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Ejecutar el método gravimétrico** con cilindro de volumen conocido y calcular $U$, $\theta$, $D_s$ y su incertidumbre. Se verifica con el caso de la sección 8.5 y con B1.
2. **Justificar por qué la gravimetría es destructiva** y sirve solo como referencia de calibración, no como método de seguimiento. Se verifica con A1.
3. **Explicar los dos mecanismos de falla del sensor resistivo de electrodos desnudos**: la corrosión electrolítica con corriente continua y la dependencia de la concentración iónica. Distinguirlo del sensor resistivo de matriz granular (bloque de yeso o Watermark). Se verifica con A2 y B3.
4. **Comparar** el sensor capacitivo, el TDR y la sonda de neutrones en exactitud, volumen de medida, costo y respuesta a la salinidad y a la temperatura. Se verifica con la Tabla 8.2, A3 y B4.
5. **Convertir un tiempo de viaje TDR** en permitividad aparente y humedad con la ecuación de Topp. Se verifica con B2.

### Alcance

- **Incluye:**
  - el protocolo gravimétrico y sus errores;
  - la clasificación de los métodos indirectos por la magnitud sustituta que miden;
  - los principios de operación;
  - una comparación cuantitativa basada en las fuentes.
- **No incluye:**
  - la física de la permitividad dieléctrica y los modelos de mezcla (capítulo 9);
  - el diseño y el ajuste de curvas de calibración multipunto (capítulo 10);
  - la dispersión entre unidades, la temperatura y la salinidad como fuentes de incertidumbre (capítulo 11);
  - los tensiómetros, salvo como contraste (F5, pp. 124–125);
  - la electrónica de adquisición (ADC, alimentación), que pertenece al libro de IoT.

---

## 8.2 Fundamento físico y matemático

### 8.2.1 Gravimetría: la medición directa

**Principio (IAEA, p. 24).** El contenido de agua es la masa perdida al secar la muestra en estufa de convección a una temperatura especificada, normalmente 105 °C, hasta masa constante (normalmente 24 h o más):

$$
U = \frac{M_w}{M_d} = \frac{M_s - M_d}{M_d}
\tag{8.1}
$$

$$
\theta = \frac{M_w/\rho_w}{V_s}
\tag{8.2}
$$

donde:

- $U$ es la humedad en base masa (g/g), con la notación del capítulo 5 (IAEA la escribe $\theta_m$);
- $M_s$ es la masa húmeda inmediatamente después del muestreo (g);
- $M_d$ es la masa seca a 105 °C (g);
- $M_w$ es la masa de agua (g);
- $\rho_w$ = 1 g/cm³;
- $V_s$ es el volumen de la muestra (cm³);
- $\theta$ es la humedad volumétrica (m³/m³); IAEA la escribe $\theta_v$.

Del mismo cilindro se obtiene $D_s = M_d/V_s$.

**El atajo de la $D_s$ promedio.** Si no se conoce $V_s$, se puede estimar $\theta$ con una densidad aparente promedio:

$$
\theta = U\,\frac{D_s}{\rho_w}
\tag{8.3}
$$

IAEA (p. 24) advierte que la Ec. (8.3) no equivale a la (8.2) y que "often leads to errors": la $D_s$ es espacialmente variable y la de la muestra puede diferir mucho del promedio.

**Advertencias sobre el secado (IAEA, p. 24; capítulo 5):**

- Las muestras con más de un pequeño porcentaje de materia orgánica pueden perder masa por volatilización a temperaturas superiores a 50 °C.
- En sustratos, NCSU advierte que los recipientes de plástico se funden a partir de 80 °C.

**Corrección por piedras (IAEA, Ec. 2.7, p. 36).** Si la fracción volumétrica de piedras no porosas es $f_s$:

$$
\theta_{\text{hor}} = \theta\,(1 - f_s)
\tag{8.4}
$$

donde $\theta$ corresponde a la tierra fina (< 2 mm) y $\theta_{\text{hor}}$ al horizonte completo. Las gravas porosas, como la pómez, retienen agua y no deben descontarse.

**Geometría del cilindro (IAEA, Ec. 2.6, p. 27).** Para limitar la compresión de la muestra:

$$
\frac{A_{\text{pared}}}{A_{\text{núcleo}}} = \frac{D_e^2 - D_i^2}{D_i^2} < 0{,}1
\tag{8.5}
$$

donde $D_e$ y $D_i$ son los diámetros exterior e interior del cilindro. El criterio más estricto de Hignett y Evett (2002), citado por IAEA, pide $r \ge 0{,}975\,R$ (radio interior frente a radio exterior).

**Por qué es la referencia y por qué es destructiva:**

- IAEA (p. 36) la llama "the standard method", contra la cual se calibran los métodos indirectos.
- F2 (p. 75) señala sus dos desventajas: requiere 24 horas para dar el resultado y es destructiva, por lo que no puede repetirse en el mismo sitio.

En consecuencia, la gravimetría sirve para **calibrar** y **auditar** sensores, no para decidir riegos en tiempo real.

**Fuentes de error de la gravimetría (IAEA, pp. 33 y 36):**

- compresión o dilatación de la muestra al muestrear;
- pérdida de agua antes de pesar;
- pérdida de agua químicamente ligada o volatilización de otras sustancias durante el secado;
- tamaño de la muestra menor que el volumen elemental representativo (REV) en suelos con estructura, grietas o macroporos.

### 8.2.2 Métodos indirectos: medir un sustituto

IAEA (pp. 7–9) es explícita: ningún método indirecto mide $\theta$. Cada uno mide una magnitud sustituta, y la relación con $\theta$ es una **calibración**, a veces lineal:

$$
\theta = a\,y + b
\tag{8.6}
$$

donde $y$ es la lectura sustituta y $a$, $b$ son constantes de calibración.

**Ventajas e inconvenientes (IAEA, pp. 7–9):**

- **Ventajas:** suelen ser no destructivos (el suelo se perturba una sola vez, al instalar) y permiten registrar datos de forma automática.
- **Inconvenientes:**
  - la calibración se ve afectada por factores distintos del agua;
  - los métodos electromagnéticos se ven afectados por la salinidad, la temperatura y los componentes metálicos del suelo;
  - la sensibilidad a la temperatura se debe a la dependencia de la conductividad eléctrica aparente respecto de la temperatura, no a la electrónica.

**Tabla 8.1 — Magnitud sustituta de cada método** (IAEA, Tabla 1.2, pp. 7–9; Tabla 1.4, p. 10; cap. 9, p. 124):

| Método | Magnitud que realmente mide | Interferencias principales |
|---|---|---|
| Gravimetría | Masa de agua perdida al secar | Materia orgánica volátil, agua ligada, compresión de la muestra |
| Sonda de neutrones | Conteo de neutrones lentos (termalizados por el hidrógeno) | Cl, B, Fe, C (Tabla 1.4) |
| TDR | Tiempo de viaje de un pulso electromagnético por las varillas | Sales y conductividad eléctrica del suelo, temperatura, minerales magnéticos (poco comunes) |
| Capacitivo / FDR | Frecuencia de un oscilador cuyo condensador incluye el suelo | Sales, conductividad eléctrica (tipo y contenido de arcilla), temperatura |
| Resistivo de matriz granular o yeso | Resistencia eléctrica de una matriz porosa en equilibrio con el suelo (mide **tensión**, no $\theta$) | Temperatura; sales distintas del CaSO₄ del sensor |
| Resistivo de electrodos desnudos | Resistencia del suelo entre dos electrodos | Concentración iónica, corrosión de los electrodos, temperatura, compactación alrededor (ADLA, p. 4; CHO) |

### 8.2.3 Sensores resistivos: dos familias distintas

**A. Matriz granular y bloque de yeso (IAEA, cap. 9, pp. 123–125; F5, p. 125).** Dos electrodos están embebidos en un cuerpo poroso de yeso (CaSO₄), o de arena de sílice con una pastilla de CaSO₄ en el caso del Watermark. El cuerpo poroso se equilibra con el potencial del agua del suelo.

- **Corriente alterna.** El medidor lee la resistencia con corriente alterna, normalmente de 1 kHz o más (p. 123).
- **Tampón salino.** El CaSO₄ disuelto actúa como tampón: "the effects of soil water salinity on the electrical resistance measured are minimized" (p. 124).
- **Mide tensión.** La calibración es en tensión del agua, no en $\theta$, y es independiente del suelo donde se instala (p. 124).
- **Rangos útiles:**
  - bloque de yeso, unos −150 a −600 kPa, con una deriva por disolución del yeso (p. 124);
  - Watermark, de 10 a 150 kPa, con una exactitud de unos 10 kPa entre 50 y 150 kPa (p. 125).
- **Datos de F5 (p. 125):** rango de −10 a −200 kPa, menos fiable en suelo húmedo (0 a −10 kPa) y vida útil de 5 a 7 años.

**B. Sonda de electrodos desnudos de bajo costo** (módulos tipo YL-69, YL-100 o FC-28). Las dos púas metálicas están en contacto directo con el suelo y forman un divisor de tensión con una resistencia fija (NAN, Ec. 1):

$$
A_o = V_{ex}\,\frac{R_s}{R_s + R}
\tag{8.7}
$$

donde:

- $A_o$ es la tensión de salida (V);
- $V_{ex}$ es la tensión de excitación (5 V en NAN);
- $R$ es la resistencia fija (10 kΩ en NAN);
- $R_s$ es la resistencia del suelo entre las púas, que disminuye al aumentar la humedad.

Invirtiendo la ecuación, $R_s = R\,A_o/(V_{ex} - A_o)$.

**Mecanismos de falla documentados:**

1. **Corrosión electrolítica.** Las púas expuestas al suelo son sensibles a la corrosión: tras 5 a 6 mediciones de corta duración, el sensor perdió su funcionalidad (CHO, conclusiones). En contraste, las placas del sensor capacitivo están recubiertas con un polímero "that resists electrolysis and oxidation".
2. **Concentración iónica.** "The measured soil resistivity is also influenced by ion concentration", por lo que se recomiendan una calibración cuidadosa y recalibraciones frecuentes, debidas a la variación del contenido orgánico y de sales (ADLA, p. 4).
   - En el ensayo de ADLA con agua de 1,70 a 9,69 mS/cm (KCl en arena), el R² entre la humedad estimada y la real fue de 0,63 (YL69) y 0,13 (YL100), frente a 0,85 y 0,79 de los capacitivos SM100 y SMEC300 (p. 18).
   - El YL100 dio prácticamente el mismo valor (DE = 0,57 %) cualquiera que fuera la humedad real o la CE del agua.
3. **Ausencia de especificaciones.** No se encontraron especificaciones de exactitud ni de condiciones de operación para estos módulos (ADLA, p. 4).

**Mecanismo físico (criterio editorial).** Con corriente continua, cada electrodo funciona permanentemente como ánodo o como cátodo, y la reacción electroquímica en la interfaz metal–solución avanza mientras circula corriente. Por eso:

- los medidores de bloques de yeso usan corriente alterna (IAEA, p. 123);
- en sondas de electrodos desnudos se recomienda alimentar el sensor solo durante la lectura.

Alimentar 0,1 s cada 15 min reduce el tiempo con corriente a 0,1/900 = 1,1 × 10⁻⁴ del tiempo total. Es una reducción de 9000 veces de la carga transferida, ya que, por la ley de Faraday, la masa electrolizada es proporcional a la carga. No se dispone en `fuentes/` de un ensayo que cuantifique la vida útil resultante.

### 8.2.4 Sensores capacitivos

**Principio (IAEA, pp. 75–76).** Un oscilador RLC incluye un elemento capacitivo $C_2$ cuyo dieléctrico es en parte el suelo:

$$
C_2 = g\,\varepsilon_a
\tag{8.8}
$$

donde:

- $g$ (F) es un factor geométrico;
- $\varepsilon_a$ es la permitividad aparente del sistema (capítulo 9).

La frecuencia de resonancia disminuye al aumentar $\varepsilon_a$ y, por tanto, la humedad. Por ejemplo, en sensores EnviroSCAN, unos 75 MHz en aire frente a unos 48 MHz en agua desionizada (p. 75).

**Advertencias de IAEA:**

- La frecuencia base "should be >>100 MHz to lessen direct current (DC) conductivity effects. Even 250 MHz does not avoid such effects" (p. 75).
- Según F2 (p. 75), los capacitivos ECH2O (5TE y EC-5) miden la permitividad aparente trabajando, en general, a unos 70 MHz.

**Volumen de medida pequeño y sensible a huecos de aire:**

- El 90 % de la lectura procede, normalmente, de los 20 mm más próximos a la cara sensible, con un volumen típico de 200 a 400 cm³ (IAEA, Tabla 1.4, p. 10).
- Un hueco de aire de 0,2 mm entre la sonda y el suelo redujo la permitividad medida hasta un 28 % en un diseño de sonda (de Rosny *et al.*, 2001, citado en IAEA, p. 77).
- En calibraciones de campo con tubo de acceso, el R² de las sondas capacitivas fue de 0,041 a 0,712, con RMSE de 0,036 a 0,058 m³/m³, frente a RMSE < 0,01 m³/m³ de la sonda de neutrones (Evett y Steiner, 1995, citado en IAEA, p. 76).

**El SEN0193 de bajo costo (DFR; NAN, sección 2.1.2; KUL, p. 331):**

- **Especificaciones del fabricante:** alimentación de 3,3 a 5,5 V con regulador integrado; corriente de 5 mA; salida analógica; 98 mm × 23 mm; 15 g; material "corrosion resistant".
- **Oscilador:** según NAN, la placa se excita con un temporizador 555 astable, con onda cuadrada de 3 V a **870 kHz**. La tensión de salida resulta de un filtro RC (NAN, Ec. 2):

$$
A_o \approx \frac{3}{\sqrt{1 + (2\pi f R C)^2}} - 0{,}07\ \text{V}
\tag{8.9}
$$

donde:

- $f$ es la frecuencia de excitación (Hz);
- $R$ = 10 kΩ;
- $C$ es la capacitancia del sensor (F), que aumenta con la permitividad del suelo.

Al humedecerse el suelo, $C$ sube y $A_o$ baja: la salida es inversa a la humedad, como indica DFR.

**Consecuencia de los 870 kHz (criterio editorial).** Están más de dos órdenes de magnitud por debajo de los "más de 100 MHz" que IAEA recomienda para reducir el efecto de la conductividad. Cabe esperar que la lectura del SEN0193 dependa fuertemente de la CE del suelo y de la temperatura. Se cuantifica en el capítulo 11.

**La "calibración" del fabricante no es una calibración en humedad.** DFR propone registrar la lectura en aire ("Value 1", que llama "Humidity: 0%RH") y en agua ("Value 2", "100%RH"), y dividir el intervalo en tres bandas: seco, húmedo y agua. Esto da un **índice relativo**:

$$
I_{DF} = 100\,\frac{x_{\text{aire}} - x}{x_{\text{aire}} - x_{\text{agua}}}
\tag{8.10}
$$

donde $x$ es la lectura del ADC. El índice no es $\theta$:

- el 0 % corresponde al aire, no al suelo seco;
- el 100 % corresponde al agua libre, no a la saturación del suelo ($\theta_s \approx \phi$, capítulo 5);
- la relación entre $I_{DF}$ y $\theta$ depende del suelo.

El propio DFR advierte que la lectura depende de la profundidad de inserción y de lo apretado que esté el suelo alrededor. La calibración en $\theta$ requiere gravimetría (capítulo 10).

**Desempeño publicado del SEN0193:**

- **KUL (pp. 330–334):** tres unidades en tres texturas. El 76 % de la variabilidad se debió a diferencias entre sensores (reproducibilidad) en el franco arcilloso y el franco arenoso, y el 58 % en el franco limoso. La función polinómica dio R² ≥ 0,89. El sistema completo costó 16,23 €.
- **NAN (Tabla 1):** RMSE de 1,88 a 3,78 % (v/v) leyendo con el ADC del Arduino, y de 1,27 a 1,87 % con un ADC externo ADS1115 de 16 bits.

### 8.2.5 Reflectometría en el dominio del tiempo (TDR)

**Principio (IAEA, p. 59).** Se mide el tiempo $t_t$ que tarda un pulso en ir y volver por varillas de longitud $L$:

$$
\varepsilon_a = \left(\frac{c_0\,t_t}{2L}\right)^2
\tag{8.11}
$$

donde:

- $c_0$ es la velocidad de la luz en el vacío (299 792 458 m/s, valor exacto por definición del SI);
- $t_t$ está en s;
- $L$ está en m;
- la permeabilidad magnética del suelo se toma como 1.

**Ecuación de Topp et al. (1980)** (IAEA, Ec. 4.3; NAN, Ec. 3):

$$
\theta = \frac{-530 + 292\,\varepsilon_a - 5{,}5\,\varepsilon_a^2 + 0{,}043\,\varepsilon_a^3}{10^4}
\tag{8.12}
$$

Topp y Reynolds (1998) mostraron que equivale a la forma lineal (IAEA, p. 59):

$$
\theta = 0{,}115\,\frac{c_0 t_t}{2L} - 0{,}176
\tag{8.13}
$$

Topp *et al.* informaron un error de estimación de 0,013 m³/m³ (IAEA, Tabla 4.1, p. 71).

**Exactitud y límites (IAEA, prólogo y pp. 36 y 59):**

- El TDR convencional, con captura y análisis de la forma de onda, es exacto a ±0,02 m³/m³ en la mayoría de los suelos minerales sin calibración específica.
- La Ec. (8.12) no se aplica a muchos suelos: arcillas de alta capacidad de intercambio (esmectitas, illitas, montmorillonitas), algunos suelos volcánicos y suelos orgánicos.

**Volumen de medida (IAEA, Tabla 1.4, p. 10).** El suelo a lo largo de las varillas, unos 10 mm por encima y por debajo del plano de las varillas y 10 mm a los lados. Ejemplo: unos 320 cm³ para una sonda de 20 cm con 3 varillas separadas 3 cm. Se reproduce en la sección 8.3.3.

### 8.2.6 Sonda de neutrones y conclusiones del grupo de expertos de IAEA

**Conclusiones del grupo de expertos** (prólogo de IAEA, PDF p. 4, tras cinco años de comparaciones):

1. La sonda de neutrones calibrada en campo sigue siendo el método indirecto más exacto y preciso para el perfil, y el único apto para balances de agua con pocos tubos de acceso.
2. Los capacitivos muestran mucha más variabilidad en campo y no se recomiendan para balances. La conductividad eléctrica y la temperatura los vuelven inexactos, incluso con calibración específica del suelo.
3. Todos los sensores deben calibrarse en campo, porque las calibraciones de fábrica fueron inexactas en la mayoría de los suelos. La excepción es el TDR convencional (±0,02 m³/m³).
4. Salvo quizá los tensiómetros y los sensores resistivos de matriz granular, ninguno resultó práctico para programar riegos en finca: o son demasiado inexactos (capacitivos) o demasiado caros y difíciles de usar (TDR y neutrones).

**Fecha de estas conclusiones (criterio editorial).** Son de 2008 y anteriores a los capacitivos de bajo costo. La literatura posterior en `fuentes/` (ADLA, KUL, NAN) muestra que los capacitivos de bajo costo, **calibrados por suelo**, alcanzan RMSE de 1 a 4 % (v/v) en laboratorio. Esto no contradice a IAEA: confirma que sin calibración específica el error es inaceptable.

---

## 8.3 Implementación práctica

### 8.3.1 Protocolo gravimétrico para calibrar un sensor

1. **Material** (IAEA, pp. 23 y 35):
   - cilindros biselados de volumen conocido, por ejemplo de 100 cm³ y 53 mm de diámetro interior;
   - martillo deslizante o portacilindros, de modo que el golpe se transmita por el eje;
   - recipientes estancos numerados y tarados;
   - balanza de 0,01 g de resolución, que IAEA recomienda llevar al campo protegida del viento y del sol;
   - estufa de convección a 105 °C.
2. **Comprobar el cilindro** con la Ec. (8.5) y el volumen de cada cilindro (IAEA, p. 36).
3. **Muestrear dentro del volumen que mide el sensor.**
   - Para la sonda de neutrones, cuatro muestras de 60 cm³ tomadas a menos de 11 cm en horizontal y 12 cm en vertical del centro de medida bastaron para una exactitud de calibración mejor que 0,01 m³/m³ (Evett y Steiner, 1995, en IAEA, p. 35).
   - Esa misma estrategia **no bastó** para un capacitivo, porque su volumen de medida es mucho menor.
   - Para capacitivos de varillas o de placa, tomar la muestra pegada a la cara sensible (criterio editorial basado en IAEA, Tabla 1.4).
4. **Comprobar la compresión.** Al terminar de introducir el cilindro, comparar la superficie del suelo dentro y fuera de él (IAEA, p. 30).
5. **Pesar en húmedo de inmediato**, en el campo si es posible.
6. **Secar a 105 °C hasta masa constante**, normalmente 24 h o más. En suelos orgánicos o sustratos, considerar la volatilización (IAEA, p. 24) y el límite de 80 °C de los recipientes de plástico (NCSU).
7. **Calcular cada muestra por separado**, en columnas: masa neta húmeda, masa neta seca, $\theta$ y $D_s$. IAEA (p. 34) señala como error común promediar los datos brutos antes de calcular, porque impide detectar valores atípicos.
8. **Control de calidad.** Graficar $\theta$ y $D_s$ frente a la profundidad o la posición. Una $D_s$ más alta de lo normal indica compresión; una más baja, dilatación (IAEA, p. 34).

### 8.3.2 Selección del método

**Tabla 8.2 — Comparación cuantitativa según las fuentes.** Los precios son cotizaciones de 2018–2019 (ADLA, Tabla 1) o precios aproximados de NAN, sin registrador; no son precios actuales.

| Criterio | Gravimetría | Sonda de neutrones | TDR convencional | Capacitivo comercial | Capacitivo de bajo costo (SEN0193) | Resistivo de electrodos desnudos | Matriz granular (Watermark) |
|---|---|---|---|---|---|---|---|
| Magnitud | $U$, $\theta$ directas | Neutrones lentos | Tiempo de viaje → $\varepsilon_a$ | Frecuencia → $\varepsilon_a$ | Tensión de un filtro RC (870 kHz) | $R_s$ del suelo | Tensión del agua (kPa) |
| Exactitud documentada | Referencia | RMSE < 0,01 m³/m³ calibrada (IAEA, p. 76) | ±0,02 m³/m³ sin calibrar; error de estimación de Topp 0,013 | En tubo de acceso: RMSE 0,036–0,058 m³/m³ (IAEA, p. 76). En laboratorio, 5TM: RMSE 0,47–0,95 % (NAN) | RMSE 1,27–3,78 % calibrado (NAN); R² ≥ 0,89 (KUL) | RMSE 0,64–4,79 % calibrado (NAN); RMSE medio 5,38 % (ADLA, p. 14) | ±10 kPa entre 50 y 150 kPa (IAEA, p. 125) |
| Volumen de medida | 60–100 cm³ por cilindro | 3 × 10⁴ cm³ (húmedo) a 28 × 10⁴ cm³ (seco) | ~320 cm³ (20 cm, 3 varillas) | 200–400 cm³; 90 % en 20 mm | [VERIFICAR EN FUENTE: volumen de medida del SEN0193] | No documentado | ~500 cm³ en suelo húmedo (IAEA, Tabla 1.4) |
| Salinidad | No le afecta | Cl y B (Tabla 1.4) | Le afecta; corrección con $\sigma_a$ (IAEA, Tabla 4.1) | Le afecta (F5, p. 126; IAEA) | Frecuencia $\ll$ 100 MHz: sensibilidad esperable alta (criterio editorial; capítulo 11) | R² 0,13–0,63 con CE variable (ADLA) | Tamponada por el CaSO₄ (IAEA, p. 124) |
| Temperatura | No le afecta | — | Vía $\sigma_a$ en arcillas (IAEA, p. 60) | Vía conductividad eléctrica (IAEA, p. 7) | Capítulo 11 | Efecto irregular (ADLA, p. 16) | Le afecta (Tabla 1.4) |
| Costo del sensor | Mano de obra y estufa | Alto; fuente radiactiva | Alto (IAEA, prólogo) | ThetaProbe 516,33 USD; SM100 89 USD; SMEC300 219 USD (ADLA); 5TM ~350 USD (NAN) | ~2 USD (NAN); sistema completo 16,23 € (KUL) | 2,11–3,89 USD (ADLA); ~1,50 USD (NAN) | — |
| Uso recomendado | Calibración y auditoría | Balance hídrico, investigación | Investigación; referencia indirecta | Riego en finca, con calibración por suelo | Riego y docencia, con calibración individual | Solo indicación cualitativa y de corta duración | Programación de riego por tensión (IAEA; F5) |

### 8.3.3 Implementación en Python y validación

Requiere `numpy`.

```python
"""Gravimetría de referencia y conversión de lecturas sustitutas (capítulo 8)."""
import numpy as np

C0 = 299_792_458.0          # m/s, valor exacto (SI)

def gravimetria(tara, bruto_humedo, bruto_seco, volumen_cm3, rho_w=1.0):
    """Ecs. 8.1 y 8.2 (IAEA, Ecs. 2.1 y 2.2). Devuelve theta_m (g/g), theta_v (m3/m3) y Ds (g/cm3)."""
    tara, bh, bs = (np.asarray(x, float) for x in (tara, bruto_humedo, bruto_seco))
    mw, md = bh - bs, bs - tara
    return mw / md, (mw / rho_w) / volumen_cm3, md / volumen_cm3

def u_theta_v(mw, v, u_balanza=0.01 / np.sqrt(12), u_v=0.5 / np.sqrt(3)):
    """Incertidumbre instrumental de theta_v por GUM (Mw = dos pesadas). Supuestos: resolución 0,01 g y V ± 0,5 cm3, rectangulares."""
    th = mw / v
    return th * np.sqrt((np.sqrt(2) * u_balanza / mw) ** 2 + (u_v / v) ** 2)

def corregir_piedras(theta_v, f_s):
    """Ec. 8.4 (IAEA, Ec. 2.7): piedras no porosas."""
    return theta_v * (1.0 - f_s)

def razon_pared(d_ext, d_int):
    """Ec. 8.5 (IAEA, Ec. 2.6): debe ser < 0,1."""
    return (d_ext ** 2 - d_int ** 2) / d_int ** 2

def eps_tdr(t_t_s, l_m):
    """Ec. 8.11: permitividad aparente a partir del tiempo de viaje de ida y vuelta."""
    return (C0 * t_t_s / (2.0 * l_m)) ** 2

def topp(eps):
    """Ec. 8.12 (Topp et al., 1980, según IAEA Ec. 4.3)."""
    e = np.asarray(eps, float)
    return (-530.0 + 292.0 * e - 5.5 * e ** 2 + 0.043 * e ** 3) / 1e4

def topp_lineal(eps):
    """Ec. 8.13 (Topp y Reynolds, 1998, según IAEA p. 59)."""
    return 0.115 * np.sqrt(np.asarray(eps, float)) - 0.176

def volumen_tdr(n_varillas, separacion_cm, longitud_cm, margen_cm=1.0):
    """Volumen aproximado de IAEA (Tabla 1.4): ~1 cm por encima, por debajo y a los lados del plano de las varillas."""
    ancho = (n_varillas - 1) * separacion_cm + 2 * margen_cm
    return ancho * 2 * margen_cm * longitud_cm

def rs_divisor(a_o, v_ex=5.0, r=1e4):
    """Ec. 8.7 invertida (NAN, Ec. 1): resistencia del suelo en ohm."""
    return r * a_o / (v_ex - a_o)

def cs_desde_ao(a_o, f=870e3, r=1e4):
    """Ec. 8.9 invertida (NAN, Ec. 2): capacitancia equivalente del SEN0193 en F."""
    x = np.sqrt((3.0 / (a_o + 0.07)) ** 2 - 1.0)
    return x / (2 * np.pi * f * r)

def indice_relativo(lectura, l_aire, l_agua):
    """Ec. 8.10: índice 0-100 de DFRobot. NO es theta_v."""
    return 100.0 * (l_aire - lectura) / (l_aire - l_agua)

if __name__ == "__main__":
    # 1) IAEA p. 35: tara 50,05; bruto húmedo 147,26; bruto seco 135,53; V = 60 cm3
    tm, tv, ds = gravimetria(50.05, 147.26, 135.53, 60.0)
    print(round(float(tv), 4), round(float(ds), 3))                 # 0,1955 y 1,425
    # 2) Topp: polinomio frente a forma lineal
    e = np.linspace(5, 30, 251)
    print(round(float(np.max(np.abs(topp(e) - topp_lineal(e)))), 4))  # 0,0098 en 5-30
    # 3) Volumen TDR de IAEA: 3 varillas, 3 cm, 20 cm
    print(volumen_tdr(3, 3.0, 20.0))                                # 320 cm3
    # 4) Cociente de RMSE resistivo/capacitivo de ADLA (5,38 / 2,62)
    print(round(5.38 / 2.62, 2))                                    # 2,05
    # 5) Intervalos de DFRobot (Value_1 = 520, Value_2 = 260)
    a, w = 520, 260
    it = (a - w) // 3
    sin_clase = [v for v in range(w, a + 1)
                 if not ((w < v < w + it) or (w + it < v < a - it) or (a - it < v < a))]
    print(it, w + it, a - it, sin_clase)                            # 86, 346, 434, [260, 346, 434, 520]
```

**Resultados de la validación:**

| Comprobación | Fuente | Este código | Estado |
|---|---|---|---|
| Ejemplo de hoja de cálculo (IAEA, p. 35) | $\theta$ = 0,1955 m³/m³; $D_s$ = 1,425 g/cm³ | 0,1955; 1,425 | ✔ |
| Ejemplo de conversión (IAEA, p. 2): $D_s$ = 1,6 y $U$ = 0,14 | "0.23 m³ m⁻³" | 0,224 | ✘ (errata, ver 8.3.4) |
| Volumen TDR (IAEA, Tabla 1.4) | ~320 cm³ | 320 cm³ | ✔ |
| Topp polinómica frente a lineal (IAEA, p. 59) | "equivalente" | Diferencia ≤ 0,010 m³/m³ para $\varepsilon_a$ de 5 a 30; 0,041 con $\varepsilon_a$ = 40 | ✔ en el rango agronómico |
| RMSE resistivo/capacitivo (ADLA, p. 14) | "factor of 2" | 2,05 (RMSE); 2,01 (MAE) | ✔ |
| Bandas de DFR | Texto: (520–430], (430–350], (350–260] | Código: límites 434 y 346; 4 lecturas sin clase | ✘ (ver 8.3.4) |

### 8.3.4 Erratas e inconsistencias de las fuentes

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

---

## 8.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Calcular $\theta$ con $D_s$ promedio (Ec. 8.3) | $D_s$ de la muestra distinta del promedio | Error sistemático (IAEA, p. 24) | Cilindro de volumen conocido (Ec. 8.2) |
| Clavar el cilindro con una tabla y un martillo | Inclinación y fracturas | $\theta$ y $D_s$ subestimadas (IAEA, p. 28) | Martillo deslizante o portacilindros coaxial |
| Cilindro de pared gruesa | Compresión | $D_s$ y $\theta$ sobrestimadas | Ec. (8.5) < 0,1; bisel agudo |
| Pesar horas después del muestreo | Evaporación | $\theta$ subestimada | Recipientes estancos; pesar en campo |
| Promediar masas brutas antes de calcular | Valores atípicos ocultos | Calibración sesgada (IAEA, p. 34) | Calcular por muestra; graficar $\theta$ y $D_s$ |
| Secar sustrato orgánico a 105 °C en plástico | Volatilización; recipiente fundido | $U$ sobrestimada; muestra perdida | Recipientes resistentes; considerar la materia orgánica |
| Muestras gravimétricas lejos de la cara de un capacitivo | Volúmenes medidos distintos | Calibración inútil (IAEA, p. 35) | Muestrear dentro de los 20 mm próximos a la cara sensible |
| Usar una sonda resistiva de electrodos desnudos con CC continua | Electrólisis y corrosión | Pérdida de función en pocas mediciones (CHO) | Alimentar solo durante la lectura; no usar para control automático |
| Fertirrigar con una sonda resistiva de electrodos desnudos | Más iones con la misma agua | Lectura "más húmeda" sin cambio de $\theta$ (ADLA, p. 4) | Medidor de matriz granular (tamponado) o capacitivo calibrado |
| Usar el índice 0–100 % de DFR como $\theta$ | Extremos de aire y agua libre | Decisiones de riego erróneas (caso 8.5) | Calibración gravimétrica por suelo (capítulo 10) |
| Instalar un capacitivo con un hueco de aire | Hueco de 0,2 mm: −28 % de permitividad (IAEA, p. 77) | Subestimación en seco | Instalar con lechada o con la herramienta de inserción; suelo húmedo |
| Usar la ecuación de Topp en arcilla expansiva o suelo orgánico | No válida (IAEA, p. 59) | Sesgo | Calibración específica en $c_0 t_t/(2L)$ (IAEA, Tabla 4.1) |
| Un solo sensor por sector | Volumen menor que el REV | Lectura no representativa | Al menos 2–3 sensores por cultivo (F5, p. 127) |
| Asumir que un sensor de bajo costo es intercambiable | Dispersión entre unidades del 58 al 76 % de la varianza (KUL) | Sesgo por unidad | Calibración individual (capítulo 11) |

---

## 8.5 Caso de estudio

**Advertencia:** las masas, las lecturas de los sensores y el tiempo TDR son hipotéticos. Las ecuaciones, los procedimientos y los parámetros provienen de IAEA, NAN, DFR y de los capítulos 4 a 6.

**Planteamiento.** En el franco del tomate (capítulo 6) hay instalados, a 0,15 m de profundidad, tres sensores:

- un TDR de 3 varillas de 20 cm;
- un SEN0193 leído con un ADC de 10 bits, con lecturas de referencia en aire de 520 y en agua de 260 (los ejemplos de DFR);
- una sonda resistiva de electrodos desnudos con $V_{ex}$ = 5 V y $R$ = 10 kΩ (como en NAN).

Se toman cuatro cilindros de 100 cm³ junto a los sensores para la referencia gravimétrica.

### Paso 1 — Referencia gravimétrica (Ecs. 8.1 y 8.2)

| Cilindro | Tara (g) | Bruto húmedo (g) | Bruto seco (g) | $M_w$ (g) | $M_d$ (g) | $U$ (g/g) | $\theta$ (m³/m³) | $D_s$ (g/cm³) |
|---|---|---|---|---|---|---|---|---|
| 1 | 52,10 | 205,40 | 183,95 | 21,45 | 131,85 | 0,1627 | 0,2145 | 1,318 |
| 2 | 51,84 | 207,12 | 185,22 | 21,90 | 133,38 | 0,1642 | 0,2190 | 1,334 |
| 3 | 52,37 | 203,85 | 182,60 | 21,25 | 130,23 | 0,1632 | 0,2125 | 1,302 |
| 4 | 51,95 | 206,30 | 184,70 | 21,60 | 132,75 | 0,1627 | 0,2160 | 1,328 |

**Resultado:**

- Media: $\bar\theta$ = 0,2155 m³/m³, con DE = 0,0027 m³/m³ y una incertidumbre típica de la media de 0,0027/√4 = 0,0014 m³/m³.
- $D_s$ media: 1,321 ± 0,014 g/cm³, coherente con 1,316 del capítulo 5, de modo que no hay indicio de compresión.
- La incertidumbre instrumental de un cilindro (balanza de 0,01 g, volumen ±0,5 cm³) es de 0,0006 m³/m³ (0,29 %). La variabilidad entre cilindros domina: es la del suelo, no la del método.

**Estado hídrico.** El agotamiento es $D_r$ = 1000 × (0,2505 − 0,2155) × 0,60 = 21,0 mm, por debajo de RAW = 33,1 mm. El agotamiento relativo es (0,2505 − 0,2155)/0,1310 = 0,267 < $p$ = 0,421, así que **no corresponde regar**.

### Paso 2 — TDR (Ecs. 8.11 a 8.13)

Tiempo de ida y vuelta medido: $t_t$ = 4,40 ns con $L$ = 0,20 m.

- $c_0 t_t/(2L)$ = 3,2977, de modo que $\varepsilon_a$ = 10,875;
- con la Ec. (8.12), $\theta$ = 0,2050 m³/m³; con la Ec. (8.13), 0,2032.

El error frente a la gravimetría es de −0,011 m³/m³, dentro de los ±0,02 m³/m³ de IAEA y del error de estimación de 0,013 de Topp. El TDR sin calibrar es utilizable en este suelo.

### Paso 3 — SEN0193 con la "calibración" del fabricante (Ec. 8.10)

Lectura: 445, lo que da $I$ = 100 × (520 − 445)/(520 − 260) = **28,8 %**. La lectura es mayor que 434, así que el programa de DFR la clasifica como **"Dry"**.

**Consecuencia:**

- Con la regla de DFR, un controlador regaría.
- La gravimetría indica que el suelo conserva el 73 % del agua disponible y está por encima del umbral de RAW.
- El índice 28,8 % tampoco es 0,288 m³/m³; ese valor sobrestimaría $\theta$ en 0,07.

El SEN0193 no es inútil: su lectura es repetible y puede calibrarse en $\theta$ (capítulo 10). Pero su escala de fábrica no tiene significado agronómico.

### Paso 4 — Sonda resistiva y fertirrigación (Ec. 8.7)

- **Antes de fertirrigar:** $A_o$ = 1,80 V, de modo que $R_s$ = 10 000 × 1,80/(5 − 1,80) = 5,625 kΩ.
- **Tras una fertirrigación que no cambia $\theta$** (supuesto): $A_o$ = 1,20 V, de modo que $R_s$ = 3,16 kΩ.

Con la Ec. (8.7), una $R_s$ menor se interpreta como suelo más húmedo. El sensor "ve" agua que no se añadió, que es el comportamiento que describe ADLA (p. 4). Si la sonda estuvo alimentada en continuo, la corrosión (CHO) añade una deriva que no se puede distinguir de la anterior.

### Paso 5 — Decisión

| Sensor | $\theta$ estimada | Error frente a la gravimetría | ¿Apto para riego automático? |
|---|---|---|---|
| Gravimetría (referencia) | 0,2155 ± 0,0014 | — | No (destructiva, 24 h) |
| TDR con Topp | 0,2050 | −0,011 | Sí, con verificación periódica |
| SEN0193 con índice de fábrica | 0,288 si se toma como $\theta$ (incorrecto) | +0,07 | No, hasta calibrarlo (capítulo 10) |
| Resistivo de electrodos desnudos | No calibrable de forma estable | Deriva con iones y corrosión | No |

```python
"""Caso 8.5 (datos hipotéticos). Requiere el módulo de la sección 8.3.3."""
tara = [52.10, 51.84, 52.37, 51.95]
bh = [205.40, 207.12, 203.85, 206.30]
bs = [183.95, 185.22, 182.60, 184.70]
tm, tv, ds = gravimetria(tara, bh, bs, 100.0)
print("theta_v:", tv.round(4), "media", tv.mean().round(4), "DE", tv.std(ddof=1).round(4),
      "u_media", (tv.std(ddof=1) / 2).round(4))
print("Ds:", ds.round(3), "media", ds.mean().round(3), "DE", ds.std(ddof=1).round(3))
print("u instrumental (cilindro 1):", round(float(u_theta_v(21.45, 100.0)), 5))
fc, wp, zr, p = 0.2505, 0.1195, 0.60, 0.421
dr = 1000 * (fc - tv.mean()) * zr
print("Dr =", round(dr, 1), "mm; RAW =", round(p * 1000 * (fc - wp) * zr, 1), "mm; fracción =",
      round((fc - tv.mean()) / (fc - wp), 3))
e = eps_tdr(4.40e-9, 0.20)
print("TDR: eps =", round(float(e), 3), "Topp =", round(float(topp(e)), 4), "lineal =", round(float(topp_lineal(e)), 4))
print("Índice SEN0193 =", round(indice_relativo(445, 520, 260), 1), "%")
print("Rs antes =", round(rs_divisor(1.80) / 1e3, 2), "kohm; después =", round(rs_divisor(1.20) / 1e3, 2), "kohm")
print("Cs equivalente con Ao = 2,5 / 1,2 V:", round(cs_desde_ao(2.5) * 1e12, 1), "/", round(cs_desde_ao(1.2) * 1e12, 1), "pF")
```

El último cálculo invierte la Ec. (8.9) para la tensión de salida de la página de producto (1,2 a 2,5 V). Da capacitancias equivalentes de 11 a 39 pF. Es un cálculo inverso a partir de NAN, no una especificación del fabricante.

---

## 8.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** Un productor propone sustituir sus sensores por muestreos gravimétricos diarios "porque son más exactos". ¿Qué le responde?

*Criterio de verificación:*
- La gravimetría tarda 24 h o más (secado a 105 °C hasta masa constante; IAEA, p. 24; F2, p. 75).
- Es destructiva: no puede repetirse en el mismo punto (F2), y la variabilidad espacial obliga a muestrear muchos puntos.
- Es la referencia para calibrar y auditar, no para seguir la evolución en el tiempo.

**A2.** ¿Por qué un sensor Watermark tolera la fertirrigación y una sonda de electrodos desnudos no, si ambos miden resistencia?

*Criterio de verificación:*
- El Watermark mide la resistencia de una matriz que contiene CaSO₄, que tampona la salinidad, con corriente alterna de 1 kHz o más. Además, mide tensión y no $\theta$ (IAEA, pp. 123–124).
- La sonda desnuda mide la resistencia del propio suelo, que depende de la concentración iónica (ADLA, p. 4), y con corriente continua se corroe (CHO).

**A3.** Según IAEA, ¿qué frecuencia base debería tener un sensor capacitivo para reducir el efecto de la conductividad, y qué implica para el SEN0193?

*Criterio de verificación:*
- IAEA pide "$\gg$ 100 MHz" y advierte que ni 250 MHz evitan el efecto (p. 75).
- El SEN0193 se excita a 870 kHz (NAN), más de 100 veces menos. Cabe esperar una alta sensibilidad a la CE y a la temperatura (capítulo 11).

**A4.** ¿Por qué cuatro muestras de 60 cm³ alrededor de un tubo de acceso bastan para calibrar una sonda de neutrones y no un capacitivo?

*Criterio de verificación:*
- La sonda de neutrones integra de 3 × 10⁴ a 28 × 10⁴ cm³.
- El capacitivo toma el 90 % de su señal de los 20 mm más próximos (IAEA, Tabla 1.4; p. 35). Las muestras quedan fuera de su volumen de medida.

### B. Problemas de cálculo

**B1.** Tara de 48,20 g, bruto húmedo de 182,64 g, bruto seco de 161,30 g, cilindro de 100 cm³. Calcule $U$, $\theta$ y $D_s$. Si el horizonte tiene un 15 % de piedras no porosas, ¿cuál es $\theta_{\text{hor}}$?

*Criterio de verificación:*
- $M_w$ = 21,34 g y $M_d$ = 113,10 g;
- $U$ = 0,1887 g/g; $\theta$ = 0,2134 m³/m³; $D_s$ = 1,131 g/cm³;
- $\theta_{\text{hor}}$ = 0,2134 × 0,85 = 0,1814 m³/m³ (Ec. 8.4).

**B2.** Una sonda TDR de $L$ = 0,30 m registra $t_t$ = 6,10 ns. Calcule $\varepsilon_a$ y $\theta$ con Topp (polinómica y lineal).

*Criterio de verificación:*
- $c_0 t_t/(2L)$ = 3,0479, de modo que $\varepsilon_a$ = 9,290;
- Ec. (8.12): $\theta$ = 0,1742; Ec. (8.13): 0,1745 m³/m³.

**B3.** En la sonda resistiva del caso ($V_{ex}$ = 5 V, $R$ = 10 kΩ), $A_o$ pasa de 2,50 V a 3,20 V sin riego. Calcule $R_s$ antes y después, e indique dos causas posibles además del secado.

*Criterio de verificación:*
- $R_s$ = 10,0 kΩ → 17,8 kΩ;
- causas posibles: lavado de sales (menos iones); corrosión u óxido en los electrodos, que aumenta la resistencia de contacto (CHO); variación de la temperatura (ADLA).

**B4.** ¿Cumple un cilindro de $D_i$ = 53 mm y $D_e$ = 56 mm la Ec. (8.5)? ¿Y el criterio de Hignett y Evett?

*Criterio de verificación:*
- (56² − 53²)/53² = 0,116 > 0,1: no cumple la Ec. (8.5);
- $r/R$ = 53/56 = 0,946 < 0,975: tampoco cumple el criterio de Hignett y Evett;
- con $D_e$ = 55 mm: 0,077 cumple la Ec. (8.5), pero $r/R$ = 0,964 sigue sin cumplir el criterio estricto.

**B5.** Con lecturas de referencia de 520 en aire y 260 en agua, ¿qué índice de DFR corresponde a una lectura de 390? Si la calibración gravimétrica del capítulo 10 diera $\theta = 0{,}52 - 0{,}00085\,L$ (relación hipotética), ¿qué $\theta$ corresponde? ¿Coinciden?

*Criterio de verificación:*
- $I$ = 100 × 130/260 = 50,0 %;
- $\theta$ = 0,52 − 0,3315 = 0,1885 m³/m³;
- no coinciden: el índice no es $\theta$.

---

## 8.7 Resumen de estado

1. La gravimetría (105 °C hasta masa constante, normalmente 24 h o más) es la referencia de calibración. Con cilindros de volumen conocido da $\theta$ y $D_s$ en la misma muestra; es destructiva y lenta, así que no sirve para seguir la humedad (IAEA; F2).
2. Ningún método indirecto mide $\theta$: el neutrónico cuenta neutrones lentos, el TDR mide un tiempo de viaje, el capacitivo una frecuencia o una tensión, el resistivo una resistencia. Todos requieren calibración, salvo el TDR convencional (±0,02 m³/m³) en suelos minerales comunes.
3. El resistivo de electrodos desnudos falla por corrosión con corriente continua (CHO) y por la concentración iónica (ADLA, R² de 0,13 a 0,63 con CE variable). El de matriz granular (corriente alterna, tampón de CaSO₄) mide tensión y es apto para programar riegos.
4. El SEN0193 (870 kHz, unos 2 USD) es repetible pero dispar entre unidades (58 a 76 % de la varianza, KUL). Su índice de aire y agua no es $\theta$: en el caso del capítulo marcaba "Dry" con el suelo al 73 % del agua disponible.
5. El capítulo 9 desarrolla la física de la permitividad (agua cerca de 80, aire cerca de 1, suelo seco de 3 a 7), la relación entre permitividad, capacitancia y frecuencia, y por qué la curva de fábrica falla según la textura, los Ultisoles (F2) y los sustratos.
