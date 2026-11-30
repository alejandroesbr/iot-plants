# Apéndice — Erratas de las fuentes y marcas pendientes de verificación

Este apéndice se genera con `herramientas/auditoria_fase3.py` a partir de los capítulos 1 a 15. Reúne, sin reescribirlas, las erratas y discrepancias de las fuentes primarias señaladas en los capítulos y el inventario de marcas de verificación abiertas. Para corregir una errata o cerrar una marca, edite el capítulo y vuelva a ejecutar el script.

## A.1 Marcas de verificación pendientes

Total: **59** apariciones en 8 capítulos.

| Archivo | Línea | Tipo | Qué falta verificar |
|---|---|---|---|
| `cap-05.md` | 466 | fuente | soporte de esquema ECDSA P-256 en software MbedTLS bajo `CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT` para objetivo esp32s3 en ESP-IDF v6.1.1 |
| `cap-07.md` | 111 | datasheet | tensión de caída garantizada del `MCP1700-3302E/TO` a corrientes superiores a 250 mA |
| `cap-07.md` | 169 | datasheet | impedancia térmica transitoria $Z_{\theta JA}(t)$ del encapsulado TO-92 del `MCP1700` |
| `cap-07.md` | 177 | datasheet | capacitancia de salida máxima compatible con arranque y estabilidad |
| `cap-07.md` | 242 | fuente | duración máxima de ráfaga de transmisión Wi-Fi del ESP32-S3 para la configuración de red usada |
| `cap-07.md` | 262 | datasheet | corriente de fuga del condensador de reserva a 3,3 V y a la temperatura máxima de campo |
| `cap-07.md` | 299 | fuente | API de ESP-IDF para limitar la potencia de transmisión Wi-Fi y Bluetooth LE |
| `cap-07.md` | 477 | datasheet | regulador sustituto, corriente, caída y corriente de reposo |
| `cap-08.md` | 186 | datasheet | redondeo o truncamiento interno de los registros de corriente y potencia del `INA219` |
| `cap-08.md` | 259 | datasheet | valor de bus empleado por el registro de potencia en modo de solo *shunt* |
| `cap-08.md` | 609 | fuente | guía GUM para la distribución asignada a límites de especificación |
| `cap-09.md` | 171 | datasheet | capacidad útil, autodescarga, resistencia interna y curva de descarga a temperatura de campo de la celda seleccionada |
| `cap-09.md` | 272 | fuente | API de temporización de ESP-IDF con resolución de microsegundos y su comportamiento a través del sueño |
| `cap-09.md` | 276 | fuente | API de gestión de modos de sueño de ESP-IDF para temporizador RTC y entrada en Deep-sleep |
| `cap-09.md` | 464 | datasheet | capacidad, aprovechamiento y autodescarga de la celda elegida |
| `cap-11.md` | 75 | fuente | ventana temporal normalizada para calcular la rampa a partir de un registro de termopar |
| `cap-11.md` | 119 | datasheet | aleación y perfil completo de la recomendación de reflujo a 180 °C del AHT20 |
| `cap-11.md` | 120 | datasheet | umbral de temperatura que define el "peak time" de 30 a 70 s en la Figura 12-1 de F09 |
| `cap-11.md` | 141 | fuente | exactitud del tipo de termopar y del registrador empleados |
| `cap-11.md` | 167 | fuente | condiciones de horneado de un módulo MSL 3 fuera de plazo según J-STD-033 o instrucción de Espressif |
| `cap-11.md` | 176 | fuente | reversibilidad del offset inducido por desoldadura manual y su magnitud por magnitud medida |
| `cap-11.md` | 243 | fuente | apertura y espesor de plantilla recomendados por Bosch para el BME280 |
| `cap-11.md` | 354 | datasheet | procedimiento de retrabajo manual autorizado para BME280 y AHT20, incluida temperatura de boquilla, tiempo y número de intentos |
| `cap-11.md` | 362 | fuente | criterio para contabilizar un retrabajo local como ciclo de reflujo |
| `cap-11.md` | 378 | datasheet | humedad de la etapa de secado de la recuperación del AHT20 |
| `cap-11.md` | 385 | fuente | reacondicionamiento tras retrabajo manual de una placa con BME280 y AHT20 |
| `cap-11.md` | 521 | fuente | tiempo de estabilización del offset de presión del BME280 tras la soldadura |
| `cap-12.md` | 56 | datasheet | exactitud, tiempo de asentamiento, impedancia de salida y coeficiente térmico del SEN0193 |
| `cap-12.md` | 58 | datasheet | tensión de caída del XC6206P302 a la corriente del módulo |
| `cap-12.md` | 83 | datasheet | nodo eléctrico y capacitancia del electrodo sensor, ausentes en F16 |
| `cap-12.md` | 87 | datasheet | componentes de la placa v1.2 de terceros frente al esquemático V1.0 |
| `cap-12.md` | 91 | datasheet | umbrales, niveles de salida y frecuencia máxima del TLC555CDR a 3,0 V |
| `cap-12.md` | 130 | datasheet | caída directa del 1N4148WS en función de corriente y temperatura |
| `cap-12.md` | 275 | datasheet | error del ADC en temperatura y con radio activa |
| `cap-12.md` | 295 | datasheet | corriente de fuga y capacitancia de muestreo de la entrada ADC |
| `cap-12.md` | 385 | datasheet | coeficiente térmico del SEN0193 y de su cadena con el ADC |
| `cap-12.md` | 435 | datasheet | profundidad máxima de inmersión del SEN0193 |
| `cap-12.md` | 621 | fuente | identificador de `adc_atten_t` correspondiente a 6 dB en ESP-IDF v6.1.1 |
| `cap-12.md` | 781 | fuente | deriva en servicio y vida útil del recubrimiento del SEN0193 |
| `cap-12.md` | 920 | datasheet | nodo del electrodo sensor |
| `cap-14.md` | 36 | fuente | API de transporte de ESP-IDF seleccionada y sus garantías de entrega e integridad |
| `cap-14.md` | 99 | fuente | configuración de `RTC_CNTL_BROWN_OUT_RST_SEL` y manejador de *brownout* aplicados por ESP-IDF v6.1.1 |
| `cap-14.md` | 100 | fuente | códigos de reinicio resultantes tras el manejador de pánico de ESP-IDF v6.1.1 |
| `cap-14.md` | 107 | fuente | uso de `RTC_CNTL_RTC_STORE0`–`STORE7` por ESP-IDF v6.1.1 en ESP32-S3 |
| `cap-14.md` | 108 | fuente | valor de los registros de retención tras *System Reset* y *Chip Reset* |
| `cap-14.md` | 111 | fuente | formato interno, nivelación de desgaste y coste de `nvs_commit()` en la biblioteca NVS de ESP-IDF v6.1.1 |
| `cap-14.md` | 151 | datasheet | escalado de los registros `0x01` y `0x02` del INA219 con resolución de 9 a 11 bits |
| `cap-14.md` | 176 | fuente | duración de ráfagas de transmisión 802.11 del firmware concreto, medida con osciloscopio |
| `cap-14.md` | 620 | fuente | firmas, códigos de error y semántica de atomicidad de `nvs_open()`, `nvs_get_blob()`, `nvs_set_blob()`, `nvs_commit()` y `nvs_close()` en ESP-IDF v6.1.1 |
| `cap-14.md` | 620 | fuente | firma y errores de `nvs_flash_init()` |
| `cap-14.md` | 626 | fuente (en código) | API NVS |
| `cap-14.md` | 638 | fuente (en código) | `nvs_open()` y `NVS_READWRITE` |
| `cap-14.md` | 643 | fuente (en código) | `nvs_get_blob()` y `nvs_close()` |
| `cap-14.md` | 661 | fuente (en código) | `nvs_set_blob()` y `nvs_commit()` |
| `cap-14.md` | 793 | fuente | sobrecarga por mensaje del transporte elegido |
| `cap-15.md` | 139 | fuente | dispersión y deriva de la corriente de entrada `VIN-` del INA219, no acotadas en F02 |
| `cap-15.md` | 160 | fuente | ciclo de reacondicionamiento acelerado compatible con BME280 y AHT20 montados en la misma placa |
| `cap-15.md` | 189 | fuente | comportamiento de `esp_ota_check_rollback_is_possible()` tras la primera actualización de un equipo enviado con otadata borrado |
| `cap-15.md` | 383 | fuente | estado OTA que deja `otatool.py` `switch_ota_partition` con rollback habilitado |

