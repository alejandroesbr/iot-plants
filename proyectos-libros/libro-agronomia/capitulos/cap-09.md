# Capítulo 9 — Permitividad dieléctrica y principio capacitivo: por qué la curva de fábrica falla según el suelo y el sustrato

**Módulo 3 — Principios de medición de humedad y calibración de sensores**

**Prerrequisitos:**

- **Capítulo 8:**
  - Los métodos indirectos miden un sustituto.
  - $C_2 = g\,\varepsilon_a$ (Ec. 8.8).
  - SEN0193 a 870 kHz (Ec. 8.9).
  - Ecuación de Topp (Ecs. 8.12 y 8.13).
  - Gravimetría como referencia.
- **Capítulo 5:** $D_s$, $D_p$ y la porosidad $\phi = 1 - D_s/D_p$.
- **Capítulos 4 y 6:** franco del tomate, con $\theta_{FC}$ = 0,2505, $\theta_{WP}$ = 0,1195, RAW = 33,1 mm y $Z_r$ = 0,60 m.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **F2** | Jiménez *et al.* (2020), DYNA 87(213):75–79. Ultisol arenoso, sensores 5TE y EC-5. | `fuentes/DYNA_Ultisol_Capacitive.pdf`. Pp. 76–78. |
| **DEAN** | Dean, T. J. (1994). *The IH capacitance probe for measurement of soil water content*. Institute of Hydrology, Report 125. Wallingford. | `fuentes/Dean_1994_IH_Report125_Capacitance_Probe.pdf`. Pp. impresas 3–4 (PDF 8–9). |
| **AN1** | Decagon Devices (2011). *Calibration Equations for the ECH2O EC-5, ECH2O-TE and 5TE Sensors*. Application Note 13392-03. | `fuentes/METER_AN13392_Calibration_EC5_TE_5TE_2011.pdf`. Pp. 1–3. |
| **AN2** | Campbell, C. S., Campbell, G. S., Cobos, D. R. y Bissey, L. L. *Calibration and Evaluation of an Improved Low-Cost Soil Moisture Sensor*. Decagon, Application Note 13492 (PDF de 2009). Estudio del propio fabricante. | `fuentes/METER_AN13492_LowCost_SMS_Calibration.pdf`. Pp. 2–5, 8–9 y 12. |
| **MAN** | METER Group. *5TE Manual* (documento 20435; PDF de 2019). | `fuentes/METER_5TE_Manual_20435.pdf`. Pp. 8, 9, 13, 15 y 16 (página impresa = PDF − 4). |
| **V6** | Decagon Devices. *5TE Operator's Manual*, versión 6 (©2007–2010). Copia alojada por un distribuidor (labcell.com), no por el fabricante. | `fuentes/Decagon_5TE_Manual_v6_2010.pdf`. Pp. 1, 2, 8 y 12 (página impresa = PDF − 4). Solo se usa como contraste con MAN (sección 9.3.3). |
| **SOL** | METER Group. *SOLYX 14 Manual* (documento 20829). | `fuentes/METER_SOLYX14_Manual_20829.pdf`. Pp. 22–23 (PDF 26–27). |
| **SM301** | Cobos, D. R. y Campbell, C. S. *Water Content Measurement Methods and Field Applications*. Presentación de Decagon/METER (PDF de 2015, material retirado). | `fuentes/METER_SoilMoisture301_Presentation_2015.pdf`. Diapositivas 6, 24–26 y 30. |
| **ZHU** | Zhu, Y., Irmak, S., Jhala, A. J., Vuran, M. C. y Diotto, A. (2019). Time-domain and frequency-domain reflectometry type soil moisture sensor performance and soil temperature effects in fine- and coarse-textured soils. *Appl. Eng. Agric.*, 35(2), 117–134. https://doi.org/10.13031/aea.12908 | `fuentes/Zhu_2019_AEA_TDR_FDR_texto_exa.txt`, texto completo del repositorio abierto de la Universidad de Nebraska-Lincoln. Se cita por sección y tabla (Tablas 1, 2 y 5). |
| **IAEA**, **NAN**, **KUL** | Como en el capítulo 8. | Como en el capítulo 8. |

**Búsquedas y fuentes no obtenidas** (`exa` y `curl -L`, 28-nov-2026):

- **ZHU:** el PDF del repositorio de UNL (DigitalCommons) devolvió a `curl` un desafío de Cloudflare, que no se intentó eludir.
  - El texto completo se obtuvo con la función de lectura de `exa` sobre la misma URL pública.
  - No tiene números de página, por eso se cita por tabla y sección.
  - Las figuras con las ecuaciones de calibración específicas (Fig. 4) no están en el texto y no se usan.
- **Hilhorst (2000)**, *Soil Sci. Soc. Am. J.*: es de pago. Su ecuación y sus constantes se toman de la reproducción en MAN (p. 13).
- **Topp *et al.* (1980):** como en el capítulo 8, se toma de IAEA, MAN (Ec. 7, p. 15) y AN1 (Ec. 13).
- **Kizito *et al.* (2008)**, citado en F2 y SM301: no se buscó una copia abierta en esta sesión y no se usa.

**Método de verificación.**

- El módulo Python de la sección 9.3.2 reproduce la Tabla 1 de sensibilidades de AN2 y el rango de permitividad del agua de SM301 (diapositiva 26).
- Comprueba la equivalencia entre las formas en $\varepsilon_a$ (MAN) y en lectura cruda (AN1) de cuatro ecuaciones de conversión.
- Evalúa las Ecs. 5 y 6 de F2 contra los rangos que F2 informa en su texto.
- Calcula los cocientes de RMSE de ZHU.
- Los valores de V6 se contrastaron uno por uno con MAN (sección 9.3.3).

---

## 9.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Explicar con cifras por qué el agua (cerca de 80) domina la permitividad aparente de un suelo, frente al aire (1) y a los minerales (de 3 a 7 típicamente). Distinguirá la permitividad de los *minerales* de la del *suelo seco*, que es menor porque incluye aire.
2. Relacionar la permitividad con la capacitancia (Ec. 9.1) y con la frecuencia de un oscilador LC (Ec. 9.2). Justificará por qué la frecuencia de trabajo del sensor condiciona su sensibilidad a la conductividad eléctrica.
3. Usar el modelo de mezcla (Ecs. 9.3 a 9.5) para cuantificar cuánto error producen la densidad aparente, la permitividad mineral y la temperatura cuando se usa una curva genérica. Reproducirá la Tabla 1 de AN2 con un error menor del 1,5 %.
4. Leer evidencia publicada de fábrica frente a calibración específica en tres casos:
   - texturas contrastantes (ZHU);
   - un Ultisol arenoso (F2);
   - sustratos sin suelo (AN1, MAN, AN2).
5. Elegir la ecuación de conversión de $\varepsilon_a$ a $\theta$ según el medio. Detectará cuándo una ecuación cuadrática de sustrato sale de su rango válido.

### Alcance

**Este capítulo cubre:**

- la física del principio capacitivo;
- la evidencia de por qué falla la curva genérica.

**Este capítulo no cubre:**

- El diseño del protocolo multipunto (6 a 8 puntos), el ajuste de modelos (lineal, polinómico, potencial, exponencial) y las métricas MAE, RMSE, $R^2$, $d$ y $c$. Corresponden al **capítulo 10**. Aquí las ecuaciones de F2 se usan ya ajustadas.
- La corrección por temperatura y por conductividad eléctrica, y la dispersión entre unidades. Corresponden al **capítulo 11**.

**Advertencia de procedencia (criterio editorial).** Varias fuentes de este capítulo (AN1, AN2, MAN, V6, SOL, SM301) son del fabricante de los sensores 5TE, EC-5 y SOLYX 14. Se usan para lo que un fabricante documenta con autoridad: especificaciones, ecuaciones publicadas y el modelo físico. Sus conclusiones de desempeño (por ejemplo, "no requiere calibración en suelos minerales", AN2) se contrastan con estudios independientes (F2, ZHU).

---

## 9.2 Fundamento físico y matemático

### 9.2.1 Qué es la permitividad y por qué el agua domina

La **permitividad relativa** $\varepsilon_r$ (o constante dieléctrica) mide cuánto se polariza un material bajo un campo eléctrico, en relación con el vacío. DEAN (p. 3) la define como el momento dipolar eléctrico por unidad de volumen.

La molécula de agua tiene un dipolo permanente, porque el centro de la carga negativa no coincide con el de la positiva. Por eso sigue con facilidad un campo alterno y aporta una permitividad muy alta (DEAN, p. 4).

**Tabla 9.1 — Permitividad relativa de los componentes del suelo según las fuentes.**

| Componente | Valor | Fuente |
|---|---|---|
| Aire | 1 | DEAN (p. 3); MAN (p. 15: "1 (air) to 80 (water)"); SM301 (diap. 6) |
| Agua libre | 80; "around 80 at room temperature" | DEAN (p. 3); AN2 (p. 3); MAN (p. 15) |
| Agua según la temperatura | 71 a 85 (de 45 a 5 °C) | SM301 (diap. 26); Ec. 9.6 |
| Sólidos del suelo | "of the order 3 to 5" | DEAN (p. 3) |
| Minerales del suelo | 3 a 16, "but a value of 4 is often used" | AN2 (p. 2); SM301 (diap. 6) |
| Minerales del suelo (típico) | "typically 3-7" | SM301 (diap. 25) |
| Minerales de titanio | más de 100 | SM301 (diap. 25) |
| Materia orgánica | 2 a 5 | SM301 (diap. 6) |
| Hielo | 5 | SM301 (diap. 6) |

