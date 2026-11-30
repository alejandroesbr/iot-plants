# Capítulo 6 — Protocolo de inyección de fallos y validación de actualizaciones OTA antes de liberación

**Módulo 2 — Arquitectura de firmware resiliente y actualizaciones OTA en producción**

**Prerrequisitos:** Capítulos 4 y 5 (particionado, `otadata`, autopruebas posarranque, *rollback*, *anti-rollback* y firma RSA-PSS 3072), además de las Secciones 1.2.1, 1.2.3 y 1.2.4.

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), sección 1.5 (pp. 35–36).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), sección 5.7, Tabla 5-11 (pp. 68–69).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulos 7, 10, 13 y 27 (pp. 526–528, 574–586, 672–678, 990–994).
- Espressif Systems (2026). *Partition Tables — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Partition_Tables.html` (**F10**).
- Espressif Systems (2026). *Over The Air Updates (OTA) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_OTA_Rollback.html` (**F11**).
- Espressif Systems (2026). *Bootloader — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Bootloader.html` (**F12**).
- Espressif Systems (2026). *Secure Boot v2 — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Secure_Boot_v2.html` (**F13**).
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- Espressif Systems (2026). *Watchdogs — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Watchdogs.html` (**F20**).

---

## 6.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Construir** una matriz determinista y ortogonal de seis familias de inyección de fallos pre-liberación (`FI-01` a `FI-06`) que ejercite cortes de energía a mitad de borrado Flash y conmutación de `otadata`, corrupción de bytes en tránsito, firmas criptográficas RSA-PSS inválidas, intentos de degradación de versión (*downgrade*), fallos eléctricos del bus I2C en `ESP_OTA_IMG_PENDING_VERIFY` y bloqueos de software supervisados por `TWDT`, `IWDT` y `RWDT`. Se verifica en la sección 6.2.1 y las preguntas A1 y A2.
2. **Modelar analíticamente** la duración física de la ventana de escritura NOR Flash y el tiempo total de recuperación autónoma sin intervención humana ($T_{\text{rec}}$) tanto para rechazos explícitos de autodiagnóstico como para reinicios por *watchdog* con volcado a `coredump`. Se verifica con los problemas B1 y B2 y el caso de estudio 6.5.
3. **Dimensionar** barridos deterministas de fase temporal para interceptar borrados de sectores de $4\ \text{KiB}$ en `otadata` y calcular el número mínimo de ensayos sin fallos necesario para certificar estadísticamente una cota superior de probabilidad de bloqueo antes de autorizar el despliegue masivo. Se verifica con los problemas B3, B4 y B5.
4. **Instrumentar** ganchos de inyección controlada en C (compilados exclusivamente en binarios de banco QA bajo exclusión estricta de producción) utilizando registros de retención RTC (`RTC_CNTL_RTC_STORE6_REG`) y las APIs de `esp_task_wdt.h`, verificando el código exacto de causa de reinicio (`0x03`, `0x07`, `0x08`, `0x0F`, `0x10`, `0x12`) tras la recuperación. Se verifica en la sección 6.3.2 y las preguntas A3 y A4.
5. **Automatizar** en Python 3 la generación reproducible de binarios mutados (cabecera, carga útil, CRC32 de bloque de firma y firma RSA-PSS) y la evaluación cuantitativa *pass/fail* de los registros de consola y estados de `otatool.py`. Se verifica en la sección 6.3.3, la pregunta A5 y el caso de estudio 6.5.

### Alcance técnico

- **Incluye:** la regla normativa de equivalencia binaria del cargador de arranque en validación OTA, la matriz formal `FI-01`–`FI-06`, las ecuaciones temporales de programación/borrado Flash y de retorno autónomo a la partición estable, el muestreo determinista de fase en cortes eléctricos, el dimensionamiento estadístico binomial de corridas cero-fallos, el diseño eléctrico y lógico del arnés de inyección para un nodo testigo (*golden node*) y el código completo en C y Python para ejecutar la campaña de calificación.
- **No incluye:** el diseño mecánico de camas de agujas (*pogo-pin fixtures*) ni la verificación metrológica de sensores y reguladores al final de la línea de manufactura, que se desarrollan de manera integral en las Secciones 15.2 y 15.3.

---

## 6.2 Fundamento físico, matemático y normativo

### 6.2.1 Paridad del cargador de arranque y matriz ortogonal de fallos inducidos

Un defecto metodológico recurrente en equipos de desarrollo embebido consiste en compilar la nueva versión de aplicación con una versión reciente de ESP-IDF, grabar el dispositivo de laboratorio completo mediante `idf.py flash` (reemplazando simultáneamente *bootloader*, tabla de particiones y aplicación) y dar por validada la actualización OTA cuando funciona en ese banco. **F12** (*Bootloader Compatibility*) prohíbe expresamente esta práctica mediante una directriz taxativa: dado que el proceso OTA seguro en campo actualiza la aplicación pero **no actualiza el cargador de arranque de segunda etapa**, toda prueba de calificación OTA para un producto ya desplegado debe ejecutarse sobre un nodo que conserve **exactamente el mismo binario de *bootloader* grabado originalmente en las unidades de producción** [F12, Nota en *Bootloader Compatibility*]. Asimismo, un *bootloader* antiguo soporta arrancar aplicaciones compiladas con versiones más nuevas de ESP-IDF, pero no garantiza compatibilidad hacia atrás si la aplicación se degradase a una versión de ESP-IDF más antigua que el propio *bootloader*.

Cumplida la paridad binaria del *bootloader* (y desconectado cualquier depurador JTAG/OpenOCD para no inhabilitar `IWDT`/`TWDT`; **F20**, Sección *JTAG & Watchdogs*), ninguna imagen candidata puede liberarse hacia la flota sin superar al $100\ \%$ la **Matriz Determinista de Seis Familias de Inyección de Fallos (`FI-01` a `FI-06`)** estructurada en la Tabla 6.1.

**Tabla 6.1 — Matriz normativa de pruebas de fallo inducido pre-liberación OTA (según F08, F11, F12, F13, F19 y F20).**

| Código | Familia y subvector de fallo inducido | Punto exacto de inyección | Mecanismo defensor ejercitado | Resultado observable obligatorio (*Pass Criterion*) |
|---|---|---|---|---|
| `FI-01a` | Corte abrupto de alimentación a mitad de descarga/escritura Flash | Tras escribir el $30$–$70\ \%$ de `ota_x` pasiva (durante borrado de sector) | Modo seguro OTA: `otadata` aún apunta a la ranura activa `VALID` (F11) | Al restaurar $3{,}3\ \text{V}$, arranca de inmediato la app previa (`0x01`/`0x0F`) sin corromper `nvs` ni `otadata`. |
| `FI-01b` | Barrido de cortes de alimentación sobre la conmutación de `otadata` | Barrido temporal $\Delta \tau$ durante `esp_ota_set_boot_partition()` y primer arranque | Doble sector redundante `0x2000` con desempate por `ota_seq` y estado `PENDING_VERIFY` (F11) | Cero bloqueos: en cada fase del barrido el nodo arranca o la nueva app verificada o revierte limpio a la previa. |
| `FI-02a` | Corrupción del primer byte mágico de cabecera de imagen | Primer paquete entregado a `esp_ota_write()` | Validación síncrona de cabecera en `esp_ota_write()` (F11) | Rechazo inmediato con `ESP_ERR_OTA_VALIDATE_FAILED`; la sesión se aborta sin conmutar `otadata`. |
| `FI-02b` | Inversión de un único bit (*bit-flip*) en cuerpo o relleno seguro | Byte intermedio entre el desplazamiento `0x200` y $L_{\text{padded}} - 1$ | Resumen SHA-256 de imagen en `esp_ota_end()` y `esp_image_verify()` (F11, F13) | `esp_ota_end()` devuelve `ESP_ERR_OTA_VALIDATE_FAILED`; la ranura activa sigue intacta. |
| `FI-03a` | Bloque de firma estructuralmente corrupto (magic $\ne \text{0xE7}$ o CRC32 alterado) | Bytes `0` o `1196`–`1199` del sector de firma de $4\ \text{KiB}$ | Verificación estructural del bloque de firma (F13, *Verifying a Signature Block*) | Rechazo en `esp_ota_end()` (`ESP_ERR_OTA_VALIDATE_FAILED`) **sin** activar revocación agresiva de claves. |
| `FI-03b` | Imagen firmada con clave RSA-3072 intrusa o previamente revocada | Sector de firma completo firmado con par RSA externo o clave con `KEY_REVOKEx=1` | Cotejo del SHA-256 de los $776\ \text{B}$ `[36:812]` frente a `BLOCK_KEYn` no revocados (F13) | Rechazo determinista en `esp_ota_end()` y en el *bootloader*; sin alteración de la app estable. |
| `FI-03c` | Firma RSA-PSS alterada con clave pública y SHA-256 válidos | Inversión de un bit dentro de `[812:1196]` recalculando el CRC32 del bloque | Verificación matemática RSA-PSS (RFC 8017, sección 8.1.2) sobre acelerador RSA (F08, F13) | Falla el paso 3 de *Verifying an Image* (`ESP_ERR_OTA_VALIDATE_FAILED`); la app activa continúa operando. |
| `FI-04` | Imagen auténtica con versión de seguridad inferior (*downgrade*) | Imagen válida firmada con clave activa pero con `secure_version` $< v_{\text{efuse}}$ | Filtro temprano `esp_efuse_check_secure_version()` + *bootloader* `ANTI_ROLLBACK` (F11) | Abortada en el primer fragmento HTTP (`ESP_ERR_OTA_SMALL_SEC_VER`) con cero sectores Flash borrados. |
| `FI-05a` / `FI-05b` | Fallo de periférico I2C en ventana `PENDING_VERIFY` (`NACK` / bus retenido a `GND`) | Desconexión de sensor (`05a`) o MOSFET forzando `SDA=0` (`05b`) durante el primer arranque | `i2c_master_probe()` (`ESP_ERR_NOT_FOUND` / `ESP_ERR_TIMEOUT`) + rechazo explícito (F11, F19) | Llama a `esp_ota_mark_app_invalid_rollback_and_reboot()`, graba `INVALID` (`0x03`) y restaura la app previa en $T_{\text{rec,diag}}$. |
| `FI-06a` / `FI-06b` / `FI-06c` | Bloqueo duro en `PENDING_VERIFY`: bucle de tarea (`06a`), ISR bloqueada (`06b`) o pre-`main` (`06c`) | Gancho de prueba activado vía registro RTC en el primer arranque tras OTA | `TWDT` (`0x07`), `IWDT` (`0x08`) y `RWDT` (`0x10`) + transición a `ABORTED` en *bootloader* (F08, F12, F20) | Pánico y reinicio automático; el *bootloader* marca `ESP_OTA_IMG_ABORTED` y recupera la app previa en $T_{\text{rec,wdt}}$. |

Obsérvese la sutil distinción criptográfica entre `FI-03a` y `FI-03c` revelada por **F13** (*Aggressive Approach*): si un diseño tuviese habilitado `EFUSE_SECURE_BOOT_AGGRESSIVE_REVOKE`, un bloque con byte mágico o CRC32 inválido (`FI-03a`) o un resumen de imagen discrepante (`FI-02b`) **no** revoca la clave pública, mientras que un fallo exclusivo en el paso 3 de verificación RSA-PSS (`FI-03c`) utilizando la clave pública legítima **revocaría irreversiblemente esa clave en el silicio** si llegase a evaluarse en ROM. Ejecutar `FI-03c` en el banco QA verifica simultáneamente que `esp_ota_end()` bloquea el binario corrupto en capa de aplicación y que `SECURE_BOOT_AGGRESSIVE_REVOKE` permanece desactivado conforme a la política conservadora del Capítulo 5.

### 6.2.2 Modelos temporales de ventana de escritura Flash y tiempo de recuperación ($T_{\text{rec}}$)

Para sincronizar la apertura del interruptor de alimentación en la prueba `FI-01a` sin depender del azar de la red, necesitamos conocer la duración física acumulada de borrado y programación en la memoria Flash NOR SPI del ESP32-S3. Conforme a la Tabla 5-11 de **F07** (pp. 68–69), el borrado incremental por sectores de $4096\ \text{B}$ consume $T_{SE}$ ($70\ \text{ms}$ típicos, $500\ \text{ms}$ máximos) y la programación por páginas de $256\ \text{B}$ consume $T_{PP}$ ($0{,}8\ \text{ms}$ típicos, $5\ \text{ms}$ máximos) [F07, p. 68; F08, Reg. 5.16 `EFUSE_FLASH_PAGE_SIZE`, p. 435]. El tiempo neto de ocupación del bus SPI Flash $T_{\text{flash}}(L_{\text{signed}})$ para grabar una imagen firmada de $L_{\text{signed}}$ bytes es:

$$
T_{\text{flash}}(L_{\text{signed}}) = \left\lceil \frac{L_{\text{signed}}}{4096} \right\rceil T_{SE} + \left\lceil \frac{L_{\text{signed}}}{256} \right\rceil T_{PP}
\tag{6.1}
$$

donde:

- $T_{\text{flash}}(L_{\text{signed}})$ es el tiempo físico acumulado invertido en borrar sectores y programar páginas de la ranura pasiva, en s;
- $L_{\text{signed}}$ es el tamaño total de la imagen firmada (Ec. 5.5), en B;
- $T_{SE}$ es el tiempo de borrado de un sector de $4\ \text{KiB}$ ($0{,}070\ \text{s}$ típico, $0{,}500\ \text{s}$ máximo), en s;
- $T_{PP}$ es el tiempo de programación de una página de $256\ \text{B}$ ($0{,}0008\ \text{s}$ típico, $0{,}0050\ \text{s}$ máximo), en s.

Notablemente, para la imagen de $1476\ \text{KiB}$ ($369$ sectores, $5904$ páginas) estudiada en el Capítulo 5, el borrado representa $369 \times 0{,}070\ \text{s} = 25{,}830\ \text{s}$ frente a solo $5904 \times 0{,}0008\ \text{s} = 4{,}723\ \text{s}$ de programación ($84{,}5\ \%$ del tiempo Flash transcurre con sectores en borrado activo), facilitando interceptar un borrado en curso al cortar la alimentación hacia el punto medio de la transferencia.

Por su parte, la métrica clave de resiliencia operativa medida por el banco pre-liberación es el **tiempo total de recuperación autónoma ($T_{\text{rec}}$)**, definido desde el instante en que el nodo ejecuta `esp_restart()` hacia la imagen defectuosa hasta que la aplicación estable previa vuelve a encontrarse plenamente operativa en `ESP_OTA_IMG_VALID` sin intervención humana. Sus ecuaciones constitutivas difieren según cuál de las dos barreras de defensa capture el fallo:

1. **Recuperación por autodiagnóstico explícito (`FI-05`, invocación de `esp_ota_mark_app_invalid_rollback_and_reboot()`, reinicio por software `0x03`):**

$$
T_{\text{rec,diag}} = t_{\text{boot,1}} + t_{\text{diag,fallo}} + t_{\text{otadata}} + t_{\text{boot,2}} + t_{\text{ready,prev}}
\tag{6.2}
$$

2. **Recuperación por expiración de *watchdog* (`FI-06`, disparo de `TWDT` `0x07`, `IWDT` `0x08` o `RWDT` `0x10` con transición a `ABORTED` en el *bootloader*):**

$$
T_{\text{rec,wdt}} = t_{\text{boot,1}} + T_{\text{WDT}} + t_{\text{coredump}} + t_{\text{otadata}} + t_{\text{boot,2}} + t_{\text{ready,prev}}
\tag{6.3}
$$

donde:

- $t_{\text{boot,1}}$ y $t_{\text{boot,2}}$ son los tiempos de arranque del primer intento (que incluye el borrado/escritura en `otadata` de `NEW` $\to$ `PENDING_VERIFY`, las dos verificaciones RSA-3072 y la carga en RAM) y del segundo arranque de retorno a la partición estable previa, respectivamente, en s;
- $t_{\text{diag,fallo}}$ es el tiempo transcurrido dentro de `app_main()` hasta que el primer chequeo fallido aborta la autoprueba (p. ej., los $50\ \text{ms}$ de *timeout* de `i2c_master_probe()`), en s;
- $T_{\text{WDT}}$ es el periodo configurado del temporizador *watchdog* que rescata al sistema (`CONFIG_ESP_TASK_WDT_TIMEOUT_S` en `FI-06a`, `CONFIG_ESP_INT_WDT_TIMEOUT_MS` en `FI-06b` o `CONFIG_BOOTLOADER_WDT_TIME_MS` en `FI-06c`), en s;
- $t_{\text{coredump}}$ es el tiempo empleado por el manejador de pánico en borrar y escribir la partición `coredump` antes de reiniciar ($0\ \text{s}$ si está desactivado o en `RWDT` hardware directo; o bien $T_{\text{flash}}(L_{\text{cd}})$ según la Ec. 6.1 si vuelca a Flash), en s;
- $t_{\text{otadata}} = T_{SE} + T_{PP}$ es el tiempo de actualización de un sector de `otadata` para grabar `INVALID` (en la Ec. 6.2) o `ABORTED` (en la Ec. 6.3, dentro del *bootloader*), acotado entre $70{,}8\ \text{ms}$ típicos y $505{,}0\ \text{ms}$ máximos, en s;
- $t_{\text{ready,prev}}$ es el tiempo de inicialización de periféricos de la aplicación estable recuperada hasta emitir su primer latido operativo, en s.

La comparación entre (6.2) y (6.3) demuestra cuantitativamente el valor de las autopruebas explícitas del Capítulo 4: mientras un fallo capturado en `FI-05` se recupera típicamente en **menos de $1\ \text{s}$**, un bloqueo silencioso delegado al `TWDT` más escritura de `coredump` (`FI-06a`) requiere entre **$12\ \text{s}$ y $21\ \text{s}$**, lapso que debe configurarse como umbral máximo admisible (*watchdog* de observación del banco externo) para no declarar falsos fallos durante la prueba automatizada.

### 6.2.3 Barrido determinista de fase eléctrica y criterio estadístico de liberación cero-fallos

El subvector más delicado de toda la campaña es `FI-01b`: cortar la alimentación justo mientras `esp_ota_set_boot_partition()` o el cargador de arranque borran y programan uno de los dos sectores de `otadata` (`0x2000` bytes). Como el borrado típico de un sector dura apenas $T_{SE,\text{típ}} = 70\ \text{ms}$, disparar un único corte manual al azar tras cerrar el *socket* de descarga puede caer sistemáticamente antes o después de la operación crítica en Flash.

Para garantizar matemáticamente que al menos múltiples ensayos intercepten la mitad física del borrado y de la programación de página sobre una ventana total de transición $W_{\text{trans}}$ (medida desde el envío del último paquete OTA o desde el flanco de subida de `CHIP_PU`), el banco ejecuta un **barrido determinista de fase** cortando la alimentación en los instantes $\tau_j = \tau_0 + j \cdot \Delta \tau$ ($j = 0, 1, \dots, N_{\text{fases}} - 1$) con paso temporal $\Delta \tau \le T_{SE,\text{típ}} / 4$:

$$
N_{\text{fases}} = \left\lceil \frac{W_{\text{trans}}}{\Delta \tau} \right\rceil + 1, \qquad \Delta \tau \le \frac{T_{SE,\text{típ}}}{4} = 17{,}5\ \text{ms}
\tag{6.4}
$$

donde:

- $N_{\text{fases}}$ es el número de ciclos de inyección de corte eléctrico espaciados uniformemente a ejecutar sobre la ventana crítica, adimensional;
- $W_{\text{trans}}$ es la anchura temporal de la ventana de conmutación de estado en `otadata`, en ms;
- $\Delta \tau$ es la resolución del paso de barrido del relé electrónico de alimentación, en ms.

Finalmente, para los escenarios sujetos a variabilidad asíncrona de red, relojes y bus SPI, ¿cuántas ejecuciones consecutivas con **cero fallos observados** ($k = 0$ fracasos en $n$ repeticiones independientes) deben exigirse en el banco automatizado para afirmar, con un nivel de confianza estadístico $1 - \alpha$ (donde $\alpha \in (0,\ 1)$, típicamente $\alpha = 0{,}05$ para $95\ \%$ o $\alpha = 0{,}01$ para $99\ \%$), que la probabilidad real residual de fallo no recuperable $p_{\text{fallo}}$ es inferior a una tolerancia máxima $p_{\text{tol}}$? Bajo la distribución binomial exacta, la probabilidad de observar cero fallos cuando la tasa verdadera es $p_{\text{tol}}$ vale $(1 - p_{\text{tol}})^n \le \alpha$, de donde se despeja el tamaño muestral mínimo de liberación $n_{\min}$ y la cota superior exacta $p_{\text{fallo,max}}(n, \alpha)$:

$$
n_{\min} = \left\lceil \frac{\ln(\alpha)}{\ln(1 - p_{\text{tol}})} \right\rceil, \qquad p_{\text{fallo,max}}(n, \alpha) = 1 - \alpha^{1/n}
\tag{6.5}
$$

donde:

- $n_{\min}$ es el número mínimo de ciclos completos de fallo inducido que deben superarse con $0$ errores antes de autorizar el despliegue OTA, adimensional;
- $1 - \alpha$ es el nivel de confianza estadística exigido por el protocolo de calidad, adimensional;
- $p_{\text{tol}}$ es la cota superior máxima tolerable para la probabilidad de fallo por ciclo, adimensional;
- $p_{\text{fallo,max}}(n, \alpha)$ es la probabilidad residual máxima compatible con haber observado $0$ fallos en $n$ ensayos al nivel $1 - \alpha$, adimensional.

Por ejemplo, exigir $95\ \%$ de confianza ($\alpha = 0{,}05$) con $p_{\text{tol}} = 0{,}03$ ($3\ \%$) requiere superar sin un solo tropiezo **$n_{\min} = 99$ ciclos** de estrés inducido.

---

## 6.3 Implementación práctica paso a paso

### 6.3.1 Arquitectura física del banco pre-liberación y manejo de herramientas con seguridad activa

El puesto de calificación pre-liberación conecta un computador anfitrión Linux con un **nodo testigo de producción (*golden DUT*)** —aprovisionado con el *bootloader* exacto de campo, *Secure Boot v2*, cifrado `XTS-AES` y `EFUSE_SECURE_VERSION` vigentes— a través de cuatro canales deterministas:

1. **Interruptor de potencia de alta velocidad en el riel de $3{,}30\ \text{V}$ (`FI-01`):** un interruptor de carga MOSFET de baja resistencia con descarga activa a masa (para que `VDD3P3_RTC` y `CHIP_PU` caigan por debajo de $V_{IL\_nRST}$ en menos de $1\ \text{ms}$ cumpliendo $t_{\text{RST}} \ge 50\ \mu\text{s}$; Sección 1.2.3, Ecs. (1.5) y (1.6)), gobernado por un microcontrolador auxiliar o línea digital con resolución $\le 1\ \text{ms}$.
2. **Inyector en colector/drenador abierto sobre `SDA` y seccionador de esclavo I2C (`FI-05`):** un MOSFET canal N de baja capacitancia entre `SDA` y `GND` permite retener `SDA` en nivel bajo bajo demanda para forzar `ESP_ERR_TIMEOUT` (`FI-05b`), mientras un segundo interruptor corta la alimentación $V_{DD}$ del sensor bajo prueba (dejando las resistencias de *pull-up* conectadas al riel principal) para provocar `NACK` limpio y `ESP_ERR_NOT_FOUND` (`FI-05a`) [F19].
3. **Consola serie dedicada en `UART0` (`115200 bps`):** tal como recomienda **F01** (Sección 1.5, p. 36), el banco captura la telemetría temprana de ROM, *bootloader* y pánico a través de `UART0` físico en lugar de depender exclusivamente del puerto USB nativo, dado que el USB se reenumera en cada reinicio y pierde los primeros milisegundos de salida ROM.
4. **Inspección y restauración de particiones con seguridad activa (`otatool.py` y `parttool.py`):** conforme advierte **F10** (Sección *Command-line Interface*, Nota sobre *Active security features detected*), cuando el DUT tiene habilitado *Secure Boot* o *Flash Encryption*, `esptool` bloquea por seguridad los comandos de borrado en `parttool.py` salvo que se pase explícitamente `--esptool-erase-args=force` (y solo es aplicable en modos compatibles con cifrado o sobre dispositivos de banco con clave conocida) [F10; F11, Sección *OTA Tool `otatool.py`*]:
   ```bash
   # Lectura no destructiva del estado de otadata tras una prueba de rollback (F11)
   otatool.py --port /dev/ttyUSB0 read_otadata

   # Consulta del tamaño y offset de la partición de arranque por defecto (F10)
   parttool.py --port /dev/ttyUSB0 get_partition_info --partition-boot-default --info offset size
   ```

### 6.3.2 Ganchos de inyección de fallos en C (ESP-IDF) aislados para compilación de banco QA

Para probar de manera determinista los vectores `FI-06a` (bloqueo de tarea vigilada por `TWDT`) y `FI-06b` (bloqueo de interrupciones vigilado por `IWDT`) exactamente durante la ventana `ESP_OTA_IMG_PENDING_VERIFY` sin alterar el código fuente funcional ni desgastar `nvs`, instrumentamos un módulo aislado bajo compilación condicional estricta. El código emplea el registro de retención de propósito general `RTC_CNTL_RTC_STORE6_REG` (`0x6000_80C8`; **F08**, Sección 10.7, p. 585), que conserva su valor a través de un reinicio por software (`esp_restart()`, *Core Reset* `0x03`) pero puede limpiarse antes de inducir el fallo para que solo dispare una vez.

**Suposiciones explícitas y modos de fallo del fragmento de firmware:**
- **Salvaguarda de producción obligatoria:** el archivo exige simultáneamente `CONFIG_IOT_OTA_FAULT_INJECTION_BUILD` y la ausencia de `NDEBUG_PROD_RELEASE`; un paso del sistema CI verifica con `nm`/`objdump` que el binario final de cliente jamás contenga los símbolos `s3_qa_*`.
- Emplea las APIs oficiales de `esp_task_wdt.h` documentadas en **F20** (`esp_task_wdt_add()`, `esp_task_wdt_add_user()`, `esp_task_wdt_status()`) y lee `RTC_CNTL_RTC_RESET_STATE_REG` (`0x6000_8038`; **F08**, Tabla 7.1-1, p. 528) junto con `esp_ota_get_last_invalid_partition()` (**F11**) para emitir una línea estructurada `[QA_REPORT]` fácilmente analizable por el orquestador en Python.

```c
/* Ganchos deterministas de inyección de fallos OTA para banco QA (Capítulo 6).
 * Fuentes: ESP32-S3 TRM v1.8 Caps. 7, 10 y 13 (F08), OTA (F11) y Watchdogs (F20).
 */