## A.2 Erratas y discrepancias por capítulo

### Capítulo 1 — Arquitectura de alimentación, temporización de arranque y pines de *strapping* del ESP32-S3

**1.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-01.md`, línea 476)

Durante la inspección cruzada de **F01**, **F07**, **F08** y **F09** se identificaron tres discrepancias documentales que el ingeniero debe conocer al consultar los manuales originales:

1. **Inversión del bit `RTC_CNTL_BROWN_OUT_RST_SEL` en el texto del TRM frente al diagrama y al mapa de registros (F08, p. 576 frente a pp. 575 y 623):**
   - En la sección 10.3.4.4 (*Brownout Detector*, p. 576), la lista descriptiva afirma para `bod_mode0_rst_sel` (`RTC_CNTL_BROWN_OUT_RST_SEL`): «`0`: resets the chip; `1`: resets the system».
   - Sin embargo, tanto el esquema lógico de la Figura 10.3-9 (p. 575, donde la entrada `0` del multiplexor conduce a *System Reset* y la entrada `1` a *Chip Reset*) como la definición oficial del Registro 10.51 `RTC_CNTL_RTC_BROWN_OUT_REG (0x00E8)` (p. 623: «`1`: Chip reset `0`: System reset») establecen exactamente la polaridad opuesta.
   - **Criterio adoptado en este libro:** se toma como verdadera la definición del Registro 10.51 y de la Figura 10.3-9 (`0` = *System Reset*, valor de reset del registro; `1` = *Chip Reset*).

2. **Discrepancia entre el valor dibujado en el esquemático periférico del `WROOM-1` y el texto adjunto para el condensador de `EN` (F09, Sección 9, Fig. 9-1, p. 41):**
   - En la Figura 9-1 (*Peripheral Schematics*), el condensador `C1` conectado entre el pin `EN` y `GND` aparece rotulado como `0.1uF` junto a `R1 = TBD`.
   - En el segundo punto del texto inmediatamente inferior a la misma figura (p. 41), así como en F01 (Sección 1.3.3, p. 8), Espressif indica: «The recommended setting for the RC delay circuit is usually $R = 10\ \text{k}\Omega$ and $C = 1\ \mu\text{F}$». Con $0{,}1\ \mu\text{F}$ y $10\ \text{k}\Omega$, la constante de tiempo cae de $10\ \text{ms}$ a $1{,}0\ \text{ms}$ ($t_{0{,}75} = 1{,}39\ \text{ms}$), reduciendo diez veces la tolerancia frente a rebotes de alimentación al encender. Este libro adopta $10\ \text{k}\Omega$ y $1\ \mu\text{F}$ para fuentes rápidas, o supervisor activo para fuentes lentas.

3. **Erratas tipográficas menores en F01 y F07:**
   - En F01 (Sección 1.3.2, p. 7) aparece impreso «When using `VDDVDD_SPI_SPI` as the power supply pin...» por duplicación tipográfica de `VDD_SPI`.
   - En F07 (Tabla 3-5, p. 35) se imprime «USB Serieal/JTAG Controller» en lugar de «USB Serial/JTAG Controller». Ninguna de las dos altera valores numéricos.

### Capítulo 2 — Subsistema de memoria Flash/PSRAM, fuentes de reloj e interfaces de programación

**2.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-02.md`, línea 409)

