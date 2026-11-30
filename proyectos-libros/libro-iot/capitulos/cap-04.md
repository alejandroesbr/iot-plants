# Capítulo 4 — Arquitectura de particiones en ESP-IDF, máquina de estados de arranque y autopruebas posarranque (*health checks*)

**Módulo 2 — Arquitectura de firmware resiliente y actualizaciones OTA en producción**

**Prerrequisitos:** las Secciones 1.2.1 y 1.2.4 y las Secciones 2.2.1 y 2.2.5.

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), secciones 4.1.2 y 5.7, Tabla 5-11 (pp. 38–39, 68–69).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulos 4 y 7 (pp. 400–406, 526–528).
- Espressif Systems (2026). *Partition Tables — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Partition_Tables.html` (**F10**).
- Espressif Systems (2026). *Over The Air Updates (OTA) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_OTA_Rollback.html` (**F11**).
- Espressif Systems (2026). *Bootloader — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Bootloader.html` (**F12**).
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- Espressif Systems (2026). *Watchdogs — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Watchdogs.html` (**F20**).

---

## 4.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Demostrar** cuantitativamente por qué un esquema ingenuo de dos ranuras de actualización remota (`ota_0` y `ota_1`) sin validación posarranque condena al bloqueo operativo (*soft-brick*) a cualquier nodo cuya nueva imagen supere la verificación sintáctica pero falle al inicializar buses periféricos, memoria o credenciales. Se verifica con la pregunta A1 y el caso de estudio 4.5.
2. **Diseñar** una tabla de particiones industrial sobre memoria Flash NOR SPI en ESP-IDF, satisfaciendo sin fragmentación interna las cotas de tamaño del cargador de arranque, el alineamiento de sectores de $4\ \text{KiB}$ (`0x1000`) para particiones `data`, el alineamiento de páginas MMU de $64\ \text{KiB}$ (`0x10000`) para particiones `app`, la separación entre configuraciones `nvs` dinámicas y de fábrica (`readonly`), y las restricciones de compatibilidad futura con *Secure Boot v2* y *anti-rollback*. Se verifica con las preguntas A2, A3 y los problemas B1 y B2.
3. **Modelar y programar** la máquina de estados determinista de arranque gobernada por la partición redundante `otadata` (`0x2000` bytes) y el tipo `esp_ota_img_states_t` (`ESP_OTA_IMG_NEW` $\to$ `ESP_OTA_IMG_PENDING_VERIFY` $\to$ `ESP_OTA_IMG_VALID` / `ESP_OTA_IMG_INVALID` / `ESP_OTA_IMG_ABORTED`), prediciendo la ranura seleccionada por el contador `ota_seq` y la resistencia a ciclos de borrado. Se verifica con la pregunta A4 y los problemas B3 y B4.
4. **Implementar** en lenguaje C (ESP-IDF) una ventana determinista y acotada en el tiempo de autopruebas posarranque (*health checks*) que audite memoria SRAM interna libre apta para DMA, montaje de particiones no volátiles y presencia eléctrica/lógica de esclavos en el bus I2C mediante `i2c_master_probe()` antes de confirmar la imagen con `esp_ota_mark_app_valid_cancel_rollback()`. Se verifica en la sección 4.3.2, la pregunta A5 y el problema B5.
5. **Auditar** automáticamente archivos CSV de tablas de particiones y secuencias de transición OTA mediante herramientas reproducibles en Python 3 antes de compilar o aprovisionar un lote de producción. Se verifica en la sección 4.3.3 y el caso de estudio 4.5.

### Alcance técnico

- **Incluye:** el modelo formal de fallos sintácticos frente a fallos funcionales en campañas OTA de flota, la geometría física de sectores Flash y páginas MMU del ESP32-S3, la estructura y reglas de generación de tablas de particiones en ESP-IDF v6.1.1, la arquitectura de doble sector de `otadata`, el autómata finito de estados `esp_ota_img_states_t`, el presupuesto temporal de diagnóstico posarranque frente al temporizador `RTC_WDT` del cargador de arranque y frente a microcortes de energía, y su codificación completa en C y Python.
- **No incluye:** la interacción detallada del *rollback* con fallos de *watchdog* de tarea o caídas de tensión durante la descarga, la protección *anti-rollback* por fusibles electrónicos (`EFUSE_SECURE_VERSION`) ni la verificación criptográfica de firmas RSA-PSS 3072 (que constituyen el núcleo del Capítulo 5); tampoco aborda el banco automatizado de inyección física de fallos OTA (Capítulo 6) ni la recuperación activa de buses I2C bloqueados por esclavos colgados (Sección 13.3.2).

---

## 4.2 Fundamento físico, matemático y normativo

### 4.2.1 Insuficiencia del esquema ingenuo de dos ranuras OTA sin validación posarranque

En los diseños embebidos elementales se asume con frecuencia que disponer de dos particiones de aplicación (`ota_0` y `ota_1`) más una partición selectora (`otadata`) basta por sí solo para lograr actualizaciones remotas seguras. Esta creencia confunde dos propiedades ortogonales de una imagen de firmware:

1. **Integridad sintáctica en reposo:** el archivo descargado en la ranura pasiva conserva una cabecera ejecutable válida para el SoC ESP32-S3, segmentos alineados, suma de verificación íntegra (y firma válida si aplica), de modo que `esp_ota_end()` y `esp_image_verify()` devuelven `ESP_OK` [F11, Sección *API Reference*].
2. **Operabilidad funcional en tiempo de ejecución:** el binario, una vez cargado en IRAM/DRAM y mapeado a través de `ICache`/`DCache` [F12, p. 1], inicializa con éxito los controladores de hardware reales de esa unidad física en campo, dispone de memoria dinámica suficiente para sus pilas de comunicación y conserva la capacidad de recibir futuras órdenes o actualizaciones.

En la configuración por defecto de ESP-IDF, la opción `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` se encuentra **deshabilitada** [F11, Sección *App OTA State*]. Bajo dicho régimen, cuando la aplicación en curso descarga un nuevo binario y llama a `esp_ota_set_boot_partition()`, la partición `otadata` registra la nueva ranura con el estado `ESP_OTA_IMG_UNDEFINED`. Al ejecutarse `esp_restart()`, el cargador de arranque de segunda etapa selecciona incondicionalmente esa ranura en todos los reinicios sucesivos porque `ESP_OTA_IMG_UNDEFINED` carece de restricciones de selección [F11, Tabla *App OTA State*].

Si la nueva imagen contiene un defecto lógico o de integración —por ejemplo, una asignación errónea de pines I2C para una revisión específica de PCB, un desbordamiento de pila al abrir una sesión TLS, un agotamiento de SRAM interna que impide levantar el controlador Wi-Fi o un bucle de reinicio (*boot loop*) posterior a la carga de segmentos—, el cargador de arranque volverá a cargar perpetuamente la misma imagen defectuosa tras cada pánico o reinicio por *watchdog*, dejando la imagen estable anterior intacta en la otra ranura pero **inalcanzable**.

Sea una flota homogénea o cuasihomogénea compuesta por $N_{\text{nodos}}$ dispositivos remotos sometidos a una campaña de actualización OTA. Sea $p_{\text{corrup}} \in [0,\ 1)$ la probabilidad de que la transferencia sufra truncamiento o corrupción de bits en tránsito (evento detectado por `esp_ota_end()`, que impide conmutar la partición de arranque), y sea $p_{\text{logico}} \in [0,\ 1)$ la probabilidad condicionada de que una imagen sintácticamente íntegra sufra un fallo funcional bloqueante al ejecutarse en el hardware de destino (por variabilidad de sublotes de componentes, estado previo en `nvs` o regresión de software). En un único intento de distribución sin *rollback* habilitado, la esperanza matemática del número de nodos inutilizados en campo $E[N_{\text{bloqueados}}]$ que exigirán rescate físico por puerto serie o USB (Secciones 2.2.4 y 2.2.5) es:

$$
E[N_{\text{bloqueados,sin\_rb}}] = N_{\text{nodos}} \cdot (1 - p_{\text{corrup}}) \cdot p_{\text{logico}}
\tag{4.1}
$$

donde:

- $E[N_{\text{bloqueados,sin\_rb}}]$ es el valor esperado de nodos que quedan atrapados ejecutando la imagen no operativa tras la campaña, en unidades de nodo;
- $N_{\text{nodos}}$ es el tamaño total de la flota alcanzada por el despliegue, adimensional;
- $p_{\text{corrup}}$ es la probabilidad de corrupción de transmisión o escritura detectada antes de invocar `esp_ota_set_boot_partition()`, adimensional;
- $p_{\text{logico}}$ es la probabilidad de fallo funcional posarranque en una imagen sintácticamente válida, adimensional.

Más aún, dado que los gestores comerciales de flota reintentan las descargas fallidas por red hasta completar la transferencia íntegra ($p_{\text{corrup}} \to 0$ tras múltiples reintentos), el número esperado de nodos bloqueados converge a $N_{\text{nodos}} \cdot p_{\text{logico}}$. Basta un defecto latente que afecte apenas a un sublote del $10\ \%$ en una red de $500$ nodos agrícolas dispersos para obligar a desmontar, abrir prensaestopas y reprogramar manualmente $50$ equipos. Habilitar `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` junto con una rutina exhaustiva de autopruebas posarranque convierte un fallo catastrófico e irreversible en una transición transitoria de pocos segundos de regreso al último firmware verificado.

### 4.2.2 Geometría de memoria Flash, alineamiento MMU y diseño de la tabla de particiones

En la arquitectura del ESP32-S3, la memoria Flash SPI externa o integrada en encapsulado (`ESP32-S3FN8`, `ESP32-S3R8`, etc.) se gobierna bajo dos granularidades físicas impuestas por el controlador de memoria y la unidad de gestión de memoria (MMU):

1. **Sector mínimo de borrado NOR Flash ($S_{\text{sec}} = 4096\ \text{B} = \text{0x1000}$):** toda dirección de inicio (*offset*) de partición en la Flash debe ser múltiplo entero de $4\ \text{KiB}$, y el tamaño de las particiones `app` (así como el de los sectores borrables de `data`) debe alinearse también a múltiplos de $4\ \text{KiB}$ [F10, Sección *Offset & Size*; F07, Tabla 5-11, p. 68].
2. **Página de mapeo virtual de la MMU ($S_{\text{MMU}} = 65\,536\ \text{B} = \text{0x10000}$):** el SoC mapea hasta $32\ \text{MB}$ del bus de instrucciones (`ICache`, `0x4200_0000`–`0x43FF_FFFF`) y hasta $32\ \text{MB}$ del bus de datos (`DCache`, `0x3C00_0000`–`0x3DFF_FFFF`) hacia la memoria externa en bloques individuales e indivisibles de $64\ \text{KiB}$ [F08, Sección 4.3.3.1 y Tabla 4.3-2, pp. 404–405]. En consecuencia, toda partición de tipo ejecutable `app` (`0x00`) **debe comenzar obligatoriamente en un desplazamiento múltiplo exacto de $64\ \text{KiB}$ (`0x10000`)** [F10, Sección *Offset & Size*].

