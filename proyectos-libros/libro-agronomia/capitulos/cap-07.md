# Capítulo 7 — Densidad aparente, agua disponible y sustratos en contenedor

**Módulo 2 — Física del medio poroso, densidad aparente y retención hídrica**

**Prerrequisitos:**

- **Capítulo 5:** $D_s$, $\theta = U D_s/\rho_w$, $\phi$, poros llenos de agua y propiedades de NCSU.
- **Capítulo 6:** modelo de van Genuchten, $\theta_{FC}$ = $\theta$(33 kPa), $\theta_{WP}$ = $\theta$(1500 kPa) y el ajuste del franco: $\theta_r$ = 0,0604; $\theta_s$ = 0,4553; $\alpha$ = 0,0306 1/cm; $n$ = 1,3089.
- **Capítulo 4:** TAW, RAW con $p$ = 0,421, $Z_r$ = 0,60 m y $ET_c$ = 4,465 mm/día.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **NGO21** | Ngo-Cong, D., Antille, D. L., van Genuchten, M. Th., Nguyen, H. Q., Tekeste, M. Z., Baillie, C. P. y Godwin, R. J. (2021). A modeling framework to quantify the effects of compaction on soil water retention and infiltration. *Soil Science Society of America Journal*, 85, 1931–1945. https://doi.org/10.1002/saj2.20328. Acceso abierto, CC BY-NC-ND. | `fuentes/NgoCong_2021_SSSAJ_Compaction.pdf`, del repositorio de la Universidad de Utrecht. Página de la revista = página del PDF + 1929. |
| **ALT18** | Altland, J. E., Owen, J. S., Jackson, B. E. y Fields, J. S. (2018). Physical and hydraulic properties of commercial pine-bark substrate products used in production of containerized crops. *HortScience*, 53(12), 1883–1890. https://doi.org/10.21273/HORTSCI13497-18 | `fuentes/Altland_2018_HortScience_PineBark.pdf`, copia de USDA-ARS. Página de la revista = página del PDF + 1882. |
| **NEH 652** | USDA-NRCS (1997), cap. 2 y cap. 9. | p. 2–16 (página 31 del PDF) y Fig. 9–1, p. 9–5 (página 246 del PDF). |
| **NCSU** | Fonteno y Harden (2003). | pp. 6–7 (definiciones), 8 (contracción y expansión) y 24 (valores de referencia). |
| **F4** | Criscione, K. *Measuring Nursery Plant Water Use in Containers* (SPES-750P). | Pp. 1–2. |
| **NRCS** | *Soil Health — Bulk Density/Moisture/Aeration* (2019). | Tabla 1 y p. 3. |
| **F2** | DYNA (2020). | P. 76. |
| **VG80, RETC, GUM** | Como en el capítulo 6. | — |

**Fuentes nuevas y búsquedas sin resultado** (búsquedas con `exa` el 28-nov-2026):

- NGO21 y ALT18 se descargaron con `curl -L` de repositorios institucionales de acceso abierto.
- Para "Diotto *et al.*" no se encontró ningún estudio sobre densidad aparente y agua disponible. El nombre solo aparece como coautor de un trabajo sobre sensores TDR y FDR (Zhu *et al.*, 2019), que corresponde a los capítulos 9 a 11.
- La función de pedotransferencia de Saxton y Rawls (2006), con ajuste por densidad, no está en acceso abierto. Las implementaciones de terceros discrepan en el coeficiente de ajuste (0,2 frente a 0,25), así que **no se usa**.
- Tampoco se pudo descargar Jackson *et al.* (2009), sobre la contracción de sustratos en contenedor durante 70 semanas, y no se usa ninguno de sus valores.

**Método de verificación.** El módulo Python de la sección 7.3.3 reproduce:

- la Tabla 4 de NGO21 en los 7 suelos: $\theta_{sc}$ y $\theta_{rc}$ exactos, $\alpha_c$ con una diferencia de hasta un 2,3 %;
- las reducciones de agua disponible gravimétrica que da el texto de NGO21 para Mountview (8 %) y Lexington (41 %);
- el ejemplo del nomograma de NEH 652 (Fig. 9–1);
- la humedad a 100 hPa de la Tabla 4 de ALT18.

Las páginas de NGO21 con ecuaciones (p. 1936) y las tablas de ALT18 se leyeron en la imagen de la página.

---

## 7.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. **Cuantificar cómo cambia el agua disponible al compactarse un suelo**, en base volumétrica y gravimétrica, con el modelo de NGO21 aplicado a la curva de van Genuchten. Se verifica con el caso de la sección 7.5, parte A, y con el problema B1.
2. **Explicar por qué TAW por metro de suelo puede aumentar con la compactación** mientras empeoran la aireación, la infiltración y la exploración radicular, y elegir los indicadores que sí detectan el daño. Se verifica con A1 y B2.
3. **Comparar suelo mineral y sustrato**: porosidad total, capacidad de contenedor, espacio de aire, macroporos y evaporación superficial. Se verifica con A3 y B3.
4. **Calcular el efecto de la altura del contenedor** sobre la capacidad de contenedor y el espacio de aire, a partir de la curva de retención del sustrato. Se verifica con la parte B del caso y con B4.
5. **Describir el cambio físico del sustrato en el tiempo** (envejecimiento de la corteza) y traducirlo en volumen de riego. Se verifica con B5.

### Alcance

- **Incluye:**
  - el efecto de $D_s$ sobre la curva de retención, TAW y la aireación;
  - las propiedades estáticas de los sustratos;
  - el equilibrio hidrostático en el contenedor;
  - el envejecimiento de la corteza de pino.
- **No incluye:**
  - la conductividad hidráulica y la infiltración (NGO21 las simula con HYDRUS-1D; aquí solo se citan sus resultados);
  - los suelos expansivos, cuyo volumen cambia con la humedad;
  - el diseño de mezclas de sustratos;
  - el efecto de $D_s$ sobre la lectura de los sensores, que se trata en los capítulos 9 a 11;
  - el balance gravimétrico del contenedor, que se trata en el capítulo 12.

