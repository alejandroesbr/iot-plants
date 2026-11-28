# Capítulo 13 — Uniformidad de aplicación en microrriego

**Módulo 4 — Hidráulica aplicada a contenedores, viveros y uniformidad de riego**

**Prerrequisitos:**

- **Capítulo 4:** lámina neta y bruta, eficiencia de aplicación y tiempo de riego.
- **Capítulo 11:** estadística descriptiva (media, desviación típica, coeficiente de variación) y propagación en cuadratura de componentes independientes.
- **Capítulo 12:** consumo por contenedor en mL/día, fracción de lixiviación objetivo (Tabla 1 de LF) y requerimiento $R = ET/(CF \cdot DU)$, donde la DU entró como dato.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **MK78** | Merriam, J. L. y Keller, J. (1978). *Farm Irrigation System Evaluation: A Guide for Management*. 3.ª ed. Utah State University. Financiado por USAID. Registro institucional: https://digitalcommons.usu.edu/cee_facpub/3779. | `fuentes/Merriam_Keller_1978_FarmIrrigationSystemEvaluation.pdf` (copia escaneada con OCR). Pp. 10–12, 39–40 y 129–143 (páginas impresas). |
| **NEH 652** | USDA-NRCS (1997). *National Engineering Handbook, Part 652: Irrigation Guide*, cap. 9, apartado 652.0904(g)(8), *Micro irrigation systems*. | `fuentes/USDA_NRCS_NEH652_IrrigationGuide.pdf`. Pp. 9–163 a 9–171 (PDF 404–412). |
| **AE094** | Smajstrla, A. G., Boman, B. J., Haman, D. Z., Pitts, D. J. y Zazueta, F. S. (1997). *Field Evaluation of Microirrigation Water Application Uniformity* (BUL265/AE094). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae094-1997 | `fuentes/UF_IFAS_AE094_MicroirrigationUniformity_1997.pdf`. Pp. 1–8. |
| **AE193** | Haman, D. Z. y Yeager, T. H. (2001). *Field Evaluation of Container Nursery Irrigation Systems: Measuring Uniformity of Water Application of Microirrigation Systems* (FS981/AE193). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae193-2001 | `fuentes/UF_IFAS_AE193_NurseryMicroirrigationUniformity_2001.pdf`. Pp. 1–2. |
| **F6** | Savva, A. P. y Frenken, K. (2002). *Irrigation Manual. Module 9: Localized irrigation systems*. FAO-SAFR, Harare. | `fuentes/FAO_IrrigationManual_Module9_Localized_2002.pdf`. Ecs. 2–4 y 13–20, Ejemplos 2, 8 y 9, Tablas 5 y 6 (PDF 18 y 26–29). |
| **F3** | Yeager, T. H. y Steed, S. *Nursery Irrigation System Checklist* (ENH1208). UF/IFAS. https://doi.org/10.32473/edis-ep469-2013 | `fuentes/UF_IFAS_Nursery_Irrigation.pdf`. Pp. 1–3. |
| **EP458** (UF/IFAS) | Million, J. y Yeager, T. (2012), como en el capítulo 12. | P. 4 (DU con vasos bajo aspersión). |

**Aclaración de nomenclatura.** En este libro, "EP458" designa la publicación EDIS de UF/IFAS (ENH1197/EP458) que se usó en el capítulo 12 para el factor de captura. **No** es la norma ASABE EP458, *Field Evaluation of Microirrigation Systems*, que coincide en el código. La norma ASABE no se obtuvo (ver abajo).

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **MK78:** el repositorio de USAID (`pdf.usaid.gov`) no respondió desde este equipo (error de resolución DNS). Se descargó con `curl -L` una copia escaneada del mismo documento, alojada en agedweb.org. Es una obra financiada por el Gobierno de EE. UU. y figura en el repositorio institucional de Utah State University. El OCR tiene errores; donde un número es dudoso se contrasta con NEH 652, que reproduce el mismo ejemplo.
- **Normas ASABE EP458 (evaluación de campo) y EP405 (diseño de microrriego):** son de pago y no se buscaron copias no autorizadas. Sus criterios se usan solo a través de AE094 (Tablas 1, 2 y 4) y de F6 (Tablas 5 y 6), que las citan como ASAE (1990, 1996).
- **Bralts y Kesner (1983)**, *Trans. ASAE* 26(5):1369–1374, origen del nomograma de AE094 y AE193: es de pago y no se obtuvo. La relación numérica del nomograma se reconstruye en la sección 13.2.3 como criterio editorial y se contrasta con los ejemplos publicados.
- **Camp *et al.* (1997)**, *Trans. ASAE* 40(4):1013–1020, que compara los métodos tradicional y de ASAE EP458 con emisores obstruidos: solo se leyó el resumen. Se menciona sin usar ningún valor.

**Método de verificación.** Los módulos Python de las secciones 13.3.4 y 13.5 hacen lo siguiente:

- recalculan el ejemplo de cítricos de MK78 y NEH 652 (EU, DCF, ERF, PELQ, AELQ y láminas) a partir de los 32 caudales publicados;
- reproducen los ejemplos de AE094 y AE193 (método de sextos, uniformidad hidráulica y variación por emisor);
- reproducen los Ejemplos 8 y 9 de F6 (exponente del emisor, EU de diseño y variación admisible de presión);
- contrastan la tabla UC–DU de MK78 con la distribución normal;
- resuelven el caso de estudio con datos hipotéticos explícitos.

---

## 13.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Ejecutar una prueba de aforo de emisores en campo con el diseño de 16 plantas de MK78 o con el muestreo aleatorio de 18 puntos de AE094, y registrar caudales, presiones y área mojada.
2. Calcular la uniformidad de emisión del cuarto inferior (EU), la uniformidad estadística ($U_s$) y el coeficiente de Christiansen (UC) (Ecs. 13.1 a 13.3), y relacionarlos entre sí bajo la hipótesis de distribución normal (Ec. 13.4).
3. Separar la parte de la desuniformidad debida a la presión de la debida a los emisores (Ecs. 13.7 y 13.8) y diagnosticar las causas con la lista de F3.
4. Calcular la EU de diseño y la variación de presión admisible en una subunidad (Ec. 13.10).
5. Dimensionar la sobreaplicación y el tiempo de riego necesarios para que el cuarto peor regado reciba el volumen objetivo (Ecs. 13.11 y 13.12), y cuantificar el ahorro de corregir la causa.

### Alcance

- **Incluye:**
  - goteo con emisores puntuales y cinta, microaspersión y estacas de goteo en contenedores;
  - evaluación de sistemas en operación y criterios de diseño de la uniformidad.
- **No incluye:**
  - el diseño hidráulico completo de laterales y terciarias (pérdidas por fricción, diámetros), que se trata en F6;
  - la uniformidad de aspersión con vasos, que se usó en el capítulo 12 (DU de EP458) y aquí solo se compara.
- **Relación con capítulos vecinos.**
  - El capítulo 12 tomó la DU como dato.
  - El capítulo 14 transformará consumos y uniformidades en umbrales de riego automáticos. Un umbral bien elegido no compensa un sistema desuniforme: el sensor ve una planta, no la zona.

---

## 13.2 Fundamento físico y estadístico

### 13.2.1 Tres índices para la misma distribución de caudales

En microrriego, casi todo el caudal llega a la planta, así que la pérdida dominante es la percolación bajo los emisores que más entregan. Por eso la preocupación central es la planta que recibe menos (MK78, p. 136; F6, PDF 28). Hay tres índices habituales.

**Uniformidad de emisión del cuarto inferior (MK78, p. 137; NEH 652, p. 9–169):**

$$
EU = 100\,\frac{\bar q_{25}}{\bar q} \tag{13.1}
$$

donde:

- $EU$ es la uniformidad de emisión de campo (%);
- $\bar q_{25}$ es la media del 25 % de caudales más bajos (L/h);
- $\bar q$ es la media de todos los caudales (L/h).

Cuando una planta tiene varios emisores, MK78 promedia primero los emisores de cada planta y aplica la Ec. 13.1 a las medias por planta. Así se mide lo que recibe cada planta y no cada gotero.

**Uniformidad estadística (AE094, Ec. 1, p. 1):**

$$
U_s = 100\,(1 - V_q), \qquad V_q = \frac{s_q}{\bar q} \tag{13.2}
$$

donde:

- $U_s$ es la uniformidad estadística (%);
- $V_q$ es el coeficiente de variación de los caudales de los emisores, con la desviación típica muestral $s_q$ calculada con $n - 1$.

