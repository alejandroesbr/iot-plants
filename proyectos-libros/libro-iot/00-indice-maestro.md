---
title: "Ingeniería de Sistemas IoT de Grado Industrial — Hardware ESP32-S3, Firmware Resiliente y Metrología de Campo"
subtitle: "Fase 1 — Arquitectura e Índice Maestro"
lang: es
estado: "APROBADO — Fase 2 en ejecución"
---

# Fase 1 — Arquitectura e Índice Maestro

Este documento fija la arquitectura de *Ingeniería de Sistemas IoT de Grado Industrial — Hardware ESP32-S3, Firmware Resiliente y Metrología de Campo*. Todas las fuentes primarias de los Módulos 1, 2, 3 y 4 en `./libro-iot/fuentes/` han sido verificadas mediante `pdfinfo` y `pdftotext` (o lectura directa de la documentación oficial HTML de `ESP-IDF v6.1.1`, dado que Espressif distribuye las versiones actuales de `ESP-IDF` únicamente en formato HTML sin compilación monolítica en PDF). Conforme a las reglas editoriales del proyecto, ningún parámetro eléctrico, dirección de registro ni curva se cita de memoria: todo valor proviene de los documentos listados en el inventario o se marca explícitamente con `[VERIFICAR EN DATASHEET: ...]` / `[VERIFICAR EN FUENTE: ...]`.

## Inventario de fuentes en `./libro-iot/fuentes/`

