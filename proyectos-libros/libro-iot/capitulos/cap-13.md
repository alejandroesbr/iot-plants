# Capítulo 13 — Resiliencia de buses en campo: recuperación de bloqueos I2C, protección ESD y aislamiento de fallos

**Módulo 5 — Pruebas de validación, depuración de campo y ciclo de vida en producción**

**Prerrequisitos:** Capítulos 8, 10 y 12 (Secciones 8.2.1 y 8.2.2, Secciones 10.2.1 a 10.2.4, Secciones 12.2.6 y 12.2.7).

**Fuentes primarias de este capítulo:**
- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines* (Release master, 27-nov-2026). Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), secciones 1.3.2, 1.3.10, 1.3.11, 1.3.14 y 1.4.2 (pp. impresas 5, 15, 17–22).
- Texas Instruments (2011). *INA219 Zerø-Drift, Bi-Directional Current/Power Monitor with I2C Interface* (SBOS448F). Archivo: `fuentes/INA219_Datasheet.pdf` (**F02**), secciones de valores máximos absolutos, características eléctricas SMBus/I2C y protección contra $dV/dt$ (pp. 2, 4, 13–16).
- Bosch Sensortec (2024). *BME280 Combined humidity and pressure sensor — Data sheet* (BST-BME280-DS001-24, rev. 1.24). Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), Tablas 1, 5, 18, 32 y 33, y secciones 5.4.2 y 6.1–6.4 (pp. 8, 13, 27, 32–36, 39).
- Aosong Electronics / ASAIR (2020). *AHT20 Product Manual — Temperature and Humidity Sensor* (rev. V1.1, abril 2020). Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), secciones 2.5, 2.7, 3.1–3.3, 4.1–4.2 y 5.1–5.5 (pp. 5–9).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tablas 5-1, 5-4 y 5-13 (pp. 64–65, 69).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), Tabla 4.3-3 (pp. 408–409) y Capítulo 27 *I2C Controller* (pp. 985–995, 1020–1027).
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- NXP Semiconductors (2021). *UM10204 I2C-bus specification and user manual* (Rev. 7.0, 1-oct-2021). Archivo: `fuentes/NXP_UM10204_I2C_Bus_Specification.pdf` (**F21**), secciones 3.1.14, 3.1.16, 4.2, 5.1, 6.1 y 7.1–7.5 (pp. 18–19, 30–34, 43–45, 50–54).
- Texas Instruments (2024). *I2C Stuck Bus: Prevention and Workarounds* (SCPA069, julio 2024). Archivo: `fuentes/TI_SCPA069_I2C_Stuck_Bus.pdf` (**F22**), secciones 1–6 (pp. 2–6).
- Texas Instruments (2022). *ESD Protection Layout Guide* (SLVA680A, rev. A, abril 2022). Archivo: `fuentes/TI_SLVA680A_ESD_Protection_Layout_Guide.pdf` (**F23**), secciones 1 y 2.1–2.4 (pp. 2–9).

---

## 13.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Dimensionar** la ventana admisible de resistencias de *pull-up* ($R_p$) y resistencias serie de protección ($R_s$) en buses I2C heterogéneos de $3{,}3\ \text{V}$ donde coexisten dispositivos con umbrales lógicos dispares (`ESP32-S3`, `INA219`, `BME280` y `AHT20`), demostrando analíticamente cuándo el exceso de capacitancia parásita $C_b$ cierra la ventana operativa en *Fast-mode* ($400\ \text{kHz}$) o cuándo $R_s$ degrada el nivel lógico bajo por encima de $V_{IL,\max}$. Se verifica con los problemas B1 y B2 y el caso de estudio 13.5.
2. **Diagnosticar y suprimir** el acoplamiento capacitivo (diafonía o *crosstalk*) entre `SCL` y `SDA` en cables de sonda expuestos a intemperie aplicando el modelo de divisor capacitivo de alta frecuencia, la disposición de conductores de guarda `VDD`/`GND` y el filtrado digital de *glitches* del controlador I2C del ESP32-S3. Se verifica con la pregunta A1 y el caso de estudio 13.5.
3. **Explicar** la mecánica física y lógica del bloqueo indefinido de `SDA` a nivel bajo (*stuck bus*) por flancos espurios de reloj o reinicios asíncronos del maestro, diferenciando el comportamiento auto-recuperable de esclavos compatibles con SMBus (`INA219`) frente a máquinas de estados CMOS puramente estáticas (`BME280` y `AHT20`). Se verifica con la pregunta A2 y el problema B3.
4. **Cuantificar** la tensión transitoria de enclavamiento $V_{\text{ESD}}$ ante descargas electrostáticas de contacto de $8\ \text{kV}$ (IEC 61000-4-2 Nivel 4) en conectores de campo, minimizando las inductancias parásitas de derivación ($L_2$) y de retorno a masa ($L_3$) del supresor TVS y limitando la corriente residual inyectada hacia los diodos internos del SoC y los sensores. Se verifica con la pregunta A4 y el problema B4.
5. **Implementar** en hardware y firmware C (ESP-IDF v6.1.1) una arquitectura de aislamiento por dominios I2C separados (`I2C0` local e `I2C1` externo con alimentación seccionable en lado alto) y una máquina de recuperación escalonada en tres niveles (*bus clear* de 9 pulsos `SCL` + `STOP`, reinicio por comando software y ciclado limpio de potencia sin alimentación fantasma). Se verifica en la sección 13.3, las preguntas A3 y A5, y el problema B5.

### Alcance técnico

- **Incluye:** el cálculo físico de integridad de señal en cables cortos y medios de instrumentación ($0{,}1$ a $5\ \text{m}$), el acoplamiento capacitivo `SCL`–`SDA`, el mapa de registros de temporización, filtrado, *timeouts* y pulsos en reposo del periférico I2C del ESP32-S3 (`0x6001_3000` y `0x6002_7000`), el diseño de protección ESD y trazado de retorno de baja inductancia junto a conectores externos, y el seccionamiento electrónico de energía en ramas de sensores ambientales y edáficos.
- **No incluye:** el diseño de buses diferenciales industriales de larga distancia (RS-485 o CAN/TWAI), la formulación de los algoritmos internos de compensación barométrica o higrométrica (Sección 10.2.3), ni el empaquetado de contadores de fallos en tramas remotas de salud de flota (que se desarrolla en el Capítulo 14).

---

## 13.2 Fundamento físico, matemático y normativo

### 13.2.1 Integridad eléctrica en buses I2C de campo: ventana de *pull-up*, resistencias serie y diafonía

El protocolo I2C fue concebido originalmente para interconexión dentro de una misma placa de circuito impreso mediante dos líneas bidireccionales en drenador abierto (`SDA` y `SCL`) polarizadas hacia un riel positivo $V_{DD}$ a través de resistencias de *pull-up* $R_p$ [F21, Sección 3.1.1, p. 8]. Cuando un nodo agroindustrial extrae este bus hacia una carcasa ventilada externa (para alojar sensores higrométricos `BME280` o `AHT20` aislados del autocalentamiento de la placa principal; Sección 10.4), la capacitancia distribuida del cable, los conectores y los supresores de transitorios se suma a la capacitancia de entrada de los pines, alterando de forma crítica los tiempos de transición y la inmunidad al ruido.

#### Asimetría de umbrales lógicos en un bus heterogéneo de 3,3 V

La especificación general NXP `UM10204` define los niveles de referencia de entrada en el $30\ \%$ y el $70\ \%$ de $V_{DD}$ ($V_{IL,\max} = 0{,}30\,V_{DD}$ y $V_{IH,\min} = 0{,}70\,V_{DD}$) [F21, Sección 3.1.2, p. 8; Tabla 10, p. 43]. Sin embargo, la inspección cruzada de las hojas técnicas de los cuatro circuitos integrados que conforman el nodo demuestra que varios fabricantes imponen ventanas más estrictas. La Tabla 13.1 consolida los límites eléctricos exactos e inmunidades de cada dispositivo alimentado a $V_{DD} = V_{DDIO} = V_S = 3{,}30\ \text{V}$.

**Tabla 13.1 — Parámetros de interfaz I2C, límites máximos en pines y tolerancia a transitorios de los componentes del nodo a $3{,}30\ \text{V}$ (según F02, F03, F05, F07 y F21).**

| Dispositivo (Fuente) | $V_{IL,\max}$ | $V_{IH,\min}$ | $V_{OL,\max}$ (condición) | $C_i$ por pin | Máximo absoluto en `SDA` / `SCL` | Timeout interno de bus | Clasificación ESD (componente) |
|---|---|---|---|---|---|---|---|
| Norma I2C Sm/Fm (**F21**, Tablas 10–11) | $0{,}30\,V_{DD}$ ($0{,}990\ \text{V}$) | $0{,}70\,V_{DD}$ ($2{,}310\ \text{V}$) | $0{,}40\ \text{V}$ a $I_{OL} = 3\ \text{mA}$ | $\le 10\ \text{pF}$ | $\min(V_{DD,\max}+0{,}5\ \text{V},\ 5{,}5\ \text{V})$ | Ninguno (bus DC hasta $0\ \text{Hz}$) | No aplica (depende del sistema) |
| `ESP32-S3` (**F07**, Tablas 5-4 y 5-13) | $0{,}25\,V_{DD}$ ($0{,}825\ \text{V}$) | $0{,}75\,V_{DD}$ ($2{,}475\ \text{V}$) | $0{,}10\,V_{DD}$ alta Z; $0{,}495\ \text{V}$ a $28\ \text{mA}$ | $2\ \text{pF}$ típ. | $-0{,}3\ \text{V}$ a $V_{DD} + 0{,}3\ \text{V}$ | Configurable en maestro (`I2C_TO_REG`) | HBM $\pm 2000\ \text{V}$; CDM $\pm 1000\ \text{V}$ |
| `INA219` (**F02**, pp. 2, 4) | $0{,}30\,V_S$ ($0{,}990\ \text{V}$) | $0{,}70\,V_S$ ($2{,}310\ \text{V}$) | $0{,}40\ \text{V}$ máx. ($0{,}15\ \text{V}$ típ.) a $3\ \text{mA}$ | $3\ \text{pF}$ típ. | `SDA`: $-0{,}3$ a $+6{,}0\ \text{V}$; `SCL`: $-0{,}3$ a $V_S + 0{,}3\ \text{V}$ | SMBus: $28\ \text{ms}$ típ., $35\ \text{ms}$ máx. | HBM $\pm 4000\ \text{V}$; CDM $\pm 750\ \text{V}$; MM $\pm 200\ \text{V}$ |
| `BME280` (**F03**, Tablas 5 y 32) | $0{,}20\,V_{DDIO}$ ($0{,}660\ \text{V}$) | $0{,}80\,V_{DDIO}$ ($2{,}640\ \text{V}$) | $0{,}20\,V_{DDIO}$ a $3\ \text{mA}$ ($V_{DDIO}=1{,}62\ \text{V}$) | — ($C_b \le 400\ \text{pF}$) | $-0{,}3\ \text{V}$ a $V_{DDIO} + 0{,}3\ \text{V}$ | Ninguno (lógica esclava estática) | HBM $\pm 2000\ \text{V}$; CDM $\pm 500\ \text{V}$; MM $\pm 200\ \text{V}$ |
| `AHT20` (**F05**, Tablas 6 y 7, pp. 6–7) | $0{,}30\,V_{DD}$ ($0{,}990\ \text{V}$) | $0{,}70\,V_{DD}$ ($2{,}310\ \text{V}$) | $0{,}40\ \text{V}$ máx. a $I_{OL} \le 4\ \text{mA}$ | — | $-0{,}3\ \text{V}$ a $V_{DD} + 0{,}3\ \text{V}$ ($\pm 10\ \text{mA}$) | Ninguno (lógica estática, $f_{\text{SCL},\min} = 0$) | HBM $\pm 4000\ \text{V}$; MM $\pm 200\ \text{V}$ |

De la Tabla 13.1 se desprenden tres consecuencias inmediatas para el diseño:
1. El umbral de nivel bajo efectivo del bus compartido lo impone el `BME280` con $V_{IL,\max} = 0{,}20\,V_{DDIO} = 0{,}660\ \text{V}$ (seguido del `ESP32-S3` con $0{,}825\ \text{V}$), y el umbral de nivel alto efectivo también lo impone el `BME280` con $V_{IH,\min} = 0{,}80\,V_{DDIO} = 2{,}640\ \text{V}$ (seguido del `ESP32-S3` con $2{,}475\ \text{V}$).
2. Todos los dispositivos salvo el pin `SDA` del `INA219` poseen diodos internos de sujeción hacia su riel de alimentación positivo ($V_{DD} + 0{,}3\ \text{V}$ o $V_{DDIO} + 0{,}3\ \text{V}$) [F02, p. 2; F03, Sección 6.2, p. 32; F05, Tabla 6, p. 6]. Ninguno de los sensores ambientales cumple por tanto el requisito de pines flotantes sin obstrucción al apagar $V_{DD}$ exigido a dispositivos *Fast-mode* puros en `UM10204` [F21, Sección 5.1, p. 33; Tabla 10, Nota 9, p. 44].
3. Únicamente el `INA219` incorpora un temporizador hardware tipo SMBus que reinicia su interfaz interna cuando `SCL` o `SDA` permanecen en bajo durante más de $28$ a $35\ \text{ms}$ [F02, Nota 6, p. 4; F21, Sección 4.2.2, p. 31]. Ni el `BME280` ni el `AHT20` poseen frecuencia mínima de reloj; si quedan reteniendo `SDA` en bajo, jamás liberarán la línea por sí solos.

#### Dimensionamiento analítico de la resistencia de *pull-up* $R_p$

