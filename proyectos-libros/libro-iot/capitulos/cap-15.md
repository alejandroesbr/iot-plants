# Capítulo 15 — Bancos de prueba automatizados (*Hardware-in-the-Loop*) y lista de verificación predespliegue

**Módulo 5 — Pruebas de validación, depuración de campo y ciclo de vida en producción**

**Prerrequisitos:** Capítulos 3, 6, 9, 11, 12 y 14 (Secciones 3.2.5 y 3.3.3, Secciones 6.2 y 6.3, Sección 9.2.1, Secciones 11.2 y 11.3, Secciones 12.2.5 y 12.3, Secciones 14.2 y 14.3). También se apoya en las Secciones 7.2.2 a 7.2.4, la Sección 8.2 y las Secciones 13.2.2 y 13.3.2.

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines*. Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), pp. impresas 5, 10, 14, 17–18 y 35–36.
- Texas Instruments (2011). *INA219* (SBOS448F). Archivo: `fuentes/INA219_Datasheet.pdf` (**F02**), pp. 3–4, 15–18, 26–30.
- Bosch Sensortec (2024). *BME280 Data sheet*. Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), pp. 8–12, 27 y 51.
- Bosch Sensortec (2018). *BME280 Handling, soldering & mounting instructions*. Archivo: `fuentes/BME280_Handling_Soldering.pdf` (**F04**), pp. 8 y 16.
- Aosong / ASAIR (2020). *AHT20 Product Manual*. Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), pp. 2, 4–9.
- Microchip (2020). *MCP1700* (DS20001826F). Archivo: `fuentes/MCP1700_Datasheet.pdf` (**F06**), pp. 3–5.
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* v2.2. Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), pp. 30, 64–71.
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* v1.8. Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), pp. 528 y 593.
- Espressif Systems (2026). Guías ESP-IDF v6.1.1: particiones (**F10**), OTA (**F11**), cargador de arranque (**F12**), *Secure Boot v2* (**F13**), ADC *oneshot* (**F17**), calibración ADC (**F18**), I2C (**F19**) y *watchdogs* (**F20**).
- DFRobot. Wiki (**F15**) y esquemático (**F16**) del `SEN0193`.
- Microchip AN233 (**F14**); NXP UM10204 (**F21**), Tabla 11; Texas Instruments SCPA069 (**F22**), p. 6; Texas Instruments SLVA680A (**F23**), pp. 2–8.

---

## 15.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Especificar** la arquitectura de un banco HIL de fin de línea (EOL) con su instrumentación, la incertidumbre exigida a cada patrón y las protecciones que impiden que el banco dañe la unidad o falsee la medida. Se verifica en las secciones 15.2.1 y 15.3.1 y la pregunta A1.
2. **Transformar** límites de especificación en límites de aceptación mediante bandas de guarda, distinguiendo los límites con fuente de los criterios de diseño propios, y calcular las probabilidades de falsa aceptación y de falso rechazo. Se verifica con los problemas B1 y B2 y el caso de estudio 15.5.
3. **Dimensionar** las medidas de consumo activo y de sueño profundo con un `INA219` patrón, demostrando analíticamente cuándo una sola resistencia *shunt* no sirve para ambos regímenes. Se verifica con el problema B3 y la pregunta A2.
4. **Ejecutar** de forma automática la secuencia eléctrica, digital, metrológica, analógica y de actualización OTA con *rollback* forzado, abortando con seguridad ante fallos. Se verifica en la sección 15.3 y las preguntas A3 y A4.
5. **Liberar** un lote con una lista de verificación predespliegue de criterios numéricos *pass/fail* trazables y calcular el tiempo de ciclo, el número de puestos y el inventario en rehidratación. Se verifica con los problemas B4 y B5 y el caso de estudio 15.5.

### Alcance técnico

- **Incluye:** la prueba de cada unidad ensamblada (100 %), las verificaciones por muestreo, las reglas de decisión con incertidumbre, el utillaje, el guion de automatización, los comandos de prueba en firmware y la lista de liberación.
- **No incluye:** la calificación de diseño (ESD de sistema, ciclos térmicos, certificación de radio), que se realiza sobre muestras antes de producción; el diseño mecánico detallado de la cama de agujas; ni la matriz de inyección de fallos OTA completa, que pertenece a las Secciones 6.2 y 6.3. El EOL ejecuta un subconjunto corto de ella.
- **Condición previa:** este capítulo asume el diseño de referencia del libro (ESP32-S3, regulador `MCP1700-3302E/TO` con la alimentación particionada que exige su límite de corriente, `INA219`, `BME280`, `AHT20` y `SEN0193`). Un cambio de componente obliga a recalcular los límites.

---

## 15.2 Fundamento físico, matemático y normativo

### 15.2.1 Arquitectura del banco y presupuesto de medida

Un banco *Hardware-in-the-Loop* sustituye el entorno del nodo por estímulos controlados y lee las respuestas por dos canales independientes: instrumentos del banco y reporte del propio firmware. Una prueba que solo consulta al dispositivo si está bien no es una prueba. La Tabla 15.1 fija la instrumentación mínima. Las incertidumbres expandidas $U_{95}$ (factor $k = 2$) son **requisitos de diseño propios** que deben acreditarse con el certificado de calibración de cada instrumento; ninguna fuente del libro especifica instrumentos de banco.

**Tabla 15.1 — Instrumentación del banco EOL y requisitos de incertidumbre (diseño propio).**

| Función | Instrumento | Requisito $U_{95}$ | Observación |
|---|---|---|---|
| Alimentación de la unidad | Fuente programable con límite de corriente | ±10 mV | Rampa controlada y corte por sobrecorriente |
| Tensión de rieles | Multímetro o canal DAQ | ±5 mV | Puntas de prueba tipo Kelvin |
| Transitorios, rizado y tiempos | Osciloscopio de 2 canales | ±50 mV en mínimo; ±5 mV pico a pico en rizado; ±1 $\mu$s en reinicio; ±20 ns en flancos I2C | Masa corta; el `INA219` no ve transitorios de microsegundos |
| Corriente activa | `INA219` patrón, $R = 0{,}1\ \Omega$ | ±1,3 mA a 340 mA | Calibrado contra patrón superior |
| Corriente de sueño | `INA219` patrón, $R = 10\ \Omega$ con *bypass* | ±1,2 $\mu$A | Tara en cada unidad (ver 15.2.3) |
| Estímulo analógico | Fuente de tensión de precisión | ±2 mV | Salida forzable a 0 V en el encendido |
| Temperatura, humedad y presión | Cámara con referencia | ±0,2 °C; ±0,5 % HR; ±0,3 hPa | La referencia se coloca junto a las unidades |
| Frecuencia y modulación RF | Analizador de señal | ±1 ppm; ±1 dB | Por muestreo si el ritmo lo exige |
| Inyección de fallos de bus | MOSFET de drenador abierto sobre `SDA` y `SCL` | Temporización ±1 $\mu$s | Capacitancia añadida incluida en la medida de $t_r$ |

El utillaje debe poner en alta impedancia todas sus líneas durante la medida de sueño: una sola línea de UART o USB conectada puede inyectar corriente a través de los diodos de protección y ocultar o crear consumo.

### 15.2.2 Regla de decisión, bandas de guarda y riesgo

Cada parámetro tiene límites de especificación $L_L$ y $L_U$ y una medida con incertidumbre. Aceptar todo valor leído dentro de $[L_L, L_U]$ admite unidades no conformes situadas cerca del borde. Se estrecha entonces la zona de aceptación con una banda de guarda $g$:

$$
A_L = L_L + g, \qquad A_U = L_U - g, \qquad g = k_g \cdot U_{95}
\tag{15.1}
$$

donde:
- $A_L$ y $A_U$ son los límites de aceptación aplicados a la lectura, en la unidad del parámetro;
- $L_L$ y $L_U$ son los límites de especificación (con fuente o de diseño);
- $g$ es la banda de guarda, en la misma unidad;
- $k_g$ es el multiplicador de guarda (criterio de diseño propio: 1 por defecto);
- $U_{95}$ es la incertidumbre expandida de la medida del banco.

La capacidad del sistema de medida respecto de un intervalo bilateral se expresa con la razón de incertidumbre de ensayo:

$$
\text{TUR} = \frac{L_U - L_L}{2\,U_{95}}
\tag{15.2}
$$

Como criterio de diseño propio se exige $\text{TUR} \ge 4$ para aceptar un método sin análisis de riesgo; con valores menores se calcula explícitamente el riesgo. Si $x$ es el valor verdadero de la población de unidades, con densidad $f(x)$, y la lectura tiene error gaussiano de desviación igual a la incertidumbre típica combinada $u_c = U_{95}/2$, la probabilidad de aceptar una unidad de valor $x$ es:

$$
P_a(x) = \Phi\!\left(\frac{A_U - x}{u_c}\right) - \Phi\!\left(\frac{A_L - x}{u_c}\right)
\tag{15.3}
$$