AE094 (Tabla 1, p. 2) la clasifica, según ASAE (1996a), en:

- excelente, por encima del 90 %;
- buena, del 80 al 90 %;
- regular, del 70 al 80 %;
- pobre, del 60 al 70 %;
- inaceptable, por debajo del 60 %.

**Coeficiente de Christiansen (MK78, p. 39):**

$$
UC = 100\left(1 - \frac{\frac{1}{n}\sum |q_i - \bar q|}{\bar q}\right) \tag{13.3}
$$

donde el numerador es la desviación media absoluta. MK78 lo presenta para aspersión, pero la definición del glosario lo extiende al goteo (MK78, p. 233).

**Clasificación de la EU de campo** para sistemas con al menos una temporada de uso (MK78, p. 137; NEH 652, p. 9–169):

- más del 90 %, excelente;
- del 80 al 90 %, buena;
- del 70 al 80 %, regular;
- menos del 70 %, pobre.

### 13.2.2 Relación entre índices bajo distribución normal

Si los caudales siguen una distribución normal de media $\mu$ y desviación $\sigma$:

- la desviación media absoluta vale $\sigma\sqrt{2/\pi}$;
- la media del cuarto inferior vale $\mu - \sigma\,\varphi(z_{0,25})/0{,}25$, donde $\varphi$ es la densidad normal estándar y $z_{0,25}$ el cuantil del 25 %.

Con $V_q = \sigma/\mu$ se obtiene (derivación del autor; criterio editorial):

$$
UC \approx 100\,(1 - 0{,}798\,V_q), \qquad EU \approx 100\,(1 - 1{,}271\,V_q), \qquad \frac{100 - EU}{100 - UC} \approx 1{,}59 \tag{13.4}
$$

**Tres comprobaciones con las fuentes:**

1. **La tabla UC–DU de MK78 (p. 40)** sigue la Ec. 13.4 con diferencias de menos de 1,5 puntos en los diez pares (Tabla 13.1). Por ejemplo, UC = 88 % da DU = 81 % en MK78 y 80,9 % con la normal.
2. **El factor 1,27 de la EU de diseño de F6 (Ec. 18)** es exactamente la constante del cuarto inferior de la normal: $\varphi(z_{0,25})/0{,}25 = 1{,}2711$. La ecuación de Keller y Karmeli supone, por tanto, caudales de fabricación con distribución normal.
3. **El orden de los índices.** Para un mismo conjunto de datos, $EU < U_s < UC$. Una EU del 87 % y un UC del 92 % pueden describir el mismo sistema. Hay que comparar siempre índices del mismo tipo.

### 13.2.3 Estimación rápida por sextos y el nomograma de Bralts y Kesner

AE094 (pp. 3–4) y AE193 (p. 1) proponen un procedimiento sin calculadora:

1. Sumar el sexto más bajo ($\Sigma_L$) y el sexto más alto ($\Sigma_H$) de al menos 18 mediciones de caudal, volumen o tiempo de llenado.
2. Leer $U_s$ en un nomograma.

El nomograma se publica como figura sin ecuación. Con la normal, la media del sexto superior está a $1{,}499\,\sigma$ por encima de la media, y la del inferior a la misma distancia por debajo. Con $k = n/6$ valores en cada sexto:

$$
V_q \approx \frac{\Sigma_H - \Sigma_L}{1{,}5\,(\Sigma_H + \Sigma_L)} \tag{13.5}
$$

donde:

- $\Sigma_H$ y $\Sigma_L$ son las sumas de los $k$ valores más altos y más bajos;
- el factor 1,5 es la constante del sexto ($\varphi(z_{1/6})\cdot 6 = 1{,}499$).

Es una reconstrucción del autor (criterio editorial), no una ecuación publicada.

**Contraste con los ejemplos publicados:**

- AE094: $\Sigma_L$ = 190 s y $\Sigma_H$ = 264 s dan $U_s$ = 89,1 %; el nomograma da "about 88%" (p. 4) y el CV exacto de los caudales, 88,5 %.
- AE193: $\Sigma_L$ = 317 s y $\Sigma_H$ = 425 s dan 90,3 %; la publicación lo sitúa entre 80 y 90 %, justo en el límite.

**Tiempos frente a caudales.** Con un recipiente fijo, el caudal es $V/t$. El CV de los tiempos no es igual al de los caudales: 0,118 frente a 0,115 en AE094. La diferencia crece con la dispersión. Para valores de $U_s$ por encima del 80 % es despreciable frente al error de muestreo (sección 13.2.6).

### 13.2.4 Presión, exponente del emisor y uniformidad hidráulica

**Curva del emisor (F6, Ecs. 13 y 14):**

$$
q = K_d\,H^{x_e}, \qquad x_e = \frac{\log(q_1/q_2)}{\log(H_1/H_2)} \tag{13.6}
$$

donde:

- $q$ es el caudal (L/h);
- $H$ es la carga de presión (m o kPa);
- $K_d$ es el coeficiente del emisor, con unidades que dependen de las de $H$;
- $x_e$ es el exponente.

Valores típicos de $x_e$ (F6, PDF 26):

- 0 para emisores totalmente compensados;
- 0,5 para orificios de flujo turbulento;
- cerca de 0,4 para vórtice;
- de 0,5 a 0,7 para laberinto;
- de 0,7 a 0,8 para conducto largo.

**Uniformidad hidráulica (AE094, Ec. 3, p. 5):**

$$
U_{sh} = 100\,(1 - x_e\,V_h) \tag{13.7}
$$

donde $V_h$ es el coeficiente de variación de las presiones medidas en la zona. Linealizando la Ec. 13.6, una variación relativa de presión produce $x_e$ veces esa variación relativa de caudal.

**Emisores frente a presión.** El nomograma de la Fig. 2 de AE094 (p. 6) obtiene la variación debida a los emisores, $V_{pf}$, a partir de $U_{sh}$ y $U_s$. Sus dos ejemplos se reproducen con la suma en cuadratura de dos fuentes independientes (criterio editorial, coherente con el capítulo 11):

$$
V_{pf} = \sqrt{V_q^2 - (x_e\,V_h)^2} \tag{13.8}
$$

donde:

- $V_q = 1 - U_s/100$;
- $x_e V_h = 1 - U_{sh}/100$.

Con ($U_{sh}$, $U_s$) = (95, 93) se obtiene $V_{pf}$ = 4,9 %; AE094 da 5 %. Con (95, 88) se obtiene 10,9 %; AE094 da 11 %.

**Lectura diagnóstica (AE094, pp. 5–6):**

- Si $U_s$ es alta, no hace falta más.
- Si es baja y $U_{sh}$ es alta, la causa está en los emisores: obstrucción, desgaste o variación de fabricación.
- Si $U_{sh}$ es baja, la causa está en la red: diámetros, longitudes, pendientes o reguladores.

**Variación de fabricación.** F6 (Ec. 16) y AE094 (Tabla 2) definen el coeficiente de variación de fabricación ($C_v$ o $V_m$) con emisores nuevos a la misma presión. Para emisores puntuales, ASAE lo clasifica en:

- excelente, por debajo de 0,05;
- medio, de 0,05 a 0,07;
- marginal, de 0,07 a 0,11;
- pobre, de 0,11 a 0,15;
- inaceptable, por encima de 0,15.

En un sistema recién instalado, $V_{pf}$ debería aproximarse a $C_v$ (AE094, p. 6).

### 13.2.5 Correcciones entre colectores: DCF y ERF

**El problema.** MK78 (pp. 133 y 136) y NEH 652 (pp. 9–165 y 9–168) ensayan un solo colector, la tubería que reparte el agua a los laterales de una subunidad. Si su presión mínima de entrada a los laterales (MLIP) difiere de la media del sistema, el caudal medio ensayado no representa el sistema.

**Factor de corrección del caudal y factor de reducción de eficiencia:**

$$
DCF = \frac{2{,}5\,\bar P}{\bar P + 1{,}5\,P_t} \;\text{ o }\; \left(\frac{\bar P}{P_t}\right)^{x_e}, \qquad ERF = \frac{\bar P + 1{,}5\,P_{\min}}{2{,}5\,\bar P} \;\text{ o }\; \left(\frac{P_{\min}}{\bar P}\right)^{x_e} \tag{13.9}
$$

donde:

- $\bar P$ es la media de las MLIP de todos los colectores en operación;
- $P_t$ es la del colector ensayado;
- $P_{\min}$ es la mínima.