El cargador de arranque de segunda etapa (*Second Stage Bootloader*) se aloja siempre en la dirección física base $O_{\text{BL}} = \text{0x0}$ de la memoria Flash [F12, Sección *Bootloader*], mientras que la tabla de particiones binaria se ubica en el desplazamiento configurable $O_{\text{PT}}$ (`CONFIG_PARTITION_TABLE_OFFSET`, cuyo valor por defecto en ESP-IDF es `0x8000` = $32\ \text{KiB}$) [F10, Sección *Overview*]. La tabla de particiones ocupa exactamente un sector completo de $4\ \text{KiB}$ (`0x1000` bytes): reserva `0xC00` bytes ($3072\ \text{B}$) para almacenar hasta $95$ entradas descriptoras y añade a continuación una suma de verificación MD5 que el cargador de arranque comprueba en cada encendido (`CONFIG_PARTITION_TABLE_MD5`), vedando cualquier otra partición antes de $O_{\text{PT}} + \text{0x1000}$ [F10, Secciones *Overview* y *MD5 Checksum*].

De esta disposición se desprende la cota estricta para el tamaño binario máximo admisible del cargador de arranque de segunda etapa, $L_{\text{BL,max}}$ [F10, Sección *SubType*; F12, Sección *Bootloader Size*]:

$$
L_{\text{BL}} \le L_{\text{BL,max}} = \min\left(O_{\text{PT}} - O_{\text{BL}},\; L_{\text{BL,SBv2}}\right)
\tag{4.2}
$$

donde:

- $L_{\text{BL}}$ es el tamaño compilado del binario del cargador de arranque de segunda etapa (incluido su sector de firma si se habilita *Secure Boot v2*), en B;
- $O_{\text{PT}}$ es el desplazamiento en Flash de la tabla de particiones (`CONFIG_PARTITION_TABLE_OFFSET`), en B;
- $O_{\text{BL}} = 0\ \text{B}$ es la dirección de inicio del cargador de arranque primario en el ESP32-S3, en B;
- $L_{\text{BL,SBv2}}$ es el límite absoluto de búfer impuesto por *Secure Boot v2*, igual a $65\,536\ \text{B}$ (`0x10000`) para el cuerpo del cargador más $4096\ \text{B}$ (`0x1000`) para su bloque de firma ($69\,632\ \text{B}$ = `0x11000` en total cuando *Secure Boot v2* está activo; sin él no aplica dicho tope de búfer) [F12, Sección *Bootloader Size*].

La Ec. (4.2) explica un escollo clásico al evolucionar un prototipo hacia producción: con el valor por defecto $O_{\text{PT}} = \text{0x8000}$ ($32\,768\ \text{B}$), activar simultáneamente *Secure Boot v2*, cifrado de Flash y registros de depuración hace que $L_{\text{BL}}$ desborde los $32\ \text{KiB}$ y aborte la compilación [F12, Sección *Bootloader Size*]. Como la modificación remota de la tabla de particiones pertenece al **modo de actualización inseguro (*Unsafe update mode*)** —donde un corte eléctrico durante la copia final desde la partición temporal deja el equipo irrecuperable [F11, Sección *OTA Process Overview*]—, un diseño industrial previsor fija $O_{\text{PT}} = \text{0x11000}$ ($68\ \text{KiB}$) desde la primera versión en fábrica, concediendo desde el origen el techo completo de `0x10000` bytes al binario del *bootloader* más `0x1000` bytes a su sector de firma.

Sea una secuencia ordenada de $M$ particiones $(k = 1, 2, \dots, M)$ declaradas con desplazamientos automáticos tras la tabla de particiones, definiendo la frontera inicial como $O_0 + L_0 = O_{\text{PT}} + 4096$. La herramienta oficial `gen_esp32part.py` asigna el desplazamiento de inicio $O_k$ y genera un hueco muerto de fragmentación por alineamiento $\Delta_{\text{pad},k}$ conforme a:

$$
O_k = \left\lceil \frac{O_{k-1} + L_{k-1}}{A_k} \right\rceil A_k, \qquad \Delta_{\text{pad},k} = O_k - (O_{k-1} + L_{k-1})
\tag{4.3}
$$

donde:

- $O_k$ es la dirección física de inicio de la $k$-ésima partición en la memoria Flash, en B;
- $L_{k-1}$ es la longitud asignada a la partición inmediata anterior, en B;
- $A_k$ es el módulo de alineamiento obligatorio según el tipo de la $k$-ésima partición: $A_k = 65\,536\ \text{B}$ (`0x10000`) cuando el tipo es `app` (`0x00`), y $A_k = 4096\ \text{B}$ (`0x1000`) cuando el tipo es `data` (`0x01`) [F10, Sección *Offset & Size*];
- $\Delta_{\text{pad},k}$ es el espacio de memoria Flash inutilizado antes de la partición $k$ por redondeo al siguiente múltiplo de $A_k$, en B.

Para cerrar el mapa de memoria sobre un dispositivo con capacidad física total $C_{\text{flash}}$ y dimensionar $K_{\text{OTA}} \ge 2$ ranuras simétricas de aplicación que alojen un binario actual de tamaño $L_{\text{bin}}$ con un factor de reserva de crecimiento evolutivo $\gamma_{\text{crec}} \ge 0$ (más $4096\ \text{B}$ adicionales para el sector de firma y redondeo de página MMU cuando en el Capítulo 5 se habilite firma de imágenes), deben satisfacerse simultáneamente:

$$
O_M + L_M \le C_{\text{flash}}, \qquad L_{\text{app}} = 65\,536 \cdot \left\lceil \frac{L_{\text{bin}} \cdot (1 + \gamma_{\text{crec}}) + 4096}{65\,536} \right\rceil
\tag{4.4}
$$

donde:

- $O_M + L_M$ es la dirección final del último sector asignado en la tabla de particiones, en B;
- $C_{\text{flash}}$ es la capacidad total de la memoria Flash configurada en `CONFIG_ESPTOOLPY_FLASHSIZE` (p. ej., $4\,194\,304\ \text{B}$ para $4\ \text{MiB}$ u $8\,388\,608\ \text{B}$ para $8\ \text{MiB}$), en B;
- $L_{\text{app}}$ es el tamaño idéntico asignado a cada ranura `ota_0`, `ota_1`, …, redondeado aquí a múltiplos de página MMU ($64\ \text{KiB}$, lo que garantiza automáticamente ser múltiplo de sector de $4\ \text{KiB}$ y conserva alineadas todas las ranuras consecutivas con $\Delta_{\text{pad},k} = 0$), en B;
- $L_{\text{bin}}$ es el tamaño actual de la imagen compilada de la aplicación sin firmar, en B;
- $\gamma_{\text{crec}}$ es el margen adimensional de expansión funcional previsto para el ciclo de vida del producto.

La Tabla 4.1 resume las particiones esenciales y sus reglas normativas extraídas de **F10** y **F11** para un nodo IoT de grado industrial.

**Tabla 4.1 — Tipos, subtipos, restricciones geométricas y banderas de particiones en ESP-IDF (según F10 y F11).**

| Etiqueta típica | `Type` (código) | `SubType` (código) | Alineamiento $A_k$ | Tamaño mínimo / obligatorio | Reglas normativas y función en arquitectura resiliente |
|---|---|---|---|---|---|
| `otadata` | `data` (`0x01`) | `ota` (`0x00`) | $4\ \text{KiB}$ (`0x1000`) | Exactamente `0x2000` ($8\ \text{KiB}$, 2 sectores) | Almacena `ota_seq` y estado `esp_ota_img_states_t`. Prohibido aplicar bandera `readonly`. Se cifra siempre de forma automática si se activa *Flash Encryption* (F10, F11). |
| `nvs_keys` | `data` (`0x01`) | `nvs_keys` (`0x04`) | $4\ \text{KiB}$ (`0x1000`) | `0x1000` ($4\ \text{KiB}$, 1 sector) | Almacena las claves criptográficas para cifrado de particiones `nvs`. Cifrada automáticamente por hardware al activar *Flash Encryption* (F10). |
| `nvs_factory` | `data` (`0x01`) | `nvs` (`0x02`) | $4\ \text{KiB}$ (`0x1000`) | Mínimo `0x1000` ($4\ \text{KiB}$) en solo lectura | Constantes de calibración metrológica, número de serie e identidad de fábrica. Protegida con bandera `readonly` (cualquier intento de escritura retorna `ESP_ERR_NOT_ALLOWED`; F10). |
| `nvs` | `data` (`0x01`) | `nvs` (`0x02`) | $4\ \text{KiB}$ (`0x1000`) | Mín. recomendado `0x3000` ($12\ \text{KiB}$); por defecto `0x6000` ($24\ \text{KiB}$) | Calibración de RF/PHY por dispositivo, credenciales Wi-Fi y contadores persistentes de diagnóstico. No debe marcarse con `encrypted` crudo en CSV (usa cifrado NVS vía `nvs_keys`; F10). |
| `ota_0`, `ota_1` | `app` (`0x00`) | `ota_0` (`0x10`), `ota_1` (`0x11`) | $64\ \text{KiB}$ (`0x10000`) | Múltiplo de $4\ \text{KiB}$ ($L_{\text{app}}$ según Ec. 4.4) | Ranuras activas/pasivas en rotación *round-robin* (soportadas hasta `ota_15`, `0x1F`). Se cifran siempre automáticamente con *Flash Encryption* (F10, F11). |
| `factory` / `test` | `app` (`0x00`) | `factory` (`0x00`) / `test` (`0x20`) | $64\ \text{KiB}$ (`0x10000`) | Múltiplo de $4\ \text{KiB}$ | **Advertencia crítica:** incompatibles con el esquema *anti-rollback*; si se habilitará `CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK` (Cap. 5), la tabla **no debe incluir** subtipos `factory` ni `test` (F11, Sección *Anti-rollback*). |
| `coredump` | `data` (`0x01`) | `coredump` (`0x03`) | $4\ \text{KiB}$ (`0x1000`) | $\ge 64\ \text{KiB}$ (`0x10000` típico) | Volcado post-mortem de registros y pilas de tareas ante pánico. Prohibida la bandera `readonly`; admite bandera `encrypted` (F10). |
| `telemetry` | `data` (`0x01`) | `littlefs` (`0x83`), `spiffs` (`0x82`) o `fat` (`0x81`) | $4\ \text{KiB}$ (`0x1000`) | Según cola local requerida | Almacenamiento circular de muestras ambientales durante cortes de enlace inalámbrico. Admite bandera `encrypted` (F10). |

Respecto a la longevidad física de la memoria Flash integrada en los SoCs de la serie ESP32-S3, la hoja técnica especifica una resistencia mínima de $N_{\text{PE,min}} = 100\,000$ ciclos de programación/borrado por sector y una retención de datos $T_{\text{RET}} \ge 20\ \text{años}$ [F07, Tabla 5-11, p. 68]. En una campaña OTA completa con *rollback* habilitado ocurren hasta $n_{\text{esc,ota}}$ actualizaciones de estado sobre `otadata` ($n_{\text{esc,ota}} = 3$: paso a `ESP_OTA_IMG_NEW` al cerrar descarga, cambio a `ESP_OTA_IMG_PENDING_VERIFY` en el *bootloader* y confirmación a `ESP_OTA_IMG_VALID` en la aplicación [F11, Sección *Rollback Process*]). Acotando de forma conservadora el desgaste sobre los dos sectores de `otadata` a una frecuencia media de despliegue $f_{\text{OTA}}$ (actualizaciones por año), la vida útil por desgaste de escritura $T_{\text{vida,otadata}}$ cumple:

$$
T_{\text{vida,otadata}} \ge \frac{N_{\text{PE,min}}}{n_{\text{esc,ota}} \cdot f_{\text{OTA}}}
\tag{4.5}
$$

donde:

- $T_{\text{vida,otadata}}$ es la cota inferior conservadora de años de servicio antes de agotar la resistencia de borrado de `otadata` (incluso bajo la hipótesis pesimista de que las $n_{\text{esc,ota}}$ transiciones recayeran sobre el mismo sector antes de alternar), en años;
- $N_{\text{PE,min}} = 100\,000$ es el mínimo garantizado de ciclos de borrado/programación de la Flash, en ciclos;
- $n_{\text{esc,ota}}$ es el número de reescrituras de estado en `otadata` por campaña OTA, en ciclos/actualización;
- $f_{\text{OTA}}$ es la tasa anual de campañas OTA enviadas al nodo, en actualizaciones/año.

Incluso con $f_{\text{OTA}} = 52$ actualizaciones/año (una por semana) y $n_{\text{esc,ota}} = 3$, la Ec. (4.5) arroja $T_{\text{vida,otadata}} \ge 641\ \text{años}$, muy por encima del límite físico de retención de carga $T_{\text{RET}} = 20\ \text{años}$. Por el contrario, si un error de programación invocase `esp_ota_set_boot_partition()` dentro de un bucle de reinicio cada $5\ \text{s}$, los $100\,000$ ciclos se agotarían en menos de $6\ \text{días}$.

### 4.2.3 Máquina de estados determinista de `otadata` y selección de ranura en el arranque

La partición `otadata` mide exactamente dos sectores Flash (`0x2000` = $8192\ \text{B}$) con un propósito específico de tolerancia a fallos eléctricos: cada sector se borra y escribe de manera independiente con información homóloga, incorporando un contador monotónico de secuencia `ota_seq` [F11, Secciones *OTA Data Partition* y *App Rollback*]. Si la alimentación cae en mitad del borrado de $70$ a $500\ \text{ms}$ de uno de los dos sectores [F07, Tabla 5-11, p. 68], el otro sector conserva íntegro el registro válido anterior; si ambos sectores contienen registros íntegros pero discrepantes, el cargador de arranque compara sus contadores `ota_seq` y obedece al más reciente [F11, Sección *OTA Data Partition*].

Cuando un dispositivo sale de línea de producción con `otadata` completamente borrada (todos sus bytes en `0xFF`), el cargador de arranque de segunda etapa ejecuta la partición `factory` si existe en la tabla o, en ausencia de `factory` (como ocurre en nuestra tabla industrial compatible con *anti-rollback*), arranca directamente desde la primera ranura OTA disponible (`ota_0`) [F11, Sección *OTA Data Partition*]. Una vez iniciadas las actualizaciones OTA sobre un conjunto de $K_{\text{OTA}}$ particiones (`ota_0`, `ota_1`, …, `ota_{K-1}`), el contador `ota_seq` $\in \mathbb{Z}^+$ selecciona la ranura objetivo en orden cíclico (*round-robin*) mediante la relación modular:

$$
i_{\text{slot}}(\text{ota\_seq}) = (\text{ota\_seq} - 1) \bmod K_{\text{OTA}}
\tag{4.6}
$$

donde:

- $i_{\text{slot}} \in \{0, 1, \dots, K_{\text{OTA}} - 1\}$ es el índice de la partición `ota_i` apuntada por el registro activo de `otadata`, adimensional;
- $\text{ota\_seq} \ge 1$ es el contador entero de secuencia almacenado en `otadata` tras al menos una conmutación OTA, adimensional;
- $K_{\text{OTA}}$ es el número total de particiones de aplicación con subtipo `ota_x` definidas en la tabla de particiones (devuelto en tiempo de ejecución por `esp_ota_get_app_partition_count()`), adimensional.

Con `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` habilitado tanto en el cargador de arranque como en la aplicación, la elegibilidad de cada ranura queda regida por el autómata finito determinista sobre `esp_ota_img_states_t` que se formaliza en la Tabla 4.2 [F11, Secciones *App OTA State*, *Rollback Process* y *Where the States Are Set*].

**Tabla 4.2 — Máquina de estados de una ranura OTA (`esp_ota_img_states_t`) con `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y` (según F11).**

| Estado actual en `otadata` | Quién escribe este estado | Regla de selección en el *bootloader* (2.ª etapa) | Evento disparador | Estado siguiente resultante y efecto en el sistema |
|---|---|---|---|---|
| *(Borrado `0xFF`)* | Fábrica / `erase_otadata` | Sin `otadata` activa: arranca `factory` o, si no existe, `ota_0` | Descarga OTA + `esp_ota_set_boot_partition()` | Ranura destino pasa a `ESP_OTA_IMG_NEW` con `ota_seq` inicializado. |
| `ESP_OTA_IMG_NEW` | `esp_ota_set_boot_partition()` | Seleccionable **una única vez** | Reinicio (`esp_restart()`) y lectura por *bootloader* | El *bootloader* sobreescribe de inmediato `otadata` a `ESP_OTA_IMG_PENDING_VERIFY` **antes** de ceder el control a la imagen cargada. |
| `ESP_OTA_IMG_PENDING_VERIFY` | *Bootloader* de 2.ª etapa | **No seleccionable** en un reinicio ulterior | **Caso A:** autoprueba exitosa + `esp_ota_mark_app_valid_cancel_rollback()` | Pasa a `ESP_OTA_IMG_VALID`. La nueva versión queda confirmada permanentemente. |
| `ESP_OTA_IMG_PENDING_VERIFY` | *Bootloader* de 2.ª etapa | **No seleccionable** en un reinicio ulterior | **Caso B:** fallo detectado en autoprueba + `esp_ota_mark_app_invalid_rollback_and_reboot()` | Pasa a `ESP_OTA_IMG_INVALID` y ejecuta `esp_restart()`; el *bootloader* arranca la aplicación previa válida. |
| `ESP_OTA_IMG_PENDING_VERIFY` | *Bootloader* de 2.ª etapa | **No seleccionable** en un reinicio ulterior | **Caso C:** pánico de CPU, disparo de *watchdog* o corte eléctrico antes de confirmar | En el siguiente arranque, el *bootloader* detecta `ESP_OTA_IMG_PENDING_VERIFY`, lo reescribe a `ESP_OTA_IMG_ABORTED` y revierte a la partición previa válida. |
| `ESP_OTA_IMG_VALID` | `esp_ota_mark_app_valid_cancel_rollback()` | Sin restricción; elegible en todos los reinicios futuros | Operación normal y reinicios ordinarios | Permanece en `ESP_OTA_IMG_VALID` (habilita además iniciar futuras descargas con `esp_ota_begin()`). |
| `ESP_OTA_IMG_INVALID` / `ESP_OTA_IMG_ABORTED` | Aplicación (rechazo explícito) / *Bootloader* (reinicio sin confirmar) | **Bloqueada permanentemente** para el arranque automático | Nueva descarga OTA sobre esa ranura pasiva (o rescate explícito con `esp_ota_get_last_invalid_partition()`) | Se sobrescribe el binario en la ranura pasiva y `esp_ota_set_boot_partition()` restablece `ESP_OTA_IMG_NEW`. |
| `ESP_OTA_IMG_UNDEFINED` | `esp_ota_set_boot_partition()` solo si `ROLLBACK_ENABLE=n` | Sin restricción; se arranca siempre | N/A cuando `ROLLBACK_ENABLE=y` | No utilizado cuando el *rollback* automático está activo. |

Dos invariantes de la API `esp_ota_ops.h` documentados en **F11** blindan la consistencia de esta máquina de estados:

1. **Prohibición de encadenar una actualización desde un firmware no verificado:** si la aplicación en ejecución aún permanece en `ESP_OTA_IMG_PENDING_VERIFY` e intenta invocar `esp_ota_begin()` para descargar otro binario sobre la ranura pasiva (lo que destruiría la única copia de respaldo funcional), `esp_ota_begin()` aborta de inmediato devolviendo `ESP_ERR_OTA_ROLLBACK_INVALID_STATE` [F11, descripción de `esp_ota_begin()`].
2. **Verificación previa de viabilidad de retorno:** antes de invalidar la imagen en curso, `esp_ota_check_rollback_is_possible()` (y la propia `esp_ota_mark_app_invalid_rollback()`) inspecciona si existe en Flash al menos otra partición `app` con registro válido en `otadata` (ni `UNDEFINED`, ni `INVALID`, ni `ABORTED`, con CRC correcto e imagen íntegra). Si el nodo fue grabado por cable únicamente en `ota_0` sin imagen previa en `ota_1`, la función retorna `ESP_ERR_OTA_ROLLBACK_FAILED` en lugar de dejar el dispositivo sin ninguna partición arrancable [F11, descripción de `esp_ota_mark_app_invalid_rollback()` y `esp_ota_check_rollback_is_possible()`].

### 4.2.4 Acotación temporal de la ventana de autopruebas posarranque (*health checks*)

El diseño de la rutina de diagnóstico ejecutada durante `ESP_OTA_IMG_PENDING_VERIFY` está gobernado por dos cotas temporales contrapuestas:

1. **Vigilancia hardware de arranque (`RTC_WDT`):** al encenderse el SoC se activan por hardware `MWDT0` y `RTC_WDT`; el cargador de arranque los desactiva inicialmente pero, si `CONFIG_BOOTLOADER_WDT_ENABLE` permanece activo (comportamiento por defecto y obligatorio en producción), reactiva `RTC_WDT` con una ventana predeterminada $T_{\text{RWDT,BL}} = 9000\ \text{ms}$ (`CONFIG_BOOTLOADER_WDT_TIME_MS`) que supervisa todo el tránsito desde el *bootloader* hasta la invocación de `app_main()` (donde se desactiva salvo que se configure `CONFIG_BOOTLOADER_WDT_DISABLE_IN_USER_CODE`) [F12, Sección *Watchdog*; F20, Sección *Hardware Watchdog Timers*]. A partir de `app_main()`, el temporizador de tareas (`TWDT`, sobre `MWDT0`) vigila las tareas de inactividad con ventana `CONFIG_ESP_TASK_WDT_TIMEOUT_S` [F20, Sección *Task Watchdog Timer*].
2. **Vulnerabilidad ante cortes de energía fortuitos durante la ventana pendiente:** como advierte expresamente **F11** (*Unexpected Reset*: *«Perform the self-test procedure as quickly as possible, to prevent rollback due to power loss»*), cualquier interrupción eléctrica o reinicio externo que ocurra mientras el estado sigue siendo `ESP_OTA_IMG_PENDING_VERIFY` hará que el *bootloader* marque la nueva imagen como `ESP_OTA_IMG_ABORTED` en el siguiente encendido, provocando un **falso *rollback*** aunque el firmware nuevo fuese completamente sano.

Por consiguiente, si el autodiagnóstico consta de $m$ comprobaciones locales deterministas con tiempos máximos acotados $t_{\text{chk},i}$ ($i = 1, \dots, m$), deben cumplirse las desigualdades de presupuesto temporal:

$$
t_{\text{boot,BL}} + t_{\text{init,OS}} < T_{\text{RWDT,BL}}, \qquad t_{\text{diag}} = \sum_{i=1}^{m} t_{\text{chk},i} \le T_{\text{diag,max}}
\tag{4.7}
$$

donde:

- $t_{\text{boot,BL}}$ es el tiempo invertido por la ROM y el *bootloader* de segunda etapa en verificar cabeceras/firmas y cargar segmentos IRAM/DRAM, en s;
- $t_{\text{init,OS}}$ es el tiempo de inicialización del entorno C, memorias caché y planificador FreeRTOS antes de entrar en `app_main()`, en s;
- $T_{\text{RWDT,BL}}$ es el umbral del `RTC_WDT` del *bootloader* ($9{,}0\ \text{s}$ por defecto), en s;
- $t_{\text{chk},i}$ es la duración máxima acotada por *timeout* de la $i$-ésima prueba de salud posarranque ejecutada en `app_main()`, en s;
- $t_{\text{diag}}$ y $T_{\text{diag,max}}$ son la duración total efectiva y el techo de diseño admisible de la ventana `ESP_OTA_IMG_PENDING_VERIFY`, en s.

Modelando las caídas fortuitas de alimentación (o microcortes en redes rurales e instalaciones solares sin respaldo cargado) como un proceso homogéneo de Poisson con tasa media de llegada $\lambda_{\text{corte}}$ (eventos por segundo), la probabilidad $P_{\text{falso\_rb}}$ de sufrir al menos un corte eléctrico durante la ventana $t_{\text{diag}}$ y perder injustamente la actualización en un nodo viene dada por:

$$
P_{\text{falso\_rb}}(t_{\text{diag}}) = 1 - e^{-\lambda_{\text{corte}} \cdot t_{\text{diag}}}
\tag{4.8}
$$

donde:

- $P_{\text{falso\_rb}}(t_{\text{diag}})$ es la probabilidad de falso *rollback* por corte eléctrico fortuito durante la ventana de verificación, adimensional;
- $\lambda_{\text{corte}}$ es la tasa media de interrupciones de alimentación del emplazamiento, en $\text{s}^{-1}$;
- $t_{\text{diag}}$ es el lapso transcurrido entre la escritura de `ESP_OTA_IMG_PENDING_VERIFY` por el *bootloader* y la escritura de `ESP_OTA_IMG_VALID` por `esp_ota_mark_app_valid_cancel_rollback()`, en s.

La Ec. (4.8) dicta un principio arquitectónico crucial: **la confirmación posarranque solo debe depender de invariantes locales del propio nodo** (integridad de montajes `nvs`/`nvs_factory`, reserva mínima de memoria SRAM interna para pilas RF/TLS, inicialización sin error del controlador Wi-Fi/red y presencia eléctrica/lógica en el bus I2C de los sensores y monitores soldados en placa con tiempos de espera de decenas de milisegundos). Condicionar `esp_ota_mark_app_valid_cancel_rollback()` a establecer conexión TCP/TLS con un servidor en la nube o con un *router* externo introduce dos defectos graves: multiplica $t_{\text{diag}}$ por varios órdenes de magnitud (elevando $P_{\text{falso\_rb}}$ en la Ec. 4.8) y provoca que una caída temporal de Internet en la finca tras una actualización masiva fuerce el *rollback* simultáneo de toda la flota aunque el nuevo firmware funcione perfectamente.

---

## 4.3 Implementación práctica paso a paso

### 4.3.1 Diseño de tabla de particiones CSV de grado industrial para Flash de 8 MiB

Aplicando las ecuaciones (4.2), (4.3) y (4.4) sobre un módulo estándar de grado industrial con $8\ \text{MiB}$ de memoria Flash (`0x800000` = $8\,388\,608\ \text{B}$, tal como `ESP32-S3-WROOM-1-N8` o `ESP32-S3FN8`), configuramos en `sdkconfig` las directrices:

```yaml
# Opciones clave de Kconfig (sdkconfig.defaults) para el Capítulo 4
CONFIG_ESPTOOLPY_FLASHSIZE_8MB=y
CONFIG_PARTITION_TABLE_CUSTOM=y
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions_industrial_8mb.csv"
CONFIG_PARTITION_TABLE_OFFSET=0x11000
CONFIG_PARTITION_TABLE_MD5=y
CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y
CONFIG_BOOTLOADER_WDT_ENABLE=y
CONFIG_BOOTLOADER_WDT_TIME_MS=9000
```

La elección deliberada de `CONFIG_PARTITION_TABLE_OFFSET=0x11000` ($68\ \text{KiB}$) reserva de `0x000000` a `0x011000` para el cargador de arranque primario (cubriendo los $64\ \text{KiB}$ máximos admisibles por *Secure Boot v2* más los $4\ \text{KiB}$ de su bloque de firma; **F12**, Sección *Bootloader Size*). Entre el final de la tabla de particiones (`0x012000`) y el siguiente borde de página MMU de $64\ \text{KiB}$ (`0x020000`) quedan exactamente `0x00E000` bytes ($56\ \text{KiB} = 14$ sectores de $4\ \text{KiB}$). Alojando en esa franja exactamente `otadata` ($8\ \text{KiB}$), `nvs_keys` ($4\ \text{KiB}$), `nvs_factory` ($12\ \text{KiB}$) y `nvs` ($32\ \text{KiB}$), la suma vale $8 + 4 + 12 + 32 = 56\ \text{KiB}$, haciendo aterrizar `ota_0` de forma exacta en `0x020000` con **cero bytes desperdiciados por alineamiento ($\Delta_{\text{pad}} = 0\ \text{B}$)** en toda la Flash:

```yaml
# Archivo: partitions_industrial_8mb.csv
# Requiere CONFIG_PARTITION_TABLE_OFFSET=0x11000 y Flash de 8 MiB (0x800000)
# Name,        Type, SubType,  Offset,   Size,     Flags
otadata,       data, ota,      0x012000, 0x002000,
nvs_keys,      data, nvs_keys, 0x014000, 0x001000,
nvs_factory,   data, nvs,      0x015000, 0x003000, readonly
nvs,           data, nvs,      0x018000, 0x008000,
ota_0,         app,  ota_0,    0x020000, 0x300000,
ota_1,         app,  ota_1,    0x320000, 0x300000,
coredump,      data, coredump, 0x620000, 0x010000, encrypted
telemetry,     data, littlefs, 0x630000, 0x1D0000, encrypted
```

Obsérvense tres decisiones técnicas verificadas en **F10** y **F11**:
- No se declara partición `factory` ni `test`, dejando la tabla lista para activar `CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK` en el Capítulo 5 sin reparticionar equipos en campo [F11, Sección *Anti-rollback*].
- No se añade la bandera `encrypted` a `nvs` ni a `nvs_factory`, porque el cifrado Flash crudo por hardware (`XTS-AES`) es incompatible con las escrituras parciales del subsistema NVS; cuando se habilita cifrado NVS, este emplea su propio motor apoyado en la partición `nvs_keys` (la cual, junto con `otadata`, `ota_0` y `ota_1`, sí es cifrada automáticamente por hardware cuando se activa *Flash Encryption*) [F10, Sección *Flags*].
- `nvs_factory` lleva la bandera `readonly`, blindando a nivel de API (`ESP_ERR_NOT_ALLOWED`) las constantes de calibración grabadas en fin de línea frente a corrupciones accidentales del firmware de aplicación [F10, Sección *Flags*].

### 4.3.2 Implementación en C (ESP-IDF) de la ventana de autopruebas posarranque (*health checks*)

El siguiente módulo en C para ESP-IDF v6.1.1 implementa el protocolo completo de verificación posarranque.

**Suposiciones explícitas y modos de fallo del fragmento de firmware:**
- Se asume compilación con `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y`, incluyendo las cabeceras estándar de ESP-IDF `esp_ota_ops.h`, `esp_partition.h`, `esp_heap_caps.h`, `nvs_flash.h` y el controlador maestro `driver/i2c_master.h` documentado en **F19**.
- El bus I2C ya ha sido instanciado previamente con `i2c_new_master_bus()` y cuenta con resistencias externas de *pull-up* en `SCL` y `SDA` [F19, Sección *I2C Master Probe*]; cada dirección crítica se interroga mediante `i2c_master_probe()` con un tiempo máximo estricto (`50 ms`), diferenciando ausencia/fallo del chip (`ESP_ERR_NOT_FOUND` por `NACK`) de un cortocircuito o retención en bajo del bus (`ESP_ERR_TIMEOUT`) [F19, descripción de `i2c_master_probe()`].
- **Advertencia crítica de diseño:** si `esp_ota_check_rollback_is_possible()` devuelve `false` (por ejemplo, en el primer encendido en fábrica cuando solo `ota_0` contiene firmware), invocar `esp_ota_mark_app_invalid_rollback_and_reboot()` fallaría con `ESP_ERR_OTA_ROLLBACK_FAILED` [F11]; el código detecta explícitamente esa condición y entra en modo seguro degradado sin provocar un bucle inútil de reinicios.