Durante el flanco de subida, todos los transistores de drenador abierto pasan a corte y la capacitancia parásita total de la línea $C_b$ (suma de cables, trazas PCB, pines de CI y capacitancia de unión de los diodos TVS) se carga exponencialmente hacia $V_{DD}$ a través de $R_p$ según $V(t) = V_{DD}(1 - e^{-t / (R_p C_b)})$. Bajo la definición normativa de `UM10204` entre $V(t_1) = 0{,}30\,V_{DD}$ ($t_1 = 0{,}3566749\,R_p C_b$) y $V(t_2) = 0{,}70\,V_{DD}$ ($t_2 = 1{,}2039729\,R_p C_b$), el tiempo de subida $t_r = t_2 - t_1 = \ln(0{,}7/0{,}3)\,R_p C_b = 0{,}8473\,R_p C_b$ acota el valor máximo admisible de $R_p$ [F21, Sección 7.1, Ec. 1, p. 50]:

$$
R_{p(\max),\text{norm}} = \frac{t_{r(\max)}}{0{,}8473 \cdot C_b}
\tag{13.1}
$$

donde:
- $R_{p(\max),\text{norm}}$ es la resistencia máxima de *pull-up* según el criterio $30\ \%$–$70\ \%$ de `UM10204`, en $\Omega$;
- $t_{r(\max)}$ es el tiempo de subida máximo permitido por el modo de velocidad ($1000\ \text{ns}$ en *Standard-mode* a $100\ \text{kHz}$, $300\ \text{ns}$ en *Fast-mode* a $400\ \text{kHz}$ y $120\ \text{ns}$ en *Fast-mode Plus* a $1\ \text{MHz}$; F21, Tabla 11, p. 44), en s;
- $C_b$ es la capacitancia total de carga de cada línea del bus (`SDA` o `SCL`), limitada normativamente a $400\ \text{pF}$ en modos *Standard* y *Fast*, en F.

Cuando en el bus interviene un dispositivo con ventana CMOS más severa $[k_L V_{DD},\ k_H V_{DD}]$ —como el `BME280` con $k_L = 0{,}20$ y $k_H = 0{,}80$—, el tiempo real de tránsito por la región de incertidumbre lógica vale $t_{r,\text{eff}} = \ln[(1 - k_L)/(1 - k_H)]\,R_p C_b$. Para el par $(0{,}20;\ 0{,}80)$, el factor logarítmico asciende a $\ln(4) = 1{,}3863$ ($63{,}6\ \%$ mayor que $0{,}8473$), imponiendo una cota superior conservadora de diseño industrial:

$$
R_{p(\max),\text{estricto}} = \frac{t_{r(\max)}}{\ln\!\left(\dfrac{1 - k_L}{1 - k_H}\right) \cdot C_b} = \frac{t_{r(\max)}}{1{,}3863 \cdot C_b} \quad (\text{con } k_L = 0{,}20,\; k_H = 0{,}80)
\tag{13.2}
$$

donde:
- $R_{p(\max),\text{estricto}}$ es la resistencia máxima de *pull-up* que garantiza el cruce de $0{,}20\,V_{DD}$ a $0{,}80\,V_{DD}$ dentro de $t_{r(\max)}$, en $\Omega$;
- $k_L$ y $k_H$ son las fracciones adimensionales del umbral bajo más exigente y del umbral alto más exigente entre todos los nodos conectados al bus.

Adicionalmente, en buses con muchos dispositivos o contaminación superficial húmeda, la corriente total de fuga en estado alto $I_{i,\text{total}}$ no debe degradar el margen de ruido alto $V_{nH} = 0{,}20\,V_{DD}$ [F21, Tabla 11, p. 44; Sección 7.4, p. 53], lo que añade el techo estático $R_p \le (V_{DD} - V_{IH,\min} - V_{\text{margen}})/I_{i,\text{total}}$ (con $I_i \le 10\ \mu\text{A}$ por pin según F21, Tabla 10, aunque en `ESP32-S3`, `INA219` y `AHT20` es $\le 1\ \mu\text{A}$ en condiciones secas).

En el extremo opuesto, cuando un transmisor conduce a nivel bajo, la resistencia $R_p$ no puede ser tan pequeña que supere la corriente máxima de sumidero garantizada $I_{OL}$ ($3\ \text{mA}$ a $V_{OL(\max)} = 0{,}4\ \text{V}$ en modos *Standard* y *Fast* para $V_{DD} > 2\ \text{V}$) [F21, Sección 7.1, Ec. 2, p. 50]:

$$
R_{p(\min)} = \frac{V_{DD,\max} - V_{OL(\max)}}{I_{OL}}
\tag{13.3}
$$

donde:
- $R_{p(\min)}$ es la resistencia mínima admisible de *pull-up*, en $\Omega$;
- $V_{DD,\max}$ es la tensión máxima del riel de polarización considerando la tolerancia del regulador, en V;
- $V_{OL(\max)}$ es la tensión máxima garantizada de salida en nivel bajo ($0{,}40\ \text{V}$ en F21, F02 y F05), en V;
- $I_{OL}$ es la corriente mínima de sumidero especificada ($0{,}003\ \text{A}$ en modos *Standard* y *Fast*), en A.

La combinación simultánea de las ecuaciones (13.1) y (13.3) explica por qué *Fast-mode* ($400\ \text{kHz}$, $t_{r(\max)} = 300\ \text{ns}$) falla en cables moderados aunque $C_b$ no supere los $400\ \text{pF}$: igualando $R_{p(\min)} = R_{p(\max),\text{norm}}$ para $V_{DD,\max} = 3{,}30\ \text{V}$ ($R_{p(\min)} = 966{,}7\ \Omega$), la capacitancia crítica sobre la cual la ventana resistiva simple desaparece por completo ($R_{p(\max)} < R_{p(\min)}$) es $C_{b,\text{crit}} = 300\ \text{ns} / (0{,}8473 \times 966{,}7\ \Omega) = 366{,}3\ \text{pF}$ (y apenas $223{,}9\ \text{pF}$ bajo el criterio estricto de la Ec. 13.2, en plena concordancia con la advertencia de `UM10204` Sección 5.1, p. 34, que restringe el uso de resistencias simples en *Fast-mode* a cargas de hasta $\sim 200\ \text{pF}$). Cuando $C_b$ excede dicho límite sin emplear fuentes de corriente activas ni *buffers* segmentadores, la norma prescribe reducir la frecuencia de reloj por debajo de la frecuencia máxima admisible [F21, Sección 7.2.1, Ec. 3, p. 51]:

$$
f_{\max} = \frac{1}{t_{\text{LOW}(\min)} + t_{\text{HIGH}(\min)} + t_{r(\text{actual})} + t_{f(\text{actual})}}
\tag{13.4}
$$

donde:
- $f_{\max}$ es la frecuencia máxima operativa admisible del reloj `SCL`, en Hz;
- $t_{\text{LOW}(\min)}$ y $t_{\text{HIGH}(\min)}$ son los periodos mínimos en bajo y en alto del dispositivo más restrictivo del bus ($4{,}7\ \mu\text{s}$ y $4{,}0\ \mu\text{s}$ en *Standard-mode*; $1{,}3\ \mu\text{s}$ y $0{,}6\ \mu\text{s}$ en *Fast-mode*; F21, Tabla 11, p. 44), en s;
- $t_{r(\text{actual})}$ y $t_{f(\text{actual})}$ son los tiempos reales de subida y bajada medidos o calculados con $R_p$ y $C_b$, en s.

#### Efecto divisor de las resistencias serie de protección $R_s$

Para amortiguar oscilaciones (*ringing*), reducir bordes abruptos y limitar picos de corriente durante eventos ESD, la sección 7.3 de `UM10204` contempla insertar resistencias serie $R_s$ junto a los pines `SDA` y `SCL` de cada dispositivo [F21, Fig. 45, p. 53]. No obstante, cuando un esclavo o el maestro conduce la línea a tierra con una tensión interna de drenador $V_{OL,\text{drv}}$ a través de su resistencia serie $R_s$, la resistencia $R_p$ conectada directamente al tronco del bus forma un divisor resistivo que eleva el nivel bajo $V_{\text{BUS,LOW}}$ observado por el resto de los receptores:

$$
V_{\text{BUS,LOW}} = V_{OL,\text{drv}} + \frac{R_s}{R_p + R_s}\left(V_{DD} - V_{OL,\text{drv}}\right) \le V_{\text{LOW,adm}}
\tag{13.5}
$$

donde:
- $V_{\text{BUS,LOW}}$ es la tensión estacionaria en nivel bajo sobre el tronco común del bus I2C, en V;
- $V_{OL,\text{drv}}$ es la caída interna del transistor de salida del dispositivo transmisor ($0{,}15\ \text{V}$ típica y $0{,}40\ \text{V}$ máxima a $3\ \text{mA}$; F02, p. 4), en V;
- $R_s$ es la resistencia serie intercalada entre el pin del transmisor y el tronco donde reside $R_p$, en $\Omega$;
- $R_p$ es la resistencia efectiva equivalente de *pull-up* del bus, en $\Omega$;
- $V_{\text{LOW,adm}}$ es el techo máximo permitido en el tronco para preservar el margen de ruido bajo (por ejemplo, $V_{IL,\max} - V_{nL} = 0{,}30\,V_{DD} - 0{,}10\,V_{DD} = 0{,}20\,V_{DD}$ en `UM10204` Sección 7.3, p. 53, que coincide exactamente con $V_{IL,\max} = 0{,}20\,V_{DDIO}$ del `BME280`), en V.

Despejando $R_s$ de la Ec. (13.5) se obtiene la cota máxima de resistencia serie compatible con el reconocimiento fiable de bits `0` y pulsos `ACK`:

$$
R_{s(\max)} = R_p \cdot \frac{V_{\text{LOW,adm}} - V_{OL,\text{drv}}}{V_{DD} - V_{\text{LOW,adm}}}
\tag{13.6}
$$

Esta expresión demuestra por qué las resistencias serie elevadas ($470\ \Omega$ a $1\ \text{k}\Omega$, habituales en entradas táctiles o GPIOs lentos; F01, Sección 1.3.14, p. 20) resultan fatales en buses I2C con *pull-ups* bajos ($1{,}8$ a $2{,}2\ \text{k}\Omega$): elevan $V_{\text{BUS,LOW}}$ a $0{,}7$–$1{,}1\ \text{V}$, impidiendo que el maestro o el `BME280` reconozcan los pulsos `ACK`.

#### Diafonía capacitiva (`crosstalk`) entre `SCL` y `SDA`

Cuando `SCL` y `SDA` discurren paralelas y próximas a lo largo de un cable plano o un par trenzado compartido, existe una capacitancia mutua $C_{\text{mut}}$ entre ambos conductores además de la capacitancia de cada hilo respecto de masa y alimentación AC ($C_{b,\text{SCL}}$). Como señala Texas Instruments en `SCPA069` [F22, Sección 3, p. 4] y `UM10204` [F21, Sección 7.5, p. 54], una línea I2C es altamente vulnerable cuando se encuentra en estado lógico ALTO, pues solo está sostenida por la impedancia elevada de $R_p$ (kiloohmios), mientras que el conductor agresor es arrastrado a tierra por un MOSFET de baja impedancia $R_{\text{on}}$ (decenas de ohmios) en un tiempo $t_f$ de decenas de nanosegundos. Si $t_f \ll R_p(C_{b,\text{SCL}} + C_{\text{mut}})$, la red se comporta durante el flanco descendente de $-\Delta V_{\text{agg}} \approx -V_{DD}$ como un divisor capacitivo puro, induciendo una caída negativa $\Delta V_{\text{xtalk}}$ sobre la línea víctima en alto:

$$
\Delta V_{\text{xtalk}} = V_{DD} \cdot \frac{C_{\text{mut}}}{C_{b,\text{SCL}} + C_{\text{mut}}}, \qquad V_{\text{víctima,min}} = V_{DD} - \Delta V_{\text{xtalk}}
\tag{13.7}
$$

donde:
- $\Delta V_{\text{xtalk}}$ es la amplitud del pulso negativo acoplado por diafonía sobre la línea en nivel alto, en V;
- $C_{\text{mut}}$ es la capacitancia mutua total entre `SCL` y `SDA` a lo largo del trazado o cable, en F;
- $C_{b,\text{SCL}}$ es la capacitancia de la línea víctima hacia masa y rieles desacoplados, en F;
- $V_{\text{víctima,min}}$ es la tensión instantánea mínima alcanzada durante el transitorio acoplado, en V.

Para que ningún receptor interprete el hundimiento como una caída de reloj o una condición `START` espuria, debe cumplirse $V_{\text{víctima,min}} \ge V_{IH,\min} + V_{\text{margen}}$, lo que equivale a exigir $C_{\text{mut}} \ll C_{b,\text{SCL}}$. Por ello, tanto `UM10204` (para longitudes $> 10\ \text{cm}$) [F21, Sección 7.5, p. 54] como el manual del `AHT20` [F05, Sección 2.7, p. 6] prescriben intercalar físicamente `VDD` y/o `GND` (`VSS`) entre `SDA` y `SCL` en cintas planas (`SDA – VDD – VSS – SCL` o `SDA – VSS – SCL`) y, en cables de pares trenzados, trenzar `SCL` con `GND` en un par y `SDA` con `VDD` (desacoplado con $100\ \text{nF}$ a `GND` en ambos extremos) o con un segundo hilo `GND` en otro par, jamás trenzando `SCL` directamente con `SDA`.

---

### 13.2.2 Mecánica del bus bloqueado (*stuck bus*) y arquitectura del controlador I2C del ESP32-S3

Un bloqueo de bus I2C en línea de datos (*SDA stuck low*) ocurre cuando un dispositivo esclavo mantiene activado su transistor de drenador abierto sobre `SDA` de manera indefinida mientras `SCL` permanece en alto [F22, Sección 1, p. 2]. Como una condición `START` requiere una transición de alto a bajo en `SDA` con `SCL` alto y una condición `STOP` requiere una transición de bajo a alto en `SDA` con `SCL` alto [F21, Sección 3.1.4, p. 9], el maestro pierde la capacidad física de señalizar el inicio o el fin de trama y todo el segmento I2C queda paralizado.

