# Capítulo 11 — Manufactura térmica, soldadura por reflujo, retrabajo manual y reacondicionamiento de polímeros sensores

**Módulo 4 — Buses de sensores, manufactura térmica y adquisición de señales de campo**

**Prerrequisitos:** integración eléctrica y digital del `BME280` y del `AHT20`, incluida la lectura compensada y la validación de tramas (Secciones 10.2.3 y 10.2.4).

**Fuentes primarias de este capítulo:**

- Bosch Sensortec (2018). *BME280 Handling, soldering & mounting instructions* (`BST-BME280-HS006-00`, rev. 1.8, mayo 2018). Archivo: `fuentes/BME280_Handling_Soldering.pdf` (**F04**), secciones 3 y 5 (pp. 7–21).
- Bosch Sensortec (2024). *BME280 data sheet* (portada `BST-BME280-DS001-24`, rev. 1.24, febrero 2024). Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), Tablas 2 y 3 y secciones 7.8–7.9 (pp. 9, 11, 45 y 46).
- Aosong Electronics / ASAIR (2020). *AHT20 Product Manual* (versión V1.1, abril 2020). Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), Tabla 1 (p. 2) y secciones 2.1 a 2.6 (pp. 4–6).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tabla 5-13 (p. 69).
- Espressif Systems (2026). *ESP32-S3-WROOM-1 & WROOM-1U Datasheet* (versión 1.8). Archivo: `fuentes/ESP32_S3_WROOM_1_Datasheet.pdf` (**F09**), sección 12 (p. 47).
- Microchip Technology (2023). *AN233 Solder Reflow Recommendation* (`DS00000233E`). Archivo: `fuentes/Microchip_AN233_Solder_Reflow_JSTD020F.pdf` (**F14**), Tablas 1-1 a 1-3 (p. 3) y secciones 2 y 3 (pp. 4–6).

El texto de la norma IPC/JEDEC J-STD-020 no forma parte de las fuentes de esta obra. Toda cifra atribuida en este capítulo a la edición J-STD-020F procede de **F14**, que declara que su figura y sus tablas "se basan en" dicha edición (**F14**, p. 3). No se le atribuye a la norma ningún requisito que no figure en **F14**.

---

## 11.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Contrastar** los límites de reflujo del `BME280`, del `AHT20`, del módulo `ESP32-S3-WROOM-1` y del perfil de clasificación reproducido en **F14**, distinguiendo clasificación de componente, calificación de fiabilidad y receta de proceso, e identificando la revisión normativa que cita cada documento. Se verifica con las preguntas A1 y A2.
2. **Calcular** a partir de un registro de termopar las rampas, el tiempo de precalentamiento, el tiempo sobre líquidus $t_L$, el tiempo cercano al pico $t_P$ y el margen de temperatura pico, y decidir de forma reproducible si un perfil cumple la intersección de especificaciones. Se verifica en la sección 11.3.2 y con los problemas B1 a B3.
3. **Auditar** el presupuesto de pasadas térmicas, la vida en planta por sensibilidad a la humedad y las restricciones de limpieza, recubrimiento y contacto químico de una placa mixta. Se verifica con la pregunta A3.
4. **Explicar** lo que las fuentes establecen, y lo que no establecen, sobre la deriva de *offset* tras la soldadura y la desoldadura manual, y cuantificar su efecto barométrico. Se verifica con la pregunta A4 y el problema B4.
5. **Seleccionar y ejecutar** un procedimiento de reacondicionamiento compatible con todos los sensores presentes y liberar cada unidad con un criterio de aceptación que incluya la incertidumbre. Se verifica en el caso de estudio 11.5, la pregunta A5 y el problema B5.

### Alcance técnico

- **Incluye:** perfiles de reflujo sin plomo, métricas calculadas sobre registros térmicos, manejo y almacenamiento, retrabajo, reacondicionamiento de los elementos de humedad, trazabilidad en firmware y aceptación metrológica de fin de línea.
- **No incluye:** el diseño de huellas y el trazado de la PCB (Sección 3.2.3), la compensación numérica de los sensores (Secciones 10.2.3 y 10.2.4), ni la arquitectura completa del banco de fin de línea (Secciones 15.2 y 15.3).
- **Límite de validez:** los perfiles y datos de errores de las secciones 11.3 y 11.5 son sintéticos e ilustrativos. Un perfil de producción se valida con termopares sobre la placa real y con las especificaciones vigentes del lote comprado, de la pasta y del horno.

---

## 11.2 Fundamento físico, matemático y normativo

### 11.2.1 Qué documento manda y qué revisión cita cada uno

En una misma placa conviven componentes cuyos fabricantes redactaron sus hojas en años distintos y contra ediciones distintas de la norma de clasificación. La Tabla 11.1 recoge literalmente la referencia que hace cada fuente.

**Tabla 11.1 — Referencias normativas declaradas por cada fuente.**

| Fuente | Fecha del documento | Referencia normativa declarada | Dónde |
|---|---|---|---|
| **F04** (`BME280`, manejo) | mayo 2018 | J-STD-020**C** y J-STD-033A; MSL 1 | p. 7, sección 3.1 |
| **F03** (`BME280`, hoja técnica) | febrero 2024 (portada) | J-STD-020**C** y J-STD-033A; nivel JEDEC 1 | p. 45, sección 7.8 |
| **F05** (`AHT20`) | abril 2020 | J-STD-020**D** para soldadura; J-STD-020 sin edición para MSL 1 | p. 4, secciones 2.1 y 2.2 |
| **F14** (AN233) | 2023 | Tablas basadas en J-STD-020**F** | p. 3 |
| **F07** (SoC `ESP32-S3`) | marzo 2026 | J-STD-020, JESD47 y JESD22-A113, sin edición | p. 69, Tabla 5-13 |

De esta tabla se desprende una regla de trabajo, que es criterio editorial de este libro: **el límite que protege la garantía y la calibración de un componente es el que publica su fabricante**; el perfil de **F14** sirve como referencia común de la industria, pero no sustituye ni amplía ese límite. Que el fabricante de un sensor cite la edición C o D no autoriza a suponer que sus cifras coinciden con las de la edición F, ni que difieran: solo puede afirmarse lo que cada documento imprime.

Conviene separar además tres objetos que suelen confundirse:

1. **Perfil de clasificación:** condiciones de reflujo con las que se clasifica un encapsulado. La Tabla 1-1 de **F14** se titula *JEDEC Classification Profiles*.
2. **Preacondicionamiento de calificación:** secuencia aplicada a muestras antes de ensayos de fiabilidad. Para el SoC, la Tabla 5-13 de **F07** (p. 69) indica horneado de 24 horas a 125 °C, absorción de humedad de nivel 3 (192 horas a 30 °C y 60 % HR) y reflujo infrarrojo de 260 + 0 °C durante 20 segundos, tres veces. Describe un ensayo sobre el circuito integrado; **no autoriza** tres reflujos sobre el módulo ni hornear a 125 °C una placa ensamblada.
3. **Receta de proceso:** consignas de horno y velocidad de cinta que producen en las uniones el perfil deseado. **F14** advierte que el espesor de la placa, su tamaño, el tipo de encapsulado y el equipo pueden modificar el tiempo total del perfil (p. 6).

Si el diseño usa el módulo `ESP32-S3-WROOM-1`, la especificación de montaje aplicable al módulo es la sección 12 de **F09** (p. 47), no la Tabla 5-13 del SoC.

### 11.2.2 Magnitudes de un perfil térmico

Sea un registro de termopar formado por pares $(t_i, T_i)$ con $i = 0,\dots,n$. La rampa del intervalo $i$ es:

$$
r_i = \frac{T_{i+1} - T_i}{t_{i+1} - t_i}
\tag{11.1}
$$

donde $r_i$ es la rampa en °C/s (positiva al calentar), $T_i$ la temperatura medida en la muestra $i$ en °C y $t_i$ su instante en s. Las fuentes no definen la rampa sobre el mismo intervalo: **F04** (p. 9) limita la rampa **media** de $T_{s,\max}$ a $T_P$, mientras que **F14** (p. 3) limita la rampa de $T_L$ a $T_P$ en subida y de $T_P$ a $T_L$ en bajada. Ninguna de las fuentes del capítulo fija la ventana de derivación para datos muestreados: `[VERIFICAR EN FUENTE: ventana temporal normalizada para calcular la rampa a partir de un registro de termopar]`. El script de este capítulo usa la pendiente máxima de cada tramo de una poligonal, un criterio más severo que la rampa media.