donde $\Phi$ es la función de distribución normal estándar. Los dos riesgos globales son:

$$
P_{\text{FA}} = \int_{x \notin [L_L,\,L_U]} f(x)\,P_a(x)\,dx, \qquad P_{\text{FR}} = \int_{x \in [L_L,\,L_U]} f(x)\,\left[1 - P_a(x)\right] dx
\tag{15.4}
$$

donde $P_{\text{FA}}$ es la probabilidad conjunta de que una unidad sea no conforme y aceptada, y $P_{\text{FR}}$ la de que sea conforme y rechazada. Ambas dependen de la distribución de población $f(x)$, que **debe estimarse con un lote piloto**; en este capítulo las distribuciones son hipótesis declaradas. Aumentar $g$ intercambia falsas aceptaciones por falsos rechazos; reducir $U_{95}$ mejora ambos.

**Clasificación de límites.** Cada fila de la lista de verificación lleva una etiqueta: **S** (límite tomado de una fuente), **SD** (derivado de una fuente mediante una combinación o conversión propia) o **D** (criterio de diseño propio, con justificación). Un valor típico de hoja técnica no es un límite garantizado: cuando se usa como límite, la fila se declara **SD** y se explica.

### 15.2.3 Alimentación, consumo activo y sueño profundo

**Tensión regulada.** El `MCP1700` especifica a 25 °C, con $V_{IN} = V_R + 1$ V, carga de 100 $\mu$A y condensadores de 1 $\mu$F, una salida de $V_R \pm 2{,}0\ \%$ como límites mínimo y máximo, y ±3,0 % sobre la temperatura de unión; la regulación de carga entre 0,1 y 250 mA es de ±1,5 % máximo [F06, p. 3]. Combinando multiplicativamente las tolerancias, lo que es una cota conservadora propia:

$$
V_{\min} = V_R \left(1 - \delta_a\right)\left(1 - \delta_L\right), \qquad V_{\max} = V_R \left(1 + \delta_a\right)\left(1 + \delta_L\right)
\tag{15.5}
$$

donde:
- $V_R$ es la tensión nominal, 3,3 V;
- $\delta_a$ es la tolerancia de salida, 0,020 a 25 °C;
- $\delta_L$ es la regulación de carga, 0,015.

Sin carga apreciable el intervalo es 3,234 a 3,366 V; bajo carga, 3,185 a 3,416 V. Ambos quedan dentro del intervalo recomendado del ESP32-S3, 3,0 a 3,6 V [F07, Tabla 5-2, p. 64]. Durante la transmisión, el criterio que importa es el mínimo instantáneo: no debe bajar de 3,0 V [F07, Tabla 5-2]. El rizado en la alimentación del `BME280` se limita a 50 mV pico a pico, que es la condición bajo la que se especifica su tensión de alimentación [F03, Tabla 1, p. 8].

Esta aritmética revela un conflicto. Al escribir *eFuses*, `VDD3P3_CPU` no debe superar 3,3 V [F07, Tabla 5-2, nota 3, p. 64], y un `MCP1700` plenamente conforme puede entregar hasta 3,366 V: aproximadamente la mitad de las unidades centradas en el valor nominal excedería 3,3 V. La grabación de *eFuses* no puede confiarse al regulador de la placa. Debe realizarse con el riel alimentado por el banco a una tensión ajustada por debajo del límite, y **con el regulador aislado**: sus salidas no admiten superar $V_{IN} + 0{,}3$ V [F06, p. 3, valores máximos absolutos].

**Consumo activo.** En transmisión 802.11b a 1 Mbps y 21 dBm el ESP32-S3 tiene un pico de 340 mA, valor medido a 3,3 V, 25 °C y ciclo de trabajo del 100 % [F07, Tabla 5-7, p. 66]. No es un límite máximo. El criterio de aceptación para la ráfaga de prueba de este capítulo, 250 a 374 mA, es **de diseño**: el tope añade un 10 % sobre el valor típico y el suelo detecta una unidad que no transmite o lo hace a potencia reducida. Ambos deben reajustarse con un lote patrón.

**Sueño profundo.** El `INA219` patrón tiene un paso de *shunt* de 10 $\mu$V [F02, p. 3]. Con 0,1 $\Omega$, una cuenta son 100 $\mu$A, varias veces la magnitud buscada: **es inútil para el sueño profundo**. Con 10 $\Omega$ una cuenta es 1 $\mu$A, pero 340 mA producirían 3,4 V de caída, fuera del rango de ±320 mV del PGA e incompatible con la alimentación de la unidad. La solución es un *shunt* de 10 $\Omega$ puenteado por un MOSFET que se cierra antes de cada actividad de la unidad y se abre solo tras confirmar que duerme.

Quedan dos errores sistemáticos que superan la señal:

- La entrada `VIN-` del `INA219` activo consume típicamente 20 $\mu$A en paralelo con 320 k$\Omega$ a masa [F02, p. 3]. En topología de lado alto esa corriente atraviesa el *shunt* y se suma a la del nodo:

$$
I_{\text{leida}} = I_{\text{DUT}} + I_{\text{bias}}, \qquad I_{\text{bias}} \approx 20\ \mu\text{A} + \frac{V_{\text{BUS}}}{320\ \text{k}\Omega}
\tag{15.6}
$$

A 4,0 V el modelo da 32,5 $\mu$A: más que el consumo esperado del nodo.
- La tensión de *offset* en PGA ÷1 llega a ±100 $\mu$V en la versión A y ±50 $\mu$V en la B [F02, p. 3], es decir, ±10 o ±5 $\mu$A sobre 10 $\Omega$.

Ambos se eliminan en primer orden con una **tara por unidad**: leer con la unidad desconectada (un interruptor aguas abajo del *shunt*) a la misma tensión, y restar. La corriente de polarización es un valor típico sin límite máximo, de modo que la estabilidad de la tara **debe validarse en el banco** contra un amperímetro superior [VERIFICAR EN FUENTE: dispersión y deriva de la corriente de entrada `VIN-` del INA219, no acotadas en F02]. Si la validación falla, se sustituye este canal por una unidad de fuente y medida.

El límite de sueño se construye por suma de contribuciones. La Tabla 15.2 incluye solo lo que las fuentes especifican.

**Tabla 15.2 — Presupuesto de corriente en sueño profundo de la unidad (con `SEN0193` y rama externa sin alimentación).**

| Componente (estado) | Típico ($\mu$A) | Máximo ($\mu$A) | Fuente |
|---|---|---|---|
| ESP32-S3 (*Deep-sleep*, memoria y periféricos RTC alimentados) | 8 | no especificado; 16 asumido (D) | F07, Tabla 5-10, p. 68 |
| `MCP1700` ($I_q$ sin carga) | 1,6 | 4 | F06, p. 3 |
| `BME280` (*sleep*) | 0,1 | 0,3 | F03, Tabla 1, p. 8 |
| `AHT20` (*dormant*) | sin dato típico; 0,25 usado | 0,25 | F05, Tabla 2, p. 2 |
| `INA219` del nodo (*power-down*) | 6 | 15 | F02, p. 4 |
| **Suma** | **15,95** | **35,55** | |

El límite superior elegido es $L_U = 40\ \mu$A (**D**): cubre la suma de máximos con un margen de 4,45 $\mu$A para resistencias, fugas y condensadores. El límite inferior de 5 $\mu$A (**D**) detecta una medida con la unidad sin alimentar o con el *bypass* mal gobernado. Hay que subrayar que la corriente del `MCP1700` bajo carga y las fugas de condensadores no figuran en la tabla y pueden obligar a revisar el límite tras el piloto.

### 15.2.4 Contraste ambiental tras rehidratación

El orden importa: medir exactitud antes de rehidratar el polímero produce rechazos y, peor aún, calibraciones erróneas. **F04** (p. 8) exige para el `BME280` expuesto fuera de límites (por ejemplo, reflujo) uno de estos procedimientos: secado a 120 °C y menos de 5 % HR por 2 h seguido de rehidratación a 70 °C y 75 % HR por 6 h, o a 25 °C y 75 % HR por 24 h, más 1 h de reposo; o bien, solo tras reflujo, sin secado, rehidratación ambiental a unos 25 °C y más de 40 % HR durante más de 5 días. **F05** (p. 4) exige para el `AHT20` tras reflujo más de 75 % HR durante al menos 12 h, o más de 40 % HR durante más de cinco días.