**Lectura (criterio editorial).** El rango "3 a 7" que el índice maestro asigna al "suelo mineral seco" procede de SM301 (diap. 25) y se refiere a los **minerales**, es decir, a la fase sólida. Un suelo seco es sólido más aire, y su permitividad aparente es *menor*: entre 2,1 y 4,0 según el modelo de mezcla (Ec. 9.6, sección 9.2.4). En adelante:

- se llama $\varepsilon_s$ a la permitividad de los sólidos;
- se llama $\varepsilon_{b,\text{seco}}$ a la del suelo seco.

**Consecuencia.** El contraste entre 80 y un fondo de 2 a 4 explica por qué la permitividad aparente $\varepsilon_a$ es un buen sustituto de $\theta$: unos pocos centésimos de agua por volumen cambian $\varepsilon_a$ más que cualquier variación razonable del resto del medio. DEAN (p. 3) lo resume así: la constante dieléctrica del compuesto "is very sensitive to the proportion of water present". Lo que *no* explica el contraste es la forma exacta de la curva $\theta(\varepsilon_a)$, que depende del medio (sección 9.2.4).

### 9.2.2 De la permitividad a la capacitancia y a la frecuencia

**Capacitancia.** La capacitancia es una propiedad geométrica de los conductores multiplicada por la permitividad del medio entre ellos. Para dos placas paralelas (DEAN, Ecs. 2.2 a 2.5):

$$
C = g\,\varepsilon_0\,\varepsilon_r, \qquad g = \frac{A}{d} \tag{9.1}
$$

donde:

- $C$ es la capacitancia (F);
- $g$ es el factor geométrico (m); para placas paralelas, $g = A/d_s$;
- $A$ es el área de las placas (m²) y $d_s$ su separación (m);
- $\varepsilon_0$ = 8,854 × 10⁻¹² F/m es la permitividad del vacío (DEAN la redondea a 8,85 pF/m);
- $\varepsilon_r$ es la permitividad relativa del medio, adimensional. En suelo, el sensor ve la permitividad aparente $\varepsilon_a$.

Es la misma relación que la Ec. 8.8 ($C_2 = g\,\varepsilon_a$) del capítulo 8, con $\varepsilon_0$ explícita.

- **Ejemplo:** placas de 1 cm² separadas 1 cm dan 0,0885 pF en aire, 0,354 pF con $\varepsilon_r$ = 4 y 7,08 pF en agua.
- **Límite:** DEAN (p. 3) advierte que para electrodos reales, como varillas o cilindros, $g$ no se puede calcular de forma analítica y debe obtenerse de manera empírica.

**Frecuencia del oscilador.** Una forma directa de medir $C$ es incluir el condensador en el circuito sintonizado de un oscilador y medir su frecuencia (DEAN, Ec. 2.6):

$$
f = \frac{1}{2\pi\sqrt{L\,C_{\text{tot}}}} \tag{9.2}
$$

donde:

- $f$ es la frecuencia de oscilación (Hz);
- $L$ es la inductancia del oscilador (H);
- $C_{\text{tot}}$ es la capacitancia total (F). Incluye la del suelo, $g\varepsilon_0\varepsilon_a$, más las capacitancias fijas del circuito impreso, $C_{\text{fija}}$ (DEAN, p. 3).

**Ejemplo con valores hipotéticos** (no corresponden a ningún sensor comercial): $L$ = 100 nH, $C_{\text{fija}}$ = 20 pF y $g\varepsilon_0$ = 1 pF.

| Medio | $\varepsilon_a$ | $f$ |
|---|---|---|
| Aire | 1 | 109,8 MHz |
| Suelo seco | 2,3 | 106,6 MHz |
| Suelo húmedo | 10 | 91,9 MHz |
| Suelo húmedo | 20 | 79,6 MHz |
| Agua | 80 | 50,3 MHz |

De este ejemplo se extraen dos lecciones:

1. **La relación no es lineal.** $f$ varía con $1/\sqrt{C}$, así que la conversión de frecuencia a $\varepsilon_a$ ya es una calibración del fabricante, previa a la conversión de $\varepsilon_a$ a $\theta$.
2. **La capacitancia fija comprime la escala.** Entre aire y agua, la frecuencia cambia en un factor de 2,18 en lugar de $\sqrt{80}$ = 8,94. Cuanto mayor es $C_{\text{fija}}$ respecto de $g\varepsilon_0\varepsilon_a$, menor es la sensibilidad. Por eso dos sondas "iguales" con tolerancias distintas en $C_{\text{fija}}$ requieren calibración individual (criterio editorial; capítulo 11).

**Por qué importa la frecuencia.** Las fuentes coinciden en el sentido del efecto pero difieren en los umbrales.

- **DEAN (p. 4):**
  - Por debajo de unos 30 MHz, las cargas en las superficies de los poros actúan como dipolos gruesos (polarización interfacial). Pueden dar constantes dieléctricas "of several thousand".
  - Esos efectos fueron la causa de los resultados anómalos de los primeros intentos.
  - La ventana fiable va de 30 MHz a 1–2 GHz; por encima, el agua deja de seguir el campo.
- **AN2 (pp. 4–5):**
  - El suelo se modela como un condensador (proporcional a la permitividad) en serie con una resistencia (asociada a la conductividad eléctrica).
  - La mayoría de los sensores capacitivos no separan ambos componentes, así que la parte resistiva "adds to the apparent capacitance".
  - Al subir la frecuencia baja el peso relativo de la conductividad. En suelos no salinos bastan de 1 a 10 MHz.
  - Los sensores a 6 MHz (EC-10, EC-20) tienen efectos de conductividad despreciables hasta cerca de 1 dS/m.
  - Los de 70 MHz los tienen despreciables hasta cerca de 10 dS/m, ambos referidos a la conductividad del agua de poro.

**Divergencia entre fuentes.** DEAN exige más de 30 MHz; AN2 acepta de 1 a 10 MHz en suelos no salinos. Ambas coinciden en que **a mayor frecuencia, menor interferencia de la salinidad**.

**Consecuencia para el SEN0193 (criterio editorial).** Este sensor opera a 870 kHz (NAN; capítulo 8), por debajo de ambos umbrales. Cabe esperar que su lectura incorpore la conductividad del medio, lo que es crítico en sustratos fertirrigados. El capítulo 11 lo trata.

**Agua ligada.** El agua adsorbida en arcillas y materia orgánica no es libre (AN2, pp. 3–4):

- su frecuencia de relajación puede caer por debajo de la frecuencia de trabajo de los TDR y TDT;
- el efecto es despreciable en suelos gruesos con poca materia orgánica;
- puede producir una "substantial underestimation" en suelos muy arcillosos;
- los capacitivos, que operan a frecuencias menores, no están sujetos a este error salvo cuando el suelo se congela.

**Volumen de medida y huecos de aire** (AN2, p. 5):

- El campo es más intenso junto a la superficie del sensor y decae con la distancia.
- Las heterogeneidades distorsionan el campo de forma no lineal.
- "Any air gaps between the sensor and the medium it senses cause large errors in the measured permittivity."

Un hueco de aire suma una capa de $\varepsilon$ = 1 justo donde el campo pesa más. Ninguna calibración de laboratorio compensa una mala instalación en campo.

### 9.2.3 Modelo de mezcla dieléctrica

Para relacionar $\varepsilon_a$ con $\theta$ se combinan las fracciones de volumen de cada fase. SOL (p. 22, Ec. 12) presenta la forma generalizada:

$$
\varepsilon_b = \left[\theta\,\varepsilon_w^{\beta} + v_s\,\varepsilon_s^{\beta} + (1-\theta-v_s)\,\varepsilon_{\text{aire}}^{\beta}\right]^{1/\beta} \tag{9.3}
$$

donde:

- $\varepsilon_b$ es la permitividad aparente de la mezcla (suelo o sustrato), adimensional. Equivale al $\varepsilon_a$ que reporta el sensor; SOL y AN2 escriben $\varepsilon_b$, de *bulk*.
- $\theta$ es la humedad volumétrica (m³/m³).
- $\varepsilon_w$ es la permitividad del agua: cerca de 80; SOL la escribe $\varepsilon_p$.
- $v_s$ es la fracción de volumen de sólidos (m³/m³); SOL la escribe $\phi$. Aquí se cambia de símbolo porque el libro reserva $\phi$ para la porosidad: $v_s = 1 - \phi$.
- $\varepsilon_s$ es la permitividad de los sólidos (minerales u orgánicos).
- $\varepsilon_{\text{aire}}$ = 1.
- $\beta$ es un exponente empírico. SOL (p. 23) indica que para suelos "is often set to 0.5". DEAN (Ec. 2.7, p. 4) lo llama $\alpha$:
  - vale 1 si las fases forman capas paralelas al campo y −1 si están en serie;
  - el valor de 0,5 "describes experimental data reasonably well" y coincide con el modelo de índice de refracción;
  - SM301 (diap. 21–26) usa 0,65 en su análisis.

Despejando $\theta$ (forma de SOL, Ec. 13, con el signo corregido; véase la errata 1 de la sección 9.3.4):

$$
\theta = \frac{\varepsilon_b^{\beta} - v_s\left(\varepsilon_s^{\beta} - \varepsilon_{\text{aire}}^{\beta}\right) - \varepsilon_{\text{aire}}^{\beta}}{\varepsilon_w^{\beta} - \varepsilon_{\text{aire}}^{\beta}} \tag{9.4}
$$