En sistemas embebidos industriales, dos mecanismos desencadenan este estado en esclavos con máquina de estados estática (`BME280` y `AHT20`):

1. **Desincronización de reloj por flanco espurio (`false clock edge`) [F22, Sección 2, Fig. 2-1, pp. 2–3]:** si la diafonía, la interferencia electromagnética (EMI) o una inserción en caliente inyectan un pulso parásito cuya anchura cae entre el umbral del filtro antipicos del maestro y el del esclavo (por ejemplo, un pulso de $60\ \text{ns}$ cuando el controlador filtra hasta $50\ \text{ns}$ y el esclavo hasta $70\ \text{ns}$), uno de los dos avanza su contador interno de bits un ciclo antes que el otro. En el ejemplo documentado por `SCPA069`, cuando el maestro cree haber completado el noveno pulso y libera el bus, la máquina de estados del esclavo recién alcanza su octavo flanco de bajada y activa `SDA = 0` para emitir su bit `ACK` del noveno ciclo, quedando a la espera indefinida de un noveno flanco descendente de `SCL` que el maestro ya no enviará.
2. **Reinicio asíncrono del microcontrolador a mitad de lectura:** si el ESP32-S3 sufre un reinicio por *watchdog*, caída transitoria de alimentación (*brownout*) o conmutación OTA justo mientras un sensor transmite un bit `0` dentro de una lectura en ráfaga (por ejemplo, `0xF7`–`0xFE` en el `BME280` o los 6 bytes de datos más CRC del `AHT20`), el SoC reinicia su periférico I2C en estado reposo, pero el sensor externo —cuya alimentación no cayó por debajo de su umbral de *Power-On Reset*— conserva su registro de desplazamiento anclado en ese bit `0` sobre `SDA`. Al arrancar el nuevo firmware (incluso durante la ventana crítica `ESP_OTA_IMG_PENDING_VERIFY`; Sección 4.2.4), el controlador detecta el bus ocupado o falla por *timeout*, pudiendo provocar un *rollback* innecesario si no ejecuta primero una rutina de limpieza de bus.

#### Cota de pulsos para liberación activa (*Bus Clear*)

Supóngase que el esclavo bloqueado se halla reteniendo `SDA = 0` en el bit $k \in \{1, 2, \dots, 8\}$ de un byte leído por el maestro (o en el bit 9 de reconocimiento `ACK` de una escritura). Si el maestro mantiene su propio drenador de `SDA` abierto (de modo que cuando el esclavo suelte `SDA`, la resistencia $R_p$ eleve la línea a `1`, lo cual representa un `NACK` del maestro al final del byte leído; F21, Sección 3.1.6, p. 10) e inyecta pulsos completos de reloj sobre `SCL`:
- Si el esclavo estaba enviando `ACK` ($k = 9$), liberará `SDA` tras el primer flanco descendente de `SCL` ($1$ pulso).
- Si el esclavo estaba transmitiendo el primer bit ($k = 1$) de un byte, desplazará los $7$ bits restantes en los pulsos $1$ a $7$, liberará `SDA` tras el octavo flanco descendente para leer el bit de confirmación del maestro y, al muestrear `SDA = 1` (`NACK`) en el noveno pulso de `SCL`, dará por concluida la lectura y dejará `SDA` libre de forma permanente [F21, Sección 3.1.16, p. 19].

En consecuencia, $9$ pulsos de reloj seguidos de una condición explícita `STOP` bastan para vaciar cualquier registro de desplazamiento estándar de $8\ \text{bits} + \text{ACK}$ [F21, Sección 3.1.16, p. 19], mientras que Texas Instruments recomienda entre $8$ y $16$ pulsos seguidos de `STOP` para cubrir además dispositivos con máquinas internas extendidas o *buffers* como el `TCA4307` (que detecta `SDA` retenida en bajo por más de $t_{\text{stuckbus}} = 40\ \text{ms}$ y emite hasta $16$ pulsos automáticamente) [F22, Sección 6, p. 6]. Si tras esta secuencia `SDA` continúa en bajo —o si la línea bloqueada en bajo es `SCL` por un fallo permanente de *clock stretching* o latch-up—, la única vía física de recuperación es el pin de reinicio hardware o el corte temporal de alimentación del esclavo para forzar su circuito obligatorio de *Power-On Reset* (POR) [F21, Sección 3.1.16, p. 19; F22, Sección 1, p. 2].

#### Temporización, filtrado, *timeouts* y generación de pulsos en el ESP32-S3

El SoC ESP32-S3 integra dos controladores hardware idénticos: `I2C0` en la dirección base `0x6001_3000` e `I2C1` en `0x6002_7000` [F08, Tabla 4.3-3, pp. 408–409]. Cada controlador separa el dominio de acceso a registros (`APB_CLK`, hasta $80\ \text{MHz}$) del dominio funcional `I2C_SCLK`, alimentado desde el cristal principal `XTAL_CLK` ($40\ \text{MHz}$, `I2C_SCLK_SEL = 0`) o desde el oscilador interno `RC_FAST_CLK` ($17{,}5\ \text{MHz}$, `I2C_SCLK_SEL = 1`) a través de un divisor fraccionario (`I2C_CLK_CONF_REG`, desplazamiento `0x0054`), con la restricción $f_{\text{I2C\_SCLK}} / f_{\text{SCL}} > 20$ [F08, Sección 27.4.1, p. 988; Sección 27.4.7, p. 992]. Todo cambio en registros síncronos exige escribir `1` en el bit `I2C_CONF_UPGATE` (bit 11 de `I2C_CTR_REG`, `0x0004`) para transferir los parámetros al dominio `I2C_SCLK` [F08, Sección 27.4.5, Tabla 27.4-1, pp. 989–990].

En modo maestro, siempre que el flanco ascendente de `SCL` supere el umbral alto dentro de `(I2C_SCL_WAIT_HIGH_PERIOD + 1)` ciclos de `I2C_SCLK`, la frecuencia efectiva de reloj generada por la máquina `SCL_FSM` viene dada por [F08, Sección 27.4.7, p. 992]:

$$
f_{\text{SCL}} = \frac{f_{\text{I2C\_SCLK}}}{\text{I2C\_SCL\_LOW\_PERIOD} + \text{I2C\_SCL\_HIGH\_PERIOD} + \text{I2C\_SCL\_WAIT\_HIGH\_PERIOD} + 3}
\tag{13.8}
$$

donde:
- $f_{\text{SCL}}$ es la frecuencia resultante en la línea `SCL`, en Hz;
- $f_{\text{I2C\_SCLK}}$ es la frecuencia del reloj derivado del módulo I2C, en Hz;
- `I2C_SCL_LOW_PERIOD`, `I2C_SCL_HIGH_PERIOD` e `I2C_SCL_WAIT_HIGH_PERIOD` son los valores enteros cargados en `I2C_SCL_LOW_PERIOD_REG` (`0x0000`) e `I2C_SCL_HIGH_PERIOD_REG` (`0x0038`), adimensionales.

Tres bloques hardware del Capítulo 27 de **F08** resultan determinantes para la resiliencia en campo:

1. **Filtro digital programable de picos (`I2C_FILTER_CFG_REG`, `0x0050`) [F08, Sección 27.4.2, pp. 988–989; Registro 27.15, p. 1024]:** al activar `I2C_SCL_FILTER_EN` (bit 8) e `I2C_SDA_FILTER_EN` (bit 9), el hardware descarta cualquier pulso en `SCL` o `SDA` cuya duración sea estrictamente menor que `I2C_SCL_FILTER_THRES[3:0]` o `I2C_SDA_FILTER_THRES[3:0]` ciclos de `I2C_SCLK`:
   $$
   t_{\text{glitch,sup}} = \frac{\text{I2C\_SCL\_FILTER\_THRES}}{f_{\text{I2C\_SCLK}}}
   \tag{13.9}
   $$
   donde $t_{\text{glitch,sup}}$ es el ancho máximo de espurio suprimido, en s. En ESP-IDF (`glitch_ignore_cnt = 7` por defecto; F19, p. 2) con $f_{\text{I2C\_SCLK}} = 40\ \text{MHz}$, el filtro suprime pulsos menores de $7 / 40\ \text{MHz} = 175\ \text{ns}$, superando con holgura el mínimo de $50\ \text{ns}$ exigido por `UM10204` [F21, Tabla 10, p. 43] e igualando o superando los filtros analógicos internos de los esclavos para evitar la asimetría descrita en `SCPA069`.
2. **Triple supervisión por *timeout* hardware [F08, Sección 27.4.8, pp. 992–993; Registros 27.9, 27.10 y 27.12, pp. 1020–1023]:** el periférico vigila simultáneamente la permanencia sin cambios de `SCL_FSM` (`I2C_SCL_ST_TO_I2C[4:0]` en `0x0078`), de `SCL_MAIN_FSM` (`I2C_SCL_MAIN_ST_TO_I2C[4:0]` en `0x007C`) y del nivel físico de `SCL` (`I2C_TIME_OUT_VALUE[4:0]` y bit `I2C_TIME_OUT_EN` en `I2C_TO_REG`, `0x000C`). En los tres casos, el umbral temporal obedece a una ley exponencial en base 2:
   $$
   T_{\text{TO}} = \frac{2^{\text{I2C\_TIME\_OUT\_VALUE}}}{f_{\text{I2C\_SCLK}}}
   \tag{13.10}
   $$
   donde $T_{\text{TO}}$ es el tiempo máximo con `SCL` invariante antes de disparar `I2C_TIME_OUT_INT` y devolver el controlador a reposo, en s. Con el valor de reinicio `0x10` ($16$) y $f_{\text{I2C\_SCLK}} = 40\ \text{MHz}$, $T_{\text{TO}}$ vale apenas $2^{16} / (40 \times 10^6) = 1{,}6384\ \text{ms}$; por ello, si un esclavo ejecuta *clock stretching* de hasta $12\ \text{ms}$ (escenario advertido en F19, p. 2), debe configurarse `scl_wait_us` en ESP-IDF para elevar el exponente al menos a $19$ ($13{,}11\ \text{ms}$) o $20$ ($26{,}21\ \text{ms}$), manteniéndolo por debajo del *timeout* SMBus de $28\ \text{ms}$ del `INA219` si se desea detectar antes bloqueos de reloj.
3. **Generador hardware de pulsos `SCL` en reposo (`I2C_SCL_SP_CONF_REG`, `0x0080`) [F08, Sección 27.4.4, p. 989; Registro 27.17, p. 1025]:** cuando el maestro está en estado *idle*, escribir el número deseado de pulsos ($1$ a $31$, típicamente $9$) en `I2C_SCL_RST_SLV_NUM[4:0]` (bits `[5:1]`), activar `I2C_SCL_RST_SLV_EN` (bit `0`, autoconfigurable a cero al terminar) y sincronizar con `I2C_CONF_UPGATE = 1` ordena al hardware emitir automáticamente dicha ráfaga de pulsos en `SCL`, tras lo cual el software verifica `I2C_SCL_RST_SLV_EN == 0` y vuelve a escribir `I2C_CONF_UPGATE = 1` para cerrar la secuencia. A nivel de controlador de alto nivel en ESP-IDF v6.1.1, la función `i2c_master_bus_reset(bus_handle)` encapsula el reinicio del bus y de las máquinas de estado del puerto maestro [F19, p. 11].

---

### 13.2.3 Protección contra descargas electrostáticas (ESD) e inductancia parásita de trazado

Las calificaciones ESD listadas en la Tabla 13.1 ($\pm 2\ \text{kV}$ HBM en `ESP32-S3` y `BME280`, $\pm 4\ \text{kV}$ HBM en `INA219` y `AHT20`) corresponden a ensayos de manufactura a nivel de componente (JS-001 / JESD22-A114, con resistencias serie de descarga de $1{,}5\ \text{k}\Omega$ y corrientes pico de $1{,}3$ a $2{,}7\ \text{A}$), diseñadas exclusivamente para manipulación en fábrica bajo control antiestático [F07, Tabla 5-13, Notas 1 y 2, p. 69]. En campo, un operario que conecta una sonda externa o una descarga atmosférica acoplada al apantallamiento somete los conectores a la forma de onda de sistema IEC 61000-4-2, cuyo Nivel 4 ($8\ \text{kV}$ por contacto) inyecta una corriente pico $I_{\text{PEAK}} = 30\ \text{A}$ con un tiempo de subida (del $10\ \%$ al $90\ \%$) de $t_{r,\text{ESD}} = 0{,}8\ \text{ns}$ [F23, Sección 1, Fig. 1-1, p. 2; Sección 2.1, p. 4].

Al instalar un diodo supresor de tensiones transitorias (TVS) entre cada línea del conector externo (`VDD_EXT`, `SDA`, `SCL`, canal analógico `ADC`) y masa (`GND`), la tensión real $V_{\text{ESD}}$ que aparece en el nodo protegido hacia el circuito integrado no depende únicamente de la tensión de ruptura $V_{\text{br\_TVS}}$ y de la resistencia dinámica $R_{\text{DYN(TVS)}}$ del diodo, sino de la caída inductiva $L\,(dI_{\text{ESD}}/dt)$ en el trazado de PCB. Siguiendo la topología parásita de `SLVA680A` —donde $L_1$ es la inductancia desde el conector al camino del TVS, $L_2$ es la inductancia de cualquier derivación en «T» (*stub* o vía previa al pad del TVS), $L_3$ es la inductancia desde el terminal de masa del TVS hasta el plano de referencia `GND`, y $L_4$ es la inductancia de la pista que continúa desde el TVS hasta el CI protegido— [F23, Sección 2.1, Fig. 2-1, p. 4]:

$$
V_{\text{ESD}} = V_{\text{br\_TVS}} + I_{\text{ESD}} \cdot R_{\text{DYN(TVS)}} + \left(L_2 + L_3\right)\frac{dI_{\text{ESD}}}{dt}
\tag{13.11}
$$