#include <stdint.h>
#include <stdbool.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_ota_ops.h"
#include "esp_task_wdt.h"

#if defined(CONFIG_IOT_OTA_FAULT_INJECTION_BUILD) && defined(NDEBUG_PROD_RELEASE)
#error "PROHIBIDO: Los ganchos de inyeccion de fallos no pueden compilarse en binarios de produccion."
#endif

/* Registros RTC verificados en F08 (Tabla 4.3-3 p. 408; Cap. 10 p. 585; Tabla 7.1-1 p. 528) */
#define S3_RTC_CNTL_BASE                   0x60008000UL
#define S3_RTC_RESET_STATE_REG             (*(volatile const uint32_t *)(S3_RTC_CNTL_BASE + 0x0038UL))
#define S3_RTC_STORE6_REG                  (*(volatile uint32_t *)(S3_RTC_CNTL_BASE + 0x00C8UL))

/* Palabra mágica + comando efímero en RTC_STORE6 para sobrevivir a esp_restart() */
#define QA_FI_MAGIC_MASK                   0xFFFFFF00UL
#define QA_FI_MAGIC_VAL                    0x51414600UL  /* "QAF\0" */
#define QA_FI_NONE                         0x00U
#define QA_FI_TRIGGER_TWDT_SPIN            0x01U         /* FI-06a -> espera reset 0x07 (MWDT0) */
#define QA_FI_TRIGGER_IWDT_CRITSEC         0x02U         /* FI-06b -> espera reset 0x08 (MWDT1) */