---

## 7.2 Fundamento físico y matemático

### 7.2.1 Primera aproximación: humedad gravimétrica constante (NEH 652)

Con $\theta = U\,D_s/\rho_w$ (Ec. 5.7), si se supone que la humedad gravimétrica a capacidad de campo ($U_{FC}$) y en el punto de marchitez ($U_{WP}$) depende solo de la textura, la lámina disponible crece linealmente con $D_s$:

$$
TAW = 1000\,(U_{FC} - U_{WP})\,\frac{D_s}{\rho_w}\,Z_r
\tag{7.1}
$$

donde:

- $U$ está en g/g;
- $D_s$ y $\rho_w$ están en g/cm³;
- $Z_r$ está en m;
- TAW está en mm.

**El nomograma de NEH 652.** La Fig. 9–1 del manual hace exactamente esto: entra con la humedad gravimétrica (%) de la textura y sale con pulgadas de agua por pie de suelo para cada $D_s$ entre 1,3 y 1,8 g/cm³.

En su ejemplo gráfico (franco), el manual lee:

- capacidad de campo ≈ 19,5 % y punto de marchitez ≈ 11 % (en peso);
- con $D_s$ = 1,5 g/cm³: 19,5 × 1,5 × 0,12 = 3,51 pulgadas/pie y 11 × 1,5 × 0,12 = 1,98 pulgadas/pie, que coinciden con 3,5 y 2,0 en la escala de la figura;
- en unidades SI, (0,195 − 0,11) × 1,5 × 1000 = **127,5 mm/m** de agua disponible.

**Limitación física.** La Ec. (7.1) no puede valer en todo el rango, porque el agua no puede superar el volumen de poros:

$$
\phi = 1 - \frac{D_s}{D_p}, \qquad \theta_{FC} \le \theta_s < \phi
\tag{7.2}
$$

Con $U_{FC}$ constante, $\theta_{FC}$ crece con $D_s$ mientras $\phi$ disminuye, de modo que la porosidad de aire a capacidad de campo se anula a densidades altas (sección 7.5, paso A3).

El propio NEH 652 (p. 2–16) advierte que los suelos densos tienen menor agua disponible, y que la densidad puede causar diferencias de agua disponible de **−50 % a +30 %** respecto de las densidades medias. Es decir, el efecto puede tener cualquier signo, y la Ec. (7.1) solo describe uno de ellos.

### 7.2.2 Modelo de compactación de NGO21

NGO21 parte de la curva de van Genuchten del suelo sin compactar y construye la del suelo compactado con cuatro hipótesis (p. 1936).

**1. La fracción de aire atrapado $P_a$ no cambia** (Ec. 3 de NGO21: $\theta_s = \phi(1 - P_a)$). Por tanto:

$$
\theta_{sc} = \theta_s\,\frac{D_p - D_{sc}}{D_p - D_s}
\tag{7.3}
$$

donde:

- $D_{sc}$ es la densidad aparente del suelo compactado;
- $D_p$ = 2,65 g/cm³ (NGO21, siguiendo a McKenzie *et al.*, 2002; el mismo valor del capítulo 5).

**2. La humedad gravimétrica residual y la del punto de marchitez no cambian.** NGO21 lo justifica con datos que muestran que la compactación apenas afecta a los poros que retienen agua a 1500 kPa o más (Ecs. 7 y 8):

$$
\theta_{rc} = \theta_r\,\frac{D_{sc}}{D_s}, \qquad \theta_{wc} = \theta_w\,\frac{D_{sc}}{D_s}
\tag{7.4}
$$

**3. El exponente $n$ no cambia.** Es el "enfoque 2" de NGO21. Los autores observaron que, en su enfoque 1, $n$ variaba menos de un 3 % con la compactación (Tabla 3), y el enfoque 2 ajustó algo mejor: RMSE medio de 0,027 m³/m³ frente a 0,030 (Tabla 2).

**4. $\alpha$ se despeja** imponiendo que la curva compactada pase por $\theta_{wc}$ en $h_w$ (Ec. 11):

$$
\alpha_c = \frac{1}{h_w}\left[\left(\frac{\theta_{wc} - \theta_{rc}}{\theta_{sc} - \theta_{rc}}\right)^{-1/m} - 1\right]^{1/n}, \qquad m = 1 - \frac{1}{n}
\tag{7.5}
$$

donde $h_w$ es la succión del punto de marchitez en cm: 15 291 cm con la conversión de NGO21 ($g$ = 9,81 m/s²), o 15 296 cm con la del capítulo 6.

**Resultados de NGO21** (resumen y p. 1940):

- un aumento de $D_s$ del 10 al 20 % redujo la infiltración acumulada entre un 55 y un 82 %;
- redujo el agua disponible, expresada en base **gravimétrica** entre 10 y 1500 kPa, entre un 3 y un 49 %;
- en promedio, esa agua bajó 0,014 kg/kg (desviación típica 0,006) por cada 0,1 g/cm³ de aumento de $D_s$;
- el efecto se concentra entre la saturación y unos 100 kPa (poros grandes) y es despreciable por encima de 1000 kPa.

### 7.2.3 Indicadores de aireación

Se usan la porosidad de aire y el grado de llenado de poros a capacidad de campo (Ec. 5.8):

$$
\varepsilon_{a,FC} = \phi - \theta_{FC}, \qquad S_{w,FC} = \frac{\theta_{FC}}{\phi}
\tag{7.6}
$$

NRCS (p. 3) indica que, cuando el 60 % o más de los poros están llenos de agua, se alteran procesos como la respiración y el ciclo del nitrógeno. **Criterio editorial:** este libro usa $S_{w,FC}$ ≥ 0,60 como señal de alerta de aireación tras cada riego que lleva el suelo a capacidad de campo.

La Tabla 1 de NRCS (capítulo 5) da, para francos, $D_s$ ideal < 1,40 g/cm³, 1,63 g/cm³ como valor que puede afectar a las raíces y > 1,80 g/cm³ como restrictivo.