El tiempo acumulado por encima de un umbral $T^{*}$, suponiendo variación lineal entre muestras, es:

$$
t_{>T^{*}} = \sum_{i=0}^{n-1} (t_{i+1} - t_i)\,\phi_i, \qquad \phi_i = \begin{cases} 1, & \min(T_i, T_{i+1}) \ge T^{*} \\ 0, & \max(T_i, T_{i+1}) < T^{*} \\ \dfrac{\max(T_i, T_{i+1}) - T^{*}}{\lvert T_{i+1} - T_i \rvert}, & \text{en otro caso} \end{cases}
\tag{11.2}
$$

donde $\phi_i$ es la fracción adimensional del tramo $i$ que transcurre sobre el umbral. El tiempo sobre líquidus es $t_L = t_{>217}$ para la aleación sin plomo de las tablas, con $T_L = 217$ °C (**F04**, p. 9; **F14**, p. 3).

El tiempo cercano al pico tiene **dos definiciones distintas** según la fuente:

$$
t_P^{\text{F14}} = t_{>(T_C - 5)}, \qquad t_P^{\text{F04}} = t_{>(T_{\text{pk}} - 5)}
\tag{11.3}
$$

donde $T_C$ es la temperatura de clasificación del encapsulado (**F14**, Tabla 1-2), $T_{\text{pk}}$ es la temperatura pico realmente medida en el cuerpo del componente (**F04**, p. 9: "5 °C of actual Peak Temperature") y ambos tiempos están en s. El símbolo $T_P$ de la tabla de notación designa la temperatura pico de reflujo; $T_{\text{pk}}$ subraya aquí que se trata del valor medido. Con $T_C = 260$ °C y un pico medido de 245 °C, la primera definición da un tiempo nulo (el cuerpo nunca supera 255 °C) y la segunda cuenta el tiempo sobre 240 °C. Informar $t_P$ sin declarar la referencia hace el dato inútil.

**F04** precisa que sus temperaturas se refieren a la cara superior del encapsulado, medidas en la superficie del cuerpo (p. 9, nota 1). El termopar del `BME280` va, por tanto, sobre su cuerpo, sin obstruir ni contaminar el orificio de ventilación. El método de fijación sin contaminar un sensor que luego se vaya a entregar no consta en las fuentes; el criterio editorial es instrumentar una placa sacrificial.

### 11.2.3 Límites comparados

La Tabla 11.2 alinea las cinco especificaciones. Una celda vacía significa que el documento no fija ese parámetro, no que sea libre.

**Tabla 11.2 — Límites de reflujo sin plomo publicados.**

| Parámetro | **F14** clasificación (p. 3) | **F04** `BME280` (pp. 7, 9) | **F05** `AHT20` (p. 4) | **F09** módulo (p. 47) |
|---|---|---|---|---|
| Rampa de subida | 3 °C/s máx. ($T_L$ a $T_P$) | 3 °C/s máx., media ($T_{s,\max}$ a $T_P$) | menor de 5 °C/s | 1 a 3 °C/s (25 a 150 °C, 60 a 90 s) |
| Precalentamiento 150 a 200 °C | 60 a 120 s | 60 a 180 s |  | 60 a 120 s |
| $T_L$ | 217 °C | 217 °C | la figura imprime $T_L < 220$ °C | soldadura sobre 217 °C |
| $t_L$ | 60 a 150 s | 60 a 150 s | menor de 150 s | 60 a 90 s |
| Pico | no superar $T_C$; 260 °C si espesor menor de 1,6 mm | 260 °C | 260 °C máx.; recomienda 180 °C | 235 a 250 °C |
| Tiempo cercano al pico | 30 s dentro de 5 °C de $T_C$ | 20 a 40 s dentro de 5 °C del pico real | menor de 30 s | "peak time" 30 a 70 s |
| Rampa de bajada | 6 °C/s máx. | 6 °C/s máx. | menor de 5 °C/s | 5 a 1 °C/s bajo 180 °C |
| 25 °C hasta el pico | 8 min máx. | 8 min máx. |  |  |
| Número de reflujos |  | 3 máx. en total (p. 7) |  | un único reflujo |

Cinco observaciones sobre esta tabla condicionan el proceso:

1. **El módulo gobierna el pico.** Con `BME280` y `WROOM-1` en la misma pasada, el pico medido en el módulo no debe pasar de 250 °C, diez grados por debajo del límite del sensor.
2. **El precalentamiento difiere entre F04 y F14.** **F04** admite hasta 180 s y **F14** hasta 120 s. La tabla de **F04** lleva la marca `IPC-020c-5-1` en su figura, coherente con la edición C que cita. La intersección es 60 a 120 s.
3. **La recomendación de 180 °C del `AHT20` no es compatible con una pasta que funde a 217 °C.** **F05** afirma que el sensor cumple J-STD-020D, limita el contacto a menos de 30 s a un máximo de 260 °C y, a continuación, recomienda "low temperature 180 °C" (p. 4). No identifica la aleación: `[VERIFICAR EN DATASHEET: aleación y perfil completo de la recomendación de reflujo a 180 °C del AHT20]`. Con el módulo, cuyo perfil especifica SAC305 sobre 217 °C (**F09**, p. 47), esa recomendación no puede aplicarse en la misma pasada. Las salidas son soldar el `AHT20` dentro de sus límites máximos en la pasada común, asumiendo una rehidratación más larga, o ubicarlo en una placa hija con proceso propio.
4. **La definición de "peak time" del módulo es ambigua.** La Figura 12-1 de **F09** rotula "Peak time: 30–70 s" sin definir el umbral; el dibujo señala la banda entre 230 y 250 °C. `[VERIFICAR EN DATASHEET: umbral de temperatura que define el "peak time" de 30 a 70 s en la Figura 12-1 de F09]`. Si se refiriera a los 5 °C bajo el pico, su mínimo de 30 s chocaría con el "menor de 30 s" del `AHT20` y la intersección sería vacía. Si se refiere al tiempo sobre 230 °C, hay solución, como se muestra en 11.3.2. Hasta confirmarlo con el fabricante, esta última lectura es una **suposición declarada**.
5. **Fase de vapor excluida.** **F04** la prohíbe para el `BME280` (p. 8) y advierte de depósitos sobre el diafragma (p. 17).

El tiempo mínimo teórico de 25 °C al pico para el perfil combinado sale de encadenar la rampa más rápida admisible y el precalentamiento mínimo:

$$
t_{25P,\min} = t_{25\to150,\min} + t_{s,\min} + \frac{T_P - 200}{r_{\uparrow,\max}}
\tag{11.4}
$$

donde $t_{25P,\min}$ es el tiempo mínimo de 25 °C al pico en s, $t_{25\to150,\min} = 60$ s es el mínimo de la primera etapa del módulo (**F09**), $t_{s,\min} = 60$ s es el precalentamiento mínimo, $r_{\uparrow,\max} = 3$ °C/s es la rampa máxima y $T_P$ está en °C. Para $T_P = 245$ °C resulta $60 + 60 + 15 = 135$ s, holgado frente a los 480 s máximos de **F04** y **F14**.

### 11.2.4 Ventana de pico sobre una placa real

Una placa no tiene una sola temperatura: bajo el blindaje metálico del módulo y sobre un sensor aislado en una península de PCB las lecturas difieren. Si $U_{\text{TC}}$ es la incertidumbre expandida de la medida de termopar, el pico de **cada** punto instrumentado $j$ debe cumplir con banda de guarda:

$$
235 + U_{\text{TC}} \le T_{\text{pk},j} \le 250 - U_{\text{TC}}, \qquad \Delta T_{\text{adm}} = 15 - 2\,U_{\text{TC}}
\tag{11.5}
$$

donde $T_{\text{pk},j}$ es el pico medido en el punto $j$ en °C, $U_{\text{TC}}$ está en °C y $\Delta T_{\text{adm}}$ es la dispersión máxima admisible entre puntos, en °C. La Ecuación (11.5) aplica a los puntos del módulo; el límite superior es el que importa para el sensor si este admite 260 °C, y el inferior lo impone la unión del módulo. El valor de $U_{\text{TC}}$ debe obtenerse de la calibración de la cadena de medida: `[VERIFICAR EN FUENTE: exactitud del tipo de termopar y del registrador empleados]`.