| Código | Archivo | Documento | Páginas / Estado | Qué aporta a la obra |
|---|---|---|---|---|
| F1 | `ESP32_S3_Hardware_Design_Guidelines.pdf` | Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). | 42 pp. (✅ íntegro) | Sección 1.3 (lista de verificación de esquemático: alimentación, temporización de encendido y reinicio $t_{\text{STBL}}$ y $t_{\text{RST}}$, Flash y PSRAM, fuentes de reloj de 40 MHz y RTC de 32,768 kHz, RF y red de adaptación CLC, UART, SPI, pines de *strapping* `GPIO0`, `GPIO3`, `GPIO45` y `GPIO46`, tiempos $t_{\text{SU}}$ y $t_{\text{H}}$, GPIO, restricción de tensión de arranque en pines ADC, SDIO, USB, sensor táctil); Sección 1.4 (trazado de PCB en 4 capas, planos de referencia, cristal, línea RF de 50 $\Omega$, ubicación de módulos en placa base); Sección 1.5 (descarga de firmware). |
| F2 | `INA219_Datasheet.pdf` | Texas Instruments (2011). *INA219 Zerø-Drift, Bi-Directional Current/Power Monitor with I2C Interface* (SBOS448F, agosto 2008, rev. septiembre 2011). | 40 pp. (✅ íntegro) | Alimentación $V_S$ de 3,0 a 5,5 V (1 mA máx.); medición de bus de 0 a 26 V nominales con escalas completas (`BRNG`) de 16 V y 32 V; PGA ($\div 1, \div 2, \div 4, \div 8$) para $V_{\text{SHUNT}}$ hasta $\pm 40$, $\pm 80$, $\pm 160$ y $\pm 320$ mV; ADC $\Delta\Sigma$ a 500 kHz ($\pm 30$ %) con promediado hasta 128 muestras; filtrado RC externo ($10\ \Omega$, $0{,}1$ a $1{,}0\ \mu\text{F}$) y protección contra $dV/dt$; ecuaciones (1) a (14) del motor de potencia ($\text{Current\_LSB}$, $\text{Cal} = \operatorname{trunc}[0{,}04096 / (\text{Current\_LSB} \cdot R_{\text{SHUNT}})]$, $\text{Power\_LSB} = 20\,\text{Current\_LSB}$); mapa de registros `0x00`–`0x05` y 16 direcciones I2C (`0x40`–`0x4F`). |
| F3 | `BME280_Datasheet.pdf` | Bosch Sensortec (2024). *BME280 Combined humidity and pressure sensor — Data sheet* (BST-BME280-DS001-24, rev. 1.24, febrero 2024). | 60 pp. (✅ íntegro) | Especificaciones eléctricas ($V_{DD}$ 1,71–3,6 V; $V_{DDIO}$ 1,2–3,6 V; consumo de 3,6 $\mu$A a 1 Hz $H+P+T$ y 0,1 $\mu$A en *sleep*); modos *sleep*, *forced* y *normal*; sobremuestreo y filtro IIR; lectura en ráfaga (*burst read*) de `0xF7` a `0xFE` y *shadowing* de registros; ecuaciones de compensación en punto fijo de 32 y 64 bits con `t_fine` (Sección 4.2.3); compatibilidad e incompatibilidades con `BMP280` (Tabla 17: `chip_id` `0x60` frente a `0x58`/`0x56`/`0x57`, registro `0xF2` `ctrl_hum`); interfaces I2C (`0x76`/`0x77`) y SPI. |
| F4 | `BME280_Handling_Soldering.pdf` | Bosch Sensortec (2018). *BME280 Handling, soldering & mounting instructions* (BST-BME280-HS006-00, rev. 1.8, mayo 2018). | 24 pp. (✅ íntegro) | Clasificación MSL 1 (IPC/JEDEC J-STD-020C / J-STD-033A); perfil de reflujo sin plomo con pico de 260 °C durante 20 a 40 s y altura mínima de soldadura $\ge 50\ \mu$m; límite de 3 ciclos de reflujo; prohibición de horneado previo; riesgo de deriva de *offset* por histéresis mecánica y por desoldadura manual si se superan 260 °C y 40 s; procedimientos obligatorios de reacondicionamiento (*dry-baking* a 120 °C / $<5$ % HR por 2 h + rehidratación controlada, o rehidratación ambiental a $\sim 25$ °C y $>40$ % HR por $>5$ días); recomendaciones de montaje y desacoplo térmico. |
| F5 | `AHT20_Datasheet.pdf` | Aosong Electronics / ASAIR (2020). *AHT20 Product Manual — Temperature and Humidity Sensor* (rev. A0, abril 2020). | 11 pp. (✅ íntegro) | Encapsulado SMD $3 \times 3 \times 1{,}0$ mm; alimentación $V_{DD}$ de 2,0 a 5,5 V (3,3 V recomendado) con desacoplo de 100 nF y secuencia de encendido ($V_{DD}$ antes o simultáneo con `SCL`/`SDA`); soldadura J-STD-020D (máx. 260 °C por $<30$ s, reflujo recomendado a 180 °C) y rehidratación obligatoria a $>75$ % HR durante $\ge 12$ h; materiales de sellado y desgasificado a $>50$ °C por 24 h; protocolo I2C (`0x38`, comando `0xAC` `0x33` `0x00`, espera de 80 ms, bit `Busy[7]`, CRC-8 $x^8 + x^5 + x^4 + 1$ con semilla `0xFF`) y conversión de 20 bits. |
| F6 | `MCP1700_Datasheet.pdf` | Microchip Technology Inc. (2020). *MCP1700 — Low Quiescent Current LDO* (DS20001826F, diciembre 2020). Descargado de `ww1.microchip.com` y verificado con `pdfinfo` y `pdftotext` el 28-nov-2026. | 32 pp. (✅ íntegro) | Regulador LDO CMOS con $V_{IN}$ de 2,3 a 6,0 V, $I_q$ típica de $1{,}6\ \mu$A ($4\ \mu$A máx.), corriente máxima de salida de 250 mA para $V_R \ge 2{,}5$ V (200 mA para $V_R < 2{,}5$ V), tensión de caída típica $V_{DO}$ de 178 mV (350 mV máx.) a 250 mA, tolerancia típica de $\pm 0{,}4$ % ($\pm 3$ % máx. de $-40$ a $+125$ °C), tiempo de subida típico $T_R = 500\ \mu$s, estabilidad con capacitores cerámicos de $1{,}0\ \mu$F, curvas transitorias y resistencias térmicas $\theta_{JA}$ por encapsulado (incluido TO-92 para `MCP1700-3302E/TO`). |
| F7 | `ESP32_S3_Datasheet.pdf` | Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Descargado de `espressif.com` el 28-nov-2026. | 87 pp. (✅ íntegro) | Comparativa de variantes con Flash/PSRAM en encapsulado (Sección 1); asignación de pines, *glitches* de encendido de $60\ \mu$s (Tabla 2-2), esquema de potencia, reguladores internos y tiempos $t_{\text{STBL}} \ge 50\ \mu$s y $t_{\text{RST}} \ge 50\ \mu$s con umbral de rieles de 2,8 V (Sección 2.5); configuración de arranque y pines de *strapping* con $t_{\text{SU}} \ge 0$ ms y $t_{\text{H}} \ge 3$ ms (Sección 3); arquitectura PMU (Sección 4.1.3.5); valores máximos absolutos, condiciones recomendadas (límite de 3,3 V en `VDD3P3_CPU` al grabar *eFuses*), $R_{SPI} = 14\ \Omega$ e $I_{SPI} = 40$ mA, niveles DC ($V_{IH}, V_{IL}, R_{PU} = R_{PD} = 45\ \text{k}\Omega$, $V_{IH\_nRST}, V_{IL\_nRST}$), características del ADC SAR y tablas de consumo en modos activo (hasta 340 mA en Wi-Fi TX) y sueño profundo ($7$–$8\ \mu$A) (Sección 5). |
| F8 | `ESP32_S3_Technical_Reference_Manual.pdf` | Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Descargado de `espressif.com` el 28-nov-2026. | 1531 pp. (✅ íntegro) | Mapa de direcciones de periféricos (`GPIO` `0x6000_4000`, `EFUSE` `0x6000_7000`, `RTC_CNTL` `0x6000_8000`, `IO_MUX` `0x6000_9000`; Cap. 4); controlador de *eFuses* (Cap. 5); matriz GPIO e `IO_MUX`, incluido `GPIO_STRAP_REG` (`0x0038`) (Cap. 6); niveles y códigos de reinicio (`RTC_CNTL_RTC_RESET_STATE_REG`) y árbol de relojes (Cap. 7); control de arranque en ROM, *SPI Boot*, *Joint Download Boot*, *SPI Download Boot* y control de `VDD_SPI` y JTAG (Cap. 8); gestión de bajo consumo `RTC_CNTL`, regulador Flash y detector de *brownout* con umbral por defecto de 2,7 V (`RTC_CNTL_RTC_BROWN_OUT_REG`, `0x00E8`) (Cap. 10); temporizadores *watchdog* MWDT, RWDT y SWD (Cap. 13); aceleradores criptográficos, *Secure Boot*, cifrado Flash, I2C, SPI, UART, USB Serial/JTAG y SAR ADC. |
| F9 | `ESP32_S3_WROOM_1_Datasheet.pdf` | Espressif Systems (2026). *ESP32-S3-WROOM-1 & ESP32-S3-WROOM-1U Datasheet* (versión 1.8, marzo 2026). Descargado de `documentation.espressif.com` el 28-nov-2026. | 53 pp. (✅ íntegro) | Especificaciones de módulos comerciales con antena PCB (`WROOM-1`) y conector externo U.FL (`WROOM-1U`), esquemático interno completo con valores de red de desacoplo y filtro LC (Sección 8, Fig. 8-1), esquemático periférico de aplicación en placa base (Sección 9, Fig. 9-1) y dimensiones mecánicas y zonas de exclusión (Sección 10). |
| F10 | `ESP_IDF_Partition_Tables.html` | Espressif Systems (2026). *Partition Tables — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Descargado de `docs.espressif.com` el 28-nov-2026. | HTML, 71 KB (✅ íntegro) | Estructura binaria y CSV de tablas de particiones en `0x8000`, tipos `app` y `data`, subtipos `factory`, `ota_0`–`ota_15`, `ota` (`otadata`), `nvs`, `nvs_keys` y `phy`, alineamiento a 64 KB (`0x10000`), verificación MD5 y herramienta `parttool.py`. |
| F11 | `ESP_IDF_OTA_Rollback.html` | Espressif Systems (2026). *Over The Air Updates (OTA) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Descargado de `docs.espressif.com` el 28-nov-2026. | HTML, 146 KB (✅ íntegro) | Partición `otadata` de dos sectores Flash (`0x2000`), máquina de estados `esp_ota_img_states_t` (`ESP_OTA_IMG_NEW`, `ESP_OTA_IMG_PENDING_VERIFY`, `ESP_OTA_IMG_VALID`, `ESP_OTA_IMG_INVALID`, `ESP_OTA_IMG_ABORTED`), *App Rollback* (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`), *Anti-rollback* (`CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK` y `security_version` en *eFuses*), actualizaciones firmadas sin *Secure Boot* por hardware y referencia completa de la API `esp_ota_ops.h`. |
| F12 | `ESP_IDF_Bootloader.html` | Espressif Systems (2026). *Bootloader — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Descargado de `docs.espressif.com` el 28-nov-2026. | HTML, 41 KB (✅ íntegro) | Flujo del cargador de arranque de segunda etapa, compatibilidad, *factory reset*, arranque de firmware de prueba, *rollback*, supervisión por *watchdog* (`RTC_WDT`), tamaño del bootloader y arranque rápido desde *deep sleep*. |
| F13 | `ESP_IDF_Secure_Boot_v2.html` | Espressif Systems (2026). *Secure Boot v2 — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Descargado de `docs.espressif.com` el 28-nov-2026. | HTML, 78 KB (✅ íntegro) | Proceso *Secure Boot v2* basado en RSA-PSS 3072 y ECDSA (P-256 / P-192), formato del bloque de firma, uso de *eFuses* (`BLOCK_KEY0`–`BLOCK_KEY5`), revocación de claves, interacción con cifrado Flash y verificación de aplicaciones firmadas sin *Secure Boot* de hardware (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`). |

