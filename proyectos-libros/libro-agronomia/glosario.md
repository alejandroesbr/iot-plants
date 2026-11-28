# Glosario técnico

**Agronomía Cuantitativa — Ingeniería del Agua, Física de Suelos y Calibración de Sensado en Campo y Contenedores**

Las definiciones siguen la notación de `00-indice-maestro.md`, sección (d). La columna «Unidad» da la unidad SI o la unidad admitida por esa tabla (mm, mm/día, g/cm³, dS/m, kPa), con su conversión cuando hace falta. «Adim.» significa adimensional. La columna «Cap.» indica los capítulos donde el término se define (en negrita) o se usa de forma sustancial. Las siglas de fuentes bibliográficas (F1, NID7, BAY13, etc.) se resuelven en la tabla de fuentes de cada capítulo y en la sección (c) del índice.

## A

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Agotamiento de la zona radicular ($D_r$) | Agua que falta para devolver la zona radicular a capacidad de campo: $D_r = 1000\,(\theta_{FC} - \theta)\,Z_r$. Vale 0 a capacidad de campo y TAW en el punto de marchitez. | mm | **4**, 14, 15 |
| Agotamiento admisible de manejo (MAD) | Fracción de la capacidad de agua disponible que el manejo permite agotar antes de regar. Puede incluir márgenes de manejo además del límite fisiológico $p$. | % de AWC | **14** |
| Agua disponible en contenedor (AW) | Agua que el sustrato cede entre la capacidad de contenedor y el inicio del marchitamiento, medida por pesada. | mL (o m³/m³ como $aw$) | **12** |
| Agua fácilmente disponible (RAW) | Parte de TAW que el cultivo extrae sin reducir la transpiración: $RAW = p\,TAW$. | mm | **4**, 14 |
| Agua total disponible (TAW) | Agua retenida entre capacidad de campo y punto de marchitez en la zona radicular: $TAW = 1000\,(\theta_{FC} - \theta_{WP})\,Z_r$. | mm | **4**, 6, 7 |
| Agua evaporable total y fácilmente evaporable (TEW, REW) | Agua máxima que puede evaporarse de la capa superficial y la que se evapora sin limitación (etapa 1) en el enfoque dual de FAO-56. | mm | **3** |
| Altura del cultivo ($h$) | Altura media de la planta en la etapa; interviene en el ajuste climático de $K_c$ (notación de F1). | m | **3** |
| Ascenso capilar (CR) | Agua que sube desde un nivel freático somero hacia la zona radicular. | mm | 1, **4** |
| Autonomía hídrica ($t_{\text{aut}}$) | Tiempo que el medio aguanta sin riego desde la consigna de inicio hasta una humedad crítica (Ec. 15.7). Decide el estado seguro ante un fallo. | día | **15** |

## B

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Balance de energía | Reparto de la radiación neta entre flujo de calor latente, calor sensible y flujo de calor del suelo: $R_n - G = \lambda ET + H$. | MJ/(m²·día) | **1**, 2 |
| Balance gravimétrico en contenedor | Cálculo del consumo por diferencia de masa entre pesadas, descontando riego, drenaje y crecimiento de la planta. | mL o g | **12** |
| Balance hídrico de la zona radicular | Contabilidad diaria de entradas (lluvia, riego, ascenso capilar) y salidas (ET, escorrentía, percolación) que actualiza $D_r$ (FAO-56 Ec. 8.7). | mm | 1, **4**, 14, 15 |
| Banda de guarda | Margen que se suma a una consigna para que la humedad real no cruce el umbral pese a la incertidumbre de medida: $\theta_{on} = \theta_t + U_{95}$. | m³/m³ | **14**, 15 |
| Banda muerta ($\Delta\theta_b$) | Diferencia entre la consigna de parada y la de inicio de un control con histéresis. Debe superar $\Delta\theta_{b,\min} = z\,\sigma\sqrt 2$ para que el ruido no conmute la válvula. | m³/m³ | **14**, 15 |
| Bandera de calidad | Marca asociada a un dato o a un intervalo que indica si pasó las pruebas de calidad. La regla de NEON (citada por NIDIS) da por bueno un intervalo con menos del 10 % de fallos y más del 80 % de datos evaluados. | — | **15** |
| Bloque de yeso (matriz granular) | Sensor resistivo con electrodos embebidos en un cuerpo poroso que se equilibra con la succión del suelo. Responde con lentitud a riegos frecuentes. | kPa (indirecto) | **8**, 14 |
| Bypass (controlador de derivación) | Controlador por sensor que solo permite o anula los riegos programados por un temporizador según un único umbral. | — | **14** |