En una placa que monta **ambos sensores** aparece una incompatibilidad: el secado a 120 °C de las dos primeras rutas excede el intervalo de trabajo del `AHT20`, de -40 a 85 °C [F05, Tabla 3, p. 2]. La ruta que satisface las dos hojas sin secado es la ambiental: unos 25 °C, más de 75 % HR y **más de 5 días** (**SD**: la duración la fija **F04** y la humedad, la condición más exigente). Quien necesite acortar el plazo debe secar el `BME280` antes de montar el `AHT20` o solicitar una condición específica a ambos fabricantes [VERIFICAR EN FUENTE: ciclo de reacondicionamiento acelerado compatible con BME280 y AHT20 montados en la misma placa]. La alternativa ambiental de **F04** está limitada al caso posterior al reflujo: una placa con retrabajo manual no puede acogerse a ella, y su recuperación exige una decisión documentada antes de reingresar al flujo (**D**: cuarentena). El detalle del proceso térmico está en las Secciones 11.2 y 11.3.

Una vez en la cámara, la lectura se toma cuando la unidad se ha estabilizado. Para una respuesta de primer orden ante un escalón inicial $\Delta_0$, el tiempo para que el residuo caiga por debajo de $\varepsilon$ es:

$$
t_{\text{set}} = \tau_{63} \cdot \ln\!\left(\frac{\Delta_0}{\varepsilon}\right)
\tag{15.7}
$$

donde $\tau_{63}$ es la constante de tiempo al 63 %. Para el `AHT20`, $\tau_{63} = 8$ s en humedad (típica) y de 5 a 30 s en temperatura, a 25 °C y 1 m/s de flujo de aire en la especificación de humedad [F05, Tablas 1 y 3, p. 2]. Con $\Delta_0 = 30$ % HR y $\varepsilon = 0{,}2$ % HR resultan 40,1 s; con $\tau_{63} = 30$ s, $\Delta_0 = 5$ °C y $\varepsilon = 0{,}05$ °C, 138 s. La temperatura manda. Estos tiempos son cotas inferiores: la cámara, el utillaje y el aire en calma añaden retardo, de modo que la regla operativa es **D**: además de $t_{\text{set}}$, la deriva en 60 s debe ser menor que $\varepsilon$.

Los límites de error de cada sensor frente a la referencia, a 25 °C, parten de las tolerancias:

- Humedad (20–80 % HR): `BME280` ±3 % HR, incluida histéresis, publicada en la columna típica [F03, Tabla 2, p. 9] (**SD**); `AHT20` ±3 % HR máximo en la Figura 2 [F05, p. 2] (**S**).
- Temperatura: `BME280` ±0,5 °C a 25 °C, columna típica [F03, Tabla 4, p. 11] (**SD**); `AHT20` ±0,5 °C como máximo leído en la Figura 3 en la zona central [F05, p. 2] (**SD**, lectura gráfica).
- Presión: exactitud absoluta ±1,0 hPa entre 0 y 65 °C y deriva por soldadura entre -0,5 y +2,0 hPa con altura mínima de soldadura de 50 $\mu$m [F03, Tabla 3, p. 11]. La suma de ambos da una ventana de error de -1,5 a +3,0 hPa en la unidad soldada (**SD**, combinación aritmética propia).

El `BME280` informa de la temperatura de su propia placa, normalmente superior a la ambiente [F03, nota 7, p. 12]; la prueba debe realizarse en modo forzado con baja tasa de medida y sin carga que caliente la placa.

### 15.2.5 Barrido analógico del ADC

El error total calibrado del ADC del ESP32-S3 es de ±50 mV con `ATTEN3` en el intervalo efectivo de 0 a 2900 mV, ±10 mV con `ATTEN2` (0–1600 mV), ±6 mV con `ATTEN1` y ±5 mV con `ATTEN0` [F07, Tabla 5-6, p. 66; F01, p. 18]. Esas cifras se obtienen con 100 nF en la entrada, señales continuas, 25 °C y Wi-Fi desactivado [F07, Sección 5.5]; el banco debe reproducir esas condiciones o declarar otra especificación propia. El valor 3 de atenuación corresponde a 12 dB [F08, Cap. 39], que es la constante `ADC_ATTEN_DB_12` de la API [F17].

El banco aplica el estímulo directamente al pin, con el módulo desconectado, porque el `SEN0193` incorpora su propio regulador (red de 3,0 V en el esquemático V1.0 [F16]) y no permite imponer la salida desde fuera sin riesgo de conflicto. El criterio por punto es $\left|V_{\text{ADC}} - V_{\text{src}}\right| \le 50 - g$ mV, con $g = U_{95} = 2$ mV. Obsérvese que la salida del `SEN0193` llega hasta 3,0 V [F15], por encima del intervalo efectivo de 2900 mV: la especificación de error no cubre ese extremo. Además, el pin ADC debe permanecer en 1,4 V o menos, o por encima de 2,0 V, durante los primeros 5 ms tras superar `CHIP_PU` el 75 % de $V_{DD}$ [F01, p. 18]; la fuente de estímulo debe mantenerse en 0 V durante el encendido.

La referencia interna del ADC varía entre 1000 y 1200 mV de un chip a otro, y el esquema de calibración por ajuste de curva usa valores grabados en *eFuses*; si faltan, la creación del esquema devuelve `ESP_ERR_NOT_SUPPORTED` [F18]. Esa condición es rechazo directo.

### 15.2.6 OTA con *rollback* forzado, tiempos y capacidad

La guía OTA exige que, antes de iniciar una actualización, la aplicación en ejecución esté confirmada; de lo contrario `esp_ota_begin()` falla con `ESP_ERR_OTA_ROLLBACK_INVALID_STATE` [F11, referencia de la API]. La misma referencia define que un *rollback* es posible solo si existe otra aplicación válida, marcada en `otadata` con un estado distinto de indefinido, inválido o abortado [F11, `esp_ota_check_rollback_is_possible()`]. Una unidad que sale de fábrica con `otadata` borrado arranca la primera ranura [F11, *OTA Data Partition*], pero esa ranura no tiene registro de estado: **el estado de envío debe verificarse expresamente**, porque podría dejar la primera actualización de campo sin posibilidad de *rollback* [VERIFICAR EN FUENTE: comportamiento de esp_ota_check_rollback_is_possible() tras la primera actualización de un equipo enviado con otadata borrado].

El tiempo de borrado y programación de una imagen de $L$ bytes se calcula con los tiempos de sector $T_{SE}$ (70 ms típicos, 500 ms máximos) y de página $T_{PP}$ (0,8 ms típicos, 5 ms máximos) [F07, Tabla 5-11, p. 68], como en la Sección 6.2.2, Ec. (6.1). Para una imagen de 1476 KiB (369 sectores y 5904 páginas) son 30,55 s típicos y 214,02 s máximos.

El tiempo de ciclo de un puesto y el número de puestos necesarios son:

$$
t_c = t_{\text{man}} + \sum_{i} t_i, \qquad n_{\text{puestos}} = \left\lceil \frac{Q \cdot t_c}{t_{\text{turno}} \cdot \eta_{\text{disp}}} \right\rceil
\tag{15.8}
$$

donde:
- $t_c$ es el tiempo de ciclo por unidad, en s;
- $t_{\text{man}}$ es el tiempo de carga y descarga, en s;
- $t_i$ es la duración del paso automático $i$, en s;
- $Q$ es el número de unidades por turno;
- $t_{\text{turno}}$ es la duración útil del turno, en s;
- $\eta_{\text{disp}}$ es la disponibilidad del puesto, adimensional.

La rehidratación no consume puesto de EOL, pero sí inventario. Por conservación de unidades en régimen estacionario:

$$
N_{\text{inv}} = \lambda_{\text{prod}} \cdot t_{\text{reh}}
\tag{15.9}
$$

donde $N_{\text{inv}}$ es el número medio de unidades en rehidratación, $\lambda_{\text{prod}}$ la tasa de producción (unidades por día) y $t_{\text{reh}}$ la permanencia (días).

Por último, si cada prueba $i$ tiene un falso rechazo independiente $p_{\text{FR},i}$, la fracción esperada de unidades conformes rechazadas al menos una vez es:

$$
P_{\text{FR,total}} = 1 - \prod_i \left(1 - p_{\text{FR},i}\right)
\tag{15.10}
$$

La Ec. (15.10) explica por qué veinte pruebas «casi sin riesgo» pueden producir un rendimiento aparente pobre, y por qué el esfuerzo de mejora debe dirigirse a la prueba dominante.

---

## 15.3 Implementación práctica paso a paso

### 15.3.1 Utillaje y secuencia en dos estaciones

La producción se divide en dos estaciones porque la rehidratación separa físicamente las pruebas eléctricas de las metrológicas. El orden va de lo que puede destruir la unidad o el banco hacia lo que consume más tiempo, y detiene la secuencia en el primer fallo de seguridad.

**Tabla 15.3 — Secuencia de pruebas por unidad (tiempos objetivo de diseño propio).**