static const char *TAG = "QA_FAULT_INJ";

#if defined(CONFIG_IOT_OTA_FAULT_INJECTION_BUILD)
void s3_qa_arm_next_boot_fault(uint8_t fault_code)
{
    S3_RTC_STORE6_REG = QA_FI_MAGIC_VAL | (uint32_t)fault_code;
    ESP_LOGW(TAG, "Fallo armado en RTC_STORE6 para proximo arranque: codigo=0x%02X", fault_code);
}

void s3_qa_execute_armed_fault_if_pending_verify(void)
{
    const esp_partition_t *running = esp_ota_get_running_partition();
    esp_ota_img_states_t state = ESP_OTA_IMG_UNDEFINED;
    if ((running == NULL) || (esp_ota_get_state_partition(running, &state) != ESP_OK)) {
        return;
    }
    if (state != ESP_OTA_IMG_PENDING_VERIFY) {
        return;
    }

    const uint32_t reg_val = S3_RTC_STORE6_REG;
    if ((reg_val & QA_FI_MAGIC_MASK) != QA_FI_MAGIC_VAL) {
        return;
    }
    const uint8_t cmd = (uint8_t)(reg_val & 0xFFU);
    /* Limpia el registro ANTES de inducir el fallo para permitir recuperacion limpia */
    S3_RTC_STORE6_REG = 0UL;

    if (cmd == QA_FI_TRIGGER_TWDT_SPIN) {
        ESP_LOGE(TAG, "[QA_INJECT] FI-06a: suscribiendo tarea actual a TWDT y bloqueando sin ceder CPU");
        if (esp_task_wdt_status(NULL) == ESP_ERR_NOT_FOUND) {
            (void)esp_task_wdt_add(NULL);
        }
        esp_task_wdt_user_handle_t uh = NULL;
        (void)esp_task_wdt_add_user("qa_ota_health_gate", &uh);
        /* Lazo infinito deliberado sin llamar a esp_task_wdt_reset() ni ceder a IDLE */
        for (;;) {
            __asm__ __volatile__("nop");
        }
    } else if (cmd == QA_FI_TRIGGER_IWDT_CRITSEC) {
        ESP_LOGE(TAG, "[QA_INJECT] FI-06b: deshabilitando interrupciones para forzar disparo de IWDT");
        portDISABLE_INTERRUPTS();
        for (;;) {
            __asm__ __volatile__("nop");
        }
    }
}
#endif /* CONFIG_IOT_OTA_FAULT_INJECTION_BUILD */