donde:
- $V_{\text{ESD}}$ es la tensión transitoria pico impuesta sobre la línea protegida en el punto de derivación hacia el CI, en V;
- $V_{\text{br\_TVS}}$ es la tensión de entrada en conducción por ruptura del supresor TVS, en V;
- $I_{\text{ESD}}$ es la corriente instantánea del pulso electrostático ($30\ \text{A}$ en el pico de $8\ \text{kV}$ IEC 61000-4-2), en A;
- $R_{\text{DYN(TVS)}}$ es la resistencia dinámica del TVS en avalancha, en $\Omega$;
- $L_2$ es la inductancia parásita de derivación (*stub* o vía intercalada entre la pista principal y el pin activo del TVS), que debe ser $0\ \text{H}$ mediante trazado pasante directo, en H;
- $L_3$ es la inductancia entre el pad de tierra del TVS y el plano continuo de referencia `GND`, en H;
- $dI_{\text{ESD}}/dt$ es la pendiente de subida de la corriente de descarga, estimada en `SLVA680A` como $30\ \text{A} / 0{,}8\ \text{ns} \approx 4 \times 10^{10}\ \text{A/s}$ ($3{,}75 \times 10^{10}\ \text{A/s}$ exactos) [F23, Sección 2.1, p. 4].

La magnitud de $dI_{\text{ESD}}/dt = 4 \times 10^{10}\ \text{A/s}$ implica que **cada $0{,}25\ \text{nH}$ de inductancia en $(L_2 + L_3)$ añade $10\ \text{V}$ adicionales** sobre el nodo protegido [F23, p. 4]. Una simple vía mal ubicada entre la pista y el TVS ($L_2 \approx 1{,}5\ \text{nH}$) sumada a una pista estrecha hacia masa ($L_3 \approx 2{,}5\ \text{nH}$) eleva $(L_2 + L_3)\,(dI_{\text{ESD}}/dt)$ a $160\ \text{V}$, inutilizando por completo un TVS excelente.

Incluso con un trazado óptimo ($L_2 = 0$, $L_3 \le 0{,}35\ \text{nH}$ mediante cosido inmediato de múltiples vías al plano `GND` de la capa 2; F01, Sección 1.4.1, p. 20; F23, Sección 2.4, Figs. 2-8 y 2-9, pp. 7–8), $V_{\text{ESD}}$ alcanza decenas de voltios durante nanosegundos, superando $V_{DD} + 0{,}3\ \text{V}$. Al colocar la resistencia serie $R_s$ (dimensionada dentro del límite de la Ec. 13.6) **entre el pad de salida del TVS y el pin del SoC** (incrementando la impedancia hacia el CI junto con $L_4 \gg L_1$), la corriente pico residual $I_{\text{pin,ESD}}$ que circula hacia el diodo interno de sujeción del pin protegido queda acotada por:

$$
I_{\text{pin,ESD}} \approx \frac{V_{\text{ESD}} - \left(V_{DD} + V_{F,\text{int}}\right)}{R_s} \le I_{\text{clamp,adm}}
\tag{13.12}
$$

donde:
- $I_{\text{pin,ESD}}$ es la corriente residual derivada hacia la estructura interna de protección del pin del CI, en A;
- $V_{F,\text{int}}$ es la caída directa del diodo interno a $V_{DD}$ ($\approx 0{,}3\ \text{V}$ según el límite máximo absoluto $V_{DD} + 0{,}3\ \text{V}$ de la Tabla 13.1), en V;
- $R_s$ es la resistencia serie situada aguas abajo del TVS hacia el CI protegido, en $\Omega$;
- $I_{\text{clamp,adm}}$ es el umbral máximo tolerable sin daño ni disparo de *latch-up* CMOS ($\pm 200\ \text{mA}$ en el ensayo JESD78 del `ESP32-S3`, F07, Tabla 5-13, p. 69; $\pm 10\ \text{mA}$ continuos en `AHT20`, F05, Tabla 6, p. 6; $5\ \text{mA}$ continuos en `INA219`, F02, p. 2).

Adicionalmente, el segmento de pista entre el conector y el TVS irradia un campo electromagnético intenso: `SLVA680A` documenta que una esquina a $90^\circ$ bajo una descarga de $8\ \text{kV}$ concentra al menos $7\ \text{kV}$ de campo eléctrico (capaz de ionizar el aire para radios $< 2{,}6\ \text{mm}$) y eleva drásticamente el acoplamiento entre pistas respecto de trazas rectas, curvas o con chaflanes $\le 45^\circ$ [F23, Sección 2.2, Figs. 2-3 y 2-4, pp. 5–6]. Por tanto, el área entre conector y TVS debe tratarse como zona de exclusión (*keep-out*) para cualquier pista no protegida en todas las capas adyacentes.

---

### 13.2.4 Aislamiento de fallos y seccionamiento libre de alimentación fantasma (*back-powering*)

Cuando un transitorio electromagnético o una descarga ESD provoca un bloqueo de pestillo (*latch-up* no destructivo o corrupción del registro interno de control) en un sensor externo que retiene `SDA` o `SCL` en bajo incluso tras los 9 pulsos de reloj, el nodo debe ejecutar un ciclo físico de alimentación sobre esa rama sin perder la telemetría energética interna ni reiniciar el SoC completo.

Para que el seccionamiento sea eléctricamente válido deben evitarse dos errores graves de diseño:

1. **Prohibición de conmutar el retorno de masa (`GND` *low-side switching*) en buses compartidos:** aunque la Figura 15-2 del manual del `AHT20` muestra un interruptor de transistores abriendo el pin `GND` del sensor [F05, Sección 2.5, p. 5], aplicar esa topología cuando `VDD` permanece conectado a $3{,}3\ \text{V}$ y las líneas `SDA`/`SCL` siguen unidas a un bus activo viola la propia Tabla 6 del fabricante (`-0,3 V` mínimo respecto del `GND` del encapsulado; F05, p. 6). En cuanto el transistor abre `GND`, el sustrato local del `AHT20` sube hacia $3{,}3\ \text{V}$; cada vez que el maestro pone `SCL` o `SDA` a $0\ \text{V}$ para comunicarse con otro chip (como el `INA219`), el pin digital del `AHT20` ve $-3{,}3\ \text{V}$ respecto de su pin `GND` local, polarizando en directa sus diodos internos de sustrato y clavando el bus común.
2. **Eliminación de alimentación fantasma (*back-powering*) en conmutación de lado alto (*high-side*):** si se emplea un MOSFET canal P o interruptor de carga sobre `VDD_EXT` pero se dejan las resistencias $R_p$ de `SDA` y `SCL` conectadas al riel permanente `VDD_3V3`, al abrir el interruptor la corriente fluye desde `VDD_3V3` a través de ambas resistencias $R_p$ y de los diodos superiores de protección ESD (`SDA`/`SCL` $\to$ `VDD_EXT`) hacia el riel apagado [F03, Sección 6.2, Fig. 8, p. 32; F05, Sección 3.1, p. 6]:
   $$
   V_{\text{VDD\_EXT,fantasma}} \approx V_{DD} - V_{F,\text{int}} - \left(\frac{R_p}{2}\right) I_{\text{fuga,rama}}
   \tag{13.13}
   $$
   donde $I_{\text{fuga,rama}}$ es la corriente de reposo de los sensores colgados de `VDD_EXT`. Dado que el `BME280` en *sleep* consume $0{,}1\ \mu\text{A}$ [F03, Tabla 1, p. 8] y el `AHT20` en reposo consume $0{,}25\ \mu\text{A}$ [F05, Tabla 2, p. 2], el producto $(R_p/2)\,I_{\text{fuga,rama}}$ es de apenas milivoltios y `VDD_EXT` queda flotando en $\sim 2{,}9$–$3{,}0\ \text{V}$: jamás desciende por debajo del umbral de *Power-On Reset* del `BME280` ($V_{DD} < 1{,}58\ \text{V}$ y $V_{DDIO} < 0{,}65\ \text{V}$; F03, Tabla 1, p. 8) e infringe la regla obligatoria del `AHT20` según la cual `VDD` debe energizarse antes o simultáneamente con `SCL` y `SDA` para impedir estados no operativos tras el encendido [F05, Sección 3.1, p. 6].

La arquitectura industrial que resuelve simultáneamente el aislamiento de cortocircuitos de cable, el *Power-On Reset* garantizado y la restricción de tensión de arranque en pines ADC del ESP32-S3 (Sección 1.2.6, Ec. (1.11) y Sección 12.2.7; F01, Sección 1.3.11, p. 17) divide los periféricos en dos dominios físicos independientes:
- **Dominio interno crítico (`I2C0`, `0x6001_3000`):** enrutado exclusivamente dentro de la PCB hacia el monitor `INA219` (y periféricos locales de placa), con *pull-ups* de $4{,}7\ \text{k}\Omega$ al riel principal `VDD_3V3` y velocidad de $400\ \text{kHz}$. Un cable externo aplastado o cortocircuitado a masa en el campo jamás interrumpe la telemetría de tensión y corriente del nodo.
- **Dominio externo seccionable (`I2C1`, `0x6002_7000` + excitación ADC):** alimentado por un riel conmutado `VDD_EXT` mediante un interruptor de lado alto comandado por un GPIO libre de *glitches* de encendido (p. ej., `GPIO21` o `GPIO38`; Secciones 1.2.5 y 1.2.6; F01, Tabla 10, p. 17), dotado de resistencia de purga (*bleeder*) $R_{\text{bleed}} = 10\ \text{k}\Omega$ a `GND` y con las resistencias de *pull-up* $R_p$ de `I2C1` conectadas a **`VDD_EXT`** (no a `VDD_3V3`). Antes de abrir `VDD_EXT`, el firmware deshabilita los *pull-ups* internos de los GPIOs de `I2C1` y fuerza `SDA` y `SCL` a $0\ \text{V}$: así `VDD_EXT` descarga sus condensadores locales de desacoplo hasta $< 0{,}10\ \text{V}$ en pocos milisegundos con cero corriente fantasma, y al reenergizar `VDD_EXT` se respeta estrictamente la secuencia de encendido del `AHT20` (esperando $\ge 5\ \text{ms}$ antes de liberar `SCL`/`SDA` a alto y $\ge 40\ \text{ms}$ antes de emitir el primer comando; F05, Sección 2.5, Fig. 15-1, p. 5, y Sección 5.4, p. 8). Cuando por restricción de pines solo se dispone de un único puerto I2C, la rama externa debe aislarse mediante un *buffer* con desconexión automática de bus bloqueado como el `TCA4307` [F22, Sección 6, p. 6].

---

## 13.3 Implementación práctica paso a paso

### 13.3.1 Topología de interfaz física, conector externo y trazado ESD

La interfaz hacia el mazo externo de sensores ambientales (`BME280` en `0x76` y `AHT20` en `0x38`) debe implementarse siguiendo estrictamente esta secuencia espacial desde el borde de la PCB hacia el interior [F01, Sección 1.4.2, p. 22; F05, Sección 2.7, p. 6; F21, Sección 7.5, p. 54; F23, Secciones 2.1–2.4, pp. 4–8]:

1. **Asignación de pines en el conector y cable apantallado de 2 pares trenzados + malla:**
   - Pin 1: `VDD_EXT` ($3{,}3\ \text{V}$ conmutado en lado alto), trenzado con Pin 2 (`SDA_EXT`) y desacoplado a `GND` con $100\ \text{nF}$ cerámico (`X7R`) en el extremo de la PCB (aguas abajo del interruptor de carga) y con $100\ \text{nF}$ junto a cada sensor en el cabezal remoto [F03, Fig. 17, p. 39; F05, Sección 3.1, p. 6; F21, Sección 7.5, p. 54].
   - Pin 2: `SDA_EXT` (datos de `I2C1`).
   - Pin 3: `GND` (retorno limpio), interpuesto físicamente entre `SDA_EXT` y `SCL_EXT` en la huella del conector y trenzado a lo largo del cable con Pin 4 (`SCL_EXT`).
   - Pin 4: `SCL_EXT` (reloj de `I2C1`).
   - Pin 5 / Carcasa: malla de blindaje conectada al chasis o al plano `GND` junto al conector mediante vía múltiple de gran diámetro [F21, Sección 7.5, p. 54; F23, Sección 2.4, p. 7].
2. **Etapa primaria de enclavamiento ESD inmediata al conector (`< 2 mm`):** las pistas `VDD_EXT`, `SDA_EXT` y `SCL_EXT` entran en línea recta (o con curvas suaves / ángulos $\le 45^\circ$, prohibidas las esquinas de $90^\circ$) directamente sobre los pads activos de diodos TVS unidireccionales de baja capacitancia ($C_{\text{TVS}} \le 10$–$15\ \text{pF}$, $V_{\text{RWM}} = 3{,}3\ \text{V}$, $V_{\text{br}} \approx 3{,}8$–$4{,}5\ \text{V}$) en configuración **pasante sin derivación** ($L_2 = 0\ \text{nH}$) y **sin vías entre el conector y el TVS** [F23, Sección 2.1, p. 4, y Sección 2.3, Caso 1, p. 6]. El pad `GND` del TVS se une en la misma capa `TOP` a un vertido local cosido mediante al menos $4$ vías cortas de taladro amplio al plano continuo `GND` de la capa 2 ($L_3 \le 0{,}35\ \text{nH}$) [F23, Fig. 2-8, p. 8]. Ninguna traza interna desprotegida cruza la franja entre el conector y el TVS en ninguna capa.
3. **Etapa secundaria de polarización, purga y limitación serie:** aguas abajo del TVS sobre la PCB principal se ubican la resistencia de descarga $R_{\text{bleed}} = 10\ \text{k}\Omega$ entre `VDD_EXT` y `GND`, las dos resistencias de *pull-up* $R_p = 2{,}2\ \text{k}\Omega$ conectadas entre `VDD_EXT` y las líneas `SDA_EXT`/`SCL_EXT`, y por último las resistencias serie $R_s = 150\ \Omega$ inmediatamente antes de dirigirse a los pines GPIO asignados a `I2C1` en el ESP32-S3 ($L_4 \gg L_1$).