| Paso | Estación | Prueba | Duración (s) | Aborta si falla |
|---|---|---|---|---|
| E0 | A | Identificación, inspección y resistencia riel–masa sin energía | 5 | Sí |
| E1 | A | Rampa de alimentación con límite de corriente; rieles en vacío | 8 | Sí |
| E2 | A | Temporización de `CHIP_PU`, *strapping* y registro de arranque | 5 | Sí |
| E3 | A | Escaneo I2C, `chip_id` y flancos de bus | 3 | No |
| E4 | A | Consumo activo, mínimo en transmisión, rizado y sueño | 20 | No |
| E5 | A | Barrido analógico en 7 puntos | 14 | No |
| E6 | A | Inyección de bus bloqueado y cortocircuito | 5 | No |
| E7 | A | OTA: actualización, *rollback* forzado y restauración | 103,65 | No |
| M1 | B | Rehidratación (por lotes, fuera de ciclo) | más de 5 días | — |
| M2 | B | Contraste de temperatura, humedad y presión en cámara | por lote | No |
| M3 | B | Calibración en aire y agua del `SEN0193` | por lote | No |

La duración de E7 supone tres escrituras de una imagen de 1476 KiB (30,55 s típicos cada una) y seis reinicios de 2 s; excluye la transferencia por el enlace y la verificación de la imagen, que deben medirse y sumarse si no se solapan con la escritura. E1 mide los rieles con `CHIP_PU` retenido en bajo por el banco, para aproximar la condición de carga ligera de la especificación del regulador. El cronómetro de aborto de cada escritura debe fijarse sobre el máximo de 214,02 s, no sobre el típico, para no declarar defectuosa una unidad con Flash lenta pero conforme.

**Protecciones del utillaje (diseño propio).**

1. Límite de corriente de la fuente en 600 mA y corte por software ante más de 500 mA sostenidos: el diseño de alimentación recomendado debe poder entregar al menos 500 mA [F01, p. 5; F07, Tabla 5-2, nota 4].
2. Líneas de UART, USB y I2C del banco en alta impedancia antes de energizar y durante la medida de sueño.
3. *Bypass* del *shunt* de 10 $\Omega$ cerrado por defecto (estado seguro sin energía de control).
4. Fuente analógica en 0 V hasta que la unidad confirme arranque.
5. Las puntas de prueba en conectores externos no deben puentear ni saltarse el supresor ESD; el EOL **no** aplica descargas IEC 61000-4-2, que son ensayo de calificación sobre muestras [F23, Sección 1].

### 15.3.2 Comandos de prueba en firmware

El firmware de banco responde órdenes por la consola. Se conserva la UART de descarga, recomendada porque el firmware de prueba de radio solo admite UART [F01, p. 36]. **Suposiciones:** bus I2C ya creado (Secciones 10.3.1 y 10.3.2); `BME280` en `0x76`, `AHT20` en `0x38`, `INA219` en `0x40`; se usa solo la API descrita en **F17**, **F18**, **F19** y **F11**. **Modos de fallo:** un escaneo que devuelva `ESP_ERR_TIMEOUT` indica bus retenido o sin *pull-ups* y no equivale a dispositivo ausente [F19]; la falta de *eFuses* de calibración se informa como error. Este fragmento **no se ha compilado** contra ESP-IDF; los campos y tipos deben confirmarse al compilar.

```c
#include <stddef.h>
#include <stdint.h>
#include "driver/i2c_master.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_err.h"
#include "esp_ota_ops.h"

#define EOL_PROBE_TIMEOUT_MS   50
#define EOL_XFER_TIMEOUT_MS    50
#define BME280_ID_REG          0xD0U   /* F03, Tabla 18, p. 27 */
#define BME280_CHIP_ID         0x60U
#define EOL_ADC_SAMPLES        64

/* Comprueba que las direcciones esperadas respondan. Devuelve el primer
 * error y deja en *failed la direccion afectada. */
esp_err_t eol_probe_expected(i2c_master_bus_handle_t bus,
                             const uint16_t *addr, size_t n,
                             uint16_t *failed)
{
    for (size_t i = 0; i < n; ++i) {
        esp_err_t e = i2c_master_probe(bus, addr[i], EOL_PROBE_TIMEOUT_MS);
        if (e != ESP_OK) {
            *failed = addr[i];
            return e;     /* NOT_FOUND = NACK; TIMEOUT = bus o pull-ups */
        }
    }
    return ESP_OK;
}

/* 0x60 identifica al BME280; 0x56, 0x57 o 0x58 delatan un BMP280. */
esp_err_t eol_read_bme280_id(i2c_master_dev_handle_t bme, uint8_t *id)
{
    const uint8_t reg = BME280_ID_REG;
    return i2c_master_transmit_receive(bme, &reg, 1, id, 1,
                                       EOL_XFER_TIMEOUT_MS);
}

/* Media de EOL_ADC_SAMPLES conversiones calibradas, en mV. */
esp_err_t eol_adc_mean_mv(adc_oneshot_unit_handle_t unit,
                          adc_cali_handle_t cali, adc_channel_t ch,
                          int *mean_mv)
{
    int64_t acc = 0;
    for (int i = 0; i < EOL_ADC_SAMPLES; ++i) {
        int raw = 0, mv = 0;
        esp_err_t e = adc_oneshot_read(unit, ch, &raw);
        if (e != ESP_OK) {
            return e;
        }
        e = adc_cali_raw_to_voltage(cali, raw, &mv);
        if (e != ESP_OK) {
            return e;
        }
        acc += mv;
    }
    *mean_mv = (int)(acc / EOL_ADC_SAMPLES);
    return ESP_OK;
}

esp_err_t eol_adc_open(adc_channel_t ch, adc_oneshot_unit_handle_t *unit,
                       adc_cali_handle_t *cali)
{
    const adc_oneshot_unit_init_cfg_t ucfg = {
        .unit_id = ADC_UNIT_1,          /* ADC1 recomendado (F01, p. 18) */
        .ulp_mode = ADC_ULP_MODE_DISABLE,
    };
    esp_err_t e = adc_oneshot_new_unit(&ucfg, unit);
    if (e != ESP_OK) {
        return e;
    }
    const adc_oneshot_chan_cfg_t ccfg = {
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    e = adc_oneshot_config_channel(*unit, ch, &ccfg);
    if (e == ESP_OK) {
        const adc_cali_curve_fitting_config_t kcfg = {
            .unit_id = ADC_UNIT_1,
            .chan = ch,
            .atten = ADC_ATTEN_DB_12,
            .bitwidth = ADC_BITWIDTH_DEFAULT,
        };
        /* ESP_ERR_NOT_SUPPORTED: eFuses de calibracion ausentes (F18) */
        e = adc_cali_create_scheme_curve_fitting(&kcfg, cali);
    }
    if (e != ESP_OK) {
        (void)adc_oneshot_del_unit(*unit);
    }
    return e;
}

/* Arranca la particion pasiva ya escrita. La imagen de prueba esta
 * construida para fallar su autodiagnostico y provocar el rollback. */
esp_err_t eol_boot_passive_slot(void)
{
    const esp_partition_t *next = esp_ota_get_next_update_partition(NULL);
    if (next == NULL) {
        return ESP_FAIL;
    }
    return esp_ota_set_boot_partition(next); /* despues: reinicio */
}
```

La imagen deliberadamente defectuosa es un artefacto de banco: no debe poder instalarse en campo. Si la unidad exige firma, la imagen tiene que estar firmada con una clave que la unidad acepte, por lo que su protección es de proceso (**D**): repositorio separado, identificación de versión que el servidor de campo rechace y sobrescritura verificada antes del envío.

### 15.3.3 Protocolo OTA de fin de línea

La unidad se graba por serie con el **mismo cargador de arranque** que se desplegará [F12, *Bootloader Compatibility*] y una imagen de referencia en `ota_0`. El protocolo emplea transiciones descritas en **F11**:

1. **Ciclo 1 (confirmar un registro válido).** La referencia escribe una copia de sí misma en `ota_1` (`esp_ota_begin()`, `esp_ota_write()`, `esp_ota_end()`), la selecciona con `esp_ota_set_boot_partition()` y reinicia. Debe observarse `ESP_OTA_IMG_PENDING_VERIFY` y, tras la autoprueba, `ESP_OTA_IMG_VALID`.
2. **Ciclo 2 (*rollback* por diagnóstico).** Se escribe la imagen defectuosa en `ota_0` y se reinicia hacia ella. Debe invocar `esp_ota_mark_app_invalid_rollback_and_reboot()`. Criterio: vuelve `ota_1`, y `esp_ota_get_last_invalid_partition()` señala `ota_0`.
3. **Ciclo 2b (*rollback* por reinicio sin confirmación).** Se selecciona de nuevo `ota_0`; la guía permite relanzar una partición inválida o abortada con `esp_ota_set_boot_partition()` [F11, *Booting Invalid/aborted Apps*]. La imagen defectuosa, configurada por una orden del banco, espera antes de autodiagnosticar y el banco corta la alimentación en estado pendiente. Criterio: vuelve `ota_1` y `ota_0` queda abortada o inválida.
4. **Ciclo 3 (restaurar).** Se escribe la imagen de producción en `ota_0`, se arranca y se confirma. Estado de envío: ambas ranuras contienen imágenes de producción, la activa en `ESP_OTA_IMG_VALID`, y `esp_ota_check_rollback_is_possible()` devuelve `true`.