### 7.2.4 Sustratos: propiedades estáticas y altura del contenedor

En el contenedor, el sustrato se satura y se deja drenar libremente por el fondo. Según NCSU (pp. 6–7):

- La **capacidad de contenedor (CC)** es el agua retenida tras saturar y drenar. Depende de la altura del contenedor: "the taller the container, the more drainage it will cause, and the less capacity of the substrate to hold water".
- El **espacio de aire (AS)** varía en sentido inverso.
- $TP = CC + AS$.

**Equilibrio hidrostático (criterio editorial derivado de RETC, Ec. 1).** Cuando cesa el drenaje, el flujo vertical es nulo: $K(\partial h/\partial z - 1) = 0$. Por tanto, la succión a una altura $z$ sobre el fondo, donde el agua libre se mantiene en contacto con los orificios de drenaje, es $h = z$ (en cm de columna de agua). La capacidad de contenedor de un recipiente de altura $H$ es la media de la curva de retención entre 0 y $H$:

$$
CC(H) = \frac{1}{H}\int_0^{H}\theta(s)\,ds, \qquad AS(H) = TP - CC(H)
\tag{7.7}
$$

Así se explica la observación de NCSU: un núcleo de porómetro de 7,6 cm y una maceta de 30 cm del mismo sustrato tienen distinta CC.

La Ec. (7.7) supone:

- un sustrato homogéneo, sin contracción;
- un contenedor cilíndrico;
- el fondo en contacto con el agua libre al final del drenaje.

**Agua disponible del contenedor (criterio editorial).** Se toma como límite inferior una succión $h_{lim}$ uniforme en todo el contenedor:

$$
V_{disp} = \left[CC(H) - \theta(h_{lim})\right]\,V_c
\tag{7.8}
$$

donde $V_c$ es el volumen de sustrato en L. Con $h_{lim}$ = 100 hPa, $\theta(h_{lim})$ es la columna ">100 hPa" de la Tabla 4 de ALT18. Esa tabla define además:

- el agua fácilmente disponible (EAW): la retenida entre −10 y −50 hPa;
- la capacidad tampón de agua (WBC): la retenida entre −50 y −100 hPa.

### 7.2.5 Macroporos, evaporación y envejecimiento del sustrato

**Macroporos y evaporación (F4, p. 1).** Las cortezas de vivero, con partículas que a veces superan las 2 pulgadas (≈ 5 cm), tienen una proporción mayor de poros grandes ("macro-pores or gravitational pores") que los sustratos finos como la turba. Esos poros ceden el agua con facilidad, y la evaporación se concentra en las capas superiores de la corteza. La transpiración, sin embargo, es la vía principal de pérdida de agua del contenedor.

**Envejecimiento de la corteza (ALT18, Tabla 1, p. 1886).** El envejecimiento desplaza la granulometría hacia partículas finas, con más poros pequeños dentro de un volumen total de poros casi constante:

| Edad de la corteza | AS (% vol.) | CC (% vol.) | TP (% vol.) | $D_s$ (g/cm³) | Finos < 0,5 mm (% en peso) |
|---|---|---|---|---|---|
| Fresca (≤ 1 mes, 5 fuentes) | 49,0 | 29,9 | 78,8 | 0,15 | 9,1 |
| En envejecimiento (1–3 meses, 2 fuentes) | 39,4 | 40,7 | 80,1 | 0,17 | 12,2 |
| Envejecida (≥ 6 meses, 6 fuentes) | 31,8 | 50,8 | 82,6 | 0,17 | 17,1 |

**Rangos recomendados que cita ALT18 para mezclas de sustratos:**

- AS: 10–30 % (Bilderback *et al.*, 2013; ALT18, p. 1885);
- CC: 45–65 % (Bilderback *et al.*, 2005; p. 1887);
- $D_s$: 0,19–0,70 g/cm³ (p. 1888).

Las cortezas solas de ALT18 tienen una $D_s$ menor que ese rango, porque las normas se refieren a mezclas.

**Contraste con el suelo mineral.** En el suelo, la compactación aumenta $D_s$ y reduce $\phi$ siguiendo $1 - D_s/D_p$. En la corteza, $D_s$ sube un 13 % con la edad (de 0,15 a 0,17), pero TP no baja, sino que sube 3,8 puntos. Lo que cambia es el **reparto** de los poros entre aire y agua. Es otra razón para no aplicar $D_p$ = 2,65 a sustratos (capítulo 5).

---

## 7.3 Implementación práctica

### 7.3.1 Protocolo para evaluar la compactación de un lote

1. **Medir $D_s$** con cilindros (capítulo 5) en la zona afectada (huellas de rodada, cabeceras) y en una zona de referencia, a la misma profundidad y en varias capas.
2. **Calcular el factor de compactación** $f = D_{sc}/D_s$. NGO21 validó su modelo hasta $f$ = 1,2. Ese rango cubre, según sus referencias, el efecto de una pasada de maquinaria de cosecha (6–25 %).
3. **Construir la curva compactada** con las Ecs. (7.3) a (7.5) a partir de la curva medida en la zona de referencia (capítulo 6).
4. **Recalcular** $\theta_{FC}$, $\theta_{WP}$ y TAW, y también $\varepsilon_{a,FC}$ y $S_{w,FC}$ (Ec. 7.6).
5. **Contrastar** con la Tabla 1 de NRCS y con la alerta de $S_{w,FC}$ ≥ 0,60.
6. **Comprobar la profundidad radicular efectiva.** Si la compactación limita las raíces, $Z_r$ disminuye y con él TAW, aunque $\theta_{FC} - \theta_{WP}$ aumente.

### 7.3.2 Protocolo para sustratos en contenedor