### 11.2.5 Presupuesto de pasadas y vida en planta

El `BME280` soporta en total hasta tres ciclos de reflujo, y **F04** incluye en la cuenta el retrabajo: dos pasadas por montaje a doble cara más una de retrabajo (p. 7). La deriva de soldadura especificada es válida hasta esos tres ciclos. Con $N_{\text{col}}$ pasadas de montaje que el componente experimenta desde que se coloca y $N_{\text{ret}}$ reflujos de retrabajo:

$$
N_{\text{BME}} = N_{\text{col}} + N_{\text{ret}} \le 3, \qquad N_{\text{mod}} = 1
\tag{11.6}
$$

donde $N_{\text{BME}}$ y $N_{\text{mod}}$ son el número de pasadas acumuladas por el sensor y por el módulo. La condición sobre el módulo traduce "Solder the module in a single reflow" (**F09**, p. 47). En consecuencia, en una placa a doble cara el módulo se monta en la **última** pasada, y una soldadura defectuosa que exija volver a pasar la placa completa consume una segunda pasada que **F09** no contempla.

La sensibilidad a la humedad de los tres componentes tampoco coincide:

- `BME280`: MSL 1; el horneado **previo** a la soldadura no está permitido ni es necesario (**F04**, p. 8). Almacenamiento en bolsa original a 10 a 50 °C y 20 a 60 % HR (p. 16).
- `AHT20`: MSL 1 con uso recomendado dentro del año posterior a la entrega; almacenamiento a 10 a 50 °C (0 a 85 °C por tiempo limitado) y 20 a 60 % HR (**F05**, pp. 4–5).
- `ESP32-S3-WROOM-1`: MSL 3; tras abrir la bolsa barrera debe soldarse en un máximo de 168 horas a 25 ± 5 °C y 60 % HR, y en caso contrario hornearse (**F09**, p. 47).

La condición de vida en planta del módulo es:

$$
t_{\text{exp}} = t_{\text{reflujo}} - t_{\text{apertura}} \le 168\ \text{h}
\tag{11.7}
$$

donde $t_{\text{exp}}$ es el tiempo de exposición acumulado en h, y la desigualdad solo vale dentro de las condiciones ambientales citadas. La temperatura y duración del horneado de recuperación no figuran en **F09**: `[VERIFICAR EN FUENTE: condiciones de horneado de un módulo MSL 3 fuera de plazo según J-STD-033 o instrucción de Espressif]`. Cualquiera que sea, se aplica al módulo **antes de montarlo y por separado**: un horneado de la placa ya poblada o del carrete de sensores violaría la prohibición de **F04**.

### 11.2.6 Dos fenómenos distintos detrás del "offset"

**Desplazamiento mecánico congelado.** **F04** afirma que el proceso de soldadura puede producir un desplazamiento de *offset* cuyo origen físico "no es el envejecimiento del material sino la histéresis mecánica congelada por el ciclo térmico de soldadura", y que la desoldadura manual puede producir un desplazamiento adicional, **especialmente** si se superan 260 °C y 40 s (p. 7). La altura de soldadura $h_{\text{solder}} \ge 50\ \mu$m es el requisito de desacoplo mecánico entre sensor y placa (pp. 7 y 19). La hoja técnica cuantifica la deriva de soldadura de la presión entre $-0{,}5$ y $+2{,}0$ hPa con esa altura mínima (**F03**, Tabla 3, p. 11).

Tres matices evitan sobreinterpretar el texto:

- "Especialmente si" no significa que por debajo de 260 °C y 40 s la desoldadura manual sea inocua.
- **F04** no declara ese desplazamiento reversible ni irreversible, y no atribuye a la desoldadura manual una degradación del polímero. La condición de "permanente" aplicada a la deriva por retrabajo queda sin respaldo documental: `[VERIFICAR EN FUENTE: reversibilidad del offset inducido por desoldadura manual y su magnitud por magnitud medida]`.
- El daño que **F04** sí califica de muy probablemente permanente sobre las lecturas es el químico: tolueno, acetona, etanol, cetonas, isopropanol y otros afectan a la lectura de humedad, y ácidos y bases pueden dañar el sensor de forma permanente (p. 16). Muchos de ellos aparecen en limpiadores de retrabajo, adhesivos y epoxis.

La sensibilidad barométrica de una deriva de presión se estima con los dos valores equivalentes del coeficiente térmico de *offset* impresos en **F03** (Tabla 3, p. 11), $\pm 1{,}5$ Pa/K y $\pm 12{,}6$ cm/K, cuyo cociente es 8,4 cm/Pa:

$$
\Delta z \approx \Delta P \cdot \frac{12{,}6}{1{,}5}
\tag{11.8}
$$

donde $\Delta z$ es el error de altitud aparente en cm y $\Delta P$ la deriva de presión en Pa. Es una linealización en torno a las condiciones de la tabla. La deriva máxima de $+2{,}0$ hPa equivale a unos 16,8 m de magnitud; la mínima de $-0{,}5$ hPa, a unos 4,2 m. El signo del error de altitud aparente es opuesto al de la presión; la Ecuación (11.8) se usa aquí en valor absoluto.

**Desplazamiento de humedad por el estado del polímero.** Tras exposiciones fuera de los límites de la hoja técnica, por ejemplo el reflujo, el sensor de humedad del `BME280` puede presentar un *offset* adicional y el reacondicionamiento es obligatorio para restaurar el estado de calibración (**F04**, p. 8; **F03**, p. 46). La nota al pie de la Tabla 2 de **F03** (p. 9) describe la degradación como temporal y "recomienda" el reacondicionamiento remitiendo a la sección 7.8; la sección 7.9 lo declara obligatorio. Ante la discrepancia de redacción, este libro aplica el criterio más estricto. **F05** atribuye la deriva del `AHT20` tras el reflujo a la falta de rehidratación del polímero (p. 4).

El error de humedad de una unidad frente a un patrón es:

$$
e_{RH} = RH_{\text{ind}} - RH_{\text{ref}}
\tag{11.9}
$$

donde $e_{RH}$ es el error en % HR, $RH_{\text{ind}}$ la humedad compensada que indica el sensor y $RH_{\text{ref}}$ la del patrón, ambas a la misma temperatura. **F05** subraya que la comparación exige que el sensor y la referencia estén a la misma temperatura (p. 5).

Para **vigilar** la recuperación en un lote propio puede ajustarse el modelo empírico:

$$
\bar{e}_{RH}(t) = e_{\infty} + (e_0 - e_{\infty})\,\exp\!\left(-\frac{t}{\tau_h}\right)
\tag{11.10}
$$

donde $\bar{e}_{RH}(t)$ es el error medio del lote en % HR al cabo de un tiempo $t$ en h, $e_0$ el error medio inicial, $e_{\infty}$ el error asintótico y $\tau_h$ la constante de tiempo aparente de rehidratación en h. **Este modelo no procede de ningún fabricante.** Es una hipótesis de ajuste que se valida con los residuos de cada proceso y nunca autoriza a acortar un tiempo mínimo documentado. El tiempo para que el término transitorio baje de un residuo tolerado $\varepsilon_h$ es:

$$
t_{\varepsilon} = \tau_h \ln\!\left(\frac{\lvert e_0 - e_{\infty} \rvert}{\varepsilon_h}\right), \qquad \varepsilon_h < \lvert e_0 - e_{\infty} \rvert
\tag{11.11}
$$

donde $t_{\varepsilon}$ está en h y $\varepsilon_h$ en % HR.

### 11.2.7 Criterio de aceptación con incertidumbre

La incertidumbre típica combinada de un error medido con un patrón, para componentes independientes, es:

$$
u_c = \sqrt{u_{\text{ref}}^2 + u_{\text{rep}}^2 + u_{\text{res}}^2}, \qquad U_{95} = 2\,u_c
\tag{11.12}
$$

donde $u_{\text{ref}}$ es la del patrón, incluida la uniformidad de la cámara, $u_{\text{rep}}$ la de repetibilidad, $u_{\text{res}}$ la de resolución (distribución rectangular: resolución dividida por $\sqrt{12}$), todas en % HR, y $U_{95}$ la expandida con factor de cobertura 2. Para declarar conforme la unidad $i$ frente a un límite de error admisible $e_{\text{adm}}$ se exige:

$$
\lvert e_{RH,i} \rvert + U_{95} \le e_{\text{adm}}
\tag{11.13}
$$

donde $e_{RH,i}$ es el error medido de la unidad $i$ y $e_{\text{adm}}$ lo fija el diseñador del producto, ambos en % HR. Como orientación, la exactitud publicada es de ±3 % HR entre 20 y 80 % HR a 25 °C incluyendo histéresis para el `BME280` (**F03**, Tabla 2, p. 9), y de ±2 % HR típica para el `AHT20`, excluidas histéresis y no linealidad (**F05**, Tabla 1 y nota 1, p. 2). Las dos cifras no son comparables entre sí ni son límites de aceptación de fábrica.

---

## 11.3 Implementación práctica paso a paso

### 11.3.1 Secuencia de montaje de una placa mixta

La siguiente lista consolida las instrucciones de manejo. Los puntos marcados como criterio editorial no son requisitos de fabricante.

1. **Recepción:** conservar sensores en su bolsa ESD sellada dentro de 10 a 50 °C y 20 a 60 % HR; registrar lote y fecha (**F04**, p. 16; **F05**, p. 5). Evitar adhesivos volátiles, espumas y disolventes en la zona de producción (**F05**, p. 5).
2. **Módulo:** registrar la hora de apertura de la bolsa barrera y programar el montaje dentro de las 168 horas (**F09**, p. 47).
3. **Pasta y plantilla:** para el `AHT20`, pasta de tipo 3 sin limpieza, plantilla de acero cortada por láser de 0,125 mm recomendada, cobertura del 70 al 90 % en el pad central y purga de nitrógeno en reflujo (**F05**, p. 4). Para el `BME280`, evitar exceso de pasta y garantizar al menos 50 $\mu$m de altura tras reflujo (**F04**, p. 7). La compatibilidad de una única plantilla con ambos requisitos y con el módulo se comprueba en la placa: `[VERIFICAR EN FUENTE: apertura y espesor de plantilla recomendados por Bosch para el BME280]`.
4. **Protección del orificio:** **F04** recomienda cubrir el orificio del `BME280` durante el procesado, por ejemplo con cinta de Kapton durante montaje, limpieza y soldadura, y no lavar la placa sin protección del orificio (p. 16). Debe verificarse que el material y su adhesivo soporten el perfil sin liberar contaminantes.
5. **Orden de pasadas:** componentes pasivos y de gran tolerancia en la primera cara; módulo y sensores en la última (Ecuación 11.6, criterio editorial para los sensores).
6. **Perfil:** validar con termopares según 11.3.2. Sin fase de vapor (**F04**, p. 8).
7. **Después del reflujo:** sin lavado (**F05**, p. 4; **F04**, p. 16), sin *underfill* ni materiales extraños bajo el `BME280` (p. 20), sin resina que cubra total o parcialmente el sensor (pp. 15 y 19) y con 0,1 mm de holgura mínima sobre la tapa (p. 15). Sin soldadura ni limpieza por ultrasonidos cerca del módulo (**F09**, p. 48); para el `BME280`, la soldadura ultrasónica puede dañar el sensor de presión (**F04**, p. 17).
8. **Reacondicionamiento y verificación:** según 11.3.4, antes de cualquier calibración o ensayo de humedad.
9. **Encapsulado final:** **F05** recomienda dar salida a los gases de resinas y pegamentos mediante ensamblaje final en lugar ventilado o 24 horas en un ambiente a más de 50 °C antes de envasar (p. 6).

El recubrimiento conforme plantea un conflicto aparente. **F05** (p. 4) sugiere sellar pads y PCB, por ejemplo con recubrimiento conforme, cuando haya gases corrosivos con condensación. **F04** advierte de que los recubrimientos de baja viscosidad pueden entrar por el orificio y dañar el sensor (p. 15). La lectura compatible, que es criterio editorial, es una aplicación selectiva con máscara que no toque ninguna abertura sensora y que no deposite material de forma asimétrica sobre el encapsulado, seguida del desgasificado.

### 11.3.2 Validación numérica del perfil

El script evalúa dos perfiles **sintéticos e ilustrativos**, descritos como poligonales, contra los límites de la Tabla 11.2. El perfil A busca la intersección de las cuatro especificaciones con un pico de 245 °C; el perfil B representa una receta orientada al límite del sensor, con pico de 260 °C. El script comprueba las reglas que puede evaluar sin ambigüedad: no evalúa el "peak time" del módulo, cuyo umbral está pendiente, aunque imprime el tiempo sobre 230 °C. Tampoco evalúa el $t_P$ de **F14**, referido a $T_C$ (en el perfil A el cuerpo no llega a 255 °C), el límite de $T_L$ de la figura de **F05** ni la rampa de enfriamiento mínima de 1 °C/s de **F09**.

```python
# Validador de perfiles de reflujo (poligonales ILUSTRATIVOS, no medidos)
def cruces(p, u):
    """Primer y ultimo instante en que la poligonal esta en u grados o por encima."""
    ts = []
    for (t0, a), (t1, b) in zip(p, p[1:]):
        if a >= u:
            ts.append(t0)
        if b >= u:
            ts.append(t1)
        if (a - u) * (b - u) < 0:
            ts.append(t0 + (u - a) * (t1 - t0) / (b - a))
    return (min(ts), max(ts)) if ts else (0.0, 0.0)

def tiempo_sobre(p, u):
    a, b = cruces(p, u)
    return b - a

def metricas(p):
    Tpk = max(T for _, T in p)
    tpk = next(t for t, T in p if T == Tpk)
    pend = [((t0, a), (t1, b), (b - a) / (t1 - t0)) for (t0, a), (t1, b) in zip(p, p[1:])]
    sube = max(r for _, _, r in pend)
    baja = max(-r for _, _, r in pend)
    t150 = cruces(p, 150)[0]
    t200 = cruces(p, 200)[0]
    return dict(Tpk=Tpk, sube=sube, baja=baja, ts=t200 - t150,
                tL=tiempo_sobre(p, 217), tp=tiempo_sobre(p, Tpk - 5),
                t230=tiempo_sobre(p, 230), t25=tpk - p[0][0])

# (metrica, minimo, maximo) tomados de F14 T.1-1/1-2, F04 p.9, F05 p.4, F09 p.47
LIM = {
    "F14": [("Tpk", None, 260), ("sube", None, 3), ("baja", None, 6),
            ("ts", 60, 120), ("tL", 60, 150), ("t25", None, 480)],
    "F04": [("Tpk", None, 260), ("sube", None, 3), ("baja", None, 6),
            ("ts", 60, 180), ("tL", 60, 150), ("tp", 20, 40), ("t25", None, 480)],
    "F05": [("Tpk", None, 260), ("sube", None, 5), ("baja", None, 5),
            ("tL", None, 150), ("tp", None, 30)],
    "F09": [("Tpk", 235, 250), ("sube", None, 3), ("baja", None, 5),
            ("ts", 60, 120), ("tL", 60, 90)],
}

def violaciones(p, doc):
    m = metricas(p)
    out = []
    for k, lo, hi in LIM[doc]:
        v = m[k]
        # F05 expresa limites estrictos ("<"): se exige desigualdad estricta
        estricto = doc == "F05" and k != "Tpk"
        if lo is not None and v < lo - 1e-9:
            out.append(k)
        if hi is not None and (v > hi + 1e-9 or (estricto and v >= hi)):
            out.append(k)
    return out

A = [(0, 25), (70, 150), (165, 200), (176, 217), (192, 235), (197, 240),
     (207, 245), (209, 245), (219, 240), (242, 217), (260, 180), (295, 100), (370, 25)]
B = [(0, 25), (90, 150), (180, 200), (192, 217), (222, 255), (232, 260),
     (234, 260), (244, 255), (262, 217), (280, 180), (320, 100), (395, 25)]

for nombre, p in (("A", A), ("B", B)):
    m = metricas(p)
    print(nombre, {k: round(v, 2) for k, v in m.items()})
    for d in LIM:
        print("  ", d, violaciones(p, d) or "cumple")

assert all(not violaciones(A, d) for d in LIM)
assert violaciones(B, "F14") == [] and violaciones(B, "F04") == []
assert violaciones(B, "F05") == [] and violaciones(B, "F09") == ["Tpk"]
mA, mB = metricas(A), metricas(B)
assert abs(mA["ts"] - 95) < 1e-9 and abs(mA["tL"] - 66) < 1e-9 and abs(mA["tp"] - 22) < 1e-9
assert 40 < mA["t230"] < 43 and mA["t25"] == 207
assert abs(mB["tp"] - 22) < 1e-9
```