El *rollback* forzado debe ejecutarse sin incrementar `secure_version`: el campo en *eFuses* tiene 16 bits y cada incremento es irreversible [F11, *Anti-rollback*]. El banco lee la versión antes y después y exige igualdad.

La herramienta `otatool.py` permite leer `otadata` y las particiones desde el equipo anfitrión para obtener evidencia independiente del firmware [F11, *OTA Tool*]. Se prefiere activar la partición desde el firmware porque las fuentes no describen qué estado escribe `switch_ota_partition` [VERIFICAR EN FUENTE: estado OTA que deja otatool.py switch_ota_partition con rollback habilitado].

```bash
# Evidencia independiente del firmware (subcomandos descritos en F11)
otatool.py --port "$PUERTO" read_otadata
otatool.py --port "$PUERTO" read_ota_partition --name=ota_0 --output=ota_0.bin
```

### 15.3.4 Bus bloqueado, cortocircuito y supervisión

- **Bloqueo recuperable (E6a).** El banco retiene `SDA` en bajo y lo suelta tras 4 pulsos de `SCL`, emulando un esclavo desincronizado; la recomendación de recuperación es alternar `SCL` de 8 a 16 veces y emitir `STOP` [F22, Sección 6, p. 6], y la norma I2C describe nueve pulsos [F21, Sección 3.1.16]. Criterio: el contador `bus_clear_count` aumenta exactamente en 1, todos los sensores responden y el tiempo total no supera 200 ms (**D**).
- **Cortocircuito permanente (E6b).** `SDA` retenida de forma indefinida. Criterio: la rama externa queda declarada aislada y el `INA219` en el bus interno sigue respondiendo (Secciones 13.2.4 y 13.3.2).
- ***Watchdog*.** El *Task Watchdog* solo provoca pánico si `CONFIG_ESP_TASK_WDT_PANIC` está activo [F20]. Se verifica por inspección del `sdkconfig` del binario de producción; los ganchos de bloqueo deliberado pertenecen exclusivamente a la compilación de calificación.

### 15.3.5 Motor de decisión en Python

El orquestador trata los límites como datos versionados: cada medida se evalúa contra la zona de aceptación de la Ec. (15.1), una medida ausente o no finita **rechaza** y un fallo de seguridad aborta la secuencia. Los instrumentos del ejemplo son simulados.

```python
"""Motor de decisión EOL: límites versionados, bandas de guarda y aborto."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Limite:
    ident: str
    li: float | None
    ls: float | None
    guarda: float
    origen: str          # "S", "SD" o "D"
    seguridad: bool = False

    def aceptacion(self):
        al = -math.inf if self.li is None else self.li + self.guarda
        au = math.inf if self.ls is None else self.ls - self.guarda
        if al >= au:
            raise ValueError(self.ident + ": guarda mayor que el intervalo")
        return al, au

    def pasa(self, x):
        if x is None or not math.isfinite(x):
            return False
        al, au = self.aceptacion()
        return al <= x <= au


def ejecutar(limites, instrumento):
    informe = []
    for lim in limites:
        x = instrumento(lim.ident)
        ok = lim.pasa(x)
        informe.append((lim.ident, x, ok, lim.origen))
        if not ok and lim.seguridad:
            return "ABORTADA", informe
    veredicto = "PASA" if all(f[2] for f in informe) else "NO PASA"
    return veredicto, informe


LIMITES = [
    Limite("riel_vacio_V", 3.234, 3.366, 0.005, "SD", seguridad=True),
    Limite("riel_min_tx_V", 3.0, None, 0.05, "S"),
    Limite("rizado_mVpp", None, 50.0, 5.0, "S"),
    Limite("i_tx_mA", 250.0, 374.0, 1.3, "D"),
    Limite("i_sueno_uA", 5.0, 40.0, 1.2, "D"),
    Limite("chip_id", 95.5, 96.5, 0.0, "S"),     # 96 == 0x60, entero
    Limite("err_adc_abs_mV", None, 50.0, 2.0, "S"),
]
BUENA = {"riel_vacio_V": 3.302, "riel_min_tx_V": 3.11, "rizado_mVpp": 31.0,
         "i_tx_mA": 318.0, "i_sueno_uA": 21.4, "chip_id": 96,
         "err_adc_abs_mV": 17.0}

assert ejecutar(LIMITES, BUENA.get)[0] == "PASA"
assert ejecutar(LIMITES, {**BUENA, "chip_id": 88}.get)[0] == "NO PASA"
assert ejecutar(LIMITES, {**BUENA, "i_sueno_uA": 39.5}.get)[0] == "NO PASA"
assert ejecutar(LIMITES, {**BUENA, "i_tx_mA": None}.get)[0] == "NO PASA"
assert ejecutar(LIMITES, {**BUENA, "rizado_mVpp": float("nan")}.get)[0] \
    == "NO PASA"
veredicto, informe = ejecutar(LIMITES, {**BUENA, "riel_vacio_V": 3.52}.get)
assert veredicto == "ABORTADA" and len(informe) == 1
al, au = LIMITES[0].aceptacion()
assert (round(al, 3), round(au, 3)) == (3.239, 3.361)
print("motor EOL verificado; aceptacion riel:", round(al, 3), round(au, 3))
```

### 15.3.6 Lista de verificación predespliegue con criterios numéricos

La Tabla 15.4 es la lista de liberación. La columna «Aceptación» ya incorpora la banda de guarda indicada. Una fila marcada **D** o **SD** debe revisarse con los datos del lote piloto y su cambio queda sujeto a control de versiones. Un reintento único está permitido solo en filas no marcadas como seguridad, tras verificar contacto del utillaje; una segunda lectura fuera de aceptación es rechazo (**D**; repetir hasta aprobar anula el cálculo de riesgo).

**Tabla 15.4 — Lista de verificación predespliegue (pasa/no pasa).**