Las formas con exponente se usan cuando se conoce $x_e$. Las fuentes calculan en psi, pero ambos factores son cocientes adimensionales.

**Eficiencias.** El ERF multiplica la eficiencia potencial del cuarto inferior del colector ensayado para obtener la del sistema (MK78, pp. 138–139):

- $PELQ = 0{,}9\,EU$, con un 10 % de margen sobre el consumo en el cuarto peor regado;
- $PELQ_{\text{sistema}} = ERF \times PELQ$.

### 13.2.6 Tamaño de muestra e incertidumbre del índice

**Cuántos puntos medir.**

- **AE094 (p. 3):** pide al menos 18 puntos por zona, distribuidos entre la entrada, el centro, el final y las cotas altas y bajas. Los emisores concretos se eligen al azar, marcados antes de abrir el riego para no elegir "por el aspecto".
- **MK78 (p. 134):** usa 32 emisores en 16 plantas: cuatro laterales (en la entrada, a 1/3, a 2/3 y al final del colector) y cuatro posiciones en cada lateral.

**Límites de confianza al 90 % (AE094, Tabla 4, p. 8):**

- con 18 muestras, ±3,5 puntos si $U_s$ = 90 % y ±16,2 puntos si $U_s$ = 60 %;
- según AE094 (p. 7), se reducen a la mitad al cuadruplicar las muestras, lo que equivale a escalar con $1/\sqrt n$. La tabla lo cumple: 3,5 → 1,7 y 16,2 → 7,6 al pasar de 18 a 72 muestras.

`[VERIFICAR EN FUENTE: estadístico exacto con que ASAE (1996a) construye la Tabla 4; en este capítulo solo se usa la tabla con interpolación lineal en U_s y escalado 1/sqrt(n)]`.

**Consecuencia práctica:** cuanto más baja es la uniformidad, más puntos hacen falta para estimarla, justo cuando más importa estimarla bien.

### 13.2.7 Diseño: EU de diseño y variación de presión admisible

**EU de diseño (F6, Ec. 18; ASAE, 1990):**

$$
EU = 100\left(1 - \frac{1{,}27\,C_v}{\sqrt{N_p}}\right)\frac{q_m}{q_a} \tag{13.10}
$$

donde:

- $C_v$ es el coeficiente de variación de fabricación;
- $N_p$ es el número de emisores por planta;
- $q_m$ es el caudal mínimo en la subunidad (L/h);
- $q_a$ es el caudal medio de diseño (L/h).

El término $1/\sqrt{N_p}$ (F6, Ec. 17) refleja que varios emisores por planta compensan entre sí la variación de fabricación.

**Variación de presión admisible.** Despejando $q_m$ y aplicando la Ec. 13.6 se obtiene la carga mínima $H_m$. Según Keller y Bliesner (F6, Ec. 19), la variación admisible es $\Delta H_s = 2{,}5\,(H_a - H_m)$.

**Valores recomendados de EU de diseño (F6, Tabla 6):**

| Tipo de emisor | Espaciamiento | Pendiente | EU de diseño |
|---|---|---|---|
| Puntual, cultivo perenne | > 4 m | Uniforme, < 2 % | 90–95 % |
| Puntual, cultivo perenne o semipermanente | < 4 m | Uniforme, < 2 % | 85–90 % |
| Puntual, cultivo perenne o semipermanente | < 4 m | Ondulada, > 2 % | 80–90 % |
| Lineal (cinta), anuales o perennes | Todos | Uniforme, < 2 % | 80–90 % |

Sin datos del fabricante, F6 (PDF 28) toma como variación admisible el 10 % de la presión de operación.

**Efecto del desnivel (F3, p. 1).** Según F3, la presión cambia 1 psi por cada 2⅓ pies de desnivel, es decir, unos 9,7 kPa por metro. El valor físico es $\rho g$ ≈ 9,79 kPa/m.

### 13.2.8 Sobreaplicación y tiempo de riego

**Eficiencia y lámina bruta (F6, Ecs. 2–4, PDF 18):** la eficiencia de aplicación del riego localizado es $E_a = K_s \times EU$, donde $K_s$ es la fracción del agua aplicada que queda almacenada en la zona de raíces, de 0,87 en suelos gruesos a 1,00 en francos y arcillosos. La lámina bruta es

$$
IR_g = \frac{ET_c\,K_r}{E_a} - R + LR \tag{13.11}
$$

donde:

- $K_r$ es el factor de reducción por cobertura;
- $R$ es la lluvia aprovechable;
- $LR$ es el requerimiento de lixiviación.

**Tiempo de riego para que el cuarto inferior reciba el volumen objetivo.** En contenedores, el requerimiento se expresa por planta (capítulo 12):

$$
t = \frac{60\,V}{N_p\,\bar q\,(EU/100)} \tag{13.12}
$$

donde:

- $t$ es el tiempo de riego (min);
- $V$ es el volumen objetivo por planta (L), igual al consumo dividido por $1 - LF$ si se quiere lixiviar en el cuarto peor regado;
- $\bar q$ es el caudal medio por emisor (L/h).

La sobreaplicación media es $100/EU - 1$: con EU = 80 %, un 25 % más de agua que el objetivo en el emisor medio. MK78 (p. 138) añade un 10 % de margen ($PELQ = 0{,}9\,EU$) cuando el consumo se estima con datos meteorológicos.

**Lámina sobre el área mojada y sobre el área total (MK78, pp. 136–137):**

$$
D_{aw} = \frac{1{,}605\,N_p\,\bar q\,t_h}{A_w}, \qquad D_a = \frac{1{,}605\,N_p\,\bar q\,t_h}{A_t} \tag{13.13}
$$

donde:

- $D_{aw}$ y $D_a$ son las láminas sobre el área mojada y sobre el área total (pulgadas);
- $N_p$ es el número de emisores por planta;
- $\bar q$ es el caudal medio (gph);
- $t_h$ son las horas de riego;
- $A_w$ y $A_t$ son las áreas mojada y total por planta (ft²);
- 1,605 ≈ 231/144 convierte galones por pie cuadrado en pulgadas.

En el SI, la lámina en mm es igual al volumen en L dividido por el área en m².

---

## 13.3 Implementación práctica

### 13.3.1 Protocolo A — Evaluación detallada (MK78, pp. 130–136; NEH 652, pp. 9–164 y 9–165)

**Equipo:**

- manómetro de 0 a 350 kPa con adaptadores en T para los extremos de los laterales;
- cronómetro;
- probeta de 250 mL;
- embudo de 8 a 15 cm;
- canaleta de 1 m para cinta o tubería porosa;
- barrena o sonda;
- curvas caudal–presión del fabricante.

**Procedimiento:**

1. Registrar el suelo o sustrato, el cultivo, la duración y frecuencia del riego y el agotamiento admisible (MAD).
2. Medir la presión a la entrada y salida del filtro e inspeccionar las mallas.
3. Elegir cuatro laterales en un colector en operación: en la entrada, a 1/3, a 2/3 y al final. Dibujar la topografía.
4. En cada lateral, elegir cuatro plantas en las mismas posiciones relativas. En cada planta, recoger dos emisores adyacentes (A y B) durante minutos completos, hasta reunir entre 100 y 250 mL (MK78, p. 134), y convertir a mL/min.
   - En cinta o tubería porosa, recoger un tramo de 1 m con la canaleta.
   - En cultivos con un emisor por planta, una sola lectura por posición.
   - **No elevar** el emisor más de unos centímetros, porque eso reduce su presión (NEH 652, p. 9–43).
5. Medir la presión a la entrada y al final de cada lateral ensayado (8 lecturas).
6. Estimar el área mojada a 15–30 cm de profundidad en una planta de cada lateral. Calcular el porcentaje mojado como área mojada entre área por planta.
7. Medir la MLIP de cada colector en operación y calcular el DCF y el ERF (Ec. 13.9).
8. Calcular las medias por planta, la EU (Ec. 13.1), la PELQ, la lámina aplicada y el porcentaje mojado.

### 13.3.2 Protocolo B — Muestreo aleatorio de 18 puntos (AE094; AE193)