```c
/* Ventana determinista de autopruebas posarranque y confirmación OTA (Capítulo 4).
 * Fuentes: ESP-IDF v6.1.1 Partition Tables (F10), OTA Rollback (F11) e I2C Master (F19).
 */
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include "esp_err.h"
#include "esp_log.h"
#include "esp_ota_ops.h"
#include "esp_partition.h"
#include "esp_heap_caps.h"
#include "nvs_flash.h"
#include "nvs.h"
#include "driver/i2c_master.h"

#define HC_I2C_PROBE_TIMEOUT_MS          50
#define HC_MIN_INTERNAL_FREE_BYTES       (64U * 1024U)
#define HC_MIN_INTERNAL_LARGEST_BLK      (32U * 1024U)

typedef struct {
    i2c_master_bus_handle_t i2c_bus;
    const uint16_t         *critical_i2c_addrs;
    size_t                  critical_i2c_count;
    const char             *ro_nvs_label;       /* p. ej., "nvs_factory" */
    const char             *ro_nvs_namespace;   /* p. ej., "hw_cal" */
} s3_health_policy_t;

static const char *TAG = "OTA_HEALTH";

static esp_err_t hc_verify_internal_memory(void)
{
    const size_t free_int = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const size_t max_blk  = heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);

    ESP_LOGI(TAG, "SRAM interna libre=%u B | mayor bloque contiguo=%u B",
             (unsigned)free_int, (unsigned)max_blk);

    if ((free_int < HC_MIN_INTERNAL_FREE_BYTES) || (max_blk < HC_MIN_INTERNAL_LARGEST_BLK)) {
        ESP_LOGE(TAG, "Fallo de memoria: SRAM insuficiente para pilas Wi-Fi/TLS y DMA");
        return ESP_ERR_NO_MEM;
    }
    return ESP_OK;
}

static esp_err_t hc_verify_partitions_and_ro_nvs(const s3_health_policy_t *pol)
{
    /* Verifica existencia de particiones críticas en tabla activa (F10) */
    const esp_partition_t *pt_ota = esp_partition_find_first(
        ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_OTA, NULL);
    const esp_partition_t *pt_cd  = esp_partition_find_first(
        ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_COREDUMP, NULL);

    if ((pt_ota == NULL) || (pt_ota->size != 0x2000U) || (pt_cd == NULL)) {
        ESP_LOGE(TAG, "Geometria de particiones invalida (otadata o coredump ausente)");
        return ESP_ERR_NOT_FOUND;
    }

    if ((pol->ro_nvs_label != NULL) && (pol->ro_nvs_namespace != NULL)) {
        esp_err_t err = nvs_flash_init_partition(pol->ro_nvs_label);
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Fallo al montar particion readonly '%s': %s",
                     pol->ro_nvs_label, esp_err_to_name(err));
            return err;
        }
        nvs_handle_t h_ro = 0;
        err = nvs_open_from_partition(pol->ro_nvs_label, pol->ro_nvs_namespace,
                                      NVS_READONLY, &h_ro);
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Espacio de nombres '%s' inaccesible en '%s': %s",
                     pol->ro_nvs_namespace, pol->ro_nvs_label, esp_err_to_name(err));
            return err;
        }
        nvs_close(h_ro);
    }
    return ESP_OK;
}

static esp_err_t hc_verify_i2c_peripherals(const s3_health_policy_t *pol)
{
    if ((pol->i2c_bus == NULL) || (pol->critical_i2c_addrs == NULL)) {
        return ESP_OK;
    }
    for (size_t i = 0; i < pol->critical_i2c_count; ++i) {
        const uint16_t addr = pol->critical_i2c_addrs[i];
        /* F19: ESP_OK = ACK; ESP_ERR_NOT_FOUND = NACK; ESP_ERR_TIMEOUT = bus retenido */
        esp_err_t err = i2c_master_probe(pol->i2c_bus, addr, HC_I2C_PROBE_TIMEOUT_MS);
        if (err == ESP_ERR_TIMEOUT) {
            ESP_LOGE(TAG, "Bus I2C bloqueado electricamente al sondear 0x%02X (TIMEOUT)", addr);
            return err;
        }
        if (err != ESP_OK) {
            ESP_LOGE(TAG, "Periferico critico 0x%02X no responde ACK: %s",
                     addr, esp_err_to_name(err));
            return err;
        }
    }
    return ESP_OK;
}

esp_err_t s3_evaluate_boot_and_confirm_ota(const s3_health_policy_t *policy)
{
    if (policy == NULL) {
        return ESP_ERR_INVALID_ARG;
    }

    const esp_partition_t *running = esp_ota_get_running_partition();
    if (running == NULL) {
        ESP_LOGE(TAG, "No fue posible identificar la particion en ejecucion");
        return ESP_FAIL;
    }

    esp_app_desc_t app_desc;
    if (esp_ota_get_partition_description(running, &app_desc) == ESP_OK) {
        ESP_LOGI(TAG, "Ejecutando '%s' @ 0x%06lX | version='%s' | secure_ver=%lu",
                 running->label, (unsigned long)running->address,
                 app_desc.version, (unsigned long)app_desc.secure_version);
    }

    esp_ota_img_states_t ota_state = ESP_OTA_IMG_UNDEFINED;
    esp_err_t st_err = esp_ota_get_state_partition(running, &ota_state);
    if (st_err != ESP_OK) {
        /* Ocurre si otadata aun esta virgen (0xFF) en el primer arranque de fabrica (F11) */
        ESP_LOGI(TAG, "Particion sin registro previo en otadata (%s); arranque inicial",
                 esp_err_to_name(st_err));
        return ESP_OK;
    }

    if (ota_state != ESP_OTA_IMG_PENDING_VERIFY) {
        ESP_LOGI(TAG, "Estado OTA actual=%d (ya verificado); continua operacion normal",
                 (int)ota_state);
        return ESP_OK;
    }

    ESP_LOGW(TAG, "Imagen en ESP_OTA_IMG_PENDING_VERIFY: iniciando autopruebas acotadas...");

    esp_err_t diag_err = hc_verify_internal_memory();
    if (diag_err == ESP_OK) {
        diag_err = hc_verify_partitions_and_ro_nvs(policy);
    }
    if (diag_err == ESP_OK) {
        diag_err = hc_verify_i2c_peripherals(policy);
    }

    if (diag_err == ESP_OK) {
        esp_err_t mark_err = esp_ota_mark_app_valid_cancel_rollback();
        if (mark_err == ESP_OK) {
            ESP_LOGI(TAG, "Autopruebas superadas: imagen marcada ESP_OTA_IMG_VALID");
        }
        return mark_err;
    }

    ESP_LOGE(TAG, "Autoprueba fallida (%s): evaluando rollback automatico...",
             esp_err_to_name(diag_err));

    if (esp_ota_check_rollback_is_possible()) {
        /* Marca ESP_OTA_IMG_INVALID y reinicia hacia la particion previa funcional (F11) */
        esp_err_t rb_err = esp_ota_mark_app_invalid_rollback_and_reboot();
        ESP_LOGE(TAG, "Fallo inesperado al ejecutar rollback: %s", esp_err_to_name(rb_err));
        return rb_err;
    }

    ESP_LOGE(TAG, "CRITICO: No existe particion alternativa valida para rollback; "
                  "entrando en modo seguro local");
    return ESP_ERR_OTA_ROLLBACK_FAILED;
}
```

### 4.3.3 Validador estático de tablas de particiones y simulador de estados en Python

El siguiente módulo en Python 3 (solo biblioteca estándar, compatible con `python3 -I -W error`) verifica estáticamente cualquier archivo CSV de particiones frente a las reglas geométricas y normativas de **F10** y **F11** (ecuaciones 4.2 a 4.4) y simula el autómata de estados de `otadata` de la Tabla 4.2.

```python
"""Auditor estático de tablas de particiones ESP-IDF y simulador de estados OTA (Capítulo 4)."""
import re

SECTOR_SIZE = 0x1000         # 4 KiB (F10)
APP_ALIGN = 0x10000          # 64 KiB MMU page (F08 p. 404, F10)
PT_SECTOR_SIZE = 0x1000      # 4 KiB tabla de particiones + MD5 (F10)
OTADATA_REQ_SIZE = 0x2000    # 8 KiB = 2 sectores (F10, F11)
BL_SBV2_MAX_END = 0x11000    # 64 KiB bootloader + 4 KiB firma en Secure Boot v2 (F12)


def parse_size_or_offset(token):
    """Convierte literales hexadecimales, decimales o con sufijo K/M de F10 a bytes."""
    s = token.strip()
    if not s or s.upper() == "N/A":
        return None
    m = re.fullmatch(r"(0x[0-9a-fA-F]+|\d+)([kKmM]?)", s)
    if not m:
        raise ValueError(f"Formato numérico inválido en CSV: '{token}'")
    base = int(m.group(1), 0)
    mult = {"": 1, "k": 1024, "K": 1024, "m": 1024 * 1024, "M": 1024 * 1024}[m.group(2)]
    return base * mult


def align_up(value, alignment):
    """Redondeo entero hacia arriba al múltiplo de alignment (Ec. 4.3)."""
    return ((value + alignment - 1) // alignment) * alignment


def auditar_csv_texto(csv_text, pt_offset=0x11000, flash_size=8 * 1024 * 1024,
                      require_anti_rollback_compat=True):
    """Valida reglas de F10 y F11; devuelve diccionario con mapa resuelto y métricas."""
    if pt_offset % SECTOR_SIZE != 0:
        raise ValueError("CONFIG_PARTITION_TABLE_OFFSET debe alinearse a 4 KiB (0x1000).")

    cursor = pt_offset + PT_SECTOR_SIZE
    particiones = []
    pad_total = 0
    ota_slots = []
    tiene_otadata = False

    for num_linea, raw in enumerate(csv_text.splitlines(), 1):
        linea = raw.strip()
        if not linea or linea.startswith("#"):
            continue
        campos = [c.strip() for c in linea.split(",")]
        while len(campos) < 6:
            campos.append("")
        name, ptype, subtype, off_str, size_str, flags_str = campos[:6]

        if len(name.encode("utf-8")) > 15:
            raise ValueError(f"Línea {num_linea}: '{name}' supera 15 bytes útiles (+ NUL = 16 B).")
        if ptype in ("bootloader", "partition_table"):
            continue

        req_align = APP_ALIGN if ptype == "app" else SECTOR_SIZE
        off_spec = parse_size_or_offset(off_str)
        size_b = parse_size_or_offset(size_str)
        if size_b is None or size_b <= 0 or (size_b % SECTOR_SIZE != 0):
            raise ValueError(f"Línea {num_linea}: tamaño inválido en '{name}' (múltiplo de 4 KiB).")

        if off_spec is None:
            off = align_up(cursor, req_align)
        else:
            if off_spec % req_align != 0:
                raise ValueError(f"Línea {num_linea}: offset 0x{off_spec:X} de '{name}' mal alineado.")
            if off_spec < cursor:
                raise ValueError(f"Línea {num_linea}: solapamiento en '{name}' (0x{off_spec:X} < 0x{cursor:X}).")
            off = off_spec

        flags = {f for f in flags_str.split(":") if f}
        if not flags.issubset({"encrypted", "readonly"}):
            raise ValueError(f"Línea {num_linea}: banderas desconocidas {flags} en '{name}'.")
        if "readonly" in flags:
            if ptype != "data" or subtype in ("ota", "coredump"):
                raise ValueError(f"Línea {num_linea}: 'readonly' prohibido en {ptype}/{subtype} (F10).")
        if ptype == "data" and subtype == "nvs" and "encrypted" in flags:
            raise ValueError(f"Línea {num_linea}: no usar flag 'encrypted' crudo en NVS '{name}' (F10).")

        if ptype == "data" and subtype == "ota":
            if size_b != OTADATA_REQ_SIZE:
                raise ValueError(f"Línea {num_linea}: otadata debe medir exactamente 0x2000 bytes.")
            tiene_otadata = True
        if ptype == "app":
            if require_anti_rollback_compat and subtype in ("factory", "test"):
                raise ValueError(f"Línea {num_linea}: subtipo '{subtype}' incompatible con anti-rollback (F11).")
            if subtype.startswith("ota_"):
                ota_slots.append(name)

        pad = off - cursor
        pad_total += pad
        cursor = off + size_b
        particiones.append({
            "name": name, "type": ptype, "subtype": subtype,
            "offset": off, "size": size_b, "end": cursor, "pad": pad, "flags": sorted(flags),
        })

    if len(particiones) > 95:
        raise ValueError("Se excede el máximo de 95 entradas en la tabla de particiones (F10).")
    if cursor > flash_size:
        raise ValueError(f"Desbordamiento de Flash: fin 0x{cursor:X} > capacidad 0x{flash_size:X}.")
    if ota_slots and (len(ota_slots) < 2 or not tiene_otadata):
        raise ValueError("Configuración OTA incompleta: exige >= 2 ranuras ota_x y partición otadata.")

    return {
        "bootloader_max_bytes": min(pt_offset, BL_SBV2_MAX_END),
        "particiones": particiones,
        "pad_total_bytes": pad_total,
        "free_tail_bytes": flash_size - cursor,
        "ota_slot_count": len(ota_slots),
    }


class SimuladorRollbackOTA:
    """Autómata determinista de dos o más ranuras con CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y."""

    def __init__(self, num_slots=2):
        self.k = num_slots
        self.states = ["VALID"] + ["UNDEFINED"] * (num_slots - 1)
        self.ota_seq = 1
        self.running = 0

    def active_slot_from_seq(self):
        return (self.ota_seq - 1) % self.k

    def stage_ota_update(self):
        if self.states[self.running] == "PENDING_VERIFY":
            raise RuntimeError("ESP_ERR_OTA_ROLLBACK_INVALID_STATE")
        nxt = (self.running + 1) % self.k
        self.ota_seq += 1
        self.states[nxt] = "NEW"
        return nxt

    def bootloader_reboot(self):
        cand = self.active_slot_from_seq()
        if self.states[cand] == "PENDING_VERIFY":
            self.states[cand] = "ABORTED"
        if self.states[cand] in ("INVALID", "ABORTED"):
            # Busca hacia atrás la última ranura válida (rollback)
            for step in range(1, self.k + 1):
                prev = (self.ota_seq - 1 - step) % self.k
                if self.states[prev] == "VALID":
                    self.running = prev
                    return self.running
            raise RuntimeError("ESP_ERR_OTA_ROLLBACK_FAILED: sin aplicación arrancable")
        if self.states[cand] == "NEW":
            self.states[cand] = "PENDING_VERIFY"
        self.running = cand
        return self.running

    def confirm_valid(self):
        self.states[self.running] = "VALID"

    def reject_and_reboot(self):
        if not any(i != self.running and self.states[i] == "VALID" for i in range(self.k)):
            raise RuntimeError("ESP_ERR_OTA_ROLLBACK_FAILED")
        self.states[self.running] = "INVALID"
        return self.bootloader_reboot()
```