1. **Caracterizar el lote** de sustrato con el porómetro (TP, CC, AS y $D_s$; capítulo 5), empacado a la $D_s$ de uso. F2 hizo lo mismo con suelo: llenó baldes con 7024 g "in order to maintain soil density (1.43)".
2. **Si se dispone de la curva** $\theta(h)$, que ALT18 midió con el método evaporativo, estimar el efecto de la altura del contenedor con la Ec. (7.7). Aplicarlo como corrección relativa sobre la CC del porómetro (sección 7.5, parte B), no como valor absoluto.
3. **Medir en el propio contenedor** el agua retenida y el consumo con el protocolo gravimétrico de F4 (capítulo 12):
   - saturar y drenar 1 h;
   - pesar y volver a pesar a las 24 h;
   - para el agua disponible total, pesar de nuevo cuando la planta se marchite.
4. **Repetir la caracterización** con cada lote nuevo de sustrato. F4 (p. 1) señala que el consumo cambia con la estación, el crecimiento de la planta, el tipo de sustrato y la región. **Criterio editorial:** repetir también tras cambios visibles de la superficie, como asentamiento o costras, porque el envejecimiento altera CC y AS (ALT18).

### 7.3.3 Implementación en Python y validación

Requiere `numpy` y `scipy`. Se reutiliza la curva de van Genuchten del capítulo 6.

```python
"""Densidad aparente, compactación y sustratos en contenedor (capítulo 7)."""
import numpy as np
from scipy.integrate import quad

DP = 2.65                                   # g/cm3 (NRCS; NGO21)
CM_POR_KPA = 1000.0 / (1000.0 * 9.80665) * 100.0

def vg_theta(h_cm, tr, ts, alpha, n):
    """Ec. 6.3 (m = 1 - 1/n)."""
    m = 1.0 - 1.0 / n
    return tr + (ts - tr) / (1.0 + (alpha * np.asarray(h_cm, float)) ** n) ** m

def taw_u_constante(u_fc, u_wp, ds, zr_m, rho_w=1.0):
    """Ec. 7.1 (NEH 652, Fig. 9-1): TAW en mm suponiendo U constante."""
    return 1000.0 * (u_fc - u_wp) * ds / rho_w * zr_m

def compactar_vg(tr, ts, alpha, n, ds0, ds_c, h_w=1500 * CM_POR_KPA, dp=DP):
    """Ecs. 7.3-7.5 (NGO21, Ecs. 6, 7, 8 y 11; enfoque 2, n constante)."""
    m = 1.0 - 1.0 / n
    tw = float(vg_theta(h_w, tr, ts, alpha, n))
    f = ds_c / ds0
    tsc, trc, twc = ts * (dp - ds_c) / (dp - ds0), tr * f, tw * f
    ac = (((twc - trc) / (tsc - trc)) ** (-1.0 / m) - 1.0) ** (1.0 / n) / h_w
    return trc, tsc, ac, n

def indicadores(params, ds, zr_m, h_fc_kpa=33.0, h_wp_kpa=1500.0, dp=DP):
    """theta_FC, theta_WP, TAW (mm), porosidad de aire y S_w a capacidad de campo (Ec. 7.6)."""
    fc = float(vg_theta(h_fc_kpa * CM_POR_KPA, *params))
    wp = float(vg_theta(h_wp_kpa * CM_POR_KPA, *params))
    phi = 1.0 - ds / dp
    return {"FC": fc, "WP": wp, "TAW": 1000.0 * (fc - wp) * zr_m,
            "phi": phi, "aire_FC": phi - fc, "Sw_FC": fc / phi}

def awsc_grav(params, ds, h_alta_kpa=10.0, h_baja_kpa=1500.0, kpa_cm=CM_POR_KPA):
    """Agua disponible gravimétrica de NGO21 (10-1500 kPa), kg/kg."""
    t_hi = float(vg_theta(h_alta_kpa * kpa_cm, *params))
    t_lo = float(vg_theta(h_baja_kpa * kpa_cm, *params))
    return (t_hi - t_lo) / ds

def cc_contenedor(params, altura_cm):
    """Ec. 7.7: capacidad de contenedor media (m3/m3) por equilibrio hidrostático."""
    return quad(lambda s: float(vg_theta(s, *params)), 0.0, altura_cm)[0] / altura_cm

if __name__ == "__main__":
    # 1) NEH 652, Fig. 9-1: franco, 19,5 % y 11 % en peso, Ds = 1,5 g/cm3
    print(round(19.5 * 1.5 * 0.12, 2), round(11 * 1.5 * 0.12, 2),
          round(taw_u_constante(0.195, 0.11, 1.5, 1.0), 1))           # 3,51 / 1,98 pulg/pie; 127,5 mm/m
    # 2) NGO21, Tabla 4 (Mountview y Lexington) con h_w = 1500/(1e-5*1000*9,81) cm
    hw = 1500 / (1e-5 * 1000 * 9.81)
    for nombre, ds0, p0, tabla in [
            ("Mountview", 1.11, (0.0010, 0.5521, 0.0654, 1.27), [(0.5123, 0.0344), (0.4725, 0.0183)]),
            ("Lexington", 1.43, (0.0010, 0.4374, 0.0020, 1.58), [(0.3861, 0.0014), (0.3348, 0.0009)])]:
        aw = [awsc_grav(p0, ds0, kpa_cm=1 / (1e-5 * 1000 * 9.81))]
        for f, (ts_tab, a_tab) in zip((1.1, 1.2), tabla):
            pc = compactar_vg(*p0, ds0, ds0 * f, h_w=hw)
            aw.append(awsc_grav(pc, ds0 * f, kpa_cm=1 / (1e-5 * 1000 * 9.81)))
            print(nombre, f, round(pc[1], 4), ts_tab, round(pc[2], 4), a_tab)
        print(nombre, "reducción del agua disponible gravimétrica con +20 %:", round(1 - aw[2] / aw[0], 3))
    # 3) ALT18, Tabla 4: theta a 100 hPa (columna ">100 hPa")
    for fuente, p, tab in [("X", (0.175, 0.799, 1.4476, 1.3703), 26.96),
                           ("Y", (0.281, 0.833, 0.3692, 1.9664), 29.92),
                           ("Z", (0.140, 0.795, 2.2209, 1.3576), 23.28)]:
        print(fuente, round(100 * float(vg_theta(100 * 1.0197, *p)), 2), tab)
```

