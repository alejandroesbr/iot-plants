# Capítulo 15 — Requisitos metrológicos mínimos antes de automatizar válvulas

**Módulo 5 — Reglas de decisión agronómica y transición a telemetría**

**Prerrequisitos:**

- **Capítulo 5:** incertidumbre típica, distribución rectangular y factor de cobertura.
- **Capítulo 11:** presupuesto $u_c = \sqrt{u_{\text{cal}}^2 + u_u^2 + u_T^2 + u_{EC}^2 + u_{\text{res}}^2}$ (Ec. 11.15). Sonda del caso: $u_{\text{cal}}$ = 0,0060, $u_T$ = 0,0106 sin corregir o 0,0018 corregida, $\delta_{\text{res}}$ = 0,00047 m³/m³ por cuenta, $U_{95}$ = 0,0244 o 0,0126 m³/m³.
- **Capítulo 13:** uniformidad de emisión y dosis.
- **Capítulo 14:** consignas $\theta_t$ = 0,1953, $\theta_{on} = \theta_t + U_{95}$, $\theta_{off} = \theta_{FC} - U_{95}$, banda mínima $\Delta\theta_{b,\min} = 3\sigma\sqrt 2$ = 0,017 m³/m³ con $\sigma$ = 0,004, y respaldo FAO-56 con regla de discrepancia.

**Fuentes:**

| Etiqueta | Referencia | Archivo y páginas |
|---|---|---|
| **GUM** (F10) | JCGM 100:2008. *Evaluation of measurement data — Guide to the expression of uncertainty in measurement*. BIPM. https://doi.org/10.59161/JCGM100-2008E | `fuentes/JCGM_100_2008_GUM.pdf`. Cl. 3.3.4, 4.3.7, 5.1.2, 6.2 y F.2.2.1. |
| **NID7** (F56) | Cosh, M., Ayres, E., Caldwell, T., Sehgal, V., Libohova, Z. y Gaur, N. (2024). Chapter 7: Quality control and quality assurance of soil moisture data. En *Soil Moisture Data Quality Guidance*. NOAA/NIDIS. | `fuentes/NIDIS_SoilMoistureDataQuality_Ch7_QAQC_2024.pdf`. Pp. 45–50. |
| **NIDIS** (F33) | Capítulo 6 de la misma guía, como en los capítulos 10 y 11. | Tabla 5 (p. 31). |
| **SWAT** (F57) | Irrigation Association (2011). *SWAT: Soil Moisture Sensor-Based Controllers. Laboratory and Operational Tests*, v. 3.0. | `fuentes/IA_SWAT_SoilMoistureSensorControllers_Protocol_v3_2011.pdf`. Por cláusula y tabla. |
| **SJR** (F58) | Philpot, B. T., Dukes, M. D. y Ruppert, K. C. (2008). *Field Guide to Soil Moisture Sensor Use in Florida*. SJRWMD y UF-PREC. | `fuentes/SJRWMD_UF_SMS_FieldGuide_2008.pdf`. Página impresa = PDF − 4. |
| **FAO-56** (F1) | Como en los capítulos 4 y 14. | Ecs. 8.6 a 8.8. |
| **AE354, BAY13, BEL13** (F53–F55) | Como en el capítulo 14. | Fallos de tensiómetros y bloques; pulsos y frecuencia de lectura. |

**Búsquedas y fuentes no obtenidas** (`exa`, 28-nov-2026):

- **ASABE S627** (protocolo normalizado para controladores por clima o por humedad del suelo): es de pago. Según el aviso de intención de WaterSense (EPA, 2023), se basa en el protocolo SWAT v3.0, que sí se obtuvo.
- **Especificación WaterSense para controladores por humedad del suelo:** solo existe el aviso de intención de 2023. Se descargó para comprobarlo y no se encontraron en él criterios numéricos de aceptación; no se registró. Los criterios de aceptación de este capítulo son, por tanto, **criterio editorial** y se marcan como tal.
- **Guía de mantenimiento de la Universidad de Arizona** (sensores de suelo y planta instalados en campo): el dominio no resolvió desde `curl` y no se usa.

**Método de verificación.** Los módulos Python de las secciones 15.3.6 y 15.5:

- reproducen el factor 0,29 de la GUM (F.2.2.1) y el presupuesto del capítulo 11;
- derivan la incertidumbre máxima admisible de la ventana de control del capítulo 14 y comprueban las dos sondas contra ella;
- calculan intervalos de recalibración, intervalos de muestreo y autonomías;
- recalculan la Tabla 5 de SWAT y su escorrentía máxima;
- aplican las pruebas de NID7 a una serie de 30 días con seis fallos inyectados (datos hipotéticos), con y sin respaldo.

---

## 15.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al terminar el capítulo, el lector podrá:

1. Redactar una **especificación metrológica** para un nodo que vaya a mandar válvulas: incertidumbre expandida máxima, resolución, deriva admisible, intervalo de recalibración e intervalo de muestreo, derivados de las consignas del capítulo 14 (Ecs. 15.1 a 15.6).
2. Implementar las **pruebas automáticas de plausibilidad** de NID7 (rango, valor constante, pico, corte y temperatura), más una prueba de respuesta al riego y una prueba de deriva (Ecs. 15.8 y 15.9).
3. Elegir el **estado seguro** de cada modo de fallo a partir de la autonomía hídrica del medio (Ec. 15.7).
4. Ejecutar una **prueba de aceptación** con fallos inyectados y evaluar el resultado con el balance de déficit y excedente de SWAT (Ec. 15.10) antes de entregar el control al nodo.

### Alcance

- **Incluye:**
  - la metrología del lazo sensor–decisión, en el marco de la GUM;
  - el control de calidad de datos en tiempo real y anual (NID7);
  - las pruebas de laboratorio y de operación de controladores por sensor (SWAT, SJR).
- **No incluye:**
  - el diseño electrónico del nodo, la radio y el *firmware*, que pertenecen al libro de IoT;
  - la certificación de productos comerciales.
- **Idea central.** Una válvula automatizada es un **instrumento de medida con actuador**. Antes de automatizar no basta con que el sensor «funcione»: hay que demostrar con números que su incertidumbre cabe en la ventana de control, que sus fallos se detectan y que, cuando se detectan, el riego pasa a un estado que la planta tolera.

---

## 15.2 Fundamento físico

### 15.2.1 Del presupuesto GUM a la especificación

La GUM (5.1.2) combina las incertidumbres típicas de las magnitudes de entrada con sus coeficientes de sensibilidad. Cuando la lectura es la suma de efectos aditivos ($c_i$ = 1) no correlacionados, queda la Ec. 11.15 del capítulo 11.

**Resolución.** Para una indicación digital con resolución $\delta x$, la GUM (F.2.2.1) asigna una distribución rectangular de anchura $\delta x$:

$$
u_{\text{res}} = \frac{\delta_{\text{res}}}{\sqrt{12}} \approx 0{,}29\,\delta_{\text{res}} \tag{15.1}
$$

donde $\delta_{\text{res}}$ es la resolución expresada en humedad (m³/m³ por cuenta del convertidor).

**Presupuesto y cobertura:**

$$
u_c = \sqrt{\sum_i u_i^2}, \qquad U_{95} = k\,u_c \tag{15.2}
$$

donde:

- $u_i$ son las componentes: calibración, unidad, temperatura, CE, resolución y deriva (Ec. 15.5);
- $k$ = 2 da un intervalo con un nivel de confianza aproximado del 95 % (GUM 6.2 y capítulo 5).

**Tipos A y B.** La GUM (3.3.4) aclara que la clasificación «Type A» y «Type B» indica **cómo se evalúa** una componente (estadísticamente o por otros medios). No indica que haya diferencias en la naturaleza de las componentes, como aleatoria o sistemática. Este punto importa en la sección 15.3.7 (errata 1).

Con la sonda del capítulo 11:

- **Sin corregir la temperatura:** $u_c$ = 0,0122 y $U_{95}$ = 0,0244 m³/m³. La temperatura aporta el 75,5 % de la varianza.
- **Corregida:** $u_c$ = 0,0063 y $U_{95}$ = 0,0126 m³/m³. La calibración aporta el 91,8 %.
- **Resolución:** $u_{\text{res}}$ = 0,00014, un aporte despreciable en ambos casos.