La verificación documental cruzada entre **F01**, **F07**, **F08** y **F09** reveló cuatro inconsistencias técnicas en la documentación oficial de Espressif que deben tenerse presentes al diseñar esquemáticos o controladores de bajo nivel:

1. **Permutación de señales diferenciales `SPICLK_P_DIFF` y `SPICLK_N_DIFF` en tablas de resumen (F07, p. 79 y F09, p. 11 frente a F07, p. 22 y F08, p. 494):**
   - En la Tabla 2-4 (*IO MUX Functions*, p. 22) de **F07** y en la lista maestra de `IO_MUX` del Capítulo 6 de **F08** (p. 494), el pin 36 (`SPICLK_N` / `GPIO48`) corresponde a `SPICLK_N_DIFF` y el pin 37 (`SPICLK_P` / `GPIO47`) corresponde a `SPICLK_P_DIFF`.
   - Sin embargo, en el apéndice *Consolidated Pin Overview* de **F07** (Tabla 7-1, p. 79) y en la Tabla 3-1 de **F09** (p. 11), las etiquetas aparecen invertidas (`SPICLK_N` asociado a `SPICLK_P_DIFF` y `IO47` asociado a `SPICLK_P_DIFF`, pero en F07 p. 79 pin 37 `SPICLK_P` figura como `SPICLK_N_DIFF`). **Criterio verificado:** la polaridad física verdadera es `Pin 37 / SPICLK_P / GPIO47 = SPICLK_P_DIFF` y `Pin 36 / SPICLK_N / GPIO48 = SPICLK_N_DIFF` conforme a F08 (p. 494) y F07 (Tabla 2-4, p. 22).

2. **«Cada byte» frente a «cada *nibble* (4 bits)» en `RTC_CNTL_XTAL32K_CLK_FACTOR_REG` (F08, Sección 14.3.2, p. 681 frente a Registro 10.54, p. 624):**
   - El texto de la Sección 14.3.2 afirma literalmente: «Each byte in this register corresponds to a divisor component ($x_0 \sim x_7$)». Ocho bytes requerirían un registro de $64\ \text{bits}$, pero el Registro 10.54 (`0x00F4`, p. 624) tiene $32\ \text{bits}$ (`[31:0]`), por lo que cada componente $x_k$ ocupa en realidad un campo de **$4\ \text{bits}$ (*nibble*)** ($8 \times 4 = 32\ \text{bits}$).

3. **Número máximo de bits de parada en `UART` (F07, Sección 4.2.1.1, p. 51 frente a F08, Secciones 26.2 y 26.4.4, pp. 924, 930):**
   - **F07** enumera en la lista de características de `UART`: «Stop bits of 1, 1.5, 2, or 3 bits», mientras que el manual de referencia **F08** documenta únicamente «1, 1.5, or 2 bits» configurados mediante `UART_STOP_BIT_NUM` (con retardo adicional de inversión de sentido de 1 ciclo en modo RS-485 mediante `UART_DL0_EN`/`UART_DL1_EN`; p. 932).

4. **Denominación de variedades con PSRAM en nota de consumo de **F07** (Sección 5.6.2, p. 67):**
   - El párrafo introductorio cita textualmente `ESP32-S3FH8` y `ESP32-S3FN4R2` en lugar de las referencias comerciales vigentes en la Tabla 1-1 (`ESP32-S3FN8` y `ESP32-S3FH4R2`).

### Capítulo 3 — Diseño de radiofrecuencia (RF), apilamiento de PCB de 4 capas y verificación de layout