### 13.3.2 Firmware resiliente en ESP-IDF v6.1.1: recuperación en tres niveles

El siguiente módulo en C para ESP-IDF v6.1.1 implementa el gestor completo de resiliencia del bus externo `I2C1`. explicita todas sus hipótesis de hardware:
- `I2C1` usa `GPIO17` (`SDA`) y `GPIO18` (`SCL`), y el interruptor de lado alto de `VDD_EXT` (activo en alto, p. ej., interruptor integrado de carga o par NPN + P-MOSFET con *pull-down* en base) es gobernado por `GPIO21` (libre de *glitches* de encendido; F01, p. 17).
- Configura `glitch_ignore_cnt = 7` ($175\ \text{ns}$ a $40\ \text{MHz}$) y `scl_wait_us = 20000` ($20\ \text{ms}$) por dispositivo [F19, pp. 2, 12].
- Si una transacción falla con `ESP_ERR_TIMEOUT` o `ESP_ERR_INVALID_STATE`, ejecuta de manera determinista:
  - **Nivel 1 (*Bus Clear* sin pérdida de configuración):** desinstala temporalmente el bus maestro, muestrea el estado físico de `SCL` y `SDA`, y si `SCL` está en alto pero `SDA` retenida en bajo (o por precaución ante desincronización), alterna `SCL` en drenador abierto hasta $9$ ciclos a $100\ \text{kHz}$ verificando liberación temprana, emite una condición explícita `STOP`, reinstala el controlador e invoca `i2c_master_bus_reset()` (que acciona el mecanismo hardware del periférico; F08, Sección 27.4.4; F19, p. 11; F21, Sección 3.1.16; F22, Sección 6).
  - **Nivel 2 (*Soft Reset* por protocolo):** si el bus físico queda libre pero un sensor devuelve datos corruptos o estado inconsistente, envía `0xBA` al `AHT20` ($\le 20\ \text{ms}$; F05, Sección 5.5, p. 9) y `0xB6` al registro `0xE0` del `BME280` ($\le 2\ \text{ms}$; F03, Sección 5.4.2, p. 27, y Tabla 1, p. 8).
  - **Nivel 3 (*Power Cycle* aislado sin *back-powering*):** si `SCL` está clavada en bajo o `SDA` sigue en bajo tras los 9 pulsos, fuerza `SDA = 0` y `SCL = 0` sin *pull-ups* internos, apaga `VDD_EXT` durante $15\ \text{ms}$ (descargando $200\ \text{nF}$ a través de $10\ \text{k}\Omega$ en $\tau = 2\ \text{ms}$ hasta $< 2\ \text{mV}$), reenergiza `VDD_EXT`, espera $10\ \text{ms}$ con `VDD_EXT` estable antes de liberar `SCL`/`SDA` a alto, aguarda los $40\ \text{ms}$ obligatorios de arranque del `AHT20` [F05, Sección 5.4, p. 8] y reinicializa ambos sensores.

```c
#include <stdbool.h>
#include <stdint.h>
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "i2c_resilience";

#define EXT_I2C_PORT            I2C_NUM_1
#define EXT_I2C_SDA_GPIO        GPIO_NUM_17
#define EXT_I2C_SCL_GPIO        GPIO_NUM_18
#define EXT_VDD_EN_GPIO         GPIO_NUM_21   /* GPIO sin glitches de arranque (F01, p. 17) */

#define EXT_I2C_FREQ_HZ         100000U       /* Standard-mode 100 kHz para cable externo */
#define EXT_I2C_SCL_WAIT_US     20000U        /* Soporta hasta 20 ms de clock stretching (F19) */
#define EXT_I2C_XFER_TIMEOUT_MS 50            /* Timeout acotado por transaccion (nunca -1) */

#define BME280_I2C_ADDR         0x76U         /* SDO a GND (F03, Sec. 6.2, p. 32) */
#define AHT20_I2C_ADDR          0x38U         /* Direccion fija de 7 bits (F05, Sec. 5.3, p. 8) */

typedef struct {
    i2c_master_bus_handle_t bus;
    i2c_master_dev_handle_t dev_bme280;
    i2c_master_dev_handle_t dev_aht20;
    uint32_t bus_clear_count;
    uint32_t soft_reset_count;
    uint32_t power_cycle_count;
    bool     branch_isolated;
} ext_sensor_bus_t;

static esp_err_t ext_bus_mount_driver(ext_sensor_bus_t *ctx)
{
    const i2c_master_bus_config_t bus_cfg = {
        .i2c_port = EXT_I2C_PORT,
        .sda_io_num = EXT_I2C_SDA_GPIO,
        .scl_io_num = EXT_I2C_SCL_GPIO,
        .clk_source = I2C_CLK_SRC_XTAL,       /* 40 MHz determinista (F08, Sec. 27.4.1) */
        .glitch_ignore_cnt = 7,               /* 175 ns @ 40 MHz > 50 ns UM10204 */
        .flags.enable_internal_pullup = false /* Pull-ups externos de 2.2 kOhm a VDD_EXT */
    };
    esp_err_t err = i2c_new_master_bus(&bus_cfg, &ctx->bus);
    if (err != ESP_OK) {
        return err;
    }

    const i2c_device_config_t bme_cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = BME280_I2C_ADDR,
        .scl_speed_hz = EXT_I2C_FREQ_HZ,
        .scl_wait_us = EXT_I2C_SCL_WAIT_US,
    };
    err = i2c_master_bus_add_device(ctx->bus, &bme_cfg, &ctx->dev_bme280);
    if (err != ESP_OK) {
        i2c_del_master_bus(ctx->bus);
        ctx->bus = NULL;
        return err;
    }

    const i2c_device_config_t aht_cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = AHT20_I2C_ADDR,
        .scl_speed_hz = EXT_I2C_FREQ_HZ,
        .scl_wait_us = EXT_I2C_SCL_WAIT_US,
    };
    err = i2c_master_bus_add_device(ctx->bus, &aht_cfg, &ctx->dev_aht20);
    if (err != ESP_OK) {
        i2c_master_bus_rm_device(ctx->dev_bme280);
        i2c_del_master_bus(ctx->bus);
        ctx->dev_bme280 = NULL;
        ctx->bus = NULL;
        return err;
    }
    return ESP_OK;
}

static void ext_bus_unmount_driver(ext_sensor_bus_t *ctx)
{
    if (ctx->dev_aht20 != NULL) {
        (void)i2c_master_bus_rm_device(ctx->dev_aht20);
        ctx->dev_aht20 = NULL;
    }
    if (ctx->dev_bme280 != NULL) {
        (void)i2c_master_bus_rm_device(ctx->dev_bme280);
        ctx->dev_bme280 = NULL;
    }
    if (ctx->bus != NULL) {
        (void)i2c_del_master_bus(ctx->bus);
        ctx->bus = NULL;
    }
}

/* Nivel 1: 9 pulsos SCL en drenador abierto + condicion STOP (F21 Sec. 3.1.16; F22 Sec. 6) */
static esp_err_t ext_bus_recover_level1_bus_clear(ext_sensor_bus_t *ctx)
{
    ctx->bus_clear_count++;
    ext_bus_unmount_driver(ctx);

    const gpio_config_t od_cfg = {
        .pin_bit_mask = (1ULL << EXT_I2C_SDA_GPIO) | (1ULL << EXT_I2C_SCL_GPIO),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&od_cfg));
    gpio_set_level(EXT_I2C_SDA_GPIO, 1);
    gpio_set_level(EXT_I2C_SCL_GPIO, 1);
    esp_rom_delay_us(10);

    /* Si SCL esta retenida en bajo por un esclavo, los pulsos SCL son inviables (F21, p. 19) */
    if (gpio_get_level(EXT_I2C_SCL_GPIO) == 0) {
        ESP_LOGW(TAG, "SCL clavada en nivel bajo; escalando directamente a ciclo de potencia");
        return ESP_ERR_INVALID_STATE;
    }

    /* Emitir 9 pulsos de reloj a ~100 kHz (5 us bajo + 5 us alto) con SDA liberada (NACK) */
    for (int pulse = 0; pulse < 9; ++pulse) {
        gpio_set_level(EXT_I2C_SCL_GPIO, 0);
        esp_rom_delay_us(5);
        gpio_set_level(EXT_I2C_SCL_GPIO, 1);
        esp_rom_delay_us(5);
        if (gpio_get_level(EXT_I2C_SDA_GPIO) == 1) {
            /* Completar el pulso actual y salir listo para emitir STOP */
            break;
        }
    }

    /* Generar condicion explicita STOP: SCL bajo -> SDA bajo -> SCL alto -> SDA alto */
    gpio_set_level(EXT_I2C_SCL_GPIO, 0);
    esp_rom_delay_us(5);
    gpio_set_level(EXT_I2C_SDA_GPIO, 0);
    esp_rom_delay_us(5);
    gpio_set_level(EXT_I2C_SCL_GPIO, 1);
    esp_rom_delay_us(5);
    gpio_set_level(EXT_I2C_SDA_GPIO, 1);
    esp_rom_delay_us(10);

    bool bus_free = (gpio_get_level(EXT_I2C_SDA_GPIO) == 1) &&
                    (gpio_get_level(EXT_I2C_SCL_GPIO) == 1);

    esp_err_t err = ext_bus_mount_driver(ctx);
    if (err != ESP_OK) {
        return err;
    }
    if (!bus_free) {
        return ESP_ERR_TIMEOUT;
    }
    return i2c_master_bus_reset(ctx->bus);
}

/* Nivel 2: Reinicio logico de BME280 (0xE0=0xB6) y AHT20 (0xBA) */
static esp_err_t ext_bus_recover_level2_soft_reset(ext_sensor_bus_t *ctx)
{
    ctx->soft_reset_count++;
    const uint8_t bme_rst[2] = {0xE0U, 0xB6U}; /* F03, Sec. 5.4.2, p. 27 */
    const uint8_t aht_rst[1] = {0xBAU};        /* F05, Tabla 9 y Sec. 5.5, pp. 8-9 */

    esp_err_t err_bme = i2c_master_transmit(ctx->dev_bme280, bme_rst, sizeof(bme_rst),
                                            EXT_I2C_XFER_TIMEOUT_MS);
    esp_err_t err_aht = i2c_master_transmit(ctx->dev_aht20, aht_rst, sizeof(aht_rst),
                                            EXT_I2C_XFER_TIMEOUT_MS);
    /* Esperar >= 20 ms (cota de AHT20 Sec. 5.5; cubre los 2 ms de BME280 Tabla 1) */
    vTaskDelay(pdMS_TO_TICKS(25));
    return (err_bme == ESP_OK && err_aht == ESP_OK) ? ESP_OK : ESP_FAIL;
}

/* Nivel 3: Corte limpio de VDD_EXT sin alimentacion fantasma y reencendido secuenciado */
static esp_err_t ext_bus_recover_level3_power_cycle(ext_sensor_bus_t *ctx)
{
    ctx->power_cycle_count++;
    ext_bus_unmount_driver(ctx);

    /* 1. Forzar SDA y SCL a 0 V antes de cortar VDD_EXT para impedir back-powering */
    const gpio_config_t zero_cfg = {
        .pin_bit_mask = (1ULL << EXT_I2C_SDA_GPIO) | (1ULL << EXT_I2C_SCL_GPIO),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_ENABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&zero_cfg));
    gpio_set_level(EXT_I2C_SDA_GPIO, 0);
    gpio_set_level(EXT_I2C_SCL_GPIO, 0);

    /* 2. Apagar interruptor de lado alto; R_bleed=10k descarga 200 nF (tau=2 ms) < 0,1 V */
    gpio_set_level(EXT_VDD_EN_GPIO, 0);
    vTaskDelay(pdMS_TO_TICKS(15));

    /* 3. Energizar VDD_EXT con prioridad sobre SCL/SDA (F05, Sec. 2.5 y 3.1, pp. 5-6) */
    gpio_set_level(EXT_VDD_EN_GPIO, 1);
    vTaskDelay(pdMS_TO_TICKS(10));

    /* 4. Liberar pines a entrada de alta impedancia (pull-ups a VDD_EXT suben a 3,3 V) */
    gpio_set_direction(EXT_I2C_SDA_GPIO, GPIO_MODE_INPUT_OUTPUT_OD);
    gpio_set_direction(EXT_I2C_SCL_GPIO, GPIO_MODE_INPUT_OUTPUT_OD);
    gpio_set_pull_mode(EXT_I2C_SDA_GPIO, GPIO_PULLUP_DISABLE);
    gpio_set_pull_mode(EXT_I2C_SCL_GPIO, GPIO_PULLUP_DISABLE);
    gpio_set_level(EXT_I2C_SDA_GPIO, 1);
    gpio_set_level(EXT_I2C_SCL_GPIO, 1);

    /* 5. Esperar >= 40 ms tras encendido antes de comunicar con AHT20 (F05, Sec. 5.4, p. 8) */
    vTaskDelay(pdMS_TO_TICKS(45));

    if (gpio_get_level(EXT_I2C_SDA_GPIO) == 0 || gpio_get_level(EXT_I2C_SCL_GPIO) == 0) {
        /* Cortocircuito fisico permanente en cable externo: aislar rama para proteger bateria */
        gpio_set_level(EXT_I2C_SDA_GPIO, 0);
        gpio_set_level(EXT_I2C_SCL_GPIO, 0);
        gpio_set_level(EXT_VDD_EN_GPIO, 0);
        ctx->branch_isolated = true;
        ESP_LOGE(TAG, "Fallo duro en cable externo; rama VDD_EXT seccionada");
        return ESP_ERR_INVALID_STATE;
    }

    esp_err_t err = ext_bus_mount_driver(ctx);
    if (err != ESP_OK) {
        return err;
    }
    if (i2c_master_probe(ctx->bus, BME280_I2C_ADDR, EXT_I2C_XFER_TIMEOUT_MS) != ESP_OK ||
        i2c_master_probe(ctx->bus, AHT20_I2C_ADDR, EXT_I2C_XFER_TIMEOUT_MS) != ESP_OK) {
        return ESP_ERR_NOT_FOUND;
    }
    ctx->branch_isolated = false;
    return ESP_OK;
}

esp_err_t ext_bus_recover_escalated(ext_sensor_bus_t *ctx)
{
    if (ext_bus_recover_level1_bus_clear(ctx) == ESP_OK) {
        if (ext_bus_recover_level2_soft_reset(ctx) == ESP_OK) {
            return ESP_OK;
        }
    }
    return ext_bus_recover_level3_power_cycle(ctx);
}
```