Resultados que imprime el script:

**Tabla 11.3 — Métricas de los perfiles ilustrativos.**

| Métrica | Perfil A | Perfil B |
|---|---|---|
| Pico $T_{\text{pk}}$ | 245 °C | 260 °C |
| Pendiente máxima de subida | 1,79 °C/s | 1,42 °C/s |
| Pendiente máxima de bajada | 2,29 °C/s | 2,11 °C/s |
| Precalentamiento 150 a 200 °C | 95 s | 90 s |
| $t_L$ sobre 217 °C | 66 s | 70 s |
| $t_P$ dentro de 5 °C del pico | 22 s | 22 s |
| Tiempo sobre 230 °C | 41,44 s | 53,58 s |
| 25 °C hasta el primer instante de pico | 207 s | 232 s |
| Incumplimientos evaluados | ninguno | solo el pico del módulo (**F09**) |

El perfil B satisface los límites evaluados de **F04**, **F05** y **F14** y, aun así, es inaceptable para la placa mixta. Un validador que solo conozca el sensor más delicado aprobaría un proceso que excede en 10 °C el pico del módulo. El perfil A deja 5 °C hasta el techo del módulo y 10 °C sobre su suelo: con la Ecuación (11.5), un $U_{\text{TC}} = 3$ °C permite picos medidos entre 238 y 247 °C, es decir, una dispersión de 9 °C.

El perfil A tiene $t_L = 66$ s, a 6 s del mínimo de 60 s común a las tres fuentes que lo fijan. El margen es menor que la variación que puede introducir el cambio de masa térmica entre variantes de placa, por lo que se debe revalidar ante cambios de blindaje, panelización o carga del horno.

### 11.3.3 Retrabajo manual

**F14** no trata el retrabajo manual y **F04** no publica un procedimiento de soldadura o desoldadura con cautín o aire caliente; solo advierte del desplazamiento adicional y de los valores de 260 °C y 40 s. **F05** limita el contacto a menos de 30 s a 260 °C en el contexto de la soldadura (p. 4). Por tanto: `[VERIFICAR EN DATASHEET: procedimiento de retrabajo manual autorizado para BME280 y AHT20, incluida temperatura de boquilla, tiempo y número de intentos]`.

El siguiente procedimiento es **criterio editorial conservador**, no una instrucción de fabricante:

1. Registrar la unidad como retrabajada antes de aplicar calor; el estado de liberación queda anulado.
2. No reutilizar un sensor desoldado. Retirar y sustituir, porque no existe en las fuentes un criterio que lo rehabilite.
3. No confundir la temperatura de consigna de la herramienta con la del encapsulado: medir sobre un cupón instrumentado y fijar la receta para que el cuerpo no supere 260 °C ni 30 s a esa temperatura cuando haya un `AHT20`, o 40 s con solo `BME280`. Estos números son techos, no objetivos.
4. Proteger orificios y no usar disolventes ni limpiadores junto a las aberturas sensoras (**F04**, p. 16).
5. Cuando el retrabajo afecte a otro componente, calcular el calentamiento que reciben los sensores y el módulo vecinos. Si alguno alcanza el líquidus, contarlo como reflujo en la Ecuación (11.6). Las fuentes no definen cuándo un calentamiento local cuenta como ciclo: `[VERIFICAR EN FUENTE: criterio para contabilizar un retrabajo local como ciclo de reflujo]`.
6. Repetir reacondicionamiento y verificación completos.

### 11.3.4 Selección del reacondicionamiento

**Tabla 11.4 — Procedimientos publicados.**

| Clave | Sensor y fuente | Etapas | Condición de uso | Duración mínima sumada |
|---|---|---|---|---|
| B-70 | `BME280`; **F04**, p. 8 | 120 °C y menos de 5 % HR, 2 h; 70 °C y 75 % HR, 6 h; reposo 1 h a temperatura ambiente | tras exceder límites | 9 h |
| B-25 | `BME280`; **F04**, p. 8 | 120 °C y menos de 5 % HR, 2 h; 25 °C y 75 % HR, 24 h; reposo 1 h | tras exceder límites | 27 h |
| B-AMB | `BME280`; **F04**, p. 8 | sin horneado; unos 25 °C y más de 40 % HR, más de 5 días | **solo** tras reflujo | más de 120 h |
| A-POST | `AHT20`; **F05**, p. 4 | más de 75 % HR durante al menos 12 h (temperatura no indicada en esa nota) | tras reflujo | 12 h |
| A-AMB | `AHT20`; **F05**, p. 4 | ambiente natural con más de 40 % HR, más de 5 días | tras reflujo | más de 120 h |
| A-REC | `AHT20`; **F05**, p. 5 | 10 h a 80 a 85 °C con más de 75 % HR; después 12 h a 20 a 30 °C con más de 75 % HR | condiciones extremas o vapores químicos | 22 h |

La hoja técnica **F03** (p. 46) repite B-70, B-25 y B-AMB pero **omite el reposo de una hora** que sí figura en **F04**; se aplica el reposo. En A-REC, **F05** llama "secado" a una etapa con más de 75 % HR. Se transcribe como está impresa y se señala la incoherencia terminológica: `[VERIFICAR EN DATASHEET: humedad de la etapa de secado de la recuperación del AHT20]`. **F05** indica que el 75 % HR puede generarse con una solución saturada de NaCl (p. 5, nota al pie); la dependencia de ese valor con la temperatura y su incertidumbre no figuran allí.

La compatibilidad entre sensores es la restricción decisiva:

- El horneado a 120 °C de B-70 y B-25 queda **fuera** del intervalo de almacenamiento limitado del `AHT20` (0 a 85 °C; **F05**, p. 5). Una placa que lleve ambos sensores **no** puede hornearse según **F04**.
- Tras el reflujo, B-AMB y A-AMB se satisfacen simultáneamente: unos 25 °C, más de 40 % HR y más de 5 días. Es la única receta documentada por ambos fabricantes que se cumple sin extrapolar.
- Acortar a 24 horas con 75 % HR a 25 °C satisface A-POST, pero para el `BME280` esa etapa solo está documentada **después de** un horneado; no equivale a B-25.
- Tras un retrabajo **manual** de una placa mixta no hay combinación documentada: B-AMB está limitada a "solo tras reflujo" y las otras dos exigen 120 °C. La decisión de ingeniería defendible es sustituir el conjunto o separar físicamente los sensores (placa hija), y consultar a ambos fabricantes: `[VERIFICAR EN FUENTE: reacondicionamiento tras retrabajo manual de una placa con BME280 y AHT20]`.

Antes de aplicar B-70 o B-25 a una placa que solo tenga `BME280`, compruebe que **todos** los demás elementos de la placa, batería incluida, admiten 120 °C durante 2 horas. Una batería montada es motivo de exclusión.

### 11.3.5 Trazabilidad en código

El módulo C siguiente expresa las reglas como una máquina de estados sin dependencias de ESP-IDF, utilizable en el sistema de la línea o en un nodo. Suposiciones: la fuente de tiempo es persistente y monótona; el registro se guarda y autentica fuera del módulo (Secciones 4.2.2 y 4.3.1); el llamante aporta el error medido. Modos de fallo: un reloj retrocedido se rechaza, pero un reloj adelantado haría liberar unidades antes de tiempo; si el registro se pierde, la unidad debe volver a estado pendiente, nunca a liberado; el código no puede comprobar la humedad ni la temperatura reales de la cámara.