**Resultados de la validación:**

| Comprobación | Fuente | Este código | Estado |
|---|---|---|---|
| NEH 652, Fig. 9–1: franco con $D_s$ = 1,5 g/cm³ | 3,5 y 2,0 pulgadas/pie (lectura gráfica) | 3,51 y 1,98 pulgadas/pie; 127,5 mm/m | ✔ |
| NGO21, Tabla 4: $\theta_{sc}$ (7 suelos, ±10 y ±20 %) | p. ej., Mountview 0,5123 / 0,4725 | 0,5123 / 0,4725; los 14 casos difieren ≤ 0,0004 | ✔ |
| NGO21, Tabla 4: $\theta_{rc}$ | 0,0011 / 0,0012 | 0,0011 / 0,0012 | ✔ |
| NGO21, Tabla 4: $\alpha_c$ | p. ej., Mountview 0,0344 / 0,0183 | 0,0348 / 0,0186; diferencia máxima del 2,3 % (Hartsells) | ✔ (ver 7.3.4) |
| NGO21, p. 1940: reducción del agua disponible gravimétrica con +20 % | ≈ 8 % (Mountview); 41 % (Lexington) | 7,8 %; 40,8 % | ✔ |
| ALT18, Tabla 4: $\theta$ a 100 hPa | 26,96 / 29,92 / 23,28 % | 27,31 / 29,76 / 23,42 % | ✔ (≤ 0,4 puntos) |
| ALT18, Tabla 4: EAW (−10 a −50 hPa) a partir de los parámetros | 11,79 / 9,56 / 10,18 % | 10,20 / 11,57 / 9,32 % | ✘ (ver 7.3.4) |

### 7.3.4 Erratas e inconsistencias de las fuentes

1. **NGO21, Tabla 3, nota (p. 1938).** Dice "CV is the ratio of mean to SD", cuando el coeficiente de variación es la desviación típica dividida por la media. Los valores de la tabla siguen la definición correcta: Mountview, 0,0082/0,0579 = 14,2 %, frente a 14,10 % impreso.
2. **NGO21, Tabla 4.** Con la Ec. (7.5) y la $\theta_w$ calculada a partir de la curva sin compactar, $\alpha_c$ difiere hasta un 2,3 % del valor tabulado. Probablemente los autores usaron la $\theta_w$ medida. No es una errata, pero indica que $\alpha_c$ es sensible a $\theta_w$.
3. **ALT18, Tabla 1.** La media de AS de la corteza envejecida aparece como "31.8.0 ± 2.1"; el valor correcto es 31,8 (media de los seis valores = 31,77).
4. **ALT18, resumen (p. 1883).** Afirma que el envejecimiento "increased container capacity (CC) 21.4%", pero las medias de la Tabla 1 dan 50,8 − 29,9 = **20,9** puntos. La cifra de AS (−17,2 puntos) sí coincide. La diferencia puede venir de medias estimadas por el modelo estadístico en lugar de medias aritméticas; este libro usa las de la Tabla 1.
5. **ALT18, Tabla 4.** La cabecera indica "cm³·cm⁻³" para EAW, WBC y ">100 hPa", pero los valores están en % del volumen (11,79 significa 0,1179 m³/m³). Además, EAW y WBC no se reproducen a partir de los parámetros tabulados (diferencias de 0,8 a 2,0 puntos), aunque $\theta$(100 hPa) sí. Probablemente se calcularon con los datos medidos y no con la curva ajustada. Este libro usa la columna ">100 hPa" y no EAW ni WBC.
6. **NEH 652 (pp. 2–16 y 9–6).** Define la densidad aparente con el volumen del suelo **cerca de la capacidad de campo**. El método del cilindro de GLOSOLAN toma el volumen del suelo en el estado en que se muestrea. En suelos que se contraen y se expanden, los dos criterios dan valores distintos.

---

## 7.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o situación | Modo de fallo | Consecuencia | Mitigación |
|---|---|---|---|
| Aplicar la Ec. (7.1) (U constante) a un suelo compactado | Ignora la pérdida de poros grandes | TAW sobrestimada (94,3 frente a 86,1 mm con +20 % en el caso de 7.5) y porosidad de aire casi nula | Usar el modelo de NGO21 o medir la curva |
| Juzgar la compactación solo por TAW en mm/m | En base volumétrica, TAW puede subir | Falsa conclusión de mejora | Revisar también $S_{w,FC}$, $\varepsilon_{a,FC}$, la $D_s$ de NRCS y la profundidad radicular |
| Usar una $D_s$ de referencia en lugar de la de la zona compactada | La compactación es local (rodadas) | $\theta$ y TAW mal calculadas | Muestrear por separado zonas compactadas y de referencia |
| Extrapolar NGO21 más allá de $f$ = 1,2 | Fuera del rango validado | Curva poco fiable | Medir la curva del suelo compactado |
| No considerar la infiltración | La compactación la reduce entre un 55 y un 82 % (NGO21) | Escorrentía, encharcamiento | Ajustar la intensidad de riego (capítulo 13) |
| Calibrar un sensor a una $D_s$ distinta de la de campo | La calibración depende de $D_s$ | Sesgo de $\theta$ | Empacar a la $D_s$ de campo, como hizo F2 (capítulos 9 a 11) |
| Usar la CC del porómetro (7,6 cm) en una maceta alta | CC depende de la altura (NCSU) | Volumen de riego sobrestimado | Corregir con la Ec. (7.7) o medir en el contenedor (F4) |
| Predecir CC directamente con la curva evaporativa | Método distinto del porómetro | CC sobrestimada entre 4 y 17 puntos (ALT18, fuentes X, Y y Z) | Usar la curva solo para la corrección relativa por altura |
| Mantener la programación de riego con corteza que envejece | CC +20,9 y AS −17,2 puntos (ALT18) | Exceso de agua y falta de aire en el sustrato envejecido | Recaracterizar cada lote y volver a medir el consumo (F4) |
| Calcular TP de un sustrato con $D_p$ = 2,65 g/cm³ | Supuesto de suelo mineral | TP mal estimada | Medir TP con el porómetro (capítulo 5) |
| Sustrato que se hincha o se contrae más de 3 mm en el porómetro | Estructura cambiante (NCSU, p. 8) | TP, CC y AS no válidos | Empacar a la humedad y la $D_s$ objetivo |
| Programar el riego de corteza gruesa sin considerar la superficie | Evaporación concentrada en la capa superior (F4) | Superficie seca con el interior húmedo | Medir la humedad a la profundidad de las raíces, no en superficie (capítulos 9 a 11) |