### 15.2.2 Incertidumbre máxima admisible desde la ventana de control

En el capítulo 14, la consigna de inicio sube $U_{95}$ sobre $\theta_t$ y la de parada baja $U_{95}$ desde $\theta_{FC}$. Entre ambas debe caber la banda muerta mínima. Con $W_\theta = \theta_{FC} - \theta_t$:

$$
W_\theta - 2U_{95} \ge \Delta\theta_{b,\min} \quad\Longrightarrow\quad U_{95,\max} = \frac{W_\theta - \Delta\theta_{b,\min}}{2} \tag{15.3}
$$

donde:

- $W_\theta$ es la ventana agronómica (m³/m³);
- $\Delta\theta_{b,\min}$ es la banda mínima frente al ruido (Ec. 14.7);
- $U_{95,\max}$ es la **exactitud máxima admisible** de la especificación (criterio editorial derivado del capítulo 14).

La fracción de RAW que sigue siendo utilizable con la guarda es:

$$
\frac{RAW_{\text{ef}}}{RAW} = 1 - \frac{U_{95}}{W_\theta} \tag{15.4}
$$

En el franco del tomate, $W_\theta$ = 0,0552 y $\Delta\theta_{b,\min}$ = 0,017, así que $U_{95,\max}$ = **0,0191 m³/m³** ($u_{\max}$ = 0,0096 con $k$ = 2):

| Sonda | $U_{95}$ | ¿Cumple? | RAW utilizable |
|---|---|---|---|
| Sin corregir la temperatura | 0,0244 | No | 55,8 % (18,5 mm) |
| Con corrección térmica | 0,0126 | Sí | 77,2 % (25,5 mm) |

**La sonda sin corrección térmica no puede mandar válvulas en este suelo, aunque su calibración sea buena.** El capítulo 14 lo mostraba en milímetros; la Ec. 15.3 lo convierte en un criterio de sí o no.

**Resolución mínima (criterio editorial).** Si se exige $u_{\text{res}} \le u_c/3$, la resolución aporta menos del 11 % de la varianza. Con $u_c$ = 0,0063 se obtiene $\delta_{\text{res}} \le \sqrt{12}\,u_c/3$ = 0,0073 m³/m³ por cuenta. El convertidor de 12 bits del capítulo 11 ($\delta_{\text{res}}$ = 0,00047) cumple con amplio margen. Un convertidor de 8 bits con el mismo fondo de escala tendría $\delta_{\text{res}}$ = 16 × 0,00047 ≈ 0,0075 y no cumpliría.

### 15.2.3 Deriva y plan de recalibración

Una deriva lineal $v_d$ (m³/m³ por día), desconocida en signo dentro del intervalo $t_{\text{rec}}$ entre recalibraciones, desplaza la lectura entre 0 y $v_d\,t_{\text{rec}}$. Con una distribución rectangular sobre ese intervalo (GUM 4.3.7, semiamplitud $v_d\,t_{\text{rec}}/2$):

$$
u_d = \frac{v_d\,t_{\text{rec}}}{2\sqrt 3}, \qquad t_{\text{rec},\max} = \frac{2\sqrt 3\,\sqrt{u_{\max}^2 - u_{c0}^2}}{v_d} \tag{15.5}
$$

donde:

- $u_{c0}$ es la incertidumbre sin deriva;
- $t_{\text{rec},\max}$ es el intervalo de recalibración que mantiene $\sqrt{u_{c0}^2 + u_d^2} \le u_{\max}$.

Con $u_{c0}$ = 0,0063 y $u_{\max}$ = 0,0096, las derivas de 0,0001, 0,0002 y 0,0005 m³/m³ por día permiten recalibrar cada 249, 124 y 50 días. **Las derivas son hipotéticas:** ninguna fuente del libro da una tasa de deriva para estas sondas.

**Cómo estimar $v_d$ en la práctica:**

- **NID7 (p. 48):** comparar el mínimo alcanzado tras secados largos (> 60 días) en condiciones similares. Si dos secados terminan en valores distintos, hay deriva.
- **Capítulo 11:** campañas gravimétricas, con recalibración si dos seguidas superan $\delta_{\max}$ con el mismo signo.
- **SJR (p. 31):** recalibrar la consigna una vez al año si la instalación es correcta y el jardín no ha cambiado.
- **SWAT (cl. 7.6):** antes de comprar, ensayar la estabilidad del sensor durante seis ciclos de humectación y secado.

### 15.2.4 Intervalo de muestreo

Durante un riego, la humedad sube a una tasa $r$. Si la lectura se toma cada $\Delta t$, el controlador puede pasarse hasta $r\,\Delta t$ por encima de $\theta_{off}$. Limitar ese sobrepaso a media banda da (criterio editorial):

$$
\Delta t_{\max} = \frac{\Delta\theta_b}{2\,r}, \qquad r = \frac{I_a}{1000\,Z_r}\ \text{(suelo)}, \qquad r = \frac{q_e}{1000\,V_s}\ \text{(contenedor)} \tag{15.6}
$$

donde:

- $I_a$ es la intensidad de aplicación (mm/h);
- $q_e$ es el caudal de emisión por contenedor (L/h);
- $V_s$ es el volumen de sustrato (L).

**Resultados:**

- **Goteo en el franco** ($I_a$ = 2 mm/h, hipotético; banda 0,030): $r$ = 5,6 × 10⁻⁵ min⁻¹ y $\Delta t_{\max}$ = 270 min. Leer cada 15 min sobra.
- **Contenedor de BAY13** (8 L/h en 3,8 L; banda 0,02): $r$ = 0,035 min⁻¹ y $\Delta t_{\max}$ = **17 s**. Ningún registrador de los ensayos lee tan rápido.

Por eso BAY13 riega con pulsos de volumen fijo (45 mL, unos 20 s de válvula) y vuelve a leer a los 10 min, y BEL13 usa micropulsos con pausa. **En contenedor, el muestreo no se acelera: el pulso se convierte en la unidad de control.** NID7 (p. 46) recomienda además aplicar las pruebas de calidad a la frecuencia nativa del sensor, antes de promediar.

### 15.2.5 Autonomía y elección del estado seguro

El tiempo que el medio aguanta sin riego desde la consigna de inicio es:

$$
t_{\text{aut}} = \frac{1000\,(\theta_{on} - \theta_{\text{crit}})\,Z_r}{ET_c} \tag{15.7}
$$

donde $\theta_{\text{crit}}$ es la humedad que no se debe cruzar: $\theta_t$ si se quiere evitar el estrés, $\theta_{WP}$ si solo se quiere evitar la pérdida del cultivo.

**Autonomía en los dos medios del libro:**

- **Franco:** 1,7 días hasta $\theta_t$ y 11,9 días hasta $\theta_{WP}$.
- **Contenedor de 3,8 L** (400 mL/día, de 0,35 a 0,10, el umbral más seco de BAY13): 2,4 días.

**Regla (criterio editorial):**

- Si la autonomía hasta $\theta_t$ es mayor que el tiempo de reparación, el estado seguro es **válvula cerrada** y alarma.
- Si es menor, el estado seguro es **riego de respaldo**: el balance FAO-56 del capítulo 14, o un programa de tiempo fijo. Siempre con un tiempo máximo por riego que impida el riego continuo con una válvula o un sensor fallidos.

En ningún caso el fallo del sensor debe traducirse en «regar sin límite». Es lo que ocurre si un sensor desconectado lee 0 y el controlador lo interpreta como suelo seco (sección 15.5).

### 15.2.6 Pruebas automáticas de plausibilidad

NID7 (p. 45) distingue dos tipos de error:

- **Tipo I:** se detectan con algoritmos sencillos y deben marcarse «in near real time».
- **Tipo II:** parecen plausibles y requieren un experto; se revisan «at least once a year» (p. 49).

Las pruebas automáticas de tipo I (pp. 46–47, citando a Hubbard *et al.*, 2005) son:

1. **Rango:** la humedad debe estar entre 0 (o el límite inferior del sensor) y la porosidad. En el franco, la porosidad es $\phi = 1 - 1{,}316/2{,}65$ = 0,503.
2. **Valor constante:** un sensor fallido «may often report a constant value». En una lectura digitalizada, un sensor vivo con ruido $\sigma \gg \delta_{\text{res}}$ nunca repite exactamente el mismo valor durante horas. El criterio editorial es marcar si $\max - \min \le \delta_{\text{res}}$ en una ventana de 6 h.
3. **Pico:** un salto que no coincide con lluvia o riego.
4. **Corte:** datos ausentes, que se marcan como tales.
5. **Temperatura:** fuera del intervalo de operación o por debajo de 0 °C (suelo helado).

Para el pico se usa la mediana de la última hora (criterio editorial):

$$
\left|x_k - \operatorname{med}(x_{k-4..k-1})\right| > z\,\sigma\sqrt 2 \tag{15.8}
$$

donde:

- $x_k$ es la lectura;
- la mediana es la de las cuatro últimas lecturas válidas de la última hora;
- $z$ = 4.

Con $\sigma$ = 0,004, el umbral es 0,0226 m³/m³. En el franco, la ET más alta en 15 min cambia $\theta$ en menos de 0,0005, y el riego a 2 mm/h en 0,0008, así que ningún cambio real se acerca al umbral.

**Prueba de respuesta al riego (criterio editorial).** Seis horas después de terminar un riego de dosis $D$, la lectura debe haber subido al menos la mitad de $D/(1000 Z_r)$. Detecta lo que AE354 (pp. 2–3) describe en tensiómetros y bloques: aire atrapado, pérdida de contacto y respuesta lenta.

### 15.2.7 Detección de deriva (tipo II)

NID7 (p. 48) reconoce que una deriva lenta «is often also very hard to detect». El balance FAO-56 ofrece una referencia diaria:

- en un día sin riego, la media diaria de la lectura debe bajar $ET_c/(1000 Z_r)$;
- el residuo $e_i = (\bar x_i - \bar x_{i-1}) + ET_c/(1000 Z_r)$ debe oscilar alrededor de 0.

Una suma acumulada bilateral (CUSUM; criterio editorial) lo vigila:

$$
S_i^{+} = \max\left(0,\ S_{i-1}^{+} + e_i - k_c\right), \qquad S_i^{-} = \max\left(0,\ S_{i-1}^{-} - e_i - k_c\right), \qquad \text{alarma si } S^{\pm} > S_{\lim} \tag{15.9}
$$

donde:

- $k_c$ es la holgura. Debe superar el sesgo esperable del modelo: un error del 5 % en $ET_c$ da 0,00037 m³/m³ por día, y se toma $k_c$ = 0,0006.
- $S_{\lim}$ es el límite de decisión, 0,003 en el caso.

Solo se usan días sin riego y con bandera diaria buena, para que el residuo no mezcle la deriva con el aporte del riego.

**Bandera diaria.** NID7 (p. 49) cita la regla de la red NEON: un intervalo es bueno si fallan menos del 10 % de los datos y se evaluó más del 80 %.

### 15.2.8 Balance de déficit y excedente para la aceptación

SWAT (fase 2, cl. 10–11 y Apéndice 13.2) evalúa el controlador con un balance diario por zona:

- **Déficit:** «Sum of MB < 0», el consumo no cubierto.
- **Excedente:** «Sum of MB > RZWWS», el agua aplicada por encima de lo que el suelo puede almacenar.
- El protocolo «does not result in a pass or fail evaluation» (Introducción). Fija cómo medir, no el límite.

Adaptado a la notación del libro:

$$
\mathrm{DEF} = \sum_k ET_{c,k}\,\left(1 - K_{s,k}\right), \qquad \mathrm{EXC} = \sum_k 1000\,\max\!\left(0,\ \theta_k - \theta_{FC}\right) Z_r \tag{15.10}
$$

donde:

- $\mathrm{DEF}$ es el déficit (mm), la transpiración perdida por estrés según el $K_s$ de FAO-56 (Ec. 8.6);
- $\mathrm{EXC}$ es el excedente (mm) que drena por encima de $\theta_{FC}$;
- se expresan como fracción de $\sum ET_c$ y de $\sum I$.

**Criterio de aceptación propuesto (criterio editorial):** con los fallos inyectados, $\mathrm{DEF}$ = 0 y $\mathrm{EXC} \le$ 5 % de $I$.

**Otros elementos de SWAT que se adoptan:**

- el tiempo de riego $RT = 60\,(MC_1 - MC_2)\,RZWD/PRE$ (cl. 10.0);
- la duración máxima antes de escorrentía, $Rt_{\max} = 60\,ASA/(PR - IR)$ (cl. 11.3);
- la duración mínima del ensayo: 30 días consecutivos con al menos 0,40 in de lluvia y 2,50 in de $ET_o$ (cl. 11.5).

En riego por goteo o en invernadero, la condición de lluvia se sustituye por una condición equivalente de variedad de demanda (criterio editorial).

---

## 15.3 Implementación práctica

### 15.3.1 Protocolo A — Especificación metrológica

Para cada combinación de sensor, medio y cultivo, rellenar la ficha:

| Requisito | Fórmula | Franco del libro |
|---|---|---|
| Ventana agronómica | $W_\theta = \theta_{FC} - \theta_t$ | 0,0552 |
| Banda mínima | $\Delta\theta_{b,\min} = 3\sigma\sqrt 2$ (Ec. 14.7) | 0,017 |
| Exactitud máxima admisible | $U_{95,\max}$ (Ec. 15.3) | 0,0191 ($k$ = 2) |
| Resolución | $\delta_{\text{res}} \le \sqrt{12}\,u_c/3$ (Ec. 15.1) | ≤ 0,0073 por cuenta |
| Deriva y recalibración | $t_{\text{rec},\max}$ (Ec. 15.5) | 124 días con $v_d$ = 0,0002/día (hipotética) |
| Muestreo | $\Delta t_{\max}$ (Ec. 15.6) | 270 min en el franco; pulsos en contenedor |
| Autonomía | $t_{\text{aut}}$ (Ec. 15.7) | 1,7 días hasta $\theta_t$ |
| Estado seguro | Sección 15.2.5 | Respaldo FAO-56 con tiempo máximo |

### 15.3.2 Protocolo B — Ensayos previos del sensor (adaptado de SWAT, fase 1)

1. **Selección.** SWAT (cl. 6.1) elige las unidades al azar entre al menos 20 suministradas. En una explotación, ensayar al menos tres unidades del lote (capítulo 11).
2. **Curva.** Al menos 10 puntos repartidos en el intervalo de trabajo y 2 fuera de cada límite (SWAT, cl. 7.2.1). El intervalo es el de la Tabla 3 de SWAT para su suelo medio: 25 % de capacidad de campo y 12 % de punto de marchitez, casi idéntico al franco del libro (0,2505 y 0,1195). El capítulo 10 pedía de 6 a 8 puntos; SWAT exige más porque ensaya un controlador, no un instrumento.
3. **Temperatura y salinidad.** Repetir a 15 y 35 °C y tras 7 días a −5 °C. Usar agua de CE inferior a 0,5, de 2,5 y de 5,0 dS/m (SWAT, cl. 7.3–7.5).
4. **Estabilidad.** Hacer seis ciclos de humectación y secado entre capacidad de campo y el punto más seco de uso (SWAT, cl. 7.6). La deriva entre ciclos estima $v_d$ para la Ec. 15.5.
5. **Presupuesto.** Con los resultados, completar la Ec. 15.2 y comprobar $U_{95} \le U_{95,\max}$.

### 15.3.3 Protocolo C — Pruebas en tiempo real en el nodo

1. Aplicar las pruebas en este orden, a la frecuencia nativa (NID7, p. 46):
   1. corte;
   2. rango ($0 < x < \phi$);
   3. temperatura;
   4. pico (Ec. 15.8);
   5. valor constante (ventana de 6 h).
2. **Invalidación retroactiva.** Cuando la prueba de valor constante salta, invalidar también las lecturas anteriores de su ventana. Si no, las primeras horas del fallo quedan como «válidas» y contaminan la mediana de la prueba de pico (sección 15.5).
3. **Mediana reciente.** Aplicar la prueba de pico solo si la mediana procede de la última hora. Tras un periodo inválido, reiniciar la referencia; si no, la primera lectura buena se rechaza por diferir de un valor antiguo.
4. Decidir con la media de las lecturas válidas de la última hora. Con menos de dos válidas, pasar a respaldo.
5. Al final de cada riego, ejecutar la prueba de respuesta al riego. Al final de cada día, calcular la bandera diaria (regla NEON) y actualizar el CUSUM (Ec. 15.9).
6. Registrar todas las variables auxiliares del sensor (temperatura, CE aparente, voltajes), como pide NID7 (p. 50), para la revisión manual de los errores de tipo II.