con la fracción de sólidos obtenida de las densidades (AN2, p. 2; capítulo 5):

$$
v_s = \frac{D_s}{D_p} \tag{9.5}
$$

donde:

- $D_s$ es la densidad aparente (g/cm³);
- $D_p$ es la densidad de partícula (g/cm³). AN2 usa 2,65 como valor nominal.

**Comprobación.** Con $\beta$ = 0,5, $\varepsilon_w$ = 81, $\varepsilon_s$ = 4 y $\varepsilon_{\text{aire}}$ = 1, la Ec. 9.4 se reduce a $\theta = (\sqrt{\varepsilon_b} - v_s - 1)/8$, que es la Ec. 14 de SOL (p. 23). Con $\varepsilon_b$ = 16 y $v_s$ = 0,5, ambas dan 0,3125 m³/m³ (sección 9.3.2).

**Lo que la Ec. 9.4 enseña.** SOL (p. 22) es explícito:

> "factors other than water content affect the reading, so there can't be a universal calibration equation relating water content to dielectric for soil."

En la Ec. 9.4, $\theta$ depende de $\varepsilon_b$ (lo que mide el sensor), pero también de:

- $D_s$ y $D_p$, a través de $v_s$;
- $\varepsilon_s$, la mineralogía;
- $\varepsilon_w$, que varía con la temperatura y con el agua ligada.

Una curva de fábrica fija implícitamente todos esos parámetros.

### 9.2.4 Cuánto pesa cada parámetro: sensibilidades y suelo seco

**Sensibilidades.** AN2 (Tabla 1, p. 3) evalúa la Ec. 9.4 con valores nominales: $\varepsilon_b$ = 10, $\varepsilon_w$ = 80, $\varepsilon_s$ = 4, $D_s$ = 1,3 g/cm³, $D_p$ = 2,65 g/cm³ y $\beta$ = 0,5. Con ellos, $\theta$ = 0,2104 m³/m³. La tabla da el cambio porcentual de cada parámetro que produce un error de 0,01 m³/m³ (1 % de humedad volumétrica):

**Tabla 9.2 — Sensibilidades de la Ec. 9.4 (AN2, Tabla 1) y su reproducción en Python.**

| Parámetro | AN2 (%) | Reproducción (%) | Lectura |
|---|---|---|---|
| $\varepsilon_b$ (lectura del sensor) | −5 | +5,02 | Se necesita un 5 % de exactitud en $\varepsilon_b$ para lograr 0,01 m³/m³ |
| $\varepsilon_w$ | 8,5 | −8,44 | Un 8,5 % de error en el agua, equivalente a unos 17 °C a 0,5 %/°C, da 0,01 |
| $\varepsilon_s$ | 16,2 | −16,19 | Pasar de 4 a 4,65 ya da 0,01 m³/m³ |
| $D_s$ | 16,2 | −16,19 | Pasar de 1,30 a 1,51 g/cm³ da 0,01 m³/m³ |
| $D_p$ | −16,4 | +16,19 | — |

- **Magnitudes:** coinciden dentro del 1,3 %.
- **Signos:** están invertidos de forma sistemática. Es una convención, porque AN2 no indica si el cambio de 0,01 es una subida o una bajada; en la reproducción se usa la subida.

AN2 (p. 3) concluye que:

- solo por la variación de densidad aparente entre 0,8 y 1,8 g/cm³ la Ec. 9.4 cambia en 0,05 m³/m³ (la reproducción da 0,0475);
- el límite de exactitud de una curva genérica en suelos minerales agrícolas es de ±2,5 %;
- "a claim that any dielectric sensor has absolute accuracy, independent of soil type, of 1% is overstatement."

La variación de $\varepsilon_s$ entre 3 y 7 desplaza $\theta$ en 0,056 m³/m³ con los parámetros de AN2, y en 0,049 m³/m³ con los de SM301 ($\beta$ = 0,65, $\varepsilon_w$ = 78,5, $D_s$ = 1,4). SM301 (diap. 25) lo resume como "±2.5% VWC error".

**Permitividad del suelo seco.** Con $\theta$ = 0 y $\beta$ = 0,5, la Ec. 9.3 da (derivación propia):

$$
\varepsilon_{b,\text{seco}} = \left[1 + v_s\left(\sqrt{\varepsilon_s} - 1\right)\right]^2 \tag{9.6}
$$

donde $\varepsilon_{b,\text{seco}}$ es la permitividad aparente del suelo seco y los demás símbolos son los de la Ec. 9.3.

- Con $D_s$ entre 1,2 y 1,6 g/cm³ y $\varepsilon_s$ entre 4 y 7, resulta $\varepsilon_{b,\text{seco}}$ de 2,1 a 4,0.
- Para el franco del tomate ($D_s$ = 1,316) da de 2,24 a 3,30.
- Por coherencia, la ecuación de Topp se anula en $\varepsilon_a$ = 1,88.
- **Implicación práctica (criterio editorial):** un sensor bien calibrado en un suelo seco al aire debe leer $\varepsilon_a$ de 2 a 4, no de 3 a 7. Una lectura mayor en un medio seco sugiere sales, minerales de alta permitividad o un error de instalación.

MAN (p. 13) usa un término distinto: el "offset" $\varepsilon_{\sigma_b=0}$, "loosely representing the dielectric of the dry soil".

- Hilhorst recomienda 4,1.
- METER encontró que 6 da mejores resultados.

Es un parámetro empírico del modelo de conductividad de poro, no una medida de permitividad del suelo seco. Que sea mayor que el intervalo de 2 a 4 de la Ec. 9.6 confirma que **no** debe usarse como estimación de $\varepsilon_{b,\text{seco}}$ (criterio editorial).

**Temperatura del agua.** MAN (Ec. 3, p. 13) reproduce la relación lineal que usa Hilhorst (2000) para el agua de poro:

$$
\varepsilon_w(T) = 80{,}3 - 0{,}37\,(T - 20) \tag{9.7}
$$

donde:

- $\varepsilon_w$ es la permitividad del agua (adimensional);
- $T$ es la temperatura del suelo (°C).

Valores que da la ecuación:

- 85,85 a 5 °C, 78,45 a 25 °C y 71,05 a 45 °C;
- el intervalo de 71,05 a 85,85 reproduce el de "71 – 85 (45 to 5 °C)" de SM301 (diap. 26);
- la pendiente relativa es de 0,46 %/°C a 20 °C, coherente con "about 0.5%/C" (AN2, p. 3; SOL, p. 22).

Efecto sobre la humedad, a $\theta \approx$ 0,21:

- un cambio de ±10 % en $\varepsilon_w$ ($\approx$ ±20 °C) desplaza $\theta$ entre +0,0129 y −0,0110 m³/m³;
- AN2 (p. 3) da ±1,2 %, que la reproducción confirma;
- el efecto crece con la humedad.

**Matiz de SOL (p. 22).** El efecto de la temperatura sobre el agua del suelo "is harder to predict, and depends on how tightly the water is bound". SOL advierte que "not correcting the dielectric constant for temperature often gives better water content than correcting it". La corrección por temperatura se trata en el capítulo 11.

### 9.2.5 Por qué falla la curva genérica: tres evidencias

**Evidencia 1 — Textura (ZHU).** ZHU compararon seis sensores en lisímetros de 1,6 m de profundidad y 0,71 m de diámetro, con la sonda de neutrones calibrada gravimétricamente como referencia y dos ciclos de secado. Los suelos fueron (Tabla 2):

- un **franco limoso** Hastings: 31 % de arena, 17 % de arcilla, 3,2 % de materia orgánica, $D_s$ = 1,35 g/cm³, capacidad de campo 0,34 m³/m³;
- un **arenoso franco**: 77 % de arena, 7 % de arcilla, 1,1 % de materia orgánica, $D_s$ = 1,54 g/cm³, capacidad de campo 0,19 m³/m³.

El análisis estadístico se hizo "using the manufacturers' factory calibration parameters" (sección *Statistical Analyses*).

**Tabla 9.3 — RMSE (m³/m³) con calibración de fábrica, datos combinados de ambos ciclos (ZHU, Tabla 5).**

| Sensor | Franco limoso (alto θ / bajo θ / total) | Arenoso franco (alto θ / bajo θ / total) | Cociente limoso/arenoso (total) |
|---|---|---|---|
| 5TE | 0,026 / 0,066 / 0,041 | 0,025 / 0,027 / 0,025 | 1,64 |
| 10HS | 0,076 / 0,070 / 0,074 | 0,062 / 0,037 / 0,057 | 1,30 |
| SM150 | 0,151 / 0,139 / 0,147 | 0,051 / 0,046 / 0,050 | 2,94 |
| CS616 vertical | 0,223 / 0,262 / 0,234 | 0,034 / 0,033 / 0,034 | 6,88 |
| CS616 horizontal | 0,078 / 0,062 / 0,074 | 0,012 / 0,020 / 0,014 | 5,3 |
| TDR300, modo estándar | 0,149 / 0,182 / 0,162 | 0,035 / 0,029 / 0,034 | 4,8 |
| TDR300, modo de alta arcilla | 0,026 / 0,061 / 0,043 | — | — |

Lecturas:

- El **mismo sensor**, con su curva de fábrica, comete más error en el suelo fino que en el grueso. Pasa en todos los casos de la tabla, con factores de 1,3 a 6,9.
- El 5TE, el mejor en franco limoso, multiplica su error por 2,5 a bajo $\theta$ (0,026 frente a 0,066). Es justo el rango donde se decide regar.
- El TDR300 en modo de alta arcilla funcionó mejor en el franco limoso, con 17 % de arcilla, aunque el fabricante reserva ese modo para más de 27 %. ZHU lo atribuye a la necesidad de calibrar por suelo.
- Ninguno de los RMSE de fábrica *combinados* del franco limoso (de 0,041 a 0,234) queda por debajo de la especificación genérica de ±0,03 m³/m³ del 5TE (MAN, p. 8).

**Evidencia 2 — Ultisol arenoso (F2).** F2 enterró sensores 5TE y EC-5, ambos a unos 70 MHz (p. 76), en baldes con un Ultisol arenoso:

- 789 g/kg de arena;
- $D_s$ declarada de 1,43 g/cm³;
- capacidad de campo de 0,096 m³/m³ según la curva de retención (p. 77).

Los dejó secar durante 51 días con control gravimétrico. Las calibraciones exponenciales resultantes son:

$$
\theta = 0{,}0181\,e^{9{,}8851\,\theta_{5TE}} \quad (R^2 = 0{,}985;\ \text{F2, Ec. 5, p. 77}) \tag{9.8}
$$

$$
\theta = 0{,}0345\,e^{6{,}7043\,\theta_{EC\text{-}5}} \quad (R^2 = 0{,}991;\ \text{F2, Ec. 6, p. 78}) \tag{9.9}
$$

donde:

- $\theta$ es la humedad corregida (m³/m³);
- $\theta_{5TE}$ y $\theta_{EC\text{-}5}$ son las lecturas con la curva de fábrica (m³/m³). Corresponden a $\theta_{\text{fab}}$ en la notación del libro.

Lo que muestran las ecuaciones (verificado en la sección 9.3.2):

- **Sobreestimación en el rango útil.** Con el 5TE, las lecturas de fábrica entre 0,11 y 0,26 corresponden a valores reales de 0,054 a 0,237. F2 (p. 77) informa de 0,06 a 0,23. La curva de fábrica y la corregida se cruzan en $\theta \approx$ 0,275. Por encima de ese punto la fábrica *subestima*, como F2 describe para lecturas mayores de 0,26.
- **El sensor sin calibrar nunca "vio" la capacidad de campo.** La lectura mínima de fábrica fue 0,11, por encima de la capacidad de campo de 0,096 (F2, p. 77). Según la Ec. 9.8, la capacidad de campo real corresponde a una lectura de fábrica de 0,169. Un regante que usara la lectura de fábrica creería que el suelo estaba siempre sobre capacidad de campo y nunca regaría.
- **EC-5:** sobreestima en todo el rango observado; su cruce con la curva corregida está en 0,342, por encima del máximo medido.
- **Mejora con la calibración específica** (F2, Tabla 2, p. 78):
  - el RMSE baja de 0,065 a 0,012 m³/m³ en el 5TE (5,4 veces);
  - y de 0,045 a 0,011 en el EC-5 (4,1 veces).

**Evidencia 3 — Sustratos.** En sustratos, $D_s$ es mucho menor y la fase sólida es orgánica o artificial. Además, el rango de $\theta$ llega a 0,5–0,7. El propio fabricante publica ecuaciones distintas por medio:

- MAN, Ecs. 8 a 10, p. 16, en función de $\varepsilon_a$;
- AN1, Ecs. 15 a 17, p. 3, en la unidad cruda "Serial" = 50 $\varepsilon_a$ (MAN, p. 15).

**Tabla 9.4 — Humedad (m³/m³) que asigna cada ecuación del 5TE a la misma lectura $\varepsilon_a$.**

| $\varepsilon_a$ | Mineral (Topp; MAN Ec. 7) | Modelo de mezcla ($D_s$ 1,316; $\varepsilon_s$ 4) | Maceta (MAN Ec. 8) | Lana de roca (MAN Ec. 9 corregida) | Perlita (MAN Ec. 10) |
|---|---|---|---|---|---|
| 6 | 0,103 | 0,120 | 0,118 | 0,360 | 0,208 |
| 8 | 0,148 | 0,168 | 0,212 | 0,444 | 0,283 |
| 12 | 0,226 | 0,248 | 0,364 | 0,572 | 0,407 |
| 16 | 0,291 | 0,315 | 0,476 | 0,646 | 0,498 |
| 20 | 0,345 | 0,375 | 0,557 | 0,667 | 0,554 |

Las ecuaciones de los medios tienen estos dominios y condiciones de ajuste:

- **Maceta:** mezcla de turba y perlita Sunshine con conductividad de 1 a 3 dS/m (AN1, p. 3).
- **Lana de roca:** mediciones a 2 y 5 dS/m, promedio de seis posiciones, con una desviación de alrededor del 5 % (AN1, p. 3).
- **Perlita:** de 1 a 2 dS/m (AN1, p. 3).

Lecturas:

- Para $\varepsilon_a$ = 12, la ecuación de maceta da 0,138 m³/m³ más que Topp y la de lana de roca, 0,346 más. Usar la curva mineral en un sustrato subestima la humedad y conduce a **regar de más**.
- **Las cuadráticas tienen un máximo.** La de lana de roca alcanza su vértice en $\varepsilon_a$ = 19,5 y la de perlita en 24,5. Más allá, la curva *decrece*: una lectura mayor daría menos humedad, lo que no tiene sentido físico. Es el límite superior de validez de esas ecuaciones (criterio editorial). En la Tabla 9.4, la lana de roca a $\varepsilon_a$ = 20 ya está en ese límite.
- **Contrapunto del fabricante.** AN2 (pp. 8–9) encontró con el EC-5 que una sola ecuación lineal sirve para tres mezclas de maceta (R² = 0,977), "regardless of potting soil mixture or electrical conductivity". También advierte que esa calibración difiere de la de suelos minerales "due to large difference in bulk density".

**Contrapunto de AN2 para suelos minerales.** AN2 calibró cinco EC-5 en cuatro suelos (de arena de duna a la arcilla Houston Black) y con varias conductividades. Halló que 11 de 12 pendientes no diferían de forma significativa (Tabla 3, p. 8) y concluyó que "the sensor will not require calibration when used in mineral soils" (p. 8).

Pero las pendientes publicadas van de 9,8 a 13,4 × 10⁻⁴ m³/m³ por mV, es decir, de −17,6 % a +12,6 % respecto de la ecuación genérica del EC-5 (11,9 × 10⁻⁴; AN1, Ec. 2). Un cambio de 100 mV se traduce en un cambio de humedad de 0,098 a 0,134 m³/m³ según el suelo.

**Conciliación (criterio editorial).**

- AN2 trabajó con suelos tamizados y empaquetados en el laboratorio, del propio fabricante, y con una prueba de significación de pendientes.
- F2 y ZHU trabajaron con suelos más cercanos al campo, como lisímetros y baldes de 51 días, y midieron el error absoluto.
- Que las pendientes "no difieran significativamente" no implica que el error sea menor de 0,03 m³/m³.
- SM301 (diap. 30) enumera los casos en que "generic calibrations fail":
  - suelos orgánicos;
  - suelos volcánicos;
  - mineralogía anómala;
  - conductividad muy alta;
  - medios sin suelo ("potting soil, peat, rockwool, perlite, cocus");
  - estudios que requieren "better than about 0.03 m³/m³ accuracy".

  El riego por umbral en el rango bajo de $\theta$ suele estar en el último caso.

---

## 9.3 Implementación práctica

### 9.3.1 Procedimiento para elegir la ecuación de conversión

1. **Identifique qué entrega el sensor.** Puede ser $\varepsilon_a$ (5TE, TEROS), una cuenta cruda (Serial = 50 $\varepsilon_a$ en el 5TE; mV o Raw en el EC-5) o un índice sin significado físico (SEN0193, capítulo 8). Solo si existe $\varepsilon_a$ tienen sentido la Tabla 9.4 y la Ec. 9.4.
2. **Clasifique el medio.**
   - Suelo mineral "típico": puede usarse Topp, con ±0,03 m³/m³ en suelos con conductividad del extracto menor de 10 dS/m (MAN, p. 15).
   - Suelo fino, arcilloso u orgánico, Ultisol, Andisol o mineralogía anómala: requiere calibración específica.
   - Sustrato: ecuación del medio o calibración propia.
3. **Compruebe el seco.**
   - Instale el sensor en el medio seco al aire, sin huecos, y lea $\varepsilon_a$.
   - Compárelo con la Ec. 9.6: entre 2 y 4 en suelos minerales.
   - Si la lectura es mucho mayor, sospeche sales o mineralogía especial.
4. **Compruebe el saturado.** Calcule $\theta$ con la ecuación candidata en el medio saturado y compárela con la porosidad total $\phi = 1 - D_s/D_p$ (capítulo 5). Una ecuación que da $\theta > \phi$ no es válida para ese medio.
5. **Verifique el rango válido de las cuadráticas.** Las lecturas por encima del vértice (19,5 en lana de roca, 24,5 en perlita) no se convierten; se registran como "fuera de rango".
6. **Cuantifique el error genérico con la Ec. 9.4.** Si la incertidumbre de $D_s$ o de $\varepsilon_s$ produce un error comparable a la diferencia entre $\theta_{FC}$ y el umbral de riego, la calibración específica es obligatoria (capítulo 10).
7. **Si calibra**, tome muestras gravimétricas de volumen conocido junto al sensor (capítulo 8, sección 8.3.1). El protocolo de 6 a 8 puntos y el ajuste se desarrollan en el capítulo 10.

### 9.3.2 Implementación en Python y validación