### 4.3.4 Erratas y discrepancias detectadas en las fuentes primarias

Al auditar **F08** y **F11** para la redacción de este capítulo se documentan dos erratas en los textos oficiales del fabricante:

1. **Dirección errónea de `RTC SLOW Memory` en el texto descriptivo del TRM frente a la tabla oficial de mapeo (F08, Sección 4.3.2, p. 404 frente a Tabla 4.3-1, p. 403):**
   - En la Tabla 4.3-1 (*Internal Memory Address Mapping*, p. 403), el segmento `RTC SLOW Memory` ($8\ \text{KB}$) figura correctamente mapeado entre `0x5000_0000` y `0x5000_1FFF` ($8192\ \text{B}$).
   - Sin embargo, en el punto «7. RTC SLOW Memory» de la página siguiente (p. 404), el texto afirma: «addressed by the CPU through the data/instruction bus via shared address `0x5000_E000 ~ 0x5001_FFFF`, as described in Table 4.3-1», intervalo que abarcaría $72\ \text{KB}$ e contradice la propia tabla citada.
   - **Criterio adoptado:** el rango físico real en el bus compartido de datos/instrucciones es `0x5000_0000`–`0x5000_1FFF` (además de su ventana como periférico en `0x6002_1000`–`0x6002_2FFF`, Tabla 4.3-3, p. 408).

2. **Nombre inexistente de función de API en la sección narrativa de *Anti-rollback* de la guía OTA (F11, Sección *A Typical Anti-rollback Scheme Is* frente a *API Reference*):**
   - En la explicación del flujo *anti-rollback*, **F11** escribe literalmente `esp_ota_mark_app_invalid_rollback_with_reboot()`.
   - No obstante, tanto en la sección *App Rollback* como en la referencia formal del encabezado `components/app_update/include/esp_ota_ops.h` del mismo documento **F11**, el identificador real exportado por ESP-IDF es `esp_ota_mark_app_invalid_rollback_and_reboot()` (junto con su variante sin reinicio `esp_ota_mark_app_invalid_rollback()`). Invocar la variante con `_with_` produce un error de símbolo indefinido al enlazar.

---

## 4.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 4.3 — Matriz de decisiones de particionado y arranque OTA, modos de fallo y mitigaciones.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Confirmación de arranque OTA | Dejar `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` deshabilitado o llamar a `esp_ota_mark_app_valid_cancel_rollback()` en la primera línea de `app_main()` antes de probar periféricos | Cualquier regresión que bloquee sensores, agote memoria dinámica o impida conectar tras el arranque queda fijada como permanente; la ranura sana previa nunca se recupera | Habilitar `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y` y confirmar únicamente tras superar las autopruebas acotadas de SRAM, NVS y buses locales (Sección 4.3.2; F11) |
| Alcance de las autopruebas (*health checks*) | Exigir apretón de manos exitoso con el servidor MQTT remoto antes de marcar `ESP_OTA_IMG_VALID`, con reintentos de minutos | Un corte temporal del *router* o del enlace celular de la finca provoca que toda la flota aborte una actualización sana, y eleva $P_{\text{falso\_rb}}$ ante microcortes eléctricos (Ec. 4.8) | Restringir el *health check* bloqueante a invariantes locales del nodo ($t_{\text{diag}} < 500\ \text{ms}$); gestionar caídas de red externas mediante reconexión asíncrona y cola local en `littlefs` |
| Desplazamiento de la tabla de particiones ($O_{\text{PT}}$) | Mantener el valor por defecto `0x8000` ($32\ \text{KiB}$) en el primer lote comercial y activar *Secure Boot v2* + cifrado en una revisión posterior | El *bootloader* supera `0x8000` bytes (Ec. 4.2); intentar mover $O_{\text{PT}}$ por OTA cae en *Unsafe update mode*, arriesgando pérdida irreversible del nodo ante corte de luz (F11, F12) | Fijar desde fábrica `CONFIG_PARTITION_TABLE_OFFSET=0x11000` ($68\ \text{KiB}$) y rellenar `0x12000`–`0x20000` con particiones `data` útiles para lograr $\Delta_{\text{pad}} = 0\ \text{B}$ |
| Subtipo de aplicación inicial | Incluir una partición `factory` en el CSV pensando usarla como respaldo eterno y activar después *anti-rollback* | La compilación o el esquema de seguridad falla porque `factory` y `test` no están soportados bajo `CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK`; además, una `factory` antigua con vulnerabilidades permitiría ataques de degradación (F11) | Prescindir de `factory` usando exclusivamente dos (o más) ranuras `ota_0`/`ota_1` de igual tamaño; aprovisionar en fábrica el firmware inicial directamente en `ota_0` |
| Protección de datos de calibración en NVS | Almacenar coeficientes de sensores y credenciales cambiantes en una única partición `nvs` de lectura-escritura, o añadirle la bandera `encrypted` cruda en el CSV | Un *factory reset* de datos (`CONFIG_BOOTLOADER_DATA_FACTORY_RESET`) o corrupción de escritura borra la calibración física de fábrica; el flag `encrypted` crudo rompe la semántica de escritura de páginas NVS (F10, F12) | Segregar las constantes inmutables en `nvs_factory` con bandera `readonly` y emplear `nvs_keys` (`0x1000`) para el cifrado nativo del subsistema NVS (F10) |
| Borrado masivo de Flash durante OTA | Activar `bulk_flash_erase = true` sobre ranuras grandes ($3\ \text{MiB}$) sin ajustar el *Task Watchdog Timer* (`TWDT`) | El borrado continuo de $48$ bloques de $64\ \text{KB}$ consume $14{,}4\ \text{s}$ típicos y hasta $144\ \text{s}$ máximos (F07, Tabla 5-11), disparando el `TWDT` y reiniciando el nodo a mitad de operación (F11, F20) | Mantener el borrado secuencial incremental por defecto (`OTA_WITH_SEQUENTIAL_WRITES`) mientras llegan paquetes de red, o ampliar temporalmente el *timeout* del `TWDT` con `esp_task_wdt_reconfigure()` (F11, F20) |

---

## 4.5 Caso de estudio cuantitativo: migración de tabla de particiones y rescate automático ante regresión de periféricos en una flota de 250 nodos

### Planteamiento del problema

Una empresa agroindustrial opera $N_{\text{nodos}} = 250$ nodos de telemetría climática basados en `ESP32-S3-WROOM-1-N8` ($8\ \text{MiB}$ de Flash = $8\,388\,608\ \text{B}$) distribuidos en invernaderos rurales donde se registran en promedio $4$ microcortes eléctricos diarios ($\lambda_{\text{corte}} = 4 / 86\,400\ \text{s}^{-1} = 4{,}6296 \times 10^{-5}\ \text{s}^{-1}$). La arquitectura original de prototipo presenta tres problemas críticos al preparar la versión 2.0 del firmware:

1. **Desbordamiento y fragmentación de particiones:** la tabla heredada mantenía $O_{\text{PT}} = \text{0x8000}$ seguido de `nvs` (`0x6000`), `otadata` (`0x2000`) y tres particiones de aplicación (`factory`, `ota_0` y `ota_1`) de $1\ \text{MiB}$ cada una sin desplazamientos explícitos. Al añadir soporte TLS mutuo y registro de diagnóstico, el binario compilado creció a $L_{\text{bin}} = 1416\ \text{KiB}$ ($1\,449\,984\ \text{B}$), superando el límite de $1\ \text{MiB}$, y se exige un margen de expansión futura $\gamma_{\text{crec}} = 0{,}75$ ($75\ \%$).
2. **Heterogeneidad silenciosa de hardware:** el $18{,}0\ \%$ de la flota ($45$ unidades correspondientes a un segundo lote de montaje) utiliza una variante del sensor ambiental cuya dirección I2C secundaria fue puenteada a `0x77` en lugar de `0x76` (Sección 10.2.1). Por un error en la rama 2.0, el nuevo firmware codificó de forma rígida únicamente `0x76`, mientras que la tasa de descargas truncadas por ruido Wi-Fi es $p_{\text{corrup}} = 0{,}012$ ($1{,}2\ \%$).
3. **Diseño de la ventana de verificación:** el equipo de nube propuso confirmar la imagen (`esp_ota_mark_app_valid_cancel_rollback()`) solo después de publicar el primer mensaje MQTT con reintentos exponenciales durante $t_{\text{diag,remoto}} = 180\ \text{s}$, frente a la propuesta del equipo embebido de ejecutar únicamente el diagnóstico local determinista de la Sección 4.3.2 en $t_{\text{diag,local}} = 0{,}350\ \text{s}$ ($350\ \text{ms}$).

Se solicita: (a) cuantificar la pérdida por fragmentación de la tabla heredada y verificar que la tabla industrial de la Sección 4.3.1 cumple la Ec. (4.4) con margen holgado; (b) calcular cuántos nodos habrían quedado inutilizados sin *rollback* frente al comportamiento con *rollback* + *health check*; y (c) comparar la probabilidad y esperanza de falsos *rollbacks* por microcorte eléctrico entre las ventanas de $180\ \text{s}$ y $0{,}350\ \text{s}$, junto con la vida útil de `otadata` para $f_{\text{OTA}} = 24$ campañas anuales.

### Resolución paso a paso

#### Paso 1 — Auditoría geométrica de la tabla heredada y dimensionamiento de ranuras