```c
/* Trazabilidad de montaje y reacondicionamiento. C11 puro, sin ESP-IDF.
 * Suposiciones: el tiempo se recibe en segundos desde una fuente monotona y
 * persistente (servidor de la linea), no desde el contador de arranque del nodo;
 * la persistencia y la autenticacion del registro son responsabilidad del llamante.
 */
#include <stdbool.h>
#include <stdint.h>

#define H_S 3600u
#define MAX_PASADAS_BME 3u /* F04 s.3.2 */
#define MAX_PASADAS_MOD 1u /* F09 s.12.3 */

typedef enum { TRZ_PENDIENTE, TRZ_EN_PROCESO, TRZ_LIBERADO, TRZ_RECHAZADO } trz_estado_t;
typedef enum {
    PROC_NINGUNO,
    PROC_HORNO_70C,  /* 120 C 2 h + 70 C 75 % 6 h + 1 h reposo (F04 s.3.3) */
    PROC_HORNO_25C,  /* 120 C 2 h + 25 C 75 % 24 h + 1 h reposo (F04 s.3.3) */
    PROC_AMBIENTE    /* ~25 C, >40 % HR, >5 d; solo tras reflujo (F04, F05) */
} trz_proc_t;
typedef enum { TRZ_OK, TRZ_E_ARG, TRZ_E_PASADAS, TRZ_E_INCOMPATIBLE, TRZ_E_PRONTO } trz_err_t;

typedef struct {
    uint8_t pasadas_bme;
    uint8_t pasadas_modulo;
    bool lleva_aht20;
    bool retrabajo_manual; /* marca persistente: hubo retrabajo manual */
    trz_estado_t estado;
    trz_proc_t proc;
    uint32_t inicio_s;
} trz_registro_t;

static uint8_t sumar_saturado(uint8_t v) { return v < UINT8_MAX ? (uint8_t)(v + 1u) : v; }

trz_err_t trz_reflujo(trz_registro_t *r, bool afecta_bme, bool afecta_modulo)
{
    if (r == 0) return TRZ_E_ARG;
    if (afecta_bme) r->pasadas_bme = sumar_saturado(r->pasadas_bme);
    if (afecta_modulo) r->pasadas_modulo = sumar_saturado(r->pasadas_modulo);
    /* Todo calentamiento invalida una liberacion anterior. */
    r->proc = PROC_NINGUNO;
    if (r->pasadas_bme > MAX_PASADAS_BME || r->pasadas_modulo > MAX_PASADAS_MOD) {
        r->estado = TRZ_RECHAZADO;
        return TRZ_E_PASADAS;
    }
    if (r->estado != TRZ_RECHAZADO) r->estado = TRZ_PENDIENTE;
    return TRZ_OK;
}

trz_err_t trz_retrabajo_manual(trz_registro_t *r)
{
    if (r == 0) return TRZ_E_ARG;
    r->retrabajo_manual = true;
    r->proc = PROC_NINGUNO;
    if (r->estado != TRZ_RECHAZADO) r->estado = TRZ_PENDIENTE;
    return TRZ_OK;
}

static uint32_t duracion_minima_s(trz_proc_t p)
{
    switch (p) {
    case PROC_HORNO_70C: return (2u + 6u + 1u) * H_S;
    case PROC_HORNO_25C: return (2u + 24u + 1u) * H_S;
    case PROC_AMBIENTE:  return 5u * 24u * H_S + 1u; /* "mas de" 5 dias */
    default:             return UINT32_MAX;
    }
}

trz_err_t trz_iniciar(trz_registro_t *r, trz_proc_t p, uint32_t ahora_s)
{
    if (r == 0 || p == PROC_NINGUNO || p > PROC_AMBIENTE) return TRZ_E_ARG;
    if (r->estado != TRZ_PENDIENTE) return TRZ_E_ARG;
    /* 120 C supera los rangos de F05: nunca hornear una placa con AHT20. */
    if (r->lleva_aht20 && p != PROC_AMBIENTE) return TRZ_E_INCOMPATIBLE;
    /* La via sin horneado solo esta documentada "after solder reflow only". */
    if (r->retrabajo_manual && p == PROC_AMBIENTE) return TRZ_E_INCOMPATIBLE;
    r->proc = p;
    r->inicio_s = ahora_s;
    r->estado = TRZ_EN_PROCESO;
    return TRZ_OK;
}

/* error_mpct y u95_mpct en milesimas de % HR respecto del patron. */
trz_err_t trz_verificar(trz_registro_t *r, uint32_t ahora_s, int32_t error_mpct,
                        uint32_t u95_mpct, uint32_t limite_mpct)
{
    if (r == 0 || r->estado != TRZ_EN_PROCESO) return TRZ_E_ARG;
    if (ahora_s < r->inicio_s) return TRZ_E_ARG; /* reloj retrocedido */
    if (ahora_s - r->inicio_s < duracion_minima_s(r->proc)) return TRZ_E_PRONTO;
    int64_t abs_e = error_mpct < 0 ? -(int64_t)error_mpct : (int64_t)error_mpct;
    bool pasa = abs_e + (int64_t)u95_mpct <= (int64_t)limite_mpct;
    r->estado = pasa ? TRZ_LIBERADO : TRZ_RECHAZADO;
    return TRZ_OK;
}
```

Este módulo se compiló en el equipo de redacción con `gcc -std=c11 -Wall -Wextra -Wpedantic -Werror` y se ejercitó con casos de prueba propios (incompatibilidad de horneado, plazo estricto de más de cinco días, cuarto reflujo y segundo reflujo del módulo). No se compiló con la cadena de herramientas de ESP-IDF.

---

### 11.3.6 Erratas y discrepancias detectadas en las fuentes primarias

1. **Revisión de la hoja del `BME280` (F03):** la portada declara la revisión 1.24 (DS001-24), mientras que pies de página interiores indican BST-BME280-DS001-23, revisión 1.23.
2. **Carácter del reacondicionamiento (F03):** la nota de la p. 9 lo presenta como recomendado y remite a la sección 7.8; el procedimiento figura en la sección 7.9 (p. 46), que lo declara obligatorio. **F04** también lo declara obligatorio e incluye un reposo de una hora a temperatura ambiente.
3. **Referencia interna (F04, p. 21):** el texto remite a un apartado 7.1.7 que no aparece como encabezado en el documento.
4. **Tiempo en el pico (F04 frente a F14):** **F04** admite 260 °C durante 20 a 40 s; la Tabla 1-1 de **F14** fija 30 s dentro de 5 °C de la temperatura de clasificación para el perfil sin plomo. Las definiciones no son idénticas (Ec. 11.3).
5. **Nombre de la etapa de secado (F05):** la etapa rotulada *Drying* se prescribe a 80–85 °C con más de 75 % HR, es decir, en ambiente húmedo.


## 11.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 11.5 — Matriz de decisiones, fallos y mitigaciones.**

| Subsistema | Decisión incorrecta | Modo de fallo físico o lógico | Mitigación verificable |
|---|---|---|---|
| Perfil | Usar el pico de 260 °C del sensor en toda la placa | Módulo por encima de sus 250 °C | Intersección de especificaciones y Ecuación (11.5) en cada punto |
| Perfil | Programar 180 °C "por el AHT20" con pasta SAC | La pasta no alcanza líquidus (217 °C): uniones sin fundir | Resolver la aleación con el fabricante o usar placa hija |
| Medida térmica | Declarar $t_P$ sin referencia | Cumplimiento aparente según **F04** e incumplimiento según otra definición | Informar $T_{\text{pk}}$, $T_C$ y ambas definiciones de la Ecuación (11.3) |
| Pasadas | Montar el módulo en la primera cara | Segunda pasada del módulo | Módulo en la última pasada |
| Pasadas | Retrabajar sin contador | Cuarto ciclo del `BME280`; deriva fuera de la especificación | Registro por número de serie (Ecuación 11.6) |
| Humedad de carrete | Hornear los sensores antes de soldar "por precaución" | Contrario a **F04** | Prohibición en la hoja de ruta; hornear solo el módulo, separado |
| Limpieza | Lavar o limpiar con isopropanol junto al sensor | Deriva de humedad, daño muy probablemente permanente | Pasta sin limpieza, orificio cubierto |
| Mecánica | Resina o *underfill* en el `BME280`; sensor junto a tornillos | Tensión asimétrica y *offset* | Holgura de 0,1 mm, zona sin recubrimiento, distancia a anclajes (**F04**, pp. 15–21) |
| Reacondicionamiento | Hornear a 120 °C una placa con `AHT20` | Exposición fuera del intervalo del segundo sensor | Selección por compatibilidad; rechazo en código |
| Calibración | Calibrar o ensayar justo tras el reflujo | El ajuste absorbe un *offset* transitorio que luego desaparece y reaparece con signo contrario | Calibrar solo unidades liberadas |
| Aceptación | Comparar el error con el límite sin incertidumbre | Aceptación de unidades no demostradamente conformes | Banda de guarda de la Ecuación (11.13) |
| Presión | Corregir por software un *offset* barométrico medido recién soldado | Corrección obsoleta tras la estabilización | Medir tras el reacondicionamiento y reverificar; guardar la fecha |