**3.3.4 Discrepancias y advertencias críticas entre hojas técnicas de chip y de módulo** (`cap-03.md`, línea 322)

1. **Reducción a la mitad de la inmunidad ESD CDM y límite de reflujo único en módulos `WROOM-1`/`1U` (F09, Sección 12, p. 47 frente a F07, Tabla 5-13, p. 69):**
   - Mientras el SoC QFN56 soporta `CDM ±1000 V`, clasificación `MSL 3` y **tres ciclos de reflujo a $260\ \text{°C}$** (`F07`, p. 69), el módulo `ESP32-S3-WROOM-1`/`1U` está especificado a **`CDM ±500 V`** y **un único ciclo de soldadura por reflujo con pico de $235$ a $250\ \text{°C}$** (`F09`, Secciones 12.2–12.3, p. 47). Por ello, el módulo debe montarse siempre en la cara de la última pasada de horno (`L1_Top`, coherente con la recomendación de F01 p. 20 de no poblar componentes en `L4_Bottom`).
2. **Incompatibilidad de huella `EPAD` en `ESP32-S3FH4R2` (F07, Figs. 7-1 y 7-2, pp. 77–78):**
   - A pesar de compartir la denominación comercial «QFN56 ($7 \times 7\ \text{mm}$)», el encapsulado de Forehope Electronic utilizado exclusivamente en `ESP32-S3FH4R2` amplía el `EPAD` de $4{,}0 \times 4{,}0\ \text{mm}$ a **$5{,}7 \times 5{,}7\ \text{mm}$**. Si en una PCB de 2 capas se enruta `VDD33` por la capa superior entre los pads periféricos y un `EPAD` dibujado de $4{,}0\ \text{mm}$ (siguiendo el consejo de 2 capas de F01, p. 22) y luego compras sustituye el chip por `ESP32-S3FH4R2`, el metal expuesto del nuevo `EPAD` puentea y cortocircuita el riel de $3{,}3\ \text{V}$ a `GND` si la máscara antisoldante sufre cualquier rasguño.
3. **Redondeo de $dI_{\text{ESD}}/dt$ y errata tipográfica en F23 (pp. 2 y 4):**
   - En la p. 2 de `SLVA680A` se duplica accidentalmente un párrafo completo sobre baja impedancia, y en la Sección 2.1 (p. 4) el cociente $30\ \text{A} / 0{,}8\ \text{ns} = 3{,}75 \times 10^{10}\ \text{A/s}$ se redondea a una cifra significativa como $4 \times 10^{10}\ \text{A/s}$ (criterio conservador que adoptamos en los cálculos de diseño de este capítulo).

### Capítulo 4 — Arquitectura de particiones en ESP-IDF, máquina de estados de arranque y autopruebas posarranque (*health checks*)

**4.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-04.md`, línea 607)

Al auditar **F08** y **F11** para la redacción de este capítulo se documentan dos erratas en los textos oficiales del fabricante:

1. **Dirección errónea de `RTC SLOW Memory` en el texto descriptivo del TRM frente a la tabla oficial de mapeo (F08, Sección 4.3.2, p. 404 frente a Tabla 4.3-1, p. 403):**
   - En la Tabla 4.3-1 (*Internal Memory Address Mapping*, p. 403), el segmento `RTC SLOW Memory` ($8\ \text{KB}$) figura correctamente mapeado entre `0x5000_0000` y `0x5000_1FFF` ($8192\ \text{B}$).
   - Sin embargo, en el punto «7. RTC SLOW Memory» de la página siguiente (p. 404), el texto afirma: «addressed by the CPU through the data/instruction bus via shared address `0x5000_E000 ~ 0x5001_FFFF`, as described in Table 4.3-1», intervalo que abarcaría $72\ \text{KB}$ e contradice la propia tabla citada.
   - **Criterio adoptado:** el rango físico real en el bus compartido de datos/instrucciones es `0x5000_0000`–`0x5000_1FFF` (además de su ventana como periférico en `0x6002_1000`–`0x6002_2FFF`, Tabla 4.3-3, p. 408).

2. **Nombre inexistente de función de API en la sección narrativa de *Anti-rollback* de la guía OTA (F11, Sección *A Typical Anti-rollback Scheme Is* frente a *API Reference*):**
   - En la explicación del flujo *anti-rollback*, **F11** escribe literalmente `esp_ota_mark_app_invalid_rollback_with_reboot()`.
   - No obstante, tanto en la sección *App Rollback* como en la referencia formal del encabezado `components/app_update/include/esp_ota_ops.h` del mismo documento **F11**, el identificador real exportado por ESP-IDF es `esp_ota_mark_app_invalid_rollback_and_reboot()` (junto con su variante sin reinicio `esp_ota_mark_app_invalid_rollback()`). Invocar la variante con `_with_` produce un error de símbolo indefinido al enlazar.

### Capítulo 5 — Rollback automático, protección *anti-rollback* y verificación criptográfica de imágenes OTA

**5.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-05.md`, línea 458)