## C

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Calibración | Ajuste de $\hat\theta = f(x)$ contra la humedad de referencia gravimétrica $\theta_{\text{ref}}$. | — | **10**, 9, 11 |
| Calibración de fábrica (genérica) | Curva del fabricante obtenida en medios de referencia; no representa en general el suelo o sustrato de destino. | — | **9** |
| Calibración multipunto | Calibración con 6 a 8 niveles de humedad entre el medio seco y casi saturado, empacados a la densidad de campo. | — | **10** |
| Capacidad de campo ($\theta_{FC}$) | Humedad que queda cuando el drenaje gravitatorio se vuelve despreciable. Se asocia habitualmente a 33 kPa en suelos medios y finos y a 10 kPa en arenas. | m³/m³ | 4, **6**, 14 |
| Capacidad de contenedor (CC) | Agua retenida por un sustrato en su contenedor tras saturar y drenar libremente; depende de la altura del contenedor. | % del volumen | **5**, 7, 12 |
| Capacidad hídrica específica ($C_w$) | Pendiente de la curva de retención, $C_w = |d\theta/dh|$. Indica cuánta agua libera el medio por unidad de aumento de la succión. | 1/cm | **6** |
| Capacitancia ($C$) | Relación entre carga y tensión de un condensador; en el sensor crece con la permitividad del medio. | F | **8**, 9 |
| Coeficiente de cultivo ($K_c$) | Razón $ET_c/ET_o$ en condiciones estándar. En el enfoque dual, $K_c = K_{cb} + K_e$. | adim. | **3** |
| Coeficiente de cultivo basal ($K_{cb}$) | Razón $ET_c/ET_o$ con la superficie del suelo seca y transpiración sin limitación. | adim. | **3** |
| Coeficiente de estrés ($K_s$) | Factor que reduce la ET cuando el agotamiento supera RAW o cuando la salinidad supera el umbral. Vale 1 sin estrés. | adim. | **4**, 15 |
| Coeficiente de evaporación del suelo ($K_e$) | Componente de evaporación del suelo en el enfoque dual, limitado por $K_{c,\max}$ y por el agua de la capa evaporante. | adim. | **3** |
| Coeficiente de uniformidad de Christiansen (UC) | Uniformidad basada en la desviación absoluta media de los caudales respecto de su media. | % | **13** |
| Coeficiente de variación (CV, $V_q$) | Desviación típica dividida por la media. $V_q$ es el de los caudales de emisores; $C_v$, el de fabricación. | adim. | 11, **13** |
| Conductividad eléctrica (CE, $EC$) | Capacidad del medio para conducir corriente. $EC_b$ es la del suelo en conjunto, $EC_p$ la del agua de poro, $EC_e$ la del extracto de saturación y $EC_{25}$ la referida a 25 °C. | dS/m | 4, 9, **11** |
| Consigna de inicio y de parada ($\theta_{on}$, $\theta_{off}$) | Humedades que arrancan y detienen el riego en un controlador bajo demanda. | m³/m³ | **14**, 15 |
| Controlador bajo demanda | Controlador por sensor que inicia el riego en un umbral bajo y lo termina en un umbral alto. | — | **14** |
| CUSUM | Suma acumulada bilateral de residuos que detecta desplazamientos pequeños y persistentes; en el libro, para detectar deriva frente al balance FAO-56 (Ec. 15.9). | según el residuo | **15** |

