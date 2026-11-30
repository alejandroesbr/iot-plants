# Glosario técnico unificado

Definiciones de los términos principales de la obra. La columna «Cap.» indica los capítulos donde aparece cada término; en negrita, el que lo desarrolla. Los símbolos matemáticos se definen en la tabla de notación del índice maestro y junto a cada ecuación.

| Término | Definición | Unidad | Cap. |
|:----|:----------|:--|:----|
| Adaptación conjugada (RF) | Condición en que la impedancia de carga es el complejo conjugado de la de la fuente, para máxima transferencia de potencia. | Ω | 1, **3**, 14 |
| ADC SAR | Convertidor analógico-digital de aproximaciones sucesivas integrado en el ESP32-S3 (12 bits). | cuentas | **12** |
| AHT20 | Sensor de humedad y temperatura de Aosong con interfaz I2C en `0x38`. | — | 7, 9, **10**, 11, 13, 14, 15 |
| Aliasing (submuestreo) | Aparición de una componente periódica a una frecuencia falsa al muestrearla por debajo del doble de su frecuencia. | Hz | 6, 8, **9** |
| Anti-rollback | Protección que impide arrancar imágenes con `security_version` inferior a la grabada en eFuses. | — | 4, **5**, 6, 14, 15 |
| Atenuación (ADC) | Ajuste del rango de entrada del ADC (`ADC_ATTEN_DB_*`). | dB | 1, 2, 3, **12**, 15 |
| Autocalentamiento | Elevación de la temperatura de un sensor por su propia disipación o la de la placa. | °C | **10**, 13, 14 |
| Autodescarga | Pérdida de carga de una batería sin carga externa. | %/mes | 2, **9** |
| Autoprueba posarranque (health check) | Verificación que ejecuta una imagen nueva antes de declararse válida. | — | **4**, 5, 6, 13, 15 |
| Back-powering (alimentación fantasma) | Alimentación no deseada de un circuito apagado a través de sus líneas de señal y diodos de protección. | V | 9, 10, **13** |
| Banda de guarda | Margen que estrecha o ensancha un límite de aceptación en función de la incertidumbre. | unidad de la magnitud | 11, **15** |
| BME280 | Sensor de presión, humedad y temperatura de Bosch (`chip_id` `0x60`). | — | 7, 9, **10**, 11, 13, 14, 15 |
| BMP280 | Sensor de presión y temperatura sin canal de humedad, compatible parcialmente en registros con el BME280. | — | **10**, 15 |
| Bootloader (cargador de arranque) | Programa que selecciona y verifica la imagen de aplicación antes de ejecutarla. | — | 1, **4**, 5, 6, 9, 14, 15 |
| Brownout | Caída de la tensión de alimentación por debajo del umbral del detector interno, que reinicia el chip. | V | **1**, 4, 5, 7, 8, 13, 14, 15 |
| Burst read (lectura en ráfaga) | Lectura consecutiva de varios registros en una sola transacción. | B | 1, 5, 7, 8, 9, **10**, 13, 14, 15 |
| Bus clear | Procedimiento de nueve pulsos de `SCL` para liberar `SDA` retenida en bajo, seguido de `STOP`. | pulsos | **13**, 14, 15 |
| Capacitancia de bus | Capacitancia total entre una línea I2C y masa. | pF | 2, 10, **13** |
| Capacitancia de carga (cristal) | Capacitancia que debe ver un cristal para oscilar a su frecuencia nominal. | pF | **2**, 5 |
| CHIP_PU | Pin de habilitación y reinicio del ESP32-S3. | V | **1**, 2, 6, 7, 9, 12, 15 |
| Ciclo de trabajo | Fracción del periodo en que el nodo o un transmisor está activo. | 1 o % | 7, **9**, 14, 15 |
| Clock stretching | Retención de `SCL` en bajo por un dispositivo para ganar tiempo. | s | 10, **13** |
| Core Reset | Reinicio del núcleo digital que conserva el dominio RTC. | — | **1**, 5, 6, 9, 14 |
| Corriente de masa | Corriente que un regulador consume y deriva a masa en función de la carga. | A | **7**, 9 |
| Corriente de reposo | Corriente de un regulador o dispositivo sin carga o en inactividad. | µA | **7**, 9, 13 |
| CPWG | Guía de onda coplanar con plano de masa, usada para la línea de RF de 50 Ω. | Ω | **3** |
| CRC-8 | Suma de verificación de 8 bits; en el AHT20, polinomio $x^8+x^5+x^4+1$ con semilla `0xFF`. | — | **10**, 13, 14 |
| Current_LSB | Valor en amperios de una cuenta del registro de corriente del INA219. | A | **8** |
| Deep-sleep (sueño profundo) | Modo de bajo consumo en que solo permanece activo el dominio RTC. | µA | 1, 2, 5, 7, 8, **9**, 10, 12, 14, 15 |
| Deriva (offset) | Cambio sistemático del error de un sensor con el tiempo o el estrés térmico. | unidad de la magnitud | 2, 3, 4, 5, 6, 7, 8, 9, 10, **11**, 12, 13, 14, 15 |
| Desacoplo | Condensadores próximos a la carga que suministran los transitorios de corriente. | µF | **1**, 2, 7, 10, 11, 13 |
| Dropout (caída) | Diferencia mínima entre entrada y salida para que un LDO mantenga la regulación. | V | **7** |
| eFuse | Bit programable una sola vez usado para configuración, claves y versiones. | — | 1, 2, 4, **5**, 6, 12, 14, 15 |
| EMI | Interferencia electromagnética. | — | 3, **13** |
| EOL (fin de línea) | Prueba funcional de cada unidad al final del ensamblaje. | — | 4, 5, 11, 14, **15** |
| EPAD | Pad térmico expuesto bajo el encapsulado, retorno de masa y disipación. | — | 1, **3** |
| ESD | Descarga electrostática; se ensaya según IEC 61000-4-2. | kV | 1, 2, 3, 7, 10, 11, **13**, 15 |
| ESP-IDF | Entorno de desarrollo oficial de Espressif. | — | 1, 2, **4**, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
| ESR | Resistencia serie equivalente de un condensador o cristal. | Ω | **1**, 2, 3, 7 |
| factory (partición) | Partición de aplicación de fábrica, distinta de las ranuras OTA. | — | **4**, 5 |
| Falsa aceptación / falso rechazo | Aceptar una unidad no conforme o rechazar una conforme. | probabilidad | 4, 6, 14, **15** |
| Filtro IIR | Filtro recursivo del BME280 que atenúa perturbaciones de presión y temperatura. | — | **10**, 12 |
| Forced mode | Modo del BME280 que realiza una medida y vuelve a reposo. | — | **10** |
| GUM | Guía para la expresión de la incertidumbre de medida. | — | **8** |
| HIL (hardware-in-the-loop) | Banco que excita y mide el dispositivo real bajo control automatizado. | — | **15** |
| I2C | Bus serie de dos líneas (`SDA`, `SCL`) en drenador abierto. | Hz | 2, 4, 5, 6, 7, 8, **10**, 13, 14, 15 |
| INA219 | Monitor bidireccional de corriente y potencia de Texas Instruments con interfaz I2C. | — | 7, **8**, 9, 13, 14, 15 |
| Incertidumbre expandida | Incertidumbre combinada multiplicada por el factor de cobertura ($U_{95}$, $k=2$). | unidad de la magnitud | 8, 11, **12**, 15 |
| Inyección de fallos | Provocación controlada de fallos para verificar la respuesta del sistema. | — | 5, **6**, 14, 15 |
| IWDT | Watchdog de interrupciones de ESP-IDF. | s | 5, **6**, 14 |
| LDO | Regulador lineal de baja caída. | — | 1, **7**, 8, 13 |
| Light-sleep | Sueño ligero con retención de memoria y reanudación rápida. | µA | 2, **9** |
| MSL | Nivel de sensibilidad a la humedad de un encapsulado, que fija su vida en planta. | — | 3, **11** |
| NVS | Almacenamiento no volátil clave-valor de ESP-IDF. | — | 1, **4**, 6, 14 |
| OTA | Actualización remota de firmware. | — | 1, 2, **4**, 5, 6, 12, 13, 14, 15 |
| otadata | Partición de dos sectores que registra la ranura seleccionada y su estado. | B | **4**, 5, 6, 14, 15 |
| Oversampling (sobremuestreo) | Promediado de varias conversiones para reducir ruido. | — | 9, **10** |
| Partición | Región de la Flash definida en la tabla de particiones. | B | 1, 2, **4**, 5, 6, 7, 13, 14, 15 |
| PENDING_VERIFY | Estado de una imagen OTA recién arrancada que aún no se ha confirmado. | — | **4**, 5, 6, 13, 14, 15 |
| PGA | Amplificador de ganancia programable del INA219 sobre la tensión shunt. | mV | **8**, 14, 15 |
| Power_LSB | Valor en vatios de una cuenta del registro de potencia: 20 veces `Current_LSB`. | W | **8** |
| PSRAM | Memoria RAM pseudoestática externa. | B | 1, **2**, 9, 10 |
| Pull-up | Resistencia que lleva una línea al riel positivo. | Ω | 1, 2, 4, 6, 8, 9, **10**, 13, 15 |
| Reacondicionamiento (rehidratación) | Tratamiento que restablece la humedad del polímero sensor tras un proceso térmico. | h, % HR | 10, **11**, 15 |
| Reflujo | Soldadura de componentes de montaje superficial en horno con perfil térmico. | °C, s | 3, 10, **11**, 15 |
| Resistencia shunt | Resistencia de muestreo en serie para medir corriente. | Ω | **8**, 9, 14, 15 |
| RF | Radiofrecuencia. | Hz | 1, 2, **3**, 4, 15 |
| RMSE | Raíz del error cuadrático medio de una calibración. | unidad de la magnitud | 11, **12** |
| Rollback | Regreso automático a la imagen válida anterior. | — | 4, **5**, 6, 13, 14, 15 |
| RSA-PSS | Esquema de firma RSA con relleno probabilístico usado por Secure Boot v2 en el ESP32-S3. | bit | 4, **5**, 6 |
| RTC (dominio) | Dominio de baja potencia que permanece alimentado en sueño profundo. | — | **1**, 2, 4, 5, 6, 9, 14, 15 |
| RWDT | Watchdog del dominio RTC, activo durante el arranque. | s | 1, 2, 4, 5, **6**, 14 |
| Secure Boot v2 | Cadena de arranque que verifica firmas con claves cuyo resumen reside en eFuses. | — | 1, 4, **5**, 6, 9, 14, 15 |
| security_version | Número monótono de versión de seguridad de una imagen. | — | **5** |
| SEN0193 | Módulo capacitivo de humedad de suelo con salida analógica de DFRobot. | V | **12**, 15 |
| Shadowing | Copia coherente de los registros de datos mientras dura una lectura en ráfaga. | — | **10** |
| Stack-up (apilamiento) | Secuencia de capas conductoras y dieléctricas de la PCB. | mil, mm | 1, 2, **3** |
| Strapping (pines de) | Pines muestreados en el arranque para fijar la configuración. | — | **1**, 10, 12, 15 |
| Stub | Ramal de línea sin terminar; en RF puede usarse como trampa de armónicos y en ESD debe evitarse. | mm | 2, **3**, 13 |
| Stuck bus (bus bloqueado) | Estado en que una línea I2C queda retenida en bajo. | — | 1, 3, 4, 5, 6, 8, 10, 12, **13**, 15 |
| Supervisor de tensión | Circuito que mantiene el reinicio hasta que la alimentación es válida. | V | **1**, 7 |
| t_fine | Variable intermedia de temperatura usada en la compensación del BME280. | cuentas | **10** |
| Tabla de particiones | Mapa binario de las particiones de la Flash. | — | 1, 2, **4**, 5, 6, 14, 15 |
| Telemetría de salud (heartbeat) | Trama periódica con contadores, medidas y estado del nodo. | B | 1, 2, 5, 7, 10, 11, 13, **14** |
| TLC555 | Temporizador usado como oscilador en el esquemático del SEN0193. | Hz | 4, **12** |
| TUR | Razón entre la anchura de la tolerancia y la incertidumbre de ensayo. | adimensional | **15** |
| TVS | Diodo supresor de transitorios. | V | 1, 2, 3, **13**, 15 |
| TWDT | Watchdog de tareas de ESP-IDF. | s | 4, **5**, 6, 13 |
| UART | Interfaz serie asíncrona usada para descarga y diagnóstico. | Bd | 1, **2**, 3, 6, 9, 14, 15 |
| USB Serial/JTAG | Controlador USB integrado para consola, descarga y depuración. | — | 1, **2** |
| VDD_SPI | Dominio que alimenta la memoria Flash y PSRAM. | V | **1**, 2, 6, 9 |
| Watchdog | Temporizador que reinicia o alerta si el sistema deja de responder. | s | 1, 2, 4, 5, **6**, 12, 13, 14, 15 |
| XTAL32K | Cristal externo de 32,768 kHz para el reloj RTC. | Hz | 1, **2**, 5 |