En la tabla heredada ($O_{\text{PT}} = \text{0x8000}$, fin de tabla en `0x9000`):
- `nvs` ocupa `0x009000`–`0x00F000` ($24\ \text{KiB}$) y `otadata` ocupa `0x00F000`–`0x011000` ($8\ \text{KiB}$).
- Al llegar a `factory` (`Type = app`, $A_k = \text{0x10000}$), la Ec. (4.3) fuerza $O_{\text{factory}} = \lceil \text{0x11000} / \text{0x10000} \rceil \times \text{0x10000} = \text{0x20000}$, generando un hueco muerto $\Delta_{\text{pad}} = \text{0x20000} - \text{0x11000} = \text{0xF000} = \mathbf{61\,440\ \text{B}}$ ($60\ \text{KiB}$, equivalentes a $15$ sectores de $4\ \text{KiB}$ perdidos), además de incluir `factory`, que bloquea la activación futura de *anti-rollback*.

Aplicando la Ec. (4.4) con $L_{\text{bin}} = 1\,449\,984\ \text{B}$ y $\gamma_{\text{crec}} = 0{,}75$:

$$
L_{\text{app,min}} = 65\,536 \cdot \left\lceil \frac{1\,449\,984 \times 1{,}75 + 4096}{65\,536} \right\rceil = 65\,536 \cdot \left\lceil \frac{2\,541\,568}{65\,536} \right\rceil = 65\,536 \times 39 = \mathbf{2\,555\,904\ \text{B}}\ (2496\ \text{KiB})
$$

La tabla industrial de la Sección 4.3.1 asigna $L_{\text{app}} = \text{0x300000} = \mathbf{3\,145\,728\ \text{B}}$ ($3072\ \text{KiB} = 3{,}00\ \text{MiB}$) a cada ranura `ota_0` y `ota_1`, superando en $589\,824\ \text{B}$ ($576\ \text{KiB}$) el mínimo requerido (margen efectivo del $116{,}7\ \%$ sobre $L_{\text{bin}}$), con $\Delta_{\text{pad}} = \mathbf{0\ \text{B}}$ y aprovechamiento exacto de los $8\,388\,608\ \text{B}$.

#### Paso 2 — Impacto del defecto I2C en la flota ($N_{\text{nodos}} = 250$)

- **Sin *rollback* posarranque:** en la primera oleada de transmisión, `esp_ota_end()` rechaza el $1{,}2\ \%$ de descargas corruptas, pero por la Ec. (4.1) caen inmediatamente en fallo funcional permanente $E[N_{\text{bloqueados,1}}] = 250 \times (1 - 0{,}012) \times 0{,}180 = \mathbf{44{,}46\ \text{nodos}}$, y en cuanto el servidor reintenta la descarga en los nodos con corte de red quedan inutilizados los **$45$ nodos completos** del sublote `0x77` (sin telemetría ambiental en $45$ naves).
- **Con `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y` y `s3_evaluate_boot_and_confirm_ota()`:** las $205$ unidades con sensor en `0x76` reciben `ESP_OK` en `i2c_master_probe()` y confirman `ESP_OTA_IMG_VALID`. Las $45$ unidades con sensor en `0x77` reciben `ESP_ERR_NOT_FOUND` (`NACK`) en menos de $50\ \text{ms}$, registran el fallo, llaman a `esp_ota_mark_app_invalid_rollback_and_reboot()`, marcan la imagen 2.0 como `ESP_OTA_IMG_INVALID` y reanudan la operación estable con el firmware 1.x en el siguiente segundo, logrando **cero visitas técnicas de rescate** y alertando de inmediato al equipo de desarrollo al reportar por telemetría su permanencia en la versión 1.x (Sección 14.3.5).

#### Paso 3 — Falsos *rollbacks* por microcortes eléctricos y vida útil de `otadata`

Evaluando la Ec. (4.8) con $\lambda_{\text{corte}} = 4 / 86\,400\ \text{s}^{-1}$:

- **Propuesta remota ($t_{\text{diag,remoto}} = 180\ \text{s}$):**
  $$P_{\text{falso\_rb}}(180\ \text{s}) = 1 - e^{-(4/86\,400)\times 180} = \mathbf{8{,}2987 \times 10^{-3}}\ (0{,}8299\ \%)$$
  En una campaña sobre $250$ nodos, se esperan $250 \times 8{,}2987 \times 10^{-3} = \mathbf{2{,}075\ \text{nodos}}$ abortados falsamente en cada actualización solo por microcortes eléctricos (sin contar caídas del enlace WAN).
- **Diagnóstico local determinista ($t_{\text{diag,local}} = 0{,}350\ \text{s}$):**
  $$P_{\text{falso\_rb}}(0{,}350\ \text{s}) = 1 - e^{-(4/86\,400)\times 0{,}350} = \mathbf{1{,}6204 \times 10^{-5}}\ (0{,}00162\ \%)$$
  La esperanza en toda la flota cae a $\mathbf{0{,}00405\ \text{nodos}}$ por campaña (una reducción de riesgo de **$512{,}2$ veces**), consumiendo apenas el $3{,}9\ \%$ de la guarda $T_{\text{RWDT,BL}} = 9{,}0\ \text{s}$.
- **Longevidad de `otadata`:** por la Ec. (4.5), con $N_{\text{PE,min}} = 100\,000$, $n_{\text{esc,ota}} = 3$ y $f_{\text{OTA}} = 24\ \text{actualizaciones/año}$, resulta $T_{\text{vida,otadata}} \ge 100\,000 / (3 \times 24) = \mathbf{1388{,}9\ \text{años}}$, de modo que el factor limitante real es la retención física de datos de la Flash ($T_{\text{RET}} = 20\ \text{años}$; **F07**, Tabla 5-11).

### Script reproducible del caso de estudio

```python
"""Caso de estudio 4.5: auditoría geométrica 8 MiB, rescate de flota y falsos rollbacks."""
import math

FLASH_8MB = 8 * 1024 * 1024
APP_ALIGN = 0x10000

# Paso 1: hueco en tabla heredada vs dimensionamiento industrial
fin_datos_heredada = 0x8000 + 0x1000 + 0x6000 + 0x2000  # 0x11000
off_factory = ((fin_datos_heredada + APP_ALIGN - 1) // APP_ALIGN) * APP_ALIGN
pad_heredada = off_factory - fin_datos_heredada

l_bin = 1416 * 1024
gamma = 0.75
l_app_min = ((math.ceil(l_bin * (1.0 + gamma)) + 4096 + APP_ALIGN - 1) // APP_ALIGN) * APP_ALIGN
l_app_ind = 0x300000

print(f"Hueco tabla heredada: {pad_heredada} B ({pad_heredada // 1024} KiB)")
print(f"L_app_min={l_app_min // 1024} KiB | L_app_ind={l_app_ind // 1024} KiB")

# Paso 2: impacto en flota de 250 nodos
n_flota, p_corrup, p_logico = 250, 0.012, 0.180
e_bricks_1 = n_flota * (1.0 - p_corrup) * p_logico
n_sublote = round(n_flota * p_logico)
print(f"Sin rollback: 1er intento={e_bricks_1:.2f} nodos | tras reintento={n_sublote} nodos bloqueados")

# Paso 3: probabilidad de falso rollback y desgaste de otadata
lam = 4.0 / 86400.0
p_rem = 1.0 - math.exp(-lam * 180.0)
p_loc = 1.0 - math.exp(-lam * 0.350)
vida_otadata = 100_000 / (3.0 * 24.0)
print(f"Falso rollback (180 s): P={p_rem*100:.4f} %, E={n_flota*p_rem:.3f} nodos")
print(f"Falso rollback (0,35 s): P={p_loc*100:.5f} %, E={n_flota*p_loc:.5f} nodos (mejora {p_rem/p_loc:.1f}x)")
print(f"Cota conservadora vida otadata (24 OTA/año): {vida_otadata:.1f} años")
```

---

## 4.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de arquitectura

**A1.** Un desarrollador argumenta que dado que `esp_ota_end()` y `esp_ota_set_boot_partition()` ya verifican internamente la integridad completa de la imagen antes de conmutar `otadata`, activar `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` es redundante. Refute esta afirmación identificando al menos tres clases de fallos reales que superan `esp_ota_end()` al $100\ \%$ pero inutilizan el nodo en campo.

*Criterio de verificación:* `esp_ota_end()` solo valida la estructura estática del binario en Flash (byte mágico, segmentos, suma de verificación y firma criptográfica si está activa; F11). No puede detectar: (1) fallos de interacción con el hardware real (pines mal mapeados, periféricos I2C con otra dirección o secuencia de encendido incorrecta); (2) agotamiento de SRAM interna o desbordamiento de pila al iniciar tareas concurrentes de FreeRTOS, Wi-Fi y TLS; ni (3) incompatibilidades con esquemas o claves previas almacenadas en `nvs` que provoquen un `abort()` sistemático tras el arranque.

**A2.** Al preparar una tabla de particiones personalizada para habilitar cifrado de datos sensibles, un ingeniero escribe la línea `nvs, data, nvs, 0x18000, 0x8000, encrypted` junto con `otadata, data, ota, 0x12000, 0x2000, readonly`. Señale los dos errores normativos cometidos según **F10**.

*Criterio de verificación:* Primero, la bandera `readonly` solo se admite en particiones `data` **distintas** de los subtipos `ota` y `coredump` (F10, Sección *Flags*); marcar `otadata` como `readonly` impediría actualizar `ota_seq` y los estados de *rollback*. Segundo, `otadata` (y `nvs_keys`) ya se cifra automáticamente siempre que *Flash Encryption* esté habilitado, mientras que las particiones `data` de subtipo `nvs` no deben llevar la bandera `encrypted` de cifrado Flash crudo, sino utilizar el cifrado propio de NVS respaldado por una partición `nvs_keys` de $4096\ \text{B}$ (F10).

**A3.** Un nodo arranca una nueva imagen en estado `ESP_OTA_IMG_PENDING_VERIFY` y, debido a un error de orden de inicialización, lanza su cliente de actualización OTA antes de ejecutar `esp_ota_mark_app_valid_cancel_rollback()`. ¿Qué ocurre exactamente cuando el cliente invoca `esp_ota_begin()` sobre la otra ranura y por qué este bloqueo es indispensable para la seguridad del sistema?

*Criterio de verificación:* Según **F11** (referencia de `esp_ota_begin()`), la llamada falla inmediatamente devolviendo `ESP_ERR_OTA_ROLLBACK_INVALID_STATE` sin borrar la partición destino. Si se permitiese borrar y escribir la ranura pasiva mientras la imagen activa aún está sin confirmar (`ESP_OTA_IMG_PENDING_VERIFY`), se destruiría la última versión funcional conocida (`ESP_OTA_IMG_VALID`), haciendo imposible el *rollback* si la imagen en curso fallara segundos después.

**A4.** Explique la diferencia funcional entre los estados `ESP_OTA_IMG_INVALID` y `ESP_OTA_IMG_ABORTED` en `otadata`, indicando quién escribe cada uno y cómo los trata el cargador de arranque en reinicios posteriores.

*Criterio de verificación:* `ESP_OTA_IMG_INVALID` es escrito explícitamente desde la aplicación mediante `esp_ota_mark_app_invalid_rollback()` o `esp_ota_mark_app_invalid_rollback_and_reboot()` cuando el autodiagnóstico detecta un error crítico. En cambio, `ESP_OTA_IMG_ABORTED` es escrito por el **cargador de arranque de segunda etapa** cuando encuentra una partición aún marcada como `ESP_OTA_IMG_PENDING_VERIFY` tras un reinicio inesperado (pánico, *watchdog* o pérdida de energía sin haber llamado a ninguna función de confirmación/rechazo). Frente a futuros arranques, el *bootloader* trata ambos estados de forma idéntica: ninguno de los dos puede ser seleccionado para arrancar (F11, Tabla *App OTA State*).