### 13.3.3 Herramienta de verificación de diseño eléctrico y ESD en Python

El siguiente script independiente valida en fase de diseño la ventana de *pull-ups*, el nivel bajo con resistencias serie, el margen frente a diafonía, los registros temporales del ESP32-S3 y el enclavamiento ESD bajo $8\ \text{kV}$:

```python
"""Auditoría de integridad eléctrica I2C, diafonía y margen ESD (Cap. 13)."""
import math

def auditar_bus_i2c_y_esd(
    vdd_nom, vdd_tol_pct, cb_pf, cm_pf, rp_ohm, rs_ohm, f_scl_hz,
    l_stub_nh, l_gnd_nh, v_br_tvs=4.0, r_dyn_tvs=0.45, vol_drv=0.20
):
    tr_max_s = 1000e-9 if f_scl_hz <= 100_000 else 300e-9
    t_low_min = 4.7e-6 if f_scl_hz <= 100_000 else 1.3e-6
    t_high_min = 4.0e-6 if f_scl_hz <= 100_000 else 0.6e-6

    cb_f = cb_pf * 1e-12
    cm_f = cm_pf * 1e-12
    vdd_max = vdd_nom * (1.0 + vdd_tol_pct / 100.0)

    rp_min = (vdd_max - 0.40) / 0.003
    rp_max_um = tr_max_s / (0.8473 * cb_f)
    rp_max_bme = tr_max_s / (math.log(4.0) * cb_f)  # 0,20 VDD a 0,80 VDD (BME280)

    tr_um_ns = 0.8473 * rp_ohm * cb_f * 1e9
    tr_bme_ns = math.log(4.0) * rp_ohm * cb_f * 1e9
    v_bus_low = vol_drv + (rs_ohm / (rp_ohm + rs_ohm)) * (vdd_nom - vol_drv)
    v_scl_xtalk_min = vdd_nom * (1.0 - cm_f / (cb_f + cm_f))
    f_max_khz = 1e-3 / (t_low_min + t_high_min + (tr_um_ns * 1e-9) + 50e-9)

    # IEC 61000-4-2 Nivel 4 (8 kV): I_ESD = 30 A, dI/dt = 4e10 A/s (F23, Sec. 2.1, p. 4)
    v_esd = v_br_tvs + 30.0 * r_dyn_tvs + (l_stub_nh + l_gnd_nh) * 1e-9 * 4.0e10
    i_pin_ma = max(0.0, (v_esd - (vdd_nom + 0.30)) / rs_ohm) * 1e3 if rs_ohm > 0 else float("inf")

    return {
        "rp_min_ohm": rp_min,
        "rp_max_um_ohm": rp_max_um,
        "rp_max_bme_ohm": rp_max_bme,
        "tr_um_ns": tr_um_ns,
        "tr_bme_ns": tr_bme_ns,
        "v_bus_low_v": v_bus_low,
        "v_scl_xtalk_min_v": v_scl_xtalk_min,
        "f_max_khz": f_max_khz,
        "v_esd_v": v_esd,
        "i_pin_esd_ma": i_pin_ma,
        "cumple_i2c_estricto": (
            rp_min <= rp_ohm <= rp_max_bme
            and v_bus_low <= 0.20 * vdd_nom
            and v_scl_xtalk_min >= 0.80 * vdd_nom
        ),
        "cumple_latchup_200ma": i_pin_ma < 200.0,
    }
```

### 13.3.4 Erratas y discrepancias detectadas en las fuentes primarias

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

---

## 13.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 13.2 — Matriz de decisiones de diseño en buses de campo, modos de fallo y mitigaciones verificables.**

| Subsistema | Decisión de diseño incorrecta | Modo de fallo físico o lógico resultante | Mitigación de grado industrial |
|---|---|---|---|
| Topología de puertos I2C | Conectar el monitor interno `INA219` y la sonda externa con cable de varios metros al mismo puerto `I2C0` | Un daño mecánico, ingreso de humedad o descarga ESD en el cable externo bloquea `I2C0` e impide medir tensión y corriente de batería para diagnóstico remoto | Segregar `INA219` en `I2C0` interno de PCB y dedicar `I2C1` (con `VDD_EXT` seccionable) o un *buffer* aislador `TCA4307` a los sensores externos (F08, p. 409; F22, p. 6) |
| Polarización de *pull-up* | Confiar en `enable_internal_pullup = true` ($R_{PU} \approx 45\ \text{k}\Omega$) o usar $4{,}7\ \text{k}\Omega$ a $400\ \text{kHz}$ sobre cable externo | Con $45\ \text{k}\Omega$ y $250\ \text{pF}$, $t_r > 9{,}5\ \mu\text{s}$, violando por un orden de magnitud $t_{r(\max)}$ y sensibilizando `SCL` a EMI y diafonía | Instalar *pull-ups* externos calculados con las Ecs. (13.1)–(13.3) ($1{,}8$ a $2{,}7\ \text{k}\Omega$ típicos en campo) y operar cables externos a $\le 100\ \text{kHz}$ (F07, p. 65; F19, p. 2; F21, p. 50) |
| Cableado de sonda externa | Trenzar `SCL` y `SDA` juntos en el mismo par de un cable telefónico o UTP para «cancelar ruido» | Alta capacitancia mutua $C_{\text{mut}}$ induce caídas $> 0{,}8\ \text{V}$ en `SCL` cuando `SDA` conmuta, generando novenos pulsos falsos y bloqueando `SDA` en bajo | Intercalar `VDD`/`GND` entre `SDA` y `SCL` en cable plano o trenzar `SCL` con `GND` y `SDA` con `VDD_EXT` desacoplado en ambos extremos (F05, p. 6; F21, p. 54; F22, p. 4) |
| Trazado del supresor TVS | Conectar el TVS mediante una pista en «T» con vía intermedia ($L_2 > 1\ \text{nH}$) y retorno largo a masa ($L_3 > 2\ \text{nH}$) | Durante un contacto ESD de $8\ \text{kV}$ ($dI/dt \approx 4 \times 10^{10}\ \text{A/s}$), $(L_2+L_3)\,dI/dt$ suma $> 120\ \text{V}$ al nodo, destruyendo el óxido de compuerta o disparando *latch-up* | Trazar la señal pasante directa sobre el pad del TVS sin vías previas ($L_2 = 0$), coser el pad `GND` con $\ge 4$ vías inmediatas al plano `GND` e insertar $R_s \approx 100$–$180\ \Omega$ aguas abajo (F23, pp. 4–8) |
| Seccionamiento de energía | Apagar la rama externa abriendo `GND` (F05, Fig. 15-2) o abriendo `VDD_EXT` con *pull-ups* fijos a `VDD_3V3` | El corte de `GND` inyecta $-3{,}3\ \text{V}$ en pines digitales; los *pull-ups* a `VDD_3V3` sostienen `VDD_EXT` en $\sim 3{,}0\ \text{V}$ por *back-powering*, frustrando el *Power-On Reset* | Conmutar `VDD_EXT` en lado alto, referenciar $R_p$ a `VDD_EXT`, añadir $R_{\text{bleed}} = 10\ \text{k}\Omega$ y forzar `SDA = SCL = 0` antes de abrir la alimentación (F03, p. 32; F05, p. 6) |
| Bloqueo de tarea RTOS | Invocar `i2c_master_transmit(..., -1)` (espera infinita) en la tarea principal de adquisición | Un bloqueo eléctrico del bus congela indefinidamente la tarea hasta disparar el *Task Watchdog* (`TWDT`) y provocar reinicios continuos o *rollback* OTA | Fijar siempre `xfer_timeout_ms` finito ($30$–$100\ \text{ms}$), ajustar `scl_wait_us` acorde al *stretching* máximo y ejecutar la recuperación escalonada de la sección 13.3.2 (F19, p. 9; F20) |

---

## 13.5 Caso de estudio cuantitativo: rediseño eléctrico, ESD y recuperación escalonada en sonda agroambiental con cable de 3,5 m

### Planteamiento del problema

En una estación de monitoreo de invernadero basada en `ESP32-S3` ($V_{DD} = 3{,}30\ \text{V}$ nominales), el prototipo inicial conecta sobre un único bus I2C a $f_{\text{SCL}} = 400\ \text{kHz}$ (*Fast-mode*, $t_{r(\max)} = 300\ \text{ns}$) tanto el monitor `INA219` interno como una cápsula ventilada situada a $3{,}5\ \text{m}$ que aloja un `BME280` (`0x76`) y un `AHT20` (`0x38`). La revisión de campo revela los siguientes parámetros del diseño original:

1. **Cable y capacitancias:** el cable de $3{,}5\ \text{m}$ lleva `SCL` y `SDA` trenzados en el mismo par ($c_{\text{línea}} = 95\ \text{pF/m}$ a masa y capacitancia mutua entre hilos $c_m = 42\ \text{pF/m}$). Sumando $45\ \text{pF}$ de pines, trazas locales y diodos TVS, cada línea presenta $C_{b,\text{init}} = 45 + 3{,}5 \times 95 = 377{,}5\ \text{pF}$ (aparentemente legal frente al tope de $400\ \text{pF}$) y $C_{\text{mut},\text{init}} = 3{,}5 \times 42 = 147{,}0\ \text{pF}$.
2. **Resistencias instaladas:** se colocaron *pull-ups* $R_{p,\text{init}} = 4{,}7\ \text{k}\Omega$ a `VDD_3V3` (siguiendo la nota de placa corta de F03, Fig. 17) y resistencias serie $R_{s,\text{init}} = 680\ \Omega$ en el extremo remoto como «protección anti-ESD» (asúmase $V_{OL,\text{drv}} = 0{,}15\ \text{V}$ típicos y $0{,}20\ \text{V}$ conservadores).
3. **Trazado del TVS en la entrada de placa:** supresor TVS con $V_{\text{br\_TVS}} = 4{,}0\ \text{V}$ y $R_{\text{DYN(TVS)}} = 0{,}45\ \Omega$, conectado mediante una derivación con vía previa ($L_2 = 1{,}8\ \text{nH}$) y pista delgada a masa ($L_3 = 2{,}7\ \text{nH}$), sin resistencia serie entre el TVS y el pin del ESP32-S3.

En operación real ocurren pérdidas continuas de `ACK`, bloqueos permanentes de `SDA = 0` durante el encendido de ventiladores y daño irreversible del puerto GPIO tras tormentas eléctricas secas. Se solicita auditar cuantitativamente cada defecto y verificar el rediseño completo.

### Resolución paso a paso

#### Paso 1 — Imposibilidad física de *Fast-mode* ($400\ \text{kHz}$) y fallo del flanco de subida

Con $R_{p,\text{init}} = 4{,}7\ \text{k}\Omega$ y $C_{b,\text{init}} = 377{,}5\ \text{pF}$, el tiempo de subida real según `UM10204` ($30\ \%$–$70\ \%$) y según la ventana estricta del `BME280` ($20\ \%$–$80\ \%$) vale:

$$
t_{r,\text{UM}} = 0{,}8473 \times 4700\ \Omega \times 377{,}5 \times 10^{-12}\ \text{F} = \mathbf{1503{,}3\ \text{ns}}, \qquad t_{r,\text{BME}} = 1{,}3863 \times 4700\ \Omega \times 377{,}5 \times 10^{-12}\ \text{F} = \mathbf{2459{,}6\ \text{ns}}
$$

Ambos valores quintuplican u octuplican el máximo permitido de $300\ \text{ns}$ a $400\ \text{kHz}$ (de hecho, $1503{,}3\ \text{ns}$ supera todo el semiperiodo alto nominal de $1{,}25\ \mu\text{s}$). Más aún, evaluando las Ecs. (13.1) y (13.3) a $400\ \text{kHz}$:

$$
R_{p(\min)} = \frac{3{,}30 - 0{,}40}{0{,}003} = \mathbf{966{,}7\ \Omega}, \qquad R_{p(\max),\text{norm}}(400\ \text{kHz}) = \frac{300 \times 10^{-9}}{0{,}8473 \times 377{,}5 \times 10^{-12}} = \mathbf{937{,}9\ \Omega}
$$

Dado que $R_{p(\max)} < R_{p(\min)}$, **no existe ningún valor de resistencia pasiva simple que cumpla *Fast-mode* con $377{,}5\ \text{pF}$**.

#### Paso 2 — Degradación del nivel lógico bajo por $R_s = 680\ \Omega$ y disparo de pulsos falsos por diafonía

Si un técnico intentase «arreglar» el tiempo de subida reduciendo $R_p$ a $2{,}2\ \text{k}\Omega$ pero conservando $R_{s,\text{init}} = 680\ \Omega$, la Ec. (13.5) con $V_{OL,\text{drv}} = 0{,}15\ \text{V}$ arroja:

$$
V_{\text{BUS,LOW}} = 0{,}15 + \frac{680}{2200 + 680}(3{,}30 - 0{,}15) = \mathbf{0{,}894\ \text{V}}
$$

Este valor supera tanto el umbral máximo $V_{IL,\max} = 0{,}660\ \text{V}$ del `BME280` como los $0{,}825\ \text{V}$ del `ESP32-S3`, provocando fallos sistemáticos de reconocimiento `ACK`.