### 15.3.4 Protocolo D — Modos de fallo y estado seguro

| Fallo | Firma | Prueba | Acción |
|---|---|---|---|
| Sensor desconectado o cable cortado | Lectura 0 o fuera de escala | Rango | Respaldo y alarma. SJR (p. 19): el corte de cables es «one of the greatest threats» |
| Registrador o radio sin datos | Ausencia | Corte | Respaldo; el nodo no debe repetir la última orden indefinidamente |
| Interferencia o fallo puntual | Salto aislado | Pico | Descartar la muestra |
| Sensor bloqueado | Valor idéntico | Valor constante | Respaldo y revisión |
| Pérdida de contacto, aire o bloque lento | Sin subida tras regar | Respuesta al riego | Reinstalar; AE354 (pp. 2–3) |
| Deriva (suciedad, intrusión de agua) | Residuo sesgado | CUSUM (Ec. 15.9) | Respaldo hasta recalibrar |
| Suelo helado | Lectura muy baja | Temperatura | Sin riego; NID7 (p. 47) |
| Válvula atascada abierta | Caudal sin orden | Caudalímetro (BEL13) | Cerrar la válvula maestra |
| Pérdida de alimentación del nodo | Sin actividad | Vigilante externo | Válvula normalmente cerrada |

### 15.3.5 Protocolo E — Lista de aceptación antes de entregar el control

La entrega del control requiere que **todos** los puntos se cumplan (criterio editorial; las referencias indican el origen de cada prueba):

1. Ficha del protocolo A completa y $U_{95} \le U_{95,\max}$.
2. Curva propia con al menos 10 puntos en el intervalo de trabajo (SWAT, cl. 7.2.1) y validación cruzada (capítulo 10).
3. Estabilidad comprobada en seis ciclos (SWAT, cl. 7.6) o $v_d$ estimada por campañas gravimétricas (capítulo 11).
4. **Prueba funcional en húmedo.** Con el suelo por encima de $\theta_{off}$, una orden manual de riego debe quedar bloqueada (SJR, p. 30: «the irrigation system should not come on»).
5. **Prueba funcional en seco.** Con la lectura por debajo de $\theta_{on}$, el riego debe arrancar y detenerse en $\theta_{off}$ o en el tiempo máximo.
6. **Inyección de fallos.** Desconexión, corte de datos, pico, bloqueo, falta de respuesta y deriva simulada: los seis deben detectarse y llevar al estado seguro.
7. **Marcha en paralelo** de al menos 30 días (SWAT, cl. 11.5), con balance de déficit y excedente (Ec. 15.10): $\mathrm{DEF}$ = 0 y $\mathrm{EXC} \le$ 5 % de $I$.
8. Plan de mantenimiento escrito:
   - revisión mensual del consumo frente al requerimiento (SJR, pp. 29–30);
   - recalibración anual o cada $t_{\text{rec},\max}$;
   - revisión anual de errores de tipo II (NID7, p. 49).

### 15.3.6 Módulo Python