1. Antes de abrir el riego, marcar al azar al menos 18 emisores, distribuidos entre la entrada, el centro, el final y las cotas altas y bajas (AE094, p. 3). Usar un múltiplo de 6 si se va a aplicar el método de sextos.
2. Medir el volumen en un tiempo fijo, de 1 o 2 minutos, o el tiempo de llenado de un recipiente fijo (AE193, p. 1). Si hay emisores totalmente obstruidos, medir **volumen**: el recipiente nunca se llenaría.
3. Calcular $U_s$ con la Ec. 13.2, o estimarla con la Ec. 13.5. Calcular también la EU y el UC con los mismos datos.
4. Si $U_s$ < 90 %, medir la presión en los mismos puntos, calcular $U_{sh}$ (Ec. 13.7) y $V_{pf}$ (Ec. 13.8) y aplicar el diagnóstico de la sección 13.2.4.
5. Repetir al menos una vez al año, y con más frecuencia si hay obstrucciones (AE094, p. 1).

### 13.3.3 Diagnóstico de causas (F3; AE193; MK78)

| Indicador | Causa probable | Comprobación (F3 y otras) | Corrección |
|---|---|---|---|
| $U_{sh}$ baja | Diámetros pequeños, laterales largos, desniveles, regulador mal ajustado | Presión a la entrada y al final; 9,7 kPa por metro de desnivel (F3, p. 1) | Reguladores, emisores compensados, redistribuir laterales |
| $U_{sh}$ alta y $V_{pf}$ alta | Obstrucción, desgaste u orificios distintos | Algas y depósitos en emisores; calibre del orificio con broca (F3, p. 2) | Limpieza, tratamiento químico, sustitución por emisores del mismo modelo (F3, p. 1) |
| Caudal medio menor que el nominal | Cierre progresivo u obstrucción | MK78 (p. 141): 2,62 gph a 45 psi frente a 3,0 gph nominales a 30 psi | Limpieza o sustitución; revisar la filtración |
| DCF o ERF lejos de 1 | MLIP distintas entre colectores | Presión en cada válvula de colector | Ajustar las válvulas a la misma MLIP (MK78, p. 142: +5 % de PELQ) |
| Arranque y vaciado desiguales | Llenado de tuberías y drenaje por cotas bajas | Observar el arranque y la parada (F3, pp. 2–3) | Válvulas de drenaje y emisores antidrenaje |
| Lixiviados distintos entre contenedores | No prueba desuniformidad: el consumo y el dosel varían | F3 (p. 3) | Medir caudal y no inferirlo del lixiviado |
| Componentes que faltan o boquillas mezcladas | Cambio de presión y de caudal en la zona | Inspección previa (F3, p. 1) | Mismo modelo y presión en toda la zona |

### 13.3.4 Módulo Python

