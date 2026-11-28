# Capítulo 5 — Relaciones masa-volumen en suelos minerales y sustratos

**Módulo 2 — Física del medio poroso, densidad aparente y retención hídrica**

**Prerrequisitos:** capítulo 1 (unidades y lámina de agua). El capítulo 4 usó $\theta_{FC}$, $\theta_{WP}$ y el agotamiento inicial $D_r$ como datos; este capítulo enseña a obtener $\theta$ a partir de mediciones.

**Fuentes:**

- **F2 — DYNA:** Jiménez, A. A. C. *et al.* (2020). Calibration of two capacitive soil moisture sensors in Ultisol. *DYNA*, 87(213), 75–79. Archivo `fuentes/DYNA_Ultisol_Capacitive.pdf`, sección 2, p. 76: Ec. 1, cilindros de 100 cm³ y $D_s$ = 1,43 g/cm³.
- **GLOSOLAN:** FAO (2023). *Standard operating procedure for soil bulk density, cylinder method*. GLOSOLAN-SOP-22, versión 1. https://doi.org/10.4060/cc7568en. Archivo `fuentes/FAO_GLOSOLAN_SOP22_BulkDensity_2023.pdf`, pp. 3–11 del SOP.
- **NRCS:** USDA-NRCS (2019). *Soil Health — Bulk Density/Moisture/Aeration*. Guides for Educators. Archivo `fuentes/USDA_NRCS_BulkDensity_Moisture_Aeration_2019.pdf`, pp. 1–8.
- **NCSU:** Fonteno, W. C. y Harden, C. T. (2003). *Procedures for determining physical properties of horticultural substrates using the NCSU Porometer*. Horticultural Substrates Laboratory, North Carolina State University. Archivo `fuentes/NCSU_Porometer_Manual_2003.pdf`, pp. 1–23 del manual.
- **GUM:** JCGM 100:2008. *Evaluation of measurement data — Guide to the expression of uncertainty in measurement*. BIPM. https://doi.org/10.59161/JCGM100-2008E. Archivo `fuentes/JCGM_100_2008_GUM.pdf`, secciones 4.2.3, 4.3.7, 5.1.2, 5.1.6 y 6.3.3, y Tabla G.2.

Las cuatro últimas se buscaron con `exa` y se descargaron con `curl -L` el 28-nov-2026. El índice pedía para este capítulo una norma de densidad aparente, una referencia de densidad de partícula y un manual de análisis físico de sustratos. GLOSOLAN, NRCS y NCSU cubren esas tres necesidades. La GUM se añadió para la propagación de incertidumbre.

**Método de verificación:**

- Las fórmulas de GLOSOLAN (sección 9 y Tabla 1) se leyeron en la imagen de la página porque presentan erratas.
- El módulo Python de la sección 5.3 reproduce el ejemplo completo de NRCS (tablas 2 a 5 y figuras 9 a 11), el ejemplo de preparación de muestra del manual de NCSU y los volúmenes de cilindro de F2 y NCSU.

---

## 5.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Determinar la densidad aparente $D_s$** con un cilindro de volumen conocido siguiendo GLOSOLAN-SOP-22, incluido el cálculo del volumen real del cilindro a partir de sus dimensiones. Se verifica con el problema B1 y con la errata del cilindro "de 100 cm³" de F2.
2. **Calcular la porosidad total $\phi$**, la fracción de poros llenos de agua y la porosidad de aire. Se verifica reproduciendo el ejemplo de NRCS: $\phi$ = 54,7 % y 56,8 % de poros llenos de agua (problema B1).
3. **Convertir la humedad gravimétrica $U$** (base seca) a volumétrica con $\theta = U\,D_s/\rho_w$, y distinguirla de la humedad en base húmeda que usan los laboratorios de sustratos. Se verifica con los problemas B2 y B4.
4. **Propagar la incertidumbre** de masas, dimensiones y réplicas hasta $\theta$ según la GUM, y elegir el factor de cobertura adecuado al número de réplicas. Se verifica con el problema B3.
5. **Expresar $\theta$ como lámina equivalente** (mm de agua por m de suelo) y llevarla al agotamiento $D_r$ del capítulo 4. Se verifica con el caso de la sección 5.5.

### Alcance

- **Incluye:**
  - relaciones de fase en suelos minerales;
  - el método del cilindro;
  - humedad gravimétrica y volumétrica;
  - porosidad y grado de llenado de poros;
  - las propiedades estáticas de sustratos según el porómetro de NCSU;
  - la incertidumbre de medida.
- **No incluye:**
  - las curvas de retención $\theta(h)$, que se tratan en el capítulo 6;
  - el efecto de $D_s$ sobre el agua disponible y la evolución del sustrato en el tiempo, que se tratan en el capítulo 7;
  - la medición indirecta con sensores, que se trata en los capítulos 8 a 11;
  - los métodos de excavación para suelos pedregosos (solo se citan como alternativa);
  - la medición de la densidad de partícula con picnómetro.

---

## 5.2 Fundamento físico y matemático

### 5.2.1 Las tres fases del medio poroso

Un volumen aparente $V_t$ de suelo o sustrato contiene sólidos, agua y aire:

$$
V_t = V_s + V_w + V_a, \qquad m_h = m_s + m_w
\tag{5.1}
$$

donde:

- $V_s$, $V_w$ y $V_a$ son los volúmenes de sólidos, agua y aire, en cm³;
- $m_h$ es la masa húmeda;
- $m_s$ es la masa seca a 105 °C;
- $m_w$ es la masa de agua, en g.

El suelo se define como el conjunto de partículas menores de 2 mm. Las mayores son "material grueso" (GLOSOLAN, p. 2). El volumen de huecos entre partículas es el espacio poroso, que contiene a la vez aire y agua.

### 5.2.2 Densidad aparente