```python
"""cap15_metrologia.py - Requisitos metrologicos minimos antes de automatizar valvulas
(capitulo 15): presupuesto GUM, especificacion derivada de la ventana de control,
deriva y recalibracion, muestreo, autonomia, pruebas de plausibilidad (NIDIS cap. 7),
CUSUM de deriva y balance de deficit y excedente (SWAT v3.0)."""
import math
import numpy as np


# --- GUM (F10) ------------------------------------------------------------------------
def u_resolucion(q):
    """Ec. 15.1 (GUM F.2.2.1): distribucion rectangular de anchura q -> u = q / sqrt(12)."""
    return q / math.sqrt(12.0)


def presupuesto(componentes, k=2.0):
    """Ec. 15.2 (GUM 5.1.2 con c_i = 1 y sin correlacion): u_c, U = k u_c y aportes (%)."""
    uc = math.sqrt(sum(u * u for u in componentes.values()))
    aportes = {n: 100.0 * u * u / uc ** 2 for n, u in componentes.items()}
    return uc, k * uc, aportes


# --- Especificacion derivada de la ventana de control (capitulo 14) -------------------
def u_max_ventana(theta_fc, theta_t, delta_min):
    """Ec. 15.3: con theta_on = theta_t + U y theta_off = theta_FC - U, la banda
    W - 2U debe ser >= Delta_min, luego U_max = (W - Delta_min) / 2."""
    W = theta_fc - theta_t
    return W, (W - delta_min) / 2.0


def fraccion_raw(U, W):
    """Ec. 15.4: fraccion de RAW que sigue siendo utilizable con la guarda U."""
    return 1.0 - U / W


def u_deriva(d, T):
    """Ec. 15.5: deriva lineal d (m3/m3 por dia) en T dias, rectangular en [0, dT] (GUM 4.3.7)."""
    return d * T / (2.0 * math.sqrt(3.0))


def t_recal_max(u_max, u_c0, d):
    """Ec. 15.5 despejada: intervalo de recalibracion para que sqrt(u_c0^2 + u_d^2) <= u_max."""
    if u_c0 >= u_max:
        return 0.0
    return 2.0 * math.sqrt(3.0) * math.sqrt(u_max ** 2 - u_c0 ** 2) / d


def dt_muestreo_max(banda, r_por_min):
    """Ec. 15.6: el sobrepaso en un intervalo de muestreo no debe superar media banda."""
    return banda / (2.0 * r_por_min)


def autonomia_dias(theta_on, theta_crit, zr_m, etc):
    """Ec. 15.7: dias desde theta_on hasta theta_crit sin riego."""
    return 1000.0 * (theta_on - theta_crit) * zr_m / etc


# --- SWAT v3.0 (F57) ------------------------------------------------------------------
def swat_rt(mc1, mc2, rzwd, pre):
    """SWAT 10.0: RT = 60 (MC1 - MC2) RZWD / PRE (min); RZWD y PRE en unidades coherentes."""
    return 60.0 * (mc1 - mc2) * rzwd / pre


def swat_rt_max(asa, pr, ir):
    """SWAT 11.3: Rt_max = 60 ASA / (PR - IR) (min) antes de escorrentia."""
    return 60.0 * asa / (pr - ir)


def swat_rzwws(aw, rzd, mad):
    """SWAT Tabla 5: RZWWS = agua disponible x profundidad x agotamiento admisible."""
    return aw * rzd * mad


# --- Pruebas de plausibilidad (NIDIS cap. 7, F56) ----------------------------------------
def prueba_rango(x, lo, hi):
    """Prueba de rango: valido si lo < x < hi (0 o limite del sensor; porosidad)."""
    return (not math.isnan(x)) and lo < x < hi


def prueba_constante(ventana, q):
    """Prueba de valor constante: sospechoso si max - min <= q en toda la ventana."""
    v = [x for x in ventana if not math.isnan(x)]
    return len(v) == len(ventana) and (max(v) - min(v)) <= q


def umbral_pico(sigma, z=4.0):
    """Ec. 15.8: desviacion maxima admisible respecto de la mediana reciente."""
    return z * sigma * math.sqrt(2.0)


def prueba_temperatura(T, t_min=0.0, t_max=50.0):
    """Prueba de temperatura: fuera del intervalo de operacion o suelo helado -> invalido."""
    return t_min < T < t_max


def bandera_diaria(n_eval, n_fallos, n_total):
    """Regla de NEON citada por NIDIS: bueno si < 10 % fallan y > 80 % se evaluaron."""
    return n_eval > 0.8 * n_total and n_fallos < 0.1 * n_eval


class Cusum:
    """Ec. 15.9: CUSUM bilateral de residuos e_i con holgura kc y limite h."""

    def __init__(self, kc, h):
        self.kc, self.h, self.sp, self.sn = kc, h, 0.0, 0.0

    def paso(self, e):
        self.sp = max(0.0, self.sp + e - self.kc)
        self.sn = max(0.0, self.sn - e - self.kc)
        return self.sp > self.h or self.sn > self.h


def ks_fao(theta, theta_fc, theta_wp, p):
    """FAO-56 Ec. 8.6 en terminos de theta."""
    taw = theta_fc - theta_wp
    dr = theta_fc - theta
    if dr <= p * taw:
        return 1.0
    return max(0.0, (taw - dr) / ((1.0 - p) * taw))


if __name__ == "__main__":
    print("1) GUM F.2.2.1 y presupuesto del capitulo 11")
    print(f"   1/sqrt(12) = {1 / math.sqrt(12):.4f} (GUM: 0,29)")
    ures = u_resolucion(0.00047)
    print(f"   q = 0,00047 -> u_res = {ures:.5f}")
    for nombre, uT in (("sin corregir", 0.0106), ("corregida", 0.0018)):
        uc, U, ap = presupuesto({"calibracion": 0.00603, "temperatura": uT, "resolucion": ures})
        txt = "; ".join(f"{n} {v:.1f} %" for n, v in ap.items())
        print(f"   {nombre}: u_c = {uc:.4f}; U = {U:.4f}; {txt}")
    print("2) Especificacion a partir de la ventana (capitulo 14)")
    W, Umax = u_max_ventana(0.2505, 0.1953, 0.0170)
    print(f"   W = {W:.4f}; U_max = {Umax:.4f}; u_max = {Umax / 2:.5f}")
    for U in (0.0244, 0.0126):
        print(f"   U = {U}: {'CUMPLE' if U <= Umax else 'NO CUMPLE'}; RAW utilizable = "
              f"{100 * fraccion_raw(U, W):.1f} % ({33.1 * fraccion_raw(U, W):.1f} mm)")
    q_max = math.sqrt(12) * (0.0063 / 3)
    print(f"   resolucion para u_res <= u_c/3: q <= {q_max:.4f} m3/m3 por cuenta")
    print("3) Deriva y recalibracion (d hipotetica)")
    for d in (0.0001, 0.0002, 0.0005):
        print(f"   d = {d}/dia: T_max = {t_recal_max(Umax / 2, 0.0063, d):.0f} dias; "
              f"u_d(30 d) = {u_deriva(d, 30):.5f}")
    print("4) Muestreo y autonomia")
    r_franco = 2.0 / (1000 * 0.60) / 60
    r_cont = 8000.0 / 60 / 3800.0
    print(f"   goteo 2 mm/h en Zr 0,60 m: r = {r_franco:.2e} /min; dt_max = "
          f"{dt_muestreo_max(0.030, r_franco):.0f} min")
    print(f"   emisor 8 L/h en 3,8 L (F54): r = {r_cont:.4f} /min; dt_max = "
          f"{60 * dt_muestreo_max(0.020, r_cont):.1f} s; pulso de 20 s = {8000 * 20 / 3600:.1f} mL")
    print(f"   franco: autonomia hasta theta_t = {autonomia_dias(0.2079, 0.1953, 0.60, 4.465):.1f} d; "
          f"hasta theta_WP = {autonomia_dias(0.2079, 0.1195, 0.60, 4.465):.1f} d")
    print(f"   contenedor 3,8 L, 400 mL/d, de 0,35 a 0,10: "
          f"{(0.35 - 0.10) * 3800 / 400:.1f} d")
    print("5) SWAT v3.0")
    for z, (aw, rzd, mad, pub) in enumerate(((0.13, 13.0, 0.50, 0.85), (0.17, 8.1, 0.40, 0.55),
                                             (0.09, 20.0, 0.50, 0.90), (0.13, 28.0, 0.55, 2.00),
                                             (0.17, 26.5, 0.50, 2.25), (0.17, 9.2, 0.35, 0.55)), 1):
        print(f"   zona {z}: RZWWS = {swat_rzwws(aw, rzd, mad):.3f} in (publicado {pub})")
    print(f"   zonas 3 y 4 con RZWD de la Tabla 4 (18,0 in): {swat_rzwws(0.09, 18.0, 0.50):.3f} y "
          f"{swat_rzwws(0.13, 18.0, 0.55):.3f} in")
    print(f"   Rt_max zona 1 (franco arenoso, 0-3 %): {swat_rt_max(0.33, 1.60, 0.40):.1f} min; "
          f"zona 2 (arcilla): {swat_rt_max(0.20, 1.60, 0.10):.1f} min")
    print(f"   RT franco del libro: {swat_rt(0.2379, 0.2079, 600, 2.0):.0f} min")
    print("6) Pruebas de plausibilidad")
    phi = 1 - 1.316 / 2.65
    print(f"   porosidad = {phi:.3f}; rango: 0,000 -> {prueba_rango(0.0, 0.0, phi)}; "
          f"0,21 -> {prueba_rango(0.21, 0.0, phi)}; 0,55 -> {prueba_rango(0.55, 0.0, phi)}")
    print(f"   umbral de pico (sigma 0,004, z 4): {umbral_pico(0.004):.4f}")
    print(f"   constante [0,2101]*24 -> {prueba_constante([0.2101] * 24, 0.00047)}; "
          f"T = -1 C -> {prueba_temperatura(-1.0)}")
    print(f"   NEON: 96 muestras, 90 evaluadas, 8 fallos -> {bandera_diaria(90, 8, 96)}; "
          f"70 evaluadas -> {bandera_diaria(70, 0, 96)}")
```

**Salida:**

```text
1) GUM F.2.2.1 y presupuesto del capitulo 11
   1/sqrt(12) = 0.2887 (GUM: 0,29)
   q = 0,00047 -> u_res = 0.00014
   sin corregir: u_c = 0.0122; U = 0.0244; calibracion 24.4 %; temperatura 75.5 %; resolucion 0.0 %
   corregida: u_c = 0.0063; U = 0.0126; calibracion 91.8 %; temperatura 8.2 %; resolucion 0.0 %
2) Especificacion a partir de la ventana (capitulo 14)
   W = 0.0552; U_max = 0.0191; u_max = 0.00955
   U = 0.0244: NO CUMPLE; RAW utilizable = 55.8 % (18.5 mm)
   U = 0.0126: CUMPLE; RAW utilizable = 77.2 % (25.5 mm)
   resolucion para u_res <= u_c/3: q <= 0.0073 m3/m3 por cuenta
3) Deriva y recalibracion (d hipotetica)
   d = 0.0001/dia: T_max = 249 dias; u_d(30 d) = 0.00087
   d = 0.0002/dia: T_max = 124 dias; u_d(30 d) = 0.00173
   d = 0.0005/dia: T_max = 50 dias; u_d(30 d) = 0.00433
4) Muestreo y autonomia
   goteo 2 mm/h en Zr 0,60 m: r = 5.56e-05 /min; dt_max = 270 min
   emisor 8 L/h en 3,8 L (F54): r = 0.0351 /min; dt_max = 17.1 s; pulso de 20 s = 44.4 mL
   franco: autonomia hasta theta_t = 1.7 d; hasta theta_WP = 11.9 d
   contenedor 3,8 L, 400 mL/d, de 0,35 a 0,10: 2.4 d
5) SWAT v3.0
   zona 1: RZWWS = 0.845 in (publicado 0.85)
   zona 2: RZWWS = 0.551 in (publicado 0.55)
   zona 3: RZWWS = 0.900 in (publicado 0.9)
   zona 4: RZWWS = 2.002 in (publicado 2.0)
   zona 5: RZWWS = 2.252 in (publicado 2.25)
   zona 6: RZWWS = 0.547 in (publicado 0.55)
   zonas 3 y 4 con RZWD de la Tabla 4 (18,0 in): 0.810 y 1.287 in
   Rt_max zona 1 (franco arenoso, 0-3 %): 16.5 min; zona 2 (arcilla): 8.0 min
   RT franco del libro: 540 min
6) Pruebas de plausibilidad
   porosidad = 0.503; rango: 0,000 -> False; 0,21 -> True; 0,55 -> False
   umbral de pico (sigma 0,004, z 4): 0.0226
   constante [0,2101]*24 -> True; T = -1 C -> False
   NEON: 96 muestras, 90 evaluadas, 8 fallos -> True; 70 evaluadas -> False
```

**Tabla 15.1 — Validación del módulo contra las fuentes.**