## D

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Déficit y excedente (DEF, EXC) | En el ensayo de aceptación, transpiración perdida por estrés ($\sum ET_c(1 - K_s)$) y agua drenada por encima de $\theta_{FC}$. Adaptación del balance de SWAT. | mm | **15** |
| Densidad aparente ($D_s$) | Masa de sólidos secos por unidad de volumen total del medio. | g/cm³ (1 g/cm³ = 1000 kg/m³) | **5**, 7, 10 |
| Densidad de partícula ($D_p$) | Masa de sólidos por unidad de volumen de sólidos; 2,65 g/cm³ como valor nominal en suelos minerales. | g/cm³ | **5**, 9 |
| Deriva | Cambio lento de la respuesta de un sensor con el tiempo (suciedad, contacto, envejecimiento, intrusión de agua). $v_d$ es su tasa. | m³/m³ (por día) | **11**, 15 |
| Desviación típica ($\sigma$, $s$) | Medida de dispersión; $s$ es la estimación muestral. En los capítulos 14 y 15, $\sigma$ es el ruido de lectura. | según la magnitud | 11, **14**, 15 |
| Dispersión entre unidades | Diferencia sistemática de lectura entre sondas del mismo modelo en el mismo medio; se cuantifica con ANOVA ($\hat\sigma_u$). | m³/m³ | **11** |

## E

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Eficiencia de aplicación ($E_a$) | Fracción del agua aplicada que queda almacenada en la zona radicular; en microrriego, $E_a = C_s\,EU/100$ (Mód. 9 de FAO). | adim. | **4**, 13 |
| Error absoluto medio (MAE) | Media de los valores absolutos de los residuos entre estimación y referencia. | m³/m³ | **10** |
| Error medio (MBE) | Media de los residuos con signo; mide el sesgo. | m³/m³ | **10**, 11 |
| Espacio de aire (AS) | Volumen de poros ocupado por aire tras saturar y drenar un sustrato en su contenedor; $TP = CC + AS$. | % del volumen | **5**, 7 |
| Estado seguro | Estado al que pasa el riego cuando una prueba detecta un fallo: válvula cerrada o riego de respaldo con tiempo máximo, según la autonomía. | — | **15** |
| Evapotranspiración del cultivo ($ET_c$) | ET de un cultivo sano, bien regado y en condiciones estándar: $ET_c = K_c\,ET_o$. | mm/día | **3**, 4 |
| Evapotranspiración de referencia ($ET_o$) | ET de una superficie hipotética de pasto de referencia, calculada con la ecuación FAO Penman-Monteith. | mm/día | **2** |
| Evapotranspiración real ($ET_{c,\text{act}}$) | ET en las condiciones reales de campo, reducida por $K_s$. | mm/día | **4** |
| Exactitud máxima admisible ($U_{95,\max}$) | Mayor incertidumbre expandida que permite mantener la banda muerta dentro de la ventana agronómica: $(W_\theta - \Delta\theta_{b,\min})/2$. | m³/m³ | **15** |
| Exponente del emisor ($x_e$) | Exponente de la relación caudal–presión $q = K_d H^{x_e}$: 0,5 en orificio y cercano a 0 en emisores autocompensantes. | adim. | **13** |

## F

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Factor de captura (CF) | Fracción del agua de aspersión que entra en el contenedor con planta frente a la que entraría sin planta; mide la interceptación del dosel. | adim. | **12** |
| Factor de cobertura ($k$) | Multiplicador que convierte la incertidumbre típica combinada en expandida; $k$ = 2 da un nivel de confianza aproximado del 95 %. | adim. | **5**, 11, 15 |
| Fracción de lavado (LF) | Fracción del agua aplicada que drena del contenedor o de la zona radicular. $LF_T$ es la objetivo y $LF_M$ la medida. | adim. | 4, **12** |
| Fracción de TAW agotable sin estrés ($p$) | Fracción de TAW que puede agotarse antes de que baje la ET; se ajusta con $p = p_{\text{tabla}} + 0{,}04\,(5 - ET_c)$. | adim. | **4**, 14 |
| Flujo de calor latente ($\lambda ET$) | ET expresada como energía por unidad de área y tiempo. | MJ/(m²·día) | **1** |
| Flujo de calor del suelo ($G$) | Energía que entra o sale del suelo por conducción. | MJ/(m²·día) | 1, **2** |