El módulo implementa las Ecs. 9.1 a 9.9 y las ecuaciones de la Tabla 9.4, y reproduce las cifras publicadas.

```python
"""cap09_permitividad.py — Capítulo 9: permitividad, modelo de mezcla y
calibraciones por suelo y sustrato. Requiere numpy y scipy."""
import numpy as np
from scipy.optimize import brentq

# --- Ec. 9.1 y 9.2: capacitancia y frecuencia de un oscilador LC (DEAN) ---
EPS0 = 8.854e-12  # F/m

def capacitancia_placas(eps_r, area_m2, sep_m):
    """Ec. 9.1: C = eps0 * eps_r * A / d (en F)."""
    return EPS0 * eps_r * area_m2 / sep_m

def frecuencia_lc(L_h, C_f):
    """Ec. 9.2: f = 1 / (2 pi sqrt(L C)) (en Hz)."""
    return 1.0 / (2.0 * np.pi * np.sqrt(L_h * C_f))

# --- Ec. 9.3 a 9.5: modelo de mezcla (SOLYX Ecs. 12-13; AN2 Ec. 2) ---
def theta_mezcla(eps_b, rho_b, rho_s=2.65, eps_s=4.0, eps_w=80.0,
                 eps_aire=1.0, beta=0.5):
    """Ec. 9.4 con el signo corregido (véase la errata 1 de 9.3.4)."""
    phi = rho_b / rho_s                                   # Ec. 9.5
    num = eps_b**beta - phi * (eps_s**beta - eps_aire**beta) - eps_aire**beta
    return num / (eps_w**beta - eps_aire**beta)

def eps_mezcla(theta, rho_b, rho_s=2.65, eps_s=4.0, eps_w=80.0,
               eps_aire=1.0, beta=0.5):
    """Ec. 9.3: permitividad aparente de la mezcla."""
    phi = rho_b / rho_s
    s = theta * eps_w**beta + phi * eps_s**beta + (1 - theta - phi) * eps_aire**beta
    return s ** (1.0 / beta)

# --- Ec. 9.6: permitividad del agua y temperatura (MAN, Ec. 3) ---
def eps_agua(T_c):
    return 80.3 - 0.37 * (T_c - 20.0)

# --- Ecuaciones de conversión eps_a -> theta (5TE) ---
def topp(e):            # Ec. 8.12; MAN Ec. 7; AN1 Ec. 13
    return 4.3e-6*e**3 - 5.5e-4*e**2 + 2.92e-2*e - 5.3e-2

def maceta(e):          # MAN Ec. 8 (Potting Soil)
    return 2.25e-5*e**3 - 2.06e-3*e**2 + 7.24e-2*e - 0.247

def lana_roca(e):       # MAN Ec. 9 con el signo de V6 y AN1 Ec. 16 (errata 2)
    return -1.68e-3*e**2 + 6.56e-2*e + 0.0266

def perlita(e):         # MAN Ec. 10
    return -1.07e-3*e**2 + 5.25e-2*e - 0.0685

# Formas en "Serial" de AN1 (Ecs. 14-17), con S = 50 * eps_a
SERIAL = {
    "topp":      lambda s: 3.44e-11*s**3 - 2.20e-7*s**2 + 5.84e-4*s - 5.3e-2,
    "maceta":    lambda s: 1.80e-10*s**3 - 8.23e-7*s**2 + 1.45e-3*s - 0.247,
    "lana_roca": lambda s: -6.71e-7*s**2 + 1.31e-3*s + 0.0266,
    "perlita":   lambda s: -4.28e-7*s**2 + 1.05e-3*s - 0.0685,
}
EPS_FORM = {"topp": topp, "maceta": maceta, "lana_roca": lana_roca, "perlita": perlita}

# --- Ecs. 9.7 y 9.8: corrección de F2 (Ultisol arenoso) ---
def f2_5te(theta_fab):
    return 0.0181 * np.exp(9.8851 * theta_fab)

def f2_ec5(theta_fab):
    return 0.0345 * np.exp(6.7043 * theta_fab)


def sensibilidad(param, nominal, h=1e-6):
    """Elasticidad de theta respecto de un parámetro y % de cambio del
    parámetro que produce 0,01 m3/m3 de error (AN2, Tabla 1)."""
    t0 = theta_mezcla(**nominal)
    d = dict(nominal); d[param] *= (1 + h)
    elas = (theta_mezcla(**d) - t0) / (h * t0)
    return elas, 100 * 0.01 / (t0 * elas)


if __name__ == "__main__":
    print("1) Capacitancia de placas (A = 1 cm2, d = 1 cm), pF:")
    for e in (1, 4, 80):
        print(f"   eps_r = {e:>2}: C = {capacitancia_placas(e, 1e-4, 1e-2)*1e12:.4f}")

    print("2) Oscilador hipotético L = 100 nH, C_fija = 20 pF, g*eps0 = 1 pF:")
    for nombre, e in (("aire", 1), ("suelo seco", 2.3), ("suelo eps 10", 10),
                      ("suelo eps 20", 20), ("agua", 80)):
        f = frecuencia_lc(100e-9, 20e-12 + 1e-12 * e)
        print(f"   {nombre:<13} f = {f/1e6:6.2f} MHz")

    print("3) Sensibilidades (AN2, Tabla 1: -5; 8,5; 16,2; 16,2; -16,4):")
    nom = dict(eps_b=10.0, rho_b=1.3, rho_s=2.65, eps_s=4.0, eps_w=80.0)
    print(f"   theta nominal = {theta_mezcla(**nom):.4f}")
    for p in ("eps_b", "eps_w", "eps_s", "rho_b", "rho_s"):
        el, pct = sensibilidad(p, nom)
        print(f"   {p:<6} elasticidad {el:+.4f}  -> {pct:+.2f} %")
    print(f"   rho_b 0,8 -> 1,8: dtheta = "
          f"{theta_mezcla(10, 0.8) - theta_mezcla(10, 1.8):.4f}")
    print(f"   eps_s 3 -> 7:     dtheta = "
          f"{theta_mezcla(10, 1.3, eps_s=3) - theta_mezcla(10, 1.3, eps_s=7):.4f}")

    t0 = theta_mezcla(**nom)
    print(f"   eps_w -10 % y +10 % (±20 °C a 0,5 %/°C): "
          f"{theta_mezcla(10, 1.3, eps_w=72) - t0:+.4f} y "
          f"{theta_mezcla(10, 1.3, eps_w=88) - t0:+.4f}")
    print("   Parámetros de SM301 (beta 0,65; eps_w 78,5; D_s 1,4):")
    for eb in (5, 10, 20):
        k = dict(eps_b=eb, rho_b=1.4, eps_w=78.5, beta=0.65)
        print(f"   eps_b {eb:>2}: eps_s 3->7 dtheta = "
              f"{theta_mezcla(eps_s=3, **k) - theta_mezcla(eps_s=7, **k):.4f}; "
              f"D_s 0,8->1,8 dtheta = "
              f"{theta_mezcla(eb, 0.8, eps_w=78.5, beta=0.65) - theta_mezcla(eb, 1.8, eps_w=78.5, beta=0.65):.4f}")

    print("4) Permitividad del agua (MAN Ec. 3; SM301 diap. 26: 71-85):")
    for T in (5, 20, 25, 45):
        print(f"   T = {T:>2} °C: eps_w = {eps_agua(T):.2f}")
    e45, e5 = eps_agua(45), eps_agua(5)
    print(f"   theta(eps_b=10) con eps_w de 45 y 5 °C: "
          f"{theta_mezcla(10, 1.3, eps_w=e45):.4f} y {theta_mezcla(10, 1.3, eps_w=e5):.4f}")

    print("5) Suelo seco: permitividad de la mezcla con theta = 0:")
    for rb in (1.2, 1.316, 1.6):
        print(f"   rho_b = {rb}: eps_b(eps_s=4) = {eps_mezcla(0, rb):.3f}; "
              f"eps_b(eps_s=7) = {eps_mezcla(0, rb, eps_s=7):.3f}")
    print(f"   Topp = 0 en eps_a = {brentq(topp, 1, 10):.3f}")
    print(f"   SOLYX Ec. 14 vs modelo (eps_b = 16, phi = 0,5): "
          f"{(16**0.5 - 0.5 - 1)/8:.4f} vs {theta_mezcla(16, 1.325, eps_w=81):.4f}")

    print("6) Equivalencia forma eps_a vs forma Serial (S = 50 eps_a):")
    for k in EPS_FORM:
        dif = max(abs(EPS_FORM[k](e) - SERIAL[k](50*e)) for e in np.linspace(2, 30, 57))
        print(f"   {k:<9} diferencia máxima = {dif:.4f} m3/m3")
    print(f"   lana de roca con el '+' impreso en MAN, eps_a = 20: "
          f"{1.68e-3*400 + 6.56e-2*20 + 0.0266:.3f} m3/m3")
    print(f"   vértices: lana de roca eps_a = {6.56e-2/(2*1.68e-3):.1f}; "
          f"perlita eps_a = {5.25e-2/(2*1.07e-3):.1f}")

    print("7) Misma eps_a, distintos medios (m3/m3):")
    print("   eps_a  Topp   mezcla  maceta  lana   perlita")
    for e in (6, 8, 12, 16, 20):
        print(f"   {e:>4}  {topp(e):.3f}  {theta_mezcla(e, 1.316):.3f}   "
              f"{maceta(e):.3f}   {lana_roca(e):.3f}  {perlita(e):.3f}")

    print("8) F2: lectura de fábrica -> humedad corregida (Ecs. 9.7 y 9.8):")
    for x in (0.08, 0.11, 0.20, 0.26, 0.30, 0.33):
        print(f"   fábrica {x:.2f}: 5TE {f2_5te(x):.4f}; EC-5 {f2_ec5(x):.4f}")
    print(f"   cruce 5TE = {brentq(lambda x: f2_5te(x) - x, 0.2, 0.4):.4f}; "
          f"cruce EC-5 = {brentq(lambda x: f2_ec5(x) - x, 0.3, 0.5):.4f}")
    print(f"   5TE: fábrica que equivale a CC 0,096 = "
          f"{np.log(0.096/0.0181)/9.8851:.4f}")
    for n, c, d, r2 in (("5TE calibrado", 0.984, 0.991, 0.985),
                        ("EC-5 calibrado", 0.991, 0.995, 0.991)):
        print(f"   {n}: r = c/d = {c/d:.4f}; raiz(R2) = {r2**0.5:.4f}")
    print(f"   reducción RMSE: 5TE {0.065/0.012:.1f} veces; EC-5 {0.045/0.011:.1f} veces")
    print(f"   masa/volumen del balde: {7024/4660:.4f} g/cm3 "
          f"-> humedad implícita {7024/4660/1.43 - 1:.4f} g/g")

    print("9) Zhu 2019, RMSE de fábrica (Tabla 5): cocientes franco limoso/arenoso franco")
    for s, a, b in (("5TE", 0.041, 0.025), ("10HS", 0.074, 0.057),
                    ("CS616 V", 0.234, 0.034), ("SM150", 0.147, 0.050)):
        print(f"   {s:<8} {a/b:.2f}")

    print("10) AN2, Tabla 3: pendientes del EC-5 (x1e-4 por mV)")
    pend = np.array([9.8, 9.9, 10.3, 10.3, 10.5, 11.9, 12.1, 12.5, 12.7, 12.8, 13.4])
    print(f"   n = {pend.size}; media {pend.mean():.2f}; rango {pend.min()}-{pend.max()}; "
          f"respecto de 11,9 (AN1 Ec. 2): {100*(pend.min()/11.9-1):+.1f} % a "
          f"{100*(pend.max()/11.9-1):+.1f} %")
    print(f"   para 100 mV: dtheta de {pend.min()*1e-2:.3f} a {pend.max()*1e-2:.3f} m3/m3")
```