| ID | Verificación | Límite de especificación | Aceptación y guarda | Tipo, fuente y justificación |
|---|---|---|---|---|
| PV-01 | Revisión de hardware, cargador y tabla de particiones | Resumen idéntico al liberado | Igualdad exacta | D; paridad exigida por F12 y verificación MD5 de tabla (F10) |
| PV-02 | `VDD` en vacío, 25 °C, $V_{IN} = 4{,}3$ V | 3,234–3,366 V | 3,239–3,361 V; $g = 5$ mV | SD; F06 p. 3 (±2 %). Seguridad |
| PV-03 | `VDD` con carga activa, 25 °C | 3,185–3,416 V | 3,190–3,411 V; $g = 5$ mV | SD; Ec. (15.5), F06 p. 3 |
| PV-04 | Mínimo instantáneo de `VDD` durante TX | $\ge 3{,}0$ V | $\ge 3{,}05$ V; $g = 50$ mV | S; F07 Tabla 5-2 |
| PV-05 | Rizado en `VDD` del `BME280` | $\le 50$ mVpp | $\le 45$ mVpp; $g = 5$ mV | S; F03 Tabla 1 |
| PV-06 | Estabilidad de rieles antes de liberar `CHIP_PU` ($t_{\text{STBL}}$) | $\ge 50\ \mu$s | $\ge 51\ \mu$s; $g = 1\ \mu$s | S; F07 Tabla 2-13 |
| PV-07 | Pulso de reinicio del banco bajo $V_{IL\_nRST}$ ($t_{\text{RST}}$) | $\ge 50\ \mu$s | $\ge 51\ \mu$s; $g = 1\ \mu$s | S; F07 Tabla 2-13 |
| PV-08 | Tensión en pines ADC los primeros 5 ms | $\le 1{,}4$ V o $> 2{,}0$ V | $\le 1{,}35$ V o $> 2{,}05$ V; $g = 50$ mV | S; F01 p. 18 |
| PV-09 | Modo de descarga y modo SPI según *strapping* | Mensaje de espera de descarga con `GPIO0` y `GPIO46` en bajo; arranque normal con `GPIO0` alto | Cumplimiento exacto | S; F01 pp. 14 y 35 |
| PV-10 | Código de reinicio del arranque en frío | `0x01` | Igualdad | S; F08 Tabla 7.1-1 |
| PV-11 | Escaneo I2C | ACK en `0x38`, `0x40`, `0x76` | Las tres, sin `ESP_ERR_TIMEOUT` | S; F19, F02, F03, F05; dirección según montaje (D) |
| PV-12 | `chip_id` del sensor | `0x60` | Igualdad | S; F03 p. 27 |
| PV-13 | Tiempo de subida de `SDA`/`SCL`, 30–70 %, a 100 kHz | $\le 1000$ ns | $\le 980$ ns; $g = 20$ ns | S; F21 Tabla 11 |
| PV-14 | Corriente en transmisión 802.11b | 250–374 mA | 251,3–372,7 mA; $g = 1{,}3$ mA | D; típico 340 mA en F07 Tabla 5-7 |
| PV-15 | Corriente en sueño profundo | 5–40 $\mu$A | 6,2–38,8 $\mu$A; $g = 1{,}2\ \mu$A | D; Tabla 15.2 |
| PV-16 | Barrido ADC, 7 puntos de 100 a 2850 mV | $\lvert e\rvert \le 50$ mV | $\lvert e\rvert \le 48$ mV; $g = 2$ mV | S; F07 Tabla 5-6 en sus condiciones |
| PV-17 | Calibración ADC disponible | Esquema creado sin error | `ESP_OK` | S; F18 |
| PV-18 | Bus bloqueado recuperable | 1 recuperación y todos los ACK | Tiempo $\le 200$ ms; guarda 0 | D; método de F21/F22 |
| PV-19 | Cortocircuito permanente en rama externa | Rama aislada; `INA219` responde | Cumplimiento exacto | D |
| PV-20 | *Rollback* por diagnóstico y por corte de energía | Retorno a ranura previa en ambos | 2 de 2; tiempo $\le 5$ s por diagnóstico y $\le 30$ s por corte | S la transición (F11); D los tiempos, con holgura sobre los de las Ecs. (6.2) y (6.3) |
| PV-21 | `secure_version` antes y después | Sin cambio | Igualdad | S; F11 |
| PV-22 | Estado de envío OTA | Activa `VALID` y *rollback* posible | Cumplimiento exacto | S; F11 |
| PV-23 | Configuración de producción | `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` y `CONFIG_ESP_TASK_WDT_PANIC` activos; sin ganchos de inyección | Cumplimiento exacto | D; F11, F20 |
| PV-24 | Firma de la imagen instalada | Un bloque válido en posición 0 cuando se exige firma | Verificación correcta | S; F13 |
| PV-25 | Voltaje durante grabación de *eFuses* | $V_{DD} \le 3{,}3$ V | $\le 3{,}295$ V; $g = 5$ mV; regulador aislado | S; F07 Tabla 5-2 nota 3. Seguridad |
| PV-26 | Desfase de cristal medido en RF | $\lvert\Delta f / f\rvert \le 10$ ppm | $\le 9$ ppm; $g = 1$ ppm | S (recomendación); F01 p. 10; muestreo |
| PV-27 | EVM 802.11b 1 Mbps y 802.11g 54 Mbps | $\le -10$ dB y $\le -25$ dB | $\le -11$ y $\le -26$ dB; $g = 1$ dB | S; F07 Tabla 6-3; muestreo |
| PV-28 | Potencia TX 802.11b 1 Mbps | 19–23 dBm | 20–22 dBm; $g = 1$ dB | D; típico 21 dBm en F07 Tabla 6-2; TUR = 2, calcular riesgo |
| PV-29 | Perfil de reflujo del lote | Pico y tiempos dentro de límites de componentes | Registro conforme | S; F04, F05, F14 (perfil en Secciones 11.2.3 y 11.3.2) |
| PV-30 | Rehidratación previa a metrología | $\approx 25$ °C, $> 75$ % HR, $> 5$ días | $\ge 76$ % HR (guarda 1 %) y $\ge 121$ h | SD; F04 p. 8 y F05 p. 4 |
| PV-31 | Error de humedad `AHT20` a 25 °C | $\pm 3$ % HR | $\pm 2{,}5$ % HR; $g = 0{,}5$ | S; F05 Figura 2 |
| PV-32 | Error de humedad `BME280` a 25 °C | $\pm 3$ % HR | $\pm 2{,}5$ % HR; $g = 0{,}5$ | SD; F03 Tabla 2 (columna típica) |
| PV-33 | Error de temperatura de ambos a 25 °C | $\pm 0{,}5$ °C | $\pm 0{,}3$ °C; $g = 0{,}2$; TUR = 2,5 | SD; F03 Tabla 4, F05 Figura 3 |
| PV-34 | Error de presión `BME280`, 0–65 °C | $-1{,}5$ a $+3{,}0$ hPa | $-1{,}2$ a $+2{,}7$ hPa; $g = 0{,}3$ | SD; F03 Tabla 3 |
| PV-35 | `SEN0193`: tensión en aire y en agua | Media del lote patrón $\pm 3$ desviaciones | Dentro del intervalo y $\le 2900$ mV | D; F15 describe el método, sin valores |
| PV-36 | Montaje del sensor de humedad y supresores ESD | Orificio libre, sin lavado ni recubrimiento; TVS junto al conector, sin derivaciones | Inspección visual conforme | S; F04 p. 16, F05 p. 4, F23 pp. 4–6 |
| PV-37 | Registro de unidad | Identificador, medidas, versión de límites, huella de imagen | Completo | D; habilita la correlación con las Secciones 14.2.6 y 14.3.1 |

Dos filas merecen aviso. En PV-28 y PV-33 la razón de la Ec. (15.2) es inferior a 4 (2 y 2,5), de modo que la regla propia obliga a calcular el riesgo o a mejorar el instrumento. En PV-35 el intervalo se obtiene del propio lote patrón: no detecta un sesgo común a todo el lote.

### 15.3.7 Erratas y discrepancias detectadas en las fuentes primarias

1. **Rehidratación y secado incompatibles en placa compartida (F04, p. 8, frente a F05, p. 2).** El secado a 120 °C obligatorio en dos rutas del `BME280` supera el intervalo de trabajo del `AHT20`. No es errata de ninguna hoja por separado, pero sí un conflicto de integración.
2. **Valores de exactitud del `BME280` (F03, Tablas 2 y 4).** Las tolerancias aparecen en la columna típica, mientras el texto las denomina tolerancia de exactitud; no deben presentarse como máximos garantizados.
3. **Estado tras reinicio sin confirmación (F11).** La guía menciona tanto `INVALID` como `ABORTED` según la sección; PV-20 acepta cualquiera de los dos.
4. **Salida del `SEN0193` frente al intervalo del ADC (F15 frente a F07, Tabla 5-6).** 3,0 V de salida máxima frente a 2900 mV de intervalo efectivo.

---

## 15.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 15.5 — Matriz de decisiones del banco EOL, modos de fallo y mitigaciones verificables.**

| Subsistema | Decisión incorrecta | Modo de fallo | Mitigación |
|---|---|---|---|
| Regla de decisión | Aceptar hasta el límite de especificación | Unidades no conformes liberadas | Banda de guarda (Ec. 15.1) y cálculo de riesgo (Ec. 15.4) |
| Origen de límites | Usar un valor típico como máximo garantizado | Rechazos inexplicables o promesas falsas | Etiquetar S, SD o D y validar con piloto |
| Consumo | Un solo *shunt* para activo y sueño | Resolución inútil o unidad sin alimentación | Dos rangos con *bypass* y tara por unidad |
| Consumo | No restar la polarización de `VIN-` | Sueño sobrestimado en decenas de $\mu$A (Ec. 15.6) | Tara a la misma tensión y validación contra patrón superior |
| Rieles | Medir transmisión con `INA219` o multímetro | Caídas breves invisibles | Osciloscopio con disparo por nivel |
| *eFuses* | Grabar con el riel del regulador | Posible exceso de 3,3 V; grabación irreversible defectuosa | Alimentación del banco con regulador aislado (PV-25) |
| Metrología | Contrastar sensores recién soldados | Rechazos por deshidratación o calibraciones falsas | Rehidratación previa y registro de horas (PV-30) |
| ADC | Aplicar estímulo durante el encendido | Violación de la restricción de arranque | Fuente en 0 V hasta confirmar arranque |
| OTA | Verificar *rollback* solo en un estado distinto del de envío | Primera actualización de campo sin retorno | PV-22: comprobar el estado exacto de envío |
| OTA | Dejar la imagen defectuosa en una ranura | *Rollback* futuro hacia un binario de banco | Ciclo 3 de restauración y verificación de huellas |
| Utillaje | Líneas de comunicación conectadas durante el sueño | Corriente por diodos de protección | Alta impedancia y verificación con unidad patrón |
| Datos | Registrar solo pasa/no pasa | Imposible detectar deriva del proceso | Guardar valor, límite, versión e instrumento |
| Operación | Reintentar hasta aprobar | Riesgo de aceptación multiplicado | Un solo reintento documentado y cuarentena |
| Banco | Sin unidad patrón | Deriva del instrumento confundida con defectos | Unidad patrón al inicio de turno y tras cada intervención |

---

## 15.5 Caso de estudio cuantitativo: liberación de un lote de 500 nodos

### Planteamiento del problema

