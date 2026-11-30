# Capítulo 14 — Telemetría de diagnóstico remoto y observabilidad de flota en producción

**Módulo 5 — Pruebas de validación, depuración de campo y ciclo de vida en producción**

**Prerrequisitos:** Capítulos 4, 5, 8, 9 y 13 (Secciones 4.2.2 a 4.2.4, Secciones 5.2.1 a 5.2.3, Sección 8.2, Sección 9.2, Secciones 13.2.2 y 13.3.2).

**Fuentes primarias de este capítulo:**
- Texas Instruments (2011). *INA219 Zerø-Drift, Bi-Directional Current/Power Monitor with I2C Interface* (SBOS448F). Archivo: `fuentes/INA219_Datasheet.pdf` (**F02**), pp. 3–4, 10, 15–18, 26–31.
- Bosch Sensortec (2024). *BME280 Data sheet* (BST-BME280-DS001-24). Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), Tablas 2–4 y 18, pp. 8–12 y 27.
- Aosong Electronics / ASAIR (2020). *AHT20 Product Manual*. Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), Tablas 1–3, pp. 2 y 5–9.
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tablas 5-7 y 5-11 (pp. 66 y 68).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), pp. 408, 526–528, 566, 574–576, 585, 593, 602–603 y 617–618.
- Espressif Systems (2026). *Partition Tables — ESP-IDF Programming Guide v6.1.1*. Archivo: `fuentes/ESP_IDF_Partition_Tables.html` (**F10**).
- Espressif Systems (2026). *Over The Air Updates (OTA) — ESP-IDF Programming Guide v6.1.1*. Archivo: `fuentes/ESP_IDF_OTA_Rollback.html` (**F11**).
- Espressif Systems (2026). *Secure Boot v2 — ESP-IDF Programming Guide v6.1.1*. Archivo: `fuentes/ESP_IDF_Secure_Boot_v2.html` (**F13**).
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- Espressif Systems (2026). *Watchdogs — ESP-IDF Programming Guide v6.1.1*. Archivo: `fuentes/ESP_IDF_Watchdogs.html` (**F20**).

---

## 14.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Diseñar** una trama de salud (*heartbeat*) de longitud fija de 63 bytes, versionada y protegida por suma de verificación, que distinga contadores monotónicos, medidas instantáneas y estados, y cuyos incrementos se reconstruyan sin ambigüedad aun con tramas perdidas. Se verifica en la sección 14.3 y el problema B1.
2. **Decodificar** la causa del último reinicio a partir de `RTC_CNTL_RTC_RESET_STATE_REG` y clasificarla según la Tabla 7.1-1 de **F08**, declarando explícitamente qué fallos el código de hardware no permite distinguir. Se verifica en la sección 14.2.2 y las preguntas A1 y A2.
3. **Dimensionar** una estrategia de persistencia de contadores que combine registros de retención RTC y almacenamiento NVS, calculando la vida útil de la memoria Flash en el peor caso. Se verifica con el problema B2 y el caso de estudio 14.5.
4. **Medir** con el `INA219` la tensión de bus y las corrientes pico y media durante la transmisión de radiofrecuencia, cuantificando la duración mínima de ráfaga que garantiza la captura del pico. Se verifica con el problema B3 y la pregunta A3.
5. **Construir** indicadores de plausibilidad metrológica y reglas de alarma de flota (nodo silencioso, exceso de reinicios, discrepancia entre sensores) con tasas de falsa alarma calculadas antes del despliegue. Se verifica con los problemas B4 y B5 y las preguntas A4 y A5.

### Alcance técnico

- **Incluye:** el modelo de datos de salud del nodo, la lectura y clasificación de la causa de reinicio, la persistencia de contadores, el estado y la huella de la partición OTA activa, el muestreo eléctrico durante la transmisión, la plausibilidad cruzada de `BME280` y `AHT20`, la exportación de los contadores de recuperación I2C y las reglas estadísticas básicas de observabilidad en el servidor.
- **No incluye:** la pila de transporte (Wi-Fi, MQTT, HTTPS o TLS), la autenticación de dispositivos ni el diseño de la plataforma de ingestión; el capítulo trata la trama como un bloque opaco de bytes que el transporte entrega o pierde. Las interfaces de esas pilas no constan en las fuentes del libro [VERIFICAR EN FUENTE: API de transporte de ESP-IDF seleccionada y sus garantías de entrega e integridad]. Tampoco se desarrollan los límites de aceptación de fin de línea, que pertenecen a las Secciones 15.2 y 15.3.

---

## 14.2 Fundamento físico, matemático y normativo

### 14.2.1 Modelo de observabilidad: contadores, medidas y estados

Un nodo desplegado no puede inspeccionarse con osciloscopio. Todo diagnóstico posterior depende de lo que el firmware haya decidido registrar antes del fallo. Conviene separar tres clases de dato, porque cada una tiene reglas distintas de agregación y de tolerancia a pérdidas:

**Tabla 14.1 — Clases de datos de salud y reglas de agregación en servidor (criterio de diseño propio).**

| Clase | Ejemplos en este capítulo | Efecto de perder una trama | Agregación correcta |
|---|---|---|---|
| Contador monotónico | arranques, reinicios por clase, recuperaciones I2C | Ninguno si la siguiente trama llega: el incremento acumulado se conserva | Diferencia modular entre tramas consecutivas recibidas |
| Medida instantánea | $V_{\text{BUS}}$, corriente pico, corriente media, residuos de plausibilidad | Se pierde la muestra | Percentiles por nodo y por cohorte |
| Estado | estado OTA, ranura activa, huella de imagen, versión de seguridad | Se recupera con la siguiente trama | Último valor recibido, con su antigüedad |

La consecuencia de diseño es que **los eventos deben viajar como contadores acumulados y no como mensajes de evento aislados**. Si el contador tiene $m$ bits, el servidor reconstruye el número de eventos ocurridos entre dos tramas recibidas $k-1$ y $k$ mediante la diferencia modular:

$$
\Delta c_k = \left(c_k - c_{k-1}\right) \bmod 2^{m}
\tag{14.1}
$$

donde:
- $\Delta c_k$ es el número de eventos reconstruido entre las dos tramas, adimensional;
- $c_k$ y $c_{k-1}$ son los valores del contador en la trama actual y en la anterior recibida, adimensionales;
- $m$ es el ancho del contador en bits (16 en los contadores de eventos de este capítulo).

La Ec. (14.1) es exacta solo si el incremento verdadero es menor que $2^{m}$ y el contador no se ha reiniciado entre ambas tramas. La primera condición se cumple holgadamente para eventos poco frecuentes. La segunda es la que falla en la práctica: un *Chip Reset* borra la memoria interna, y un contador alojado solo en memoria volátil vuelve a cero. El servidor debe detectar ese caso con un segundo contador persistente, el de arranques, y descartar la diferencia cuando la época del contador volátil haya cambiado. Una caída del contador de arranques (que por diseño es persistente) indica un borrado de NVS, una reprogramación o una trama de otro nodo, y debe levantar una alarma propia.

### 14.2.2 Causa del último reinicio

El TRM del ESP32-S3 define cuatro niveles de reinicio (*CPU Reset*, *Core Reset*, *System Reset* y *Chip Reset*) e indica que todos salvo *Chip Reset* conservan los datos almacenados en la memoria interna [F08, Sección 7.1.1, p. 526]. El *Core Reset* reinicia el sistema digital completo excepto el dominio RTC, mientras que el *System Reset* incluye además el RTC [F08, Sección 7.1.3, p. 527].

La causa se lee en `RTC_CNTL_RTC_RESET_STATE_REG`, en el desplazamiento `0x0038` sobre la base `0x6000_8000` del bloque de gestión de bajo consumo [F08, Tabla 4.3-3, p. 408; p. 585]. El campo `RTC_CNTL_RESET_CAUSE_PROCPU` ocupa los bits `[5:0]` y guarda la causa de CPU0; `RTC_CNTL_RESET_CAUSE_APPCPU` ocupa los bits `[11:6]` y guarda la de CPU1; ambos son de solo lectura [F08, Registro 10.12, p. 593]. La Tabla 14.2 reproduce las 17 fuentes de la Tabla 7.1-1 y les asigna una clase de telemetría, que es una decisión propia de este libro.

**Tabla 14.2 — Códigos de reinicio del ESP32-S3 y clase de telemetría asignada (códigos y tipos de F08, Tabla 7.1-1, p. 528; clases de diseño propio).**

| Código | Fuente según F08 | Tipo de reinicio | Clase de telemetría | ¿Cuenta como anomalía? |
|---|---|---|---|---|
| `0x01` | *Chip reset* | *Chip Reset* | Encendido | Depende del contexto |
| `0x03` | *Software system reset* | *Core Reset* | Software | Solo si no era intencional |
| `0x05` | *Deep-sleep reset* | *Core Reset* | Sueño profundo | No |
| `0x07` | `MWDT0` *core reset* | *Core Reset* | *Watchdog* | Sí |
| `0x08` | `MWDT1` *core reset* | *Core Reset* | *Watchdog* | Sí |
| `0x09` | `RWDT` *core reset* | *Core Reset* | *Watchdog* | Sí |
| `0x0B` | `MWDT0` *CPUx reset* | *CPU Reset* | *Watchdog* | Sí |
| `0x0C` | *Software CPUx reset* | *CPU Reset* | Software | Solo si no era intencional |
| `0x0D` | `RWDT` *CPUx reset* | *CPU Reset* | *Watchdog* | Sí |
| `0x0F` | *Brown-out system reset* | *Chip* o *System Reset* | Caída de tensión | Sí |
| `0x10` | `RWDT` *system reset* | *System Reset* | *Watchdog* | Sí |
| `0x11` | `MWDT1` *CPUx reset* | *CPU Reset* | *Watchdog* | Sí |
| `0x12` | *Super Watchdog reset* | *System Reset* | *Watchdog* | Sí |
| `0x13` | *GLITCH reset* | *System Reset* | Integridad | Sí |
| `0x14` | *eFuse reset* (error CRC) | *Core Reset* | Integridad | Sí |
| `0x15` | *USB (UART) reset* | *Core Reset* | USB | No en banco; sí en campo |
| `0x16` | *USB (JTAG) reset* | *Core Reset* | USB | No en banco; sí en campo |