| Comprobación | Valor publicado o previo | Calculado | Resultado |
|---|---|---|---|
| GUM F.2.2.1: $1/\sqrt{12}$ | 0,29 | 0,2887 | Coincide |
| Capítulo 11: presupuesto sin corregir | $u_c$ 0,0122; $U_{95}$ 0,0244; 24,4 % y 75,6 % | 0,0122; 0,0244; 24,4 % y 75,5 % | Coincide (redondeo de $u_{\text{cal}}$) |
| Capítulo 11: presupuesto corregido | $u_c$ 0,0063; $U_{95}$ 0,0126 | 0,0063; 0,0126 | Coincide |
| Capítulo 11: RAW con guarda | 18,5 y 25,6 mm (capítulo 14) | 18,5 y 25,5 mm | Coincide (redondeo de $U_{95}$) |
| SWAT Tabla 5: RZWWS de las 6 zonas | 0,85; 0,55; 0,90; 2,00; 2,25; 0,55 in | 0,845; 0,551; 0,900; 2,002; 2,252; 0,547 | Coincide |
| SWAT Tablas 4 y 5: RZWD de las zonas 3 y 4 | 18,0 in (Tabla 4) | Con 18,0 in: 0,810 y 1,287 in | No cuadra (errata 2) |
| SWAT cl. 11.3: $Rt_{\max}$ | — | 16,5 min (franco arenoso) y 8,0 min (arcilla) | Derivado |
| SWAT cl. 10.0: RT en el franco | — | 540 min = 18 mm a 2 mm/h | Coherente con el capítulo 14 |
| NID7: rango con porosidad | $0 < \theta < \phi$ | $\phi$ = 0,503; 0 y 0,55 rechazados | Coincide |
| NID7: regla NEON | < 10 % de fallos, > 80 % evaluado | 90 evaluadas y 8 fallos: buena; 70 evaluadas: mala | Coincide |
| SJR (p. 25): consigna del 75 % de la capacidad de campo | — | $p_{eq}$ = 0,478 en el franco (Ec. 14.4) | Ver la sección 14.2.3 |

### 15.3.7 Erratas y discrepancias detectadas en las fuentes

1. **NID7 (p. 45).** Atribuye a la GUM y al VIM una clasificación «Type A (systematic) and Type B (random)». La GUM (3.3.4) dice lo contrario: la clasificación «is not meant to indicate that there is any difference in the nature of the components». Los tipos A y B describen el método de evaluación (estadístico o no), no el carácter sistemático o aleatorio. El propio texto aclara después que usa otra clasificación (tipos I y II), que es la que adopta este capítulo.
2. **SWAT, Tablas 4 y 5.** La Tabla 4 da RZWD = 18,0 in para las zonas 3 y 4, mientras que la Tabla 5 usa profundidades de 20,0 y 28,0 in. Las RZWWS publicadas (0,90 y 2,00 in) solo cuadran con la Tabla 5: con 18,0 in saldrían 0,810 y 1,287 in.
3. **SWAT, Apéndice 13.2.** La ecuación del balance usa $I_a$ y $R_b$, que no figuran en la lista de símbolos (13.1), donde aparecen $I$, $I_n$, $R$ y $R_n$. Además, define $R_N = 0{,}8\,R$ y luego escribe $0{,}8\,R_b$ dentro del balance. Se interpreta $0{,}8\,R_b$ como $R_n$.
4. **SJR (p. 25) y AE437.** La consigna del 75 % de la lectura a 24 h y la hipótesis de que esa lectura es la capacidad de campo tienen las limitaciones discutidas en el capítulo 14 (sección 14.2.3; errata 2 de la sección 14.3.6).

---

## 15.4 Decisiones técnicas, modos de fallo y mitigación

| Decisión o fallo | Riesgo | Evidencia | Mitigación |
|---|---|---|---|
| Automatizar con $U_{95} > U_{95,\max}$ | La banda no cabe y el controlador conmuta o estresa | Sección 15.2.2: 0,0244 > 0,0191 | Corregir la temperatura o ampliar $W_\theta$ (otro $p$) |
| Sensor desconectado interpretado como seco | Riego repetido y drenaje | Caso 15.5: riego el día 8 sin pruebas | Prueba de rango antes de decidir |
| Valor congelado aceptado | Sin riego durante días | Caso 15.5: $\theta$ mínima 0,1694 | Prueba de valor constante e invalidación retroactiva |
| Prueba de pico con mediana antigua | Rechazo de datos buenos tras un fallo | Sección 15.5 (primera versión del código) | Mediana de la última hora |
| Deriva no vigilada | Riegos tardíos y déficit | Caso 15.5: déficit de 4,4 mm sin pruebas | CUSUM, campañas gravimétricas y $t_{\text{rec},\max}$ |
| Muestreo lento con caudal alto | Sobrepaso de la banda | Ec. 15.6: 17 s en contenedor | Pulsos de volumen fijo (BAY13, BEL13) |
| Estado seguro «cerrado» con poca autonomía | Pérdida del cultivo | Ec. 15.7: 2,4 días en contenedor | Respaldo por balance o por tiempo |
| Sin tiempo máximo por riego | Riego continuo | SWAT $Rt_{\max}$; capítulo 14 | Límite por tiempo y volumen |
| Umbrales de pruebas copiados de otra red | Falsas alarmas o fallos no detectados | NID7 (p. 48): errores de personal | Umbrales propios documentados |

---

## 15.5 Caso de estudio cuantitativo (datos hipotéticos)

**Escenario.** El tomate en el franco del libro con la sonda corregida del capítulo 11 ($U_{95}$ = 0,0126). Consignas $\theta_{on}$ = 0,2079 y $\theta_{off}$ = 0,2379, dosis de 18 mm a 2 mm/h y lectura cada 15 min con $\sigma$ = 0,004 y un sesgo de +0,003. La ET real es un 5 % mayor que la del modelo FAO-56. Se inyectan seis fallos durante una marcha en paralelo de 30 días:

| Día | Fallo inyectado |
|---|---|
| 4 | Pico de +0,08 en una lectura |
| 8 | Desconexión: lecturas de 0 durante 6 h y 2 h sin datos |
| 10–12 | Valor congelado durante 72 h |
| 15–30 | Deriva de +0,003 m³/m³ por día (del orden de la intrusión de agua del capítulo 11) |

Se compara un controlador que confía en la lectura con otro que aplica el protocolo C y pasa al respaldo FAO-56. **El ruido, los fallos y sus fechas son hipotéticos.**