```python
"""cap13_uniformidad.py - Uniformidad de aplicacion en microrriego (capitulo 13):
EU del cuarto inferior, uniformidad estadistica, CU de Christiansen, uniformidad
hidraulica, variacion por emisor, EU de diseno y sobreaplicacion."""
import math
import numpy as np

ML_MIN_POR_GPH = 3785.41 / 60.0      # 1 gal/h = 63,09 mL/min (F48 y F13 usan 63)


# --- Indices de uniformidad ----------------------------------------------------
def media_cuarto_inferior(v):
    """Media del 25 % de valores mas bajos (n/4 redondeado, minimo 1)."""
    v = np.sort(np.asarray(v, float))
    n = max(1, int(round(len(v) / 4)))
    return v[:n].mean()


def eu_campo(q):
    """Ec. 13.1 (F48, p. 137; F13, p. 9-169): EU = 100 q_25 / q_media."""
    return 100.0 * media_cuarto_inferior(q) / np.mean(q)


def cv(q):
    """Coeficiente de variacion muestral (DE con n - 1 / media)."""
    q = np.asarray(q, float)
    return q.std(ddof=1) / q.mean()


def us_estadistica(q):
    """Ec. 13.2 (F49, Ec. 1): U_s = 100 (1 - V_q)."""
    return 100.0 * (1.0 - cv(q))


def cu_christiansen(q):
    """Ec. 13.3 (F48, p. 39): UC = 100 (1 - desviacion media absoluta / media)."""
    q = np.asarray(q, float)
    return 100.0 * (1.0 - np.mean(np.abs(q - q.mean())) / q.mean())


def cv_sextos(v):
    """Ec. 13.5 (criterio editorial): V a partir de las sumas del sexto mas alto
    (H) y mas bajo (L), suponiendo distribucion normal: V = (H - L) / (1,5 (H + L)).
    Reproduce numericamente el nomograma de F49 y F50."""
    v = np.sort(np.asarray(v, float))
    k = len(v) // 6
    L, H = v[:k].sum(), v[-k:].sum()
    return (H - L) / (1.5 * (H + L)), L, H


def us_hidraulica(Vh, x):
    """Ec. 13.7 (F49, Ec. 3): U_sh = 100 (1 - x V_h)."""
    return 100.0 * (1.0 - x * Vh)


def v_emisor(Us, Ush):
    """Ec. 13.8 (criterio editorial): V_pf = sqrt(V_q^2 - (x V_h)^2), que
    reproduce los dos ejemplos del nomograma de la Fig. 2 de F49."""
    Vq, xVh = 1 - Us / 100.0, 1 - Ush / 100.0
    return math.sqrt(max(Vq ** 2 - xVh ** 2, 0.0))


# --- Correcciones por presion (F48, pp. 133 y 138-139; F13, pp. 9-168 a 9-171) --
def dcf(p_media, p_ensayo, x=None):
    """Ec. 13.9: factor de correccion de caudal del colector ensayado."""
    if x is None:
        return 2.5 * p_media / (p_media + 1.5 * p_ensayo)
    return (p_media / p_ensayo) ** x


def erf_red(p_media, p_min, x=None):
    """Ec. 13.9: factor de reduccion de eficiencia por presiones de entrada desiguales."""
    if x is None:
        return (p_media + 1.5 * p_min) / (2.5 * p_media)
    return (p_min / p_media) ** x


# --- Diseno (F6, Ecs. 13-20) ---------------------------------------------------------
def exponente(q1, H1, q2, H2):
    """Ec. 13.6 (F6, Ec. 14): x = log(q1/q2) / log(H1/H2)."""
    return math.log(q1 / q2) / math.log(H1 / H2)


def cv_fabricacion(q):
    """F6, Ec. 16: C_v = sqrt[(sum q^2 - n qa^2)/(n - 1)] / qa (igual a cv())."""
    q = np.asarray(q, float)
    n, qa = len(q), q.mean()
    return math.sqrt((np.sum(q ** 2) - n * qa ** 2) / (n - 1)) / qa


def eu_diseno(Cv, Np, qm, qa):
    """Ec. 13.10 (F6, Ec. 18): EU = 100 (1 - 1,27 Cv / sqrt(Np)) qm / qa."""
    return 100.0 * (1.0 - 1.27 * Cv / math.sqrt(Np)) * qm / qa


def q_minimo(EU, Cv, Np, qa):
    """F6, Ec. 18 despejada: caudal minimo admisible."""
    return EU * qa / (100.0 * (1.0 - 1.27 * Cv / math.sqrt(Np)))


def h_para_q(H, q_ref, q, x):
    """F6, Ecs. 15 y 20: carga que da el caudal q (emisor con q = Kd H^x)."""
    return H * (q / q_ref) ** (1.0 / x)


# --- Normal: constantes que enlazan los indices --------------------------------------
def phi(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


def z_cuantil(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def constantes_normales():
    """Ec. 13.4. Desviacion media absoluta = c_CU * sigma; media del cuarto (sexto) inferior =
    mu - c * sigma."""
    c_cu = math.sqrt(2 / math.pi)
    c_25 = phi(z_cuantil(0.25)) / 0.25
    c_16 = phi(z_cuantil(1 / 6)) / (1 / 6)
    return c_cu, c_25, c_16


# --- Sobreaplicacion y tiempo de riego -------------------------------------------
def tiempo_riego_min(V_mL, n_emisores, q_media_Lh, EU, margen=1.0):
    """Ec. 13.12: minutos para que el cuarto inferior reciba V (mL por planta)."""
    return 60.0 * margen * V_mL / 1000.0 / (n_emisores * q_media_Lh * EU / 100.0)


if __name__ == "__main__":
    print("1) F48/F13: formulario VIII-1 (citricos, 16 plantas x 2 emisores)")
    gph = np.array([[2.10, 2.54, 2.54, 2.66, 2.97, 2.78, 2.70, 1.99],    # lateral en la entrada del colector
                    [2.54, 2.99, 3.10, 2.50, 2.31, 2.46, 3.02, 2.15],    # lateral a 1/3
                    [3.04, 2.23, 2.78, 2.70, 1.99, 2.46, 3.34, 2.62],    # lateral a 2/3
                    [3.10, 3.26, 2.69, 2.86, 2.29, 2.78, 2.39, 2.07]])   # lateral al final
    ml = np.array([[132, 160, 160, 168, 187, 175, 170, 125],
                   [160, 188, 295, 158, 146, 155, 190, 135],
                   [192, 140, 175, 170, 125, 155, 210, 166],
                   [195, 205, 169, 180, 144, 175, 151, 130]], float)
    planta = gph.reshape(4, 4, 2).mean(axis=2).ravel()
    q25 = np.sort(planta)[:4]
    print(f"   suma de medias = {planta.sum():.2f} gph -> {planta.mean():.3f}; "
          f"cuarto inferior {q25.sum():.2f} -> {q25.mean():.3f} gph")
    d = np.abs(ml / 63 - gph)
    for i, j in zip(*np.where(d > 0.03)):
        print(f"   discrepancia: {ml[i, j]:.0f} mL/min / 63 = {ml[i, j] / 63:.2f} gph frente a {gph[i, j]}")
    mlip = {"F48": [45, 49, 47, 43, 42, 50, 48, 45], "F13": [45, 49, 47, 43, 42, 50, 48, 48]}
    for k, v in mlip.items():
        print(f"   MLIP {k}: media {np.mean(v):.3f} psi (ambas fuentes declaran 46,1)")
    print(f"   DCF = {dcf(46.1, 45):.4f} (aprox.) y {dcf(46.1, 45, 0.5):.4f} (x = 0,5)")
    s, b = 1.012 * 2.62, 1.012 * 2.27
    eu = 100 * b / s
    print(f"   ajustados: {s:.3f} y {b:.3f} gph; EU = {eu:.1f} %; EU directa = {eu_campo(planta):.1f} %")
    E = erf_red(46.1, 42)
    print(f"   ERF = {E:.4f} (aprox.) y {erf_red(46.1, 42, 0.5):.4f} (x = 0,5)")
    print(f"   PELQ = {0.9 * 87:.1f} %; PELQ sistema = {0.95 * 78:.1f} %; AELQ = {0.95 * 87:.2f} %")
    print(f"   D_aw (140 ft2) = {1.605 * 4 * 2.65 * 6 / 140:.3f} pulg; D_a (22 x 22) = "
          f"{1.605 * 4 * 2.65 * 6 / 484:.3f} pulg; D_n = {0.21 * 0.83:.3f} pulg")
    print(f"   1.605 = 231 pulg3/gal / 144 pulg2/ft2 = {231 / 144:.4f}; "
          f"63 mL/min por gph (exacto {ML_MIN_POR_GPH:.2f})")
    print("2) F49 Tabla 3: 18 tiempos de llenado y 18 presiones")
    t = np.array([65, 62, 80, 74, 90, 68, 64, 76, 72, 64, 67, 81, 86, 77, 88, 72, 78, 66], float)
    p = np.array([26, 27, 22, 25, 21, 26, 26, 24, 25, 28, 25, 24, 23, 24, 21, 25, 24, 27], float)
    v6, L, H = cv_sextos(t)
    print(f"   sextos: L = {L:.0f} s, H = {H:.0f} s; V estimado = {v6:.4f} -> U_s = {100 * (1 - v6):.1f} %")
    print(f"   CV exacto de tiempos = {cv(t):.4f} (U_s = {us_estadistica(t):.1f} %); "
          f"de caudales 1/t = {cv(1 / t):.4f} (U_s = {us_estadistica(1 / t):.1f} %); nomograma: 88 %")
    vp, Lp, Hp = cv_sextos(p)
    print(f"   presiones: L = {Lp:.0f}, H = {Hp:.0f} psi; V_h estimado = {vp:.4f}; exacto = {cv(p):.4f}; "
          f"nomograma 0,1 -> U_sh = {us_hidraulica(0.1, 0.5):.1f} %; con exacto {us_hidraulica(cv(p), 0.5):.1f} %")
    print(f"   V_pf: (95, 93) -> {100 * v_emisor(93, 95):.1f} % (F49: 5 %); "
          f"(95, 88) -> {100 * v_emisor(88, 95):.1f} % (F49: 11 %)")
    print(f"   limites (F49 Tabla 4) con 1/sqrt(n): 3,5 % x sqrt(18/72) = {3.5 * math.sqrt(18 / 72):.2f} % "
          f"(tabla 1,7); 16,2 % x sqrt(18/144) = {16.2 * math.sqrt(18 / 144):.2f} % (tabla 5,4)")
    print("3) F50 Tabla 1: 18 tiempos de llenado en vivero")
    t2 = np.array([110, 125, 130, 105, 115, 145, 102, 118, 150, 120, 128, 125, 114, 119, 112, 110, 120, 111], float)
    v6b, L2, H2 = cv_sextos(t2)
    print(f"   L = {L2:.0f} s, H = {H2:.0f} s; U_s (sextos) = {100 * (1 - v6b):.1f} %; "
          f"U_s (caudales) = {us_estadistica(1 / t2):.1f} %; EU = {eu_campo(1 / t2):.1f} %; "
          f"UC = {cu_christiansen(1 / t2):.1f} %")
    print("4) F6 Ejemplos 8 y 9: exponente y variacion admisible de presion")
    x = exponente(3, 5, 4, 10)
    print(f"   x = {x:.3f}; Kd = {4 / 10 ** 0.42:.3f}; qa(12 m) = {4 * 1.2 ** 0.42:.3f} L/h")
    for EUo in (90, 95):
        qm = q_minimo(EUo, 0.07, 6, 4.32)
        Hm = h_para_q(12, 4.32, qm, 0.42)
        print(f"   EU {EUo}: qm = {qm:.3f} L/h; Hm = {Hm:.2f} m; dHs = {2.5 * (12 - Hm):.2f} m "
              f"(con valores redondeados {2.5 * (12 - round(Hm, 1)):.1f} m)")
    print("5) F48 (p. 39): UC del ejemplo de aspersion y tabla UC-DU")
    print(f"   UC = {100 * (1 - 0.51 / 15 / 0.26):.1f} %")
    c_cu, c_25, c_16 = constantes_normales()
    print(f"   normal: c_UC = {c_cu:.4f}; c_25 = {c_25:.4f}; c_16 = {c_16:.4f}; "
          f"(1 - DU) / (1 - UC) = {c_25 / c_cu:.3f}")
    for uc, du in ((98, 97), (96, 94), (92, 87), (88, 81), (84, 76), (80, 69), (76, 62), (72, 55), (68, 49), (64, 43)):
        print(f"   UC {uc}: DU tabla {du}; normal {100 - c_25 / c_cu * (100 - uc):.1f}")
    print("6) F6 Ejemplo 2: Ea = Ks EU y lamina bruta")
    print(f"   Ea = {0.95 * 0.90:.3f}; IRg = {7.1 * 0.85 / 0.86:.2f} mm/dia con Ea = 0,86 "
          f"y {7.1 * 0.85 / 0.855:.2f} con 0,855")
    print("7) F3: presion por desnivel")
    print(f"   1 psi / 2,333 ft = {1 / 2.3333:.3f} psi/ft = {6.894757 / (2.3333 * 0.3048):.2f} kPa/m "
          f"(rho g = {9.80665 * 0.998:.2f} kPa/m)")
```

**Salida:**