Cuatro limitaciones deben quedar escritas en el contrato de la telemetría, porque ninguna se resuelve con más código en el servidor:

1. **`0x01` es ambiguo.** Una nota de la Tabla 7.1-1 declara que el *Chip Reset* puede dispararlo el encendido, el detector de *brownout* o el *Super Watchdog* [F08, p. 528]. Un nodo que reporta `0x01` en campo sin que nadie haya cambiado la batería puede estar sufriendo caídas de tensión.
2. **El registro de *brownout* depende de la configuración.** Con `mode0`, el campo `RTC_CNTL_BROWN_OUT_RST_SEL` elige entre reiniciar el chip (`0`) o el sistema (`1`) [F08, p. 576]. Como un *Chip Reset* borra la memoria interna, la selección afecta a qué contadores sobreviven. Debe fijarse y documentarse; el valor que emplea ESP-IDF no consta en las fuentes [VERIFICAR EN FUENTE: configuración de `RTC_CNTL_BROWN_OUT_RST_SEL` y manejador de *brownout* aplicados por ESP-IDF v6.1.1].
3. **Un reinicio por software no dice por qué ocurrió.** Los códigos `0x03` y `0x0C` cubren tanto un `esp_restart()` planificado como una recuperación decidida por el firmware. Además, el *Interrupt Watchdog* invoca por defecto el manejador de pánico y solo en una segunda etapa fuerza un reinicio por hardware [F20, sección *Interrupt Watchdog Timer*]; el código final observado puede ser entonces de software y no `0x08`. El *Task Watchdog*, por defecto, solo imprime un aviso y continúa, salvo que se habilite `CONFIG_ESP_TASK_WDT_PANIC` [F20, nota de *Task Watchdog Timer*]. La asignación entre cada *watchdog* de ESP-IDF y el código leído debe comprobarse por inyección de fallos (Sección 6.2.1) con la configuración de producción [VERIFICAR EN FUENTE: códigos de reinicio resultantes tras el manejador de pánico de ESP-IDF v6.1.1].
4. **La intención debe anotarse antes de reiniciar.** La solución práctica es escribir una marca de intención en un registro de retención antes de cualquier reinicio deliberado y borrarla en el arranque siguiente. Un `0x03` sin marca se cuenta como reinicio por software inesperado.

### 14.2.3 Persistencia: registros de retención frente a NVS

El dominio RTC dispone de ocho registros de retención de 32 bits siempre alimentados, no afectados por ningún modo de bajo consumo [F08, Sección 10.3, p. 566]: `RTC_CNTL_RTC_STORE0_REG` a `STORE3_REG` en `0x0050`–`0x005C` y `STORE4_REG` a `STORE7_REG` en `0x00C0`–`0x00CC` [F08, p. 585]. Su coste de escritura es nulo en términos de desgaste, pero tienen tres restricciones:

- Capacidad total de 32 bytes, compartida con otros usos. El TRM documenta que el procedimiento de arranque desde memoria RTC emplea `STORE6` y `STORE7`, y que el bit 0 de `STORE4` controla los mensajes de la ROM [F08, pp. 536 y 582]; el arnés de la Sección 6.3.2 usa también `STORE6`. Qué registros reserva ESP-IDF para sí debe confirmarse antes de elegir [VERIFICAR EN FUENTE: uso de `RTC_CNTL_RTC_STORE0`–`STORE7` por ESP-IDF v6.1.1 en ESP32-S3].
- Sobreviven a un *Core Reset* porque este no reinicia el RTC [F08, p. 527]. Frente a un *System Reset*, que sí incluye el RTC, o a un *Chip Reset*, no debe suponerse conservación [VERIFICAR EN FUENTE: valor de los registros de retención tras *System Reset* y *Chip Reset*].
- No sustituyen al almacenamiento no volátil ante una pérdida de alimentación.

La partición `nvs` está destinada al uso de la API NVS, y la guía recomienda reservar al menos `0x3000` bytes [F10, sección *SubType*]. Las fuentes del libro no documentan la organización interna de NVS (páginas, nivelación de desgaste ni tamaño de entrada) [VERIFICAR EN FUENTE: formato interno, nivelación de desgaste y coste de `nvs_commit()` en la biblioteca NVS de ESP-IDF v6.1.1]. Se adopta por tanto una **cota pesimista de diseño**: cada confirmación consume como máximo un ciclo de borrado de un sector y los borrados se reparten entre los $n_{\text{sec}}$ sectores de la partición. Con ella, la vida útil en años es:

$$
t_{\text{vida,NVS}} = \frac{N_{\text{PE}} \cdot n_{\text{sec}}}{365{,}25 \cdot r_{\text{commit}}}
\tag{14.2}
$$

donde:
- $t_{\text{vida,NVS}}$ es el tiempo hasta agotar los ciclos nominales de la Flash, en años;
- $N_{\text{PE}}$ es el número de ciclos de programación y borrado, 100 000 según los datos del proveedor de memoria recogidos en **F07** (Tabla 5-11, p. 68);
- $n_{\text{sec}}$ es el número de sectores de 4 KiB de la partición, adimensional;
- $r_{\text{commit}}$ es la tasa media de confirmaciones, en confirmaciones por día.

La cota solo es válida si la biblioteca efectivamente nivela el desgaste entre sectores; si concentrara las escrituras en un único sector, habría que sustituir $n_{\text{sec}}$ por 1. La política de escritura que reduce $r_{\text{commit}}$ consiste en acumular en RAM de retención y confirmar en NVS solo ante un evento anómalo o al cumplirse un periodo de volcado $T_{\text{flush}}$:

$$
r_{\text{commit}} = r_{\text{anom}} + \frac{86400}{T_{\text{flush}}}
\tag{14.3}
$$

donde:
- $r_{\text{anom}}$ es la tasa de eventos anómalos que fuerzan un volcado inmediato, en eventos por día;
- $T_{\text{flush}}$ es el periodo de volcado ordinario, en s.

El precio es explícito: ante un *Chip Reset* se pierden como máximo los incrementos acumulados desde el último volcado. Los reinicios por sueño profundo (`0x05`) nunca deben disparar una escritura: ocurren en cada ciclo normal.

### 14.2.4 Métricas eléctricas durante la transmisión

El `INA219` entrega la tensión de bus, medida en `VIN-` respecto de masa, con un paso fijo de 4 mV, y la caída en la resistencia *shunt* con un paso de 10 $\mu$V [F02, p. 3]. El registro de tensión de bus `0x02` requiere desplazar tres bits a la derecha antes de multiplicar; sus bits 1 y 0 son `CNVR` (conversión lista) y `OVF` (desbordamiento matemático) [F02, pp. 23 y 30]. Los registros se transmiten con el byte más significativo primero [F02, p. 10]. Para evitar depender del registro de calibración en la ruta de diagnóstico, la corriente se calcula directamente a partir del registro de *shunt* `0x01`:

$$
I = \frac{D_{\text{SH}} \cdot 10\ \mu\text{V}}{R_{\text{SHUNT}}}, \qquad V_{\text{BUS}} = \left\lfloor \frac{D_{\text{BUS}}}{8} \right\rfloor \cdot 4\ \text{mV}
\tag{14.4}
$$

donde:
- $D_{\text{SH}}$ es el contenido con signo en complemento a dos del registro `0x01`, en cuentas;
- $D_{\text{BUS}}$ es el contenido del registro `0x02`, en cuentas;
- $R_{\text{SHUNT}}$ es la resistencia de muestreo, en $\Omega$.

Los pesos de 10 $\mu$V y 4 mV son los de la especificación y del formato de los registros. Las páginas consultadas no detallan cómo se alinean o escalan esos registros cuando se selecciona una resolución de 9 a 11 bits, que es la que se usa más adelante para capturar ráfagas [VERIFICAR EN DATASHEET: escalado de los registros `0x01` y `0x02` del INA219 con resolución de 9 a 11 bits]. Antes de confiar en la configuración rápida debe compararse, con una corriente continua conocida, la lectura en esa resolución con la de 12 bits.

Con $R_{\text{SHUNT}} = 0{,}1\ \Omega$ cada cuenta de *shunt* equivale a 100 $\mu$A, que es exactamente la unidad de los campos de corriente de la trama. El error de medida de corriente especificado a 25 °C es de ±0,5 % máximo en la versión A y ±0,3 % en la B, y el de tensión de bus de ±0,5 % máximo [F02, p. 3]; a esos errores se suma la tensión de *offset*, que con PGA ÷8 llega a ±200 $\mu$V (A) o ±100 $\mu$V (B), es decir, 2 mA o 1 mA sobre 0,1 $\Omega$ [F02, p. 3].