## G–H

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Gravimetría | Método de referencia: pesar la muestra húmeda, secarla a 105 °C hasta masa constante (24 h) y pesar de nuevo. Es destructivo; sirve para calibrar, no para monitorizar. | g/g o m³/m³ | **5**, 8, 10 |
| GUM | *Guide to the Expression of Uncertainty in Measurement* (JCGM 100:2008), marco de evaluación de incertidumbre usado en el libro. | — | **5**, 11, 15 |
| Histéresis (retención) | Diferencia entre las curvas de retención en humedecimiento y en secado. | — | **6** |
| Histéresis (control) | Uso de dos consignas distintas para iniciar y detener el riego (banda muerta). | — | **14** |
| Humedad gravimétrica ($U$) | Masa de agua dividida por masa de sólidos secos (base seca). Puede superar 1 en sustratos orgánicos. | g/g | **5**, 8 |
| Humedad volumétrica ($\theta$) | Volumen de agua por volumen total del medio: $\theta = U\,D_s/\rho_w$. | m³/m³ (= cm³/cm³) | **5**, todo el libro |
| Humedad de referencia ($\theta_{\text{ref}}$) | Humedad gravimétrica convertida a volumétrica, usada como verdad en la calibración. | m³/m³ | **10** |

## I–L

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Incertidumbre típica ($u$) | Incertidumbre expresada como desviación típica; puede evaluarse estadísticamente (tipo A) o por otros medios (tipo B). | según la magnitud | **5**, 11 |
| Incertidumbre combinada ($u_c$) | Raíz de la suma de las varianzas de las componentes, ponderadas por sus coeficientes de sensibilidad (GUM 5.1.2). | según la magnitud | **5**, 11, 15 |
| Incertidumbre expandida ($U_{95}$) | $k\,u_c$ con $k$ = 2. Se escribe $U_{95}$ porque $U$ designa la humedad gravimétrica. | según la magnitud | **5**, 11, 14, 15 |
| Índice de concordancia de Willmott ($d$) e índice de desempeño ($c$) | Métricas de ajuste usadas por F2; $c = r\,d$. | adim. | 9, **10** |
| Índice de humedad de fábrica ($I_{DF}$) | Escala 0–100 % entre la lectura en aire y en agua propuesta por el fabricante del SEN0193. No es una humedad del suelo. | % | **8** |
| Intervalo de recalibración ($t_{\text{rec}}$) | Tiempo entre recalibraciones que mantiene la incertidumbre con deriva por debajo de la admisible (Ec. 15.5). | día | **15** |
| Invalidación retroactiva | Al detectar un valor constante, descartar también las lecturas previas de la ventana de detección para que no contaminen las pruebas siguientes. | — | **15** |
| Lámina de agua | Volumen de agua por unidad de área; 1 mm equivale a 1 L/m². | mm | **1**, 4 |
| Lámina bruta ($I_g$) | Lámina que hay que aplicar para cubrir la necesidad neta, considerando eficiencia y lavado. | mm | **4**, 13 |
| Límite superior del coeficiente de cultivo ($K_{c,\max}$) | Valor máximo de $K_c$ tras lluvia o riego, que limita la evaporación más transpiración en el enfoque dual. | adim. | **3** |
| Lisímetro | Dispositivo que mide la ET por variación de masa de un volumen de suelo aislado. | mm | **1**, 12 |