---

## (a) Perfil del lector y requisitos previos

### Perfil del lector

- **Lectores principales:** ingenieros electrónicos, desarrolladores de sistemas embebidos en C/C++ (ESP-IDF), arquitectos de firmware y diseñadores de hardware IoT encargados de llevar nodos de telemetría ambiental y agrícola desde una placa de evaluación hasta un lote de producción desplegable en campo.
- **Lectores secundarios:** integradores de sistemas agroindustriales, ingenieros de instrumentación y estudiantes avanzados de ingeniería electrónica, mecatrónica o telecomunicaciones que requieren metodologías cuantitativas de validación eléctrica, energética y metrológica.
- **Al terminar el libro, el lector será capaz de:**
  1. Diseñar y auditar esquemáticos y placas de circuito impreso (PCB) de 4 capas basadas en el SoC ESP32-S3, garantizando integridad en el arranque (*power-up*, *reset* y pines de *strapping*), estabilidad de relojes y adaptación de radiofrecuencia a 50 $\Omega$.
  2. Implementar una arquitectura de firmware en ESP-IDF con tablas de particiones redundantes, autopruebas de diagnóstico en el arranque (*health checks*), *rollback* automático ante fallos, protección *anti-rollback* y validación criptográfica de imágenes OTA.
  3. Dimensionar etapas de regulación lineal de bajo consumo (`MCP1700-3302E/TO`) y diseñar subsistemas de metrología de potencia en lado alto (*high-side*) mediante el monitor `INA219`, cerrando presupuestos energéticos reales entre modos activo y sueño profundo (*deep sleep*).
  4. Integrar buses I2C resilientes con sensores digitales de humedad, temperatura y presión (`BME280` y `AHT20`), aplicando reglas térmicas de manufactura y reacondicionamiento de polímeros tras soldadura o retrabajo para eliminar derivas de *offset*.
  5. Acondicionar, muestrear y calibrar en firmware sensores analógicos capacitivos de humedad (como el módulo `SEN0193` v1.2) sobre el ADC del ESP32-S3, compensando dispersión unidad a unidad y efectos térmicos sin duplicar la física edafológica del volumen compañero (*Agronomía Cuantitativa*).
  6. Construir bancos de prueba automatizados (*Hardware-in-the-Loop*), instrumentar telemetría de diagnóstico de flota en producción y ejecutar protocolos de inyección de fallos y listas de verificación predespliegue.

### Requisitos previos

| Área | Nivel esperado | Capítulos donde se aplica |
|---|---|---|
| Circuitos eléctricos y electrónica analógica | Leyes de Kirchhoff, divisores resistivos, respuesta transitoria RC de primer orden, reguladores lineales (LDO), transitorios $dV/dt$ y lectura de hojas técnicas | Caps. 1, 7, 8, 9, 12 |
| Diseño de PCB e integridad de señal | Conceptos de apilamiento (*stack-up*), planos de masa, condensadores de desacoplo, impedancia característica de líneas de transmisión y normas IPC/JEDEC de soldadura | Caps. 2, 3, 11 |
| Programación en C y sistemas embebidos | Punteros, estructuras, aritmética de punto fijo de 32 y 64 bits, desplazamiento de bits, máquinas de estados finitos y manejo de errores en ESP-IDF (FreeRTOS) | Caps. 4, 5, 6, 8, 10, 12, 13, 14 |
| Buses de comunicación digital | Protocolos UART, SPI e I2C (temporización de reloj, resistencias de *pull-up*, direccionamiento de 7 bits, lecturas en ráfaga y sumas de verificación CRC) | Caps. 2, 8, 10, 13 |
| Criptografía aplicada a firmware | Funciones resumen (*hash* SHA-256), firmas digitales asimétricas (RSA-3072 / ECDSA) y conceptos de raíz de confianza y fusibles electrónicos (*eFuses*) | Caps. 5, 6 |
| Estadística y metrología básica | Media, desviación típica, error cuadrático medio (RMSE), cuantificación ADC, propagación de incertidumbre (GUM) y regresión no lineal | Caps. 8, 9, 11, 12, 14, 15 |
| Herramientas de laboratorio | Multímetro de 4,5 dígitos o superior, osciloscopio de 2 canales, analizador lógico para I2C/UART, estación de soldadura con control térmico y entorno Python 3 (`numpy`, `scipy`) | Todos los capítulos |

---

## (b) Estructura de módulos y capítulos

La obra se organiza en **5 módulos y 15 capítulos** equilibrados. En la Fase 2, cada capítulo se redacta en `./libro-iot/capitulos/cap-XX.md` cumpliendo estrictamente las 7 secciones obligatorias definidas en `GEMINI.md`.

### Módulo 1 — Arquitectura de hardware y diseño de PCB con ESP32-S3

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 1 | Arquitectura de alimentación, temporización de arranque y pines de *strapping* del ESP32-S3 | Diseñar la red de distribución de alimentación por dominios (`VDD3P3`, `VDD3P3_RTC`, `VDD3P3_CPU`, `VDDA`, `VDD_SPI`) cuantificando la caída en $R_{SPI} = 14\ \Omega$ y las redes de desacoplo y filtro LC según F1, F7 y F9. Dimensionar la red RC o supervisor del pin `CHIP_PU` cumpliendo los tiempos $t_{\text{STBL}} \ge 50\ \mu$s (sobre 2,8 V) y $t_{\text{RST}} \ge 50\ \mu$s (bajo $V_{IL\_nRST}$), junto con el detector interno de *brownout* (F1, F7, F8). Configurar de forma determinista los cuatro pines de *strapping* (`GPIO0`, `GPIO3`, `GPIO45`, `GPIO46`) respetando $t_{\text{SU}} \ge 0$ ms y $t_{\text{H}} \ge 3$ ms, evitando estados flotantes, *glitches* de arranque y bloqueos por tensión en pines ADC. | — |
| 2 | Subsistema de memoria Flash/PSRAM, fuentes de reloj e interfaces de programación | Integrar memorias Flash y PSRAM SPI/Octal (`VDD_SPI`) aplicando resistencias serie de amortiguamiento y reglas de reserva de pines (`GPIO26`–`GPIO32`, y `GPIO33`–`GPIO37` con memoria Octal; F1, F7). Diseñar el oscilador principal de cristal de 40 MHz ($\pm 10$ ppm) y el reloj RTC externo de 32,768 kHz ($\text{ESR} \le 70\ \text{k}\Omega$) con sus capacitores de carga $C_L$ (F1, F7, F8). Implementar las interfaces de programación y depuración por `UART0` y USB nativo (`GPIO19`/`GPIO20` con validación del *pull-up* en `D+`; F1, F7, F8). | 1 |
| 3 | Diseño de radiofrecuencia (RF), apilamiento de PCB de 4 capas y verificación de layout | Diseñar la línea de transmisión de RF de 50 $\Omega$ y la red de adaptación CLC (con stub de supresión de armónicos en el primer condensador junto a `LNA_IN`; F1, Sección 1.3.6). Especificar el apilamiento de 4 capas (TOP señal/RF, L2 GND continua, L3 alimentación/señal, BOTTOM señal) y el cosido de vías térmicas y de retorno en `EPAD` y en torno al cristal de 40 MHz (F1, Secciones 1.4.1–1.4.3). Auditar la ubicación de módulos (`ESP32-S3-WROOM-1`/`1U`) sobre placa base garantizando zonas de exclusión de cobre bajo la antena PCB (F1, F9). | 1, 2 |