---

## 7.5 Caso de estudio

**Advertencia:** los escenarios de compactación, el contenedor y el consumo de la planta son hipotéticos. Los modelos y los parámetros provienen de NGO21, ALT18, NEH 652, NRCS y del capítulo 6.

### Parte A — Compactación del franco del tomate por el paso de maquinaria

**Planteamiento.** En las huellas de rodada, $D_s$ sube un 10 % y un 20 % respecto de la zona de referencia ($D_s$ = 1,316 g/cm³, capítulo 5). La curva de referencia es la del capítulo 6.

**Paso A1 — Aire atrapado de referencia.** $\phi_0$ = 1 − 1,316/2,65 = 0,503, de modo que $P_a$ = 1 − 0,4553/0,503 = 0,096.

NGO21 usa 0,05 para suelos de textura media, pero la Ec. (7.3) solo depende del cociente $\theta_s/\phi$, así que se usa el valor medido.

**Paso A2 — Curvas compactadas** (Ecs. 7.3 a 7.5, con $h_w$ = 15 296 cm):

| $f$ | $D_s$ (g/cm³) | $\theta_s$ | $\theta_r$ | $\alpha$ (1/cm) | $\theta$(33 kPa) | $\theta$(1500 kPa) | TAW ($Z_r$ = 0,60 m) |
|---|---|---|---|---|---|---|---|
| 1,0 | 1,316 | 0,4553 | 0,0604 | 0,0306 | 0,2505 | 0,1195 | 78,6 mm |
| 1,1 | 1,448 | 0,4104 | 0,0664 | 0,0144 | 0,2720 | 0,1315 | 84,3 mm (+7,3 %) |
| 1,2 | 1,579 | 0,3655 | 0,0725 | 0,0064 | 0,2869 | 0,1434 | 86,1 mm (+9,5 %) |

**Qué parte de la curva cambia.** La pérdida se concentra en la parte húmeda. Para $f$ = 1,2:

- a 0 kPa, $\theta$ pasa de 0,455 a 0,366 (−0,089);
- a 10 kPa, de 0,325 a 0,336, ya por encima: las curvas se cruzan entre 3 y 10 kPa;
- a 1500 kPa, de 0,120 a 0,143, por efecto de la mayor masa de suelo por unidad de volumen.

Es el comportamiento que describe NGO21: la compactación elimina poros grandes y aumenta la proporción de poros medianos y pequeños.

**Paso A3 — Indicadores de aireación y comparación con la hipótesis de U constante:**

| $f$ | $\phi$ | $\varepsilon_{a,FC}$ (NGO21) | $S_{w,FC}$ (NGO21) | TAW con U constante (Ec. 7.1) | $\varepsilon_{a,FC}$ con U constante |
|---|---|---|---|---|---|
| 1,0 | 0,503 | 0,253 | 0,50 | 78,6 mm | 0,253 |
| 1,1 | 0,454 | 0,182 | **0,60** | 86,4 mm | 0,178 |
| 1,2 | 0,404 | 0,117 | **0,71** | 94,3 mm | 0,104 |

**Lectura de los resultados:**

- **Base volumétrica:** TAW por metro de suelo sube ligeramente con la compactación, porque hay más masa de suelo por volumen.
- **Base gravimétrica:** el agua disponible entre 10 y 1500 kPa baja de 0,156 a 0,144 kg/kg (−7,9 %) y a 0,122 kg/kg (−22,1 %). La caída es de 0,009–0,013 kg/kg por cada 0,1 g/cm³, dentro del rango de NGO21 (0,014 ± 0,006).
- **Aireación:**
  - con $f$ = 1,1, $D_s$ = 1,45 g/cm³ ya supera el valor ideal para francos (< 1,40) y $S_{w,FC}$ alcanza la alerta del 60 % de NRCS;
  - con $f$ = 1,2, $D_s$ = 1,58 g/cm³ se acerca a 1,63, el valor que puede afectar a las raíces, y $S_{w,FC}$ = 0,71.
- **Hipótesis de U constante:** con NEH 652 se sobrestima TAW en 8 mm ($f$ = 1,2) y se subestima la pérdida de aire.

**Paso A4 — El efecto que domina: raíces e infiltración.** Si la capa compactada limitara la exploración radicular a 0,45 m (valor hipotético), TAW = 1000 × (0,2869 − 0,1434) × 0,45 = **64,6 mm**. Son 14 mm menos que la referencia, aunque la retención por metro sea mayor.

**Efecto sobre el intervalo de riego** (RAW = 0,421 × TAW; $ET_c$ = 4,465 mm/día):

- referencia: 33,1 mm → 7,4 días;
- compactado ($f$ = 1,2) con 0,60 m de raíces: 36,3 mm → 8,1 días;
- con raíces limitadas a 0,45 m: 27,2 mm → **6,1 días**.

A esto se suma la reducción de la infiltración del 55 al 82 % que calcula NGO21: la misma lámina, aplicada con la misma intensidad, puede escurrir en lugar de infiltrarse.

### Parte B — Corteza de pino en contenedor: altura y envejecimiento

**Planteamiento.** Un vivero usa la corteza X de ALT18, con los siguientes datos (Tabla 4):