```text
1) F48/F13: formulario VIII-1 (citricos, 16 plantas x 2 emisores)
   suma de medias = 41.97 gph -> 2.623; cuarto inferior 9.12 -> 2.280 gph
   discrepancia: 295 mL/min / 63 = 4.68 gph frente a 3.1
   MLIP F48: media 46.125 psi (ambas fuentes declaran 46,1)
   MLIP F13: media 46.500 psi (ambas fuentes declaran 46,1)
   DCF = 1.0145 (aprox.) y 1.0121 (x = 0,5)
   ajustados: 2.651 y 2.297 gph; EU = 86.6 %; EU directa = 86.9 %
   ERF = 0.9466 (aprox.) y 0.9545 (x = 0,5)
   PELQ = 78.3 %; PELQ sistema = 74.1 %; AELQ = 82.65 %
   D_aw (140 ft2) = 0.729 pulg; D_a (22 x 22) = 0.211 pulg; D_n = 0.174 pulg
   1.605 = 231 pulg3/gal / 144 pulg2/ft2 = 1.6042; 63 mL/min por gph (exacto 63.09)
2) F49 Tabla 3: 18 tiempos de llenado y 18 presiones
   sextos: L = 190 s, H = 264 s; V estimado = 0.1087 -> U_s = 89.1 %
   CV exacto de tiempos = 0.1180 (U_s = 88.2 %); de caudales 1/t = 0.1149 (U_s = 88.5 %); nomograma: 88 %
   presiones: L = 64, H = 82 psi; V_h estimado = 0.0822; exacto = 0.0802; nomograma 0,1 -> U_sh = 95.0 %; con exacto 96.0 %
   V_pf: (95, 93) -> 4.9 % (F49: 5 %); (95, 88) -> 10.9 % (F49: 11 %)
   limites (F49 Tabla 4) con 1/sqrt(n): 3,5 % x sqrt(18/72) = 1.75 % (tabla 1,7); 16,2 % x sqrt(18/144) = 5.73 % (tabla 5,4)
3) F50 Tabla 1: 18 tiempos de llenado en vivero
   L = 317 s, H = 425 s; U_s (sextos) = 90.3 %; U_s (caudales) = 90.2 %; EU = 86.3 %; UC = 92.6 %
4) F6 Ejemplos 8 y 9: exponente y variacion admisible de presion
   x = 0.415; Kd = 1.521; qa(12 m) = 4.318 L/h
   EU 90: qm = 4.034 L/h; Hm = 10.20 m; dHs = 4.51 m (con valores redondeados 4.5 m)
   EU 95: qm = 4.259 L/h; Hm = 11.60 m; dHs = 1.01 m (con valores redondeados 1.0 m)
5) F48 (p. 39): UC del ejemplo de aspersion y tabla UC-DU
   UC = 86.9 %
   normal: c_UC = 0.7979; c_25 = 1.2711; c_16 = 1.4991; (1 - DU) / (1 - UC) = 1.593
   UC 98: DU tabla 97; normal 96.8
   UC 96: DU tabla 94; normal 93.6
   UC 92: DU tabla 87; normal 87.3
   UC 88: DU tabla 81; normal 80.9
   UC 84: DU tabla 76; normal 74.5
   UC 80: DU tabla 69; normal 68.1
   UC 76: DU tabla 62; normal 61.8
   UC 72: DU tabla 55; normal 55.4
   UC 68: DU tabla 49; normal 49.0
   UC 64: DU tabla 43; normal 42.6
6) F6 Ejemplo 2: Ea = Ks EU y lamina bruta
   Ea = 0.855; IRg = 7.02 mm/dia con Ea = 0,86 y 7.06 con 0,855
7) F3: presion por desnivel
   1 psi / 2,333 ft = 0.429 psi/ft = 9.69 kPa/m (rho g = 9.79 kPa/m)
```

**Tabla 13.1 — Validación del módulo contra las fuentes.**

| Comprobación | Valor publicado | Calculado | Resultado |
|---|---|---|---|
| MK78/NEH 652: media de las 16 plantas | 41,94 gph → 2,62 | 41,97 → 2,623 | Coincide; la diferencia viene del redondeo de las medias impresas |
| MK78/NEH 652: cuarto inferior | 9,07 gph → 2,27 | 9,12 → 2,280 | Discrepancia: una media impresa está mal (errata 1) |
| MK78/NEH 652: EU | 87 % | 86,6 % con las cifras publicadas; 86,9 % con los caudales | Coincide |
| DCF | 1,015 y 1,012 | 1,0145 y 1,0121 | Coincide (errata 6) |
| ERF | 0,95 (ambos métodos) | 0,9466 y 0,9545 | Coincide; NEH 652 imprime 0,14 (errata 4) |
| PELQ; PELQ del sistema; AELQ | 78; 74; 83 % | 78,3; 74,1; 82,65 % | Coincide |
| $D_{aw}$; $D_a$; $D_n$ | 0,73; 0,21; 0,17 pulg | 0,729; 0,211; 0,174 | Coincide (errata 5 en NEH 652) |
| Media de MLIP | 46,1 psi | MK78: 46,125; NEH 652: 46,5 | Errata 3 en NEH 652 |
| Conversión de unidades | 63 mL/min por gph; 1,605 | 63,09; 1,6042 | Coincide |
| AE094: $U_s$ por sextos | ≈ 88 % (nomograma) | Ec. 13.5: 89,1 %; CV exacto de caudales: 88,5 % | Coherente |
| AE094: $U_{sh}$ | $V_h$ = 0,1 → 95 % | $V_h$ exacto = 0,080 → 96,0 %; por sextos 0,082 | La lectura del nomograma es conservadora |
| AE094: $V_{pf}$ | 5 % y 11 % | 4,9 % y 10,9 % | Coincide (Ec. 13.8) |
| AE094, Tabla 4: escalado | 1,7 y 5,4 puntos (n = 72 y 144) | 1,75 y 5,73 | Coherente con $1/\sqrt n$ |
| AE193 | Entre 80 y 90 % | Sextos 90,3 %; $U_s$ 90,2 %; EU 86,3 %; UC 92,6 % | En el límite de clase |
| F6, Ejemplo 8 | x = 0,42; $K_d$ = 1,52 | 0,415; 1,521 | Coincide |
| F6, Ejemplo 9 | 4,32; 4,03 L/h; 10,2 m; 4,5 m (EU 90); 1,0 m (EU 95) | 4,318; 4,034; 10,20; 4,51; 1,01 | Coincide |
| MK78: UC de aspersión | 87 % | 86,9 % | Coincide |
| MK78: tabla UC–DU | 10 pares | Normal: diferencia ≤ 1,5 puntos | Coherente (Ec. 13.4) |
| F6, Ejemplo 2 | $E_a$ = 0,86; 7,02 mm/día | 0,855; 7,02 con 0,86 y 7,06 con 0,855 | Errata 7 (redondeo) |

### 13.3.5 Erratas y discrepancias detectadas en las fuentes

1. **MK78 y NEH 652, media de una planta.** La planta del lateral final en la posición final tiene caudales de 2,39 y 2,07 gph, cuya media es **2,23**, pero ambas fuentes imprimen 2,18. Con el valor correcto, el cuarto inferior suma 9,12 gph (2,28), el valor ajustado es 2,31 y la EU sigue siendo del 87 %. El error no cambia la conclusión, pero muestra por qué conviene recalcular.
2. **MK78 y NEH 652, volumen de un emisor.** Para el lateral a 1/3, posición a 1/3, emisor A, se lee "295 mL" con "3,10 gph", pero 295/63 = 4,68 gph. El caudal en gph coincide con 195 mL, que es el valor probable. En el lateral a 2/3, posición final, MK78 (OCR) muestra "266" donde NEH 652 da 166 mL; este último coincide con 2,62 gph.
3. **NEH 652, MLIP del colector G.** NEH 652 da 48 psi y MK78 45 psi. Con 48, la media sería 46,5 psi y no los 46,1 que ambas fuentes usan, así que el valor correcto es el de MK78.
4. **NEH 652, ERF con exponente (p. 9–171).** Imprime "ERF = 0.14". El valor correcto es $(42/46{,}1)^{0{,}5}$ = 0,95, como afirma el propio texto ("essentially equal results").
5. **NEH 652, $D_{aw}$ (p. 9–169).** Define $D_{aw}$ como lámina sobre el área mojada, pero la calcula con el área total de 22 × 22 ft² y obtiene 0,21 pulgadas. MK78 (p. 136) calcula $D_{aw}$ con 140 ft² mojados (0,73 pulgadas) y llama $D_a$ al valor de 0,21.
6. **DCF.** El formulario da 1,015 (aproximado) y 1,012 (con exponente). NEH 652 aplica 1,012; en MK78 el OCR muestra 1,013. La diferencia no afecta a la EU.
7. **F6, Ejemplo 2.** $E_a$ = 0,95 × 0,90 = 0,855 se redondea a 0,86, y la lámina bruta pasa de 7,06 a 7,02 mm/día (0,6 %).
8. **AE094, nombres de clase.** La Tabla 1 llama "Good" al intervalo 80–90 %, pero el texto (p. 4) califica el 88 % de "Very Good", igual que AE193. Este capítulo usa las clases de la Tabla 1.

---

## 13.4 Decisiones técnicas, modos de fallo y mitigación