La densidad aparente es la masa seca dividida por el volumen aparente. Ese volumen incluye sólidos y poros (GLOSOLAN, sección 3):

$$
D_s = \frac{m_s}{V_t}, \qquad V_t = \pi\,r^2\,h = \frac{\pi\,d^2\,h}{4}
\tag{5.2}
$$

donde:

- $D_s$ está en g/cm³ (1 g/cm³ = 1000 kg/m³);
- $r$ y $d$ son el radio y el diámetro **interiores** del cilindro, en cm;
- $h$ es su altura, en cm.

Indicaciones del SOP:

- El resultado se informa con dos decimales, es decir, al 0,01 g/cm³ más cercano.
- **Valores típicos:** de 1,0 a 1,7 g/cm³ en suelos minerales. Los arenosos tienen densidad aparente más alta que los limosos o arcillosos bien estructurados.
- **Valores bajos:** los suelos orgánicos y volcánicos tienen valores mucho menores: de 0,1 a 0,3 g/cm³ en Histosoles y menos de 0,85 g/cm³ en Andosoles.

**Si la muestra está húmeda.** Si solo se conoce la masa húmeda del núcleo y la humedad $U$ de una submuestra, la masa seca se recupera así (NRCS, tabla 2):

$$
D_s = \frac{m_h/(1 + U)}{V_t}
\tag{5.3}
$$

**Interpretación agronómica (Tabla 1 de NRCS, p. 4; recogida en GLOSOLAN, p. 10):**

| Textura | $D_s$ ideal (g/cm³) | $D_s$ que puede afectar a las raíces (g/cm³) | $D_s$ que restringe las raíces (g/cm³) |
|---|---|---|---|
| Arena, arena franca | < 1,60 | 1,69 | > 1,80 |
| Franco arenoso, franco | < 1,40 | 1,63 | > 1,80 |
| Franco arcillo arenoso, franco arcilloso | < 1,40 | 1,60 | > 1,75 |
| Limo, franco limoso | < 1,40 | 1,60 | > 1,75 |
| Franco limoso, franco arcillo limoso | < 1,40 | 1,55 | > 1,65 |
| Arcillo arenoso, arcillo limoso, franco arcilloso | < 1,10 | 1,49 | > 1,58 |
| Arcilla (> 45 % de arcilla) | < 1,10 | 1,39 | > 1,47 |

NRCS aclara que esta tabla no se aplica a suelos arcillosos rojos ni a suelos de ceniza volcánica.

### 5.2.3 Densidad de partícula y porosidad total

La densidad de partícula $D_p$ es la masa seca dividida por el volumen de los sólidos únicamente. Con ella, la porosidad total es (GLOSOLAN, sección 9):

$$
\phi = 1 - \frac{D_s}{D_p}
\tag{5.4}
$$

donde $\phi$ es la porosidad total, en m³/m³ (multiplicada por 100, en %).

**Valor por defecto de $D_p$.** NRCS (p. 1 y tabla 4) usa 2,65 g/cm³ "como regla práctica" para los minerales del suelo. Es una aproximación, no un dato medido; la sensibilidad a ese supuesto se calcula en la sección 5.5.

**El valor por defecto no sirve para sustratos.** En sustratos orgánicos e inertes, aplicar 2,65 g/cm³ contradice la porosidad medida directamente con el porómetro (sección 5.2.7):