- **parámetros de la curva:** $\theta_r$ = 0,175, $\theta_s$ = 0,799, $\alpha$ = 1,4476 1/cm, $n$ = 1,3703;
- **porómetro:** CC = 49,0 %, AS = 31,0 %, TP = 79,9 %.

El contenedor hipotético es cilíndrico, de 20 cm de alto y 10 L de sustrato.

**Paso B1 — CC según la altura** (Ec. 7.7):

| Altura (cm) | CC de la curva (%) | AS (%) | CC corregida = 49,0 + [CC(H) − CC(7,62)] |
|---|---|---|---|
| 7,62 (núcleo del porómetro) | 53,0 | 26,9 | 49,0 |
| 10 | 50,3 | 29,6 | 46,3 |
| 15 | 46,5 | 33,4 | 42,5 |
| 20 | 44,0 | 35,9 | **39,9** |
| 30 | 40,6 | 39,3 | 36,6 |

**Discrepancia entre métodos.** La curva evaporativa sobrestima la CC del porómetro en 4,0 puntos para la fuente X, 16,8 para Y y 7,9 para Z. Por eso se usa solo la **diferencia** entre alturas, aplicada sobre el valor del porómetro (criterio editorial).

**Paso B2 — Agua disponible del contenedor.** Con CC(20 cm) = 0,399 y $\theta$(100 hPa) = 0,2696 (ALT18, Tabla 4):

$$V_{disp} = (0{,}399 - 0{,}2696) \times 10 = \mathbf{1{,}29\ L}$$

Con un consumo hipotético de 0,45 L/día, el intervalo es de unos 2,9 días. Si se hubiera usado la CC del porómetro sin corregir (49,0 %), se habrían supuesto 2,20 L: un 70 % más de agua disponible de la que realmente hay.

**Paso B3 — Envejecimiento.** ALT18 da los valores medidos a escala de núcleo (Tabla 1): de la corteza fresca a la envejecida, CC pasa de 29,9 a 50,8 % y AS de 49,0 a 31,8 %.

- **Escala de núcleo:** para 10 L de sustrato, el agua retenida tras drenar pasa de 2,99 a 5,08 L, es decir, 2,09 L más.
- **Contenedor real:** la diferencia absoluta dependerá de su altura y debe medirse con el protocolo de F4.
- **Aireación:** la corteza fresca tiene un AS mayor que el máximo recomendado (49,0 > 30 %); la envejecida, 31,8 %, queda cerca del límite.

**Consecuencia para la programación.** Con un mismo volumen por riego, el sustrato envejecido retiene más agua y tiene menos aire. Si el volumen se calibró con sustrato fresco, el riego tiende a quedar excesivo a medida que la corteza envejece.

```python
"""Caso 7.5 (escenarios hipotéticos). Requiere el módulo de la sección 7.3.3."""
p_ref, ds0, zr, etc_, p_frac = (0.0604, 0.4553, 0.0306, 1.3089), 1.316, 0.60, 4.465, 0.421
print("Pa =", round(1 - p_ref[1] / (1 - ds0 / DP), 3))
for f in (1.0, 1.1, 1.2):
    pc = compactar_vg(*p_ref, ds0, ds0 * f)
    ind = indicadores(pc, ds0 * f, zr)
    u_fc, u_wp = 0.25047 / ds0, 0.11950 / ds0                      # U de referencia (g/g)
    taw_u = taw_u_constante(u_fc, u_wp, ds0 * f, zr)
    print(f"f={f}: Ds={ds0 * f:.3f} ts={pc[1]:.4f} tr={pc[0]:.4f} a={pc[2]:.4f} "
          f"FC={ind['FC']:.4f} WP={ind['WP']:.4f} TAW={ind['TAW']:.1f} RAW={p_frac * ind['TAW']:.1f} "
          f"dias={p_frac * ind['TAW'] / etc_:.1f} aire={ind['aire_FC']:.3f} Sw={ind['Sw_FC']:.2f} "
          f"| TAW(U cte)={taw_u:.1f} AWSCg={awsc_grav(pc, ds0 * f):.4f}")
pc = compactar_vg(*p_ref, ds0, ds0 * 1.2)
ind = indicadores(pc, ds0 * 1.2, 0.45)
print(f"Raíces a 0,45 m: TAW={ind['TAW']:.1f} mm; intervalo={p_frac * ind['TAW'] / etc_:.1f} días")
# Parte B: corteza X de ALT18
pX = (0.175, 0.799, 1.4476, 1.3703)
cc_ref = cc_contenedor(pX, 7.62)
for H in (7.62, 10, 15, 20, 30):
    cc = cc_contenedor(pX, H)
    print(f"H={H} cm: CC curva={100 * cc:.1f} % AS={100 * (pX[1] - cc):.1f} % CC corregida={49.0 + 100 * (cc - cc_ref):.1f} %")
cc20 = (49.0 + 100 * (cc_contenedor(pX, 20) - cc_ref)) / 100
v = (cc20 - 0.2696) * 10
print(f"V_disp={v:.2f} L; intervalo con 0,45 L/d={v / 0.45:.1f} d; sin corregir={(0.49 - 0.2696) * 10:.2f} L")
print("Envejecimiento (núcleo, 10 L):", 0.299 * 10, "->", 0.508 * 10, "L")
```

---

## 7.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** Un técnico mide la curva en una huella de rodada, obtiene un TAW por metro mayor que en la zona sin tráfico y concluye que la compactación "mejoró" el suelo. ¿Qué falta en su análisis?

*Criterio de verificación:*
- En base volumétrica, TAW puede subir porque hay más masa de suelo por volumen; en base gravimétrica baja (NGO21).
- Hay que revisar la aireación ($S_{w,FC}$ ≥ 0,60 según NRCS), la $D_s$ frente a la Tabla 1 de NRCS, la profundidad radicular efectiva y la infiltración (−55 a −82 %, NGO21).