**Tabla 9.5 — Validación contra las fuentes.**

| Comprobación | Fuente | Calculado | Estado |
|---|---|---|---|
| Sensibilidades de la Ec. 9.4 | AN2, Tabla 1: 5; 8,5; 16,2; 16,2; 16,4 % | 5,02; 8,44; 16,19; 16,19; 16,19 % (signo por convención) | ✔ |
| Cambio de $D_s$ de 0,8 a 1,8 | AN2, p. 3: 0,05 m³/m³ | 0,0475 | ✔ |
| $\varepsilon_w$ ±10 % a $\theta \approx$ 0,21 | AN2, p. 3: ±1,2 % | +1,29 / −1,10 % | ✔ |
| $\varepsilon_w$ de 45 a 5 °C | SM301, diap. 26: 71 a 85 | 71,05 a 85,85 | ✔ |
| Ec. 9.4 frente a SOL Ec. 14 | SOL, p. 23 | 0,3125 = 0,3125 | ✔ (con el signo corregido) |
| $\varepsilon_s$ de 3 a 7 | SM301, diap. 25: "±2.5% VWC" | 0,049 a 0,056 de amplitud total | ✔ (orden de magnitud) |
| Topp: forma en $\varepsilon_a$ (MAN) frente a forma Serial (AN1) | MAN Ec. 7; AN1 Ec. 14 | Diferencia 0,0000 | ✔ |
| Maceta, en las mismas dos formas | MAN Ec. 8; AN1 Ec. 15 | Diferencia máxima 0,0052 (redondeo de coeficientes) | ✔ |
| Lana de roca, en las mismas dos formas | MAN Ec. 9; AN1 Ec. 16 | 0,0010 con signo −; 2,01 m³/m³ con el + impreso en MAN | ✔ con la errata 2 |
| Perlita, en las mismas dos formas | MAN Ec. 10; AN1 Ec. 17 | 0,0000 | ✔ |
| F2, 5TE: lecturas de fábrica de 0,11 a 0,26 | F2, p. 77: real de 0,06 a 0,23 | 0,0537 a 0,2365 | ✔ |
| F2, EC-5: lecturas de fábrica de 0,08 a 0,33 | F2, p. 78: real de 0,06 a 0,33 | 0,0590 a 0,3153 | ✔ (extremo superior 0,315) |
| F2: $c = r\,d$ frente a $\sqrt{R^2}$ | F2, Tabla 2 y Ecs. 5–6 | $r$ = 0,9929 frente a 0,9925 (5TE); 0,9960 frente a 0,9955 (EC-5) | ✔ coherente |
| F2: cruce del 5TE | F2, p. 77: subestima por encima de 0,26 | Cruce en 0,2754 | ✔ |

### 9.3.3 Contraste del manual alojado por un distribuidor (V6) con el manual vigente (MAN)

V6 no procede del sitio del fabricante, sino de un distribuidor. Por eso cada valor que se usa en el capítulo se tomó de MAN, y V6 se usó solo como contraste.

**Tabla 9.6 — Comparación de V6 (copia de distribuidor, 2007–2010) con MAN (documento 20435 de METER).**

| Dato | V6 | MAN | Resultado |
|---|---|---|---|
| Rango de $\varepsilon_a$ | 1 (aire) a 80 (agua) (p. 1) | Igual (pp. 8 y 15) | Coincide |
| Exactitud de $\varepsilon_a$ | ±1 de 1 a 40; ±15 % de 40 a 80 (p. 1) | Igual (p. 8) | Coincide |
| Resolución de $\theta$ | 0,0008 m³/m³ de 0 a 50 % (p. 1) | Igual (p. 8) | Coincide |
| Exactitud con Topp | ±0,03 m³/m³ en suelos minerales con conductividad menor de 10 dS/m (p. 1) | ±0,03 "typical" (p. 8); "<10 dS/m" (p. 15) | Coincide |
| Exactitud con calibración específica del medio | ±0,01 a 0,02 m³/m³ (p. 1) | ±0,02 m³/m³ (p. 8); "1% to 2%" (p. 15) | **Difiere** en la tabla de especificaciones; se usa MAN |
| Conductividad eléctrica aparente | 0 a 23 dS/m; ±10 % de 0 a 7 dS/m (p. 1) | Igual (p. 8) | Coincide |
| Rango de temperatura | −40 a 50 °C (p. 2) | −40 a +60 °C (p. 8) | **Difiere**; se usa MAN |
| Dimensiones | 10 × 3,2 × 0,7 cm (p. 2) | 10,9 × 3,4 × 1,0 cm (p. 9) | **Difiere**. F2 (p. 76) da 10,9 × 3,4 × 1,0 cm, como MAN. La diferencia puede deberse a un cambio de diseño, que no se verificó |
| $\varepsilon_p(T)$ de Hilhorst | 80,3 − 0,37(T − 20), Ec. 2 (p. 8) | Igual, Ec. 3 (p. 13) | Coincide (cambia el número de ecuación) |
| Término $\varepsilon_{\sigma_b=0}$ | 4,1 (Hilhorst); 6 (Decagon) (p. 8) | Igual (p. 13) | Coincide |
| Ecuación de Topp | (p. 12) | Ec. 7 (p. 15) | Coincide |
| Maceta | (p. 12) | Ec. 8 (p. 16) | Coincide |
| Lana de roca | **−**1,68 × 10⁻³ $\varepsilon_a^2$ + … (p. 12) | **+**1,68 × 10⁻³ $\varepsilon_a^2$ + … (p. 16) | **Difiere**. V6 y AN1 (Ec. 16, coeficiente −6,71 × 10⁻⁷ S², equivalente al de V6) concuerdan; MAN tiene una errata (sección 9.3.4) |
| Perlita | (p. 12) | Ec. 10 (p. 16) | Coincide |

### 9.3.4 Erratas e inconsistencias de las fuentes

1. **SOL, Ec. 13 (p. 22).** Imprime el numerador como $\varepsilon_b^{\beta} + \phi(\varepsilon_s^{\beta} - \varepsilon_a^{\beta}) - \varepsilon_a^{\beta}$.
   - Al despejar la Ec. 12 del mismo manual, el término de sólidos se resta.
   - La Ec. 14 del propio SOL (p. 23) y la Ec. 2 de AN2 (p. 2) llevan el signo correcto (−), y solo con él se reproduce la Ec. 14 (0,3125).
   - La Ec. 9.4 usa el signo −.
2. **MAN, Ec. 9 (lana de roca, p. 16).** Imprime +1,68 × 10⁻³ $\varepsilon_a^2$.
   - Con ese signo, $\varepsilon_a$ = 20 daría $\theta$ = 2,01 m³/m³, lo cual es imposible.
   - V6 (p. 12) y AN1 (Ec. 16) dan el coeficiente negativo.