1. **Contradicción literal sobre la lectura de Flash bajo `EFUSE_ENABLE_SECURITY_DOWNLOAD` en el TRM (F08, Sección 8.2, p. 536):**
   - Al describir `EFUSE_ENABLE_SECURITY_DOWNLOAD`, la primera oración en la p. 536 de **F08** afirma: «the secure download mode is enabled, allowing **reading**, writing, and erasing plaintext flash».
   - Apenas tres frases después, dentro del mismo párrafo, el manual se contradice: «For example, writing to flash is allowed, **but reading is not**. To read flash, please switch to SPI Boot mode and enable the bootloader».
   - **Criterio adoptado:** en modo *Secure Download* (`CONFIG_SECURE_ROM_DL_MODE_ENABLED`), `esptool` únicamente tiene permitido escribir a la Flash, bloqueándose los comandos de lectura directa de memoria y acceso a registros para impedir la extracción de credenciales o claves.

2. **Alcance de esquemas de firma en el ESP32-S3 frente a resúmenes generales de *Secure Boot v2* (F07, p. 48; F08, Cap. 20; F13):**
   - Aunque las presentaciones multi-arquitectura de ESP-IDF agrupan bajo la denominación *Secure Boot v2* tanto a RSA-PSS 3072 como a ECDSA (curvas P-256 / P-192 empleadas en SoCs RISC-V posteriores), tanto **F07** (Sección 4.1.4.4, p. 48) como **F08** (Parte IV) y **F13** (*Secure Boot v2 — ESP32-S3*) confirman que el silicio del ESP32-S3 carece de periférico ECC y soporta en hardware y ROM **exclusivamente RSA-PSS 3072**. En caso de requerir verificación puramente por software de firmas ECDSA P-256 sobre un ESP32-S3 sin *Secure Boot* de hardware, queda marcado `[VERIFICAR EN FUENTE: soporte de esquema ECDSA P-256 en software MbedTLS bajo CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT para objetivo esp32s3 en ESP-IDF v6.1.1]`.

3. **Notación ambigua del inverso modular $M^{-1}$ en el capítulo del acelerador RSA del TRM (F08, Sección 20.3.1, p. 874):**
   - En la p. 874 de **F08** se escribe el sistema $M^{-1} \times M + 1 = R \times R^{-1}$ seguido de $M' = M^{-1} \bmod b$ (con $b = 2^{32}$). Si un lector interpreta $M^{-1} \bmod 2^{32}$ en su acepción aritmética estándar (el entero $u$ tal que $u \cdot M \equiv +1 \pmod{2^{32}}$), cargará el valor erróneo en `RSA_M_PRIME_REG`. Reduciendo la primera igualdad módulo $b = 2^{32}$ (dado que $2^{32}$ divide a $R = 2^{3072}$) se obtiene $M' \cdot M + 1 \equiv 0 \pmod{2^{32}}$, es decir, $M' \equiv -M_{\text{inv}} \pmod{2^{32}}$, tal como se corrigió explícitamente en la Ec. (5.6).

### Capítulo 6 — Protocolo de inyección de fallos y validación de actualizaciones OTA antes de liberación

**6.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-06.md`, línea 355)

1. **Referencias erróneas a `parttool.py` dentro de la documentación oficial de `otatool.py` (F11, Sección *OTA Tool `otatool.py`*):**
   - En el ejemplo oficial de la API Python de `otatool.py` en **F11** se lee el comentario `# Create a parttool.py target device connected on serial port /dev/ttyUSB1` justo encima de `target = OtatoolTarget("/dev/ttyUSB1")`.
   - Más abajo, en la sección *Command-line Interface* de `otatool.py`, la descripción de `command-args` repite: «these are arguments that are needed for executing the main command (`parttool.py`), mostly pertaining to the target device». Ambas menciones son erratas de edición por copia desde **F10**; el módulo, clase y ejecutable correctos para manipular `otadata` y conmutar ranuras OTA son `otatool`, `OtatoolTarget` y `otatool.py`.

2. **Repetición ambigua del bit `RTC_CNTL_SWD_FEED` en el flujo del *Super Watchdog* del TRM (F08, Sección 13.3.2.2, p. 678):**
   - Al describir cómo alimentar el *Super Watchdog* (`SWD`, cuyo periodo es ligeramente inferior a $1\ \text{s}$ con interrupción de preaviso $\sim 100\ \text{ms}$ antes del vencimiento y llave de escritura `0x8F1D312A` en `RTC_CNTL_SWD_WKEY`), el tercer punto de la p. 678 indica que la CPU principal puede alimentarlo directamente «by setting `RTC_CNTL_SWD_FEED`», o bien enviar una interrupción al coprocesador `ULP-RISC-V` para pedirle que lo alimente también «by setting `RTC_CNTL_SWD_FEED`», asignando el mismo identificador de campo a dos mecanismos distintos. En aplicaciones ESP-IDF ordinarias el `SWD` opera con autoalimentación o gestión interna del núcleo de sistema, verificándose su eventual disparo mediante el código `0x12` en `RTC_CNTL_RESET_CAUSE_PROCPU[5:0]` [F08, Tabla 7.1-1, p. 528, y p. 678].

### Capítulo 7 — Etapas de regulación lineal de ultra bajo consumo: análisis de diseño con `MCP1700-3302E/TO`