## M–O

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Modelo de mezcla dieléctrica | Relación entre la permitividad del medio y las fracciones de sólidos, agua y aire; explica por qué la curva de fábrica depende del medio. | adim. | **9**, 11 |
| Modo de fallo | Forma en que falla el lazo sensor–decisión (desconexión, bloqueo, deriva, falta de respuesta, válvula atascada), con su firma, prueba de detección y acción. | — | **15**, 11, 14 |
| Pruebas de plausibilidad (tipo I) | Pruebas automáticas de rango, valor constante, pico, corte y temperatura (NIDIS, cap. 7). | — | **15** |
| Errores de tipo II | Errores que parecen plausibles y requieren revisión experta, como la deriva lenta; deben revisarse al menos una vez al año. | — | **15** |

## P

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Percolación profunda (DP) | Agua que sale por debajo de la zona radicular. | mm | 1, **4** |
| Permitividad relativa ($\varepsilon_r$) | Cociente entre la permitividad del medio y la del vacío: unos 80 en agua líquida, 1 en aire y 3–7 en suelo mineral seco. | adim. | 8, **9** |
| Permitividad aparente ($\varepsilon_a$, $\varepsilon_b$) | Permitividad efectiva que mide un sensor en el medio mezcla. | adim. | 8, **9** |
| Porosidad total ($\phi$, TP) | Fracción del volumen no ocupada por sólidos: $\phi = 1 - D_s/D_p$. TP es la porosidad de sustratos en %. | m³/m³ o % | **5**, 7 |
| Porosidad ocupada por aire ($\phi_a$) | $\phi - \theta$. | m³/m³ | **5** |
| Potencial mátrico ($\psi_m$) | Energía del agua retenida por la matriz, negativa en suelo no saturado; su valor absoluto es la succión, $|\psi_m| = \rho_w g h$. | kPa | 6, **14** |
| Profundidad radicular efectiva ($Z_r$) | Profundidad del suelo de la que el cultivo extrae agua a efectos del balance. | m | **4** |
| Prueba de aceptación | Conjunto de verificaciones (especificación, ensayos de estabilidad, pruebas funcionales, inyección de fallos y marcha en paralelo) que debe superarse antes de entregar las válvulas a un nodo electrónico. | — | **15** |
| Pulso de riego | Aplicación de volumen fijo con pausa posterior que permite al sensor responder antes de decidir otra aplicación. | mL | **14**, 15 |
| Punto de marchitez permanente ($\theta_{WP}$) | Humedad por debajo de la cual la planta no recupera la turgencia; se asocia a 1500 kPa. | m³/m³ | 4, **6** |

## R

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Radiación neta ($R_n$) | Balance entre radiación de onda corta absorbida y onda larga emitida en la superficie del cultivo. | MJ/(m²·día) | 1, **2** |
| Raíz del error cuadrático medio (RMSE) | Raíz de la media de los residuos al cuadrado; en calibración, se usa la de validación cruzada como $u_{\text{cal}}$. | m³/m³ | **10**, 11 |
| Requerimiento de lixiviación (LR) | Fracción adicional de agua necesaria para mantener la salinidad de la zona radicular bajo el umbral del cultivo. | adim. | **4**, 13 |
| Resolución ($\delta_{\text{res}}$) | Menor cambio de humedad que distingue la lectura; aporta $u_{\text{res}} = \delta_{\text{res}}/\sqrt{12}$ (GUM F.2.2.1). | m³/m³ por cuenta | **11**, 15 |
| Respaldo FAO-56 | Modo en que el riego se decide con el balance diario de FAO-56 cuando el sensor falla o discrepa. | — | **14**, 15 |

## S

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Saturación efectiva ($S_e$) | $(\theta - \theta_r)/(\theta_s - \theta_r)$ en el modelo de van Genuchten. | adim. | **6**, 14 |
| Sensibilidad local del sensor | Derivada de la salida del sensor respecto de $\theta$; cae en la zona húmeda con calibraciones exponenciales (Ec. 14.5). | según el sensor | 9, **14** |
| Sensor capacitivo | Sensor que estima $\theta$ a partir de la capacitancia o de la frecuencia de un oscilador cuyo condensador es el medio. Requiere excitación de corriente alterna. | — | **8**, 9 |
| Sensor resistivo | Sensor que mide la resistencia entre electrodos; con corriente continua sufre electrólisis y es muy sensible a las sales. | — | **8** |
| Sustrato | Medio de cultivo en contenedor (corteza, turba, fibra de coco, perlita, lana de roca). | — | **5**, 7, 12 |
| Suelo | Medio mineral in situ. | — | 5, 6 |