#### Captura del pico con un convertidor integrador

El `INA219` convierte con un ADC $\Delta\Sigma$ [F02, p. 15]: cada resultado representa la señal integrada durante el tiempo de conversión, no una muestra instantánea. Los tiempos de conversión son 84, 148, 276 y 532 $\mu$s (típicos) para 9, 10, 11 y 12 bits, con máximos de 93, 163, 304 y 586 $\mu$s [F02, pp. 3 y 27]. Si se modela cada resultado como el promedio de la ventana, una ráfaga rectangular de duración $d_{\text{TX}}$ superpuesta a una corriente de base produce, en el mejor alineamiento:

$$
I_{\text{rep}} = I_{\text{base}} + \left(I_{\text{pk}} - I_{\text{base}}\right) \cdot \min\!\left(1,\ \frac{d_{\text{TX}}}{t_{\text{conv}}}\right)
\tag{14.5}
$$

donde:
- $I_{\text{rep}}$ es la mayor lectura posible, en A;
- $I_{\text{base}}$ e $I_{\text{pk}}$ son las corrientes antes y durante la ráfaga, en A;
- $t_{\text{conv}}$ es el tiempo de conversión del canal de *shunt*, en s.

En modo continuo de *shunt* y bus, las ventanas de *shunt* se repiten con un periodo $T_s$ igual a la suma de ambos tiempos de conversión. Si el instante de inicio de la ráfaga es uniforme respecto de ese periodo, una ventana completa queda contenida en la ráfaga cuando la espera hasta el siguiente inicio de ventana no supera $d_{\text{TX}} - t_{\text{conv}}$. La probabilidad de que una ráfaga proporcione al menos una lectura con el pico completo es:

$$
p_{\text{pico}} = \min\!\left(1,\ \max\!\left(0,\ \frac{d_{\text{TX}} - t_{\text{conv}}}{T_s}\right)\right)
\tag{14.6}
$$

y la captura queda garantizada solo si $d_{\text{TX}} \ge T_s + t_{\text{conv}}$. Con 9 bits en bus y 10 bits en *shunt*, usando tiempos máximos, $T_s = 93 + 163 = 256\ \mu$s y la garantía exige $d_{\text{TX}} \ge 419\ \mu$s. Tras $n_{\text{r}}$ ráfagas con fases independientes, la probabilidad de haber capturado al menos un pico completo es $1 - (1 - p_{\text{pico}})^{n_{\text{r}}}$. Las duraciones reales de las ráfagas Wi-Fi dependen de la modulación, del tamaño de trama y de la pila, y no constan en las fuentes [VERIFICAR EN FUENTE: duración de ráfagas de transmisión 802.11 del firmware concreto, medida con osciloscopio]. Además, el microcontrolador debe leer cada resultado antes de que sea sobrescrito; la tasa efectiva de lectura depende del controlador I2C y debe medirse.

Los valores de referencia para juzgar el resultado son los de **F07**: en transmisión 802.11b a 1 Mbps y 21 dBm, 340 mA de pico, medidos a 3,3 V, 25 °C y ciclo de trabajo del 100 % [F07, Tabla 5-7, p. 66]. El campo "corriente pico" de la trama es, por tanto, una **cota inferior** del pico real y así debe rotularse en el servidor.

La media se estima como $\bar I = \frac{1}{n}\sum_{j=1}^{n} I_j$ sobre las $n$ lecturas de la ventana. Esta media cubre únicamente el intervalo observado; no es la corriente media del ciclo $I_{\text{avg}}$ del presupuesto energético (Sección 9.2.3, Ec. (9.5)). Finalmente, el propio monitor consume 1 mA máximo activo frente a 15 $\mu$A máximo en *power-down* [F02, p. 4], de modo que el firmware debe devolverlo a *power-down* antes de dormir.

### 14.2.5 Plausibilidad metrológica

Un sensor puede responder con `ACK`, entregar un CRC correcto y aun así mentir. La telemetría debe incluir indicadores que no requieran un patrón externo:

**Comprobaciones de rango y de reposo.** El `BME280` se especifica para presiones de 300 a 1100 hPa con exactitud plena entre 0 y 65 °C [F03, Tablas 3 y 4, pp. 10–12]. Sus registros de datos tienen como valor de reinicio `0x80` en `press_msb`, `temp_msb` y `hum_msb` y `0x00` en los bytes menores [F03, Tabla 18, p. 27]. Una lectura cruda de presión o temperatura igual a `0x80000`, o de humedad igual a `0x8000`, indica con alta probabilidad que se leyó antes de convertir, que el canal está omitido o que el sensor se reinició. Una secuencia de palabras crudas de 20 bits idénticas durante muchos ciclos es otra señal de congelamiento; el umbral de repeticiones depende del ruido observado en cada diseño y se fija como criterio propio (aquí, 8 ciclos).

**Redundancia cruzada.** Cuando `BME280` y `AHT20` comparten cápsula ventilada, la diferencia entre sus lecturas tiene una dispersión esperable. Las tolerancias de partida son: humedad relativa ±3 % HR para el `BME280` entre 20 y 80 % HR a 25 °C, incluida la histéresis (figura en la columna típica) [F03, Tabla 2, p. 9], y ±2 % HR típica con máximo de ±3 % HR entre 20 y 80 % HR para el `AHT20` [F05, Tabla 1 y Figura 2, p. 2]; temperatura ±0,5 °C a 25 °C para el `BME280` [F03, Tabla 4, p. 11] y ±0,3 °C típica, del orden de ±0,5 °C máximo en la zona central, para el `AHT20` [F05, Tabla 3 y Figura 3, p. 2]. Si se interpreta cada tolerancia $a_i$ como el semiancho de una distribución rectangular (hipótesis de diseño propia), la puntuación normalizada de la diferencia es:

$$
z = \frac{\left(x_{\text{A}} - x_{\text{B}}\right) - b_{\text{fab}}}{\sqrt{\left(a_{\text{A}}^2 + a_{\text{B}}^2\right)/3}}
\tag{14.7}
$$

donde:
- $z$ es la discrepancia normalizada, adimensional;
- $x_{\text{A}}$ y $x_{\text{B}}$ son las dos lecturas de la misma magnitud, en % HR o °C;
- $b_{\text{fab}}$ es el sesgo individual medido en fin de línea para ese par concreto, en la misma unidad;
- $a_{\text{A}}$ y $a_{\text{B}}$ son los semianchos de tolerancia de cada sensor, en la misma unidad.

Con $a = 3$ % HR en ambos, el denominador vale 2,449 % HR y el umbral $|z| > 3$ equivale a 7,35 % HR. Para temperatura, con $a = 0{,}5$ °C en ambos, equivale a 1,22 °C. La corrección $b_{\text{fab}}$ es necesaria porque **F03** advierte que la temperatura interna del `BME280` depende de la temperatura de la placa y del autocalentamiento y suele estar por encima de la ambiente [F03, nota 7 de la Tabla 4, p. 12]. La Ec. (14.7) detecta desacuerdo, **no identifica cuál sensor falla** ni detecta una deriva común a ambos.

**Persistencia.** Un único valor fuera de umbral no debe levantar una alarma. Si cada evaluación supera el umbral por azar con probabilidad $p_1$ y las evaluaciones son independientes, exigir al menos $M$ excesos en una ventana de $W$ evaluaciones produce:

$$
P_{\text{FA}} = \sum_{j=M}^{W} \binom{W}{j}\, p_1^{\,j} \left(1 - p_1\right)^{W-j}
\tag{14.8}
$$

donde $P_{\text{FA}}$ es la probabilidad de falsa alarma por ventana. La independencia es una hipótesis optimista: condensación, gradientes térmicos o un sesgo mal corregido producen excesos correlacionados. La Ec. (14.8) fija el suelo teórico, y la tasa real debe medirse en un lote piloto.

### 14.2.6 Observabilidad de flota

**Nodo silencioso.** La ausencia de tramas es la señal más importante, porque es la única que un nodo muerto puede emitir. Sea $N$ el número de nodos, $T_{\text{hb}}$ el periodo de latido y $p_L$ la probabilidad de pérdida de una trama, supuesta independiente. Una alarma tras $k$ pérdidas consecutivas se dispara falsamente cuando una trama recibida va seguida de $k$ pérdidas; la tasa esperada de falsas alarmas por día es:

$$
r_{\text{FA,sil}} = N \cdot \frac{86400}{T_{\text{hb}}} \cdot \left(1 - p_L\right) p_L^{\,k}
\tag{14.9}
$$

y el retardo de detección es del orden de $k \cdot T_{\text{hb}}$. Elegir $k$ es intercambiar rapidez por ruido, y la elección es cuantitativa. Las pérdidas por caída del punto de acceso afectan a muchos nodos a la vez y violan la independencia: una regla de supresión por pasarela debe agrupar los silencios simultáneos en un único incidente.

**Exceso de reinicios en una cohorte.** Si la tasa base de reinicios anómalos es $\lambda_0$ por nodo y día, el número observado en $N_c$ nodos durante $t_d$ días se modela como Poisson de media $\mu = \lambda_0 N_c t_d$. Se declara anomalía cuando el recuento alcanza el menor entero $k_{\text{al}}$ que cumple:

$$
\Pr\left(X \ge k_{\text{al}}\right) = 1 - \sum_{j=0}^{k_{\text{al}}-1} \frac{e^{-\mu}\mu^{j}}{j!} \le \alpha_{\text{FA}}
\tag{14.10}
$$

donde $\alpha_{\text{FA}}$ es la probabilidad de falsa alarma tolerada por evaluación y $X$ el recuento de reinicios. Este criterio complementa, sin reemplazar, la cota de cero fallos usada antes de liberar una versión (Sección 6.2.3, Ec. (6.5)).

**Identidad de la imagen.** La cadena de versión es informativa pero no única. La huella inequívoca es el resumen SHA-256 del contenido de la imagen que el bloque de firma de *Secure Boot v2* almacena en los bytes 4 a 35 [F13, *Signature Block Format*]. Para transmitir solo los primeros $b$ bits, la probabilidad de que dos de entre $n_{\text{img}}$ imágenes distintas coincidan se aproxima, para valores pequeños, por:

$$
p_{\text{col}} \approx \frac{n_{\text{img}}\left(n_{\text{img}} - 1\right)}{2^{\,b+1}}
\tag{14.11}
$$

Con $b = 64$ y 10 000 compilaciones resulta $p_{\text{col}} \approx 2{,}7 \times 10^{-12}$. La truncación identifica imágenes; no autentica nada, función que corresponde a la verificación de firma (Sección 5.2.3).

---

## 14.3 Implementación práctica paso a paso

### 14.3.1 Contrato de la trama de salud

La trama tiene longitud fija, codificación *little-endian* y un primer byte de versión de esquema, para que el servidor pueda convivir con varias generaciones de firmware. Todos los campos y escalas son decisiones de diseño propias.

**Tabla 14.3 — Trama de salud, esquema `0x01`, 63 bytes.**

| Desplazamiento | Tamaño (B) | Campo | Unidad o codificación |
|---|---|---|---|
| 0 | 1 | `schema` | `0x01` |
| 1 | 1 | `flags` | bit 0: marca de intención presente; bit 1: rama externa aislada |
| 2 | 4 | `node_id` | identificador asignado en fabricación |
| 6 | 2 | `seq` | contador de tramas emitidas |
| 8 | 4 | `uptime_s` | s desde el último arranque que no fue por sueño profundo |
| 12 | 4 | `boot_count` | arranques que no son `0x05`, persistente |
| 16 | 2 | `rst_pro`, `rst_app` | códigos de la Tabla 14.2, un byte cada uno |
| 18 | 8 | reinicios | *brownout*, *watchdog*, software inesperado, integridad (`uint16`) |
| 26 | 6 | recuperaciones I2C | *bus clear*, *soft reset*, ciclos de potencia (`uint16`) |
| 32 | 1 | `ota_state` | codificación propia (0 sin dato, 1 nueva, 2 pendiente, 3 válida, 4 inválida, 5 abortada) |
| 33 | 1 | `ota_slot` | número de ranura en ejecución |
| 34 | 2 | `secure_version` | versión de seguridad de la aplicación |
| 36 | 1 | `last_invalid_slot` | `0xFF` si no hay ninguna |
| 37 | 1 | `ina_flags` | bit 0: `OVF`; bit 1: error de lectura |
| 38 | 8 | `image_fp` | primeros 8 bytes del SHA-256 de la imagen |
| 46 | 4 | `vbus_min_mv`, `vbus_avg_mv` | mV |
| 50 | 4 | `i_peak`, `i_avg` | unidades de 100 $\mu$A |
| 54 | 2 | `n_samples` | lecturas usadas |
| 56 | 4 | `dt_centi_c`, `drh_centi_pct` | centésimas de °C y de % HR, con signo |
| 60 | 2 | `plaus_flags` | un bit por indicador de plausibilidad |
| 62 | 1 | `crc8` | $x^8 + x^5 + x^4 + 1$, semilla `0xFF` |

El CRC reutiliza el polinomio documentado para el `AHT20` [F05, Sección 5.4, p. 8] por economía de código. Detecta cualquier error de un solo bit y cualquier ráfaga de hasta 8 bits, pero no sustituye la integridad criptográfica del transporte.

### 14.3.2 Núcleo portable en C

El núcleo no incluye cabeceras de ESP-IDF, de modo que puede compilarse y probarse en el equipo de desarrollo. **Suposiciones:** `int` de al menos 32 bits; los contadores de eventos no se saturan, sino que desbordan módulo $2^{16}$, como exige la Ec. (14.1). El archivo de cabecera `hb_core.h` (no listado) declara los tipos y las funciones públicas de este núcleo. **Modos de fallo:** `hb_serialize()` devuelve 0 si el búfer es menor de 63 bytes; un cambio en la estructura sin cambiar `schema` produce decodificación silenciosamente errónea.

```c
/* hb_core.c: núcleo portable de la trama de salud (sin ESP-IDF). */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define HB_SCHEMA     0x01U
#define HB_FRAME_LEN  63U

typedef enum {
    HB_RST_POWER = 0,   /* 0x01: encendido, o brownout/SWD con Chip Reset */
    HB_RST_DEEPSLEEP,   /* 0x05 */
    HB_RST_SOFTWARE,    /* 0x03, 0x0C */
    HB_RST_BROWNOUT,    /* 0x0F */
    HB_RST_WATCHDOG,    /* 0x07-0x09, 0x0B, 0x0D, 0x10-0x12 */
    HB_RST_USB,         /* 0x15, 0x16 */
    HB_RST_INTEGRITY,   /* 0x13 (glitch), 0x14 (CRC de eFuse) */
    HB_RST_UNKNOWN
} hb_reset_class_t;

typedef struct {
    uint8_t  flags;
    uint32_t node_id;
    uint16_t seq;
    uint32_t uptime_s;
    uint32_t boot_count;
    uint8_t  rst_pro, rst_app;
    uint16_t cnt_brownout, cnt_watchdog, cnt_software, cnt_integrity;
    uint16_t i2c_bus_clear, i2c_soft_reset, i2c_power_cycle;
    uint8_t  ota_state, ota_slot;
    uint16_t secure_version;
    uint8_t  last_invalid_slot, ina_flags;
    uint8_t  image_fp[8];
    uint16_t vbus_min_mv, vbus_avg_mv;
    uint16_t i_peak_100ua, i_avg_100ua;
    uint16_t n_samples;
    int16_t  dt_centi_c, drh_centi_pct;
    uint16_t plaus_flags;
} hb_record_t;

hb_reset_class_t hb_classify_reset(uint8_t code)
{
    switch (code) {
    case 0x01: return HB_RST_POWER;
    case 0x05: return HB_RST_DEEPSLEEP;
    case 0x03: case 0x0C: return HB_RST_SOFTWARE;
    case 0x0F: return HB_RST_BROWNOUT;
    case 0x07: case 0x08: case 0x09: case 0x0B:
    case 0x0D: case 0x10: case 0x11: case 0x12: return HB_RST_WATCHDOG;
    case 0x15: case 0x16: return HB_RST_USB;
    case 0x13: case 0x14: return HB_RST_INTEGRITY;
    default: return HB_RST_UNKNOWN;
    }
}

/* Actualiza contadores una sola vez por arranque. 'intended' indica que
 * existia la marca de intencion escrita antes de un reinicio deliberado. */
void hb_account_boot(hb_record_t *r, uint8_t code, bool intended)
{
    const hb_reset_class_t cls = hb_classify_reset(code);
    if (cls == HB_RST_DEEPSLEEP) {
        return;                       /* ciclo normal: nada que contar */
    }
    r->boot_count++;
    if (cls == HB_RST_BROWNOUT) {
        r->cnt_brownout++;
    } else if (cls == HB_RST_WATCHDOG) {
        r->cnt_watchdog++;
    } else if (cls == HB_RST_SOFTWARE && !intended) {
        r->cnt_software++;
    } else if (cls == HB_RST_INTEGRITY || cls == HB_RST_UNKNOWN) {
        r->cnt_integrity++;
    }
}

/* CRC-8 con G(x) = x^8 + x^5 + x^4 + 1 y semilla 0xFF. */
uint8_t hb_crc8(const uint8_t *p, size_t n)
{
    uint8_t crc = 0xFFU;
    for (size_t i = 0; i < n; ++i) {
        crc ^= p[i];
        for (int b = 0; b < 8; ++b) {
            const unsigned poly = (crc & 0x80U) ? 0x31U : 0x00U;
            crc = (uint8_t)(((unsigned)crc << 1) ^ poly);
        }
    }
    return crc;
}

static uint8_t *put_u8(uint8_t *d, uint8_t v)
{
    *d++ = v;
    return d;
}

static uint8_t *put_u16(uint8_t *d, uint16_t v)
{
    d = put_u8(d, (uint8_t)v);
    return put_u8(d, (uint8_t)(v >> 8));
}

static uint8_t *put_u32(uint8_t *d, uint32_t v)
{
    d = put_u16(d, (uint16_t)v);
    return put_u16(d, (uint16_t)(v >> 16));
}

/* Devuelve la longitud escrita, o 0 si los argumentos no son validos. */
size_t hb_serialize(const hb_record_t *r, uint8_t *out, size_t cap)
{
    if (r == NULL || out == NULL || cap < HB_FRAME_LEN) {
        return 0;
    }
    uint8_t *d = out;
    d = put_u8(d, HB_SCHEMA);            d = put_u8(d, r->flags);
    d = put_u32(d, r->node_id);          d = put_u16(d, r->seq);
    d = put_u32(d, r->uptime_s);         d = put_u32(d, r->boot_count);
    d = put_u8(d, r->rst_pro);           d = put_u8(d, r->rst_app);
    d = put_u16(d, r->cnt_brownout);     d = put_u16(d, r->cnt_watchdog);
    d = put_u16(d, r->cnt_software);     d = put_u16(d, r->cnt_integrity);
    d = put_u16(d, r->i2c_bus_clear);    d = put_u16(d, r->i2c_soft_reset);
    d = put_u16(d, r->i2c_power_cycle);
    d = put_u8(d, r->ota_state);         d = put_u8(d, r->ota_slot);
    d = put_u16(d, r->secure_version);
    d = put_u8(d, r->last_invalid_slot); d = put_u8(d, r->ina_flags);
    memcpy(d, r->image_fp, sizeof(r->image_fp));
    d += sizeof(r->image_fp);
    d = put_u16(d, r->vbus_min_mv);      d = put_u16(d, r->vbus_avg_mv);
    d = put_u16(d, r->i_peak_100ua);     d = put_u16(d, r->i_avg_100ua);
    d = put_u16(d, r->n_samples);
    d = put_u16(d, (uint16_t)r->dt_centi_c);
    d = put_u16(d, (uint16_t)r->drh_centi_pct);
    d = put_u16(d, r->plaus_flags);
    const size_t body = (size_t)(d - out);
    d = put_u8(d, hb_crc8(out, body));
    return (size_t)(d - out);
}
```