| Situación o modo de fallo | Síntoma | Evidencia | Mitigación |
|---|---|---|---|
| Comparar EU con UC como si fueran equivalentes | Un sistema "mejora" al cambiar de índice | Ec. 13.4: $100 - EU$ ≈ 1,59 ($100 - UC$) | Informar el índice y su definición; comparar del mismo tipo |
| Promediar emisores por planta | Una EU alta oculta emisores obstruidos | Caso 13.5: EU 90,1 % con dos emisores al 58–67 % de la media | Revisar también los caudales individuales y $V_{pf}$ |
| Muestra pequeña con uniformidad baja | Clasificación incierta | AE094, Tabla 4: ±16,2 puntos con 18 muestras y $U_s$ = 60 % | Ampliar a 36–72 puntos |
| Elegir emisores "a la vista" | Sesgo hacia los que funcionan | AE094 (p. 3) | Marcar al azar antes del riego |
| Medir tiempos con emisores obstruidos | El recipiente nunca se llena | AE094 (p. 3) | Medir volumen en tiempo fijo |
| Elevar el emisor para recoger el agua | Caudal subestimado | NEH 652 (p. 9–43) | Recoger a la altura de trabajo |
| Ensayar un colector no representativo | EU extrapolada al sistema | MK78: DCF y ERF | Medir la MLIP de todos los colectores |
| Tiempo calculado con el caudal medio | Riego insuficiente en el cuarto inferior | Ec. 13.12 | Dividir por EU/100 |
| Sumar márgenes sin criterio | Exceso de agua y lixiviación | Capítulo 12, sección 12.2.7 | Verificar la LF por peso en plantas del cuarto inferior |
| Sistema nuevo con $V_{pf}$ alta | Emisores defectuosos o mezclados | AE094 (p. 6): $V_{pf}$ ≈ $C_v$ al estrenar | Exigir la $C_v$ del fabricante (F6, Tabla 5) |
| Fertirrigación con baja uniformidad | Nutrientes tan desuniformes como el agua | AE094 (p. 1); AE193 (p. 2) | Exigir $U_s$ ≥ 80 % antes de inyectar |

---

## 13.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** Una zona de vivero tiene 2400 contenedores, cada uno con dos estacas de goteo no compensadas ($x_e$ = 0,5) de 2 L/h nominales a 150 kPa. Cada contenedor consume 950 mL/día (capítulo 12) y el agua tiene 0,8 dS/m, por lo que la LF objetivo es 0,10 (Tabla 1 de LF). La prueba sigue el diseño de MK78: cuatro laterales, cuatro posiciones y dos estacas por contenedor, con presiones a la entrada y al final de cada lateral.

**Todos los caudales, presiones y consumos son hipotéticos.**

```python
"""cap13_caso.py - Caso de estudio del capitulo 13 (DATOS HIPOTETICOS):
zona de vivero en contenedor con dos estacas de goteo por contenedor."""
import numpy as np
from cap13_uniformidad import (eu_campo, cv, us_estadistica, cu_christiansen,
                               us_hidraulica, v_emisor, tiempo_riego_min)

X_EMISOR = 0.5                    # emisor no compensado de orificio
N_EMIS, N_CONT = 2, 2400          # emisores por contenedor; contenedores en la zona
ET_ML, LF_T = 950.0, 0.10         # consumo diario (mL/contenedor) y LF objetivo (F42, CE 0,8 dS/m)
# Caudales (mL/min): 4 laterales x 4 posiciones x 2 estacas (disposicion de F48)
Q = np.array([[34.5, 33.8, 33.9, 34.6, 33.1, 33.7, 32.8, 33.4],
              [34.1, 33.2, 33.6, 21.5, 32.9, 33.5, 32.4, 33.0],
              [33.4, 34.0, 32.8, 33.3, 32.2, 31.9, 31.8, 32.5],
              [32.9, 33.1, 32.1, 18.7, 31.6, 32.0, 31.2, 30.9]])
P_KPA = np.array([152, 146, 150, 143, 147, 140, 144, 137], float)   # entrada y final
LIMITES = {90: 3.5, 80: 7.3, 70: 11.5, 60: 16.2}                     # F49 Tabla 4, n = 18


def limite_90(Us, n):
    """Interpola F49 (Tabla 4) en U_s y escala con sqrt(18/n) (criterio editorial)."""
    u = sorted(LIMITES)
    return np.interp(Us, u, [LIMITES[k] for k in u]) * np.sqrt(18.0 / n)


def evaluar(q, etiqueta):
    planta = q.reshape(4, 4, 2).mean(axis=2).ravel()
    e = q.ravel()
    EU, Us, UC = eu_campo(planta), us_estadistica(e), cu_christiansen(e)
    Ush = us_hidraulica(cv(P_KPA), X_EMISOR)
    Vpf = v_emisor(Us, Ush)
    qm = e.mean() * 0.06
    print(f"{etiqueta}: q media = {e.mean():.2f} mL/min ({qm:.3f} L/h); EU = {EU:.1f} %; "
          f"U_s = {Us:.1f} % (+/- {limite_90(Us, e.size):.1f}); UC = {UC:.1f} %")
    print(f"   V_h = {cv(P_KPA):.4f} -> U_sh = {Ush:.1f} %; V_pf = {100 * Vpf:.1f} %")
    return EU, qm


def main():
    print(f"Presion: {P_KPA.min():.0f}-{P_KPA.max():.0f} kPa; variacion = "
          f"{100 * (P_KPA.max() - P_KPA.min()) / P_KPA.max():.1f} %; caudal relativo extremo = "
          f"{(P_KPA.min() / P_KPA.max()) ** X_EMISOR:.3f}")
    EU0, q0 = evaluar(Q, "Antes de limpiar")
    bajos = np.argwhere(Q < 0.8 * Q.mean())
    print(f"   emisores con q < 80 % de la media: {[tuple(int(v) + 1 for v in b) for b in bajos]}")
    Q1 = Q.copy()
    Q1[1, 3], Q1[3, 3] = 33.0, 31.8
    EU1, q1 = evaluar(Q1, "Tras limpiar")
    V = ET_ML / (1 - LF_T)
    print(f"Volumen por contenedor: {ET_ML:.0f} / (1 - {LF_T}) = {V:.1f} mL")
    for EU, q, et in ((100.0, q0, "solo media"), (EU0, q0, "antes"), (EU1, q1, "tras limpiar")):
        t = tiempo_riego_min(V, N_EMIS, q, EU)
        Vz = N_CONT * N_EMIS * q * t / 60.0
        print(f"   {et}: t = {t:.1f} min; zona = {Vz:.0f} L/dia; exceso sobre V = "
              f"{Vz - N_CONT * V / 1000:.0f} L/dia")
    t_m = tiempo_riego_min(V, N_EMIS, q1, EU1, margen=1 / 0.9)
    print(f"   con margen del 10 % (PELQ = 0,9 EU): t = {t_m:.1f} min")
    print(f"Ahorro diario por limpiar: "
          f"{N_CONT * N_EMIS * (q0 * tiempo_riego_min(V, N_EMIS, q0, EU0) - q1 * tiempo_riego_min(V, N_EMIS, q1, EU1)) / 60:.0f} L")


if __name__ == "__main__":
    main()
```

**Salida:**

```text
Presion: 137-152 kPa; variacion = 9.9 %; caudal relativo extremo = 0.949
Antes de limpiar: q media = 32.14 mL/min (1.928 L/h); EU = 90.1 %; U_s = 89.7 % (+/- 2.7); UC = 94.6 %
   V_h = 0.0343 -> U_sh = 98.3 %; V_pf = 10.1 %
   emisores con q < 80 % de la media: [(2, 4), (4, 4)]
Tras limpiar: q media = 32.91 mL/min (1.974 L/h); EU = 96.4 %; U_s = 97.2 % (+/- 2.6); UC = 97.8 %
   V_h = 0.0343 -> U_sh = 98.3 %; V_pf = 2.2 %
Volumen por contenedor: 950 / (1 - 0.1) = 1055.6 mL
   solo media: t = 16.4 min; zona = 2533 L/dia; exceso sobre V = 0 L/dia
   antes: t = 18.2 min; zona = 2812 L/dia; exceso sobre V = 279 L/dia
   tras limpiar: t = 16.6 min; zona = 2629 L/dia; exceso sobre V = 95 L/dia
   con margen del 10 % (PELQ = 0,9 EU): t = 18.5 min
Ahorro diario por limpiar: 184 L
```

**Paso 1 — Presión.** La presión varía de 137 a 152 kPa, un 9,9 %, dentro del 10 % de F6. Con $x_e$ = 0,5, el caudal relativo extremo es 0,949, y $U_{sh}$ = 98,3 %: la red está bien.