**7.3.5 Erratas y discrepancias detectadas en las fuentes** (`cap-07.md`, línea 459)

1. **F06, p. 14 frente a pp. 4 y 15:** la sección 6.2.1 estima $\theta_{JA}$ del SOT-23 en 230 °C/W, mientras la tabla térmica y el ejemplo usan 212 °C/W. No afecta al TO-92.
2. **F06, p. 1 frente a p. 3:** la caída típica de 178 mV se condiciona a $V_{OUT} = 2{,}8$ V en la portada y a $V_R \ge 2{,}5$ V en la tabla.
3. **F06, pp. 3 y 16 frente a p. 12:** la tabla exige un mínimo de 250 mA continuos; la sección 6.5 permite pulsos superiores sin acotar amplitud ni duración y cita 550 mA típicos de límite; la sección 4.2 describe un corte con reintento ante corriente excesiva sin indicar el umbral ni el tiempo.
4. **F08, p. 576 frente a p. 623:** la sección 10.3.4.4 asigna a `bod_mode0_rst_sel` el valor 0 al reinicio de chip y 1 al de sistema; el Registro 10.51 declara lo contrario. La discrepancia ya se registró en la Sección 1.3.4.

### Capítulo 8 — Metrología digital de corriente y potencia en lado alto por I2C con `INA219`

**8.3.5 Erratas y discrepancias detectadas en las fuentes** (`cap-08.md`, línea 549)

1. **F02, pp. 17 y 20:** el LSB máximo se define dividiendo entre 4096, pero los resultados impresos (146,520 $\mu$A y 14,652 $\mu$A) corresponden a dividir entre 4095; los correctos son 146,484 $\mu$A y 14,648 $\mu$A. No altera el LSB elegido.
2. **F02, p. 15 frente a p. 30:** las condiciones de borrado de `CNVR` difieren. La p. 15 cita la lectura de un «registro de estado» y el disparo mediante un «pin Convert», elementos ausentes del mapa de registros y de los terminales; la p. 30 indica escritura de un modo nuevo o lectura del registro de potencia.
3. **F02, pp. 20 y 31:** el $\text{Cal} = 4311$ del Ejemplo 2 no puede almacenarse porque `D0` es siempre 0.
4. **F02, pp. 6–7:** los ejes de las Figuras 2 y 4 rotulan el *offset* en mV y los de las Figuras 9 y 11 la corriente de apagado en mA, incompatibles en magnitud con los microvoltios y microamperios de las tablas de las pp. 3–4.

### Capítulo 9 — Perfiles dinámicos de consumo, modos de sueño profundo y presupuesto energético de nodos autónomos

**9.3.4 Erratas y discrepancias detectadas en las fuentes** (`cap-09.md`, línea 418)

1. **F03:** la portada identifica el documento como `BST-BME280-DS001-24` (febrero de 2024), pero los pies de las pp. 8, 9, 51 y 52 rotulan `BST-BME280-DS001-23`, revisión 1.23 (enero de 2022).
2. **F03, Tabla 1:** las corrientes de medida aparecen en la columna «Typ» con la condición «Max value at» 85 °C o $-40$ °C; deben tratarse como valores de temperatura extrema, no como típicos a 25 °C.
3. **F05, p. 3:** el texto remite el consumo a la «Table 1», que es la de humedad; las cifras eléctricas están en la Tabla 2 (p. 2).
4. **F05, p. 2:** la tabla de consumo no declara máximo para la corriente de medida ni valor típico para la de reposo.

### Capítulo 10 — Integración digital por I2C de sensores ambientales: arquitectura y compensación del `BME280` y `AHT20`