### 14.3.3 Adaptación a ESP-IDF: reinicio, OTA, `INA219` y buses

El siguiente fragmento conecta el núcleo con el hardware. **Suposiciones:**
- Compilación para ESP32-S3 con `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y`; solo se usan funciones de `esp_ota_ops.h` descritas en **F11** y de `driver/i2c_master.h` descritas en **F19**.
- Las direcciones de registro son las de **F08**. El registro de retención de la marca de intención es configurable; su elección está sujeta a la verificación indicada en 14.2.3.
- `INA219` en `0x40` sobre el bus interno `I2C0`, con $R_{\text{SHUNT}} = 0{,}1\ \Omega$, ya añadido como dispositivo del bus (Secciones 13.2.4 y 13.3.1).
- La estructura de contadores del bus externo reproduce los cuatro campos que exporta el módulo de recuperación de la Sección 13.3.2. Aquellos contadores viven en RAM y empiezan en cero tras cada arranque, incluido el de sueño profundo; por eso aquí se **acumulan** al final de cada ciclo sobre el registro persistente.

**Modos de fallo:** una transacción I2C fallida marca `ina_flags` bit 1 y no inventa valores; si `n_samples` es 0, los campos eléctricos carecen de significado; la lectura de la huella depende de una función de plataforma que el integrador debe verificar. Este fragmento **no se ha compilado** contra ESP-IDF.

```c
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "driver/i2c_master.h"
#include "esp_err.h"
#include "esp_ota_ops.h"

/* Se asume que las declaraciones de hb_core.c estan en "hb_core.h". */
#include "hb_core.h"

#define S3_RTC_CNTL_BASE        0x60008000UL
#define S3_REG_RO(off)  (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE + (off)))
#define S3_REG_RW(off)  (*(volatile uint32_t *)(S3_RTC_CNTL_BASE + (off)))

#define S3_RESET_STATE_OFF      0x0038UL
/* STORE2; confirmar que ni ESP-IDF ni la aplicacion lo usan (ver 14.2.3) */
#define HB_INTENT_STORE_OFF     0x0058UL
#define HB_INTENT_MAGIC         0x48425254UL

#define INA_REG_CONFIG          0x00U
#define INA_REG_SHUNT           0x01U
#define INA_REG_BUS             0x02U
/* BRNG=16 V, PGA /8, BADC 9 bit, SADC 10 bit, shunt y bus continuos */
#define INA_CFG_CAPTURE         0x180FU
#define INA_CFG_POWER_DOWN      0x1808U
#define INA_XFER_TIMEOUT_MS     10

typedef struct {
    uint32_t bus_clear_count;
    uint32_t soft_reset_count;
    uint32_t power_cycle_count;
    bool     branch_isolated;
} hb_i2c_counters_t;

/* Implementacion dependiente de la plataforma: copia los 8 primeros bytes
 * del SHA-256 almacenado en el bloque de firma (F13, bytes 4 a 35).
 * [VERIFICAR EN FUENTE: API de lectura de particion o de obtencion del
 * SHA-256 de la imagen en ejecucion en ESP-IDF v6.1.1] */
esp_err_t hb_platform_image_digest(const esp_partition_t *p, uint8_t out[8]);

void hb_mark_intentional_restart(void)
{
    S3_REG_RW(HB_INTENT_STORE_OFF) = HB_INTENT_MAGIC;
}

/* Llamar exactamente una vez por arranque, tras recuperar r de NVS. */
void hb_collect_boot(hb_record_t *r)
{
    const uint32_t st = S3_REG_RO(S3_RESET_STATE_OFF);
    r->rst_pro = (uint8_t)(st & 0x3FU);
    r->rst_app = (uint8_t)((st >> 6) & 0x3FU);

    const bool intended =
        (S3_REG_RW(HB_INTENT_STORE_OFF) == HB_INTENT_MAGIC);
    S3_REG_RW(HB_INTENT_STORE_OFF) = 0UL;
    r->flags = (uint8_t)(intended ? 0x01U : 0x00U);
    hb_account_boot(r, r->rst_pro, intended);
}

static uint8_t hb_slot_of(const esp_partition_t *p)
{
    /* Etiquetas "ota_0" a "ota_9" de la tabla de particiones del proyecto */
    if (p != NULL && strncmp(p->label, "ota_", 4) == 0 &&
        p->label[4] >= '0' && p->label[4] <= '9') {
        return (uint8_t)(p->label[4] - '0');
    }
    return 0xFFU;
}

static uint8_t hb_map_state(esp_ota_img_states_t s)
{
    switch (s) {
    case ESP_OTA_IMG_NEW:            return 1U;
    case ESP_OTA_IMG_PENDING_VERIFY: return 2U;
    case ESP_OTA_IMG_VALID:          return 3U;
    case ESP_OTA_IMG_INVALID:        return 4U;
    case ESP_OTA_IMG_ABORTED:        return 5U;
    default:                         return 0U;
    }
}

esp_err_t hb_collect_ota(hb_record_t *r)
{
    const esp_partition_t *run = esp_ota_get_running_partition();
    if (run == NULL) {
        return ESP_FAIL;
    }
    esp_ota_img_states_t st = ESP_OTA_IMG_UNDEFINED;
    r->ota_slot = hb_slot_of(run);
    r->ota_state = (esp_ota_get_state_partition(run, &st) == ESP_OK)
                       ? hb_map_state(st) : 0U;
    r->last_invalid_slot = hb_slot_of(esp_ota_get_last_invalid_partition());

    esp_app_desc_t desc;
    esp_err_t err = esp_ota_get_partition_description(run, &desc);
    if (err != ESP_OK) {
        return err;
    }
    r->secure_version = (uint16_t)desc.secure_version;
    return hb_platform_image_digest(run, r->image_fp);
}

static esp_err_t ina_read16(i2c_master_dev_handle_t d, uint8_t reg,
                            uint16_t *v)
{
    uint8_t b[2];
    esp_err_t e = i2c_master_transmit_receive(d, &reg, 1, b, sizeof(b),
                                              INA_XFER_TIMEOUT_MS);
    if (e == ESP_OK) {
        *v = (uint16_t)(((uint16_t)b[0] << 8) | b[1]); /* MSB primero */
    }
    return e;
}

static esp_err_t ina_write_cfg(i2c_master_dev_handle_t d, uint16_t cfg)
{
    const uint8_t f[3] = {INA_REG_CONFIG, (uint8_t)(cfg >> 8), (uint8_t)cfg};
    return i2c_master_transmit(d, f, sizeof(f), INA_XFER_TIMEOUT_MS);
}

/* Muestrea durante la ventana de transmision mientras *tx_active sea true,
 * hasta max_n lecturas. Devuelve el primer error observado. */
esp_err_t hb_sample_tx(i2c_master_dev_handle_t ina, volatile bool *tx_active,
                       uint16_t max_n, hb_record_t *r)
{
    uint32_t sum_i = 0, sum_v = 0;
    uint16_t n = 0, pk = 0, vmin = UINT16_MAX;
    r->ina_flags = 0;

    esp_err_t err = ina_write_cfg(ina, INA_CFG_CAPTURE);
    while (err == ESP_OK && *tx_active && n < max_n) {
        uint16_t sh = 0, bus = 0;
        err = ina_read16(ina, INA_REG_SHUNT, &sh);
        if (err == ESP_OK) {
            err = ina_read16(ina, INA_REG_BUS, &bus);
        }
        if (err != ESP_OK) {
            break;
        }
        const int16_t s = (int16_t)sh;  /* complemento a dos */
        const uint16_t i100 = (s > 0) ? (uint16_t)s : 0U; /* solo descarga */
        const uint16_t mv = (uint16_t)((bus >> 3) * 4U);
        if (bus & 0x0001U) {
            r->ina_flags |= 0x01U;                        /* OVF */
        }
        if (i100 > pk) {
            pk = i100;
        }
        if (mv < vmin) {
            vmin = mv;
        }
        sum_i += i100;
        sum_v += mv;
        n++;
    }
    const esp_err_t off = ina_write_cfg(ina, INA_CFG_POWER_DOWN);
    if (err == ESP_OK) {
        err = off;
    }
    if (err != ESP_OK) {
        r->ina_flags |= 0x02U;
    }
    r->n_samples = n;
    r->i_peak_100ua = pk;
    r->i_avg_100ua = (uint16_t)(n ? (sum_i / n) : 0U);
    r->vbus_min_mv = (uint16_t)(n ? vmin : 0U);
    r->vbus_avg_mv = (uint16_t)(n ? (sum_v / n) : 0U);
    return err;
}

/* Los contadores de origen parten de cero en cada arranque: se suman una
 * sola vez, justo antes de dormir o de reiniciar. */
void hb_accumulate_i2c(hb_record_t *r, const hb_i2c_counters_t *c)
{
    r->i2c_bus_clear = (uint16_t)(r->i2c_bus_clear + c->bus_clear_count);
    r->i2c_soft_reset = (uint16_t)(r->i2c_soft_reset + c->soft_reset_count);
    r->i2c_power_cycle =
        (uint16_t)(r->i2c_power_cycle + c->power_cycle_count);
    if (c->branch_isolated) {
        r->flags |= 0x02U;
    }
}
```