**Paso 2 — Uniformidad.**

- La EU por planta es del 90,1 %, "excelente", y $U_s$ = 89,7 % ± 2,7 (32 muestras), en el límite entre buena y excelente.
- Sin embargo, $V_{pf}$ = 10,1 %, el doble de la $C_v$ de un emisor excelente: la causa está en los emisores.
- Dos estacas (lateral 2, posición 2, estaca B; lateral 4, posición 2, estaca B) entregan menos del 80 % de la media. Promediar por contenedor diluye el problema: la planta recibe la media de una estaca sana y otra obstruida.

**Paso 3 — Tras limpiar.** Con las dos estacas recuperadas, EU = 96,4 %, $U_s$ = 97,2 % y $V_{pf}$ = 2,2 %. La presión no cambió, lo que confirma el diagnóstico.

**Paso 4 — Tiempo de riego.**

- El volumen objetivo por contenedor es 950/0,9 = 1055,6 mL.
- Con el caudal medio y sin corregir, bastarían 16,4 min. Antes de limpiar, la Ec. 13.12 exige 18,2 min para que el cuarto inferior reciba el objetivo; tras limpiar, 16,6 min.
- La zona aplica 2812 L/día antes y 2629 L/día después: un ahorro de 184 L/día solo por limpiar, suponiendo que las dos estacas obstruidas de la muestra (2 de 32) representan la misma proporción en toda la zona.
- Con el margen de MK78 (PELQ = 0,9 EU), el tiempo sería de 18,5 min.

**Paso 5 — Incertidumbre.** El límite de ±2,6–2,7 puntos se obtiene interpolando la Tabla 4 de AE094 y escalando de 18 a 32 muestras. Por encima del 90 % la tabla no tiene valores, así que se usa el de 90 %, que es conservador.

**Decisión (criterio editorial).**

- Programar 16,6 min tras la limpieza.
- Verificar la LF por peso (capítulo 12) en un contenedor del cuarto inferior.
- Repetir la prueba de 18 puntos cada trimestre.
- Si $V_{pf}$ vuelve a superar el 7 % (marginal según F6), revisar la filtración antes que los emisores.

---

## 13.6 Autoevaluación técnica

### A. Preguntas conceptuales y de diseño

**A1.** ¿Por qué un mismo sistema puede tener EU = 87 % y UC = 92 %? ¿Cuál es más exigente y por qué?

*Criterio:* la EU usa el cuarto inferior y el UC la desviación media. Bajo normalidad, $100 - EU$ ≈ 1,59 ($100 - UC$) (Ec. 13.4; MK78, p. 40). La EU es más exigente porque mira a las plantas peor regadas.

**A2.** ¿Qué indica una $U_s$ baja con una $U_{sh}$ alta? ¿Qué harías primero según F3?

*Criterio:* la causa está en los emisores (Ec. 13.8; AE094, pp. 5–6). Inspeccionar algas, depósitos y desgaste de orificios con broca, y comprobar que todos los emisores son del mismo modelo (F3, pp. 1–2).

**A3.** ¿Por qué AE094 recomienda medir volumen en lugar de tiempo de llenado cuando hay emisores obstruidos?

*Criterio:* un emisor totalmente obstruido nunca llena el recipiente, y el CV de los tiempos no es el de los caudales (AE094, p. 3; sección 13.2.3).

**A4.** ¿Qué representa el factor 1,27 de la Ec. 13.10?

*Criterio:* es la distancia normalizada de la media del cuarto inferior a la media en una distribución normal, $\varphi(z_{0,25})/0{,}25$ = 1,271 (sección 13.2.2).

**A5.** ¿Por qué no se debe inferir la uniformidad de los lixiviados de los contenedores?

*Criterio:* los lixiviados dependen también del consumo, del sustrato y del dosel (F3, p. 3).

**A6.** ¿Para qué sirven el DCF y el ERF en una evaluación de MK78?

*Criterio:* extrapolan del colector ensayado al sistema cuando las MLIP difieren (Ec. 13.9; MK78, pp. 136 y 138–139).

### B. Problemas de cálculo

**B1.** Ocho plantas reciben 3,9; 4,1; 3,6; 4,0; 3,2; 4,2; 3,8 y 3,4 L/h. Calcula la EU, $U_s$ y el UC.

*Criterio de verificación:* cuarto inferior = (3,2 + 3,4)/2 = 3,3; media 3,775 → EU = 87,4 %; $U_s$ = 90,7 %; UC = 92,5 %.

**B2.** Doce tiempos de llenado (s): 48, 52, 50, 47, 55, 61, 49, 53, 58, 51, 46 y 57. Estima $U_s$ por sextos.

*Criterio de verificación:* $\Sigma_L$ = 46 + 47 = 93 s; $\Sigma_H$ = 58 + 61 = 119 s; $V_q$ = 0,0818 → $U_s$ = 91,8 %. El CV exacto de los caudales (1/t) es 0,087.

**B3.** Un emisor da 1,8 L/h a 80 kPa y 2,0 L/h a 100 kPa. Calcula $x_e$ y $K_d$ (con $H$ en kPa). ¿Qué tipo de emisor es?

*Criterio de verificación:* $x_e$ = 0,472; $K_d$ = 0,227 L/h·kPa$^{-x_e}$. Se comporta como un emisor turbulento, cerca de un orificio o laberinto (F6, PDF 26).

**B4.** Con $V_h$ = 0,06, $x_e$ = 0,55 y $U_s$ = 85 %, calcula $U_{sh}$ y $V_{pf}$. ¿Dónde está el problema?

*Criterio de verificación:* $U_{sh}$ = 96,7 %; $V_{pf}$ = 14,6 %. El problema está en los emisores (pobre según F6, Tabla 5).

**B5.** Con $C_v$ = 0,05, $N_p$ = 2 y $q_m/q_a$ = 0,95, calcula la EU de diseño. Para EU = 90 % con $q_a$ = 2,0 L/h a $H_a$ = 100 kPa y $x_e$ = 0,5, calcula $q_m$, $H_m$ y $\Delta H_s$.

*Criterio de verificación:* EU = 90,7 %; $q_m$ = 1,885 L/h; $H_m$ = 88,8 kPa; $\Delta H_s$ = 28,0 kPa.

**B6.** Un contenedor necesita 2,0 L por riego con dos emisores de 2,0 L/h de caudal medio y EU = 85 %. Calcula el tiempo con y sin corrección por uniformidad.

*Criterio de verificación:* 35,3 min frente a 30,0 min; la sobreaplicación media es del 17,6 %.

**B7.** Un informe da UC = 90 %. Estima la EU equivalente bajo normalidad.

*Criterio de verificación:* EU ≈ 100 − 1,593 × 10 = 84,1 %.

---

## 13.7 Resumen de estado

1. El aforo de MK78 (16 plantas × 2 emisores, cuatro laterales en cuatro posiciones) y el muestreo aleatorio de AE094 (al menos 18 puntos) dan caudales con los que se calculan la EU del cuarto inferior, $U_s = 100(1 - V_q)$ y el UC. Bajo normalidad, $100 - EU$ ≈ 1,59 ($100 - UC$), y el 1,27 de la EU de diseño de F6 es la constante normal del cuarto inferior.
2. El módulo reproduce los ejemplos de MK78/NEH 652 (EU 87 %, PELQ 78 %, ERF 0,95), de AE094 ($V_{pf}$ 5 y 11 %) y de F6 ($\Delta H_s$ = 4,5 y 1,0 m). Se documentan ocho erratas, entre ellas una media de planta mal impresa en el ejemplo de cítricos y "ERF = 0.14" en NEH 652.
3. La separación $V_{pf} = \sqrt{V_q^2 - (x_e V_h)^2}$ distingue fallos de red de fallos de emisor, y la lista de F3 dirige la corrección. El método exacto de la Tabla 4 de ASAE queda como `[VERIFICAR]`; se usa con escalado $1/\sqrt n$.
4. El tiempo de riego para que el cuarto inferior reciba el objetivo es $t = 60V/(N_p \bar q\,EU)$. En el caso, limpiar dos estacas subió la EU del 90,1 al 96,4 % y ahorró 184 L/día en 2400 contenedores.
5. El capítulo 14 abre el Módulo 5: umbrales de riego sin subestimación en humedades altas. El sensor que dispare el riego estará en una planta, y su representatividad depende de la uniformidad medida aquí.