| Material (NCSU, p. 24) | $D_s$ (g/cm³) | $\phi$ medida por saturación (%) | $\phi$ con $D_p$ = 2,65 (%) |
|---|---|---|---|
| Turba de esfagno | 0,06–0,10 | 89–94 | 96,2–97,7 |
| Corteza de pino (< 0,5") | 0,20 | 75–80 | 92,5 |

En sustratos, $\phi$ se mide; no se calcula con la Ec. (5.4) y un $D_p$ supuesto.

### 5.2.4 Humedad gravimétrica y humedad en base húmeda

**Humedad gravimétrica.** Es la masa de agua por unidad de masa seca (NRCS, tabla 2; NCSU la llama *mass wetness*, p. 9):

$$
U = \frac{m_h - m_s}{m_s}
\tag{5.5}
$$

donde $U$ está en g/g. Puede ser mayor que 1 en sustratos: por ejemplo, de 3,0 a 5,0 g/g en turba de esfagno.

**Humedad en base húmeda.** Los laboratorios de sustratos informan con frecuencia el "contenido de humedad" sobre la masa húmeda (NCSU, pp. 8–9):

$$
w_h = \frac{m_h - m_s}{m_h}, \qquad U = \frac{w_h}{1 - w_h}
\tag{5.6}
$$

La segunda igualdad es una conversión algebraica entre ambas bases. Por ejemplo, NCSU asocia $U$ = 1,5 g/g con $w_h$ = 60 % en corteza de pino, y 1,5/2,5 = 0,60 confirma la conversión.

### 5.2.5 De humedad gravimétrica a volumétrica

La Ec. 1 de F2 escribe $\theta = U \times D_s$. Es dimensionalmente correcta solo porque supone implícitamente la densidad del agua $\rho_w$ = 1 g/cm³ (NRCS lo indica: "1 gram of water (by volume) = 1 cm³/cm³"). La forma general es:

$$
\theta = U\,\frac{D_s}{\rho_w}
\tag{5.7}
$$

donde:

- $\theta$ es la humedad volumétrica, en m³/m³, equivalente a cm³/cm³;
- $\rho_w$ es la densidad del agua, en g/cm³.

Este libro usa $\rho_w$ = 1 g/cm³, como F2 y NRCS.

**Grado de llenado de poros y porosidad de aire:**

$$
S_w = \frac{\theta}{\phi}, \qquad \phi_a = \phi - \theta
\tag{5.8}
$$

donde:

- $S_w$ es la fracción de poros llenos de agua (NRCS la llama *water-filled pore space*, tabla 5);
- $\phi_a$ es la porosidad ocupada por aire, en m³/m³.

NRCS (p. 3) señala que, cuando el 60 % o más de los poros están llenos de agua, se alteran procesos importantes del suelo, como la respiración y el ciclo del nitrógeno.

### 5.2.6 Lámina equivalente

Una humedad volumétrica $\theta$ en un espesor $z$ equivale a una lámina de agua:

$$
L = 1000\,\theta\,z
\tag{5.9}
$$

donde:

- $L$ es la lámina, en mm;
- $z$ es el espesor, en m;
- 1000 convierte m en mm.

Es la misma conversión de la Ec. 8.3 de FAO-56, usada en el capítulo 4 para TAW, y de la Ec. (4.7) para el agotamiento inicial: $D_r = 1000\,(\theta_{FC} - \theta)\,Z_r$.

NRCS expresa lo mismo en pulgadas de agua por pie de suelo ($\theta \times 12$). En unidades SI equivale a $1000\,\theta$ mm por metro de suelo.

### 5.2.7 Propiedades estáticas de sustratos (porómetro de NCSU)

En contenedor, el sustrato se satura y se deja drenar. Las propiedades se expresan en % del volumen del núcleo $V_c$ (NCSU, pp. 6–7 y 18):

$$
TP = \frac{m_h - m_s + V_{dr}}{V_c}\,100, \qquad CC = \frac{m_h - m_s}{V_c}\,100, \qquad AS = \frac{V_{dr}}{V_c}\,100 = TP - CC
\tag{5.10}
$$

donde:

- $TP$ es la porosidad total, en % del volumen;
- $CC$ es la capacidad de contenedor: el agua retenida tras saturar y drenar, en % del volumen;
- $AS$ es el espacio de aire: el volumen drenado, en % del volumen;
- $V_{dr}$ es el volumen drenado durante 60 min, en mL;
- $m_h - m_s$ es el agua retenida, en g (equivalente a mL con $\rho_w$ = 1).

**Volúmenes de núcleo.** El núcleo estándar de 7,6 cm (3 pulgadas de diámetro y de altura) tiene $V_c$ = 347,5 cm³; el de 2,54 cm, 115,83 cm³.

**Efecto de la altura del contenedor.** CC y AS dependen de ella: cuanto más alto el contenedor, más drena y más aire queda (NCSU, pp. 6–7). Por eso CC es un valor de contenedor, no una propiedad intrínseca del material. Su relación con la retención hídrica se desarrolla en los capítulos 6 y 7.

**Valores orientativos de NCSU (p. 24).** Se basan en más de 2000 muestras. NCSU advierte que son guías y no normas.

| Sustrato | TP (% vol.) | AS (% vol.) | $D_s$ (g/cm³) | $U$ (g/g) |
|---|---|---|---|---|
| Mezcla de turba y perlita (*peat-lite*) | 85–88 | 9–10 | 0,14 | 2,5 |
| Turba:perlita 1:1 | 78 | 15–18 | 0,12 | 1,5–2,5 |
| Fibra de coco | 92–95 | 11–14 | 0,07–0,08 | 4,5–6,0 |
| Corteza de pino (< 0,5") | 75–80 | 19–24 | 0,20 | 1,5 |
| Turba de esfagno canadiense | 89–94 | 12–20 | 0,06–0,10 | 3,0–5,0 |
| Perlita | 68 | 28–32 | 0,15–0,17 | 1,0 |
| Vermiculita | 78–80 | 6–10 | 0,16–0,18 | 1,5–2,0 |

**Estructura en el momento de uso.** El manual insiste en que el sustrato no tiene estructura en el saco: la adquiere al llenarse el contenedor. Por eso las muestras se empacan a una humedad $U$ y una densidad aparente objetivo. La prueba deja de ser válida si el sustrato se hincha o se contrae más de 3 mm respecto del borde del cilindro (p. 5).

**Masa de empaque.** Para empacar una muestra a una densidad objetivo (NCSU, p. 12):

$$
m_{\text{empaque}} = D_s\,V_c\,(1 + U)
\tag{5.11}
$$

### 5.2.8 Incertidumbre de medida

Según la GUM, la incertidumbre típica combinada de una magnitud $y = f(x_1, \dots, x_N)$ con entradas no correlacionadas es [GUM 5.1.2, Ec. 10]:

$$
u_c^2(y) = \sum_{i=1}^{N}\left(\frac{\partial f}{\partial x_i}\right)^2 u^2(x_i)
\tag{5.12}
$$

**Productos y potencias.** Si $y = c\,x_1^{p_1} x_2^{p_2} \cdots$, la Ec. (5.12) se expresa en términos relativos [GUM 5.1.6, Ec. 12]. Aplicada a la Ec. (5.2) y a la Ec. (5.7):

$$
\left(\frac{u(D_s)}{D_s}\right)^2 = \left(\frac{u(m_s)}{m_s}\right)^2 + \left(\frac{2\,u(d)}{d}\right)^2 + \left(\frac{u(h)}{h}\right)^2, \qquad
\left(\frac{u(\theta)}{\theta}\right)^2 = \left(\frac{u(U)}{U}\right)^2 + \left(\frac{u(D_s)}{D_s}\right)^2
\tag{5.13}
$$

El diámetro pesa el doble que la altura porque aparece al cuadrado.

**Componentes de la incertidumbre:**

- **Tipo A** (réplicas). La incertidumbre de la media de $n$ réplicas es $s/\sqrt{n}$, donde $s$ es la desviación estándar experimental [GUM 4.2.3, Ec. 5].
- **Tipo B** (resolución de instrumentos). Si solo se conocen los límites ±$a$ (por ejemplo, la mitad de la resolución de una balanza), con una distribución rectangular $u = a/\sqrt{3}$ [GUM 4.3.7, Ec. 7].
- **Incertidumbre expandida:** $U_{95} = k\,u_c$.
  - $k$ = 2 da un nivel de confianza de cerca del 95 % solo si la distribución es aproximadamente normal y los grados de libertad efectivos son suficientes [GUM 6.3.3].
  - Con pocas réplicas se usa $t_{95}(\nu)$ de la Tabla G.2: $t_{95}(2)$ = 4,30, $t_{95}(3)$ = 3,18, $t_{95}(4)$ = 2,78, $t_{95}(5)$ = 2,57.

**Nota de notación.** La GUM usa $U$ para la incertidumbre expandida y este libro usa $U$ para la humedad gravimétrica. Para evitar confusiones, aquí la incertidumbre expandida se escribe $U_{95}$.

---

## 5.3 Implementación práctica

### 5.3.1 Protocolo del método del cilindro (GLOSOLAN-SOP-22)

**Cuándo no usar el cilindro (SOP, sección 2):**

- suelos con muchas raíces;
- suelos demasiado duros o demasiado húmedos (se pegan y se compactan);
- suelos con abundante material grueso;
- suelos sueltos o agrietados, que no se mantienen dentro del cilindro.

Con más del 25 % de material grueso en volumen, el SOP recomienda el método de excavación.

**Equipo:**

- **Campo:** cilindro de acero inoxidable de pared delgada (1 mm), biselado por fuera. La medida habitual es de 5 cm de diámetro × 5 cm de altura; el rango admitido es de 5–10 cm de diámetro y 7,5–15 cm de longitud. Volumen de muestra entre 100 y 250 cm³. Además, un martillo amortiguado y un cuchillo para enrasar.
- **Laboratorio:** estufa a 105 ± 5 °C, balanza de 0,01 g, desecador con desecante activo y bandeja.

**Pasos:**

1. **Medir el cilindro.** Medir con calibre el diámetro **interior** y la altura de cada cilindro antes de usarlo, y calcular $V_t$ con la Ec. (5.2). No usar el volumen nominal.
2. **Muestrear sin compactar.**
   - Limpiar la superficie y clavar el cilindro con golpes suaves o, mejor, presionando.
   - Comprobar que el nivel del suelo dentro del cilindro coincide con el de fuera. Si dentro queda más bajo, la muestra se compactó.
3. **Extraer y enrasar.** Excavar alrededor del cilindro, extraerlo, enrasar ambas caras y tapar y sellar con cinta.
4. **Hacer réplicas.** Tomar los cilindros contiguos para reducir la variabilidad del campo. El número de réplicas condiciona el factor de cobertura (sección 5.2.8).
5. **Almacenar.** Conservar las muestras a 15–25 °C y con humedad relativa ≤ 60 %. Si se quiere la humedad, pesar la masa húmeda **antes** de secar.
6. **Secar.** Secar a 105 ± 5 °C durante 24 h o hasta masa constante. Enfriar en el desecador y pesar.

NCSU advierte que los recipientes de plástico se funden a partir de 80 °C, que no deben meterse en la estufa muestras húmedas dentro de bolsas plásticas y que las muestras con mucha turba pueden requerir 48 h de secado.

7. **Calcular.** Calcular $D_s$ (5.2) y $U$ (5.5); después $\theta$ (5.7), $\phi$ (5.4), $S_w$ y $\phi_a$ (5.8) y $L$ (5.9).
8. **Controlar la calidad.**
   - Duplicar una muestra de control en cada lote.
   - Llevar una carta de control y establecer los límites de aceptación con 20 lotes (SOP, sección 11).

**Variante de campo (NRCS).** Usa microondas en ciclos de 4 min hasta masa constante. Es útil como diagnóstico. Para generar la humedad de referencia de una calibración de sensores (capítulos 8 a 10), este libro adopta la estufa a 105 °C del SOP.

**Por qué la gravimetría no se usa para monitorizar.** Es un método **destructivo**: cada dato consume la muestra. En este libro sirve para dos cosas:

- como referencia de calibración ($\theta_{\text{ref}}$);
- como verificación puntual.

No sirve para el seguimiento continuo, que corresponde a los sensores del Módulo 3.

### 5.3.2 Protocolo del porómetro de NCSU (sustratos)

1. **Determinar $U$** de 3 submuestras (estufa a 105 °C durante 24 h).
2. **Llevar el sustrato a la humedad de empaque.** Llevarlo a $U$ ≈ 1,5 g/g, cerrarlo en una bolsa y dejarlo equilibrar durante la noche.
3. **Empacar el núcleo.** Empacarlo en una columna, dejándola caer 5 veces desde 3–6 cm, y enrasar. Las réplicas se aceptan si su masa de empaque difiere menos del 5 %.
4. **Saturar.** Llenar el embudo por etapas, desde abajo, para no atrapar aire, y esperar 15 min.
5. **Drenar.** Drenar 60 min y medir $V_{dr}$. Pesar el núcleo húmedo y secarlo a 105 °C durante 24–48 h.
6. **Calcular** TP, CC, AS y $D_s$ con la Ec. (5.10) y la Ec. (5.2).

### 5.3.3 Implementación en Python y validación

```python
"""Relaciones masa-volumen e incertidumbre de medida (capítulo 5)."""
import math
import statistics as st

RHO_W = 1.0  # g/cm3: supuesto de F2 y USDA-NRCS

def vol_cilindro(d_cm, h_cm):
    """Ec. 5.2: V = pi d^2 h / 4 (diámetro interior), cm3."""
    return math.pi * d_cm ** 2 * h_cm / 4

def densidad_aparente(m_seca_g, v_cm3):
    """Ec. 5.2: Ds = ms / V, g/cm3 (sin el factor x100 impreso en GLOSOLAN)."""
    return m_seca_g / v_cm3

def ds_desde_nucleo_humedo(m_humeda_g, u, v_cm3):
    """Ec. 5.3 (USDA-NRCS)."""
    return m_humeda_g / (1 + u) / v_cm3

def porosidad(ds, dp=2.65):
    """Ec. 5.4; dp = 2,65 g/cm3 solo para suelos minerales."""
    return 1 - ds / dp

def humedad_gravimetrica(m_humeda_g, m_seca_g):
    """Ec. 5.5: U en base seca, g/g."""
    return (m_humeda_g - m_seca_g) / m_seca_g

def u_desde_base_humeda(w_h):
    """Ec. 5.6: de contenido de humedad en base húmeda (fracción) a U."""
    return w_h / (1 - w_h)

def theta_desde_u(u, ds, rho_w=RHO_W):
    """Ec. 5.7: theta = U Ds / rho_w, m3/m3."""
    return u * ds / rho_w

def lamina_mm(theta, z_m):
    """Ec. 5.9: L = 1000 theta z, mm."""
    return 1000 * theta * z_m

def porometro(m_humeda_g, m_seca_g, v_dren_ml, v_nucleo_cm3=347.5):
    """Ec. 5.10 (NCSU): TP, CC, AS en % vol. y Ds en g/cm3."""
    cc = (m_humeda_g - m_seca_g) / v_nucleo_cm3 * 100
    asp = v_dren_ml / v_nucleo_cm3 * 100
    return cc + asp, cc, asp, m_seca_g / v_nucleo_cm3

def agua_para_empaque(m_sustrato_g, u_actual, u_objetivo):
    """NCSU, Ec. [3]-[6]: agua a añadir (mL) para pasar de u_actual a u_objetivo."""
    m_seca = m_sustrato_g / (1 + u_actual)
    return m_seca * (1 + u_objetivo) - m_sustrato_g

# --- Incertidumbre (JCGM 100:2008) ------------------------------------------
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57}  # GUM, Tabla G.2

def u_rect(semiancho):
    """GUM 4.3.7, Ec. 7: distribución rectangular."""
    return semiancho / math.sqrt(3)

def u_rel_ds(m, um, d, ud, h, uh):
    """Ec. 5.13 (izquierda)."""
    return math.sqrt((um / m) ** 2 + (2 * ud / d) ** 2 + (uh / h) ** 2)

def u_abs_u(mh, ms, um):
    """Ec. 5.12 aplicada a U = (mh - ms)/ms, masas no correlacionadas."""
    return math.sqrt((um / ms) ** 2 + (mh / ms ** 2 * um) ** 2)

def u_rel_theta(u, uu, ds, uds):
    """Ec. 5.13 (derecha)."""
    return math.sqrt((uu / u) ** 2 + (uds / ds) ** 2)

if __name__ == "__main__":
    # USDA-NRCS, tablas 2-5: anillo de 3,66 cm de radio y 7,62 cm de altura (321 cm3)
    print(round(math.pi * 3.66 ** 2 * 7.62, 1))                       # 320,7 (NRCS, con 3,14: 321)
    u = humedad_gravimetrica(34, 27); ds = ds_desde_nucleo_humedo(490 - 5, u, 321)
    th = theta_desde_u(u, ds); phi = porosidad(ds)
    print(round(u, 3), round(ds, 2), round(th, 4), round(phi, 3), round(th / phi, 3), round(phi - th, 3))
    # F2: cilindro "de 100 cm3" de 5 x 5 cm y comprobación del balde
    print(round(vol_cilindro(5, 5), 2), round(4660 * 1.43, 1))
    # NCSU: 3000 g de sustrato con U = 0,86 llevados a U = 1,5
    print(round(agua_para_empaque(3000, 0.86, 1.5)))                   # 1032 mL
    print(round(vol_cilindro(7.62, 7.62), 1))                          # 347,5 cm3
```

**Resultados de la validación:**

| Comprobación | Fuente | Este código | Estado |
|---|---|---|---|
| NRCS: volumen del anillo (r = 3,66 cm, h = 7,62 cm) | 321 cm³ (con π = 3,14) | 320,7 cm³ (π exacto); 320,5 con 3,14 | ✔ (redondeo) |
| NRCS: $U$, $D_s$, $\theta$ | 0,259 g/g; 1,20 g/cm³; 0,3108 | 0,259; 1,20; 0,3111 | ✔ (la fuente redondea $D_s$ a 1,2 antes de multiplicar) |
| NRCS: lámina | 3,7 pulgadas por pie | 3,73 pulgadas por pie = 311 mm/m | ✔ |
| NRCS: $\phi$, poros llenos de agua, aire y sólidos | 54,7 %; 56,8 %; 23,6 %; 45,3 % | 54,7 %; 56,8 %; 23,6 %; 45,3 % | ✔ |
| NCSU: agua para pasar de 3000 g con $U$ = 0,86 a $U$ = 1,5 | 1032 mL | 1032 mL | ✔ |
| NCSU: volumen del núcleo de 7,6 cm | 347,50 cm³ | 347,5 cm³ | ✔ |
| F2: cilindro "de 100 cm³" (5 × 5 cm) | 100 cm³ | 98,17 cm³ | ✘ (ver 5.3.4) |

### 5.3.4 Erratas e inconsistencias de las fuentes

1. **GLOSOLAN-SOP-22, sección 9 (p. 9 del SOP).** Las dos fórmulas de densidad aparente terminan en "× 100". Con masa en g y volumen en cm³, ese factor da un número cien veces mayor, incompatible con g/cm³ y con la instrucción del propio SOP de informar al 0,01 g/cm³. Este libro usa la Ec. (5.2) sin ese factor. En la porosidad, en cambio, "× 100" sí es correcto porque la expresa en %.
2. **GLOSOLAN, Tabla 1 (p. 10 del SOP).**
   - Para "Sandy clays, silty clay loams, some clay loams" escribe "<1,58" en la columna de densidad que restringe las raíces. La tabla de NRCS de la que proviene dice ">1,58", que es lo coherente con el resto de la columna. Este libro usa ">1,58".
   - Para "Silts, silt loams" el valor ideal es "<1,30" en GLOSOLAN y "<1,40" en NRCS; este libro usa el de NRCS, la fuente original.
3. **GLOSOLAN, p. 10.** Cita "Arshad, Lowery y Grossman, 2015" en el texto, pero la lista de referencias da 1996.
4. **NRCS, tabla 4.** Llama a 2,65 g/cm³ "average bulk density of rock". Por la forma en que se usa en $\phi = 1 - D_s/2{,}65$, se trata de la densidad de los sólidos minerales, es decir, la densidad de partícula $D_p$. NRCS también expresa $\theta$ en "g/cm³" cuando, con $\rho_w$ = 1, son cm³/cm³.
5. **F2, p. 76.** Describe "100-cm³ steel cylinders (5 cm in diameter by 5 cm in height)", pero $\pi \times 2{,}5^2 \times 5$ = 98,17 cm³. Si se usara el volumen nominal, $D_s$ quedaría sesgada un −1,8 %. La Ec. 1 de F2 omite $\rho_w$ (sección 5.2.5).
6. **F2, comprobación del balde.** El volumen útil (4,66 L) por $D_s$ (1,43 g/cm³) da 6664 g de suelo seco, y F2 usó 7024 g de suelo **secado al aire**. Si ambas cifras son exactas, la diferencia (5,4 %) correspondería al agua higroscópica del suelo secado al aire. F2 no informa esa humedad, de modo que este cálculo es una inferencia y no un dato de la fuente.

---

## 5.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Usar el volumen nominal del cilindro | Diámetro interior y altura reales distintos | Sesgo sistemático de $D_s$ y $\theta$ (−1,8 % en el cilindro "de 100 cm³") | Medir con calibre y aplicar la Ec. (5.2) |
| Clavar el cilindro a golpes en suelo duro o seco | Muestra fracturada o compactada | $D_s$ sobrestimada | Presionar en lugar de golpear; comprobar el nivel dentro y fuera |
| Muestrear suelo muy húmedo o pegajoso | Compactación contra la pared | $D_s$ sobrestimada | Muestrear cerca de capacidad de campo (GLOSOLAN, sección 2) |
| Suelo con > 25 % de material grueso | El cilindro empuja las piedras | Volumen y masa no representativos | Método de excavación (GLOSOLAN, sección 7.1) |
| Confundir la humedad en base húmeda con $U$ | En sustratos se informa en base húmeda | $\theta$ subestimada (0,184 frente a 0,214 en el caso de 5.5) | Convertir con la Ec. (5.6) |
| Aplicar $D_p$ = 2,65 g/cm³ a sustratos | Supuesto solo válido para minerales | $\phi$ sobrestimada (92,5 % frente a 75–80 % en corteza) | Medir TP con el porómetro (Ec. 5.10) |
| Usar una $D_s$ de bibliografía en lugar de la local | $D_s$ varía con el manejo y la profundidad | Error en $\theta$ y $D_r$ (11 mm de diferencia en el caso de 5.5) | Medir $D_s$ en la profundidad y el lote de interés |
| Pesar la masa húmeda tarde | Evaporación durante el transporte | $U$ subestimada | Sellar los cilindros y pesar al llegar (GLOSOLAN, sección 8) |
| Secar en bolsa plástica o en plástico | Fusión o secado incompleto | Masa seca errónea | Bandejas resistentes al calor; nunca más de 105 °C (NCSU, p. 20) |
| Secado incompleto en sustratos con mucha turba | 24 h insuficientes | $U$ subestimada | Secar hasta masa constante (hasta 48 h) |
| Usar $k$ = 2 con 3 réplicas | Pocos grados de libertad | Intervalo de confianza demasiado estrecho | Usar $t_{95}(\nu)$ de la Tabla G.2 o aumentar las réplicas |
| Sustrato que se hincha o se contrae más de 3 mm en el porómetro | Estructura cambiante | TP, CC y AS no válidos | Empacar a la $U$ y la $D_s$ objetivo (NCSU, p. 8) |
| Usar la gravimetría para monitorizar | Método destructivo | Muestreo inviable y alteración del sitio | Gravimetría solo para calibración y verificación (capítulos 8 a 10) |

---

## 5.5 Caso de estudio: humedad y agotamiento inicial de un suelo franco

### Planteamiento

Se quiere conocer el agotamiento inicial $D_r$ del tomate del capítulo 4 (suelo franco, $\theta_{FC}$ = 0,25 m³/m³, $Z_r$ = 0,60 m) antes del primer riego de la media estación.

**Advertencia:** todos los datos de medición son hipotéticos. Los procedimientos y las fórmulas provienen de GLOSOLAN, NRCS y la GUM.

| Dato | Valor |
|---|---|
| Cilindro medido con calibre (resolución 0,02 mm) | $d$ = 4,98 cm, $h$ = 5,02 cm |
| Balanza | Resolución 0,01 g (la que exige GLOSOLAN) |
| Núcleo 1: masa húmeda / seca | 149,6 / 128,4 g |
| Núcleo 2: masa húmeda / seca | 153,1 / 131,9 g |
| Núcleo 3: masa húmeda / seca | 146,0 / 125,7 g |

### Paso 1 — Volumen real

$V_t$ = π × 4,98² × 5,02 / 4 = **97,78 cm³**. Con el valor nominal de 100 cm³, $D_s$ quedaría sesgada un 2,3 %.

### Paso 2 — $D_s$, $U$ y $\theta$ por núcleo

| Núcleo | $D_s$ (g/cm³) | $U$ (g/g) | $\theta$ (m³/m³) |
|---|---|---|---|
| 1 | 1,313 | 0,1651 | 0,2168 |
| 2 | 1,349 | 0,1607 | 0,2168 |
| 3 | 1,286 | 0,1615 | 0,2076 |
| **Media** | **1,316** | **0,1624** | **0,2137** |
| Desviación estándar $s$ | 0,032 | 0,0023 | 0,0053 |

$D_s$ = 1,32 g/cm³ está por debajo del valor ideal de 1,40 g/cm³ para suelos francos (NRCS, Tabla 1), así que no hay indicio de compactación.

### Paso 3 — Porosidad y aireación

- $\phi$ = 1 − 1,316/2,65 = **0,503**.
- $S_w$ = 0,2137/0,503 = **42,5 %**, por debajo del umbral de alerta del 60 % de NRCS.
- $\phi_a$ = **0,290** m³/m³.

**Sensibilidad al supuesto de $D_p$** (valores hipotéticos de ±0,05 g/cm³ alrededor de 2,65): $\phi$ varía entre 0,494 ($D_p$ = 2,60) y 0,513 ($D_p$ = 2,70).

### Paso 4 — Presupuesto de incertidumbre de $\theta$

**Tipo B (instrumentos):**

- balanza: $u(m) = 0{,}005/\sqrt{3}$ = 0,0029 g;
- calibre: $u(d) = u(h) = 0{,}001/\sqrt{3}$ cm;
- $u(D_s)/D_s$ = 0,026 %; $u(U)$ = 3,4 × 10⁻⁵ g/g;
- contribución a $\theta$: $u_B(\theta)$ = 7 × 10⁻⁵ m³/m³.

**Tipo A (réplicas):** $u_A(\theta) = s/\sqrt{3}$ = 0,0053/1,732 = **0,0031** m³/m³.

**Combinada:** $u_c(\theta) = \sqrt{u_A^2 + u_B^2}$ = **0,0031** m³/m³. Domina la variabilidad entre réplicas; la resolución de los instrumentos es despreciable.

**Expandida.** Como domina el tipo A, los grados de libertad efectivos son ≈ $n - 1$ = 2:

- con $t_{95}(2)$ = 4,30: $U_{95}(\theta)$ = 4,30 × 0,0031 = **0,013** m³/m³;
- con $k$ = 2 se obtendría 0,006 m³/m³, un intervalo con menos cobertura de la declarada.

**Resultado:** $\theta$ = 0,214 ± 0,013 m³/m³ (95 %, $\nu$ = 2).

### Paso 5 — Lámina y agotamiento inicial

- Lámina en la zona radicular: $L$ = 1000 × 0,2137 × 0,60 = **128,2 mm**.
- Agotamiento inicial (Ec. 4.7): $D_r$ = 1000 × (0,25 − 0,2137) × 0,60 = **21,8 mm**.
- Incertidumbre: $U_{95}(D_r)$ = 1000 × 0,013 × 0,60 ≈ **7,9 mm**, es decir, $D_r$ = 21,8 ± 7,9 mm.

Esta cifra supone que $\theta_{FC}$ y $Z_r$ no tienen incertidumbre; si se incluyeran, aumentaría.

**Lectura del resultado.** RAW es 32,9 mm (capítulo 4). El límite superior del intervalo (29,7 mm) queda por debajo de RAW, así que no hay estrés. Pero el margen hasta el primer riego es incierto en ± 8 mm, casi dos días de $ET_c$ (4,46 mm/día). Con 5 réplicas en lugar de 3, $t_{95}$ bajaría de 4,30 a 2,78.

### Paso 6 — Dos errores frecuentes

| Error | $\theta$ resultante | $D_r$ resultante | Diferencia con el valor correcto |
|---|---|---|---|
| Ninguno (valores medidos) | 0,214 | 21,8 mm | — |
| Usar $D_s$ = 1,43 g/cm³ de F2 (otro suelo) | 0,232 | 10,6 mm | −11,2 mm |
| Confundir $w_h$ (≈ 0,140) con $U$ | 0,184 | 39,7 mm | +17,9 mm (y "detectaría" estrés inexistente: 39,7 > RAW) |

```python
"""Caso 5.5 (datos hipotéticos). Requiere el módulo de la sección 5.3.3."""
d, h = 4.98, 5.02
V = vol_cilindro(d, h)
mh, ms = [149.6, 153.1, 146.0], [128.4, 131.9, 125.7]
Ds = [densidad_aparente(m, V) for m in ms]
U = [humedad_gravimetrica(a, b) for a, b in zip(mh, ms)]
th = [theta_desde_u(u, ds) for u, ds in zip(U, Ds)]
n = len(th); th_m = st.mean(th)
uA = st.stdev(th) / math.sqrt(n)
um, ul = u_rect(0.005), u_rect(0.001)                       # balanza 0,01 g; calibre 0,02 mm
uds = u_rel_ds(st.mean(ms), um, d, ul, h, ul) * st.mean(Ds)
uB = th_m * u_rel_theta(st.mean(U), u_abs_u(st.mean(mh), st.mean(ms), um), st.mean(Ds), uds)
uc = math.hypot(uA, uB); U95 = T95[n - 1] * uc
phi = porosidad(st.mean(Ds))
print(f"V {V:.2f} cm3; Ds {st.mean(Ds):.3f}; U {st.mean(U):.4f}; theta {th_m:.4f} +/- {U95:.4f} (95 %)")
print(f"phi {phi:.3f}; Sw {th_m / phi:.3f}; aire {phi - th_m:.3f}")
z, th_fc = 0.60, 0.25
print(f"L {lamina_mm(th_m, z):.1f} mm; Dr {1000 * (th_fc - th_m) * z:.1f} +/- {1000 * U95 * z:.1f} mm")
wh = st.mean([(a - b) / a for a, b in zip(mh, ms)])
print(f"Error w_h: theta {wh * st.mean(Ds):.3f}; error Ds 1,43: theta {st.mean(U) * 1.43:.3f}")
```

---

## 5.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** La Ec. 1 de F2 es $\theta = U \times D_s$. ¿Por qué es dimensionalmente incompleta y cuándo da el valor correcto?

*Criterio de verificación:* $U$ está en g/g y $D_s$ en g/cm³, de modo que el producto queda en g/cm³ y no en cm³/cm³. Falta dividir por $\rho_w$. Da el valor correcto cuando $D_s$ está en g/cm³ y se toma $\rho_w$ = 1 g/cm³.

**A2.** ¿Por qué no debe calcularse la porosidad de una mezcla de turba con $\phi = 1 - D_s/2{,}65$?

*Criterio de verificación:* 2,65 g/cm³ es la densidad de los sólidos minerales (NRCS). En sustratos orgánicos el valor calculado no coincide con la porosidad medida (turba: 96–98 % calculada frente a 89–94 % medida). La TP se mide con el porómetro.

**A3.** Un técnico mide $D_s$ con 3 cilindros y declara $\theta$ ± 2$u_c$ "al 95 %". ¿Qué está mal y cómo se corrige?

*Criterio de verificación:* con $n$ = 3 y dominio del tipo A, $\nu$ ≈ 2 y $t_{95}(2)$ = 4,30 (Tabla G.2 de la GUM). $k$ = 2 subestima el intervalo. Hay que usar 4,30 o aumentar las réplicas.

**A4.** ¿Por qué la gravimetría es el método de referencia para calibrar sensores, pero no sirve para programar el riego día a día?

*Criterio de verificación:* es una medición directa (masa y estufa a 105 °C), trazable con una balanza calibrada, pero destructiva y diferida unas 24 h. Para el seguimiento continuo se usan sensores calibrados contra ella.

### B. Problemas de cálculo

**B1.** Reproduzca el ejemplo de NRCS: núcleo húmedo más bolsa de 490 g, bolsa de 5 g, submuestra húmeda de 34 g y seca de 27 g, volumen de 321 cm³.

*Criterio de verificación:* $U$ = 0,259 g/g; $D_s$ = 1,20 g/cm³; $\theta$ = 0,311 m³/m³ (311 mm/m); $\phi$ = 54,7 %; poros llenos de agua 56,8 %; aire 23,6 %.

**B2.** Un laboratorio de sustratos informa un contenido de humedad del 75 % (base húmeda) para una mezcla con $D_s$ = 0,12 g/cm³. Calcule $U$ y $\theta$.

*Criterio de verificación:* $U$ = 0,75/0,25 = 3,0 g/g; $\theta$ = 3,0 × 0,12 = 0,36 m³/m³.

**B3.** En el caso de 5.5, ¿cuántas réplicas habría que tomar para que $U_{95}(\theta)$ ≤ 0,008 m³/m³, suponiendo $s$ = 0,0053?

*Criterio de verificación:* hay que cumplir $t_{95}(n-1)\,s/\sqrt{n}$ ≤ 0,008.
- $n$ = 4: 3,18 × 0,0053/2 = 0,0084 (no cumple).
- $n$ = 5: 2,78 × 0,0053/2,236 = 0,0066 (cumple).

Se necesitan **5 réplicas**.

**B4.** Siguiendo el manual de NCSU, ¿cuánta agua hay que añadir a 3000 g de sustrato con $U$ = 0,86 para empacarlo a $U$ = 1,5? ¿Qué masa de empaque corresponde a un núcleo de 347,5 cm³ con $D_s$ objetivo de 0,14 g/cm³?

*Criterio de verificación:*
- agua a añadir: 3000/1,86 × 2,5 − 3000 = 1032 mL;
- masa de empaque: 0,14 × 347,5 × 2,5 = 121,6 g.

**B5.** Un núcleo de porómetro (347,5 cm³) pesa 201,4 g húmedo después de drenar, 48,6 g seco y drena 52 mL. Calcule TP, CC, AS y $D_s$ (datos hipotéticos).

*Criterio de verificación:* CC = (201,4 − 48,6)/347,5 = 44,0 %; AS = 52/347,5 = 15,0 %; TP = 44,0 + 15,0 = 58,9 % (sin redondeo intermedio: 58,94 %); $D_s$ = 0,140 g/cm³.

---

## 5.7 Resumen de estado

1. $D_s = m_s/V_t$, con el volumen medido del cilindro (GLOSOLAN-SOP-22: estufa a 105 ± 5 °C, balanza de 0,01 g, resultado al 0,01 g/cm³). Se corrigieron el "× 100" de su fórmula y el "<1,58" de su Tabla 1.
2. $U = (m_h - m_s)/m_s$ (base seca) y $\theta = U\,D_s/\rho_w$. Hay que convertir la base húmeda con $U = w_h/(1 - w_h)$. La lámina equivalente es $L = 1000\,\theta\,z$ y enlaza con $D_r$ del capítulo 4.
3. $\phi = 1 - D_s/D_p$ con $D_p$ = 2,65 g/cm³ solo vale para minerales. En sustratos, TP, CC y AS se miden con el porómetro de NCSU y dependen de la altura del contenedor.
4. Según la GUM, la incertidumbre de $\theta$ la domina la variabilidad entre réplicas. Con $n$ = 3 se usa $t_{95}(2)$ = 4,30 en lugar de $k$ = 2. En el caso resuelto, $D_r$ = 21,8 ± 7,9 mm.
5. El capítulo 6 relaciona $\theta$ con el potencial mátrico $h$ (curva de retención y modelo de van Genuchten) para obtener $\theta_{FC}$ y $\theta_{WP}$ de un suelo concreto en lugar de tomarlos de la Tabla 7.5 de FAO-56.