```python
"""cap15_caso.py - Caso de estudio del capitulo 15 (DATOS HIPOTETICOS): prueba de
aceptacion de 30 dias en el franco del tomate con fallos inyectados, comparando el control
sin pruebas de plausibilidad con el control con pruebas y respaldo FAO-56."""
import math
import statistics
import numpy as np
from cap15_metrologia import (prueba_rango, prueba_constante, umbral_pico, bandera_diaria,
                              Cusum, ks_fao)

FC, WP, ZR, ETC, P = 0.2505, 0.1195, 0.60, 4.465, 0.4214
TT = FC - P * (FC - WP)
U, SIGMA, Q = 0.0126, 0.004, 0.00047
ON, OFF = TT + U, FC - U
PHI = 1 - 1.316 / 2.65
DOSIS = 1000 * (OFF - ON) * ZR                  # mm
IA = 2.0                                        # mm/h, intensidad de goteo (hipotetica)
D_DERIVA = 0.003                                # m3/m3 por dia (hipotetica)
DT_H, N_DIA, DIAS = 0.25, 96, 30
N = N_DIA * DIAS
T_H = (np.arange(N) * DT_H) % 24
FORMA = np.clip(np.sin(math.pi * (T_H - 6) / 12), 0, None)
FORMA = FORMA / FORMA[:N_DIA].sum()             # fraccion de la ETc diaria por paso


def lectura_sensor(theta, k, rng, congelada):
    """Fallos inyectados: pico (dia 4), desconexion y corte (dia 8), valor congelado
    (dias 10-12) y deriva de +0,003/dia desde el dia 15."""
    dia, hora = divmod(k, N_DIA)
    x = theta + 0.003 + rng.normal(0, SIGMA)
    if dia >= 14:
        x += D_DERIVA * (k - 14 * N_DIA) / N_DIA
    if dia == 3 and hora == 56:
        x += 0.08
    if dia == 7 and hora < 24:
        x = 0.0
    if dia == 7 and 24 <= hora < 32:
        return float("nan"), congelada
    if 9 <= dia < 12:
        if congelada is None:
            congelada = round(x / Q) * Q
        return congelada, congelada
    return round(x / Q) * Q, congelada


def simular(con_qc):
    rng = np.random.default_rng(15)
    theta, dr_mod, congelada = FC, 0.0, None
    regando, restante = False, 0.0
    hist, validos, idx_validos = [], [], []
    cus = Cusum(kc=0.0006, h=0.0030)
    cuenta = {'rango': 0, 'pico': 0, 'constante': 0, 'corte': 0}
    deriva, respaldo_pasos, alarmas = False, 0, []
    medias, dias_riego, ultimo_riego_fin, base_riego = [], [], None, None
    sum_et, sum_def, sum_I, sum_S = 0.0, 0.0, 0.0, 0.0
    malos_dia, eval_dia, theta_min = 0, 0, FC
    banderas_dia, respuesta_falla = [], 0
    for k in range(N):
        dia, hora = divmod(k, N_DIA)
        # --- suelo real ---
        et_pot = 1.05 * ETC * FORMA[k]
        et = et_pot * ks_fao(theta, FC, WP, P)
        sum_et += et_pot
        sum_def += et_pot - et
        theta -= et / (1000 * ZR)
        if regando:
            a = min(IA * DT_H, restante)
            theta += a / (1000 * ZR)
            restante -= a
            sum_I += a
            dr_mod = max(0.0, dr_mod - a)
            if restante <= 1e-9:
                regando, ultimo_riego_fin = False, k
        if theta > FC:
            sum_S += 1000 * (theta - FC) * ZR
            theta = FC
        theta_min = min(theta_min, theta)
        dr_mod += ETC * FORMA[k]
        # --- lectura y pruebas ---
        x, congelada = lectura_sensor(theta, k, rng, congelada)
        hist.append(x)
        ok = True
        if con_qc:
            ok = prueba_rango(x, 0.0, PHI)
            if not ok:
                cuenta['corte' if math.isnan(x) else 'rango'] += 1
            reciente = len(validos) >= 4 and k - idx_validos[-4] <= 4     # mediana de la ultima hora
            if ok and reciente and abs(x - statistics.median(validos[-4:])) > umbral_pico(SIGMA):
                ok = False
                cuenta['pico'] += 1
            if ok and len(hist) >= 24 and prueba_constante(hist[-24:], Q):
                ok = False
                cuenta['constante'] += 1
                while idx_validos and idx_validos[-1] > k - 24:     # invalidacion retroactiva
                    idx_validos.pop()
                    validos.pop()
            if not math.isnan(x):
                eval_dia += 1
            if not ok:
                malos_dia += 1
        if ok and not math.isnan(x):
            validos.append(x)
            idx_validos.append(k)
        # prueba de respuesta al riego: 6 h despues de terminar
        if con_qc and ultimo_riego_fin is not None and k == ultimo_riego_fin + 24:
            crudas = [v for v in hist[-8:] if not math.isnan(v)]
            sube = statistics.mean(crudas) - base_riego if crudas else 0.0
            if sube < 0.5 * DOSIS / (1000 * ZR):
                respuesta_falla += 1
                alarmas.append((dia + 1, "sin respuesta al riego"))
        # --- fin de dia: bandera diaria y CUSUM de deriva ---
        if hora == N_DIA - 1:
            if con_qc:
                buena = bandera_diaria(eval_dia, malos_dia, N_DIA)
                banderas_dia.append(buena)
                malos_dia, eval_dia = 0, 0
            vd = [v for v in hist[-N_DIA:] if not math.isnan(v)]
            medias.append(statistics.mean(vd) if vd else float("nan"))
            if con_qc and len(medias) >= 2 and dia not in dias_riego and dia - 1 not in dias_riego \
                    and banderas_dia[-1] and banderas_dia[-2]:
                e = (medias[-1] - medias[-2]) + ETC / (1000 * ZR)
                if cus.paso(e) and not deriva:
                    deriva = True
                    alarmas.append((dia + 1, "deriva (CUSUM)"))
        # --- decision ---
        if regando:
            continue
        ventana = [v for v in hist[-4:] if not math.isnan(v)]
        recientes_ok = con_qc and (len(validos) >= 2 and ok)
        usar_respaldo = con_qc and (deriva or not recientes_ok)
        if usar_respaldo:
            respaldo_pasos += 1
            regar = dr_mod >= 1000 * (FC - ON) * ZR
        else:
            ref = statistics.mean(validos[-4:]) if con_qc else (statistics.mean(ventana) if ventana else 1.0)
            regar = ref < ON
        if regar:
            regando, restante = True, DOSIS
            dias_riego.append(dia)
            base_riego = statistics.mean(ventana) if ventana else 0.0
    return dict(def_rel=100 * sum_def / sum_et, exc_rel=100 * sum_S / max(sum_I, 1e-9),
                I=sum_I, S=sum_S, D=sum_def, ET=sum_et, theta_min=theta_min,
                riegos=len(dias_riego), dr=[d + 1 for d in dias_riego], respaldo_h=respaldo_pasos * DT_H,
                alarmas=alarmas, dias_malos=[i + 1 for i, b in enumerate(banderas_dia) if not b],
                resp=respuesta_falla, cuenta=cuenta)


def main():
    print(f"theta_t = {TT:.4f}; theta_on = {ON:.4f}; theta_off = {OFF:.4f}; dosis = {DOSIS:.1f} mm "
          f"({DOSIS / IA:.1f} h a {IA} mm/h); porosidad = {PHI:.3f}")
    for nombre, qc in (("Sin pruebas", False), ("Con pruebas y respaldo", True)):
        r = simular(qc)
        print(f"{nombre}: {r['riegos']} riegos; I = {r['I']:.0f} mm; drenaje S = {r['S']:.1f} mm "
              f"({r['exc_rel']:.1f} % de I); deficit D = {r['D']:.1f} mm ({r['def_rel']:.1f} % de ETc = "
              f"{r['ET']:.0f} mm); theta minima = {r['theta_min']:.4f}")
        print(f"   dias de riego: {r['dr']}")
        if qc:
            print("   muestras rechazadas: " + "; ".join(f"{a} {b}" for a, b in r["cuenta"].items()))
            print(f"   horas en respaldo = {r['respaldo_h']:.0f}; dias con bandera mala = {r['dias_malos']}")
            for d, a in r["alarmas"]:
                print(f"   dia {d}: {a}")
            tipos = [r["cuenta"][t] > 0 for t in ("rango", "corte", "pico", "constante")]
            tipos += [any("respuesta" in a for _, a in r["alarmas"]), any("deriva" in a for _, a in r["alarmas"])]
            print(f"   fallos inyectados detectados: {sum(tipos)}/6")


if __name__ == "__main__":
    main()
```

**Salida:**

```text
theta_t = 0.1953; theta_on = 0.2079; theta_off = 0.2379; dosis = 18.0 mm (9.0 h a 2.0 mm/h); porosidad = 0.503
Sin pruebas: 5 riegos; I = 90 mm; drenaje S = 2.4 mm (2.7 % de I); deficit D = 4.4 mm (3.2 % de ETc = 141 mm); theta minima = 0.1694
   dias de riego: [6, 8, 13, 18, 25]
Con pruebas y respaldo: 7 riegos; I = 124 mm; drenaje S = 0.0 mm (0.0 % de I); deficit D = 0.0 mm (0.0 % de ETc = 141 mm); theta minima = 0.1967
   dias de riego: [6, 10, 14, 18, 22, 26, 30]
   muestras rechazadas: rango 24; pico 1; constante 265; corte 8
   horas en respaldo = 343; dias con bandera mala = [8, 10, 11, 12]
   dia 11: sin respuesta al riego
   dia 17: deriva (CUSUM)
   fallos inyectados detectados: 6/6
```

**Paso 1 — Sin pruebas.**

- El día 8, la desconexión (lectura 0) parece suelo seco y dispara un riego de 18 mm innecesario, que contribuye al drenaje (2,4 mm en total).
- Del 10 al 12, el valor congelado está por encima de $\theta_{on}$ y bloquea el riego. Después, la deriva hace creer que el suelo está más húmedo, así que los riegos de los días 13, 18 y 25 llegan tarde.
- La humedad real baja a **0,1694**, 0,026 por debajo de $\theta_t$. El déficit es de 4,4 mm, el 3,2 % de la ETc.