/* Reporte estructurado en cada arranque para evaluación automática del arnés Python */
void s3_emit_boot_telemetry_banner(void)
{
    const uint8_t rst_pro = (uint8_t)(S3_RTC_RESET_STATE_REG & 0x3FU);
    const esp_partition_t *running = esp_ota_get_running_partition();
    const esp_partition_t *last_inv = esp_ota_get_last_invalid_partition();

    esp_ota_img_states_t run_st = ESP_OTA_IMG_UNDEFINED;
    if (running != NULL) {
        (void)esp_ota_get_state_partition(running, &run_st);
    }

    ESP_LOGI(TAG, "[QA_REPORT] rst=0x%02X run=%s state=%d last_invalid=%s",
             rst_pro,
             (running != NULL) ? running->label : "NONE",
             (int)run_st,
             (last_inv != NULL) ? last_inv->label : "NONE");
}
```

### 6.3.3 Generador determinista de mutantes binarios y evaluador del protocolo en Python

El siguiente módulo en Python 3 (biblioteca estándar pura, ejecutable con `python3 -I -W error`) construye de forma reproducible los artefactos corruptos para `FI-02a`, `FI-02b`, `FI-03a` y `FI-03c` sobre cualquier imagen firmada bajo el formato de **F13** (manteniendo válido el CRC32 del bloque de firma en `FI-03c` para garantizar que el fallo ocurra exactamente en el verificador matemático RSA-PSS y no antes), calcula los parámetros temporales y estadísticos de las ecuaciones (6.1) a (6.5) y evalúa las trazas `[QA_REPORT]` emitidas por el DUT.

```python
"""Generador de mutantes binarios OTA y evaluador cuantitativo pre-liberación (Capítulo 6)."""
import math
import re
import struct
import zlib

SIG_SECTOR_BYTES = 4096
SIG_BLOCK_BYTES = 1216
REPORT_RE = re.compile(
    r"\[QA_REPORT\]\s+rst=0x([0-9A-Fa-f]{2})\s+run=(\S+)\s+state=(-?\d+)\s+last_invalid=(\S+)"
)