### Módulo 2 — Arquitectura de firmware resiliente y actualizaciones OTA en producción

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 4 | Arquitectura de particiones en ESP-IDF, máquina de estados de arranque y autopruebas posarranque (*health checks*) | Demostrar por qué un esquema OTA de dos ranuras (`ota_0`, `ota_1`) sin validación posarranque bloquea el nodo ante fallos lógicos o de periféricos. Diseñar una tabla de particiones industrial con `otadata`, almacenamiento no volátil (`nvs`) redundante y dos ranuras de aplicación (F10). Programar la máquina de estados del cargador de arranque (`ESP_OTA_IMG_NEW` $\to$ `ESP_OTA_IMG_PENDING_VERIFY` $\to$ `ESP_OTA_IMG_VALID` / `ESP_OTA_IMG_ABORTED`; F11, F12). Implementar una ventana de diagnóstico posarranque que verifique buses I2C, periféricos críticos, memoria libre y conectividad antes de confirmar la imagen con `esp_ota_mark_app_valid_cancel_rollback()`. | 1, 2 |
| 5 | Rollback automático, protección *anti-rollback* y verificación criptográfica de imágenes OTA | Configurar el mecanismo de *rollback* automático del gestor de arranque en ESP-IDF (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`) y acotar el comportamiento ante reinicios por *watchdog* o caídas de tensión (*brownout*; F8, F11, F12). Implementar protección *anti-rollback* basada en `security_version` y contadores monotónicos en *eFuses* (F8, F11). Diseñar un flujo de verificación criptográfica de imágenes OTA firmadas (RSA-PSS 3072 o ECDSA P-256) tanto en dispositivos con *Secure Boot v2* por hardware como en nodos sin *Secure Boot* de hardware habilitado (`CONFIG_SECURE_SIGNED_APPS_NO_SECURE_BOOT`; F11, F13). | 4 |
| 6 | Protocolo de inyección de fallos y validación de actualizaciones OTA antes de liberación | Construir una matriz determinista de pruebas de fallo inducido que cubra: corte de energía a mitad de escritura Flash, corrupción de bytes en tránsito, firma criptográfica inválida, imagen con versión inferior (*downgrade*), fallo de inicialización del bus I2C en la ventana de *pending verify* y bloqueo de tarea vigilada por *watchdog* (F8, Cap. 13; F11, F12, F13). Automatizar la ejecución del protocolo y medir tiempos de recuperación a la partición estable sin intervención física. | 4, 5 |

### Módulo 3 — Gestión energética, regulación de voltaje y metrología de potencia

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 7 | Etapas de regulación lineal de ultra bajo consumo: análisis de diseño con `MCP1700-3302E/TO` | Formular las ecuaciones de balance de potencia, caída de tensión ($V_{DO} = 178$ mV típ. / 350 mV máx. a 250 mA), corriente de reposo ($I_q = 1{,}6\ \mu$A típ. / $4\ \mu$A máx.), eficiencia media ponderada y elevación térmica de unión ($T_J = T_A + P_D \cdot \theta_{JA}$) a partir de F6 (`DS20001826F`). Analizar la incompatibilidad directa entre el límite continuo de 250 mA del `MCP1700-3302E/TO` y los picos de transmisión RF del ESP32-S3 (hasta 340 mA en Wi-Fi 802.11b y requisito de 500 mA de F1/F7), evaluando arquitecturas de alimentación particionada, límites de capacitancia de reserva y mitigación de *brownout*. | 1 |
| 8 | Metrología digital de corriente y potencia en lado alto por I2C con `INA219` | Diseñar la etapa de sensado en lado alto (*high-side*) con el monitor `INA219` (F2): alimentación $V_S$ de 3,0–5,5 V, selección de rango de bus (`BRNG`: 16 V o 32 V) y ganancia del PGA ($\div 1$ a $\div 8$, hasta $\pm 320$ mV). Dimensionar la resistencia $R_{\text{SHUNT}}$ equilibrando resolución en corrientes bajas, caída máxima de tensión admisible en transmisión RF y disipación térmica. Derivar y programar el motor matemático de calibración (F2, Ecs. 1–14: $\text{Current\_LSB}$, registro `Cal` `0x05` con factor $0{,}04096$ y $\text{Power\_LSB} = 20\,\text{Current\_LSB}$), incluyendo el filtro RC de entrada de $10\ \Omega$ y $0{,}1$–$1{,}0\ \mu\text{F}$ contra transitorios $dV/dt$ (F2, Fig. 20). | 7 |
| 9 | Perfiles dinámicos de consumo, modos de sueño profundo y presupuesto energético de nodos autónomos | Modelar el perfil de corriente por estados operativos del nodo empleando las tablas oficiales de consumo del ESP32-S3 (F7, Tablas 5-7 a 5-10: activo RF, *Modem-sleep*, *Light-sleep* de $240\ \mu$A y *Deep-sleep* de $7$–$8\ \mu$A), del LDO `MCP1700` (F6) y de los sensores (F3, F5). Integrar mediciones del `INA219` (tiempos de conversión de 84 $\mu$s a 68,10 ms; F2) evitando errores de submuestreo (*aliasing*) y calcular la autonomía real de batería. | 1, 7, 8 |

### Módulo 4 — Buses de sensores, manufactura térmica y adquisición de señales de campo

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 10 | Integración digital por I2C de sensores ambientales: arquitectura y compensación del `BME280` y `AHT20` | Diseñar un bus I2C compartido para los sensores `BME280` (`0x76`/`0x77`; F3) y `AHT20` (`0x38`; F5), dimensionando resistencias de *pull-up*, desacoplo de 100 nF y secuencia de alimentación ($V_{DD}$ antes o síncrono con `SCL`/`SDA` en `AHT20`; F5, Sección 3.1). Implementar en C la lectura en ráfaga (*burst read* `0xF7`–`0xFE`) con *shadowing* y las rutinas de compensación en punto fijo de 32 y 64 bits con `t_fine` para el `BME280` (F3, Sección 4.2.3), documentando las diferencias frente al `BMP280` (F3, Tabla 17). Implementar la máquina de estados del `AHT20` (comando `0xAC` `0x33` `0x00`, espera de 80 ms, bit `Busy[7]`, validación CRC-8 con polinomio $x^8 + x^5 + x^4 + 1$ y conversión de 20 bits; F5, Sección 5). | 2 |
| 11 | Manufactura térmica, soldadura por reflujo, retrabajo manual y reacondicionamiento de polímeros sensores | Cuantificar los límites térmicos y mecánicos de ensamblaje del `BME280` (F4) y del `AHT20` (F5) bajo IPC/JEDEC J-STD-020: perfil de reflujo hasta 260 °C (20–40 s en `BME280`; $<30$ s en `AHT20` con recomendación de 180 °C), altura mínima de pasta post-reflujo $\ge 50\ \mu$m y máximo de 3 ciclos de reflujo (F4, Secciones 3.1–3.2). Explicar el mecanismo físico de deriva permanente de *offset* por histéresis mecánica congelada y degradación polimérica durante la desoldadura manual por encima de 260 °C o 40 s. Ejecutar los protocolos obligatorios de reacondicionamiento (*dry-baking* a 120 °C + rehidratación controlada en `BME280`, F4 Sección 3.3; rehidratación a $>75$ % HR por $\ge 12$ h y desgasificado de resinas a $>50$ °C por 24 h en `AHT20`, F5 Secciones 2.1 y 2.6). | 10 |
| 12 | Adquisición analógica y conversión ADC en sensores capacitivos de campo (`SEN0193` v1.2) | Analizar la cadena de señal analógica de sondas capacitivas de bajo costo (`SEN0193` v1.2) conectadas al ADC SAR de 12 bits del ESP32-S3: condensador de filtro de 100 nF, restricción de tensión de arranque ($\le 1{,}4$ V o $>2{,}0$ V en los primeros 5 ms con conmutación de alimentación; F1 Sección 1.3.11), rangos y errores calibrados por atenuación (`ATTEN0`–`ATTEN3`; F7 Tablas 5-5 y 5-6) y estabilidad de referencia. Cuantificar la dispersión unidad a unidad e implementar en firmware curvas de calibración no lineal con compensación térmica (puente con *Agronomía Cuantitativa*). | 1, 10 |

### Módulo 5 — Pruebas de validación, depuración de campo y ciclo de vida en producción

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 13 | Resiliencia de buses en campo: recuperación de bloqueos I2C, protección ESD y aislamiento de fallos | Diagnosticar y mitigar modos de fallo eléctrico en cables y buses expuestos a intemperie: acoplamiento capacitivo entre `SCL` y `SDA` (regla de guarda `VDD`/`GND` de F5, Sección 2.7), retención de `SDA` a nivel bajo por reinicio asíncrono de un esclavo y transitorios ESD (F2, F5, F7 Tabla 5-13). Implementar en ESP-IDF rutinas de recuperación activa del bus I2C (9 pulsos en `SCL` + `STOP`, registros del controlador I2C de F8 Cap. 27), *timeouts* por transacción y seccionamiento de alimentación de sensores. | 8, 10, 12 |
| 14 | Telemetría de diagnóstico remoto y observabilidad de flota en producción | Diseñar una estructura compacta de telemetría de salud del nodo (*heartbeat*) que registre y transmita: $V_{\text{BUS}}$ y corriente pico/media en transmisión RF medidos por el `INA219` (F2), causa del último reinicio (`RTC_CNTL_RTC_RESET_STATE_REG` / códigos de F8 Tabla 7.1-1), contador persistente de arranques y fallos en `nvs` (F10), huella SHA-256 y estado de la partición OTA activa (F11), e indicadores de plausibilidad metrológica. | 4, 5, 8, 9, 13 |
| 15 | Bancos de prueba automatizados (*Hardware-in-the-Loop*) y lista de verificación predespliegue | Construir un banco de prueba automatizado de fin de línea (EOL) que verifique secuencialmente cada nodo ensamblado: consumo en reposo y activo con un `INA219` patrón, validación de tensiones y rizado del LDO `MCP1700`, escaneo I2C y lectura de `chip_id` (`0x60` en `BME280`), contraste de humedad/temperatura tras rehidratación, barrido analógico en el ADC y prueba de actualización OTA con *rollback* forzado. Aplicar una lista de liberación industrial con criterios numéricos *pass/fail*. | 3, 6, 9, 11, 12, 14 |

### Grafo de dependencias entre capítulos

- **Ruta de hardware y PCB (Módulo 1):** 1 $\to$ 2 $\to$ 3.
- **Ruta de firmware resiliente y OTA (Módulo 2):** 1 + 2 $\to$ 4 $\to$ 5 $\to$ 6.
- **Ruta de potencia y energía (Módulo 3):** 1 $\to$ 7 $\to$ 8 $\to$ 9.
- **Ruta de sensores y manufactura (Módulo 4):** 2 $\to$ 10 $\to$ 11; 1 + 10 $\to$ 12.
- **Ruta de validación e integración en producción (Módulo 5):** 8 + 10 + 12 $\to$ 13 $\to$ 14 $\to$ 15 (con entradas de 3, 6, 9 y 11 en el capítulo 15).

---

## (c) Fuentes primarias requeridas por capítulo

**Leyenda de estado:** ✅ disponible e íntegra en `./libro-iot/fuentes/` · ⚠️ requiere fuente complementaria puntual en `./libro-iot/fuentes/` antes de redactar ese capítulo.

| Cap. | Fuentes disponibles en `./libro-iot/fuentes/` | Estado | Fuentes complementarias pendientes |
|---|---|---|---|
| 1 | **F1** (Secciones 1.2, 1.3.1–1.3.3, 1.3.9–1.3.11), **F7** (Secciones 1, 2, 3, 4.1.3 y 5), **F8** (Caps. 4, 5, 6, 7, 8 y 10), **F9** (Secciones 8 y 9) | ✅ | — |
| 2 | **F1** (Secciones 1.3.4, 1.3.5, 1.3.7, 1.3.8, 1.3.12, 1.3.13 y 1.5), **F7** (Secciones 2.6, 4.1.2, 4.1.3.3 y 5.7), **F8** (Caps. 7, 26, 30, 32 y 33), **F9** (Sección 8) | ✅ | — |
| 3 | **F1** (Secciones 1.3.6 y 1.4.1–1.4.11), **F7** (Secciones 6 y 7), **F9** (Secciones 7, 8 y 10: dimensiones y *keep-out* de `WROOM-1`/`1U`) | ✅ | — |
| 4 | **F8** (Caps. 4 y 7), **F10** (`ESP_IDF_Partition_Tables.html`), **F11** (`ESP_IDF_OTA_Rollback.html`), **F12** (`ESP_IDF_Bootloader.html`) | ✅ | Documentación oficial de `nvs_flash` de ESP-IDF si se detallan páginas internas de NVS. |
| 5 | **F7** (Nota 3 de Tabla 5-2 sobre grabación de *eFuses*), **F8** (Caps. 5, 7, 10, 18, 20, 22 y 23), **F11** (`ESP_IDF_OTA_Rollback.html`), **F12** (`ESP_IDF_Bootloader.html`), **F13** (`ESP_IDF_Secure_Boot_v2.html`) | ✅ | — |
| 6 | **F1** (Sección 1.5), **F8** (Caps. 7, 10 y 13: MWDT, RWDT y SWD), **F11**, **F12**, **F13** | ✅ | Guía `wdts.html` de ESP-IDF si se invocan funciones de alto nivel de `esp_task_wdt.h`. |
| 7 | **F6** (`MCP1700_Datasheet.pdf`, DS20001826F, 32 pp.), **F1** (Sección 1.3.2), **F7** (Tablas 5-2 y 5-7 a 5-10), **F8** (Sección 10.3.4.4) | ✅ | — (resuelto tras descargar `DS20001826F`). |
| 8 | **F2** (`INA219_Datasheet.pdf`, SBOS448F, 40 pp.), **F8** (Cap. 27: controlador I2C) | ✅ | — |
| 9 | **F2**, **F3**, **F5**, **F6**, **F7** (Tablas 5-7 a 5-10 de consumo activo y sueño profundo), **F8** (Cap. 10) | ✅ | Hoja técnica de una celda específica (p. ej., LiFePO$_4$ o Li-SOCl$_2$) si se modela su curva de autodescarga comercial en el caso de estudio. |
| 10 | **F3** (`BME280_Datasheet.pdf`), **F5** (`AHT20_Datasheet.pdf`), **F8** (Cap. 27) | ✅ | — |
| 11 | **F4** (`BME280_Handling_Soldering.pdf`), **F5** (`AHT20_Datasheet.pdf`), **F7** (Tabla 5-13: preacondicionamiento y reflujo del ESP32-S3) | ✅ | — |
| 12 | **F1** (Sección 1.3.11), **F7** (Tablas 5-5 y 5-6), **F8** (Cap. 39: SAR ADC) | ⚠️ | Documentación del módulo `SEN0193` v1.2 y guía `adc_calibration.html` / `adc_oneshot.html` de ESP-IDF descargadas directamente en `./libro-iot/fuentes/` antes de redactar el Cap. 12. |
| 13 | **F2**, **F3**, **F5**, **F7** (Tabla 5-13), **F8** (Cap. 27: registros FSM y limpieza de bus I2C) | ⚠️ | Especificación NXP `UM10204` (*I2C-bus specification*) para citar las curvas normativas de $R_p(C_b)$ si se requieren en el Cap. 13. |
| 14 | **F2**, **F3**, **F5**, **F8** (Tabla 7.1-1 y `RTC_CNTL_RTC_RESET_STATE_REG`), **F10**, **F11** | ✅ | — |
| 15 | **F1** a **F13** | ✅ | — |

---

## (d) Convención de notación matemática, símbolos y unidades (tabla congelada)

### Reglas generales de formato y edición

1. **Ecuaciones y numeración:** Todas las expresiones matemáticas se escriben en LaTeX (`$...$` en línea y `$$...$$` en bloque) y se numeran secuencialmente por capítulo mediante `\tag{X.Y}` —por ejemplo, `(1.1)`, `(1.2)`—.
2. **Separador decimal y unidades:** En el texto y en las ecuaciones se utiliza la coma decimal (`0{,}75` en LaTeX; `3,3 V` en prosa), mientras que en los bloques de código (`c`, `cpp`, `python`, `yaml`, `bash`) se emplea el punto decimal. Las unidades físicas se expresan en el Sistema Internacional (SI) en texto plano fuera de cursiva matemática (`V`, `mA`, `$\mu$A`, `$\Omega$`, `hPa`, `°C`, `% HR`).
3. **Tipografía de símbolos:** Las magnitudes físicas escalares van en cursiva ($V_{\text{BUS}}$, $I_{\text{SHUNT}}$, $R_{\text{SHUNT}}$) con subíndices descriptivos en redonda (`\text{...}`). Los nombres literales de registros, bits, pines de hardware y variables de código oficial de fabricante se escriben en fuente monoespaciada (`CHIP_PU`, `GPIO45`, `GPIO_STRAP_REG`, `ctrl_meas`, `t_fine`) o exactamente como aparecen en la hoja técnica cuando forman parte de una ecuación del fabricante ($\text{Current\_LSB}$, $\text{Cal}$).
4. **Cero diagramas ASCII:** Las topologías de alimentación, árboles de reloj, apilamientos de PCB, máquinas de estados OTA y secuencias de tramas I2C se describen exclusivamente mediante tablas estructuradas, listas secuenciales numeradas o ecuaciones de transición.

### Tabla congelada de símbolos y unidades

#### 1. Alimentación, temporización de arranque, *strapping* y regulación LDO (Módulos 1 y 3)

| Símbolo | Significado técnico | Unidad SI / derivada | Fuente de referencia |
|---|---|---|---|
| $V_{DD}$ | Tensión del dominio de alimentación correspondiente a un pin (`VDD3P3_RTC`, `VDD3P3_CPU` o `VDD_SPI`) | V | F7 (Tabla 5-4, p. 65) |
| $R_{SPI}$ | Resistencia serie interna entre `VDD3P3_RTC` y `VDD_SPI` en modo de 3,3 V ($14\ \Omega$ típ.) | $\Omega$ | F1 (p. 7), F7 (Tabla 5-3, p. 65) |
| $I_{SPI}$ | Corriente típica entregada por el regulador interno de 1,8 V en `VDD_SPI` ($40$ mA típ.) | mA | F1 (p. 7), F7 (Tabla 5-3, p. 65) |
| $V_{IH}$, $V_{IL}$ | Tensión de entrada de nivel alto ($\ge 0{,}75\,V_{DD}$) y bajo ($\le 0{,}25\,V_{DD}$) en pines digitales | V | F7 (Tabla 5-4, p. 65) |
| $V_{IH\_nRST}$, $V_{IL\_nRST}$ | Umbral de liberación de reinicio ($\ge 0{,}75\,\text{VDD3P3\_RTC}$) y umbral de reinicio activo ($\le 0{,}25\,\text{VDD3P3\_RTC}$) en `CHIP_PU` | V | F1 (p. 8), F7 (Tabla 5-4, p. 65) |
| $R_{PU}$, $R_{PD}$ | Resistencia interna débil de *pull-up* y *pull-down* del ESP32-S3 ($45\ \text{k}\Omega$ típ.) | k$\Omega$ | F7 (Tabla 5-4, p. 65) |
| $t_{\text{STBL}}$ | Tiempo mínimo de estabilización de los rieles sobre 2,8 V antes de activar `CHIP_PU` ($\ge 50\ \mu$s) | $\mu$s | F1 (Tabla 2, p. 8), F7 (Tabla 2-13, p. 30) |
| $t_{\text{RST}}$ | Tiempo mínimo con `CHIP_PU` por debajo de $V_{IL\_nRST}$ para garantizar el reinicio del chip ($\ge 50\ \mu$s) | $\mu$s | F1 (Tabla 2, p. 8), F7 (Tabla 2-13, p. 30) |
| $t_{\text{SU}}$, $t_{\text{H}}$ | Tiempo de establecimiento ($\ge 0$ ms) y tiempo de retención ($\ge 3$ ms) de los pines de *strapping* respecto a `CHIP_PU` | ms | F1 (Tabla 8, p. 14), F7 (Tabla 3-2, p. 33) |
| $V_{\text{BOD}}$ | Umbral del detector interno de caída de tensión (*brownout detector*, $2{,}7$ V por defecto) | V | F8 (Sección 10.3.4.4, p. 574) |
| $V_{IN}$, $V_{OUT}$, $V_R$ | Tensión de entrada, tensión de salida medida y tensión nominal regulada del LDO | V | F6 (p. 3) |
| $V_{DO}$ | Tensión de caída (*dropout voltage*) del regulador ($178$ mV típ., $350$ mV máx. a 250 mA en `MCP1700`) | mV o V | F6 (p. 3) |
| $I_q$ | Corriente de reposo (*quiescent current*) del regulador sin carga ($1{,}6\ \mu$A típ., $4\ \mu$A máx. en `MCP1700`) | $\mu$A | F6 (p. 3) |
| $I_{OUT}$, $I_{\text{LOAD}}$ | Corriente entregada a la carga | mA o A | F1, F6, F7 |
| $C_{IN}$, $C_{OUT}$ | Capacitancia de desacoplo a la entrada y de estabilidad a la salida del regulador | $\mu$F | F1, F6 |
| $\text{ESR}$ | Resistencia serie equivalente (*Equivalent Series Resistance*) de un condensador o cristal | $\Omega$ o k$\Omega$ | F1, F6 |
| $P_D$ | Potencia disipada en forma de calor en el regulador lineal | W o mW | F6 |
| $T_J$, $T_A$ | Temperatura de la unión semiconductora y temperatura ambiente | °C | F2, F6 |
| $\theta_{JA}$ | Resistencia térmica unión-ambiente del encapsulado | °C/W (equivale a K/W) | F6 |
| $C_L$, $C_{\text{stray}}$ | Capacitancia de carga nominal del cristal y capacitancia parásita del trazado PCB | pF | F1 (Sección 1.3.5, p. 10) |
| $Z_0$ | Impedancia característica de la línea de transmisión de radiofrecuencia (50 $\Omega$) | $\Omega$ | F1 (Sección 1.3.6, p. 12) |

#### 2. Metrología de potencia con `INA219` y presupuesto energético (Módulo 3)

| Símbolo | Significado técnico | Unidad SI / derivada | Fuente de referencia |
|---|---|---|---|
| $V_S$ | Tensión de alimentación del monitor `INA219` (3,0 a 5,5 V) | V | F2 (p. 1, 3) |
| $V_{IN+}$, $V_{IN-}$ | Tensiones en los terminales de entrada diferencial antes y después de la resistencia *shunt* | V | F2 (Fig. 19, p. 14) |
| $V_{\text{SHUNT}}$ | Caída de tensión diferencial en la resistencia *shunt*: $V_{IN+} - V_{IN-}$ | mV o V | F2 (p. 14, 17) |
| $V_{\text{SHUNT\_MAX}}$ | Rango máximo de tensión *shunt* configurado en el PGA ($\pm 40$, $\pm 80$, $\pm 160$ o $\pm 320$ mV) | V | F2 (p. 15, 17) |
| $V_{\text{BUS}}$ | Tensión del bus medida entre $V_{IN-}$ y `GND` (LSB fijo de 4 mV) | V | F2 (p. 14, 18) |
| $V_{\text{BUS\_MAX}}$ | Escala completa del registro de voltaje de bus (`BRNG`: 16 V o 32 V; límite físico de entrada 26 V) | V | F2 (p. 15, 17) |
| $R_{\text{SHUNT}}$ | Resistencia de muestreo de corriente (*shunt*) en serie con el bus | $\Omega$ | F2 (p. 17) |
| $I_{\text{MAX\_POSSIBLE}}$ | Corriente máxima medible sin saturar el PGA: $V_{\text{SHUNT\_MAX}} / R_{\text{SHUNT}}$ (en F2: $\text{MaxPossible\_I}$) | A | F2 (Ec. 1, p. 17) |
| $I_{\text{MAX\_EXPECTED}}$ | Corriente máxima esperada en la aplicación para escalar el registro de calibración (en F2: $\text{Max\_Expected\_I}$) | A | F2 (p. 17) |
| $\text{Current\_LSB}$ | Resolución por bit menos significativo del registro de corriente (`0x04`), elegida entre $I_{\text{MAX\_EXPECTED}}/32767$ y $I_{\text{MAX\_EXPECTED}}/4096$ | A/bit (o $\mu$A/bit) | F2 (Ecs. 2–3, p. 17) |
| $\text{Power\_LSB}$ | Resolución por bit menos significativo del registro de potencia (`0x03`): $\text{Power\_LSB} = 20 \cdot \text{Current\_LSB}$ | W/bit (o $\mu$W/bit) | F2 (Ec. 5, p. 18) |
| $\text{Cal}$ | Valor entero truncado cargado en el registro de calibración (`0x05`): $\operatorname{trunc}[0{,}04096 / (\text{Current\_LSB} \cdot R_{\text{SHUNT}})]$ | adimensional (cuentas) | F2 (Ec. 4, p. 17) |
| $R_{\text{FILTER}}$, $C_{\text{FILTER}}$ | Resistencias serie ($10\ \Omega$) y condensador diferencial ($0{,}1$ a $1{,}0\ \mu\text{F}$) del filtro de entrada del `INA219` | $\Omega$, $\mu$F | F2 (Fig. 20, p. 15) |
| $T_{\text{cycle}}$, $t_{\text{act}}$, $t_{\text{sleep}}$ | Periodo total del ciclo de telemetría, duración de la fase activa y duración de la fase de sueño profundo | s | Cap. 9 |
| $D$ | Ciclo de trabajo efectivo (*duty cycle*): $t_{\text{act}} / T_{\text{cycle}}$ | adimensional (o %) | Cap. 9 |
| $I_{\text{avg}}$ | Corriente media ponderada en un ciclo completo de operación | mA o $\mu$A | Cap. 9 |
| $C_{\text{bat}}$ | Capacidad nominal útil de la batería | A·h o mA·h (1 A·h = 3600 C) | Cap. 9 |

#### 3. Buses I2C, sensores ambientales (`BME280`, `AHT20`) y manufactura térmica (Módulo 4)

| Símbolo | Significado técnico | Unidad SI / derivada | Fuente de referencia |
|---|---|---|---|
| $V_{DD}$, $V_{DDIO}$ | Tensión de alimentación analógica/principal y tensión de interfaz digital de entrada/salida | V | F3 (p. 2), F5 (p. 6) |
| $f_{\text{SCL}}$ | Frecuencia de reloj de la línea serial `SCL` del bus I2C | Hz o kHz | F2 (p. 13), F3, F5 |
| $R_p$, $C_b$ | Resistencia de *pull-up* y capacitancia parásita total de una línea del bus I2C (`SDA` o `SCL`) | $\Omega$, pF | F5 (p. 6), Cap. 10, 13 |
| $t_r$, $t_f$ | Tiempos de subida (*rise time*) y bajada (*fall time*) de las señales `SDA` y `SCL` | ns | F2 (p. 13) |
| `adc_T`, `adc_P`, `adc_H` | Lecturas crudas sin compensar del `BME280`: temperatura (20 bits), presión (20 bits) y humedad (16 bits) | cuentas ADC | F3 (Sección 4.2.3, p. 25) |
| `dig_T1`…`dig_T3`, `dig_P1`…`dig_P9`, `dig_H1`…`dig_H6` | Coeficientes de calibración de fábrica almacenados en la memoria NVM del `BME280` | cuentas (enteros con/sin signo) | F3 (Tabla 16, pp. 24–25) |
| `t_fine` | Variable entera con signo de 32 bits que transporta la temperatura de alta resolución del `BME280` hacia las rutinas de presión y humedad | cuentas internas | F3 (Sección 4.2.3, p. 25) |
| $T$ | Temperatura ambiente compensada | °C | F3, F5 |
| $P$ | Presión barométrica absoluta compensada (en el código de 64 bits de F3 se devuelve en formato `Q24.8` en Pa) | Pa o hPa (1 hPa = 100 Pa) | F3 (p. 25) |
| $RH$ | Humedad relativa del aire compensada (en F3 se devuelve en formato `Q22.10`) | % HR | F3 (p. 25), F5 (p. 10) |
| $S_{RH}$, $S_T$ | Palabras digitales crudas de 20 bits entregadas por el `AHT20` para humedad relativa y temperatura | cuentas ($0 \le S < 2^{20}$) | F5 (Sección 5.3, p. 10) |
| $G(x)$ | Polinomio generador CRC-8 del `AHT20`: $x^8 + x^5 + x^4 + 1$ (hexadecimal `0x31`, semilla `0xFF`) | adimensional | F5 (p. 9) |
| $T_P$, $t_P$ | Temperatura pico de soldadura por reflujo (máx. 260 °C) y tiempo de permanencia en el pico | °C, s | F4 (p. 7), F5 (p. 5) |
| $h_{\text{solder}}$ | Altura mínima de la junta de soldadura tras reflujo para desacoplo mecánico del `BME280` ($\ge 50\ \mu$m) | $\mu$m | F4 (Sección 3.1, p. 7) |

#### 4. Conversión ADC, calibración en firmware y metrología de campo (Módulos 4 y 5)

| Símbolo | Significado técnico | Unidad SI / derivada | Fuente de referencia |
|---|---|---|---|
| $D_{\text{ADC}}$ | Código digital crudo entregado por el convertidor analógico-digital (12 bits en ESP32-S3: $0 \le D_{\text{ADC}} \le 4095$) | cuentas ADC | Cap. 12 |
| $V_{\text{ADC}}$ | Tensión analógica medida en el pin del ADC tras aplicar la curva de calibración de *eFuses* | mV o V | F7 (Tabla 5-6, p. 66), Cap. 12 |
| $V_{\text{exc}}$ | Tensión de alimentación aplicada al módulo sensor analógico | V | Cap. 12 |
| $\theta$ | Humedad volumétrica del medio poroso (puente con *Agronomía Cuantitativa*) | m³/m³ | Cap. 12 |
| $\hat{\theta}$ | Humedad volumétrica estimada por la ecuación de calibración programada en el firmware | m³/m³ | Cap. 12 |
| $\text{RMSE}$, $\text{MAE}$ | Raíz del error cuadrático medio y error absoluto medio de la curva implementada en firmware | m³/m³ (o unidad de la magnitud) | Caps. 12, 15 |
| $u_c$, $U_{95}$ | Incertidumbre típica combinada e incertidumbre expandida al 95 % de confianza ($k = 2$) | unidad de la magnitud | Caps. 8, 12, 15 |

### Nomenclatura técnica y convenciones de estilo

- **Terminología unificada:** Se emplea «sueño profundo» (*deep sleep*), «cargador de arranque» (*bootloader*), «tabla de particiones» (*partition table*), «resistencia *shunt*» (o resistencia de muestreo de corriente), «lectura en ráfaga» (*burst read*) y «rehidratación» (para el reacondicionamiento del polímero sensor de humedad).
- **Direcciones y registros:** Toda dirección I2C de 7 bits y todo desplazamiento de registro (*offset*) se expresan en notación hexadecimal con prefijo `0x` en fuente monoespaciada (`0x40`, `0x76`, `0x38`, `0xF4`, `0x6000_4038`). Los campos de bits se indican con corchetes siguiendo la convención de las hojas técnicas (`osrs_p[2:0]`, `GPIO_STRAPPING[5:0]`).
- **Puente entre libros sin duplicación:** En el Capítulo 12 se adoptan los símbolos $\theta$, $\hat{\theta}$, $T$, $\text{RMSE}$ y $U_{95}$ congelados en `libro-agronomia/00-indice-maestro.md` para que ambos volúmenes sean matemáticamente compatibles, restringiendo el desarrollo al circuito de excitación, el filtrado analógico, la conversión ADC en el ESP32-S3 y la implementación en C/ESP-IDF.