3. **AN2, Tabla 3 (p. 8).** Lista 11 combinaciones de suelo y conductividad, pero el texto habla de "11 of the 12 calibration curves". La leyenda de la Fig. 1 (p. 7) enumera 12: falta en la tabla la arena a 0,16 dS/m.
4. **AN2, p. 4.** Afirma que "the resistance of the resistor is proportional to the bulk electrical conductivity". La resistencia es *inversamente* proporcional a la conductividad. El razonamiento posterior (más sales, más interferencia) sigue siendo válido.
5. **ZHU, Tabla 1.**
   - Las resoluciones aparecen en m³/m³ con valores de 0,08 (5TE, 10HS), 0,1 (TDR300), más de 0,1 (CS616) y 1,0 (CS620).
   - MAN (p. 8) da 0,0008 m³/m³ para el 5TE, y una resolución de 1,0 m³/m³ es imposible.
   - Las cifras parecen expresadas en % de humedad volumétrica con la unidad equivocada.
6. **ZHU, Tabla 5.** La fila del CS620 está rotulada "Loamy sand", pero el texto describe su desempeño "poor in both experiments in silt loam soil" y no presenta resultados en arenoso franco. Se trata como franco limoso y no se usa en la Tabla 9.3.
7. **F2, p. 76.** Cada balde recibió 7024 g de suelo secado al aire en 4,66 L útiles "to maintain soil density (1.43 g cm-3)". Pero 7024/4660 = 1,507 g/cm³.
   - La cifra es coherente si el suelo secado al aire tenía un 5,4 % de humedad gravimétrica. F2 no lo dice.
   - [VERIFICAR EN FUENTE: humedad gravimétrica del suelo secado al aire usado para llenar los baldes en Jiménez *et al.* (2020)]
8. **MAN, p. 13.** Dice que $\varepsilon_p$ "can be calculated from soil moisture", pero la Ec. 3 usa la temperatura del suelo. Es una errata de redacción.

---

## 9.4 Decisiones técnicas, modos de fallo y mitigación

**Tabla 9.7 — Decisiones y modos de fallo.**

| Situación | Modo de fallo | Magnitud documentada | Mitigación |
|---|---|---|---|
| Suelo fino (franco limoso o arcilloso) con curva de fábrica | Sesgo dependiente de la textura, mayor a bajo θ | RMSE de fábrica de 1,3 a 6,9 veces mayor que en suelo arenoso; 5TE: 0,066 a bajo θ (ZHU) | Calibración específica (capítulo 10). No usar la curva de fábrica para decidir el umbral |
| Ultisol arenoso con curva de fábrica | Sobreestimación en el rango útil; la capacidad de campo no se "ve" | Lectura mínima de 0,11 frente a capacidad de campo de 0,096; RMSE de 0,065 que baja a 0,012 (F2) | Calibración exponencial (Ecs. 9.8 y 9.9) o propia |
| Sustrato con la ecuación mineral (Topp) | Subestimación grande, que lleva a regar de más | De −0,14 a −0,35 m³/m³ a $\varepsilon_a$ = 12 (Tabla 9.4) | Ecuación del medio (MAN Ecs. 8–10) o calibración propia |
| Ecuación cuadrática de sustrato fuera de rango | La humedad baja cuando $\varepsilon_a$ sube | Vértices en $\varepsilon_a$ = 19,5 (lana de roca) y 24,5 (perlita) | Limitar el dominio en el software; marcar "fuera de rango" |
| Ecuación copiada de un manual con errata | Valores imposibles | 2,01 m³/m³ con el signo impreso en MAN | Contrastar con otra fuente (V6, AN1) y probar el rango con un script |
| Incertidumbre de $D_s$ | Error de calibración genérica | 0,0475 m³/m³ entre 0,8 y 1,8 g/cm³ (AN2) | Medir $D_s$ local (capítulo 5); calibrar con $D_s$ de campo |
| Mineralogía desconocida | Error en $\varepsilon_s$ | 0,05 m³/m³ entre $\varepsilon_s$ = 3 y 7; titanio por encima de 100 (SM301) | Prueba del seco (Ec. 9.6); calibración específica |
| Temperatura | Variación de $\varepsilon_w$ | ±1,2 % a θ = 0,21 con ±20 °C (AN2) | Capítulo 11; SOL sugiere no corregir de forma automática |
| Sensor de baja frecuencia en medio salino | La conductividad se suma a la capacitancia aparente | Umbrales de cerca de 1 dS/m a 6 MHz y 10 dS/m a 70 MHz (AN2); SEN0193 a 870 kHz | Sensores de 70 MHz o más en fertirriego; calibrar con la conductividad de trabajo (capítulo 11) |
| Huecos de aire o mala instalación | Subestimación local | "large errors" (AN2, p. 5) | Instalar con lodo o con el medio bien asentado; repetir la inserción |
| Suelos muy arcillosos u orgánicos con TDR o TDT | El agua ligada baja la $\varepsilon_w$ efectiva | "substantial underestimation" (AN2, p. 4) | Calibración específica; considerar un capacitivo de menor frecuencia |
| Se confía en "no requiere calibración" | Error absoluto oculto por una prueba de significación | Pendientes de −18 % a +13 % (AN2, Tabla 3) | Exigir RMSE contra gravimetría, no solo p-valores |

---

## 9.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** Un productor usa un mismo sensor de tipo 5TE, que reporta $\varepsilon_a$ a 70 MHz, en tres situaciones:

- **A.** El franco del tomate de los capítulos 4 a 8, con lectura $\varepsilon_a$ = 11,0 a 25 °C.
- **B.** Una bandeja de plántulas en sustrato de turba, con lectura $\varepsilon_a$ = 16,0.
  - Capacidad de contenedor hipotética: 0,60 m³/m³.
  - Umbral de riego hipotético: 0,40 m³/m³.
- **C.** El Ultisol arenoso de F2, con capacidad de campo de 0,096 m³/m³ y un 5TE que marca 0,15 con su curva de fábrica.

Las lecturas son hipotéticas. Los parámetros del franco y del Ultisol proceden de los capítulos previos y de F2.

```python
"""cap09_caso.py — Caso de estudio del capítulo 9 (datos hipotéticos)."""
from cap09_permitividad import (topp, maceta, theta_mezcla, eps_agua, f2_5te)

# A) Franco del tomate (capítulos 4 a 8)
FC, WP, RAW_MM, ZR = 0.2505, 0.1195, 33.1, 0.60
umbral = FC - RAW_MM / (1000 * ZR)
eps_campo = 11.0                       # lectura hipotética, 25 °C
t_topp = topp(eps_campo)
t_s4 = theta_mezcla(eps_campo, 1.316, eps_s=4, eps_w=eps_agua(25))
t_s7 = theta_mezcla(eps_campo, 1.316, eps_s=7, eps_w=eps_agua(25))
dr = lambda t: 1000 * (FC - t) * ZR

# B) Bandeja de plántulas en sustrato de turba (valores hipotéticos)
CC_SUS, UMBRAL_SUS = 0.60, 0.40
eps_bandeja = 16.0
t_min = topp(eps_bandeja)
t_mac = maceta(eps_bandeja)

# C) Ultisol arenoso de F2: CC = 0,096 m3/m3; lectura de fábrica hipotética
CC_F2, lect_fab = 0.096, 0.15
t_corr = f2_5te(lect_fab)

if __name__ == "__main__":
    print(f"A) umbral = {umbral:.4f} m3/m3")
    print(f"   Topp({eps_campo}) = {t_topp:.4f}; Dr = {dr(t_topp):.1f} mm "
          f"(RAW {RAW_MM}) -> {'regar' if t_topp < umbral else 'no regar'}")
    print(f"   mezcla eps_s 4: {t_s4:.4f} (Dr {dr(t_s4):.1f} mm); "
          f"eps_s 7: {t_s7:.4f} (Dr {dr(t_s7):.1f} mm)")
    print(f"   banda por eps_s 3-7 vista desde el umbral: "
          f"{t_s7 - umbral:+.4f} a {t_s4 - umbral:+.4f}")
    print(f"B) mineral (Topp) = {t_min:.4f}; maceta = {t_mac:.4f}; "
          f"diferencia = {t_mac - t_min:.4f}")
    print(f"   con Topp: {'regar' if t_min < UMBRAL_SUS else 'no regar'}; "
          f"con maceta: {'regar' if t_mac < UMBRAL_SUS else 'no regar'}")
    print(f"   agotamiento relativo con maceta = "
          f"{(CC_SUS - t_mac)/(CC_SUS - UMBRAL_SUS):.2f}")
    print(f"C) fábrica {lect_fab} -> corregida {t_corr:.4f}; "
          f"CC = {CC_F2}; fábrica dice {'sobre' if lect_fab > CC_F2 else 'bajo'} CC, "
          f"corregida {'sobre' if t_corr > CC_F2 else 'bajo'} CC")
    print(f"   déficit bajo CC en 0,20 m: {1000*(CC_F2 - t_corr)*0.20:.1f} mm")
```

### Paso 1 — Umbral del franco

$$
\theta_{\text{umbral}} = \theta_{FC} - \frac{\text{RAW}}{1000\,Z_r} = 0{,}2505 - \frac{33{,}1}{600} = 0{,}1953\ \text{m}^3/\text{m}^3
$$

### Paso 2 — Situación A con la curva genérica

- **Con Topp:** $\varepsilon_a$ = 11,0 da $\theta$ = 0,2074 m³/m³. El agotamiento es $D_r$ = 1000 × (0,2505 − 0,2074) × 0,60 = 25,9 mm, menor que RAW = 33,1 mm, así que **no se riega**.
- **Con el modelo de mezcla** (Ec. 9.4, $D_s$ = 1,316, $D_p$ = 2,65, $\varepsilon_w$ = 78,45 a 25 °C), la mineralogía cambia el resultado:
  - con $\varepsilon_s$ = 4: $\theta$ = 0,2316 y $D_r$ = 11,3 mm, **no regar**;
  - con $\varepsilon_s$ = 7: $\theta$ = 0,1908 y $D_r$ = 35,8 mm, **regar**.