Simultáneamente, al estar `SCL` y `SDA` trenzados entre sí ($C_{\text{mut}} = 147{,}0\ \text{pF}$), cada flanco descendente de `SDA` mientras `SCL` reposa en $3{,}30\ \text{V}$ acopla por la Ec. (13.7):

$$
\Delta V_{\text{xtalk,init}} = 3{,}30 \times \frac{147{,}0}{377{,}5 + 147{,}0} = \mathbf{0{,}925\ \text{V}} \implies V_{\text{SCL,min}} = 3{,}30 - 0{,}925 = \mathbf{2{,}375\ \text{V}}
$$

La línea de reloj cae por debajo de $V_{IH,\min}(\text{BME280}) = 2{,}640\ \text{V}$ y de $V_{IH,\min}(\text{ESP32-S3}) = 2{,}475\ \text{V}$, introduciendo transiciones falsas de reloj y bloqueando el bus en `SDA = 0`.

#### Paso 3 — Auditoría del fallo destructivo por descarga ESD de $8\ \text{kV}$

Aplicando la Ec. (13.11) al trazado original ($L_2 + L_3 = 1{,}8 + 2{,}7 = 4{,}5\ \text{nH}$) con $I_{\text{ESD}} = 30\ \text{A}$ y $dI_{\text{ESD}}/dt = 4 \times 10^{10}\ \text{A/s}$ [F23, Sección 2.1, p. 4]:

$$
V_{\text{ESD,init}} = 4{,}0 + 30 \times 0{,}45 + \left(4{,}5 \times 10^{-9}\right)\left(4 \times 10^{10}\right) = 4{,}0 + 13{,}5 + 180{,}0 = \mathbf{197{,}50\ \text{V}}
$$

El término inductivo domina con el $91{,}1\ \%$ de la sobretensión e impone casi $200\ \text{V}$ directamente al pin sin resistencia limitadora del ESP32-S3, explicando la destrucción en campo.

#### Paso 4 — Verificación cuantitativa del rediseño industrial

Se aplican cinco correcciones coordinadas:
1. **Aislamiento de buses:** el `INA219` queda en `I2C0` interno; la sonda de $3{,}5\ \text{m}$ pasa a `I2C1` con riel seccionable `VDD_EXT` ($R_{\text{bleed}} = 10\ \text{k}\Omega$) y modo *Standard* a $f_{\text{SCL}} = 100\ \text{kHz}$ ($t_{r(\max)} = 1000\ \text{ns}$).
2. **Reasignación de pares trenzados (F21, Sección 7.5; F05, Sección 2.7):** Par 1 = `SCL` + `GND`, Par 2 = `SDA` + `VDD_EXT` (con $100\ \text{nF}$ a `GND` en ambos extremos). Con ello la capacitancia de línea baja a $68\ \text{pF/m}$ ($C_{b,\text{nuevo}} = 35 + 3{,}5 \times 68 = \mathbf{273{,}0\ \text{pF}}$) y la capacitancia mutua entre pares apantallados cae a $4\ \text{pF/m}$ ($C_{\text{mut},\text{nuevo}} = \mathbf{14{,}0\ \text{pF}}$).
3. **Selección de $R_p = 2{,}2\ \text{k}\Omega$ y $R_s = 150\ \Omega$:**
   - Cota superior estricta a $100\ \text{kHz}$ (Ec. 13.2): $R_{p(\max),\text{estricto}} = 1000\ \text{ns} / (1{,}3863 \times 273{,}0\ \text{pF}) = \mathbf{2642{,}3\ \Omega}$ ($4323{,}1\ \Omega$ según `UM10204`). Como $966{,}7\ \Omega \le 2200\ \Omega \le 2642{,}3\ \Omega$, la ventana se cumple holgadamente: $t_{r,\text{UM}} = \mathbf{508{,}9\ \text{ns}}$ y $t_{r,\text{BME}} = \mathbf{832{,}6\ \text{ns}} < 1000\ \text{ns}$, con $f_{\max} = \mathbf{108{,}0\ \text{kHz}} > 100\ \text{kHz}$ (Ec. 13.4).
   - Nivel lógico bajo en el peor caso ($V_{OL,\text{drv}} = 0{,}20\ \text{V}$, Ec. 13.5): $V_{\text{BUS,LOW}} = 0{,}20 + (150/2350)\times 3{,}10 = \mathbf{0{,}398\ \text{V}} \le 0{,}660\ \text{V}$, preservando $262\ \text{mV}$ de margen neto bajo el umbral del `BME280`.
   - Diafonía corregida (Ec. 13.7): $\Delta V_{\text{xtalk,nuevo}} = 3{,}30 \times 14{,}0 / 287{,}0 = \mathbf{0{,}161\ \text{V}} \implies V_{\text{SCL,min}} = \mathbf{3{,}139\ \text{V}} \ge 2{,}640\ \text{V}$ ($499\ \text{mV}$ de margen limpio sobre $V_{IH,\min}$ del `BME280`).
4. **Trazado ESD pasante ($L_2 = 0\ \text{nH}$) con $4$ vías a `GND` ($L_3 = 0{,}35\ \text{nH}$) y $R_s = 150\ \Omega$ hacia el SoC:**
   $$
   V_{\text{ESD,nuevo}} = 4{,}0 + 13{,}5 + \left(0{,}35 \times 10^{-9}\right)\left(4 \times 10^{10}\right) = \mathbf{31{,}50\ \text{V}}
   $$
   La sobretensión cae más de seis veces (de $197{,}50\ \text{V}$ a $31{,}50\ \text{V}$). Incluso en el pico subnanosegundo, la corriente derivada hacia el pin del ESP32-S3 a través de $R_s = 150\ \Omega$ (Ec. 13.12) queda limitada a $(31{,}50 - 3{,}60) / 150 = \mathbf{186{,}0\ \text{mA}} < 200\ \text{mA}$ (por debajo del umbral de *latch-up* JESD78; F07, Tabla 5-13), y cae a $(17{,}50 - 3{,}60)/150 = \mathbf{92{,}7\ \text{mA}}$ en la meseta resistiva posterior a $0{,}8\ \text{ns}$.