Un detalle de interpretación: las lecturas consecutivas del registro de *shunt* pueden repetir la misma conversión si el bucle es más rápido que $T_s$, o saltarse conversiones si es más lento. `n_samples` cuenta lecturas, no conversiones distintas. Para contar conversiones habría que sondear `CNVR`, que además se borra al leer el registro de potencia o al escribir un nuevo modo [F02, p. 30].

### 14.3.4 Persistencia en NVS

El siguiente esbozo muestra la política de volcado de la Ec. (14.3). **Todas las funciones `nvs_*` y las constantes asociadas deben verificarse**, porque la documentación de la biblioteca NVS no forma parte de las fuentes: [VERIFICAR EN FUENTE: firmas, códigos de error y semántica de atomicidad de `nvs_open()`, `nvs_get_blob()`, `nvs_set_blob()`, `nvs_commit()` y `nvs_close()` en ESP-IDF v6.1.1]. Este fragmento **no se ha compilado** contra ESP-IDF. **Suposiciones:** la inicialización de NVS (`nvs_flash_init()`) [VERIFICAR EN FUENTE: firma y errores de `nvs_flash_init()`] ya se ejecutó; la estructura se guarda como un bloque único con la versión de esquema. **Modos de fallo:** corte de energía durante el volcado, bloque ausente en el primer arranque y cambio de tamaño de la estructura entre versiones de firmware (el código lo trata como bloque inexistente y lo señala).

```c
#include <stdbool.h>
#include <stddef.h>
#include "esp_err.h"
#include "nvs.h"      /* [VERIFICAR EN FUENTE: API NVS] */
#include "hb_core.h"

#define HB_NVS_NS   "health"
#define HB_NVS_KEY  "rec_v1"

esp_err_t hb_store_load(hb_record_t *r, bool *fresh)
{
    nvs_handle_t h;
    hb_record_t tmp;           /* r solo cambia si la lectura es integra */
    size_t len = sizeof(tmp);
    *fresh = true;
    /* [VERIFICAR EN FUENTE: nvs_open() y NVS_READWRITE] */
    esp_err_t e = nvs_open(HB_NVS_NS, NVS_READWRITE, &h);
    if (e != ESP_OK) {
        return e;
    }
    /* [VERIFICAR EN FUENTE: nvs_get_blob() y nvs_close()] */
    e = nvs_get_blob(h, HB_NVS_KEY, &tmp, &len);
    nvs_close(h);
    if (e == ESP_OK && len == sizeof(tmp)) {
        *r = tmp;
        *fresh = false;
    }
    return e;   /* el llamador distingue "no existe" de error real */
}

esp_err_t hb_store_commit(const hb_record_t *r)
{
    nvs_handle_t h;
    esp_err_t e = nvs_open(HB_NVS_NS, NVS_READWRITE, &h);
    if (e != ESP_OK) {
        return e;
    }
    e = nvs_set_blob(h, HB_NVS_KEY, r, sizeof(*r));
    /* [VERIFICAR EN FUENTE: nvs_set_blob() y nvs_commit()] */
    if (e == ESP_OK) {
        e = nvs_commit(h);
    }
    nvs_close(h);
    return e;
}
```

Si `hb_store_load()` falla por una causa distinta de "no existe", el firmware **no debe** sobrescribir el bloque con ceros: conserva el registro de RAM, marca la anomalía y deja que el servidor lo vea. Un contador de arranques que retrocede es información; un contador borrado silenciosamente es una pérdida.

### 14.3.5 Estado OTA: lo que debe llegar al servidor

La partición `otadata` y la máquina de estados determinan qué reporta el nodo [F11, secciones *OTA Data Partition* y *App OTA State*]:

1. Tras `esp_ota_set_boot_partition()` con *rollback* habilitado la imagen queda `ESP_OTA_IMG_NEW`; el cargador la pasa a `ESP_OTA_IMG_PENDING_VERIFY` al seleccionarla [F11, *Where the States Are Set*].
2. Una trama enviada en estado pendiente informa de que la actualización arrancó, no de que haya sido aceptada. Solo `ESP_OTA_IMG_VALID` confirma la aceptación.
3. Si el firmware anterior recupera el control, `esp_ota_get_last_invalid_partition()` devuelve la última partición en estado `INVALID` o `ABORTED` [F11, referencia de la API]. La combinación "ranura en ejecución antigua y `last_invalid_slot` distinto de `0xFF`" es la firma de un *rollback*.
4. El servidor debe tratar `INVALID` y `ABORTED` como equivalentes para decidir que la versión falló: la propia guía describe de dos formas distintas el estado que queda tras un reinicio sin confirmación (véase 14.3.7).

`last_invalid_slot` persiste mientras el registro siga en `otadata`; una campaña debe comparar la huella y la ranura con las que ordenó instalar, no solo la presencia del indicador.

### 14.3.6 Colector de referencia en Python

El decodificador verifica longitud, esquema y CRC antes de interpretar nada, y reconstruye incrementos con la Ec. (14.1). El vector de prueba hexadecimal es la salida del núcleo C anterior compilado en un equipo de desarrollo, por lo que ambos extremos comparten contrato.

```python
"""Decodificador de la trama de salud (esquema 0x01) y deltas modulares."""
import struct

FMT = "<BBIHIIBBHHHHHHHBBHBB8sHHHHHhhHB"
CAMPOS = (
    "schema flags node_id seq uptime_s boot_count rst_pro rst_app "
    "cnt_brownout cnt_watchdog cnt_software cnt_integrity "
    "i2c_bus_clear i2c_soft_reset i2c_power_cycle ota_state ota_slot "
    "secure_version last_invalid_slot ina_flags image_fp vbus_min_mv "
    "vbus_avg_mv i_peak_100ua i_avg_100ua n_samples dt_centi_c "
    "drh_centi_pct plaus_flags crc8"
).split()


def crc8(datos):
    crc = 0xFF
    for byte in datos:
        crc ^= byte
        for _ in range(8):
            poli = 0x31 if crc & 0x80 else 0
            crc = ((crc << 1) ^ poli) & 0xFF
    return crc


def decodificar(trama):
    if len(trama) != struct.calcsize(FMT):
        raise ValueError("longitud invalida")
    if crc8(trama[:-1]) != trama[-1]:
        raise ValueError("CRC invalido")
    reg = dict(zip(CAMPOS, struct.unpack(FMT, trama)))
    if reg["schema"] != 0x01:
        raise ValueError("esquema desconocido")
    return reg


def delta(actual, previo, bits=16):
    return (actual - previo) % (1 << bits)


VECTOR = bytes.fromhex(
    "0100c3b2a1000102840300001204000005050300010007000000feff04000100"
    "03010200ff0001020304050607088c0cd40cad0b64040002d6ffd7000000af"
)
r = decodificar(VECTOR)
assert struct.calcsize(FMT) == 63
assert r["node_id"] == 0x00A1B2C3 and r["boot_count"] == 1042
assert r["i2c_bus_clear"] == 65534 and r["dt_centi_c"] == -42
assert r["i_peak_100ua"] == 2989 and r["vbus_min_mv"] == 3212
# El contador de 16 bits desborda entre dos tramas recibidas
assert delta(3, r["i2c_bus_clear"]) == 5
try:
    decodificar(VECTOR[:-1] + bytes([VECTOR[-1] ^ 0x01]))
except ValueError as error:
    assert "CRC" in str(error)
else:
    raise AssertionError("se acepto una trama corrupta")
print("pico >= %.1f mA, Vbus min %.3f V, delta bus clear = %d"
      % (r["i_peak_100ua"] / 10, r["vbus_min_mv"] / 1000,
         delta(3, r["i2c_bus_clear"])))
```

### 14.3.7 Erratas y discrepancias detectadas en las fuentes primarias