**Conclusión.** La incertidumbre de la mineralogía (de 3 a 7, SM301) basta para invertir la decisión. Con esta lectura, el sensor sin calibración específica no puede decidir el riego. La diferencia entre las dos hipótesis (0,041 m³/m³) es del mismo orden que la especificación genérica de ±0,03 (MAN, p. 8).

### Paso 3 — Situación B: sustrato con ecuación mineral

| Ecuación | $\theta$ (m³/m³) | Decisión (umbral 0,40) |
|---|---|---|
| Topp, la opción por defecto en suelos minerales | 0,2910 | **Regar** |
| Maceta (MAN, Ec. 8) | 0,4762 | **No regar** |

- La diferencia es de 0,185 m³/m³.
- Con la ecuación de maceta, el agotamiento relativo es (0,60 − 0,4762)/(0,60 − 0,40) = 0,62. Al sustrato le queda margen.
- Con Topp, el controlador regaría un sustrato que todavía tiene el 62 % del margen utilizable. En vivero eso significa lixiviación, pérdida de fertilizante y asfixia radicular.

### Paso 4 — Situación C: Ultisol con lectura de fábrica

- **Lectura de fábrica:** 0,15, por encima de la capacidad de campo (0,096), así que el suelo parece "húmedo, no regar".
- **Corregida con la Ec. 9.8:** $\theta$ = 0,0181 × e^(9,8851 × 0,15) = 0,0797 m³/m³, **por debajo** de la capacidad de campo.
- **Déficit en los primeros 0,20 m:** 1000 × (0,096 − 0,0797) × 0,20 = 3,3 mm.
- **Conclusión:** la curva de fábrica oculta un déficit que la calibración específica revela. Es el fallo que F2 documenta (p. 77).

### Paso 5 — Decisión

1. **Franco del tomate:** antes de automatizar, calibrar el sensor contra gravimetría en el propio suelo (capítulo 10). Mientras tanto, usar el sensor solo para **tendencias**, como la caída de $\varepsilon_a$ entre riegos, no para valores absolutos.
2. **Vivero:** cambiar la ecuación a la del medio, o calibrar con el sustrato real, y limitar el dominio de las cuadráticas.
3. **Ultisol:** aplicar la Ec. 9.8 si el suelo y el sensor coinciden con los de F2. Si no, calibrar.

---

## 9.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** ¿Por qué el contraste entre 80 (agua) y 3 a 7 (minerales) basta para que $\varepsilon_a$ sea un buen sustituto de $\theta$, pero no basta para una curva universal?

*Criterio de verificación:* la respuesta menciona que $\varepsilon_a$ depende también de $v_s$ ($D_s/D_p$), de $\varepsilon_s$ y de $\varepsilon_w(T)$ (Ec. 9.4). Cita la afirmación de SOL (p. 22) sobre la imposibilidad de una ecuación universal.

**A2.** Un colega afirma que "el suelo seco tiene permitividad de 3 a 7". Corríjalo.

*Criterio:* distingue entre $\varepsilon_s$ (sólidos, de 3 a 7) y $\varepsilon_{b,\text{seco}}$ (sólidos más aire, de 2,1 a 4,0, según la Ec. 9.6). Explica el papel del aire, con $\varepsilon$ = 1.

**A3.** ¿Por qué un sensor de 870 kHz es más vulnerable a la fertirrigación que uno de 70 MHz?

*Criterio:* invoca el modelo de condensador con resistencia y la caída de la impedancia capacitiva con la frecuencia (AN2, pp. 4–5). Cita la polarización interfacial por debajo de unos 30 MHz (DEAN, p. 4) y los umbrales de cerca de 1 dS/m a 6 MHz y 10 dS/m a 70 MHz.

**A4.** AN2 concluye que el EC-5 "no requiere calibración" en suelos minerales; ZHU y F2 muestran errores de fábrica de 0,04 a 0,23 m³/m³. ¿Cómo se concilian?

*Criterio:* la respuesta contrasta varios puntos:

- la significación estadística de las pendientes frente al error absoluto;
- el laboratorio con suelo tamizado frente al lisímetro o el balde;
- la procedencia del estudio (fabricante frente a investigadores independientes);
- la amplitud de pendientes de −18 % a +13 %.

**A5.** Diseñe una regla de software que evite el fallo de las cuadráticas de sustrato.

*Criterio:* la regla:

- rechaza o marca las lecturas por encima del vértice ($\varepsilon_a$ = 19,5 en lana de roca y 24,5 en perlita);
- comprueba que $\theta \le \phi$;
- registra la ecuación usada y su fuente.

### B. Problemas de cálculo

**B1.** Placas paralelas de 2 cm² separadas 5 mm. Calcule $C$ en aire y en un medio con $\varepsilon_r$ = 25 (Ec. 9.1).

*Respuesta:* 0,354 pF y 8,85 pF.

**B2.** Un suelo tiene $D_s$ = 1,4 g/cm³, $D_p$ = 2,65 g/cm³ y $\varepsilon_s$ = 4. Un sensor lee $\varepsilon_b$ = 12. Calcule $\theta$ con la Ec. 9.4 ($\beta$ = 0,5) a 30 °C y a 20 °C. Compárela con Topp.

*Respuesta:*

- $\varepsilon_w$(30 °C) = 76,6, con lo que $\theta$ = 0,2497;
- $\varepsilon_w$(20 °C) = 80,3, con lo que $\theta$ = 0,2432;
- Topp da 0,2256.

*Criterio:* la diferencia por temperatura es de 0,0065 y la diferencia del modelo frente a Topp, de cerca de 0,02.

**B3.** En el Ultisol de F2, un EC-5 marca 0,25 con la curva de fábrica. Calcule la humedad corregida (Ec. 9.9) y el sesgo.

*Respuesta:* $\theta$ = 0,0345 × e^(6,7043 × 0,25) = 0,1844 m³/m³. El sesgo de fábrica es de +0,066 m³/m³.

**B4.** Con $\varepsilon_a$ = 10, calcule $\theta$ con Topp, maceta, perlita y lana de roca (con el signo corregido).

*Respuesta:* 0,1883; 0,2935; 0,3495; 0,5146 m³/m³.

*Criterio:* si se usa el signo + impreso en MAN para la lana de roca, el resultado es 0,8506, es decir, 0,336 m³/m³ más que el valor correcto. El error no se nota a simple vista en $\varepsilon_a$ = 10, pero se vuelve imposible en $\varepsilon_a$ = 20 (2,01 m³/m³). Por eso se prueba siempre todo el rango. En la forma Serial (AN1, S = 500), la lana de roca da 0,5139.

**B5.** Estime $\varepsilon_{b,\text{seco}}$ para un suelo con $D_s$ = 1,5 g/cm³, $D_p$ = 2,65 g/cm³ y $\varepsilon_s$ = 5 (Ec. 9.6).

*Respuesta:* $v_s$ = 0,566, con lo que $\varepsilon_{b,\text{seco}}$ = [1 + 0,566 × (√5 − 1)]² = 2,89.

**B6.** Con el oscilador hipotético de la sección 9.2.2 ($L$ = 100 nH, $C_{\text{fija}}$ = 20 pF, $g\varepsilon_0$ = 1 pF), ¿cuánto cambia la frecuencia cuando $\varepsilon_a$ pasa de 10 a 12?

*Respuesta:* de 91,89 a 88,97 MHz, es decir, −2,92 MHz.

*Criterio:* el cálculo usa $C_{\text{tot}}$ = 30 y 32 pF.

---

## 9.7 Resumen de estado

1. El agua (cerca de 80; de 71 a 85 entre 45 y 5 °C, Ec. 9.7) domina la permitividad frente al aire (1) y a los minerales (de 3 a 7 típicamente, SM301; de 3 a 5, DEAN). El suelo seco, que incluye aire, tiene $\varepsilon_b$ de 2,1 a 4,0 (Ec. 9.6).
2. El sensor convierte $\varepsilon_a$ en capacitancia, $C = g\varepsilon_0\varepsilon_a$ (Ec. 9.1), y la capacitancia en frecuencia, $f = 1/(2\pi\sqrt{LC})$ (Ec. 9.2). A mayor frecuencia, menor interferencia de la salinidad: el umbral es de cerca de 10 dS/m a 70 MHz (AN2), mientras que el SEN0193 trabaja a 870 kHz.
3. El modelo de mezcla (Ecs. 9.3 a 9.5) demuestra que no existe una curva universal. La densidad aparente y la mineralogía introducen errores de 0,05 m³/m³ cada una (AN2; reproducido en Python).
4. Evidencias de que la curva de fábrica falla:
   - ZHU: errores de 1,3 a 6,9 veces mayores en franco limoso que en arenoso franco;
   - F2: el RMSE baja de 0,065 a 0,012 al calibrar, y la capacidad de campo es invisible sin calibración;
   - sustratos: hasta 0,35 m³/m³ de diferencia a igual $\varepsilon_a$.

   Se documentaron 8 erratas, entre ellas el signo de la lana de roca en MAN y el de la Ec. 13 de SOL.
5. El capítulo 10 diseña el protocolo multipunto (6 a 8 puntos frente a 2) y ajusta los modelos lineal, polinómico, potencial y exponencial (como las Ecs. 9.8 y 9.9 de F2), con MAE, RMSE, $R^2$, $d$ y $c$.