def generar_mutantes_ota(signed_image_bytes):
    """Genera los cuatro mutantes deterministas FI-02a, FI-02b, FI-03a y FI-03c (F11, F13)."""
    total = len(signed_image_bytes)
    if total < 65_536 + SIG_SECTOR_BYTES or (total - SIG_SECTOR_BYTES) % 65_536 != 0:
        raise ValueError("La imagen de entrada no tiene geometría firmada alineada a 64 KiB + 4 KiB.")

    sig_off = total - SIG_SECTOR_BYTES
    mutantes = {}

    # FI-02a: corrupción del primer byte mágico de la imagen de aplicación
    m_02a = bytearray(signed_image_bytes)
    m_02a[0] ^= 0xFF
    mutantes["FI-02a_bad_app_magic"] = bytes(m_02a)

    # FI-02b: inversión de 1 bit a mitad del cuerpo de la imagen (rompe SHA-256 en esp_ota_end)
    m_02b = bytearray(signed_image_bytes)
    m_02b[sig_off // 2] ^= 0x01
    mutantes["FI-02b_payload_bitflip"] = bytes(m_02b)

    # FI-03a: corrupción del CRC32 del bloque de firma (offset +1196 del sector de firma)
    m_03a = bytearray(signed_image_bytes)
    m_03a[sig_off + 1196] ^= 0x80
    mutantes["FI-03a_bad_sig_crc32"] = bytes(m_03a)

    # FI-03c: inversión de 1 bit en la firma RSA-PSS (+812) CON recálculo válido del CRC32 (+1196)
    m_03c = bytearray(signed_image_bytes)
    m_03c[sig_off + 812] ^= 0x01
    nuevo_crc = zlib.crc32(bytes(m_03c[sig_off : sig_off + 1196])) & 0xFFFFFFFF
    struct.pack_into("<I", m_03c, sig_off + 1196, nuevo_crc)
    mutantes["FI-03c_bad_rsapss_valid_crc"] = bytes(m_03c)

    return mutantes


def planificar_barrido_otadata(ventana_ms, t_se_typ_ms=70.0, factor_submuestreo=4.0):
    """Ec. 6.4: devuelve lista determinista de retardos de corte eléctrico en ms."""
    dtau_max = t_se_typ_ms / factor_submuestreo
    dtau = math.floor(dtau_max)
    n_fases = math.ceil(ventana_ms / dtau) + 1
    return [j * dtau for j in range(n_fases)], dtau


def cota_binomial_cero_fallos(n_ensayos, confianza=0.95):
    """Ec. 6.5: devuelve p_fallo_max tras observar 0 fallos en n_ensayos."""
    alpha = 1.0 - confianza
    return 1.0 - (alpha ** (1.0 / n_ensayos))


def evaluar_recuperacion_dut(linea_log, t_medido_s, slot_estable_esperado,
                             codigos_rst_validos, t_rec_max_s, exige_last_invalid=True):
    """Verifica el banner [QA_REPORT] y el tiempo de recuperación autónoma T_rec."""
    m = REPORT_RE.search(linea_log)
    if not m:
        return False, "No se encontró banner [QA_REPORT] en la salida serie."
    rst = int(m.group(1), 16)
    run_slot = m.group(2)
    last_inv = m.group(4)

    if rst not in codigos_rst_validos:
        return False, f"Código de reinicio 0x{rst:02X} fuera de {sorted(codigos_rst_validos)}."
    if run_slot != slot_estable_esperado:
        return False, f"Partición en ejecución '{run_slot}' != esperada '{slot_estable_esperado}'."
    if exige_last_invalid and last_inv in ("NONE", slot_estable_esperado):
        return False, f"last_invalid='{last_inv}' no registró la ranura defectuosa."
    if t_medido_s > t_rec_max_s:
        return False, f"T_rec={t_medido_s:.3f} s excede el límite {t_rec_max_s:.3f} s."
    return True, f"PASS (rst=0x{rst:02X}, run={run_slot}, last_inv={last_inv}, T_rec={t_medido_s:.3f} s)"
```

### 6.3.4 Erratas y discrepancias detectadas en las fuentes primarias

1. **Referencias erróneas a `parttool.py` dentro de la documentación oficial de `otatool.py` (F11, Sección *OTA Tool `otatool.py`*):**
   - En el ejemplo oficial de la API Python de `otatool.py` en **F11** se lee el comentario `# Create a parttool.py target device connected on serial port /dev/ttyUSB1` justo encima de `target = OtatoolTarget("/dev/ttyUSB1")`.
   - Más abajo, en la sección *Command-line Interface* de `otatool.py`, la descripción de `command-args` repite: «these are arguments that are needed for executing the main command (`parttool.py`), mostly pertaining to the target device». Ambas menciones son erratas de edición por copia desde **F10**; el módulo, clase y ejecutable correctos para manipular `otadata` y conmutar ranuras OTA son `otatool`, `OtatoolTarget` y `otatool.py`.

2. **Repetición ambigua del bit `RTC_CNTL_SWD_FEED` en el flujo del *Super Watchdog* del TRM (F08, Sección 13.3.2.2, p. 678):**
   - Al describir cómo alimentar el *Super Watchdog* (`SWD`, cuyo periodo es ligeramente inferior a $1\ \text{s}$ con interrupción de preaviso $\sim 100\ \text{ms}$ antes del vencimiento y llave de escritura `0x8F1D312A` en `RTC_CNTL_SWD_WKEY`), el tercer punto de la p. 678 indica que la CPU principal puede alimentarlo directamente «by setting `RTC_CNTL_SWD_FEED`», o bien enviar una interrupción al coprocesador `ULP-RISC-V` para pedirle que lo alimente también «by setting `RTC_CNTL_SWD_FEED`», asignando el mismo identificador de campo a dos mecanismos distintos. En aplicaciones ESP-IDF ordinarias el `SWD` opera con autoalimentación o gestión interna del núcleo de sistema, verificándose su eventual disparo mediante el código `0x12` en `RTC_CNTL_RESET_CAUSE_PROCPU[5:0]` [F08, Tabla 7.1-1, p. 528, y p. 678].

---

## 6.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 6.2 — Matriz de decisiones del protocolo de validación OTA, errores metodológicos de prueba y mitigaciones.**

| Subsistema de validación | Práctica de prueba defectuosa | Consecuencia real en producción | Estándar industrial obligatorio |
|---|---|---|---|
| Entorno del *bootloader* en el DUT | Regrabar el *bootloader* recién compilado (`idf.py flash`) al ensayar la imagen OTA candidata | En campo el *bootloader* antiguo no cambia; incompatibilidades de cabeceras, reloj Flash o tamaño pasan inadvertidas y bloquean la flota (F12) | Aprovisionar el DUT con el binario exacto congelado del *bootloader* de producción y probar exclusivamente mediante transferencia OTA de la `app` (F12) |
| Aislamiento de ganchos de inyección (`FI-06`) | Incluir comandos remotos MQTT o HTTP en el binario comercial para disparar bucles de *watchdog* o borrar `otadata` en pruebas | Crea una vulnerabilidad catastrófica de denegación de servicio (DoS) explotable en campo si alguien invoca el comando | Compilar los ganchos bajo `#ifdef CONFIG_IOT_OTA_FAULT_INJECTION_BUILD` en una imagen gemela exclusiva de banco QA y auditar ausencia de símbolos en el binario final |
| Mutación de bloque de firma (`FI-03c`) | Alterar un byte de la firma RSA-PSS en `[812:1196]` sin recalcular el CRC32 del desplazamiento `1196` | El *bootloader* o `esp_ota_end()` descarta el bloque en el filtro rápido de CRC32 (`FI-03a`), dejando **sin probar** el verificador criptográfico RSA-PSS | Recalcular siempre el CRC32 de los primeros $1196\ \text{B}$ al ensayar `FI-03c` (Sección 6.3.3; F13) |
| Umbral de espera del banco en pruebas `FI-06` | Fijar un *timeout* rígido de $5\ \text{s}$ en el script del PC anfitrión para dar por fallida la recuperación tras un bloqueo de tarea | Si `TWDT` vale $10\ \text{s}$ y el pánico vuelca $64\ \text{KiB}$ a `coredump` ($1{,}32\ \text{s}$ típ., $9{,}28\ \text{s}$ máx.), el banco aborta prematuramente una recuperación legítima en curso | Calcular el techo de espera del arnés mediante la Ec. (6.3) usando los valores máximos de hoja técnica ($T_{SE,\max} = 500\ \text{ms}$, $T_{PP,\max} = 5\ \text{ms}$; F07) |
| Cobertura de cortes eléctricos (`FI-01b`) | Desconectar manualmente un cable USB dos o tres veces durante la prueba y declararla «superada» | Probabilidad mínima de coincidir con los $70\ \text{ms}$ de borrado de `otadata`; además carece de significancia estadística ($p_{\text{fallo,max}} > 60\ \%$ al $95\ \%$ de confianza) | Ejecutar barrido automatizado con paso $\Delta \tau \le 17{,}5\ \text{ms}$ (Ec. 6.4) y alcanzar $n \ge n_{\min}$ ensayos sin fallos según la Ec. (6.5) |
| Sesión de depuración durante el test | Mantener OpenOCD enganchado por USB-JTAG para observar variables mientras corren las pruebas `FI-06a` y `FI-06b` | OpenOCD apaga los temporizadores hardware de `IWDT` y `TWDT` en el primer *breakpoint* (F20), invalidando toda la prueba de *watchdog* | Desconectar JTAG/OpenOCD, reiniciar por pulso físico en `CHIP_PU` (`0x01`) y observar exclusivamente por `UART0` más lectura posterior de `coredump` |

---

## 6.5 Caso de estudio cuantitativo: calificación pre-liberación de la versión `v3.4.0-sec` y detección de un interbloqueo latente

### Planteamiento del problema

Antes de autorizar el despliegue remoto de la imagen firmada `v3.4.0-sec` ($L_{\text{signed}} = 1\,511\,424\ \text{B} = 1476\ \text{KiB}$, calculada en el Capítulo 5) hacia la flota de $250$ estaciones agroindustriales, el equipo de aseguramiento de calidad somete un nodo testigo (`ota_0` estable en `v3.3.2` con `VALID`, `ota_1` destino pasivo, partición `coredump` de $64\ \text{KiB}$ habilitada, `TWDT` configurado a $T_{\text{TWDT}} = 10{,}0\ \text{s}$ con pánico activo e `IWDT` a $T_{\text{IWDT}} = 0{,}300\ \text{s}$) al protocolo completo del Capítulo 6.

Los tiempos base medidos con analizador lógico en el nodo testigo son: primer arranque $t_{\text{boot,1}} = 0{,}280\ \text{s}$, segundo arranque $t_{\text{boot,2}} = 0{,}280\ \text{s}$, inicialización de la aplicación previa hasta emitir `[QA_REPORT]` $t_{\text{ready,prev}} = 0{,}180\ \text{s}$, y tiempo hasta detectar `SDA` retenida a masa en `s3_evaluate_boot_and_confirm_ota()` $t_{\text{diag,fallo}} = 0{,}065\ \text{s}$ ($15\ \text{ms}$ en SRAM/NVS + $50\ \text{ms}$ en `i2c_master_probe()`). La ventana de transición final desde la recepción del último paquete HTTP hasta el cierre de `esp_ota_set_boot_partition()` y reinicio abarca $W_{\text{trans}} = 250\ \text{ms}$. La gerencia exige certificar con un **$95\ \%$ de confianza ($\alpha = 0{,}05$)** que la probabilidad residual de fallo no recuperado ante cortes eléctricos es inferior a $p_{\text{tol}} = 0{,}03$ ($3\ \%$).

Durante la ejecución inicial de la prueba `FI-05b` (MOSFET externo forzando `SDA = 0 V` en `ESP_OTA_IMG_PENDING_VERIFY`), el banco registra una anomalía reveladora: en lugar de recuperarse en torno a $0{,}9\ \text{s}$ con código `0x03` (*Software system reset*), el nodo tarda **$12{,}14\ \text{s}$** y reporta código `0x07` (`MWDT0 core reset`). Se pide: (1) calcular la ventana física de escritura Flash de la imagen (Ec. 6.1) y las cotas típicas y máximas de $T_{\text{rec,diag}}$ (Ec. 6.2) y $T_{\text{rec,wdt}}$ (Ec. 6.3); (2) explicar qué defecto real de firmware descubrió la discrepancia entre $0{,}88\ \text{s}$ (`0x03`) y $12{,}14\ \text{s}$ (`0x07`); y (3) dimensionar el barrido de fase de `FI-01b` (Ec. 6.4) y el número total de repeticiones para cumplir la meta estadística del $95\ \%$ (Ec. 6.5).

### Resolución paso a paso

#### Paso 1 — Ventana de escritura Flash y cotas teóricas de recuperación ($T_{\text{rec}}$)

1. **Ocupación física de Flash durante la descarga (`FI-01a`, Ec. 6.1):** con $L_{\text{signed}} = 1\,511\,424\ \text{B}$, se requieren $1\,511\,424 / 4096 = 369$ sectores y $1\,511\,424 / 256 = 5904$ páginas. Con los valores de **F07** (Tabla 5-11):
   - Típico: $T_{\text{flash,típ}} = 369 \times 0{,}070 + 5904 \times 0{,}0008 = 25{,}830 + 4{,}7232 = \mathbf{30{,}553\ \text{s}}$.
   - Máximo (peor caso térmico/envejecimiento): $T_{\text{flash,máx}} = 369 \times 0{,}500 + 5904 \times 0{,}0050 = 184{,}50 + 29{,}52 = \mathbf{214{,}02\ \text{s}}$.
2. **Cotas de recuperación por autodiagnóstico explícito (`FI-05b`, Ec. 6.2):** actualizar un sector de `otadata` consume $t_{\text{otadata,típ}} = 0{,}070 + 0{,}0008 = 0{,}0708\ \text{s}$ ($70{,}8\ \text{ms}$) y $t_{\text{otadata,máx}} = 0{,}5050\ \text{s}$ ($505{,}0\ \text{ms}$). Sumando en la Ec. (6.2):
   - Típico: $T_{\text{rec,diag,típ}} = 0{,}280 + 0{,}065 + 0{,}0708 + 0{,}280 + 0{,}180 = \mathbf{0{,}8758\ \text{s}}$ (**$875{,}8\ \text{ms}$**).
   - Máximo admisible: $T_{\text{rec,diag,máx}} = 0{,}280 + 0{,}065 + 0{,}5050 + 0{,}280 + 0{,}180 = \mathbf{1{,}3100\ \text{s}}$ (**$1310{,}0\ \text{ms}$**).
3. **Cotas de recuperación por `TWDT` con volcado a `coredump` de $64\ \text{KiB}$ (`FI-06a`, Ec. 6.3):** volcar $65\,536\ \text{B}$ ($16$ sectores, $256$ páginas) a `coredump` toma $t_{\text{cd,típ}} = 16 \times 0{,}070 + 256 \times 0{,}0008 = \mathbf{1{,}3248\ \text{s}}$ y $t_{\text{cd,máx}} = 16 \times 0{,}500 + 256 \times 0{,}005 = \mathbf{9{,}2800\ \text{s}}$. Con $T_{\text{TWDT}} = 10{,}0\ \text{s}$:
   - Típico: $T_{\text{rec,twdt,típ}} = 0{,}280 + 10{,}0 + 1{,}3248 + 0{,}0708 + 0{,}280 + 0{,}180 = \mathbf{12{,}1356\ \text{s}}$ (y para `IWDT` de $300\ \text{ms}$, $T_{\text{rec,iwdt,típ}} = \mathbf{2{,}4356\ \text{s}}$).
   - Máximo admisible: $T_{\text{rec,twdt,máx}} = 0{,}280 + 10{,}0 + 9{,}2800 + 0{,}5050 + 0{,}280 + 0{,}180 = \mathbf{20{,}5250\ \text{s}}$.

#### Paso 2 — Diagnóstico del defecto latente descubierto por `FI-05b`

El tiempo medido de $12{,}14\ \text{s}$ y el código de reinicio `0x07` (`MWDT0 core reset`, F08 Tabla 7.1-1) coinciden al milisegundo con la predicción teórica de la Ec. (6.3) ($12{,}1356\ \text{s}$) en lugar de la Ec. (6.2) ($0{,}8758\ \text{s}$). Al inspeccionar el volcado grabado en la partición `coredump`, el equipo descubre que una tarea secundaria de adquisición había sido lanzada *antes* del *health check* pasando `xfer_timeout_ms = -1` (espera infinita en el semáforo del bus I2C; **F19**) sobre `i2c_master_transmit_receive()`. Cuando el MOSFET de banco puso `SDA = 0 V`, esa tarea secundaria acaparó indefinidamente el *mutex* del bus I2C y bloqueó a `s3_evaluate_boot_and_confirm_ota()` hasta que expiró el `TWDT` a los $10\ \text{s}$!

- **Valor del hallazgo:** aunque la segunda línea de defensa (`CONFIG_ESP_TASK_WDT_PANIC=y` del Capítulo 5) salvó al nodo marcando `ESP_OTA_IMG_ABORTED`, sin el banco de inyección de fallos nadie habría advertido que un bus I2C bloqueado congelaba el arranque durante $12\ \text{s}$ y desgastaba $16$ sectores de `coredump`. Corrigiendo el orden de arranque (ejecutar `s3_evaluate_boot_and_confirm_ota()` **antes** de crear tareas consumidoras y prohibiendo `-1` en `xfer_timeout_ms`), `FI-05b` pasa a recuperarse limpiamente en **$0{,}87\ \text{s}$** con código `0x03` y estado `ESP_OTA_IMG_INVALID`.

#### Paso 3 — Barrido de fase en `otadata` y certificación estadística al 95 %

- Aplicando la Ec. (6.4) con $W_{\text{trans}} = 250\ \text{ms}$ y eligiendo $\Delta \tau = 15\ \text{ms} \le 17{,}5\ \text{ms}$, cada barrido completo consta de $N_{\text{fases}} = \lceil 250 / 15 \rceil + 1 = 17 + 1 = \mathbf{18\ \text{disparos}}$ ($\tau_j = 0, 15, 30, \dots, 255\ \text{ms}$).
- Aplicando la Ec. (6.5) para $\alpha = 0{,}05$ y $p_{\text{tol}} = 0{,}03$:
  $$n_{\min} = \left\lceil \frac{\ln(0{,}05)}{\ln(1 - 0{,}03)} \right\rceil = \left\lceil \frac{-2{,}99573}{-0{,}030459} \right\rceil = \lceil 98{,}35 \rceil = \mathbf{99\ \text{ciclos}}$$
  El arnés programa $6$ barridos completos de las $18$ fases ($6 \times 18 = \mathbf{108\ \text{ensayos}} \ge 99$). Tras completar los $108$ cortes eléctricos con $0$ fallos de arranque ni corrupción de datos, la cota superior de fallo certificada al $95\ \%$ de confianza baja a $p_{\text{fallo,max}} = 1 - 0{,}05^{1/108} = \mathbf{2{,}736\ \%} < 3{,}0\ \%$, autorizándose formalmente la liberación de `v3.4.0-sec`.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 6.5: cotas T_rec, diagnóstico de interbloqueo I2C y certificación 95 %."""
import math

T_SE_TYP, T_SE_MAX = 0.070, 0.500
T_PP_TYP, T_PP_MAX = 0.0008, 0.0050

# Paso 1: ventana Flash para 1 511 424 B y cotas de recuperación Ec. 6.2 vs Ec. 6.3
l_sig = 1_511_424
t_fl_typ = (l_sig // 4096) * T_SE_TYP + (l_sig // 256) * T_PP_TYP
t_fl_max = (l_sig // 4096) * T_SE_MAX + (l_sig // 256) * T_PP_MAX

t_b1, t_b2, t_rdy, t_diag = 0.280, 0.280, 0.180, 0.065
t_ota_typ, t_ota_max = T_SE_TYP + T_PP_TYP, T_SE_MAX + T_PP_MAX
t_cd_typ = 16 * T_SE_TYP + 256 * T_PP_TYP
t_cd_max = 16 * T_SE_MAX + 256 * T_PP_MAX

t_rec_diag_typ = t_b1 + t_diag + t_ota_typ + t_b2 + t_rdy
t_rec_diag_max = t_b1 + t_diag + t_ota_max + t_b2 + t_rdy
t_rec_twdt_typ = t_b1 + 10.0 + t_cd_typ + t_ota_typ + t_b2 + t_rdy
t_rec_twdt_max = t_b1 + 10.0 + t_cd_max + t_ota_max + t_b2 + t_rdy

print(f"Ventana Flash (1476 KiB): tip={t_fl_typ:.3f} s | max={t_fl_max:.2f} s")
print(f"T_rec_diag (FI-05b, rst 0x03): tip={t_rec_diag_typ*1e3:.1f} ms | max={t_rec_diag_max*1e3:.1f} ms")
print(f"T_rec_twdt (FI-06a, rst 0x07): tip={t_rec_twdt_typ:.4f} s | max={t_rec_twdt_max:.4f} s")

# Paso 3: barrido de fase (W=250 ms, dtau=15 ms) y tamaño muestral binomial (95 %, p_tol=3 %)
n_fases = math.ceil(250.0 / 15.0) + 1
n_min = math.ceil(math.log(0.05) / math.log(1.0 - 0.03))
n_ejecutados = 6 * n_fases  # 108 ensayos
p_cert = 1.0 - (0.05 ** (1.0 / n_ejecutados))
print(f"Barrido: {n_fases} fases | n_min={n_min} | Ejecutados={n_ejecutados} -> p_fallo_max={p_cert*100:.3f} %")
```

---

## 6.6 Autoevaluación técnica

### A. Preguntas de diseño y validación experimental

**A1.** Un ingeniero sugiere automatizar la prueba de corte de energía (`FI-01`) enviando por software la instrucción `esp_restart()` a mitad de la descarga HTTP en lugar de abrir físicamente el riel de $3{,}3\ \text{V}$ con un MOSFET externo. Explique por qué esta sustitución invalida completamente la prueba física de resiliencia Flash.

*Criterio de verificación:* `esp_restart()` ejecuta un *Core Reset* ordenado por software (`0x03`) sin hacer caer la tensión de alimentación de la memoria NOR SPI (`VDD_SPI`). En cambio, un corte físico de alimentación en mitad de un comando `Sector Erase` ($70$–$500\ \text{ms}$) o `Page Program` ($0{,}8$–$5\ \text{ms}$) interrumpe la bomba de carga interna de la memoria Flash dejando celdas a media tensión umbral (bits metaestables). Solo cortando físicamente el riel de potencia se verifica que la redundancia de dos sectores de `otadata` y sus sumas de verificación resuelven sectores parcialmente borrados.

**A2.** ¿Por qué en el generador de mutantes `generar_mutantes_ota()` (Sección 6.3.3) el caso `FI-03c` recalcula explícitamente el CRC32 en el desplazamiento `1196` tras invertir un bit de la firma RSA-PSS en el desplazamiento `812`, mientras que `FI-03a` altera únicamente el CRC32?

*Criterio de verificación:* Conforme a **F13** (*Verifying a Signature Block* frente a *Verifying an Image*), el cargador de arranque y `esp_ota_end()` comprueban primero la validez estructural del bloque (`magic == 0xE7` y CRC32 válido en `1196`). Si se invirtiera un bit en `812` sin actualizar el CRC32, el bloque sería rechazado prematuramente por fallo de CRC32, comportándose igual que `FI-03a` y dejando sin ejercitar el paso crítico de verificación matemática RSA-PSS sobre el acelerador hardware.

**A3.** Tras inyectar los vectores `FI-05a`, `FI-06a`, `FI-06b` y `FI-06c`, el analizador del banco lee el campo `rst` reportado desde `RTC_CNTL_RTC_RESET_STATE_REG` (`PROCPU`). Indique qué código hexadecimal exacto debe exigir el criterio de aceptación para cada uno de los cuatro vectores según la Tabla 7.1-1 de **F08**.

*Criterio de verificación:* Según **F08** (Tabla 7.1-1, p. 528) y **F20**:
- `FI-05a` (rechazo explícito mediante `esp_ota_mark_app_invalid_rollback_and_reboot()`, que invoca `esp_restart()`): **`0x03`** (*Software system reset*).
- `FI-06a` (expiración del `TWDT` alojado en `Timer Group 0` con pánico/reinicio): **`0x07`** (`MWDT0 core reset`, o `0x03` si el manejador de pánico vuelca `coredump` y reinicia por software tras la interrupción de etapa 0; si expira la segunda etapa hardware directa, `0x07`).
- `FI-06b` (bloqueo de interrupciones que impide correr al manejador o expira la etapa de reinicio del `IWDT` en `Timer Group 1`): **`0x08`** (`MWDT1 core reset`, o `0x03` si la etapa 0 aún logra completar el manejador de pánico).
- `FI-06c` (bloqueo temprano antes de `app_main()` supervisado por el *watchdog* del *bootloader*): **`0x10`** (`RWDT system reset`).

**A4.** Explique por qué en `s3_qa_execute_armed_fault_if_pending_verify()` es indispensable poner `S3_RTC_STORE6_REG = 0UL` **antes** de entrar en el bucle infinito que provoca el disparo del *watchdog*.

*Criterio de verificación:* Los registros `RTC_CNTL_RTC_STORE0`–`7_REG` pertenecen al dominio RTC y conservan su contenido a través de un *Core Reset* (`0x03`, `0x07`, `0x08`; **F08**, Sección 7.1, p. 526). Aunque tras el *rollback* la aplicación previa arrancaría en estado `ESP_OTA_IMG_VALID` (ignorando el gancho), si posteriormente se ejecutara otro intento OTA legítimo sin haber sufrido un *Chip Reset* ni un *System Reset*, el valor armado en `RTC_STORE6` seguiría vivo y sabotearía el siguiente arranque `PENDING_VERIFY`. Limpiarlo antes del bloqueo garantiza semántica estricta de disparo único (*one-shot*).

**A5.** Un técnico intenta borrar la partición `telemetry` en el nodo testigo (que ya tiene *Secure Boot v2* y *Flash Encryption* activados) ejecutando `parttool.py --port /dev/ttyUSB0 erase_partition --partition-name=telemetry` y recibe un error fatal de `esptool`. ¿A qué se debe este bloqueo y qué argumento documentado en **F10** lo resuelve cuando la operación es intencional?

*Criterio de verificación:* Según **F10** (*Partition Tool `parttool.py`*, Nota final), cuando el SoC tiene funciones de seguridad activas (*Flash Encryption* o *Secure Boot*), `esptool` deshabilita por defecto los comandos de borrado para prevenir la inutilización accidental del dispositivo (*«Active security features detected, erasing flash is disabled as a safety measure»*). Para autorizar explícitamente el borrado de una partición de datos no crítica desde `parttool.py`, debe añadirse `--esptool-erase-args=force`.

### B. Problemas cuantitativos de cálculo

**B1.** Se desea ensayar el vector `FI-01a` sobre la imagen firmada del Problema B3 del Capítulo 5 ($L_{\text{signed}} = 2\,166\,784\ \text{B} = 2116\ \text{KiB}$). Calcule mediante la Ec. (6.1) el número exacto de sectores de $4\ \text{KiB}$ y páginas de $256\ \text{B}$, el tiempo físico típico y máximo de escritura Flash, y el instante de corte (bajo tiempos típicos y despreciando latencia de red local) para interrumpir el proceso exactamente al $60\ \%$ del progreso.

*Criterio de verificación:* Número de sectores: $2\,166\,784 / 4096 = \mathbf{529\ \text{sectores}}$; número de páginas: $2\,166\,784 / 256 = \mathbf{8464\ \text{páginas}}$. Con $T_{SE,\text{típ}} = 0{,}070\ \text{s}$ y $T_{PP,\text{típ}} = 0{,}0008\ \text{s}$, $T_{\text{flash,típ}} = 529 \times 0{,}070 + 8464 \times 0{,}0008 = 37{,}030 + 6{,}7712 = \mathbf{43{,}801\ \text{s}}$; en peor caso ($0{,}500\ \text{s}$ y $0{,}005\ \text{s}$), $T_{\text{flash,máx}} = 264{,}50 + 42{,}32 = \mathbf{306{,}82\ \text{s}}$. El disparo al $60\ \%$ en régimen típico se programa en $0{,}60 \times 43{,}801 = \mathbf{26{,}281\ \text{s}}$.

**B2.** Compare el tiempo típico de recuperación autónoma $T_{\text{rec,wdt}}$ (Ec. 6.3) ante un bloqueo de tarea con `TWDT` fijado en $5{,}0\ \text{s}$ ($t_{\text{boot,1}} = t_{\text{boot,2}} = 0{,}280\ \text{s}$, $t_{\text{ready,prev}} = 0{,}180\ \text{s}$, $t_{\text{otadata,típ}} = 0{,}0708\ \text{s}$): (a) cuando el pánico reinicia directamente sin guardar volcado en Flash ($t_{\text{coredump}} = 0$), y (b) cuando guarda un volcado completo en la partición `coredump` de $64\ \text{KiB}$.

*Criterio de verificación:* (a) Sin `coredump`: $T_{\text{rec,sin\_cd}} = 0{,}280 + 5{,}000 + 0 + 0{,}0708 + 0{,}280 + 0{,}180 = \mathbf{5{,}8108\ \text{s}}$. (b) Con `coredump` de $64\ \text{KiB}$ ($t_{\text{cd,típ}} = 1{,}3248\ \text{s}$): $T_{\text{rec,con\_cd}} = 5{,}8108 + 1{,}3248 = \mathbf{7{,}1356\ \text{s}}$ (incremento típico de $1{,}3248\ \text{s}$ a cambio de disponer de la traza forense completa post-rollback).

**B3.** En un enlace inalámbrico con fluctuación (*jitter*) de llegada del último paquete, la ventana de incertidumbre para interceptar la escritura de `otadata` se amplía a $W_{\text{trans}} = 400\ \text{ms}$ y se decide afinar el paso de barrido del relé electrónico a $\Delta \tau = 12\ \text{ms}$. Verifique que $\Delta \tau$ cumple la condición de submuestreo de la Ec. (6.4) y calcule cuántos disparos $N_{\text{fases}}$ componen un barrido completo.

*Criterio de verificación:* Se cumple $\Delta \tau = 12\ \text{ms} \le T_{SE,\text{típ}} / 4 = 17{,}5\ \text{ms}$. Aplicando la Ec. (6.4), $N_{\text{fases}} = \lceil 400 / 12 \rceil + 1 = \lceil 33{,}33 \rceil + 1 = 34 + 1 = \mathbf{35\ \text{disparos}}$.

**B4.** Durante una corrida nocturna desatendida en el banco pre-liberación, el nodo testigo ejecuta $n = 120$ ciclos completos de actualización e inyección de cortes eléctricos con **$0$ fallos de recuperación**. Calcule mediante la Ec. (6.5) la cota superior exacta de probabilidad de fallo residual $p_{\text{fallo,max}}$ certificada al $95\ \%$ y al $99\ \%$ de confianza.

*Criterio de verificación:* Para $1 - \alpha = 0{,}95$ ($\alpha = 0{,}05$): $p_{\text{fallo,max}} = 1 - 0{,}05^{1/120} = \mathbf{0{,}02466}$ (**$2{,}466\ \%$**). Para $1 - \alpha = 0{,}99$ ($\alpha = 0{,}01$): $p_{\text{fallo,max}} = 1 - 0{,}01^{1/120} = \mathbf{0{,}03765}$ (**$3{,}765\ \%$**).

**B5.** Calcule el tiempo total de ocupación del banco automatizado para ejecutar una pasada de humo (*smoke suite*) integrada en CI compuesta por: $18$ fases de corte `FI-01b` ($4{,}5\ \text{s}$ por ciclo), los $4$ mutantes binarios `FI-02`/`FI-03` ($8{,}0\ \text{s}$ por ciclo), $2$ pruebas de degradación `FI-04` ($1{,}5\ \text{s}$ por ciclo), $4$ pruebas eléctricas I2C `FI-05` ($2{,}5\ \text{s}$ por ciclo) y $6$ pruebas de bloqueo por *watchdog* `FI-06` ($14{,}0\ \text{s}$ por ciclo).

*Criterio de verificación:* Sumando la duración de cada bloque: $T_{\text{suite}} = (18 \times 4{,}5) + (4 \times 8{,}0) + (2 \times 1{,}5) + (4 \times 2{,}5) + (6 \times 14{,}0) = 81{,}0 + 32{,}0 + 3{,}0 + 10{,}0 + 84{,}0 = \mathbf{210{,}0\ \text{s}}$ (**$3{,}50\ \text{minutos}$**), demostrando que una validación completa de las seis familias es suficientemente rápida para ejecutarse de manera obligatoria antes de cada etiqueta de lanzamiento (*release tag*).

---

## 6.7 Resumen de estado

1. Toda validación pre-liberación OTA debe ejecutarse sobre el mismo binario exacto de cargador de arranque desplegado originalmente en producción y sin depurador JTAG/OpenOCD conectado, cubriendo de forma ortogonal cortes eléctricos (`FI-01`), corrupciones binarias (`FI-02`), firmas RSA-PSS inválidas (`FI-03`), degradaciones de versión (`FI-04`), fallos eléctricos en buses periféricos (`FI-05`) y bloqueos supervisados por *watchdogs* (`FI-06`).
2. La descomposición analítica del tiempo de recuperación autónoma ($T_{\text{rec}}$) separa nítidamente los rechazos explícitos de autodiagnóstico ($\sim 0{,}9\ \text{s}$ con código `0x03` y estado `INVALID`) de los rescates por expiración de `TWDT`/`IWDT` más volcado a `coredump` ($2{,}4$ a $20{,}5\ \text{s}$ con códigos `0x07`/`0x08` y estado `ABORTED`), permitiendo detectar interbloqueos ocultos cuando un fallo periférico deriva hacia la ruta lenta de *watchdog*.
3. Los cortes de energía sobre la conmutación de `otadata` deben muestrearse determinísticamente con paso $\Delta \tau \le T_{SE,\text{típ}} / 4 = 17{,}5\ \text{ms}$ hasta completar al menos $n_{\min} = \lceil \ln(\alpha)/\ln(1 - p_{\text{tol}}) \rceil$ ciclos consecutivos con cero fallos antes de autorizar una campaña masiva.
4. Los ganchos de inyección en firmware deben residir bajo guardas estrictas de preprocesador exclusivas de banco QA apoyadas en registros efímeros RTC (`RTC_STORE6`) con borrado previo al bloqueo (*one-shot*), complementados con mutadores binarios deterministas en Python que recalculen el CRC32 al ensayar firmas RSA-PSS inválidas.
5. Concluido el Módulo 2 y blindada la resiliencia lógica y criptográfica del firmware frente a actualizaciones fallidas, la obra pasa al diseño energético y metrológico del nodo autónomo en las Secciones 7.2.2 a 7.2.4 (Capítulo 7), cuyas métricas alimentarán más adelante los bancos integrales de producción en las Secciones 15.3.3 y 15.3.6 (Capítulo 15).