5. **Tiempos deterministas de recuperación:** ante un bloqueo inducido, el Nivel 1 libera el bus en $\mathbf{98{,}7\ \mu\text{s}}$ ($9 \times 10\ \mu\text{s} + t_{\text{SU;STO}} + t_{\text{BUF}}$); el Nivel 2 reinicia registros en $\mathbf{20\ \text{ms}}$; y el Nivel 3 descarga los $200\ \text{nF}$ de la rama hasta $0{,}10\ \text{V}$ en $-2{,}0\ \text{ms}\times \ln(0{,}10/3{,}30) = \mathbf{6{,}99\ \text{ms}}$ y completa el ciclo completo POR en $< \mathbf{70\ \text{ms}}$ sin reiniciar el ESP32-S3.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 13.5: verificación numérica del diseño original frente al rediseño."""
import math

VDD = 3.30
K_UM = 0.8473
K_BME = math.log(4.0)

# 1. Diseño inicial defectuoso (400 kHz, 3.5 m mal trenzado, Rp=4.7k, Rs=680, L2+L3=4.5 nH)
cb_0, cm_0, rp_0, rs_0 = 377.5e-12, 147.0e-12, 4700.0, 680.0
tr0_um = K_UM * rp_0 * cb_0 * 1e9
tr0_bme = K_BME * rp_0 * cb_0 * 1e9
rp_min = (VDD - 0.40) / 0.003
rp_max_fm = 300e-9 / (K_UM * cb_0)
v_low_2k2_680 = 0.15 + (rs_0 / (2200.0 + rs_0)) * (VDD - 0.15)
v_scl_0 = VDD * (1.0 - cm_0 / (cb_0 + cm_0))
v_esd_0 = 4.0 + 30.0 * 0.45 + 4.5e-9 * 4.0e10

print(f"[INICIAL] tr_UM={tr0_um:.1f} ns | tr_BME={tr0_bme:.1f} ns | Rp_min={rp_min:.1f} Ohm > Rp_max_Fm={rp_max_fm:.1f} Ohm")
print(f"[INICIAL] V_LOW(2.2k,680)={v_low_2k2_680:.3f} V | V_SCL_xtalk={v_scl_0:.3f} V | V_ESD={v_esd_0:.2f} V")

# 2. Rediseño industrial (I2C1 aislado a 100 kHz, pares con guarda, Rp=2.2k, Rs=150, L2=0, L3=0.35 nH)
cb_1, cm_1, rp_1, rs_1 = 273.0e-12, 14.0e-12, 2200.0, 150.0
rp_max_sm_bme = 1000e-9 / (K_BME * cb_1)
tr1_um = K_UM * rp_1 * cb_1 * 1e9
tr1_bme = K_BME * rp_1 * cb_1 * 1e9
v_low_1 = 0.20 + (rs_1 / (rp_1 + rs_1)) * (VDD - 0.20)
v_scl_1 = VDD * (1.0 - cm_1 / (cb_1 + cm_1))
f_max_1 = 1e-3 / (4.7e-6 + 4.0e-6 + tr1_um * 1e-9 + 50e-9)
v_esd_1 = 4.0 + 30.0 * 0.45 + 0.35e-9 * 4.0e10
i_pin_peak = (v_esd_1 - 3.60) / rs_1 * 1e3
t_dis_ms = -(10000.0 * 200e-9) * math.log(0.10 / VDD) * 1e3

print(f"[REDISEÑO] Rp_min={rp_min:.1f} <= Rp={rp_1:.0f} <= Rp_max_BME={rp_max_sm_bme:.1f} Ohm")
print(f"[REDISEÑO] tr_UM={tr1_um:.1f} ns | tr_BME={tr1_bme:.1f} ns | f_max={f_max_1:.2f} kHz")
print(f"[REDISEÑO] V_LOW={v_low_1:.3f} V | V_SCL_xtalk={v_scl_1:.3f} V | V_ESD={v_esd_1:.2f} V | I_pin={i_pin_peak:.1f} mA")
print(f"[REDISEÑO] Descarga VDD_EXT a 0,10 V en {t_dis_ms:.2f} ms")
```

---

## 13.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico de campo

**A1.** Un integrador utiliza un cable plano (*ribbon*) de 4 hilos de $80\ \text{cm}$ con el orden de pines `1: VDD`, `2: GND`, `3: SCL`, `4: SDA` para conectar un `AHT20` externo. En laboratorio sobre mesa de madera funciona, pero al sujetar el cable junto al chasis metálico aparecen lecturas corruptas que el CRC-8 rechaza y bloqueos ocasionales del bus. Explique la causa física y reordene los cuatro conductores conforme a las normas aplicables.

*Criterio de verificación:* Al ubicar `SCL` (hilo 3) inmediatamente adyacente a `SDA` (hilo 4) durante $80\ \text{cm}$ ($> 10\ \text{cm}$), la capacitancia mutua entre ambos conductores acopla los flancos rápidos de bajada sobre la línea vecina cuando esta se halla en estado alto de alta impedancia (Ec. 13.7; F22, Sección 3, p. 4). Conforme a `UM10204` Sección 7.5 (p. 54) y `AHT20` Sección 2.7 (p. 6), los rieles de baja impedancia AC deben separar físicamente reloj y datos mediante el patrón **`1: SDA – 2: VDD – 3: GND – 4: SCL`** (con desacoplo de $100\ \text{nF}$ entre `VDD` y `GND` en ambos extremos).

**A2.** En un nodo cuyo único puerto I2C agrupa un `INA219`, un `BME280` y un `AHT20`, un pulso de interferencia electromagnética desincroniza un esclavo y deja `SDA` permanentemente en $0\ \text{V}$. Pasados $40\ \text{ms}$ sin intervención del firmware, ¿cómo puede descartar el ingeniero que el causante del bloqueo sea el `INA219` sin desconectar componentes?

*Criterio de verificación:* Según la hoja técnica del `INA219` (F02, Tabla de Características Eléctricas, Nota 6, p. 4), su interfaz incorpora un temporizador SMBus interno que reinicia automáticamente su máquina de estados siempre que `SCL` o `SDA` permanezcan en nivel bajo por más de $28$ a $35\ \text{ms}$. Por el contrario, tanto el `BME280` (F03, Sección 6.2) como el `AHT20` (F05, Sección 3.2, p. 6) emplean lógica CMOS completamente estática sin frecuencia mínima ni *timeout*, por lo que después de $40\ \text{ms}$ solo uno de los dos sensores ambientales puede seguir reteniendo `SDA` en bajo (salvo daño físico destructivo).

**A3.** Un desarrollador observa que, tras una actualización OTA que reinicia el ESP32-S3 con `esp_restart()`, aproximadamente el $2\ \%$ de los nodos falla la autoprueba de salud posarranque en `ESP_OTA_IMG_PENDING_VERIFY` y revierte innecesariamente al firmware anterior porque `i2c_master_probe()` devuelve `ESP_ERR_TIMEOUT`. Explique por qué ocurre y qué secuencia exacta debe anteceder a la autoprueba.

*Criterio de verificación:* `esp_restart()` ejecuta un reinicio digital de los núcleos y periféricos del ESP32-S3 sin cortar el riel de $3{,}3\ \text{V}$ de la placa. Si el reinicio sorprendió al firmware anterior en medio de una lectura en ráfaga de un sensor mientras este transmitía un bit `0`, el esclavo conserva `SDA = 0` durante el arranque de la nueva imagen. Al ejecutar `i2c_master_probe()` sin limpieza previa, el maestro encuentra el bus bloqueado y aborta la validación OTA (Secciones 4.2.4 y 4.3.2). La rutina de inicialización posarranque debe ejecutar siempre la secuencia de *Bus Clear* ($9$ pulsos en `SCL` + `STOP` + `i2c_master_bus_reset()`) antes de evaluar la salud de los periféricos.

**A4.** En una revisión de PCB de 4 capas, el diseñador colocó un diodo TVS de excelente especificación a $15\ \text{mm}$ del conector externo, enrutando primero la pista desde el conector hasta una vía hacia la capa inferior rumbo al ESP32-S3, y sacando desde esa vía una ramificación lateral hacia el TVS. Argumente mediante el modelo de `SLVA680A` los tres errores cometidos.

*Criterio de verificación:* Primero, alejar el TVS $15\ \text{mm}$ convierte todo ese tramo en un radiador EMI de alta $dI/dt$ hacia pistas internas vecinas (F23, Sección 2.2, p. 5). Segundo, ramificar hacia el TVS después de la vía corresponde al «Caso 2: Peor» de la Figura 2-5 de F23 (p. 6), introduciendo la inductancia del *stub* y de la vía en $L_2$, lo que suma $L_2\,(dI_{\text{ESD}}/dt)$ ($40\ \text{V}$ por cada $\text{nH}$) directamente al pin del SoC y desvía parte de $I_{\text{ESD}}$ hacia el chip. Tercero, al hacer $L_1$ comparable o mayor que $L_4$, se pierde el direccionamiento inductivo de corriente hacia el supresor (F23, Sección 2.1, p. 4).

**A5.** ¿Por qué el pin `CSB` de un `BME280` operado en modo I2C sobre una rama con alimentación conmutada `VDD_EXT` debe conectarse directamente al propio riel `VDD_EXT` (`VDDIO` del sensor) y nunca a un GPIO del ESP32-S3 que tarde unos milisegundos en ponerse en alto tras energizar el sensor?

*Criterio de verificación:* Según la sección 6.1 de **F03** (p. 32), el `BME280` bloquea irreversiblemente su interfaz I2C (quedando fijado en modo SPI hasta el siguiente *Power-On Reset*) si el pin `CSB` pasa por nivel bajo una sola vez tras establecerse `VDD` y `VDDIO`, incluso sin pulsos de reloj. Si un GPIO permanece en bajo o en cero mientras `VDD_EXT` sube, el sensor queda mudo al bus I2C; conectando `CSB` directamente a `VDDIO` (`VDD_EXT`, F03, Fig. 17, p. 39), el nivel alto está garantizado desde el instante cero del encendido.

### B. Problemas cuantitativos de cálculo

**B1.** Un bus I2C en *Fast-mode* ($400\ \text{kHz}$, $t_{r(\max)} = 300\ \text{ns}$) opera alimentado por un LDO de $3{,}30\ \text{V}$ con tolerancia máxima de $\pm 3\ \%$ ($V_{DD,\max} = 3{,}399\ \text{V}$). Usando las ecuaciones normativas (13.1) y (13.3) de `UM10204`: (a) calcule $R_{p(\min)}$; (b) calcule $R_{p(\max),\text{norm}}$ para una placa compacta con $C_b = 80\ \text{pF}$ y para un mazo con $C_b = 360\ \text{pF}$; y (c) determine la capacitancia crítica exacta $C_{b,\text{crit}}$ por encima de la cual el diseño con resistencia simple carece de solución.

*Criterio de verificación:*
- (a) $R_{p(\min)} = (3{,}399 - 0{,}40) / 0{,}003 = \mathbf{999{,}7\ \Omega}$ ($\approx 1{,}0\ \text{k}\Omega$).
- (b) Para $80\ \text{pF}$: $R_{p(\max),\text{norm}} = 300\ \text{ns} / (0{,}8473 \times 80\ \text{pF}) = \mathbf{4425{,}8\ \Omega}$ (ventana amplia de $1{,}0\ \text{k}\Omega$ a $4{,}4\ \text{k}\Omega$). Para $360\ \text{pF}$: $R_{p(\max),\text{norm}} = 300\ \text{ns} / (0{,}8473 \times 360\ \text{pF}) = \mathbf{983{,}5\ \Omega} < 999{,}7\ \Omega$ (**sin solución válida**).
- (c) Igualando $R_{p(\max),\text{norm}} = 999{,}7\ \Omega$, resulta $C_{b,\text{crit}} = 300\ \text{ns} / (0{,}8473 \times 999{,}7\ \Omega) = \mathbf{354{,}2\ \text{pF}}$.

**B2.** En un bus I2C a $100\ \text{kHz}$ polarizado a $V_{DD} = 3{,}30\ \text{V}$ mediante $R_p = 3{,}3\ \text{k}\Omega$, se desea intercalar resistencias serie $R_s$ para amortiguamiento y limitación de corriente ESD. Si el transistor de salida del esclavo presenta $V_{OL,\text{drv}} = 0{,}18\ \text{V}$ y se exige que la tensión baja en el tronco no supere $V_{\text{LOW,adm}} = 0{,}500\ \text{V}$ (dejando $160\ \text{mV}$ de margen bajo el límite $0{,}660\ \text{V}$ del `BME280`), calcule $R_{s(\max)}$ y seleccione el valor comercial normalizado E24 inmediato inferior.

*Criterio de verificación:* Aplicando la Ec. (13.6), $R_{s(\max)} = 3300 \times (0{,}500 - 0{,}180) / (3{,}300 - 0{,}500) = 3300 \times 0{,}320 / 2{,}800 = \mathbf{377{,}1\ \Omega}$. El valor comercial E24 inmediato inferior con margen de tolerancia es **$330\ \Omega$** (o $360\ \Omega$ al $1\ \%$).

**B3.** El controlador `I2C1` del ESP32-S3 se alimenta directamente de `XTAL_CLK` ($f_{\text{I2C\_SCLK}} = 40\ \text{MHz}$, periodo de $25\ \text{ns}$). (a) Si se fijan `I2C_SCL_WAIT_HIGH_PERIOD = 20` y `I2C_SCL_LOW_PERIOD = 207`, calcule el entero `I2C_SCL_HIGH_PERIOD` necesario para obtener $f_{\text{SCL}} = 100\ \text{kHz}$ exactos según la Ec. (13.8), y verifique que $t_{\text{LOW}} \ge 4{,}7\ \mu\text{s}$ y $t_{\text{HIGH}} \ge 4{,}0\ \mu\text{s}$. (b) Determine el menor entero `I2C_TIME_OUT_VALUE[4:0]` en `I2C_TO_REG` (`0x000C`) que soporte un *clock stretching* legítimo de $15\ \text{ms}$ sin disparo en falso, verificando que siga siendo menor que el *timeout* SMBus típico de $28\ \text{ms}$ del `INA219`.

*Criterio de verificación:*
- (a) Para $f_{\text{SCL}} = 100\ \text{kHz}$, el denominador de la Ec. (13.8) debe sumar $40\ \text{MHz} / 100\ \text{kHz} = 400$ ciclos. Despejando: `I2C_SCL_HIGH_PERIOD` $= 400 - 207 - 20 - 3 = \mathbf{170}$. Entonces $t_{\text{LOW}} = (207 + 1) \times 25\ \text{ns} = \mathbf{5{,}200\ \mu\text{s}} \ge 4{,}7\ \mu\text{s}$, $t_{\text{HIGH}} = (170 + 1) \times 25\ \text{ns} = \mathbf{4{,}275\ \mu\text{s}} \ge 4{,}0\ \mu\text{s}$ y $t_{r,\text{wait}} = (20 + 1) \times 25\ \text{ns} = \mathbf{525\ \text{ns}}$.
- (b) Se requiere $2^N / (40 \times 10^6) \ge 0{,}015\ \text{s} \implies 2^N \ge 600\,000 \implies N \ge \lceil \log_2(600\,000) \rceil = \mathbf{20}$. Con `I2C_TIME_OUT_VALUE = 20`, $T_{\text{TO}} = 2^{20} / 40\ \text{MHz} = \mathbf{26{,}2144\ \text{ms}}$, que cubre los $15\ \text{ms}$ solicitados y sigue quedando por debajo de los $28\ \text{ms}$ del `INA219`.

**B4.** Se instala un diodo TVS con $V_{\text{br\_TVS}} = 3{,}8\ \text{V}$ y $R_{\text{DYN(TVS)}} = 0{,}35\ \Omega$ frente a una descarga de contacto IEC 61000-4-2 de $8\ \text{kV}$ ($I_{\text{ESD}} = 30\ \text{A}$, $dI_{\text{ESD}}/dt = 4 \times 10^{10}\ \text{A/s}$). Calcule mediante la Ec. (13.11) la tensión pico $V_{\text{ESD}}$ impuesta en el nodo protegido para: (a) un trazado con *stub* de $L_2 = 1{,}5\ \text{nH}$ y vía simple de retorno $L_3 = 1{,}7\ \text{nH}$; y (b) un trazado pasante directo ($L_2 = 0\ \text{nH}$) con cosido cuádruple al plano de masa ($L_3 = 0{,}30\ \text{nH}$).

*Criterio de verificación:* La componente resistiva del TVS aporta $3{,}8 + 30 \times 0{,}35 = 14{,}30\ \text{V}$.
- (a) Con $L_2 + L_3 = 3{,}2\ \text{nH}$: $V_{\text{ESD,A}} = 14{,}30 + (3{,}2 \times 10^{-9})(4 \times 10^{10}) = 14{,}30 + 128{,}00 = \mathbf{142{,}30\ \text{V}}$.
- (b) Con $L_2 = 0$ y $L_3 = 0{,}30\ \text{nH}$: $V_{\text{ESD,B}} = 14{,}30 + (0{,}30 \times 10^{-9})(4 \times 10^{10}) = 14{,}30 + 12{,}00 = \mathbf{26{,}30\ \text{V}}$, logrando una reducción de **$116{,}00\ \text{V}$** exclusivamente mediante geometría de PCB.

**B5.** En una rama externa alimentada por `VDD_EXT` se intenta reiniciar un `BME280` y un `AHT20` abriendo el interruptor de lado alto de `VDD_EXT`, pero por un error de esquemático las dos resistencias de *pull-up* $R_p = 2{,}2\ \text{k}\Omega$ de `SDA` y `SCL` quedaron conectadas al riel fijo de $3{,}30\ \text{V}$. Calcule mediante la Ec. (13.13) la tensión fantasma en `VDD_EXT` (tomando $V_{F,\text{int}} = 0{,}30\ \text{V}$) para corrientes absorbidas por la rama de $1{,}0\ \mu\text{A}$ (reposo), $50\ \mu\text{A}$ y $350\ \mu\text{A}$, y dictamine si el `BME280` ejecutará su *Power-On Reset*.

*Criterio de verificación:* El paralelo de ambos *pull-ups* equivale a $R_p / 2 = 1100\ \Omega$.
- Para $1{,}0\ \mu\text{A}$: $V_{\text{fantasma}} = 3{,}30 - 0{,}30 - 1100 \times 10^{-6} = \mathbf{2{,}999\ \text{V}}$.
- Para $50\ \mu\text{A}$: $V_{\text{fantasma}} = 3{,}00 - 0{,}055 = \mathbf{2{,}945\ \text{V}}$.
- Para $350\ \mu\text{A}$: $V_{\text{fantasma}} = 3{,}00 - 0{,}385 = \mathbf{2{,}615\ \text{V}}$.
En los tres regímenes el riel apagado permanece muy por encima de los umbrales de rearme de POR del `BME280` ($V_{DD} < 1{,}58\ \text{V}$ y $V_{DDIO} < 0{,}65\ \text{V}$; F03, Tabla 1, p. 8) e incluso dentro de su rango funcional de $1{,}71$ a $3{,}6\ \text{V}$, por lo que **el reinicio físico fracasa por completo**.

---

## 13.7 Resumen de estado

1. En buses I2C de $3{,}3\ \text{V}$ que integran `ESP32-S3`, `INA219`, `BME280` y `AHT20`, los umbrales lógicos más restrictivos los impone el `BME280` ($V_{IL,\max} = 0{,}20\,V_{DDIO}$, $V_{IH,\min} = 0{,}80\,V_{DDIO}$), obligando a dimensionar $R_p$ y $R_s$ con márgenes más severos que el criterio $30\ \%$–$70\ \%$ de `UM10204` y a operar cables externos en *Standard-mode* ($\le 100\ \text{kHz}$) con conductores de guarda `VDD`/`GND` contra diafonía.
2. Mientras el `INA219` reinicia autónomamente su interfaz tras $28$–$35\ \text{ms}$ de línea baja (SMBus), el `BME280` y el `AHT20` emplean máquinas de estados estáticas capaces de retener `SDA = 0` indefinidamente ante pulsos falsos de `SCL` o reinicios asíncronos del microcontrolador.
3. El controlador I2C del ESP32-S3 (`0x6001_3000` / `0x6002_7000`) aporta filtrado digital programable (`I2C_FILTER_CFG_REG`), triple *timeout* exponencial (`I2C_TO_REG`, `0x0078`, `0x007C`) y generación de pulsos `SCL` en reposo (`I2C_SCL_SP_CONF_REG` / `i2c_master_bus_reset()`), permitiendo articular una recuperación en tres niveles ($9$ pulsos + `STOP`, reinicio software y ciclado de potencia).
4. Frente a descargas IEC 61000-4-2 de $8\ \text{kV}$ ($dI_{\text{ESD}}/dt \approx 4 \times 10^{10}\ \text{A/s}$), el trazado pasante sin *stubs* ($L_2 = 0$), el retorno inmediato al plano `GND` ($L_3 \le 0{,}35\ \text{nH}$) y una resistencia serie moderada aguas abajo ($R_s \approx 100$–$180\ \Omega$) abaten $V_{\text{ESD}}$ en más de $100\ \text{V}$, mientras que la segregación de `I2C1` con corte en lado alto sin *back-powering* aísla averías físicas del cableado externo.
5. Los contadores de eventos generados por este subsistema (`bus_clear_count`, `soft_reset_count`, `power_cycle_count` y bandera `branch_isolated`), combinados con las causas de reinicio del SoC, las métricas energéticas del `INA219` y el estado de las particiones OTA, constituyen las entradas directas de la arquitectura de telemetría de diagnóstico remoto y observabilidad de flota que se desarrolla en el Capítulo 14.