**A5.** Durante el *health check* posarranque en `s3_evaluate_boot_and_confirm_ota()`, la llamada `i2c_master_probe(bus, 0x40, 50)` retorna `ESP_ERR_TIMEOUT` en una unidad y `ESP_ERR_NOT_FOUND` en otra. Distinga el significado físico de ambos códigos de error en el controlador I2C del ESP32-S3.

*Criterio de verificación:* Conforme a **F19** (descripción de `i2c_master_probe()`), la función emite la dirección de 7 bits con orden de escritura: `ESP_ERR_NOT_FOUND` significa que el bus opera eléctricamente con niveles altos correctos pero ningún esclavo tiró de `SDA` a bajo en el noveno pulso (`NACK`: sensor ausente, dirección equivocada o sin alimentar). Por el contrario, `ESP_ERR_TIMEOUT` indica que el bus está ocupado o colapsado eléctricamente (línea `SDA` o `SCL` retenida en bajo por un esclavo bloqueado, cortocircuito o ausencia total de resistencias de *pull-up*).

### B. Problemas cuantitativos de cálculo

**B1.** Diseñe el mapa exacto de desplazamientos y tamaños para un módulo compacto con $4\ \text{MiB}$ de Flash (`0x400000` = $4\,194\,304\ \text{B}$) fijando `CONFIG_PARTITION_TABLE_OFFSET = 0x10000` ($64\ \text{KiB}$), seguido sin huecos de `otadata` ($8\ \text{KiB}$), `nvs` ($20\ \text{KiB}$), `nvs_factory` `readonly` ($8\ \text{KiB}$) y `coredump` ($24\ \text{KiB}$), destinando todo el resto de la Flash a dos ranuras simétricas `ota_0` y `ota_1` alineadas a $64\ \text{KiB}$. Calcule los desplazamientos hexadecimales de cada partición, el tamaño de cada ranura OTA y el espacio desperdiciado.

*Criterio de verificación:* La tabla de particiones ocupa `0x10000`–`0x11000` ($4\ \text{KiB}$). A continuación: `otadata` en `0x11000` (`0x2000` $\to$ `0x13000`), `nvs` en `0x13000` (`0x5000` $\to$ `0x18000`), `nvs_factory` en `0x18000` (`0x2000` $\to$ `0x1A000`) y `coredump` en `0x1A000` (`0x6000` $\to$ `0x20000`). Como `0x20000` ($128\ \text{KiB}$) ya es múltiplo exacto de `0x10000`, $\Delta_{\text{pad}} = \mathbf{0\ \text{B}}$. Restan `0x400000 - 0x20000 = 0x3E0000` ($3968\ \text{KiB}$); al dividir entre $2$ resultan dos ranuras idénticas de **`0x1F0000` ($1984\ \text{KiB} = 1{,}9375\ \text{MiB}$)**: `ota_0` en `0x020000`–`0x210000` y `ota_1` en `0x210000`–`0x400000`, con $0\ \text{B}$ sobrantes al final.

**B2.** En un proyecto con `CONFIG_PARTITION_TABLE_OFFSET = 0x8000`, un desarrollador define secuencialmente sin desplazamientos explícitos: `nvs` de `0x6000` bytes, `otadata` de `0x2000` bytes y `phy_init` de `0x1000` bytes, seguidas de `ota_0`. Calcule mediante la Ec. (4.3) en qué dirección termina `phy_init`, en qué dirección coloca `gen_esp32part.py` a `ota_0` y cuántos sectores Flash de $4\ \text{KiB}$ quedan inutilizados.

*Criterio de verificación:* La tabla termina en `0x8000 + 0x1000 = 0x9000`. Sumando datos: `0x9000 + 0x6000 + 0x2000 + 0x1000 = 0x12000` ($72\ \text{KiB}$). Como `ota_0` es de tipo `app`, exige alineamiento a `0x10000`, por lo que $O_{\text{ota\_0}} = \lceil \text{0x12000} / \text{0x10000} \rceil \times \text{0x10000} = \mathbf{\text{0x20000}}$. El hueco perdido es $\Delta_{\text{pad}} = \text{0x20000} - \text{0x12000} = \text{0xE000} = \mathbf{57\,344\ \text{B}}$ ($56\ \text{KiB}$), equivalentes a **$14$ sectores de $4\ \text{KiB}$** desperdiciados (que bastaría sumar a `nvs` para aprovecharlos íntegramente).

**B3.** Se habilita `bulk_flash_erase = true` en `esp_https_ota_config_t` para borrar de una sola vez una partición destino `ota_1` de $3\ \text{MiB}$ ($3072\ \text{KiB}$) antes de recibir datos. Utilizando los tiempos de borrado de la memoria Flash especificados en **F07** (Tabla 5-11, p. 69: borrado de bloque de $64\ \text{KB}$ $T_{BE2} = 0{,}3\ \text{s}$ típico y $3\ \text{s}$ máximo; borrado de sector de $4\ \text{KB}$ $T_{SE} = 70\ \text{ms}$ típico y $500\ \text{ms}$ máximo), calcule el tiempo total típico y de peor caso empleando bloques de $64\ \text{KiB}$ frente a sectores de $4\ \text{KiB}$, y evalúe su impacto sobre un `TWDT` configurado a $5\ \text{s}$.

*Criterio de verificación:* Para $3072\ \text{KiB}$: (a) mediante $48$ bloques de $64\ \text{KiB}$, $T_{\text{típ}} = 48 \times 0{,}3\ \text{s} = \mathbf{14{,}4\ \text{s}}$ y $T_{\text{máx}} = 48 \times 3{,}0\ \text{s} = \mathbf{144{,}0\ \text{s}}$; (b) mediante $768$ sectores de $4\ \text{KiB}$, $T_{\text{típ}} = 768 \times 0{,}070\ \text{s} = \mathbf{53{,}76\ \text{s}}$ y $T_{\text{máx}} = 768 \times 0{,}500\ \text{s} = \mathbf{384{,}0\ \text{s}}$. En todos los casos el tiempo supera ampliamente los $5\ \text{s}$ del `TWDT`, confirmando cuantitativamente la advertencia de **F11** (*Tuning OTA Performance*) y **F20** sobre el disparo de *watchdog* durante borrados extensos.

**B4.** Un sistema crítico define $K_{\text{OTA}} = 3$ ranuras de aplicación (`ota_0`, `ota_1`, `ota_2`). Partiendo de `ota_0` activa con `ota_seq = 1` (`ESP_OTA_IMG_VALID`), se completan y confirman tres actualizaciones sucesivas (`ota_seq = 2, 3, 4`). En la cuarta actualización (`ota_seq = 5`), la nueva imagen sufre un pánico de CPU durante `ESP_OTA_IMG_PENDING_VERIFY`. Determine mediante la Ec. (4.6) y la Tabla 4.2 en qué ranura se instaló `ota_seq = 5`, qué estado final queda grabado para ella en `otadata` y desde qué ranura termina ejecutando el nodo tras el *rollback*.

*Criterio de verificación:* Con $K_{\text{OTA}} = 3$: `ota_seq = 1` $\to$ `ota_0` (`VALID`); `ota_seq = 2` $\to$ `ota_1` (`VALID`); `ota_seq = 3` $\to$ `ota_2` (`VALID`); `ota_seq = 4` $\to$ $(4 - 1) \bmod 3 = 0 \implies$ **`ota_0`** (`VALID`). La cuarta actualización incrementa `ota_seq = 5`, apuntando a $(5 - 1) \bmod 3 = 1 \implies$ **`ota_1`**. En su primer arranque pasa a `ESP_OTA_IMG_PENDING_VERIFY`; tras el pánico de CPU sin confirmar, el *bootloader* la reescribe como **`ESP_OTA_IMG_ABORTED`** y retrocede a la ranura previa válida correspondiente a `ota_seq = 4`, quedando el nodo ejecutando de forma estable desde **`ota_0`**.

**B5.** Durante una campaña nocturna de actualización sobre $N_{\text{nodos}} = 500$ estaciones bajo tormenta eléctrica, la tasa de microcortes de energía sube a $2$ eventos por hora ($\lambda_{\text{corte}} = 2 / 3600\ \text{s}^{-1}$). Calcule mediante la Ec. (4.8) la duración máxima admisible de la ventana de autodiagnóstico $T_{\text{diag,max}}$ para garantizar que el número esperado de falsos *rollbacks* en toda la flota no supere $0{,}10$ nodos.

*Criterio de verificación:* Exigiendo $N_{\text{nodos}} \cdot \left(1 - e^{-\lambda_{\text{corte}} T_{\text{diag,max}}}\right) \le 0{,}10$, se despeja $T_{\text{diag,max}} \le -\frac{1}{\lambda_{\text{corte}}}\ln\left(1 - \frac{0{,}10}{500}\right) = -1800 \times \ln(0{,}9998) = \mathbf{0{,}3600\ \text{s}}$ (**$360{,}04\ \text{ms}$**). Esto demuestra por qué los *timeouts* de sondeo local en la ventana `PENDING_VERIFY` deben mantenerse en decenas de milisegundos.

---

## 4.7 Resumen de estado

1. Un esquema OTA de dos ranuras sin validación posarranque solo filtra corrupciones sintácticas en reposo (`esp_ota_end()`), dejando la flota expuesta a bloqueo permanente ante cualquier defecto lógico o de hardware periférico que ocurra tras el salto a la nueva imagen.
2. En el ESP32-S3, las particiones `data` se alinean a sectores de $4\ \text{KiB}$ (`0x1000`) y las particiones `app` a páginas MMU de $64\ \text{KiB}$ (`0x10000`); fijar `CONFIG_PARTITION_TABLE_OFFSET = 0x11000`, omitir `factory`, aislar calibraciones en `nvs_factory` (`readonly`) y rellenar hasta `0x20000` elimina toda fragmentación ($\Delta_{\text{pad}} = 0\ \text{B}$) y prepara la memoria para *Secure Boot v2* y *anti-rollback*.
3. La partición `otadata` de dos sectores (`0x2000` bytes) con contador monotónico `ota_seq` resiste cortes eléctricos durante el cambio de puntero y gobierna, bajo `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`, el tránsito unidireccional `NEW` $\to$ `PENDING_VERIFY` $\to$ `VALID` / `INVALID` / `ABORTED`.
4. La ventana `ESP_OTA_IMG_PENDING_VERIFY` debe verificar únicamente invariantes locales del nodo (SRAM interna para DMA, particiones NVS y presencia/salud eléctrica del bus I2C con `i2c_master_probe()`) en pocos cientos de milisegundos, minimizando falsos *rollbacks* por microcortes eléctricos y respetando el `RTC_WDT` de $9\ \text{s}$ del cargador de arranque.
5. Establecida la geometría de particiones y la máquina de estados posarranque, el Capítulo 5 aborda el endurecimiento frente a reinicios asíncronos (*watchdogs* y *brownout*), la protección *anti-rollback* irreversible mediante `EFUSE_SECURE_VERSION` y la verificación criptográfica de imágenes OTA firmadas con RSA-PSS 3072 con y sin *Secure Boot v2* por hardware.