Se deben liberar 500 unidades por turno de 7 h útiles ($t_{\text{turno}} = 25\,200$ s) con disponibilidad $\eta_{\text{disp}} = 0{,}85$ y $t_{\text{man}} = 15$ s. Las distribuciones de población siguientes son **hipótesis del ejercicio**, pendientes de un piloto:

1. Riel en vacío: normal de media 3,300 V y desviación 0,0132 V (equivale a tomar la tolerancia típica de ±0,4 % de **F06** como una desviación).
2. Corriente de sueño: normal de media 20 $\mu$A y desviación 6 $\mu$A.
3. Error de humedad de cada sensor: normal centrada, desviación 1,5 % HR.

Se compara medir sin guarda y con guarda, y en humedad dos referencias ($U_{95}$ de 1,0 y 0,5 % HR).

### Resolución paso a paso

#### Paso 1 — Riel regulado

$\text{TUR} = (3{,}366 - 3{,}234)/(2 \times 0{,}005) = 13{,}2$. Sin guarda, la Ec. (15.4) da $P_{\text{FA}} \approx 1{,}4 \times 10^{-7}$ y $P_{\text{FR}} \approx 4{,}6 \times 10^{-7}$; con $g = 5$ mV, $3{,}6 \times 10^{-9}$ y $5{,}0 \times 10^{-6}$. Ambas opciones son holgadas. Sin embargo, la fracción de unidades con riel superior a 3,3 V es de 50 % en esta población: confirma que PV-25 no puede cumplirse con el regulador de la placa.

#### Paso 2 — Sueño profundo

La incertidumbre del canal se compone de cuantización ($1/\sqrt{12} = 0{,}289\ \mu$A), repetibilidad de la tara (0,5 $\mu$A, supuesta) y ganancia de 0,3 % sobre 16 $\mu$A tratada como rectangular (0,028 $\mu$A): $u_c = 0{,}578\ \mu$A y $U_{95} = 1{,}16\ \mu$A, redondeado a 1,2. Con la población supuesta y $U_{95} = 1{,}2$:

- sin guarda: $P_{\text{FA}} \approx 6{,}5 \times 10^{-4}$ y $P_{\text{FR}} \approx 9{,}0 \times 10^{-4}$;
- con $g = 1{,}2\ \mu$A: $P_{\text{FA}} \approx 1{,}5 \times 10^{-5}$ y $P_{\text{FR}} \approx 5{,}3 \times 10^{-3}$.

La guarda reduce más de 40 veces la falsa aceptación y cuesta unas 2,7 unidades conformes rechazadas por cada 500.

#### Paso 3 — Humedad: la prueba dominante

Con límite ±3 % HR y desviación 1,5 % HR, un 4,55 % de la población supuesta es no conforme. Por sensor:

| $U_{95}$ referencia | Guarda $g$ | $P_{\text{FA}}$ | $P_{\text{FR}}$ |
|---|---|---|---|
| 1,0 % HR | 0 | 0,98 % | 2,20 % |
| 1,0 % HR | 1,0 % HR | 0,025 % | 16,1 % |
| 0,5 % HR | 0 | 0,59 % | 0,89 % |
| 0,5 % HR | 0,5 % HR | 0,014 % | 5,48 % |

Con dos sensores independientes, la Ec. (15.10) da un falso rechazo combinado de 29,5 % con la referencia de 1,0 y guarda completa, frente a 10,7 % con la de 0,5. La inversión en una mejor referencia es la mejora de mayor retorno del banco. Por eso PV-31 y PV-32 exigen $g = 0{,}5$ y la Tabla 15.1 una cámara de ±0,5 % HR. La conclusión depende por entero de la dispersión supuesta.

#### Paso 4 — Tiempo de ciclo y puestos

La suma de los pasos E0 a E7 es $5 + 8 + 5 + 3 + 20 + 14 + 5 + 103{,}65 = 163{,}65$ s y $t_c = 178{,}65$ s. La Ec. (15.8) da $n = \lceil 500 \times 178{,}65 / (25\,200 \times 0{,}85) \rceil = \lceil 4{,}17 \rceil = 5$ puestos. La OTA representa el 58 % del ciclo. Ejecutarla en paralelo en un puesto múltiple, o acortar la imagen de prueba, tendría más efecto que cualquier optimización de las medidas eléctricas.

#### Paso 5 — Inventario en rehidratación

Con un turno diario de 500 unidades y $t_{\text{reh}} = 5{,}05$ días (121 h), la Ec. (15.9) da $N_{\text{inv}} \approx 2521$ unidades. La cámara de humedad, y no el puesto de EOL, puede ser el cuello de botella físico.

#### Paso 6 — Qué demuestran 500 aprobados

Si las 500 unidades superan el ciclo OTA sin ningún bloqueo, la cota superior al 95 % de la probabilidad de bloqueo por unidad es $1 - 0{,}05^{1/500} = 0{,}60\ \%$ (Sección 6.2.3, Ec. (6.5)). No demuestra que la probabilidad sea cero, ni cubre fallos que solo aparecen con red, temperatura o envejecimiento; para ellos sirve la observabilidad de la Sección 14.2.6 (Ecs. (14.9) y (14.10)).

### Script reproducible del caso de estudio

```python
"""Caso de estudio 15.5: riesgo de decisión, ciclo, puestos y presupuesto."""
import math


def phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def riesgos(li, ls, guarda, media, sigma, u95, n=4000):
    """Ec. (15.4) por regla del punto medio, separando las tres regiones."""
    u = u95 / 2.0

    def pa(x):
        return phi((ls - guarda - x) / u) - phi((li + guarda - x) / u)

    def integrar(a, b, f):
        h = (b - a) / n
        total = 0.0
        for i in range(n):
            x = a + (i + 0.5) * h
            dens = math.exp(-0.5 * ((x - media) / sigma) ** 2) \
                / (sigma * math.sqrt(2.0 * math.pi))
            total += dens * f(x) * h
        return total

    bajo, alto = media - 9 * sigma, media + 9 * sigma
    p_fa = integrar(min(bajo, li), li, pa) + integrar(ls, max(alto, ls), pa)
    p_fr = integrar(li, ls, lambda x: 1.0 - pa(x))
    return p_fa, p_fr


def cerca(a, b, tol=0.05):
    return abs(a - b) <= tol * abs(b)


# Rieles (Ec. 15.5)
vmin, vmax = 3.3 * 0.98 * 0.985, 3.3 * 1.02 * 1.015
assert (round(3.3 * 0.98, 3), round(3.3 * 1.02, 3)) == (3.234, 3.366)
assert (round(vmin, 3), round(vmax, 3)) == (3.185, 3.416)
assert round((3.366 - 3.234) / 0.010, 1) == 13.2
fa0, fr0 = riesgos(3.234, 3.366, 0.0, 3.3, 0.0132, 0.005)
fa1, fr1 = riesgos(3.234, 3.366, 0.005, 3.3, 0.0132, 0.005)
assert cerca(fa0, 1.4e-7) and cerca(fr0, 4.6e-7)
assert cerca(fa1, 3.6e-9) and cerca(fr1, 5.0e-6)

# Consumo: Tabla 15.2, Ec. 15.6 e incertidumbre
assert round(8 + 1.6 + 0.1 + 0.25 + 6, 2) == 15.95
assert round(16 + 4 + 0.3 + 0.25 + 15, 2) == 35.55
assert round(20 + 4.0 / 320e3 * 1e6, 1) == 32.5
u = math.sqrt(1 / 12 + 0.5 ** 2 + (0.003 * 16 / math.sqrt(3)) ** 2)
assert round(u, 3) == 0.578 and round(2 * u, 2) == 1.16
u_tx = math.sqrt((0.003 * 340) ** 2 / 3 + (0.001 * 340) ** 2 / 3
                 + 0.1 ** 2 / 12)
assert 1.2 < 2 * u_tx < 1.3
sa0, sr0 = riesgos(5, 40, 0.0, 20, 6, 1.2)
sa1, sr1 = riesgos(5, 40, 1.2, 20, 6, 1.2)
assert cerca(sa0, 6.5e-4) and cerca(sr0, 9.0e-4)
assert cerca(sa1, 1.5e-5) and cerca(sr1, 5.3e-3)
assert sa0 / sa1 > 40 and round(500 * sr1, 1) == 2.7

# Humedad
assert round(2 * (1 - phi(2.0)), 4) == 0.0455
esperado = {(1.0, 0.0): (0.0098, 0.0220), (1.0, 1.0): (0.00025, 0.161),
            (0.5, 0.0): (0.0059, 0.0089), (0.5, 0.5): (0.00014, 0.0548)}
res = {}
for (u95, g), (fa_e, fr_e) in esperado.items():
    fa, fr = riesgos(-3, 3, g, 0.0, 1.5, u95)
    res[(u95, g)] = (fa, fr)
    assert cerca(fa, fa_e) and cerca(fr, fr_e), (u95, g, fa, fr)
comb = {k: 1 - (1 - res[k][1]) ** 2 for k in ((1.0, 1.0), (0.5, 0.5))}
assert round(100 * comb[(1.0, 1.0)], 1) == 29.5
assert round(100 * comb[(0.5, 0.5)], 1) == 10.7

# Autoevaluacion B1-B5
assert round((3.6 - 3.0) / (2 * 0.05)) == 6
assert round(phi((38.8 - 40.5) / 0.6), 4) == 0.0023
assert round(phi((40 - 40.5) / 0.6), 2) == 0.20
assert round(0.320 / 0.340, 3) == 0.941
assert round(10e-6 / (0.320 / 0.340) * 1e6, 1) == 10.6
t2 = 512 * 0.070 + 8192 * 0.0008
tc2 = 15 + 60 + 3 * 42.39 + 12
assert round(t2, 2) == 42.39 and round(tc2, 2) == 214.17
assert math.ceil(500 * tc2 / 21420) == 5
assert round(100 * (1 - 0.995 ** 12), 2) == 5.84

# Estabilizacion, Flash, ciclo, puestos, inventario y cero fallos
assert round(8 * math.log(30 / 0.2), 1) == 40.1
assert round(30 * math.log(5 / 0.05)) == 138
l = 1476 * 1024
sec, pag = math.ceil(l / 4096), math.ceil(l / 256)
t_typ = sec * 0.070 + pag * 0.0008
t_max = sec * 0.500 + pag * 0.005
assert (sec, pag) == (369, 5904)
assert round(t_typ, 2) == 30.55 and round(t_max, 2) == 214.02
t_ota = 3 * 30.55 + 6 * 2
assert round(t_ota, 2) == 103.65
t_auto = 5 + 8 + 5 + 3 + 20 + 14 + 5 + t_ota
t_c = 15 + t_auto
n = math.ceil(500 * t_c / (25200 * 0.85))
assert round(t_auto, 2) == 163.65 and round(t_c, 2) == 178.65 and n == 5
assert round(100 * t_ota / t_c) == 58
assert round(500 * 121 / 24) == 2521
assert round(100 * (1 - 0.05 ** (1 / 500)), 2) == 0.60
print("puestos:", n, "| ciclo:", round(t_c, 2), "s | FR humedad:",
      round(100 * comb[(0.5, 0.5)], 1), "%")
```