**10.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-10.md`, línea 813)

La inspección documental exhaustiva de **F03** y **F05** reveló cinco erratas e inconsistencias internas que conviene documentar explícitamente para evitar errores al contrastar los manuales originales:

1. **Errata por copia y pega en el registro `0xFE` del `BME280` (F03, Sección 5.4.9, Tabla 31, p. 31):**
   - El párrafo introductorio de la Sección 5.4.9 (*Register 0xFD…0xFE «hum»*) repite por error el texto de temperatura («*The "temp" register contains the raw temperature measurement output data ut[19:0]*»), y en la columna *Name* de la Tabla 31 el registro `0xFE` figura rotulado como `temp_lsb[7:0]` en lugar de `hum_lsb[7:0]`.
   - Tanto la descripción contigua («*Contains the LSB part uh[7:0] of the raw humidity measurement output data*») como el mapa global de memoria de la Tabla 18 (p. 27) confirman inequívocamente que `0xFE` es `hum_lsb`.
2. **Referencia cruzada errónea en el registro `0xF5` del `BME280` (F03, Sección 5.4.6, Tabla 26, p. 30):**
   - La fila `filter[2:0]` de la Tabla 26 remite a «*See Table 27 for settings*», cuando la Tabla 27 contiene los tiempos `t_sb[2:0]` y los coeficientes del filtro IIR se encuentran en la **Tabla 28** (p. 30). Asimismo, en el listado en C del Apéndice 8.1 (p. 49) aparece un punto y coma errático tras el prototipo `double bme280_compensate_H_double(BME280_S32_t adc_H);` antes de la llave de apertura `{`, y el pie de las páginas interiores 2–59 conserva la cadena `BST-BME280-DS001-23 Revision_1.23_012022` pese a corresponder al documento `BST-BME280-DS001-24` (rev. 1.24, pp. 1 y 60).
3. **Tres tiempos distintos de estabilización posencendido en el manual del `AHT20` (F05, pp. 5, 7 y 8):**
   - La Nota 2 de la Figura 15-1 (p. 5) menciona elevar `SCL` y `SDA` tras `5 ms`; la Sección 5.1 (p. 7) indica que el sensor tarda «*20 milliseconds at most*» en entrar en reposo; mientras que el procedimiento paso a paso de la Sección 5.4 (Paso 1, p. 8, añadido en la revisión V1.1) ordena «*Wait 40ms after power-on*» antes de consultar el estado con `0x71`. En diseño industrial se adopta la cota superior de **40 ms**, que satisface simultáneamente las tres secciones.
4. **Discrepancia menor en la espera de conversión del `AHT20` (F05, p. 8 frente a p. 9):**
   - El Paso 3 de la Sección 5.4 (p. 8) estipula esperar `80 ms` tras `0xAC 0x33 0x00`, mientras que la nota superior de la página 9 indica «*delays more than 75 milliseconds*». Esperar inicialmente 80 ms y verificar `Bit[7] == 0` con reintentos acotados absorbe ambas especificaciones.
5. **Nomenclatura no estándar de modos I2C en el `AHT20` (F05, Tabla 8, p. 7):**
   - La Tabla 8 titula la columna de 0 a 400 kHz como «*I2C High speed mode*». Conforme a la especificación oficial de NXP (**F21**, Tablas 11 y 12, pp. 44–46), el régimen de hasta 400 kHz se denomina **Fast-mode**, reservándose *High-speed mode* (*Hs-mode*) para transferencias de hasta 3,4 Mbit/s (soportadas por el `BME280`, pero no por el `AHT20` ni por el controlador maestro del ESP32-S3).

### Capítulo 11 — Manufactura térmica, soldadura por reflujo, retrabajo manual y reacondicionamiento de polímeros sensores

**11.3.6 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-11.md`, línea 493)

1. **Revisión de la hoja del `BME280` (F03):** la portada declara la revisión 1.24 (DS001-24), mientras que pies de página interiores indican BST-BME280-DS001-23, revisión 1.23.
2. **Carácter del reacondicionamiento (F03):** la nota de la p. 9 lo presenta como recomendado y remite a la sección 7.8; el procedimiento figura en la sección 7.9 (p. 46), que lo declara obligatorio. **F04** también lo declara obligatorio e incluye un reposo de una hora a temperatura ambiente.
3. **Referencia interna (F04, p. 21):** el texto remite a un apartado 7.1.7 que no aparece como encabezado en el documento.
4. **Tiempo en el pico (F04 frente a F14):** **F04** admite 260 °C durante 20 a 40 s; la Tabla 1-1 de **F14** fija 30 s dentro de 5 °C de la temperatura de clasificación para el perfil sin plomo. Las definiciones no son idénticas (Ec. 11.3).
5. **Nombre de la etapa de secado (F05):** la etapa rotulada *Drying* se prescribe a 80–85 °C con más de 75 % HR, es decir, en ambiente húmedo.

### Capítulo 12 — Adquisición analógica y conversión ADC en sensores capacitivos de campo (`SEN0193` v1.2)

**12.3.6 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-12.md`, línea 754)

1. **Electrodo ausente (F16):** el esquemático V1.0 no dibuja el elemento sensor ni su punto de conexión, de modo que ningún componente representado depende de la humedad (Sección 12.2.2).
2. **Rotulado del regulador (F16):** el terminal de masa del `XC6206P302` aparece rotulado `ADJ`.
3. **Versión de la placa (F15 y F16):** las fuentes oficiales incorporadas describen el `SEN0193` y el esquemático V1.0; ninguna documenta una variante «v1.2».

### Capítulo 13 — Resiliencia de buses en campo: recuperación de bloqueos I2C, protección ESD y aislamiento de fallos

**13.3.4 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-13.md`, línea 591)

Al auditar los manuales oficiales empleados en este capítulo se documentan cuatro discrepancias técnicas relevantes:

1. **Inversión de `tHIGH` y `tLOW` y error de unidad en `tSUDAT` en el manual del `AHT20` (F05, Tabla 8, p. 7 frente a F21, Tabla 11, p. 44):**
   - En la Tabla 8 de **F05**, la fila `SCL Clock High Level Width (tHIGH)` consigna mínimos de `4.7` $\mu\text{s}$ ($100\ \text{kHz}$) y `1.3` $\mu\text{s}$ ($400\ \text{kHz}$), mientras que `SCL Clock Low Level Width (tLOW)` indica `4.0` $\mu\text{s}$ y `0.6` $\mu\text{s}$: exactamente los valores permutados respecto de la especificación oficial I2C (`tLOW = 4,7` / `1,3` $\mu\text{s}$ y `tHIGH = 4,0` / `0,6` $\mu\text{s}$ en **F21**, Tabla 11).
   - En la misma Tabla 8, `Data Setting Time Relative to SCL SDA Edge (tSUDAT)` imprime `250` y `100` con unidad `μs` en lugar de `ns` ($250\ \mu\text{s}$ haría imposible siquiera operar a $10\ \text{kHz}$). Se adoptan los valores canónicos de **F21** ($250\ \text{ns}$ y $100\ \text{ns}$).