## T–U

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Tensiómetro | Instrumento que mide la succión del suelo mediante una cápsula porosa llena de agua; rango práctico de 0 a 80 kPa. | kPa | **14**, 8 |
| TDR (reflectometría en el dominio del tiempo) | Método que obtiene $\varepsilon_a$ del tiempo de viaje de un pulso electromagnético a lo largo de una guía de ondas; con la ecuación de Topp da $\theta$. | — | **8**, 9 |
| Umbral fisiológico de humedad ($\theta_t$) | Humedad por debajo de la cual la transpiración se reduce: $\theta_t = \theta_{FC} - p\,(\theta_{FC} - \theta_{WP})$. | m³/m³ | **14**, 15 |
| Uniformidad de distribución (DU) | Cociente entre la lámina media del cuarto menos regado y la media general. | % | 12, **13** |
| Uniformidad de emisión (EU) | Cociente entre el caudal medio del cuarto de emisores más bajo y la media; la de diseño se calcula con $C_v$, $N_p$ y $q_m/q_a$. | % | 4, **13** |
| Uniformidad estadística ($U_s$) | $100\,(1 - V_q)$. | % | **13** |

## V–Z

| Término | Definición | Unidad | Cap. |
|---|---|---|---|
| Validación | Evaluación de una calibración con datos que no se usaron en el ajuste (por ejemplo, validación cruzada dejando fuera una unidad). | — | **10**, 11 |
| Valor constante (prueba) | Prueba que marca como sospechosa una serie cuyo rango en una ventana no supera la resolución. | — | **15** |
| Van Genuchten (modelo de) | Función de retención $\theta(h) = \theta_r + (\theta_s - \theta_r)/[1 + (\alpha h)^n]^m$ con $m = 1 - 1/n$. | — | **6**, 14 |
| Ventana agronómica ($W_\theta$) | $\theta_{FC} - \theta_t$: intervalo de humedad en que debe operar el control. | m³/m³ | **15** |
| Verificación | Comprobación periódica en campo de una calibración ya aceptada. | — | 10, **11** |
| Zona radicular | Volumen de suelo explorado por las raíces activas, de profundidad $Z_r$. | m | **4** |

## Siglas

| Sigla | Significado | Cap. |
|---|---|---|
| ADC | Convertidor analógico-digital | 8, 11 |
| ANOVA | Análisis de la varianza | 11 |
| AWC | Capacidad de agua disponible (*available water capacity*), equivalente a TAW por unidad de profundidad | 14 |
| CE | Conductividad eléctrica | 4, 11 |
| CV | Coeficiente de variación | 11, 13 |
| DPV | Déficit de presión de vapor, $e_s - e_a$ (kPa) | 2, 3 |
| FDR | Reflectometría en el dominio de la frecuencia | 8 |
| GDD | Grados-día de desarrollo (°C·día) | 3 |
| MAD | Agotamiento admisible de manejo | 14 |
| NEON | National Ecological Observatory Network (EE. UU.), citada por NIDIS por su regla de bandera diaria | 15 |
| PM | Penman-Monteith | 2 |
| RT, $Rt_{\max}$ | Tiempo de riego y tiempo máximo antes de escorrentía (protocolo SWAT) | 15 |
| RZWD, RZWWS | Profundidad radicular de trabajo y agua almacenable de trabajo (protocolo SWAT) | 15 |
| SMS | Sensor de humedad del suelo (*soil moisture sensor*) | 14, 15 |
| SWAT | *Smart Water Application Technologies*, programa de ensayos de la Irrigation Association | 15 |
| TDR | Reflectometría en el dominio del tiempo | 8 |
| VWC | Contenido volumétrico de agua (*volumetric water content*), equivalente a $\theta$ | 9, 14 |