---

## 15.6 Autoevaluación técnica

### A. Preguntas de diseño y validación

**A1.** Un banco verifica la unidad enviando el comando «autotest» y aprobando si responde «OK». Enumere tres defectos que no detectará y la medida independiente que los capturaría.

*Criterio de verificación:* Por ejemplo, riel fuera de tolerancia (el firmware no mide su propia alimentación con trazabilidad; PV-02 y PV-04), consumo de sueño excesivo (solo observable externamente; PV-15) y cristal desplazado (requiere analizador; PV-26). Cada respuesta debe indicar instrumento y límite.

**A2.** Un técnico mide el sueño con el *shunt* de 10 $\Omega$ sin tarar y obtiene 53 $\mu$A en todas las unidades. ¿Qué sospecha antes de rechazar el lote?

*Criterio de verificación:* La Ec. (15.6) predice del orden de 30 $\mu$A de corriente propia de `VIN-` más el *offset*, además del consumo real cercano a 20 $\mu$A. La coincidencia entre unidades sugiere un error sistemático. Debe leerse con la unidad desconectada, restar y contrastar con un patrón superior; también comprobar líneas de comunicación en alta impedancia.

**A3.** El ciclo 2 de OTA devuelve la unidad a la ranura anterior, pero `esp_ota_check_rollback_is_possible()` resulta `false` en el estado de envío. ¿Por qué es motivo de rechazo?

*Criterio de verificación:* PV-22 exige que el equipo en el estado exacto en que sale pueda revertir. Una prueba intermedia correcta no garantiza el estado final; según **F11** hace falta otra aplicación válida registrada en `otadata`. Deben revisarse los ciclos de restauración y el borrado de `otadata`.

**A4.** Para acortar la producción, se propone secar las placas completas a 120 °C y rehidratar a 25 °C y 75 % HR por 24 h. Evalúe.

*Criterio de verificación:* La ruta es válida para el `BME280` (**F04**, p. 8) pero expone al `AHT20` a 120 °C, fuera de su intervalo de trabajo (**F05**, p. 2). Se rechaza salvo autorización del fabricante o secado previo al montaje del `AHT20`. La ruta compatible es la ambiental de más de 5 días.

**A5.** El EOL aprueba un 100 % durante un mes. Dos semanas después, la telemetría muestra reinicios por *brownout* en campo. ¿Qué pruebas del EOL pudieron no cubrirlo y qué se cambia?

*Criterio de verificación:* PV-04 se mide a 25 °C, con batería simulada de baja impedancia y ráfaga de prueba controlada. Faltan impedancia de fuente representativa, temperatura y estado de descarga. Se añade una resistencia serie que emule la batería en el utillaje, se contrasta con los contadores y $V_{\text{BUS}}$ mínimo de las Secciones 14.2.2 y 14.2.4 y se revisa el diseño de alimentación.

### B. Problemas cuantitativos de cálculo

**B1.** Un parámetro tiene límites 3,0 y 3,6 V y se mide con $U_{95} = 0{,}05$ V y $k_g = 1$. Calcule la zona de aceptación y la TUR.

*Criterio de verificación:* $A_L = 3{,}05$ V, $A_U = 3{,}55$ V; $\text{TUR} = 0{,}6/0{,}1 = 6$, mayor que 4.

**B2.** Una unidad tiene valor verdadero de sueño 40,5 $\mu$A, $L_U = 40\ \mu$A, $g = 1{,}2$ y $u_c = 0{,}6\ \mu$A. Calcule la probabilidad de aceptarla (el límite inferior es irrelevante), con y sin guarda.

*Criterio de verificación:* Con guarda, $\Phi((38{,}8 - 40{,}5)/0{,}6) = \Phi(-2{,}83) \approx 0{,}0023$. Sin guarda, $\Phi((40 - 40{,}5)/0{,}6) = \Phi(-0{,}833) \approx 0{,}20$.

**B3.** ¿Cuál es la resistencia *shunt* máxima que permite medir 340 mA en el PGA ÷8 sin saturar y qué corriente representa entonces una cuenta de 10 $\mu$V?

*Criterio de verificación:* $R_{\max} = 0{,}320/0{,}340 = 0{,}941\ \Omega$; una cuenta equivale a 10,6 $\mu$A. Sigue siendo insuficiente para resolver con confianza decenas de $\mu$A con el *offset* de **F02**, de ahí los dos rangos.

**B4.** Si la imagen creciera a 2048 KiB, calcule el tiempo típico de escritura y el nuevo tiempo de ciclo con tres escrituras y seis reinicios de 2 s.

*Criterio de verificación:* 512 sectores y 8192 páginas: $512 \times 0{,}070 + 8192 \times 0{,}0008 = 35{,}84 + 6{,}5536 = 42{,}39$ s. $t_{\text{OTA}} = 3 \times 42{,}39 + 12 = 139{,}17$ s y $t_c = 15 + 60 + 139{,}17 = 214{,}17$ s. Como $500 \times 214{,}17 / 21\,420 = 4{,}9993$, bastan nominalmente 5 puestos, sin ningún margen: en la práctica se necesita un sexto.

**B5.** Doce pruebas independientes tienen cada una 0,5 % de falso rechazo. Calcule el falso rechazo total y las unidades conformes rechazadas en un lote de 500.

*Criterio de verificación:* $1 - 0{,}995^{12} = 5{,}84\ \%$, unas 29 unidades.

---

## 15.7 Resumen de estado

1. El banco EOL combina estímulos y medidas independientes del firmware, con incertidumbres exigidas por diseño, utillaje en alta impedancia y secuencia de dos estaciones separadas por la rehidratación.
2. Cada límite se clasifica como de fuente (S), derivado (SD) o de diseño (D), y la aceptación se estrecha con bandas de guarda cuyo riesgo $P_{\text{FA}}$ y $P_{\text{FR}}$ se calcula sobre distribuciones que deben validarse con un lote piloto.
3. El consumo exige dos rangos de *shunt* y tara por la polarización de `VIN-` del `INA219`; la tensión del `MCP1700` puede superar el máximo de 3,3 V para grabar *eFuses*, y el secado a 120 °C es incompatible con el `AHT20` montado.
4. El protocolo OTA verifica *rollback* por diagnóstico y por corte, preserva `secure_version` y comprueba que el estado exacto de envío admite revertir.
5. La lista PV-01 a PV-37 cierra la obra con criterios numéricos trazables y enlaza cada unidad liberada con la telemetría de flota; en el ejercicio de 500 unidades por turno dominan el falso rechazo de humedad, la OTA en el tiempo de ciclo y el inventario en rehidratación.