1. **Estado tras un arranque no confirmado (F11).** La introducción de *App Rollback* afirma que si la aplicación no puede arrancar o ejecutar el código de confirmación, el cargador la marca `ESP_OTA_IMG_INVALID` en el siguiente intento. Las secciones *App OTA State*, *Rollback Process* y *Where the States Are Set* indican que `ESP_OTA_IMG_PENDING_VERIFY` se sobrescribe con `ESP_OTA_IMG_ABORTED`. La telemetría admite ambos.
2. **Nombre de función (F11, sección *Anti-rollback*).** El texto menciona `esp_ota_mark_app_invalid_rollback_with_reboot()`; la referencia de la API declara `esp_ota_mark_app_invalid_rollback_and_reboot()`.
3. **Numeración de documento (F03).** La portada declara la revisión 1.24 (`BST-BME280-DS001-24`), mientras los pies de las páginas consultadas rotulan `DS001-23`, revisión 1.23.
4. **Orden de la Tabla 7.1-1 (F08, p. 528).** Los códigos no aparecen en orden numérico, sino agrupados por tipo de reinicio; una transcripción que presuma orden numérico asigna mal el tipo de reinicio.

---

## 14.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 14.4 — Matriz de decisiones de telemetría, modos de fallo y mitigaciones verificables.**

| Subsistema | Decisión incorrecta | Modo de fallo | Mitigación |
|---|---|---|---|
| Modelo de datos | Enviar eventos como mensajes sueltos | Una pérdida de red borra el evento para siempre | Contadores acumulados y diferencia modular (Ec. 14.1) |
| Causa de reinicio | Contar todo reinicio como fallo | El ciclo de sueño profundo (`0x05`) inunda la flota de alarmas | Excluir `0x05`; marca de intención para reinicios deliberados |
| Causa de reinicio | Interpretar `0x01` como "cambio de batería" | Las caídas de tensión que producen *Chip Reset* quedan ocultas (F08, p. 528) | Correlacionar con $V_{\text{BUS}}$ mínimo; fijar `RTC_CNTL_BROWN_OUT_RST_SEL` |
| Persistencia | Confirmar NVS en cada ciclo o en cada muestra | Agotamiento de ciclos de borrado (Ec. 14.2) | Volcado por evento y periódico (Ec. 14.3) |
| Persistencia | Reescribir ceros si la lectura de NVS falla | Contadores borrados sin rastro | Conservar el registro, marcar anomalía y reportar |
| Medida eléctrica | Reportar el máximo como pico real con conversión de 532 $\mu$s | Ráfagas cortas atenuadas por integración (Ec. 14.5) | Resolución baja durante TX; rotular como cota inferior; contrastar con osciloscopio |
| Medida eléctrica | Dejar el `INA219` en conversión continua al dormir | Consumo de 0,7 mA típicos frente a 6 $\mu$A en *power-down* (F02, p. 4) | Escribir *power-down* en todas las rutas de salida, incluidas las de error |
| Plausibilidad | Alarmar con una sola discrepancia | Falsas alarmas por gradiente térmico o condensación | Sesgo por unidad, persistencia $M$ de $W$ (Ec. 14.8) |
| Identidad | Identificar firmware solo por cadena de versión | Dos compilaciones distintas con la misma cadena | Huella del SHA-256 y `secure_version` |
| Flota | Umbral fijo de silencio sin cálculo | Centenares de falsas alarmas o detección tardía | Dimensionar $k$ con la Ec. (14.9) y agrupar por pasarela |
| Privacidad y seguridad | Incluir credenciales, SSID o direcciones en la trama de salud | Exposición de datos sensibles en registros de ingestión | Identificador opaco; autenticidad delegada al transporte |

---

## 14.5 Caso de estudio cuantitativo: observabilidad de una flota de 250 nodos

### Planteamiento del problema

Una flota de 250 nodos con ESP32-S3, `INA219`, `BME280` y `AHT20` duerme en sueño profundo y emite un latido cada $T_{\text{hb}} = 900$ s. El equipo parte de este diseño inicial y quiere auditarlo:

1. Cada ciclo confirma los contadores en NVS. La partición `nvs` del proyecto tiene 32 KiB, es decir, $n_{\text{sec}} = 8$ (Sección 4.3.1). Una variante propone confirmar tras cada muestra, una vez cada 10 s mientras el nodo está despierto en modo de depuración continuo.
2. La pérdida de tramas medida en el piloto es $p_L = 0{,}05$.
3. La tasa base de reinicios anómalos es $\lambda_0 = 0{,}02$ por nodo y día, y tras una actualización se observa una cohorte canaria de 25 nodos durante 2 días.
4. Se asume, solo a efectos del ejercicio, una ráfaga de transmisión de $d_{\text{TX}} = 250\ \mu$s, con 20 ráfagas independientes por ciclo, sobre una base de 90 mA y pico de 340 mA.

### Resolución paso a paso

#### Paso 1 — Volumen de datos

Con 96 latidos diarios y 63 bytes de carga útil, cada nodo genera 6048 B al día y la flota 1 512 000 B al día, sin contar las cabeceras del transporte, que dependen del protocolo y pueden superar con mucho la carga útil [VERIFICAR EN FUENTE: sobrecarga por mensaje del transporte elegido].

#### Paso 2 — Desgaste de NVS

Aplicando la Ec. (14.2) con $N_{\text{PE}} = 100\,000$ y $n_{\text{sec}} = 8$:

- Una confirmación por ciclo ($r = 96$ al día): $t_{\text{vida,NVS}} = 800\,000 / (365{,}25 \times 96) = 22{,}8$ años.
- Una confirmación cada 10 s ($r = 8640$ al día): 92,6 días, es decir, 0,25 años. El nodo quedaría sin contadores fiables en la primera campaña.
- Política de la Ec. (14.3) con $r_{\text{anom}} = 2$ al día y $T_{\text{flush}} = 21\,600$ s: $r = 2 + 4 = 6$ al día y 365 años en el modelo, es decir, el desgaste deja de ser el factor limitante.

El coste de la tercera política es que un *Chip Reset* puede perder hasta 6 h de incrementos ordinarios; los anómalos se vuelcan de inmediato.

#### Paso 3 — Captura del pico de transmisión

Con 9 bits de bus y 10 bits de *shunt*, tiempos típicos: $t_{\text{conv}} = 148\ \mu$s y $T_s = 84 + 148 = 232\ \mu$s. La Ec. (14.6) da $p_{\text{pico}} = (250 - 148)/232 = 0{,}440$ y, tras 20 ráfagas, la probabilidad de no haber capturado ninguna completa es $0{,}560^{20} \approx 9{,}3 \times 10^{-6}$. Con ráfagas de solo 100 $\mu$s, $p_{\text{pico}} = 0$ y la mejor lectura posible según la Ec. (14.5) sería $90 + 250 \times 100/148 = 258{,}9$ mA: un 24 % por debajo del pico real, por muchas ráfagas que se observen.

#### Paso 4 — Regla de nodo silencioso

Por la Ec. (14.9), la flota genera $250 \times 96 = 24\,000$ latidos al día. Con $k = 3$ se esperan 2,85 falsas alarmas al día; con $k = 4$, 0,14; con $k = 5$, 0,0071. Se elige $k = 4$: una falsa alarma por semana aproximadamente y detección en torno a 1 h.

#### Paso 5 — Alarma de cohorte canaria

La media esperada es $\mu = 0{,}02 \times 25 \times 2 = 1$. La Ec. (14.10) con $\alpha_{\text{FA}} = 0{,}01$ da $\Pr(X \ge 4) = 0{,}0190$ y $\Pr(X \ge 5) = 0{,}0037$, por lo que $k_{\text{al}} = 5$. Con cuatro reinicios la campaña continúa bajo vigilancia; con cinco se detiene. El umbral absoluto depende totalmente de que $\lambda_0$ se haya medido en las mismas condiciones climáticas.

#### Paso 6 — Falsas alarmas de plausibilidad