2. **Circuito de corte de masa incompatible con buses compartidos en el manual del `AHT20` (F05, Sección 2.5, Fig. 15-2, p. 5 frente a Tabla 6, p. 6):**
   - La Figura 15-2 sugiere apagar el `AHT20` interrumpiendo su pin `GND` mediante transistores. Como se demostró en la sección 13.2.4, en un bus I2C compartido con otros esclavos esta práctica polariza los pines `SDA`/`SCL` a $-3{,}3\ \text{V}$ respecto del `GND` local del sensor, infringiendo el límite absoluto de $-0{,}3\ \text{V}$ de la Tabla 6 de la misma hoja técnica. En este libro se prohíbe el corte de masa y se exige conmutación en lado alto coordinada.
3. **Discrepancias internas en el Capítulo 27 del TRM del ESP32-S3 (F08, pp. 992–993, 1020–1021 y 1027):**
   - El texto de la sección 27.4.8 (pp. 992–993) establece que `I2C_SCL_ST_TO_I2C` e `I2C_SCL_MAIN_ST_TO_I2C` deben ser $\le 22$ ($2^{22}$ ciclos), mientras que la descripción de los Registros 27.9 (`0x0078`, p. 1020) y 27.10 (`0x007C`, p. 1021) indica «no more than 23». Por diseño conservador, debe respetarse el techo $\le 22$.
   - En el Registro 27.19 `I2C_SR_REG (0x0008)` (p. 1027), las descripciones de `I2C_RXFIFO_CNT` («number of data bytes to be sent») e `I2C_TXFIFO_CNT` («number of data bytes received in RAM») están intercambiadas por errata editorial.
4. **Frecuencia de `RC_FAST_CLK` en la guía HTML de ESP-IDF frente al TRM del ESP32-S3 (F19 frente a F08, p. 988):**
   - En **F19** se describe `I2C_CLK_SRC_RC_FAST` como un oscilador RC interno de $20\ \text{MHz}$, pero en el silicio del ESP32-S3 la frecuencia nominal de `RC_FAST_CLK` es $17{,}5\ \text{MHz}$ (**F08**, Sección 27.4.1, p. 988). Para temporización determinista del bus I2C siempre debe seleccionarse `I2C_CLK_SRC_XTAL` ($40\ \text{MHz}$).

### Capítulo 14 — Telemetría de diagnóstico remoto y observabilidad de flota en producción

**14.3.7 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-14.md`, línea 749)

1. **Estado tras un arranque no confirmado (F11).** La introducción de *App Rollback* afirma que si la aplicación no puede arrancar o ejecutar el código de confirmación, el cargador la marca `ESP_OTA_IMG_INVALID` en el siguiente intento. Las secciones *App OTA State*, *Rollback Process* y *Where the States Are Set* indican que `ESP_OTA_IMG_PENDING_VERIFY` se sobrescribe con `ESP_OTA_IMG_ABORTED`. La telemetría admite ambos.
2. **Nombre de función (F11, sección *Anti-rollback*).** El texto menciona `esp_ota_mark_app_invalid_rollback_with_reboot()`; la referencia de la API declara `esp_ota_mark_app_invalid_rollback_and_reboot()`.
3. **Numeración de documento (F03).** La portada declara la revisión 1.24 (`BST-BME280-DS001-24`), mientras los pies de las páginas consultadas rotulan `DS001-23`, revisión 1.23.
4. **Orden de la Tabla 7.1-1 (F08, p. 528).** Los códigos no aparecen en orden numérico, sino agrupados por tipo de reinicio; una transcripción que presuma orden numérico asigna mal el tipo de reinicio.

### Capítulo 15 — Bancos de prueba automatizados (*Hardware-in-the-Loop*) y lista de verificación predespliegue

**15.3.7 Erratas y discrepancias detectadas en las fuentes primarias** (`cap-15.md`, línea 516)

1. **Rehidratación y secado incompatibles en placa compartida (F04, p. 8, frente a F05, p. 2).** El secado a 120 °C obligatorio en dos rutas del `BME280` supera el intervalo de trabajo del `AHT20`. No es errata de ninguna hoja por separado, pero sí un conflicto de integración.
2. **Valores de exactitud del `BME280` (F03, Tablas 2 y 4).** Las tolerancias aparecen en la columna típica, mientras el texto las denomina tolerancia de exactitud; no deben presentarse como máximos garantizados.
3. **Estado tras reinicio sin confirmación (F11).** La guía menciona tanto `INVALID` como `ABORTED` según la sección; PV-20 acepta cualquiera de los dos.
4. **Salida del `SEN0193` frente al intervalo del ADC (F15 frente a F07, Tabla 5-6).** 3,0 V de salida máxima frente a 2900 mV de intervalo efectivo.
