# Capítulo 5 — Rollback automático, protección *anti-rollback* y verificación criptográfica de imágenes OTA

**Módulo 2 — Arquitectura de firmware resiliente y actualizaciones OTA en producción**

**Prerrequisitos:** Capítulo 4 (arquitectura de particiones, `otadata` y autopruebas posarranque) y las Secciones 1.2.4 y 1.2.2.

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), sección 4.1.4 y Tabla 5-2, Nota 3 (pp. 47–50, 64).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulos 5, 7, 8, 10, 13, 18, 20 y 23 (pp. 410–436, 526–536, 574–576, 672–678, 843–852, 873–878, 908–915).
- Espressif Systems (2026). *Partition Tables — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Partition_Tables.html` (**F10**).
- Espressif Systems (2026). *Over The Air Updates (OTA) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_OTA_Rollback.html` (**F11**).
- Espressif Systems (2026). *Bootloader — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Bootloader.html` (**F12**).
- Espressif Systems (2026). *Secure Boot v2 — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Secure_Boot_v2.html` (**F13**).
- Espressif Systems (2026). *Watchdogs — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Watchdogs.html` (**F20**).

---

## 5.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Acotar** el comportamiento determinista del mecanismo de *rollback* automático (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`) frente a reinicios asíncronos inducidos por temporizadores *watchdog* (`RWDT`, `IWDT`, `TWDT`), subtensión en rieles (*brownout*, código `0x0F`) y transiciones a sueño profundo (*Deep-sleep*, código `0x05`), corrigiendo omisiones de configuración como la ausencia de pánico en el `TWDT`. Se verifica con las preguntas A1, A2 y el problema B1.
2. **Implementar** protección *anti-rollback* irreversible basada en el contador monotónico unario `EFUSE_SECURE_VERSION` de hasta $16\ \text{bits}$ en `BLOCK0` y el rechazo temprano en flujo de red mediante `esp_efuse_check_secure_version()`, respetando las cotas eléctricas (`VDD3P3_CPU` $\le 3{,}3\ \text{V}$) y temporales (`VDDQ` a $20\ \text{MHz}$) de grabación de *eFuses*. Se verifica en la sección 5.3.2, la pregunta A3 y el problema B2.
3. **Analizar y dimensionar** el esquema criptográfico *Secure Boot v2* con RSA-PSS 3072 en el ESP32-S3: relleno seguro (*secure padding*) al borde de página MMU de $64\ \text{KiB}$, estructura binaria del bloque de firma de $1216\ \text{B}$ en sector dedicado de $4\ \text{KiB}$, constantes de aceleración hardware de Montgomery ($r$ y $M'$) y almacenamiento de hasta tres resúmenes SHA-256 en `BLOCK_KEY0`–`BLOCK_KEY5` con codificación Reed-Solomon $\text{RS}(44, 32)$. Se verifica en la sección 5.3.3 y los problemas B3, B4 y B5.
4. **Seleccionar y configurar** entre verificación completa por hardware (*Secure Boot v2* acoplado a cifrado `XTS-AES` contra ataques *Time-of-Check to Time-of-Use*) y verificación por software de actualizaciones OTA firmadas sin *Secure Boot* de hardware (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`), ejecutando protocolos seguros de rotación y revocación conservadora de claves (`esp_ota_revoke_secure_boot_public_key()`). Se verifica con las preguntas A4, A5 y el caso de estudio 5.5.

### Alcance técnico

- **Incluye:** el acoplamiento entre niveles de reinicio del SoC, temporizadores *watchdog* y el autómata de *rollback*; la física, codificación de errores y aritmética unaria del controlador de *eFuses* del ESP32-S3; la formulación matemática y binaria de *Secure Boot v2* (RSA-PSS 3072, relleno MMU y multiplicación modular de Montgomery); la interacción con cifrado externo `XTS-AES`; la verificación de aplicaciones firmadas sin raíz de confianza en ROM; y la rotación/revocación remota de claves públicas en producción.
- **No incluye:** el diseño de la tabla de particiones ni la escritura de rutinas de diagnóstico de sensores (tratados en el Capítulo 4), ni la automatización del banco de inyección física de fallos eléctricos, corrupción de tramas y bloqueos inducidos antes de liberar una campaña OTA (objeto del Capítulo 6).

---

## 5.2 Fundamento físico, matemático y normativo

### 5.2.1 Interacción del *rollback* automático con *watchdogs*, *brownout* y sueño profundo

El autómata de *rollback* formulado en el Capítulo 4 garantiza que cualquier reinicio ocurrido mientras la partición activa permanece en `ESP_OTA_IMG_PENDING_VERIFY` provocará que el cargador de arranque de segunda etapa sobrescriba su estado a `ESP_OTA_IMG_ABORTED` y regrese a la aplicación previa válida [F11, Sección *Rollback Process*]. Sin embargo, esta garantía depende de una premisa física y lógica que suele pasarse por alto: **ante un bloqueo de software o una anomalía eléctrica, el hardware debe efectivamente producir un reinicio al menos de nivel *Core Reset* o *System Reset*** [F08, Sección 7.1, pp. 526–528].

El análisis cruzado de **F08**, **F12** y **F20** revela cuatro interacciones críticas que deben cerrarse por diseño:

1. **La trampa del *Task Watchdog Timer* (`TWDT`) sin acción de pánico:** en ESP-IDF, el `TWDT` (implementado sobre `MWDT0` en `Timer Group 0`, dirección base `0x6001_F000`; **F08**, Tabla 4.3-3, p. 408; **F20**, Sección *Task Watchdog Timer*) se inicializa por defecto vigilando las tareas `IDLE0` e `IDLE1`, pero su acción predeterminada al expirar `CONFIG_ESP_TASK_WDT_TIMEOUT_S` consiste **únicamente en imprimir una advertencia y una traza de retorno por consola, continuando la ejecución de la aplicación sin reiniciar el chip** [F20, Nota en *Configuration*]. Si una tarea de inicialización entra en un lazo infinito sin ceder la CPU durante `ESP_OTA_IMG_PENDING_VERIFY` y `CONFIG_ESP_TASK_WDT_PANIC` no está habilitado, el nodo quedará congelado indefinidamente sin pasar por el *bootloader* y el *rollback* jamás se disparará. En sistemas desatendidos es obligatorio habilitar `CONFIG_ESP_TASK_WDT_PANIC=y` junto con `CONFIG_ESP_SYSTEM_PANIC_REBOOT` (reinicio silencioso o tras volcado a `coredump`).

2. **Supervisión del arranque temprano por `RWDT` y dependencia del reloj lento RTC:** durante el arranque desde memoria Flash SPI, el hardware activa automáticamente `MWDT0` y el temporizador *watchdog* del dominio RTC (`RWDT`, registros en `0x6000_8098`–`0x6000_80B0`, protegido contra escrituras fortuitas mediante la llave `0x50D83AA1` en `RTC_CNTL_WDT_WKEY`; **F08**, Secciones 13.2.2.3–13.2.2.4, pp. 676–677). Conforme a **F08** (Sección 13.2.2.2, p. 676), el tiempo de expiración de la etapa 0 del `RWDT` ($T_{\text{hold0}}$, cuya acción en arranque Flash es *System Reset*, código `0x10`) queda determinado conjuntamente por el registro `RTC_CNTL_WDT_STG0_HOLD`, el campo de fusibles `EFUSE_WDT_DELAY_SEL[1:0]` y la frecuencia real del reloj lento RTC $f_{\text{RTC\_SLOW}}$:

$$
T_{\text{hold0}} = \frac{\text{RTC\_CNTL\_WDT\_STG0\_HOLD} \cdot 2^{\text{EFUSE\_WDT\_DELAY\_SEL} + 1}}{f_{\text{RTC\_SLOW}}}
\tag{5.1}
$$

donde:

- $T_{\text{hold0}}$ es la ventana temporal hasta el disparo de la etapa 0 del `RWDT`, en s;
- $\text{RTC\_CNTL\_WDT\_STG0\_HOLD}$ es el valor entero de 32 bits cargado en el registro de retención de etapa 0 (`RTC_CNTL_RTC_WDTCONFIG1_REG`), en cuentas;
- $\text{EFUSE\_WDT\_DELAY\_SEL} \in \{0, 1, 2, 3\}$ es el selector de retardo de 2 bits almacenado en `BLOCK0` (`EFUSE_RD_REPEAT_DATA1_REG`, que en el reinicio hardware genera umbrales de $40\,000$, $80\,000$, $160\,000$ o $320\,000$ ciclos de reloj lento; **F08**, Reg. 5.14, p. 433), adimensional;
- $f_{\text{RTC\_SLOW}}$ es la frecuencia activa de `RTC_SLOW_CLK`: $136\ \text{kHz}$ típicos cuando emplea el oscilador interno `RC_SLOW_CLK` por defecto, o $32{,}768\ \text{kHz}$ cuando conmuta a un cristal externo `XTAL32K_CLK` [F08, Sección 7.2.3, p. 530].

Cuando toma el control el *bootloader* de segunda etapa con `CONFIG_BOOTLOADER_WDT_ENABLE=y`, reconfigura `RWDT` a $9000\ \text{ms}$ por defecto (`CONFIG_BOOTLOADER_WDT_TIME_MS`) para cubrir el arranque hasta `app_main()` [F12, Sección *Watchdog*]. Además, si un nodo se conecta a un depurador JTAG mediante OpenOCD en laboratorio, OpenOCD **deshabilita los temporizadores hardware de `IWDT` y `TWDT` en el primer punto de interrupción y no vuelve a activarlos** [F20, Sección *JTAG & Watchdogs*], por lo que toda validación de *rollback* por bloqueo debe ejecutarse sin sesión JTAG activa.

3. **Asimetría del *brownout* (`0x0F`, $V_{\text{BOD}} = 2{,}7\ \text{V}$) según la fase OTA:**
   - *Durante la recepción y escritura de paquetes en la ranura pasiva:* dado que la aplicación opera en modo de actualización seguro (*Safe update mode*), `otadata` aún apunta a la ranura activa en estado `ESP_OTA_IMG_VALID`. Un reinicio por subtensión interrumpe la descarga pero el *bootloader* vuelve a arrancar limpiamente la aplicación actual, la cual puede reiniciar la descarga desde cero (`esp_ota_begin()`) o reanudarla por desplazamiento (`esp_ota_resume()`) [F11, Sección *OTA Process Overview* y `esp_ota_resume()`].
   - *Durante el primer arranque tras conmutar `otadata`:* si el pico de corriente al encender periféricos o el módem Wi-Fi (Secciones 1.2.2 y 1.2.4) hunde el riel bajo $2{,}7\ \text{V}$ antes de llamar a `esp_ota_mark_app_valid_cancel_rollback()`, el detector de *brownout* emite un *System Reset* o *Chip Reset* (`0x0F`) y el *bootloader* descarta la nueva imagen marcándola `ESP_OTA_IMG_ABORTED` —comportamiento deseable si la propia actualización introdujo una secuencia agresiva de encendido que colapsa la fuente—.

4. **Incompatibilidad entre entrada prematura en *Deep-sleep* y `ESP_OTA_IMG_PENDING_VERIFY`:** al despertar del modo de sueño profundo, el SoC experimenta un *Core Reset* (código `0x05`; **F08**, Tabla 7.1-1, p. 528) que vuelve a atravesar el cargador de arranque (salvo que se omita validación mediante `CONFIG_BOOTLOADER_SKIP_VALIDATE_IN_DEEP_SLEEP`, opción incompatible con *Secure Boot* seguro; **F12**, Sección *Fast Boot from Deep-Sleep*). Si una aplicación recién actualizada entra en *Deep-sleep* antes de confirmar su estado con `esp_ota_mark_app_valid_cancel_rollback()`, al despertar del sueño el *bootloader* encontrará `ESP_OTA_IMG_PENDING_VERIFY`, lo convertirá en `ESP_OTA_IMG_ABORTED` y revertirá el firmware. Por tanto, la máquina de gestión de energía debe bloquear cualquier transición a *Deep-sleep* mientras la partición activa no esté en `ESP_OTA_IMG_VALID`.

### 5.2.2 Protección *anti-rollback* y contadores monotónicos en *eFuses*

El mecanismo de *rollback* ordinario protege la disponibilidad operativa, pero por sí solo deja abierta una vulnerabilidad de seguridad conocida como **ataque de degradación (*downgrade attack*)**: si un firmware antiguo $v_1$ contenía una vulnerabilidad explotable (aunque su imagen estuviese legítimamente firmada por el fabricante en el pasado) y un atacante con control del canal de actualización envía de nuevo $v_1$ a un nodo que ya ejecutaba el parche $v_2$, el nodo aceptaría e instalaría $v_1$, reabriendo la brecha de seguridad.

Para impedirlo físicamente, el ESP32-S3 incorpora una memoria no volátil programable una sola vez (*One-Time Programmable*, OTP) de $4096\ \text{bits}$ gestionada por el controlador `EFUSE` (base `0x6000_7000`; **F08**, Cap. 5, pp. 410–426): una vez que un bit físico de *eFuse* se quema de `0` a `1`, **es físicamente irreversible y jamás puede volver a `0`** [F08, Sección 5.1, p. 410]. La memoria se estructura en $11$ bloques con dos esquemas de protección contra corrupción física [F08, Sección 5.3.1.3, pp. 417–418]:

- **`BLOCK0` ($640\ \text{bits}$ totales):** almacena los parámetros de control del sistema y de seguridad; todos sus campos (excepto `EFUSE_WR_DIS`) se graban internamente con **cuatro copias de respaldo por bit** transparentes al usuario, y pueden programarse bit a bit en momentos distintos siempre que no se reprograme un bit ya quemado a `1` [F08, Sección 5.3.2, p. 420]. Aquí reside el campo `EFUSE_SECURE_VERSION` de $16\ \text{bits}$ (`EFUSE_RD_REPEAT_DATA3_REG[29:14]`, desplazamiento `0x003C`, protegido contra escritura por el bit $18$ de `EFUSE_WR_DIS`) [F08, Tabla 5.3-1, p. 413, y Reg. 5.16, p. 435].
- **`BLOCK1` ($288\ \text{bits}$, grabado en fábrica) y `BLOCK2`–`BLOCK10` ($352\ \text{bits}$ cada uno):** alojan datos de usuario (`BLOCK3`) y las seis ranuras criptográficas de $256\ \text{bits}$ `KEY0`–`KEY5` (`BLOCK4`–`BLOCK9`). Emplean un código algebraico corrector de errores **Reed-Solomon sistemático $\text{RS}(44, 32)$** sobre el cuerpo finito $\text{GF}(2^8)$ definido por el polinomio primitivo $p(x) = x^8 + x^4 + x^3 + x^2 + 1$, añadiendo $12\ \text{bytes}$ ($96\ \text{bits}$) de paridad a los $32\ \text{bytes}$ ($256\ \text{bits}$) de datos para corregir automáticamente hasta $6\ \text{bytes}$ corruptos. Debido a que los $12\ \text{bytes}$ de paridad dependen del bloque íntegro de $256\ \text{bits}$, **`BLOCK2` a `BLOCK10` admiten exactamente una única operación de escritura en toda la vida del chip** [F08, Sección 5.3.1.3, p. 418].

Dado que los bits de `EFUSE_SECURE_VERSION` solo admiten transiciones $0 \to 1$, no puede utilizarse numeración binaria posicional (pues pasar de $1 = \text{0001}_2$ a $2 = \text{0010}_2$ exigiría borrar el bit menos significativo). En su lugar, ESP-IDF codifica la versión de seguridad del chip $v_{\text{efuse}}$ en **código unario (termométrico)** sobre un ancho configurable $W_{\text{sec}} \le 16\ \text{bits}$ (`CONFIG_BOOTLOADER_APP_SEC_VER_SIZE_EFUSE_FIELD`) [F11, Sección *Anti-rollback*]:

$$
v_{\text{efuse}} = \operatorname{popcount}\!\left(\text{EFUSE\_SECURE\_VERSION}[W_{\text{sec}} - 1 : 0]\right) = \sum_{j=0}^{W_{\text{sec}}-1} b_j, \qquad 0 \le v_{\text{efuse}} \le W_{\text{sec}} \le 16
\tag{5.2}
$$

donde:

- $v_{\text{efuse}}$ es el nivel entero de versión de seguridad irrevocablemente consolidado en el silicio, adimensional;
- $b_j \in \{0, 1\}$ es el estado físico del $j$-ésimo fusible dentro del campo `EFUSE_SECURE_VERSION`;
- $W_{\text{sec}}$ es el ancho en bits reservado al contador monotónico ($16$ por defecto, lo que limita el presupuesto total de incrementos *anti-rollback* a **exactamente $16$ saltos** durante toda la vida útil del producto) [F11, *Restrictions*].

En consecuencia, `security_version` (`CONFIG_BOOTLOADER_APP_SECURE_VERSION`, almacenado dentro de la estructura `esp_app_desc_t` del binario de aplicación) **no debe incrementarse en actualizaciones funcionales ordinarias**, sino exclusivamente cuando se corrige una vulnerabilidad de seguridad explotable y tras haber validado exhaustivamente el parche [F11, Sección *A Typical Anti-rollback Scheme Is*].

Cuando se habilitan conjuntamente `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` y `CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK` (recordando que la tabla de particiones no puede contener subtipos `factory` ni `test`; **F11**), una partición de aplicación $P_i$ con versión declarada $v_{\text{app}}(P_i)$ es elegible para arrancar o recibir un *rollback* si y solo si satisface el predicado conjunto:

$$
\text{Elegible}(P_i) \iff \Big(\text{state}(P_i) \notin \{\text{ESP\_OTA\_IMG\_INVALID},\; \text{ESP\_OTA\_IMG\_ABORTED}\}\Big) \land \Big(v_{\text{app}}(P_i) \ge v_{\text{efuse}}\Big)
\tag{5.3}
$$

donde:

- $\text{state}(P_i)$ es el estado registrado para la ranura $P_i$ en `otadata`;
- $v_{\text{app}}(P_i)$ es el campo `secure_version` embebido en el `esp_app_desc_t` de la imagen alojada en $P_i$, adimensional;
- $v_{\text{efuse}}$ es la versión actual leída del campo `EFUSE_SECURE_VERSION` conforme a la Ec. (5.2), adimensional.

Obsérvese la delicada coreografía temporal del flujo *anti-rollback* documentado en **F11**:
1. Al descargar una imagen con $v_{\text{app}} = v_{\text{efuse}} + 1$, `esp_ota_set_boot_partition()` verifica $v_{\text{app}} \ge v_{\text{efuse}}$ (si fuese menor, **borra la nueva imagen** e impide la actualización; mejor aún, el cliente debe comprobar el primer paquete recibido con `esp_efuse_check_secure_version()` para abortar antes de borrar o escribir la Flash).
2. En el primer reinicio hacia la nueva imagen (`ESP_OTA_IMG_PENDING_VERIFY`), **el *bootloader* todavía no incrementa `EFUSE_SECURE_VERSION`** (salvo en el caso especial de carga inicial por puerto serie con `otadata` virgen). Gracias a ello, si la nueva imagen con $v_{\text{app}} = v_{\text{efuse}} + 1$ sufre un fallo funcional en la autoprueba posarranque, la ranura previa con versión $v_{\text{efuse}}$ aún cumple la Ec. (5.3) y el *rollback* se ejecuta sin obstáculos.
3. Únicamente cuando la nueva imagen supera el *health check* e invoca `esp_ota_mark_app_valid_cancel_rollback()`, ESP-IDF marca `ESP_OTA_IMG_VALID` **y quema los bits necesarios en `EFUSE_SECURE_VERSION` para igualar $v_{\text{efuse}} \leftarrow v_{\text{app}}$** [F11, Sección *A Typical Anti-rollback Scheme Is*]. A partir de ese microsegundo, la ranura pasiva antigua (con $v_{\text{efuse}} - 1$) deja de cumplir la Ec. (5.3) y ya nunca podrá volver a arrancarse.

Desde el punto de vista eléctrico, toda operación de quemado de *eFuses* en producción o en campo está sujeta a dos exigencias hardware estrictas:
- La tensión en el pin `VDD3P3_CPU` **no debe superar $3{,}3\ \text{V}$** durante la escritura, por sensibilidad de los transistores de programación [F07, Tabla 5-2, Nota 3, p. 64].
- El controlador `EFUSE` opera con reloj de $f_{\text{efuse}} = 20\ \text{MHz}$ ($T_{\text{clk}} = 50\ \text{ns}$) y genera internamente la rampa de tensión de programación `VDDQ` ($2{,}5\ \text{V}$ nominales, a razón de $0{,}01\ \text{V}$ por paso del DAC dividido), debiendo cumplirse las relaciones temporales de la Sección 5.3.4 de **F08** (p. 422):

$$
t_{\text{paso}} = N_{\text{div}} \cdot T_{\text{clk}} > 1\ \mu\text{s}, \qquad t_{\text{rampa}} = N_{\text{DAC}} \cdot N_{\text{div}} \cdot T_{\text{clk}} < t_{\text{on}} = N_{\text{pwr\_on}} \cdot T_{\text{clk}}, \qquad t_{\text{off}} = N_{\text{pwr\_off}} \cdot T_{\text{clk}} > 10\ \mu\text{s}
\tag{5.4}
$$

donde, con los parámetros por defecto de la Tabla 5.3-5 de **F08** ($N_{\text{DAC}} = \text{0xFF} = 255$, $N_{\text{div}} = \text{0x28} = 40$, $N_{\text{pwr\_on}} = \text{0x3000} = 12\,288$ y $N_{\text{pwr\_off}} = \text{0x190} = 400$), resultan $t_{\text{paso}} = 2{,}00\ \mu\text{s}$, $t_{\text{rampa}} = 510{,}0\ \mu\text{s} < t_{\text{on}} = 614{,}4\ \mu\text{s}$ y $t_{\text{off}} = 20{,}0\ \mu\text{s}$, confirmando que la fuente debe permanecer libre de subtensión durante al menos el milisegundo completo de programación y verificación de registros de error (`EFUSE_RD_REPEAT_ERR0`–`4_REG`).

### 5.2.3 Verificación criptográfica RSA-PSS 3072, bloques de firma y aceleración Montgomery

Ni el *rollback* ni el contador `EFUSE_SECURE_VERSION` impiden que un atacante modifique un binario en tránsito o en la memoria Flash atribuyéndole un número arbitrario de `secure_version`: la autenticidad e integridad criptográfica exigen firmas digitales asimétricas. En el SoC ESP32-S3, la raíz de confianza en máscara ROM (*Secure Boot v2*) y el acelerador criptográfico en silicio implementan el esquema **RSA-PSS con módulo de $3072\ \text{bits}$** ($384\ \text{bytes}$), resumen SHA-256, función generadora de máscara MGF1, longitud de sal de $32\ \text{bytes}$ y campo final `0xBC` conforme a la sección 8.1 de RFC 8017 [F07, Sección 4.1.4.4, p. 48; F13, Tabla *Content of a RSA Signature Block*].

Para garantizar que la MMU del ESP32-S3 nunca proyecte en el espacio de direcciones virtual (`ICache`/`DCache`) sectores de memoria Flash situados más allá de la región autenticada, la conversión del binario aplica un **relleno seguro (*secure padding*, opción `--secure-pad-v2`)** hasta el siguiente múltiplo exacto del tamaño de página MMU ($S_{\text{MMU}} = 65\,536\ \text{B} = 64\ \text{KiB}$), calcula el resumen SHA-256 y la firma RSA-PSS sobre la totalidad de la imagen rellenada y concatena al final un sector completo de $4096\ \text{B}$ (`0x1000`) con el bloque (o hasta tres bloques) de firma [F13, Sección *Secure Padding*]:

$$
L_{\text{padded}} = 65\,536 \cdot \left\lceil \frac{L_{\text{unsigned}}}{65\,536} \right\rceil, \qquad L_{\text{signed}} = L_{\text{padded}} + 4096
\tag{5.5}
$$

donde:

- $L_{\text{unsigned}}$ es la longitud en bytes de la imagen de aplicación compilada antes del relleno seguro, en B;
- $L_{\text{padded}}$ es la longitud alineada a página MMU de $64\ \text{KiB}$ sobre la cual se computan el resumen SHA-256 y la firma RSA-PSS, en B;
- $L_{\text{signed}}$ es el tamaño final del archivo `.bin` firmado que se transfiere y graba en la ranura OTA, en B.

Por ejemplo, tal como documenta **F13** (*Contents of a signed application*), un binario sin firmar de $580\ \text{KiB}$ ($593\,920\ \text{B}$) recibe $60\ \text{KiB}$ ($61\,440\ \text{B}$) de relleno seguro hasta $L_{\text{padded}} = 640\ \text{KiB}$, más $4\ \text{KiB}$ del sector de firma, totalizando $L_{\text{signed}} = 644\ \text{KiB}$.

La Tabla 5.1 detalla la anatomía exacta al nivel de byte de cada bloque de firma RSA de $1216\ \text{B}$ según **F13**. Dado que $3 \times 1216\ \text{B} = 3648\ \text{B} < 4096\ \text{B}$, un único sector Flash de $4\ \text{KiB}$ admite concatenar hasta **tres bloques de firma independientes** (dejando los $448\ \text{B}$ finales borrados en `0xFF`).

**Tabla 5.1 — Estructura binaria exacta de un bloque de firma RSA-3072 en *Secure Boot v2* (según F13, Sección *Signature Block Format*).**

| Desplazamiento (B) | Tamaño (B) | Campo | Especificación técnica y función en la verificación |
|---|---|---|---|
| `0` | `1` | `Magic byte` | Valor obligatorio `0xE7` (primer filtro estructural del bloque). |
| `1` | `1` | `Version` | Valor `0x02` para *Secure Boot v2* (`0x01` correspondía a V1). |
| `2` | `2` | `Reserved` | Relleno reservado en cero (`0x0000`). |
| `4` | `32` | `Image SHA-256` | Resumen SHA-256 calculado exclusivamente sobre los $L_{\text{padded}}$ bytes de la imagen (sin incluir este sector de firma). |
| `36` | `384` | `RSA Modulus n` | Módulo público RSA de $3072\ \text{bits}$ en formato *little-endian*. |
| `420` | `4` | `RSA Exponent e` | Exponente público RSA (típicamente $65\,537 = \text{0x00010001}$). |
| `424` | `384` | `Pre-calculated r` | Residuo cuadrático de Montgomery $r = R^2 \bmod n$ precalculado sobre $3072\ \text{bits}$ (*little-endian*). |
| `808` | `4` | `Pre-calculated M'` | Constante escalar de Montgomery de $32\ \text{bits}$ derivada de $n$ para el registro `RSA_M_PRIME_REG`. |
| `812` | `384` | `RSA-PSS Signature` | Firma RSA-PSS de $3072\ \text{bits}$ (SHA-256, MGF1, sal de $32\ \text{B}$, sufijo `0xBC`). |
| `1196` | `4` | `CRC32` | Suma de verificación CRC-32 calculada sobre los $1196\ \text{bytes}$ precedentes (`0` a `1195`). |
| `1200` | `16` | `Zero padding` | Dieciséis bytes en `0x00` que completan la longitud fija de $1216\ \text{bytes}$ por bloque. |

¿Por qué el formato de firma almacena explícitamente $r$ (`384 B`) y $M'$ (`4 B`) junto con la clave pública $(n, e)$? La respuesta reside en la arquitectura hardware del acelerador RSA del ESP32-S3 (`0x6003_C000`; **F08**, Cap. 20, pp. 873–878). Para ejecutar la exponenciación modular $Z = X^e \bmod M$ sin divisiones multiprecisión costosas en tiempo de arranque, el periférico opera sobre palabras de base $b = 2^{32}$ ($n_w = 3072 / 32 = 96$ palabras de $32\ \text{bits}$, radical $R = b^{n_w} = 2^{3072}$) mediante multiplicación modular de Montgomery, exigiendo cargar previamente en `RSA_Z_MEM` y `RSA_M_PRIME_REG` (`0x0800`) las constantes [F08, Sección 20.3.1, p. 874]:

$$
r = R^2 \bmod M = 2^{6144} \bmod M, \qquad M' \cdot M + 1 \equiv 0 \pmod{2^{32}} \iff M' = \left(-M^{-1}\right) \bmod 2^{32}
\tag{5.6}
$$

donde:

- $M$ es el módulo público impar RSA de $3072\ \text{bits}$ (`n` en RFC 8017), adimensional;
- $R = 2^{3072}$ es el radical de Montgomery asociado a $96$ palabras de $32\ \text{bits}$, adimensional;
- $r \in [0,\ M - 1]$ es el factor de conversión al dominio de Montgomery de $384\ \text{bytes}$, adimensional;
- $M' \in [0,\ 2^{32} - 1]$ es la palabra de $32\ \text{bits}$ que anula el dígito menos significativo en cada reducción de Montgomery (dependiente únicamente de la palabra menos significativa $M_0 = M \bmod 2^{32}$), adimensional.

Combinando estas constantes precalculadas con las opciones hardware `SEARCH` ($\alpha = 16$ para $e = 2^{16} + 1$, en `RSA_SEARCH_POS_REG`) y `CONSTANT_TIME` desactivada para clave pública (`RSA_CONSTANT_TIME_REG = 0`), el tiempo de cómputo de una exponenciación RSA-3072 en el ESP32-S3 cae de $752{,}81\ \text{ms}$ a apenas **$2{,}33\ \text{ms}$** [F08, Tabla 20.3-1, p. 877]. Además, el resumen de clave pública de $32\ \text{bytes}$ que se quema en los bloques de *eFuse* (`BLOCK_KEY0`–`BLOCK_KEY5` con propósito `SECURE_BOOT_DIGEST0`, `1` o `2`, valores `9`, `10` y `11` de `EFUSE_KEY_PURPOSE_n`; **F08**, Tabla 5.3-2, p. 414) se calcula como el **SHA-256 exacto del tramo contiguo de $776\ \text{bytes}$ comprendido entre el desplazamiento `36` y el `812`** ($384 + 4 + 384 + 4 = 776\ \text{B}$), autenticando simultáneamente $n$, $e$, $r$ y $M'$ [F13, Sección *eFuse Usage*].

Sobre esta misma base criptográfica, ESP-IDF ofrece dos arquitecturas operativas cuyas garantías y compromisos se contrastan en la Tabla 5.2 [F11, Sección *Secure OTA Updates Without Secure Boot*; F13, Secciones *Secure Boot v2 Process*, *Secure Boot & Flash Encryption* y *Signed App Verification Without Hardware Secure Boot*].

**Tabla 5.2 — Comparativa arquitectónica entre *Secure Boot v2* por hardware y verificación de firmas OTA sin *Secure Boot* de hardware (según F11 y F13).**

| Atributo de seguridad y operación | Modo 1: *Secure Boot v2* por hardware (`CONFIG_SECURE_BOOT_V2_ENABLED`) | Modo 2: Aplicaciones firmadas sin *Secure Boot* HW (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`) |
|---|---|---|
| Raíz de confianza (*Root of Trust*) | Inmutable en máscara ROM + hasta $3$ *digests* SHA-256 en `BLOCK_KEYn` (`EFUSE_SECURE_BOOT_EN = 1`) | Clave pública embebida en el **primer bloque de firma** del binario actualmente en ejecución |
| Qué se verifica y cuándo | ROM verifica *bootloader* en cada arranque; *bootloader* verifica `app` en cada arranque; `app` verifica nueva imagen en cada OTA | **No verifica en el arranque** (arranque instantáneo); verifica la firma RSA-PSS únicamente al recibir una actualización OTA |
| Claves simultáneas y revocación | Hasta $3$ claves (`#0`, `#1`, `#2`) con revocación individual irreversible en `EFUSE_SECURE_BOOT_KEY_REVOKE0..2` | **Solo $1$ clave activa** (únicamente lee la posición 0 del bloque de firma e ignora firmas adicionales) |
| Protección frente a acceso físico a la Flash SPI | **Alta si se combina con *Flash Encryption* (`XTS-AES`)**; sin cifrado Flash es vulnerable a ataque TOCTOU (*Time-of-Check to Time-of-Use*) | **Nula**: un atacante con acceso físico SPI o modo descarga puede reescribir la Flash con código sin firmar |
| Protección del canal OTA remoto (TLS/HTTP comprometido) | Completa (rechaza cualquier imagen sin firma RSA-PSS válida antes de conmutar `otadata`) | Completa (impide inyección remota de firmware no firmado por la clave privada del fabricante) |
| Impacto en puertos e interfaces del SoC | Deshabilita pila USB-OTG en ROM (DFU/CDC), exige revocar ranuras de *digest* vacías y bloquea futuras protecciones de lectura `EFUSE_RD_DIS` | No quema *eFuses* de *Secure Boot* ni restringe interfaces ROM, facilitando retrabajo de laboratorio |

Dos advertencias críticas de **F13** resultan determinantes para evitar inutilizar lotes enteros (*permanent bricking*) en el Modo 1:

1. **Prohibición absoluta de proteger contra lectura (`RD_DIS`) el bloque del *digest* de clave pública:** a diferencia de las claves simétricas de cifrado Flash (`XTS_AES`) o `HMAC` —que sí deben protegerse contra lectura porque el hardware criptográfico las lee por bus privado—, el *digest* SHA-256 de *Secure Boot v2* es leído por software (ROM y *bootloader*). Si se activa el bit correspondiente de `EFUSE_RD_DIS` sobre ese bloque, el software lee $32\ \text{bytes}$ en cero, la comparación falla siempre y el chip aborta todo arranque de forma irreversible [F13, Secciones *eFuse Usage* y *Burning read-protected keys*]. Por ello, el *digest* debe tener **protección de escritura activada (`WR_DIS = 1`) y protección de lectura desactivada (`RD_DIS = 0`)**.
2. **Mitigación de TOCTOU mediante cifrado `XTS-AES`:** dado que el ESP32-S3 ejecuta código directamente desde la Flash externa a través de la caché (`ICache`/`DCache`), verificar la firma únicamente al arrancar permitiría a un atacante físico sustituir en caliente el contenido de la Flash después de la verificación (*Time-of-Check to Time-of-Use*). Activar conjuntamente el cifrado de memoria externa `XTS-AES` (IEEE Std 1619-2007, controlado por paridad impar de unos en los $3\ \text{bits}$ de `EFUSE_SPI_BOOT_CRYPT_CNT`; **F08**, Cap. 23, p. 913, y Reg. 5.14, p. 433) cierra este vector de ataque [F13, Sección *Secure Boot & Flash Encryption*].

---

## 5.3 Implementación práctica paso a paso

### 5.3.1 Flujo de generación de claves, firma fuera de línea y configuración de producción

En un entorno industrial, las claves privadas RSA-3072 nunca residen en las estaciones de los desarrolladores ni en contenedores efímeros de integración continua, sino en un servidor de firma aislado o módulo de seguridad hardware (HSM) con fuente de entropía auditada [F13, Secciones *Generating Secure Boot Signing Key* y *Remote Signing of Images*]:

1. **Generación de tres pares de claves RSA-3072 independientes (`#0` operativa, `#1` y `#2` en custodia fría para rotación ante incidentes):**
   ```bash
   # Generación con OpenSSL conforme a F13 (RSA 3072 bits)
   openssl genrsa -out sbv2_key0_prod.pem 3072
   openssl genrsa -out sbv2_key1_backup.pem 3072
   openssl genrsa -out sbv2_key2_disaster.pem 3072
   ```
2. **Configuración endurecida de `sdkconfig.defaults` (construyendo sobre la tabla de `0x11000` del Capítulo 4):**
   ```yaml
   # Watchdogs y Rollback determinista (F11, F12, F20)
   CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y
   CONFIG_ESP_TASK_WDT_EN=y
   CONFIG_ESP_TASK_WDT_INIT=y
   CONFIG_ESP_TASK_WDT_TIMEOUT_S=10
   CONFIG_ESP_TASK_WDT_PANIC=y

   # Anti-rollback sobre campo de 16 bits en BLOCK0 (F11)
   CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK=y
   CONFIG_BOOTLOADER_APP_SEC_VER_SIZE_EFUSE_FIELD=16
   CONFIG_BOOTLOADER_APP_SECURE_VERSION=1

   # Secure Boot v2 con firma remota fuera de la máquina de compilación (F13)
   CONFIG_SECURE_BOOT=y
   CONFIG_SECURE_BOOT_V2_ENABLED=y
   CONFIG_SECURE_BOOT_BUILD_SIGNED_BINARIES=n
   CONFIG_SECURE_ROM_DL_MODE_ENABLED=y
   ```
3. **Firma múltiple del cargador de arranque en fábrica y firma simple de cada aplicación OTA:** dado que el cargador de arranque de segunda etapa no se actualiza por OTA segura, debe firmarse antes del aprovisionamiento con **las tres claves** (`#0`, `#1`, `#2`) para permitir futuras revocaciones en campo, mientras que cada aplicación OTA se firma con **una única clave activa** (`#0`) [F13, Secciones *Key Management* y *Multiple Keys*]:
   ```bash
   # 1) Firmar el bootloader con las tres claves (hasta 3 bloques en el sector de 4 KiB)
   idf.py secure-sign-data -k sbv2_key0_prod.pem -o bootloader_s1.bin build/bootloader/bootloader.bin
   idf.py secure-sign-data -k sbv2_key1_backup.pem --append-signatures -o bootloader_s2.bin bootloader_s1.bin
   idf.py secure-sign-data -k sbv2_key2_disaster.pem --append-signatures -o bootloader_signed_all.bin bootloader_s2.bin

   # 2) Firmar la imagen de aplicación OTA únicamente con la clave activa (#0) y verificarla
   idf.py secure-sign-data -k sbv2_key0_prod.pem -o app_ota_signed.bin build/app.bin
   idf.py secure-verify-signature --keyfile sbv2_key0_prod.pem app_ota_signed.bin
   ```

### 5.3.2 Implementación en C (ESP-IDF) de filtrado temprano *anti-rollback*, auditoría de *eFuses* y revocación conservadora

El siguiente módulo en C implementa las tres operaciones críticas de seguridad OTA en tiempo de ejecución: (1) inspección directa de los registros de solo lectura del controlador `EFUSE` (`0x6000_7000`) verificados en **F08** para telemetría de seguridad; (2) rechazo temprano del flujo de descarga en el primer paquete recibido mediante `esp_efuse_check_secure_version()` antes de borrar un solo sector Flash (**F11**); y (3) protocolo seguro de revocación conservadora de una clave comprometida *únicamente después* de confirmar el estado `ESP_OTA_IMG_VALID` (**F11**, **F13**).

**Suposiciones explícitas y modos de fallo del fragmento de firmware:**
- Emplea las direcciones físicas verificadas en **F08** (Cap. 4, Tabla 4.3-3, p. 408, y Cap. 5, pp. 423–436): `EFUSE_RD_REPEAT_DATA1_REG` (`0x6000_7034`), `EFUSE_RD_REPEAT_DATA2_REG` (`0x6000_7038`) y `EFUSE_RD_REPEAT_DATA3_REG` (`0x6000_703C`).
- **Advertencia crítica sobre revocación:** `esp_ota_revoke_secure_boot_public_key()` quema permanentemente `EFUSE_SECURE_BOOT_KEY_REVOKEx`. Jamás debe invocarse mientras la aplicación esté en `ESP_OTA_IMG_PENDING_VERIFY` ni si la tensión `VDD3P3_CPU` excede $3{,}3\ \text{V}$ [F07, Tabla 5-2, Nota 3; F11, referencia de `esp_ota_revoke_secure_boot_public_key()`].

```c
/* Auditoría de seguridad eFuse, filtro temprano anti-rollback y revocación de clave (Cap. 5).
 * Fuentes: ESP32-S3 Datasheet (F07), TRM v1.8 Cap. 5 (F08), OTA (F11) y Secure Boot v2 (F13).
 */
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include "esp_err.h"
#include "esp_log.h"
#include "esp_ota_ops.h"
#include "esp_app_format.h"
#include "esp_efuse.h"

/* Base del controlador eFuse y registros de lectura BLOCK0 (F08, pp. 408, 423, 433-436) */
#define S3_EFUSE_BASE_ADDR                 0x60007000UL
#define S3_EFUSE_RD_REPEAT_DATA1_REG       (*(volatile const uint32_t *)(S3_EFUSE_BASE_ADDR + 0x0034UL))
#define S3_EFUSE_RD_REPEAT_DATA2_REG       (*(volatile const uint32_t *)(S3_EFUSE_BASE_ADDR + 0x0038UL))
#define S3_EFUSE_RD_REPEAT_DATA3_REG       (*(volatile const uint32_t *)(S3_EFUSE_BASE_ADDR + 0x003CUL))

typedef struct {
    bool     secure_boot_en;
    bool     aggressive_revoke_en;
    bool     flash_crypt_enabled;
    bool     key_revoked[3];
    uint8_t  secure_version_level;
    uint16_t secure_version_raw_bitmap;
} s3_security_posture_t;

static const char *TAG = "SEC_OTA";

static uint8_t popcount_u32(uint32_t v)
{
    uint8_t c = 0U;
    while (v != 0U) {
        v &= (v - 1U);
        ++c;
    }
    return c;
}

void s3_read_hardware_security_posture(s3_security_posture_t *out)
{
    if (out == NULL) {
        return;
    }
    const uint32_t rpt1 = S3_EFUSE_RD_REPEAT_DATA1_REG;
    const uint32_t rpt2 = S3_EFUSE_RD_REPEAT_DATA2_REG;
    const uint32_t rpt3 = S3_EFUSE_RD_REPEAT_DATA3_REG;

    /* F08 Reg. 5.14 (p. 433): bits [20:18] SPI_BOOT_CRYPT_CNT (impar = activo), [23:21] REVOKE2..0 */
    const uint32_t crypt_cnt   = (rpt1 >> 18) & 0x07UL;
    out->flash_crypt_enabled   = (popcount_u32(crypt_cnt) & 0x01U) != 0U;
    out->key_revoked[0]        = ((rpt1 >> 21) & 0x01UL) != 0U;
    out->key_revoked[1]        = ((rpt1 >> 22) & 0x01UL) != 0U;
    out->key_revoked[2]        = ((rpt1 >> 23) & 0x01UL) != 0U;

    /* F08 Reg. 5.15 (p. 434): bit 20 SECURE_BOOT_EN, bit 21 SECURE_BOOT_AGGRESSIVE_REVOKE */
    out->secure_boot_en        = ((rpt2 >> 20) & 0x01UL) != 0U;
    out->aggressive_revoke_en  = ((rpt2 >> 21) & 0x01UL) != 0U;

    /* F08 Reg. 5.16 (p. 435): bits [29:14] EFUSE_SECURE_VERSION (16 bits, Ec. 5.2) */
    out->secure_version_raw_bitmap = (uint16_t)((rpt3 >> 14) & 0xFFFFUL);
    out->secure_version_level      = popcount_u32(out->secure_version_raw_bitmap);

    ESP_LOGI(TAG, "SBv2=%d FlashEnc=%d AggrRev=%d | Revoke=[%d,%d,%d] | SecVer=%u (0x%04X)",
             out->secure_boot_en, out->flash_crypt_enabled, out->aggressive_revoke_en,
             out->key_revoked[0], out->key_revoked[1], out->key_revoked[2],
             out->secure_version_level, out->secure_version_raw_bitmap);
}

/* Valida el primer fragmento descargado ANTES de llamar a esp_ota_begin() (F11) */
esp_err_t s3_preflight_check_first_ota_chunk(const uint8_t *chunk, size_t chunk_len,
                                             esp_app_desc_t *out_new_desc)
{
    const size_t min_hdr_bytes = sizeof(esp_image_header_t)
                               + sizeof(esp_image_segment_header_t)
                               + sizeof(esp_app_desc_t);

    if ((chunk == NULL) || (out_new_desc == NULL) || (chunk_len < min_hdr_bytes)) {
        return ESP_ERR_INVALID_SIZE;
    }

    const size_t desc_offset = sizeof(esp_image_header_t) + sizeof(esp_image_segment_header_t);
    memcpy(out_new_desc, chunk + desc_offset, sizeof(esp_app_desc_t));

    if (!esp_efuse_check_secure_version(out_new_desc->secure_version)) {
        ESP_LOGE(TAG, "ATAQUE DE DEGRADACION BLOQUEADO: secure_version entrante (%lu) "
                      "inferior al eFuse del chip",
                 (unsigned long)out_new_desc->secure_version);
        return ESP_ERR_OTA_SMALL_SEC_VER;
    }

    ESP_LOGI(TAG, "Cabecera OTA aceptada: ver='%s', secure_version=%lu",
             out_new_desc->version, (unsigned long)out_new_desc->secure_version);
    return ESP_OK;
}

/* Revocación conservadora segura tras migración OTA confirmada a nueva clave (F11, F13) */
esp_err_t s3_conservative_revoke_old_key_if_confirmed(
    esp_ota_secure_boot_public_key_index_t compromised_idx)
{
    const esp_partition_t *running = esp_ota_get_running_partition();
    if (running == NULL) {
        return ESP_FAIL;
    }

    esp_ota_img_states_t state = ESP_OTA_IMG_UNDEFINED;
    esp_err_t err = esp_ota_get_state_partition(running, &state);
    if ((err != ESP_OK) || (state != ESP_OTA_IMG_VALID)) {
        ESP_LOGE(TAG, "PROHIBIDO revocar clave #%d: la app actual no esta en ESP_OTA_IMG_VALID",
                 (int)compromised_idx);
        return ESP_ERR_INVALID_STATE;
    }

    ESP_LOGW(TAG, "Revocando permanentemente en eFuse el digest de clave publica #%d...",
             (int)compromised_idx);
    return esp_ota_revoke_secure_boot_public_key(compromised_idx);
}
```

### 5.3.3 Inspector binario de bloques de firma RSA-3072 y calculadora Montgomery en Python

La siguiente herramienta en Python 3 (biblioteca estándar pura, ejecutable con `python3 -I -W error`) implementa las ecuaciones (5.1) a (5.6): calcula las constantes hardware de Montgomery ($r$ y $M'$) para cualquier módulo RSA-3072, empaqueta e inspecciona sectores de firma binarios reales conforme a la Tabla 5.1 (**F13**) y extrae el *digest* SHA-256 exacto de $776\ \text{bytes}$ que se programa en `BLOCK_KEY0`–`BLOCK_KEY5`.

```python
"""Inspector de bloques de firma Secure Boot v2 (RSA-3072) y constantes Montgomery (Cap. 5)."""
import hashlib
import struct
import zlib

MMU_PAGE_BYTES = 65_536
SIG_SECTOR_BYTES = 4096
SIG_BLOCK_BYTES = 1216
SBV2_MAGIC = 0xE7
SBV2_VERSION = 0x02


def rwdt_stage0_timeout_s(stg0_hold, efuse_wdt_delay_sel, f_rtc_slow_hz=136_000.0):
    """Ec. 5.1: tiempo de expiración de la etapa 0 del RWDT (F08, p. 676)."""
    if efuse_wdt_delay_sel not in (0, 1, 2, 3):
        raise ValueError("EFUSE_WDT_DELAY_SEL debe pertenecer a {0, 1, 2, 3}.")
    ciclos = int(stg0_hold) << (efuse_wdt_delay_sel + 1)
    return ciclos / float(f_rtc_slow_hz)


def decode_efuse_secure_version(bitmap_u16, field_width=16):
    """Ec. 5.2: decodifica versión monotónica unaria en EFUSE_SECURE_VERSION."""
    mask = (1 << field_width) - 1
    return bin(bitmap_u16 & mask).count("1")


def montgomery_params_rsa3072(modulus_int):
    """Ec. 5.6: calcula r = 2^6144 mod M y M' tal que (M' * M + 1) mod 2^32 == 0 (F08, p. 874)."""
    if modulus_int % 2 == 0 or modulus_int.bit_length() != 3072:
        raise ValueError("El módulo RSA debe ser un entero impar de exactamente 3072 bits.")
    b_word = 1 << 32
    r_val = pow(1 << 3072, 2, modulus_int)
    m_prime = (-pow(modulus_int, -1, b_word)) % b_word
    return r_val, m_prime


def geometry_signed_app(unsigned_len_bytes):
    """Ec. 5.5: devuelve (padded_len, pad_bytes, total_signed_len)."""
    padded = ((unsigned_len_bytes + MMU_PAGE_BYTES - 1) // MMU_PAGE_BYTES) * MMU_PAGE_BYTES
    return padded, padded - unsigned_len_bytes, padded + SIG_SECTOR_BYTES


def inspect_sbv2_signature_sector(sector_4kb_bytes, image_padded_bytes=None):
    """Analiza hasta 3 bloques de firma de 1216 B dentro de un sector de 4 KiB (Tabla 5.1, F13)."""
    if len(sector_4kb_bytes) != SIG_SECTOR_BYTES:
        raise ValueError("El sector de firma debe medir exactamente 4096 bytes.")

    img_sha = hashlib.sha256(image_padded_bytes).digest() if image_padded_bytes is not None else None
    bloques = []

    for idx in range(3):
        off = idx * SIG_BLOCK_BYTES
        raw = sector_4kb_bytes[off : off + SIG_BLOCK_BYTES]
        if raw == b"\xFF" * SIG_BLOCK_BYTES:
            break

        magic, ver, rsv = struct.unpack_from("<BBH", raw, 0)
        crc_leido = struct.unpack_from("<I", raw, 1196)[0]
        crc_calc = zlib.crc32(raw[:1196]) & 0xFFFFFFFF
        zero_tail_ok = (raw[1200:1216] == b"\x00" * 16)

        if magic != SBV2_MAGIC or ver != SBV2_VERSION or rsv != 0 or crc_leido != crc_calc or not zero_tail_ok:
            raise ValueError(f"Bloque #{idx} estructuralmente inválido (magic/version/CRC32/padding).")

        sha_bloque = raw[4:36]
        if img_sha is not None and sha_bloque != img_sha:
            raise ValueError(f"Bloque #{idx}: el SHA-256 de imagen no coincide con el binario.")

        n_int = int.from_bytes(raw[36:420], "little")
        e_int = struct.unpack_from("<I", raw, 420)[0]
        r_int = int.from_bytes(raw[424:808], "little")
        mp_int = struct.unpack_from("<I", raw, 808)[0]
        r_esp, mp_esp = montgomery_params_rsa3072(n_int)
        if r_int != r_esp or mp_int != mp_esp:
            raise ValueError(f"Bloque #{idx}: constantes Montgomery r o M' inconsistentes con n.")

        # Digest de 32 B almacenado en BLOCK_KEYn: SHA-256 de bytes [36:812] (776 B, F13)
        efuse_digest = hashlib.sha256(raw[36:812]).hexdigest()
        bloques.append({"index": idx, "exponent": e_int, "m_prime": mp_int, "efuse_digest": efuse_digest})

    cola_448 = sector_4kb_bytes[3 * SIG_BLOCK_BYTES :]
    if cola_448 != b"\xFF" * (SIG_SECTOR_BYTES - 3 * SIG_BLOCK_BYTES):
        raise ValueError("Los 448 bytes finales del sector de firma deben permanecer en 0xFF (F13).")
    return bloques
```

### 5.3.4 Erratas y discrepancias detectadas en las fuentes primarias

1. **Contradicción literal sobre la lectura de Flash bajo `EFUSE_ENABLE_SECURITY_DOWNLOAD` en el TRM (F08, Sección 8.2, p. 536):**
   - Al describir `EFUSE_ENABLE_SECURITY_DOWNLOAD`, la primera oración en la p. 536 de **F08** afirma: «the secure download mode is enabled, allowing **reading**, writing, and erasing plaintext flash».
   - Apenas tres frases después, dentro del mismo párrafo, el manual se contradice: «For example, writing to flash is allowed, **but reading is not**. To read flash, please switch to SPI Boot mode and enable the bootloader».
   - **Criterio adoptado:** en modo *Secure Download* (`CONFIG_SECURE_ROM_DL_MODE_ENABLED`), `esptool` únicamente tiene permitido escribir a la Flash, bloqueándose los comandos de lectura directa de memoria y acceso a registros para impedir la extracción de credenciales o claves.

2. **Alcance de esquemas de firma en el ESP32-S3 frente a resúmenes generales de *Secure Boot v2* (F07, p. 48; F08, Cap. 20; F13):**
   - Aunque las presentaciones multi-arquitectura de ESP-IDF agrupan bajo la denominación *Secure Boot v2* tanto a RSA-PSS 3072 como a ECDSA (curvas P-256 / P-192 empleadas en SoCs RISC-V posteriores), tanto **F07** (Sección 4.1.4.4, p. 48) como **F08** (Parte IV) y **F13** (*Secure Boot v2 — ESP32-S3*) confirman que el silicio del ESP32-S3 carece de periférico ECC y soporta en hardware y ROM **exclusivamente RSA-PSS 3072**. En caso de requerir verificación puramente por software de firmas ECDSA P-256 sobre un ESP32-S3 sin *Secure Boot* de hardware, queda marcado `[VERIFICAR EN FUENTE: soporte de esquema ECDSA P-256 en software MbedTLS bajo CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT para objetivo esp32s3 en ESP-IDF v6.1.1]`.

3. **Notación ambigua del inverso modular $M^{-1}$ en el capítulo del acelerador RSA del TRM (F08, Sección 20.3.1, p. 874):**
   - En la p. 874 de **F08** se escribe el sistema $M^{-1} \times M + 1 = R \times R^{-1}$ seguido de $M' = M^{-1} \bmod b$ (con $b = 2^{32}$). Si un lector interpreta $M^{-1} \bmod 2^{32}$ en su acepción aritmética estándar (el entero $u$ tal que $u \cdot M \equiv +1 \pmod{2^{32}}$), cargará el valor erróneo en `RSA_M_PRIME_REG`. Reduciendo la primera igualdad módulo $b = 2^{32}$ (dado que $2^{32}$ divide a $R = 2^{3072}$) se obtiene $M' \cdot M + 1 \equiv 0 \pmod{2^{32}}$, es decir, $M' \equiv -M_{\text{inv}} \pmod{2^{32}}$, tal como se corrigió explícitamente en la Ec. (5.6).

---

## 5.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 5.3 — Matriz de decisiones criptográficas y de *anti-rollback*, modos de fallo e ingeniería de mitigación.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| *Task Watchdog* durante ventana OTA | Dejar `CONFIG_ESP_TASK_WDT_PANIC=n` (valor por defecto de ESP-IDF) confiando en que el `TWDT` reiniciará una tarea bloqueada | Ante un interbloqueo (*deadlock*) en `ESP_OTA_IMG_PENDING_VERIFY`, el SoC imprime una traza y sigue colgado sin reiniciar nunca; el *rollback* jamás ocurre (F20) | Forzar `CONFIG_ESP_TASK_WDT_PANIC=y` en producción y validar tiempos de recuperación sin depurador OpenOCD conectado (F20) |
| Protección de lectura en *eFuses* de claves | Activar el bit `EFUSE_RD_DIS` sobre todos los bloques `BLOCK4`–`BLOCK9` por «máxima confidencialidad», incluido el *digest* de *Secure Boot v2* | La ROM y el *bootloader* leen el *digest* público como $32\ \text{bytes}$ de ceros; ninguna firma verifica y el dispositivo queda inutilizado irreversiblemente (F13) | Activar `RD_DIS = 1` exclusivamente en claves secretas de hardware (`XTS_AES`, `HMAC`), manteniendo `RD_DIS = 0` y `WR_DIS = 1` en `SECURE_BOOT_DIGEST0..2` (F13) |
| Gestión del presupuesto de `EFUSE_SECURE_VERSION` | Incrementar `CONFIG_BOOTLOADER_APP_SECURE_VERSION` en cada versión funcional mensual del firmware | En apenas $16$ lanzamientos se agotan los $16\ \text{bits}$ físicos de `EFUSE_SECURE_VERSION` en `BLOCK0`, imposibilitando futuros incrementos *anti-rollback* (F11) | Desacoplar la versión semántica (`app_desc.version`) de `secure_version`, reservando este último exclusivamente para vulnerabilidades de seguridad confirmadas (F11) |
| Orden de revocación de clave pública comprometida | Activar `EFUSE_SECURE_BOOT_AGGRESSIVE_REVOKE` en una flota expuesta a tramas corruptas o llamar a `esp_ota_revoke_secure_boot_public_key()` antes de confirmar `VALID` | Un fallo de verificación o un *rollback* posterior deja al nodo sin clave válida para verificar el *bootloader* o la aplicación previa, causando bloqueo total (F11, F13) | Emplear revocación conservadora: firmar el *bootloader* en fábrica con las $3$ claves, migrar primero la app a la clave `#N`, confirmar `ESP_OTA_IMG_VALID` y solo entonces revocar `#N-1` (F13) |
| *Secure Boot v2* sin cifrado de memoria externa | Habilitar `CONFIG_SECURE_BOOT_V2_ENABLED` dejando la Flash externa en texto plano | Un atacante con acceso a las patas SPI del módulo lee la propiedad intelectual y puede ejecutar un ataque TOCTOU sustituyendo bloques tras el arranque (F13) | Acoplar *Secure Boot v2* con cifrado automático `XTS-AES` (`EFUSE_SPI_BOOT_CRYPT_CNT` impar) y modo *Secure Download* o deshabilitación de descarga (F08, F13) |
| Aprovisionamiento de aplicación inicial en Modo 2 | Habilitar `CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT` y grabar por cable en fábrica un binario sin firmar | Al arrancar, el firmware comprueba su propio primer bloque de firma; al no hallarlo, aborta su ejecución e impide cualquier actualización OTA ulterior (F13) | Auditar en el banco de fin de línea con `espsecure signature-info-v2` que el binario inicial lleve exactamente un bloque de firma válido en la posición 0 (F13) |

---

## 5.5 Caso de estudio cuantitativo: rotación criptográfica de emergencia y actualización *anti-rollback* en una flota de 250 nodos

### Planteamiento del problema

Transcurridos $3$ años de operación de la flota de $N_{\text{nodos}} = 250$ estaciones agroindustriales diseñadas con la tabla de particiones de $8\ \text{MiB}$ del Capítulo 4 (sobre un horizonte de servicio de $12\ \text{años}$), todas las unidades cuentan con *Secure Boot v2* y cifrado `XTS-AES` habilitados desde fábrica: su *bootloader* de segunda etapa fue firmado con tres claves independientes (`Key #0` operativa, `Key #1` y `Key #2` custodiadas fuera de línea), sus tres *digests* SHA-256 están grabados en `BLOCK4`, `BLOCK5` y `BLOCK6` (`KEY_PURPOSE = 9, 10, 11`), y el campo `EFUSE_SECURE_VERSION` de $16\ \text{bits}$ se encuentra en el nivel $v_{\text{efuse}} = 3$ (mapa de bits `0x0007`).

Una auditoría de ciberseguridad descubre simultáneamente dos incidentes graves: (a) el servidor de compilación donde residía `Key #0` sufrió una intrusión que expuso dicha clave privada, y (b) el firmware actual (con `secure_version = 3`) padece una vulnerabilidad crítica en el analizador de paquetes que permitiría ejecución remota si un atacante en la red local inyectase una actualización maliciosa firmada con la `Key #0` robada o forzase una degradación. El nuevo firmware parcheado (`v3.4.0-sec`, con `secure_version = 4`) mide sin firmar $L_{\text{unsigned}} = 1\,482\,112\ \text{B}$ ($1447{,}375\ \text{KiB}$) y los nodos emplean un enlace inalámbrico rural donde el primer fragmento HTTP/TLS leído en memoria mide $1024\ \text{B}$.

Se pide: (1) calcular las dimensiones exactas de la imagen firmada con `Key #1` y su cabida en las ranuras de $3\ \text{MiB}$; (2) determinar la secuencia exacta de estados, mapa hexadecimal de `EFUSE_SECURE_VERSION` y revocación de `Key #0` para garantizar cero nodos inutilizados incluso si ocurre un corte eléctrico a mitad de transición; (3) cuantificar la sobrecarga temporal en el arranque de las dos verificaciones RSA-3072 con y sin aceleración hardware; y (4) calcular el tráfico y los borrados Flash ahorrados por `s3_preflight_check_first_ota_chunk()` ante un intento posterior de reinyectar un binario antiguo con `secure_version = 3`.

### Resolución paso a paso

#### Paso 1 — Geometría exacta de la imagen firmada con `Key #1`

Aplicando la Ec. (5.5) con $L_{\text{unsigned}} = 1\,482\,112\ \text{B}$:

$$
L_{\text{padded}} = 65\,536 \cdot \left\lceil \frac{1\,482\,112}{65\,536} \right\rceil = 65\,536 \times 23 = \mathbf{1\,507\,328\ \text{B}}\ (1472\ \text{KiB})
$$

El relleno seguro añade $1\,507\,328 - 1\,482\,112 = \mathbf{25\,216\ \text{B}}$ ($24{,}625\ \text{KiB}$). Al anexar el sector de firma de $4096\ \text{B}$ (que contiene un único bloque de $1216\ \text{B}$ firmado exclusivamente con `Key #1` y $2880\ \text{B}$ en `0xFF`), el archivo final mide:

$$
L_{\text{signed}} = 1\,507\,328 + 4096 = \mathbf{1\,511\,424\ \text{B}}\ (1476\ \text{KiB} \approx 1{,}4414\ \text{MiB})
$$

Frente a la ranura de $3\,145\,728\ \text{B}$ ($3072\ \text{KiB}$), restan libres $1\,634\,304\ \text{B}$ ($1596\ \text{KiB}$).

#### Paso 2 — Coreografía atómica de migración de clave e incremento *anti-rollback*

1. **Descarga y verificación contra eFuse `#1`:** el nodo activo (firmado con `Key #0`, $v_{\text{efuse}} = 3$) descarga `app_ota_signed.bin` (firmada con `Key #1`, $v_{\text{app}} = 4$). En `esp_ota_end()`, la verificación halla que el *digest* de `Key #1` coincide con `BLOCK5` (`SECURE_BOOT_DIGEST1`, aún no revocado) y valida la firma RSA-PSS. `esp_ota_set_boot_partition()` comprueba $4 \ge 3$ y fija `ESP_OTA_IMG_NEW`.
2. **Primer arranque protegido contra corte eléctrico:** tras `esp_restart()`, la ROM verifica el *bootloader* usando la primera firma no revocada (`Key #0`) y el *bootloader* verifica la nueva aplicación usando `Key #1`, cambiando `otadata` a `ESP_OTA_IMG_PENDING_VERIFY` **sin tocar aún ningún *eFuse***. Si en este instante cae la energía o falla el bus I2C, el nodo hace *rollback* limpio a la imagen anterior (`Key #0`, $v = 3$), porque `Key #0` aún no ha sido revocada y $v_{\text{efuse}}$ sigue valiendo $3$.
3. **Consolidación irreversible en dos pasos ordenados:** superado el *health check* de $350\ \text{ms}$:
   - Primero se ejecuta `esp_ota_mark_app_valid_cancel_rollback()`: el estado pasa a `ESP_OTA_IMG_VALID` y se quema el cuarto bit de `EFUSE_SECURE_VERSION`, pasando de `0x0007` ($v_{\text{efuse}} = 3$) a **`0x000F` ($v_{\text{efuse}} = 4$)**. Quedan $16 - 4 = \mathbf{12\ \text{incrementos}}$ disponibles para los $9\ \text{años}$ restantes de vida útil ($1{,}33$ parches críticos/año).
   - Segundo, tras comprobar que la partición activa ya está en `ESP_OTA_IMG_VALID` y que el *bootloader* primario posee firma válida con `Key #1`, `s3_conservative_revoke_old_key_if_confirmed(SECURE_BOOT_PUBLIC_KEY_INDEX_0)` quema `EFUSE_SECURE_BOOT_KEY_REVOKE0 = 1`. Desde ese instante, cualquier binario firmado con la `Key #0` filtrada es rechazado por silicio tanto en ROM como en OTA, mientras `Key #1` opera como clave activa y `Key #2` permanece intacta de reserva.

#### Paso 3 — Sobrecarga temporal en arranque y rechazo temprano de ataques de repetición

- **Tiempo de exponenciación RSA-3072 en el arranque:** en cada encendido ocurren dos verificaciones RSA-3072 (ROM $\to$ *bootloader* y *bootloader* $\to$ `app`). Según la Tabla 20.3-1 de **F08** (p. 877), sin opciones de aceleración consumirían $2 \times 752{,}81\ \text{ms} = 1505{,}62\ \text{ms}$, pero con `SEARCH` ($\alpha = 16$) y `CONSTANT_TIME` activas se reducen a $2 \times 2{,}33\ \text{ms} = \mathbf{4{,}66\ \text{ms}}$ (un ahorro de **$1500{,}96\ \text{ms}$** por cada ciclo de despertar desde sueño profundo).
- **Ahorro por rechazo temprano en el primer paquete:** si el atacante intenta posteriormente servir una imagen antigua con `secure_version = 3` ($1\,511\,424\ \text{B}$), `s3_preflight_check_first_ota_chunk()` la detecta al inspeccionar el primer bloque de $1024\ \text{B}$ (`esp_efuse_check_secure_version(3) == false` frente a $v_{\text{efuse}} = 4$), abortando la conexión tras solo $1\ \text{KiB}$: ahorra **$1\,510\,400\ \text{B}$ ($99{,}93\ \%$ del tráfico)** y evita el borrado inútil de **$369$ sectores Flash de $4\ \text{KiB}$** en cada intento bloqueado.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 5.5: rotación conservadora Key #0 -> Key #1 y anti-rollback v=3 -> v=4."""

MMU_PAGE = 65_536
SIG_SECTOR = 4096

# Paso 1: geometría de la imagen parcheada v3.4.0-sec
l_unsigned = 1_482_112
l_padded = ((l_unsigned + MMU_PAGE - 1) // MMU_PAGE) * MMU_PAGE
pad_bytes = l_padded - l_unsigned
l_signed = l_padded + SIG_SECTOR
free_in_slot = 0x300000 - l_signed
print(f"L_padded={l_padded} B (pad={pad_bytes} B) | L_signed={l_signed} B | Libre en 3 MiB={free_in_slot} B")

# Paso 2: evolución del bitmap EFUSE_SECURE_VERSION (16 bits)
v_prev, v_new, w_max = 3, 4, 16
bm_prev = (1 << v_prev) - 1
bm_new = (1 << v_new) - 1
restantes = w_max - v_new
print(f"EFUSE_SECURE_VERSION: 0x{bm_prev:04X} (v={v_prev}) -> 0x{bm_new:04X} (v={v_new}) | Restantes={restantes} saltos")

# Paso 3: aceleración RSA-3072 (F08 Tabla 20.3-1) y ahorro por rechazo en primer bloque de 1024 B
t_no_acc_ms = 2 * 752.81
t_acc_ms = 2 * 2.33
chunk_inicial = 1024
bytes_ahorrados = l_signed - chunk_inicial
sectores_evitados = l_signed // 4096
print(f"2x RSA-3072: {t_no_acc_ms:.2f} ms -> {t_acc_ms:.2f} ms (ahorro {t_no_acc_ms - t_acc_ms:.2f} ms)")
print(f"Filtro en 1 KiB: ahorra {bytes_ahorrados} B ({bytes_ahorrados/l_signed*100:.2f} %) y {sectores_evitados} sectores")
```

---

## 5.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de seguridad

**A1.** Durante una prueba de laboratorio, un ingeniero deja conectado el adaptador JTAG con OpenOCD en pausa previa sobre un *breakpoint*, reanuda la ejecución e induce un bucle infinito `while(1){}` en una tarea suscrita al `TWDT` mientras la partición está en `ESP_OTA_IMG_PENDING_VERIFY` (con `CONFIG_ESP_TASK_WDT_PANIC=y`). Transcurren varios minutos sin que ocurra pánico ni *rollback*. Explique la causa exacta según **F20**.

*Criterio de verificación:* Según **F20** (Sección *JTAG & Watchdogs*), cada vez que OpenOCD alcanza un *breakpoint* detiene los núcleos y **deshabilita los temporizadores hardware de `IWDT` (`MWDT1`) y `TWDT` (`MWDT0`), sin volver a habilitarlos al salir del punto de interrupción**. Por tanto, durante el resto de esa sesión de depuración ambos *watchdogs* permanecen inactivos; para validar el disparo real y el *rollback* debe desconectarse OpenOCD y aplicar un reinicio limpio.

**A2.** Un nodo autónomo alimentado por batería despierta tras una actualización OTA en estado `ESP_OTA_IMG_PENDING_VERIFY`, mide correctamente sus sensores, pero debido a una rama condicional de ahorro energético invoca `esp_deep_sleep_start()` antes de llamar a `esp_ota_mark_app_valid_cancel_rollback()`. Describa qué sucede exactamente al expirar el temporizador de sueño profundo.

*Criterio de verificación:* El despertar de *Deep-sleep* genera un *Core Reset* (código `0x05`; **F08**, Tabla 7.1-1, p. 528) que ejecuta de nuevo el *bootloader* de segunda etapa. Al inspeccionar `otadata`, el *bootloader* detecta que la partición seleccionada sigue en `ESP_OTA_IMG_PENDING_VERIFY` (interpretándolo como un reinicio sin confirmación), la sobreescribe inmediatamente a `ESP_OTA_IMG_ABORTED` y ejecuta un *rollback* forzoso hacia la versión anterior (F11, Sección *Rollback Process*).

**A3.** Un equipo comercial desea utilizar el Modo 2 (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`) para ahorrarse la gestión de *eFuses* en fábrica, pero exige como requisito contractual: (a) poder rotar entre tres claves públicas de respaldo si una clave privada se filtra, e (b) impedir que alguien con el nodo desmontado extraiga la Flash SPI y grabe un firmware modificado. Evalúe si el Modo 2 satisface ambos requisitos.

*Criterio de verificación:* Incumple ambos requisitos según **F13** (Sección *Signed App Verification Without Hardware Secure Boot*): (a) a diferencia de *Secure Boot v2* por hardware, este modo **solo verifica el bloque de firma ubicado en la primera posición** de la aplicación en ejecución e ignora cualquier firma adicional adjunta, por lo que no admite múltiples claves públicas de confianza; y (b) al no quemar `EFUSE_SECURE_BOOT_EN`, la ROM y el *bootloader* no verifican firmas al arrancar, careciendo de toda protección frente a un atacante con acceso de escritura a la memoria Flash. Debe usarse obligatoriamente *Secure Boot v2* por hardware más cifrado `XTS-AES`.

**A4.** Explique por qué tras confirmar exitosamente una actualización que incrementa `secure_version` de $2$ a $3$ (con `CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK=y`), la función `esp_ota_check_rollback_is_possible()` pasa inmediatamente de devolver `true` a devolver `false`.

*Criterio de verificación:* Conforme a **F11** (descripción de `esp_ota_check_rollback_is_possible()` y *Anti-rollback*), al invocarse `esp_ota_mark_app_valid_cancel_rollback()` el chip actualiza `EFUSE_SECURE_VERSION` al nivel $v_{\text{efuse}} = 3$. La partición pasiva contiene todavía la aplicación anterior con $v_{\text{app}} = 2 < v_{\text{efuse}}$, incumpliendo la condición $v_{\text{app}} \ge v_{\text{efuse}}$ de la Ec. (5.3). Por tanto, ya no existe ninguna otra ranura legalmente arrancable en la Flash hasta que llegue una futura actualización con $v_{\text{app}} \ge 3$.

**A5.** En la línea de aprovisionamiento se decide elevar la fuente de banco a $3{,}50\ \text{V}$ (dentro del rango recomendado general de $3{,}0$ a $3{,}6\ \text{V}$ del ESP32-S3) para compensar la resistencia de las agujas de contacto (*pogo pins*) mientras el *bootloader* habilita por primera vez *Secure Boot v2* y *Flash Encryption*. Identifique la violación normativa cometida según **F07**.

*Criterio de verificación:* En el primer arranque que habilita *Secure Boot v2* y *Flash Encryption*, el *bootloader* programa múltiples bloques de *eFuses* (`BLOCK0` y `BLOCK_KEYn`). La Nota 3 de la Tabla 5-2 de **F07** (p. 64) prohíbe expresamente superar **$3{,}3\ \text{V}$ en el pin `VDD3P3_CPU`** durante la escritura de *eFuses*, dado que los circuitos de quemado son sensibles a sobretensiones. Debe regularse con sensado Kelvin (*remote sense*) a $3{,}30\ \text{V}$ exactos sobre las pistas de la PCB.

### B. Problemas cuantitativos de cálculo

**B1.** Durante la fase inicial de arranque en ROM (antes de que el *bootloader* reconfigure los registros), el temporizador `RWDT` opera con `RTC_CNTL_WDT_STG0_HOLD = 20000` y se ha quemado en `BLOCK0` el valor `EFUSE_WDT_DELAY_SEL = 1`. Calcule mediante la Ec. (5.1) el número total de ciclos de reloj lento y el tiempo de expiración $T_{\text{hold0}}$ en milisegundos tanto si el reloj lento proviene del oscilador interno por defecto (`RC_SLOW_CLK` = $136\ \text{kHz}$) como si proviene de un cristal externo (`XTAL32K_CLK` = $32{,}768\ \text{kHz}$).

*Criterio de verificación:* Con `EFUSE_WDT_DELAY_SEL = 1`, el factor de desplazamiento es $2^{1+1} = 4$, resultando $20\,000 \times 4 = \mathbf{80\,000\ \text{ciclos}}$ (coincidente con `01: 80000` de **F08**, Reg. 5.14, p. 433). Con $f_{\text{RTC\_SLOW}} = 136\,000\ \text{Hz}$, $T_{\text{hold0}} = 80\,000 / 136\,000 = \mathbf{588{,}24\ \text{ms}}$; con $f_{\text{RTC\_SLOW}} = 32\,768\ \text{Hz}$, $T_{\text{hold0}} = 80\,000 / 32\,768 = \mathbf{2441{,}41\ \text{ms}}$ ($2{,}441\ \text{s}$).

**B2.** Exprese en hexadecimal de 16 bits el valor leído del campo `EFUSE_SECURE_VERSION[15:0]` (asumiendo llenado contiguo desde el bit 0) para los niveles de seguridad $v_{\text{efuse}} \in \{0, 1, 5, 12, 16\}$. Si un arquitecto reduce `CONFIG_BOOTLOADER_APP_SEC_VER_SIZE_EFUSE_FIELD` a $8\ \text{bits}$ para reservar fusibles en un producto con vida útil en campo de $16\ \text{años}$, ¿cuál es la frecuencia media máxima admisible de parches *anti-rollback*?

*Criterio de verificación:* Por la Ec. (5.2): $v = 0 \to \mathbf{\text{0x0000}}$; $v = 1 \to \mathbf{\text{0x0001}}$; $v = 5 \to \mathbf{\text{0x001F}}$; $v = 12 \to \mathbf{\text{0x0FFF}}$; $v = 16 \to \mathbf{\text{0xFFFF}}$. Con $W_{\text{sec}} = 8\ \text{bits}$, solo se dispone de $8$ incrementos irreversibles en $16\ \text{años}$, lo que impone un techo estricto de **$0{,}50\ \text{incrementos/año}$** (como máximo un salto de `secure_version` cada $2\ \text{años}$).

**B3.** Se compila una imagen de aplicación compleja que incluye pila Wi-Fi, cliente HTTPS, intérprete de reglas y diagnósticos, arrojando un tamaño sin firmar $L_{\text{unsigned}} = 2\,100\,000\ \text{B}$. Calcule mediante la Ec. (5.5) el tamaño tras el relleno seguro ($L_{\text{padded}}$), la cantidad exacta de bytes de relleno añadidos, el tamaño final firmado ($L_{\text{signed}}$) y el margen libre restante dentro de una partición `ota_0` de $3\ \text{MiB}$ (`0x300000` bytes).

*Criterio de verificación:* $\lceil 2\,100\,000 / 65\,536 \rceil = \lceil 32{,}0435 \rceil = 33$ páginas MMU. Por tanto, $L_{\text{padded}} = 33 \times 65\,536 = \mathbf{2\,162\,688\ \text{B}}$ ($2112\ \text{KiB}$), añadiéndose **$62\,688\ \text{B}$** ($61{,}219\ \text{KiB}$) de relleno seguro (casi una página completa por haber excedido la página 32 en apenas $2848\ \text{B}$). Sumando el sector de firma de $4096\ \text{B}$, $L_{\text{signed}} = \mathbf{2\,166\,784\ \text{B}}$ ($2116\ \text{KiB}$), quedando un margen libre de $3\,145\,728 - 2\,166\,784 = \mathbf{978\,944\ \text{B}}$ ($956\ \text{KiB}$).

**B4.** La palabra menos significativa de $32\ \text{bits}$ del módulo público RSA-3072 de una clave de producción es $M_0 = \text{0xC90FDAA3}$. Calcule conforme a la Ec. (5.6) el valor hexadecimal exacto de $32\ \text{bits}$ de la constante $M'$ que debe almacenarse en el desplazamiento `808` del bloque de firma y cargarse en `RSA_M_PRIME_REG`, comprobando que $(M' \cdot M_0 + 1) \bmod 2^{32} = 0$.

*Criterio de verificación:* Aplicando el algoritmo extendido de Euclides módulo $2^{32}$ sobre el impar $M_0 = 3\,373\,259\,427$, el inverso multiplicativo estándar es $M_0^{-1} \bmod 2^{32} = \text{0x32D4A90B}$ ($852\,797\,707$). Tomando su opuesto módulo $2^{32}$, $M' = (2^{32} - \text{0x32D4A90B}) \bmod 2^{32} = \mathbf{\text{0xCD2B56F5}}$ ($3\,442\,169\,589$). Verificación: $\text{0xCD2B56F5} \times \text{0xC90FDAA3} + 1 = \text{0x9AC9D3EC\_00000000} \equiv \mathbf{0} \pmod{2^{32}}$.

**B5.** Cada bloque de clave en `BLOCK4`–`BLOCK9` almacena un *digest* SHA-256 de $256\ \text{bits}$ ($32\ \text{bytes}$) codificado mediante el código Reed-Solomon $\text{RS}(44, 32)$ en un total físico de $352\ \text{bits}$ ($44\ \text{bytes}$) [F08, Sección 5.3.1.3, p. 417]. Calcule la tasa de código (*code rate*) de almacenamiento y determine el número mínimo y máximo de bits físicos erróneos que el decodificador hardware puede corregir automáticamente sin fallar.

*Criterio de verificación:* La tasa de código es $R_c = 32 / 44 = 8 / 11 = \mathbf{0{,}7273}$ ($72{,}73\ \%$), destinando $12\ \text{bytes}$ ($96\ \text{bits}$) a paridad. Dado que $\text{RS}(44, 32)$ opera sobre símbolos de $1\ \text{byte}$ en $\text{GF}(2^8)$ y corrige hasta $t = (44 - 32)/2 = \mathbf{6\ \text{bytes}}$ erróneos cualesquiera: si cada error de bit cae en un byte distinto, corrige hasta **$6\ \text{bits}$ dispersos** (un séptimo bit en un séptimo byte excedería la capacidad); si los defectos se concentran en ráfaga dentro de un máximo de $6\ \text{bytes}$, corrige hasta **$6 \times 8 = 48\ \text{bits}$** corruptos.

---

## 5.7 Resumen de estado

1. La efectividad del *rollback* automático ante bloqueos en tiempo de ejecución exige activar `CONFIG_ESP_TASK_WDT_PANIC=y` (pues el `TWDT` por defecto solo imprime advertencias sin reiniciar), prohibir transiciones a *Deep-sleep* durante `ESP_OTA_IMG_PENDING_VERIFY` y validar siempre sin depurador OpenOCD conectado.
2. La protección *anti-rollback* almacena la versión mínima admisible en código unario sobre `EFUSE_SECURE_VERSION` (hasta $16\ \text{bits}$ en `BLOCK0` con cuádruple respaldo, permitiendo a lo sumo $16$ saltos irreversibles en la vida del chip) y solo quema el nuevo nivel al confirmar `ESP_OTA_IMG_VALID`, debiendo filtrarse las cabeceras entrantes desde el primer fragmento con `esp_efuse_check_secure_version()`.
3. En el silicio del ESP32-S3, *Secure Boot v2* opera exclusivamente con firmas RSA-PSS 3072 precedidas de relleno seguro a $64\ \text{KiB}$ y bloques de firma de $1216\ \text{B}$ (hasta $3$ por sector de $4\ \text{KiB}$) que incluyen constantes precalculadas de Montgomery ($r$ y $M'$), reduciendo cada verificación hardware a $2{,}33\ \text{ms}$.
4. En despliegues expuestos físicamente debe combinarse *Secure Boot v2* con cifrado externo `XTS-AES` (contra ataques TOCTOU), protegiendo contra escritura (`WR_DIS = 1`) pero **jamás contra lectura (`RD_DIS = 0`)** los bloques `BLOCK_KEYn` de los *digests* públicos, y ejecutando rotaciones de clave por vía conservadora tras confirmar `ESP_OTA_IMG_VALID`.
5. Con toda la arquitectura de particionado, *health checks*, *rollback*, *anti-rollback* y firma criptográfica establecida, el Capítulo 6 construye el protocolo determinista de inyección de fallos y validación automatizada obligatorio antes de liberar cualquier campaña OTA a producción.