Bajo el modelo gaussiano de $z$ (hipótesis), $p_1 = \Pr(|z| > 3) = 0{,}0027$. Sin persistencia, 24 000 evaluaciones diarias producen unas 64,8 falsas alarmas al día. Exigiendo 3 excesos de 4 consecutivos, $P_{\text{FA}} = 7{,}9 \times 10^{-8}$ por ventana; con 6000 ventanas disjuntas al día, las falsas alarmas esperadas son $4{,}7 \times 10^{-4}$ al día. La mejora de cinco órdenes de magnitud depende de la independencia, que un gradiente solar rompe.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 14.5: dimensionamiento de la observabilidad de la flota."""
import math

N, T_HB, BYTES = 250, 900, 63
latidos = 86400 // T_HB
assert latidos * BYTES == 6048 and latidos * BYTES * N == 1_512_000


def vida_anios(r_commit, n_sec=8, n_pe=100_000):
    return n_pe * n_sec / (365.25 * r_commit)


assert round(vida_anios(96), 1) == 22.8
assert round(vida_anios(8640) * 365.25, 1) == 92.6
r_lotes = 2 + 86400 / 21600
assert r_lotes == 6 and round(vida_anios(r_lotes)) == 365


def p_pico(d, t_conv, t_s):
    return min(1.0, max(0.0, (d - t_conv) / t_s))


p = p_pico(250, 148, 84 + 148)
assert round(p, 3) == 0.440
assert 9.0e-6 < (1 - p) ** 20 < 9.6e-6
assert p_pico(100, 148, 232) == 0.0
assert round(90 + 250 * min(1, 100 / 148), 1) == 258.9
assert 93 + 163 + 163 == 419
assert 2 * 586 + 586 == 1758 and 3 * 93 == 279

fa_sil = {k: N * latidos * 0.95 * 0.05 ** k for k in (3, 4, 5)}
assert round(fa_sil[3], 2) == 2.85
assert round(fa_sil[4], 2) == 0.14
assert round(fa_sil[5], 4) == 0.0071


def cola_poisson(k, mu):
    return 1 - sum(math.exp(-mu) * mu ** j / math.factorial(j)
                   for j in range(k))


mu = 0.02 * 25 * 2
assert round(cola_poisson(4, mu), 4) == 0.0190
assert round(cola_poisson(5, mu), 4) == 0.0037
k_al = next(k for k in range(1, 50) if cola_poisson(k, mu) <= 0.01)
assert k_al == 5

p1 = math.erfc(3 / math.sqrt(2))
pfa = sum(math.comb(4, j) * p1 ** j * (1 - p1) ** (4 - j) for j in (3, 4))
assert round(p1, 4) == 0.0027
assert round(N * latidos * p1, 1) == 64.8
assert 7.8e-8 < pfa < 8.0e-8
assert 4.6e-4 < N * latidos / 4 * pfa < 4.8e-4

assert round(math.hypot(3, 3) / math.sqrt(3), 3) == 2.449
assert round(3 * math.hypot(3, 3) / math.sqrt(3), 2) == 7.35
assert round(3 * math.hypot(0.5, 0.5) / math.sqrt(3), 2) == 1.22
assert 2.6e-12 < 10_000 * 9_999 / 2 ** 65 < 2.8e-12
print("vida (anios):", round(vida_anios(96), 1), "| k_al =", k_al,
      "| p_pico =", round(p, 3), "| FA silencio k=4:", round(fa_sil[4], 3))
```

---

## 14.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de flota

**A1.** Un nodo solar reporta cada amanecer un arranque con código `0x01`, y su `vbus_min_mv` de la trama anterior era de 2950 mV. El operador concluye que alguien manipula la batería. Evalúe la conclusión.

*Criterio de verificación:* `0x01` es un *Chip Reset* que, según la nota de la Tabla 7.1-1 de **F08** (p. 528), puede originarse en el encendido, en el detector de *brownout* o en el *Super Watchdog*. La periodicidad diaria y la tensión baja previa apuntan a un colapso de alimentación. La conclusión no está demostrada. Debe revisarse la configuración de `RTC_CNTL_BROWN_OUT_RST_SEL` (p. 576), registrar la tensión de bus mínima persistente y capturar el riel con osciloscopio, ya que el `INA219` integra y puede no ver caídas breves.

**A2.** Tras una campaña OTA, 12 nodos reportan `rst_pro = 0x03` y `cnt_software` creciente, pero ningún incremento de `cnt_watchdog`. El firmware nuevo tiene un bucle que bloquea interrupciones. ¿Es compatible la observación con ese defecto?

*Criterio de verificación:* Sí es compatible: **F20** describe que el IWDT invoca por defecto el manejador de pánico y que solo en una segunda etapa fuerza un reinicio hardware. Si el pánico termina en un reinicio por software, el registro no mostrará `0x08`. La asignación exacta está marcada como pendiente de verificación y debe establecerse por inyección de fallos antes de confiar en los contadores. Como mejora, el firmware puede registrar la causa de pánico en un registro de retención o en el volcado de memoria.

**A3.** Una versión de firmware configura el `INA219` en 12 bits con 128 muestras promediadas para "obtener un pico más preciso". ¿Qué ocurre con `i_peak`?

*Criterio de verificación:* Cada resultado integra 68,10 ms (**F02**, Tabla 6, p. 27) en *shunt* y otros tantos en bus si también se promedia. Una ráfaga de cientos de microsegundos se atenúa según la Ec. (14.5) hasta ser casi indistinguible de la corriente base; la mayor precisión es respecto de una media, no del pico. Para el pico se necesita conversión corta; para energía, una estrategia de integración distinta (Sección 9.2.6).

**A4.** Un servidor calcula para cada nodo la diferencia de contadores restando la trama actual de la anterior como enteros con signo. Tras un reemplazo de placa aparecen miles de recuperaciones I2C en un día. Explique el error y su corrección.

*Criterio de verificación:* Una resta negativa interpretada como módulo $2^{16}$ (Ec. 14.1) produce un incremento enorme cuando el contador retrocedió por borrado o cambio de unidad, no por desborde. Debe comprobarse primero que `boot_count` no haya retrocedido y que `node_id` y huella de imagen sean coherentes; en caso contrario se descarta el delta y se abre una nueva época. Además conviene limitar físicamente el incremento plausible por intervalo.

**A5.** El indicador de plausibilidad de humedad lleva semanas en verde, pero los dos sensores están dentro de una cápsula que se llenó de agua tras una lluvia. ¿Por qué la regla no alerta y qué comprobaciones adicionales la complementan?

*Criterio de verificación:* La Ec. (14.7) compara dos sensores sometidos a la misma causa; ambos pueden saturar cerca de 100 % HR y concordar. Se complementa con persistencia de humedad en el extremo de escala, comparación con presión y temperatura vecinas, contraste entre nodos próximos y rangos de operación; tanto **F03** como **F05** restringen la operación a condiciones sin condensación para sus especificaciones de exactitud.

### B. Problemas cuantitativos de cálculo

**B1.** Un contador de 16 bits vale 65 530 en la trama 400 y 12 en la trama 407 (se perdieron las intermedias), sin reinicio de época. ¿Cuántos eventos hubo? ¿Cuál es el máximo incremento reconstruible?

*Criterio de verificación:* $\Delta c = (12 - 65530) \bmod 65536 = 18$ eventos. El máximo inequívoco es 65 535; un incremento verdadero de 65 554 se observaría como 18.

**B2.** Una partición NVS de 24 KiB ($n_{\text{sec}} = 6$) debe durar 10 años en la cota pesimista. ¿Cuál es la tasa máxima de confirmaciones diarias y qué $T_{\text{flush}}$ mínimo la respeta si $r_{\text{anom}} = 10$ al día?

*Criterio de verificación:* $r_{\max} = 100\,000 \times 6 / (365{,}25 \times 10) = 164{,}3$ al día. Quedan $154{,}3$ para volcado ordinario, así que $T_{\text{flush}} \ge 86400/154{,}3 = 560$ s. La respuesta debe recordar que la hipótesis de nivelación está por verificar y que con un solo sector la tasa admisible se dividiría por 6.

**B3.** Con 12 bits en *shunt* y bus (tiempos máximos de 586 $\mu$s cada uno), ¿qué duración mínima de ráfaga garantiza capturar el pico? ¿Y con 9 bits en ambos?

*Criterio de verificación:* $d \ge T_s + t_{\text{conv}}$. Para 12 bits: $1172 + 586 = 1758\ \mu$s. Para 9 bits (93 $\mu$s): $186 + 93 = 279\ \mu$s, a costa de resolución; el escalado del registro en 9 bits está pendiente de verificación (sección 14.2.4) y debe comprobarse con una corriente conocida.

**B4.** En una flota de 1000 nodos con $T_{\text{hb}} = 600$ s y $p_L = 0{,}10$, calcule el menor $k$ que mantiene las falsas alarmas de silencio por debajo de una al día.

*Criterio de verificación:* Hay $1000 \times 144 = 144\,000$ latidos diarios. $r_{\text{FA}}(k) = 144\,000 \times 0{,}9 \times 0{,}1^k = 129\,600 \times 10^{-k}$: $k = 5$ da 1,30 y $k = 6$ da 0,13; el menor $k$ es 6, con detección en torno a 1 h.

**B5.** El `BME280` y el `AHT20` de un nodo marcan 26,1 °C y 24,2 °C; el sesgo de fábrica es $b_{\text{fab}} = 0{,}60$ °C. Con semianchos de 0,5 °C, calcule $z$ y decida.

*Criterio de verificación:* $z = (1{,}9 - 0{,}6)/\sqrt{(0{,}25+0{,}25)/3} = 1{,}3/0{,}4082 = 3{,}18$. Supera el umbral de 3; es un exceso individual que solo genera alarma si se cumple la persistencia $M$ de $W$.

---

## 14.7 Resumen de estado

1. La trama de salud de 63 bytes separa contadores monotónicos (diferencia modular y época verificada con `boot_count`), medidas instantáneas y estados, con versión de esquema y CRC.
2. La causa de reinicio se lee en `RTC_CNTL_RTC_RESET_STATE_REG` (`0x6000_8038`) con 17 códigos documentados; `0x01` es ambiguo, `0x05` no es una anomalía y los reinicios por software requieren marca de intención.
3. Los registros de retención y un volcado a NVS por evento y periódico evitan el desgaste, mientras que la biblioteca NVS y su nivelación quedan pendientes de verificación documental.
4. El `INA219` integra cada conversión, por lo que el pico transmitido es una cota inferior garantizada solo para ráfagas de duración mínima $T_s + t_{\text{conv}}$; el estado OTA, la huella de imagen y los contadores de recuperación I2C completan el diagnóstico.
5. Las alarmas de silencio, cohorte y plausibilidad se dimensionan con tasas de falsa alarma explícitas, y sus campos y límites alimentan los criterios de fin de línea de las Secciones 15.2 y 15.3.