**Paso 2 — Con pruebas y respaldo.**

- Se rechazan 24 lecturas por rango, 8 por corte, 1 por pico y 265 por valor constante. Son 288 lecturas congeladas, menos las 23 previas a que la ventana de 6 h detectara el bloqueo, que la invalidación retroactiva elimina de la referencia.
- El día 11, el riego de respaldo no produce subida en la lectura congelada y salta la alarma de falta de respuesta.
- El CUSUM detecta la deriva el día 17, dos días después de que empiece, y el sistema queda en respaldo hasta recalibrar.
- Hay siete riegos cada cuatro días. La humedad mínima es 0,1967, por encima de $\theta_t$, con déficit y drenaje nulos.
- Se detectan los seis fallos inyectados.

**Paso 3 — Cómo se llegó al código final.** La primera versión no invalidaba retroactivamente ni exigía una mediana reciente. Al terminar el bloqueo, la mediana seguía anclada en el valor congelado y la prueba de pico rechazó cinco lecturas buenas. Al añadir solo la invalidación retroactiva, la mediana pasó a ser la de tres días antes y siguió rechazando; exigir una mediana de la última hora lo resolvió. Este fallo de diseño solo apareció al inyectar fallos combinados. **Es el argumento para exigir el punto 6 de la lista de aceptación.**

**Paso 4 — Veredicto de aceptación (criterio editorial).**

| Punto de la lista | Resultado |
|---|---|
| $U_{95}$ = 0,0126 ≤ $U_{95,\max}$ = 0,0191 | Cumple |
| Seis fallos inyectados detectados | Cumple (6/6) |
| $\mathrm{DEF}$ = 0 y $\mathrm{EXC} \le$ 5 % de $I$ | Cumple ($\mathrm{DEF}$ = 0,0 mm; $\mathrm{EXC}$ = 0,0 mm) |
| 343 h en respaldo de 720 h | Aceptable para la prueba, pero en servicio la deriva exige recalibrar antes de devolver el control a la sonda |

Con la sonda sin corregir ($U_{95}$ = 0,0244), el punto 1 falla antes de llegar a la marcha en paralelo.

---

## 15.6 Autoevaluación técnica

### A. Preguntas conceptuales y de diseño

**A1.** ¿Por qué la exactitud máxima admisible de una sonda depende del cultivo y del suelo, y no solo del sensor?

*Criterio:* $U_{95,\max}$ sale de la ventana $W_\theta = \theta_{FC} - \theta_t$ y de la banda mínima (Ec. 15.3); $W_\theta$ depende de $p$, $\theta_{FC}$ y $\theta_{WP}$.

**A2.** Un informe de calidad de datos llama «sistemáticos» a los errores de tipo A. ¿Qué dice la GUM?

*Criterio:* GUM 3.3.4: los tipos A y B indican el método de evaluación y no la naturaleza de la componente (errata 1).

**A3.** ¿Por qué en contenedor no se resuelve el sobrepaso leyendo más deprisa?

*Criterio:* la Ec. 15.6 da unos 17 s, por debajo de la práctica de los registradores; se controla con pulsos de volumen fijo y espera (BAY13, BEL13).

**A4.** ¿Cuándo debe ser «válvula cerrada» el estado seguro y cuándo «riego de respaldo»?

*Criterio:* compara la autonomía (Ec. 15.7) con el tiempo de reparación. Hay que mencionar el tiempo máximo por riego.

**A5.** ¿Qué fallo no detecta ninguna prueba de tipo I y cómo se detecta?

*Criterio:* la deriva lenta. Se detecta con el CUSUM sobre el balance (Ec. 15.9), con mínimos tras secados largos (NID7, p. 48) o con campañas gravimétricas (capítulo 11).

**A6.** ¿Por qué SWAT no da aprobado o suspenso y qué implica para quien automatiza?

*Criterio:* SWAT define cómo medir (déficit y excedente), no los límites (Introducción). Los límites los fija el usuario y deben declararse.

### B. Problemas de cálculo

**B1.** Calcula $u_{\text{res}}$, $u_c$, $U_{95}$ y los aportes con $u_{\text{cal}}$ = 0,008, $u_T$ = 0,005 y $\delta_{\text{res}}$ = 0,002.

*Criterio de verificación:* $u_{\text{res}}$ = 0,00058; $u_c$ = 0,0095; $U_{95}$ = 0,0189; aportes de 71,6 %, 28,0 % y 0,4 %.

**B2.** Con $\theta_{FC}$ = 0,30, $\theta_t$ = 0,237 y $\Delta\theta_{b,\min}$ = 0,0255 (problemas B1 y B6 del capítulo 14), calcula $U_{95,\max}$. ¿Cumple una sonda con $U_{95}$ = 0,025?

*Criterio de verificación:* $W_\theta$ = 0,063; $U_{95,\max}$ = 0,0188. No cumple.

**B3.** Con $u_{\max}$ = 0,008, $u_{c0}$ = 0,005 y $v_d$ = 0,0003 m³/m³ por día, calcula $t_{\text{rec},\max}$.

*Criterio de verificación:* 72 días.

**B4.** Un emisor de 4 L/h riega 10 L de sustrato con una banda de 0,02. Calcula $\Delta t_{\max}$ y el volumen de un pulso de 15 s.

*Criterio de verificación:* $r$ = 0,0067 min⁻¹; $\Delta t_{\max}$ = 90 s; pulso de 16,7 mL.

**B5.** Con $\theta_{on}$ = 0,257, $\theta_t$ = 0,237, $\theta_{WP}$ = 0,15, $Z_r$ = 0,5 m y $ET_c$ = 7 mm/día, calcula la autonomía hasta $\theta_t$ y hasta $\theta_{WP}$.

*Criterio de verificación:* 1,43 días y 7,64 días.

**B6.** Con la Tabla 8 de SWAT, calcula $Rt_{\max}$ para un franco con pendiente del 4 al 6 % y $PR$ = 1,40 in/h.

*Criterio de verificación:* $ASA$ = 0,25 in e $IR$ = 0,35 in/h, así que $Rt_{\max}$ = 60 × 0,25/1,05 = 14,3 min.

**B7.** Aplica la regla NEON a dos días de 96 lecturas: (a) 75 evaluadas y 3 fallos; (b) 90 evaluadas y 9 fallos.

*Criterio de verificación:* ambos son malos. En (a) se evaluó el 78 %, menos del 80 %; en (b) falla el 10 %, que no es menos del 10 %.

---

## 15.7 Resumen de estado

1. La especificación metrológica se deriva de la agronomía. $U_{95,\max} = (W_\theta - \Delta\theta_{b,\min})/2$ vale 0,0191 m³/m³ en el franco del tomate: la sonda corregida (0,0126) cumple y la no corregida (0,0244) no. La resolución (GUM F.2.2.1), la deriva (Ec. 15.5), el muestreo (Ec. 15.6) y la autonomía (Ec. 15.7) completan la ficha.
2. Las pruebas automáticas de NID7 (rango, valor constante, pico, corte y temperatura), más la respuesta al riego y un CUSUM de deriva sobre el balance FAO-56, detectaron los seis fallos inyectados. La invalidación retroactiva y la mediana reciente fueron necesarias para no rechazar datos buenos.
3. El estado seguro depende de la autonomía: 1,7 días hasta $\theta_t$ en el franco y unos 2,4 días en el contenedor. El respaldo por balance con tiempo máximo es preferible a cerrar o a regar sin límite.
4. SWAT aporta el método de aceptación (balance de déficit y excedente, 30 días, seis ciclos de estabilidad) pero no los límites. Sin pruebas, los fallos produjeron 4,4 mm de déficit y una humedad mínima de 0,1694; con pruebas y respaldo, déficit y drenaje fueron nulos.
5. Con este capítulo se cierra el Módulo 5 y el cuerpo del libro. Un nodo electrónico solo debe recibir el control de las válvulas cuando la ficha metrológica, la inyección de fallos y la marcha en paralelo estén documentadas. La integración de esa ficha en el *hardware* y en la telemetría corresponde al libro de IoT.