El último punto merece una advertencia: la Ecuación (11.8) indica que una deriva de soldadura admisible según la hoja puede desplazar la altitud aparente más de 16 m. Si la aplicación usa presión absoluta, se necesita un ajuste de un punto contra un barómetro patrón después del montaje. **F04** no prescribe ese ajuste ni cuánto tarda en estabilizarse la presión: `[VERIFICAR EN FUENTE: tiempo de estabilización del offset de presión del BME280 tras la soldadura]`.

---

## 11.5 Caso de estudio cuantitativo: lote de 200 nodos con módulo, `BME280` y `AHT20`

### Planteamiento del problema

Todos los datos de producción y de error de este caso son **sintéticos e ilustrativos**; los límites son los de las fuentes.

Una línea monta 200 placas a doble cara con `ESP32-S3-WROOM-1`, `BME280` y `AHT20`. El plan original coloca los 24 nodos diarios con la bolsa de módulos abierta el primer día a las 00:00 h; el montaje de cada día se registra, de forma conservadora, a las 08:00 h. Un lote piloto de 12 placas se rehidrata en ambiente a unos 25 °C y más de 40 % HR, y se mide el error de humedad del `BME280` frente a un patrón con $u_{\text{ref}} = 0{,}60$ % HR, $u_{\text{rep}} = 0{,}20$ % HR y resolución de 0,008 % HR (**F03**, Tabla 2, p. 9). El límite de aceptación elegido para el producto es $e_{\text{adm}} = 3{,}0$ % HR.

### Resolución paso a paso

#### Paso 1 — Pasadas térmicas

Con módulo y sensores en la cara que se suelda al final, $N_{\text{mod}} = 1$ y $N_{\text{BME}} = 1$, con margen para dos reflujos de retrabajo del sensor. Si el `BME280` se colocara en la cara inferior, arrancaría con dos pasadas y solo admitiría una más. El módulo, en cambio, no admite ninguna pasada adicional según **F09**.

#### Paso 2 — Vida en planta

Se necesitan nueve días. El último módulo se suelda a las $8 \times 24 + 8 = 200$ h, fuera de las 168 h. Con montajes a las 8, 32, …, 152 h, entran en plazo siete días, es decir, 168 módulos. Los 32 restantes exigen conservar la bolsa sellada (apertura fraccionada), cambiar el plan o hornear según una instrucción verificada. La primera opción es la más simple.

#### Paso 3 — Efecto barométrico de la especificación

El intervalo de deriva de soldadura de $-0{,}5$ a $+2{,}0$ hPa corresponde en magnitud a 4,2 m y 16,8 m de altitud aparente (Ecuación 11.8).

#### Paso 4 — Seguimiento de la rehidratación

El error medio sintético pasa de $-4{,}62$ % HR a las 0 h a $-0{,}93$ % HR a las 120 h. El ajuste de la Ecuación (11.10) por búsqueda de $\tau_h$ y mínimos cuadrados lineales produce $\tau_h = 46{,}9$ h, $e_{\infty} = -0{,}616$ % HR, $e_0 = -4{,}619$ % HR y RMSE de 0,0075 % HR. A las 120 h queda un transitorio de 0,31 % HR. Para reducirlo bajo 0,50 % HR el modelo requiere 97,6 h; bajo 0,25 % HR, 130,1 h, **más que el mínimo documentado**. El plazo del fabricante es una condición necesaria; si el producto exige un residuo menor, la evidencia propia puede obligar a prolongarlo.

#### Paso 5 — Aceptación

Con la Ecuación (11.12), $u_c = 0{,}6325$ % HR y $U_{95} = 1{,}26$ % HR, de modo que el error indicado no puede exceder en valor absoluto 1,74 % HR. De las 12 unidades se rechaza la número 8, con $-2{,}31$ % HR. La media del lote es $-0{,}98$ % HR y la desviación típica muestral 0,49 % HR. Obsérvese que el patrón consume el 42 % del límite: mejorar el patrón rinde más que repetir lecturas.

#### Paso 6 — Qué habría ocurrido al medir demasiado pronto

Si las mismas unidades se hubieran evaluado a las 12 h, con el desplazamiento común del modelo ($-3{,}72$ frente a $-0{,}93$ % HR), las 12 habrían sido rechazadas. En la dirección opuesta, un firmware que "calibrara" a las 12 h sumando $+3{,}7$ % HR dejaría un sesgo de ese mismo orden con signo contrario una vez rehidratadas las unidades.

### Script reproducible del caso de estudio

```python
# Caso de estudio 11.5. DATOS SINTETICOS E ILUSTRATIVOS: no proceden de ensayo alguno.
import math

# 1) Presupuesto de pasadas de reflujo (F04 s.3.2: <=3; F09 s.12.3: modulo, 1)
def pasadas(lado_modulo, lado_bme, retrabajos):
    orden = ["inferior", "superior"]
    mod = len(orden) - orden.index(lado_modulo)
    bme = len(orden) - orden.index(lado_bme) + retrabajos
    return mod, bme

assert pasadas("superior", "superior", 0) == (1, 1)
assert pasadas("superior", "superior", 2) == (1, 3)
assert pasadas("superior", "inferior", 1) == (1, 3)
assert pasadas("superior", "inferior", 2)[1] > 3
assert pasadas("inferior", "superior", 0)[0] == 2

# 2) Vida en planta del modulo (F09 s.12.1: 168 h a 25+-5 C y 60 %RH)
apertura_h = 0.0
por_dia, horas_turno, total = 24, 24.0, 200
fin_dia = math.ceil(total / por_dia)
expuesto = (fin_dia - 1) * horas_turno + 8.0
print("dias:", fin_dia, "exposicion del ultimo modulo (h):", expuesto)
assert fin_dia == 9 and expuesto == 200.0
dentro = sum(por_dia for d in range(fin_dia) if d * horas_turno + 8.0 <= 168)
print("modulos montados dentro de plazo:", min(dentro, total))
assert dentro == 168

# 3) Deriva barometrica (F03 T.3: -0,5 a +2,0 hPa; 1,5 Pa/K = 12,6 cm/K)
cm_por_Pa = 12.6 / 1.5
for dP_hPa in (-0.5, 2.0):
    print("deriva", dP_hPa, "hPa ->", round(dP_hPa * 100 * cm_por_Pa / 100, 2), "m")
assert abs(200 * cm_por_Pa / 100 - 16.8) < 1e-9
assert abs(50 * cm_por_Pa / 100 - 4.2) < 1e-9

# 4) Rehidratacion ambiental: error medio de HR frente a referencia (SINTETICO)
t_h = [0, 12, 24, 48, 72, 96, 120]
e_med = [-4.62, -3.71, -3.02, -2.05, -1.49, -1.12, -0.93]

def ajuste(tau):
    x = [math.exp(-t / tau) for t in t_h]
    n = len(x); mx = sum(x) / n; my = sum(e_med) / n
    a = sum((u - mx) * (v - my) for u, v in zip(x, e_med)) / sum((u - mx) ** 2 for u in x)
    binf = my - a * mx
    sse = sum((v - binf - a * u) ** 2 for u, v in zip(x, e_med))
    return sse, binf, a

tau = min((k / 10 for k in range(100, 2001)), key=lambda v: ajuste(v)[0])
sse, binf, amp = ajuste(tau)
rmse = math.sqrt(sse / len(t_h))
print("tau=%.1f h  b_inf=%.3f  b0=%.3f  RMSE=%.4f" % (tau, binf, binf + amp, rmse))
e120 = binf + amp * math.exp(-120 / tau)
print("e(120 h)=%.3f  e(12 h)=%.3f" % (e120, binf + amp * math.exp(-12 / tau)))
assert rmse < 0.05

# 5) Liberacion con banda de guarda a las 120 h (SINTETICO, %RH)
errores = [-0.62, -1.10, -0.85, -0.40, -1.35, -0.95, -0.71, -2.31, -0.88, -1.02, -0.55, -0.97]
u_ref, u_rep, u_res = 0.60, 0.20, 0.008 / math.sqrt(12)
u_c = math.sqrt(u_ref**2 + u_rep**2 + u_res**2)
U95 = 2 * u_c
e_adm = 3.0
rech = [i + 1 for i, e in enumerate(errores) if abs(e) + U95 > e_adm]
n = len(errores); m = sum(errores) / n
s = math.sqrt(sum((e - m) ** 2 for e in errores) / (n - 1))
print("u_c=%.4f U95=%.4f limite util=%.4f" % (u_c, U95, e_adm - U95))
print("media=%.4f s=%.4f rechazadas=%s" % (m, s, rech))
assert rech == [8]
assert round(U95, 2) == 1.26 and round(e_adm - U95, 2) == 1.74
rech12 = sum(1 for e in errores if abs(e + (-3.71 - e120)) + U95 > e_adm)
print("rechazadas si se hubiera medido a las 12 h (desplazamiento comun):", rech12)
assert rech12 == 12

# 6) Tiempo hasta un residuo exponencial menor que eps (modelo ajustado, SINTETICO)
salto = abs(amp)
for eps in (0.50, 0.25):
    t_eps = tau * math.log(salto / eps)
    print("eps=%.2f -> %.1f h" % (eps, t_eps))
res120 = salto * math.exp(-120 / tau)
print("salto=%.3f residuo a 120 h=%.3f" % (salto, res120))
assert tau * math.log(salto / 0.25) > 120 and abs(res120 - 0.31) < 0.005
```