**A2.** ¿Por qué NGO21 mantiene constante la humedad **gravimétrica** del punto de marchitez y no la volumétrica?

*Criterio de verificación:*
- El agua retenida a 1500 kPa o más está en poros muy pequeños y superficies, que dependen de la textura y apenas cambian con la compactación (datos de Antille *et al.*, 2016, y Connolly *et al.*, 2001, citados por NGO21).
- La volumétrica aumenta en proporción a $D_{sc}/D_s$ porque hay más masa por volumen.

**A3.** Compare cómo cambian $D_s$ y TP con la compactación de un suelo mineral y con el envejecimiento de la corteza de pino.

*Criterio de verificación:*
- **Suelo:** TP = $\phi$ = 1 − $D_s$/2,65 baja al subir $D_s$; con +20 %, de 0,503 a 0,404.
- **Corteza** (ALT18): $D_s$ sube de 0,15 a 0,17 g/cm³ y TP sube ligeramente, de 78,8 a 82,6 %. Lo que cambia es el reparto entre CC y AS, por el aumento de finos.

**A4.** ¿Por qué la CC de un sustrato no es una propiedad del material?

*Criterio de verificación:*
- Depende de la altura del contenedor: tras el drenaje, la succión a una altura $z$ es $z$ (Ec. 7.7), y NCSU lo indica en pp. 6–7.
- Un núcleo de 7,6 cm retiene más agua en proporción que una maceta de 30 cm del mismo sustrato.

### B. Problemas de cálculo

**B1.** Con la curva del capítulo 6 y un factor de compactación $f$ = 1,1, calcule $\theta_{sc}$, $\theta_{rc}$ y $\alpha_c$.

*Criterio de verificación:*
- $D_{sc}$ = 1,448 g/cm³;
- $\theta_{sc}$ = 0,4553 × (2,65 − 1,448)/(2,65 − 1,316) = 0,4104;
- $\theta_{rc}$ = 0,0664;
- $\theta_{wc}$ = 0,1195 × 1,1 = 0,1315;
- $\alpha_c$ = 0,0144 1/cm.

**B2.** Para el mismo caso, ¿supera $S_{w,FC}$ la alerta del 60 %? ¿Qué $D_s$ recomienda NRCS como ideal para francos?

*Criterio de verificación:*
- $\phi$ = 0,454; $\theta_{FC}$ = 0,2720; $S_{w,FC}$ = 0,599, es decir, en el umbral;
- NRCS indica $D_s$ ideal < 1,40 g/cm³, y 1,448 ya lo supera.

**B3.** Con el nomograma de NEH 652, un franco tiene 19,5 % y 11 % (en peso) a capacidad de campo y en el punto de marchitez. Calcule el agua disponible en mm/m con $D_s$ = 1,3 y con 1,7 g/cm³. ¿Qué porosidad de aire a capacidad de campo implica la segunda?

*Criterio de verificación:*
- 0,085 × 1,3 × 1000 = 110,5 mm/m; 0,085 × 1,7 × 1000 = 144,5 mm/m;
- con $D_s$ = 1,7: $\theta_{FC}$ = 0,195 × 1,7 = 0,332 y $\phi$ = 0,358, de modo que $\varepsilon_{a,FC}$ = 0,027 y $S_{w,FC}$ = 0,93;
- la hipótesis de U constante deja el suelo casi sin aire, lo que muestra su límite.

**B4.** Con la Ec. (7.7) y la corteza X, ¿cuánto cambia la CC al pasar de un núcleo de 7,62 cm a una maceta de 30 cm?

*Criterio de verificación:*
- CC(7,62) = 53,0 % y CC(30) = 40,6 %, es decir, −12,4 puntos;
- corregida sobre el porómetro: 49,0 → 36,6 %;
- AS sube en la misma cantidad.

**B5.** Un vivero llena macetas de 10 L con corteza fresca y, seis meses después, con corteza envejecida del mismo proveedor. Con las medias de la Tabla 1 de ALT18, estime a escala de núcleo el cambio de agua retenida tras drenar y del aire.

*Criterio de verificación:*
- agua: 2,99 → 5,08 L (+2,09 L);
- aire: 4,90 → 3,18 L;
- AS de la corteza fresca: 49,0 % > 30 %, por encima del máximo recomendado (Bilderback *et al.*, 2013, citado por ALT18);
- hay que repetir la medición del consumo (F4).

---

## 7.7 Resumen de estado

1. Con U constante, la NEH 652 (Fig. 9–1) predice que TAW crece con $D_s$ (127,5 mm/m para un franco con $D_s$ = 1,5 g/cm³), pero el propio manual advierte de efectos de la densidad entre −50 % y +30 %. El límite físico es $\theta_{FC} < \phi = 1 - D_s/2{,}65$.
2. Modelo de NGO21 (validado frente a su Tabla 4 y sus reducciones de 8 y 41 %): $\theta_s$ se escala con $(D_p - D_{sc})/(D_p - D_s)$; $\theta_r$ y $\theta_{WP}$ con $D_{sc}/D_s$; $n$ se mantiene y $\alpha_c$ se despeja (Ec. 7.5).
3. Franco con +10 y +20 % de $D_s$: TAW por metro sube un 7 y un 10 %, pero el agua gravimétrica baja un 8 y un 22 %, $S_{w,FC}$ pasa de 0,50 a 0,60 y 0,71, y si las raíces quedan limitadas a 0,45 m, TAW cae a 64,6 mm.
4. En sustratos, CC depende de la altura del contenedor (Ec. 7.7): para la corteza X, CC baja de 49,0 a 39,9 % entre 7,6 y 20 cm, y la maceta de 10 L dispone de 1,29 L hasta 100 hPa. El envejecimiento de la corteza sube CC 20,9 puntos y baja AS 17,2 (ALT18).
5. El capítulo 8 abre el Módulo 3: la gravimetría a 105 °C como referencia, frente a los sensores resistivos, capacitivos y TDR. Las $D_s$, curvas y propiedades de sustrato de este módulo son la base para calibrarlos.