### Conclusiones del caso

1. Colocar módulo y sensores en la última pasada, y dimensionar la apertura de bolsas para que ningún módulo exceda 168 h.
2. Rehidratar la placa mixta con la receta común (unos 25 °C, más de 40 % HR, más de 5 días) y añadir tiempo si el seguimiento lo exige; no usar el horneado de 120 °C.
3. Liberar con banda de guarda y retener la unidad 8 para diagnóstico. Una repetición de la medida es admisible; promediar hasta que pase no lo es.
4. El resultado piloto describe este lote sintético. Un proceso real requiere su propio ajuste, con varios lotes y a más de una humedad de referencia.

---

## 11.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** Un proveedor afirma que su perfil "cumple J-STD-020" porque pasa la Tabla 1-1 de AN233. ¿Qué puede y qué no puede concluirse para el `BME280`?

*Criterio de verificación:* Solo puede concluirse que respeta las cifras reproducidas por **F14**, que declara basarse en J-STD-020F (p. 3). **F04** y **F03** citan la edición C y publican sus propios límites, entre ellos 20 a 40 s dentro de 5 °C del pico real, definición distinta de la de **F14**, y un máximo de tres ciclos. Deben comprobarse ambos conjuntos; **F14** tampoco cubre retrabajo manual.

**A2.** La Tabla 5-13 de **F07** indica reflujo a 260 °C tres veces. ¿Autoriza eso tres pasadas de un `ESP32-S3-WROOM-1`?

*Criterio de verificación:* No. Es el preacondicionamiento de calificación del circuito integrado. Para el módulo rigen **F09**, p. 47: pico de 235 a 250 °C, un único reflujo y MSL 3.

**A3.** ¿Por qué no puede resolverse una bolsa de módulos caducada horneando las placas ya montadas?

*Criterio de verificación:* La exposición de 168 h es anterior a la soldadura; el horneado debe preceder al montaje y aplicarse al módulo. La placa montada lleva un `AHT20` con almacenamiento limitado a 85 °C y un `BME280` cuyo horneado previo a soldar está prohibido; además las condiciones de horneado del módulo no constan en las fuentes.

**A4.** Un técnico desuelda y vuelve a soldar un `BME280` a 255 °C durante 35 s y declara que no hay deriva "porque está bajo 260 °C y 40 s". Evalúe la afirmación.

*Criterio de verificación:* **F04** (p. 7) dice que la desoldadura manual puede causar desplazamiento adicional, especialmente por encima de esos valores; no garantiza ausencia de deriva por debajo. La unidad debe contarse, reacondicionarse por una vía que incluya horneado (B-70 o B-25, si la placa lo permite) y verificarse.

**A5.** Explique por qué la vía B-AMB no sirve tras un retrabajo manual y qué implica para una placa mixta.

*Criterio de verificación:* **F04** la limita a "después de reflujo solamente". Las alternativas hornean a 120 °C, incompatibles con el `AHT20`. No hay combinación documentada: sustitución, separación física o consulta a fabricantes.

### B. Problemas cuantitativos

**B1.** Un registro sube linealmente de 25 °C a 150 °C en 50 s. Calcule la rampa y evalúela.

*Criterio de verificación:* $r = 125/50 = 2{,}5$ °C/s (Ecuación 11.1). Cumple los máximos de 3 °C/s, pero la etapa dura 50 s y **F09** pide de 60 a 90 s.

**B2.** Calcule $t_{25P,\min}$ para $T_P = 240$ °C con las condiciones de la Ecuación (11.4).

*Criterio de verificación:* $60 + 60 + (240 - 200)/3 = 133{,}3$ s.

**B3.** Con $U_{\text{TC}} = 4$ °C, determine la ventana de pico medido y la dispersión admisible entre puntos del módulo.

*Criterio de verificación:* De 239 a 246 °C; $\Delta T_{\text{adm}} = 15 - 8 = 7$ °C.

**B4.** Tras el montaje, un nodo indica 1,2 hPa más que el barómetro patrón. Estime el error de altitud equivalente y compárelo con la especificación.

*Criterio de verificación:* $120\ \text{Pa} \times 8{,}4\ \text{cm/Pa} = 1008$ cm, unos 10,1 m. La deriva está dentro del intervalo de $-0{,}5$ a $+2{,}0$ hPa, aunque la diferencia medida incluye además la tolerancia absoluta y la incertidumbre del patrón y no puede atribuirse entera a la soldadura.

**B5.** Una unidad mide $e_{RH} = -1{,}80$ % HR con $U_{95} = 1{,}26$ % HR y límite de 3,0 % HR. Decida, y calcule el tiempo $t_{\varepsilon}$ para $\varepsilon_h = 0{,}50$ % HR con $\tau_h = 46{,}9$ h y $\lvert e_0 - e_{\infty} \rvert = 4{,}003$ % HR.

*Criterio de verificación:* $1{,}80 + 1{,}26 = 3{,}06 > 3{,}0$: no se declara conforme (Ecuación 11.13). $t_{\varepsilon} = 46{,}9 \ln(4{,}003/0{,}50) = 97{,}6$ h (Ecuación 11.11).

---

## 11.7 Resumen de estado

1. La ventana de reflujo de una placa mixta es la intersección de las hojas de cada fabricante; con `ESP32-S3-WROOM-1` el pico queda en 235 a 250 °C y en un único reflujo, aunque el `BME280` admita 260 °C y tres ciclos, y las cifras de J-STD-020F usadas aquí proceden solo de **F14** mientras **F04** y **F05** citan las ediciones C y D.
2. Rampas, $t_L$ y $t_P$ se calculan sobre el cuerpo de cada componente declarando la referencia de $t_P$; la recomendación de 180 °C del `AHT20` y el "peak time" del módulo quedan pendientes de verificación antes de congelar el proceso.
3. **F04** atribuye el desplazamiento de soldadura a histéresis mecánica congelada y advierte de deriva adicional al desoldar a mano; no respalda calificarla de permanente ni de degradación polimérica, y la deriva de presión especificada de $-0{,}5$ a $+2{,}0$ hPa equivale hasta a 16,8 m.
4. Una placa con `BME280` y `AHT20` no admite el horneado de 120 °C; tras reflujo la receta común es unos 25 °C, más de 40 % HR y más de 5 días, y tras retrabajo manual no hay vía documentada para ambos.
5. Ninguna unidad se calibra ni se libera sin cumplir $\lvert e_{RH} \rvert + U_{95} \le e_{\text{adm}}$ después del plazo de reacondicionamiento; el Capítulo 12 traslada la misma disciplina metrológica a la cadena analógica del sensor capacitivo de suelo.
