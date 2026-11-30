# Capítulo 9 — Perfiles dinámicos de consumo, modos de sueño profundo y presupuesto energético de nodos autónomos

**Módulo 3 — Gestión energética, regulación de voltaje y metrología de potencia**

**Prerrequisitos:** las Secciones 1.2.1 y 1.2.4, las Secciones 7.2.3 y 7.2.6 y las Secciones 8.2.2 y 8.2.6.

**Fuentes primarias de este capítulo:**

- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2, marzo 2026). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), sección 4.1.3.5 y Tabla 4-1 (pp. 42–44), Tablas 5-7 a 5-10 (pp. 66–68).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), sección 10.4 (pp. 576–580).
- Texas Instruments (2011). *INA219* (SBOS448F). Archivo: `fuentes/INA219_Datasheet.pdf` (**F02**), pp. 3–4, 15 y 27.
- Bosch Sensortec (2024). *BME280 Combined humidity and pressure sensor* (BST-BME280-DS001-24). Archivo: `fuentes/BME280_Datasheet.pdf` (**F03**), Tablas 1 y 2 (pp. 8–9) y Apéndice B (pp. 51–52).
- Aosong Electronics. *AHT20 Product Manual*. Archivo: `fuentes/AHT20_Datasheet.pdf` (**F05**), Tabla 2 y Figuras 6 y 7 (pp. 2–3) y sección 5.4 (p. 8).
- Microchip Technology Inc. (2020). *MCP1700* (DS20001826F). Archivo: `fuentes/MCP1700_Datasheet.pdf` (**F06**), pp. 3 y 6.
- Espressif Systems (2026). *Bootloader — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_Bootloader.html` (**F12**), sección *Fast Boot from Deep-Sleep*.

---

## 9.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Modelar** el perfil de corriente de un nodo como una secuencia de estados con valores trazables a las tablas oficiales, separando datos de fabricante, supuestos de diseño y medidas. Se verifica en la sección 9.2.1 y la pregunta A1.
2. **Calcular** la carga por ciclo, la corriente media, el ciclo de trabajo y la contribución de sensores, regulador y monitor. Se verifica con los problemas B1 y B2.
3. **Determinar** el intervalo de equilibrio entre sueño ligero y sueño profundo, y evaluar el efecto del arranque rápido. Se verifica con el problema B3 y la pregunta A2.
4. **Configurar** la adquisición con `INA219` (de 84 $\mu$s a 68,10 ms) evitando errores de submuestreo y *aliasing*, y cuantificar la cobertura temporal. Se verifica con el problema B4, la pregunta A3 y la sección 9.3.3.
5. **Estimar** la autonomía de batería con sus sensibilidades e incertidumbre y despejar el periodo mínimo que cumple una vida objetivo. Se verifica con el caso de estudio 9.5 y el problema B5.

### Alcance técnico

- **Incluye:** modos de potencia del ESP32-S3, consumo de `BME280`, `AHT20`, `MCP1700` e `INA219`, modelo de carga y energía, muestreo de cargas pulsadas, acumulador en C, simulación en Python y modelo de autonomía.
- **No incluye:** la caracterización electroquímica de celdas (no hay hoja técnica de ninguna en las fuentes; todos sus parámetros son supuestos), la cosecha de energía ni el protocolo de telemetría de flota (Sección 14.2).

---

## 9.2 Fundamento físico, matemático y normativo

### 9.2.1 Modos de potencia y tablas oficiales de consumo

El ESP32-S3 define cuatro modos predefinidos según los dominios energizados (**F07**, Tabla 4-1, p. 44; **F08**, Tabla 10.4-2, p. 579):

- **Activo:** todos los dominios encendidos, incluidos los circuitos de radiofrecuencia.
- ***Modem-sleep*:** CPU encendida, radio apagada salvo activaciones periódicas necesarias para mantener conexiones.
- ***Light-sleep*:** CPU detenida, con periféricos digitales y circuitos opcionalmente apagados; relojes principales y PLL apagados; las conexiones pueden mantenerse.
- ***Deep-sleep*:** solo el dominio RTC; los periféricos RTC son configurables.

Entre las fuentes de despertar admitidas en ambos modos de sueño figuran `EXT0`, `EXT1`, GPIO (en sueño profundo solo GPIO del dominio RTC) y el temporizador RTC; Wi-Fi, Bluetooth y UART solo despiertan desde sueño ligero (**F08**, Tabla 10.4-3, p. 580). El despertar desde sueño profundo es un *Core Reset* con código `0x05` (Sección 1.2.4): la aplicación vuelve a arrancar.

**Tabla 9.1 — Consumo del ESP32-S3 a 3,3 V y 25 °C (F07, Tablas 5-7 a 5-10, pp. 66–68).**

| Estado | Condición | Corriente | Naturaleza |
|---|---|---|---|
| Wi-Fi TX 802.11b 1 Mbps, 21 dBm | Ciclo de transmisión 100 % | 340 mA | Pico |
| Wi-Fi TX 802.11g 54 Mbps, 19 dBm | Ciclo de transmisión 100 % | 291 mA | Pico |
| Wi-Fi TX 802.11n MCS7 (HT20 / HT40) | Ciclo de transmisión 100 % | 283 / 286 mA | Pico |
| Wi-Fi RX (HT20 / HT40) | Periféricos apagados, CPU en reposo | 88 / 91 mA | Pico |
| Bluetooth LE TX 21 / 0 / $-15$ dBm | Activo | 335 / 176 / 116 mA | Pico |
| Bluetooth LE RX | Activo | 93 mA | Pico |
| *Modem-sleep* 40 MHz, `WAITI` | Relojes de periféricos apagados / encendidos | 13,2 / 18,8 mA | Típico |
| *Modem-sleep* 80 MHz, `WAITI` | Ídem | 22,0 / 36,1 mA | Típico |
| *Modem-sleep* 240 MHz, dos núcleos, datos de 32 bits | Ídem | 66,2 / 81,3 mA | Típico |
| *Modem-sleep* 240 MHz, dos núcleos, datos de 128 bits | Ídem | 91,7 / 107,9 mA | Típico |
| *Light-sleep* | `VDD_SPI` y Wi-Fi apagados, GPIO en alta impedancia | 240 $\mu$A | Típico |
| *Deep-sleep* con coprocesador ULP-FSM / ULP-RISC-V | ULP encendido | 170 / 190 $\mu$A | Típico |
| *Deep-sleep*, patrón de sensor monitorizado por ULP | Sensor táctil al 1 % | 18 $\mu$A | Típico |
| *Deep-sleep*, memoria y periféricos RTC | | 8 $\mu$A | Típico |
| *Deep-sleep*, solo memoria RTC | | 7 $\mu$A | Típico |
| Apagado | `CHIP_PU` en bajo | 1 $\mu$A | Típico |

Cuatro condiciones de validez acompañan a estas cifras. Las medidas de transmisión suponen ciclo del 100 %. Las tablas de la sección 5.6.2 corresponden a `ESP32-S3` y `ESP32-S3FH8`; las variantes con PSRAM pueden consumir más, y en sueño ligero la nota 1 de la Tabla 5-10 pide sumar, por ejemplo, 40 $\mu$A para 2 MB de PSRAM de 4 líneas o 140 $\mu$A para 8 MB de 8 líneas a 3,3 V. En *Modem-sleep*, el acceso a Flash puede elevar el consumo (nota 3 de la Tabla 5-9). Y no se publican máximos para ninguno de estos estados: un presupuesto de peor caso requiere medidas propias.

### 9.2.2 Consumo de los periféricos del nodo

**Tabla 9.2 — Corrientes de reposo y actividad de los componentes del nodo a 3,3 V.**

| Componente | Reposo | Actividad | Fuente |
|---|---|---|---|
| `MCP1700` ($I_q$, sin carga) | 1,6 $\mu$A típ.; 4 $\mu$A máx. | Corriente de masa de decenas de $\mu$A bajo carga (curva típica) | F06, pp. 3 y 6 |
| `BME280` en *sleep* | 0,1 $\mu$A típ.; 0,3 $\mu$A máx. | 350 $\mu$A (T), 714 $\mu$A (P), 340 $\mu$A (H); la Tabla 1 anota que son máximos a la temperatura indicada | F03, Tabla 1, p. 8 |
| `AHT20` | 0,25 $\mu$A máx. (curvas típicas de decenas de nA) | 23 $\mu$A típ. durante la medida | F05, Tabla 2 y Figs. 6–7 |
| `INA219` | 6 $\mu$A típ.; 15 $\mu$A máx. en *power-down* | 0,7 mA típ.; 1 mA máx. | F02, p. 4 |

El monitor merece atención: en conversión continua consume casi cien veces lo que el SoC en sueño profundo. Debe ponerse en *power-down* antes de dormir (Sección 8.2.2) o excluirse del montaje de serie.

Para el `BME280` en modo forzado, el Apéndice B de **F03** (pp. 51–52) expresa la corriente media en función de la tasa de medida. Dividiendo por la tasa se obtiene la carga **de una medida**, sin contar el reposo:

$$
Q_{\text{BME}} = \frac{205 + I_T\,(2\,o_T) + I_P\,(2\,o_P + 0{,}5) + I_H\,(2\,o_H + 0{,}5)}{1000}\ \mu\text{C}
\tag{9.1}
$$

donde:

- $Q_{\text{BME}}$ es la carga por medida, en $\mu$C;
- $I_T = 350$, $I_P = 714$ e $I_H = 340$ son las corrientes de la Tabla 1 expresadas en $\mu$A;
- $o_T$, $o_P$ y $o_H$ son los factores de sobremuestreo de temperatura, presión y humedad; cada término se omite si su canal está desactivado;
- 205 es la constante de la expresión del fabricante.

Con sobremuestreo $\times 1$ en los tres canales, $Q_{\text{BME}} = 3{,}54\ \mu$C. El tiempo de medida típico y máximo es (F03, sección 9.1, en ms):

$$
t_{\text{BME,typ}} = 1 + 2 o_T + (2 o_P + 0{,}5) + (2 o_H + 0{,}5), \qquad t_{\text{BME,max}} = 1{,}25 + 2{,}3 o_T + (2{,}3 o_P + 0{,}575) + (2{,}3 o_H + 0{,}575)
\tag{9.2}
$$

es decir 8,0 ms típicos y 9,3 ms máximos con $\times 1$. La verificación cruzada es directa: a 1 Hz con temperatura y humedad, la Ec. (9.1) da 1,755 $\mu$A, coherente con los 1,8 $\mu$A de la Tabla 2.

Para el `AHT20`, la carga de una medida se estima suponiendo que los 23 $\mu$A fluyen durante la espera de 80 ms que prescribe la sección 5.4:

$$
Q_{\text{AHT}} = I_{\text{AHT,med}}\; t_{\text{AHT}}
\tag{9.3}
$$

donde $I_{\text{AHT,med}} = 23\ \mu$A y $t_{\text{AHT}} = 0{,}080$ s; resulta 1,84 $\mu$C. Con una medida cada 2 s y 65 nA de reposo (lectura aproximada de las curvas), la potencia media es 3,25 $\mu$W, frente a los 3,3 $\mu$W que la Tabla 2 declara para esa cadencia. La concordancia respalda el supuesto, pero no lo convierte en especificación.

Los sensores aportan, pues, unos 5,4 $\mu$C por ciclo. Frente a cientos de milicoulombs de la radio son irrelevantes; **lo que cuesta no es medir, sino mantener despierto al SoC mientras se mide**.

### 9.2.3 Modelo de carga por estados

Un ciclo de telemetría de periodo $T_{\text{cycle}}$ se descompone en una fase activa de duración $t_{\text{act}}$ y una de sueño $t_{\text{sleep}}$:

$$
T_{\text{cycle}} = t_{\text{act}} + t_{\text{sleep}}, \qquad D = \frac{t_{\text{act}}}{T_{\text{cycle}}}
\tag{9.4}
$$

donde $D$ es el ciclo de trabajo, adimensional. La carga activa y la corriente media son:

$$
Q_{\text{act}} = \sum_{k} I_k\,t_k + \sum_{s} Q_s, \qquad I_{\text{avg}} = \frac{Q_{\text{act}} + I_{\text{sleep}}\,t_{\text{sleep}}}{T_{\text{cycle}}}
\tag{9.5}
$$

donde:

- $I_k$ y $t_k$ son corriente y duración del estado activo $k$, con $\sum_k t_k = t_{\text{act}}$;
- $Q_s$ es la carga adicional de cada sensor $s$ (Ecs. 9.1 y 9.3);
- $I_{\text{sleep}} = \sum_j I_{j,\text{reposo}}$ es la suma de las corrientes de reposo de todos los componentes y fugas, en A.

Dentro de una ventana de radio, la transmisión ocupa solo una fracción $\delta_{\text{TX}}$ del tiempo:

$$
I_{\text{radio}} = (1 - \delta_{\text{TX}})\,I_{\text{RX}} + \delta_{\text{TX}}\,I_{\text{TX}}
\tag{9.6}
$$

donde $\delta_{\text{TX}}$ es adimensional e $I_{\text{RX}}$, $I_{\text{TX}}$ las corrientes de recepción y transmisión. **F07** no publica $\delta_{\text{TX}}$: depende de la red y de la aplicación y debe medirse. Usar 340 mA para toda la ventana sobrestima la carga varias veces; usar 88 mA la subestima.

Con regulador lineal, la corriente tomada de la batería es la de la carga más la de masa, $I_{\text{bat}} = I_{\text{load}} + I_{\text{GND}}$, con independencia de la tensión de entrada (Sección 7.2.3, Ec. (7.4)). Por eso el presupuesto se hace en carga (coulombs). Con un convertidor conmutado habría que hacerlo en energía e incluir su rendimiento en cada nivel de carga.

### 9.2.4 Autonomía

La capacidad utilizable se descuenta por un factor de aprovechamiento, y la autodescarga actúa como una carga permanente equivalente:

$$
t_{\text{vida}} = \frac{k_u\,C_{\text{bat}}}{I_{\text{avg}} + I_{\text{self}}}, \qquad I_{\text{self}} = \frac{C_{\text{bat}}\,s_m}{730{,}5\ \text{h}}
\tag{9.7}
$$

donde:

- $t_{\text{vida}}$ es la autonomía, en h;
- $C_{\text{bat}}$ es la capacidad nominal, en mA·h;
- $k_u$ es la fracción utilizable hasta la tensión de corte del sistema, adimensional;
- $I_{\text{self}}$ es la corriente equivalente de autodescarga, en mA;
- $s_m$ es la fracción de capacidad perdida por mes de 730,5 h, adimensional.

El factor $k_u$ no es solo una propiedad de la celda. La tensión de corte la fija la electrónica: caída del regulador, piso del riel y caída en la resistencia interna durante la ráfaga (Sección 7.2.2, Ec. (7.2)). Depende además de la temperatura y de la corriente pico. Ninguno de estos datos de celda figura en las fuentes: [VERIFICAR EN DATASHEET: capacidad útil, autodescarga, resistencia interna y curva de descarga a temperatura de campo de la celda seleccionada].

La Ec. (9.7) invertida responde la pregunta de diseño habitual. Para una vida objetivo $t_{\text{obj}}$, la corriente media admisible es $I_{\text{lim}} = k_u C_{\text{bat}}/t_{\text{obj}} - I_{\text{self}}$, y el periodo mínimo, si $I_{\text{lim}} > I_{\text{sleep}}$:

$$
T_{\text{cycle,min}} = \frac{Q_{\text{act}} - I_{\text{sleep}}\,t_{\text{act}}}{I_{\text{lim}} - I_{\text{sleep}}}
\tag{9.8}
$$

Si $I_{\text{lim}} \le I_{\text{sleep}}$ ningún periodo cumple: hay que reducir fugas o aumentar la batería.

### 9.2.5 Sueño ligero frente a sueño profundo

El sueño profundo consume menos, pero obliga a arrancar de nuevo. Para un intervalo dormido $T_d$, las cargas de ambas estrategias son $Q_{\text{DS}} = I_{\text{DS}} T_d + Q_{\text{wake,DS}}$ y $Q_{\text{LS}} = I_{\text{LS}} T_d + Q_{\text{wake,LS}}$. Se igualan en:

$$
t_{\text{eq}} = \frac{Q_{\text{wake,DS}} - Q_{\text{wake,LS}}}{I_{\text{LS}} - I_{\text{DS}}}
\tag{9.9}
$$

donde $t_{\text{eq}}$ es el intervalo de equilibrio, en s; $Q_{\text{wake}}$ la carga de reanudación de cada modo, en C; e $I_{\text{LS}}$, $I_{\text{DS}}$ las corrientes de cada sueño, en A. Para $T_d > t_{\text{eq}}$ conviene el sueño profundo.

**F07** no publica los tiempos de reanudación. Con los **supuestos** de 0,30 s a 66,2 mA para arrancar desde sueño profundo (19,86 mC) y 5 ms a 66,2 mA desde sueño ligero (0,331 mC), y $I_{\text{LS}} - I_{\text{DS}} = 240 - 8 = 232\ \mu$A, resulta $t_{\text{eq}} = 84{,}2$ s. Con PSRAM, $I_{\text{LS}}$ crece y $t_{\text{eq}}$ disminuye. Además, en sueño ligero la comparación solo es válida con `VDD_SPI` apagado, la condición de la Tabla 5-10.

El gestor de arranque ofrece `CONFIG_BOOTLOADER_SKIP_VALIDATE_IN_DEEP_SLEEP`, que acorta el despertar omitiendo la verificación de la imagen y recordando en memoria RTC rápida la dirección de la aplicación (**F12**, *Fast Boot from Deep-Sleep*). La opción solo está disponible con *Secure Boot* deshabilitado, o bien con `CONFIG_SECURE_BOOT_INSECURE`. Un producto con la cadena de confianza de la Sección 5.2.3 no debe adoptar la configuración insegura para ahorrar energía. **F12** no cuantifica la reducción; si se supone un arranque de 0,15 s, $t_{\text{eq}}$ bajaría a 41,4 s.

### 9.2.6 Muestreo de cargas pulsadas

La carga se estima sumando muestras:

$$
\hat{Q} = \sum_{n=1}^{N} \hat{I}_n\,\Delta t_n, \qquad \kappa = \frac{\sum_n t_{\text{conv},n}}{\sum_n \Delta t_n}
\tag{9.10}
$$

donde $\hat{Q}$ es la carga estimada, en C; $\hat{I}_n$ la corriente de la muestra $n$; $\Delta t_n$ el tiempo que se le atribuye; $t_{\text{conv},n}$ la duración de la conversión que la produjo; y $\kappa$ la **cobertura temporal**, fracción del tiempo realmente observada, adimensional.

El `INA219` permite conversiones de 84 $\mu$s a 68,10 ms (**F02**, Tabla 6, p. 27). La conversión corta resuelve la forma de las ráfagas, pero si se lee a intervalos mayores que $t_{\text{conv}}$, el resto del tiempo no se observa. La larga cubre el tiempo si se encadena sin huecos, pero borra los picos. Cuando una carga periódica de frecuencia $f_p$ se muestrea a $f_s$, la componente aparece en:

$$
f_a = \left| f_p - \operatorname{round}\left(\frac{f_p}{f_s}\right) f_s \right|
\tag{9.11}
$$

donde $f_a$ es la frecuencia aparente, en Hz. Si $f_p$ es múltiplo de $f_s$, $f_a = 0$: todas las muestras caen en la misma fase de la carga y el error se convierte en un sesgo constante que ningún promediado elimina.

Si, por el contrario, las $N$ muestras instantáneas caen en fases aleatorias e independientes sobre una carga de dos niveles con fracción activa $D_p$ y salto $\Delta I$, la desviación típica de la corriente media estimada es:

$$
\sigma_{\bar{I}} = \Delta I \sqrt{\frac{D_p\,(1 - D_p)}{N}}
\tag{9.12}
$$

donde $\sigma_{\bar{I}}$ está en A. Con $D_p = 0{,}055$, $\Delta I = 252$ mA y $N = 100$, vale 5,75 mA, un 5,6 % de una media de 101,86 mA: reducirla a la mitad exige cuadruplicar las muestras. El muestreo contiguo es mucho más eficiente que el aleatorio.

### 9.2.7 Sensibilidad e incertidumbre de la autonomía

Una autonomía expresada con un solo número oculta cuáles de sus entradas conviene medir mejor. Se define la sensibilidad relativa de la vida respecto de una variable $x$ como:

$$
S_x = \frac{\partial \ln t_{\text{vida}}}{\partial \ln x}
\tag{9.13}
$$

donde $S_x$ es adimensional: un cambio relativo pequeño de $x$ produce un cambio relativo $S_x$ veces mayor en $t_{\text{vida}}$. Derivando las Ecs. (9.5) y (9.7), con $I_\Sigma = I_{\text{avg}} + I_{\text{self}}$:

- para la carga $Q_k$ de un estado activo, $S_{Q_k} = -Q_k / (T_{\text{cycle}}\,I_\Sigma)$ (se desprecia el efecto de su duración sobre $t_{\text{sleep}}$);
- para la autodescarga, $S_{s_m} = -I_{\text{self}}/I_\Sigma$;
- para la capacidad, $S_C = 1 - I_{\text{self}}/I_\Sigma$, porque la autodescarga crece con ella;
- para el aprovechamiento, $S_{k_u} = 1$;
- para el periodo, $S_T = (Q_{\text{act}} - I_{\text{sleep}}\,t_{\text{act}}) / (T_{\text{cycle}}\,I_\Sigma)$.

Si las incertidumbres relativas $u_x$ de las entradas son pequeñas e independientes:

$$
\frac{u(t_{\text{vida}})}{t_{\text{vida}}} \approx \sqrt{\sum_x (S_x\,u_x)^2}
\tag{9.14}
$$

donde $u(t_{\text{vida}})$ es la incertidumbre típica de la autonomía, en h. La Ec. (9.14) es una linealización; con dispersiones grandes, como las de una red degradada, es preferible evaluar la Ec. (9.7) en los extremos o simular las distribuciones medidas. La utilidad práctica está en ordenar el trabajo de laboratorio: reducir la incertidumbre de la variable con mayor producto $|S_x|\,u_x$.

---

## 9.3 Implementación práctica paso a paso

### 9.3.1 Protocolo para construir el perfil

1. **Definir estados** observables por firmware (arranque, sensores, asociación, transmisión, cierre, sueño) y marcar sus fronteras con un GPIO de depuración que el instrumento registre. La elección del pin respeta las Secciones 1.2.5 y 1.2.6.
2. **Medir el sueño** con un instrumento externo en el puente de derivación, desconectando el depurador y el puente USB. El `INA219` no tiene resolución para este estado (Sección 8.5, Paso 6). Resolución objetivo: 0,1 $\mu$A.
3. **Medir la actividad** con el `INA219` en modo continuo de solo *shunt*, leyendo cada conversión, o con osciloscopio y *shunt*. Registrar $\kappa$.
4. **Repetir** sobre al menos las condiciones de red buena y degradada; la cola de reintentos suele dominar la dispersión de $t_k$.
5. **Calcular** $Q_k$ por estado y comparar con la Tabla 9.1. Una discrepancia grande es un hallazgo (periférico encendido, pin flotante, resistencia que conduce), no un motivo para ajustar la tabla.
6. **Presupuestar** con las Ecs. (9.5) y (9.7), una vez con valores típicos y otra con máximos o percentiles medidos.
7. **Antes de dormir:** `BME280` en reposo (el modo forzado retorna a *sleep*), `INA219` en *power-down*, sin *pull-ups* ni divisores conduciendo hacia pines en bajo, y GPIO retenidos solo en el dominio RTC.

### 9.3.2 Acumulador de carga en C

El módulo siguiente es C99 sin dependencias de ESP-IDF, de modo que puede probarse en el anfitrión. Recibe cada muestra con su marca de tiempo y la duración de la conversión.

**Suposiciones y modos de fallo:**

- La marca de tiempo es monótona, en microsegundos, y la aporta el llamador: [VERIFICAR EN FUENTE: API de temporización de ESP-IDF con resolución de microsegundos y su comportamiento a través del sueño].
- Integración por retención: la muestra representa el intervalo transcurrido desde la muestra anterior. Es exacta si las conversiones son contiguas; en otro caso $\kappa$ lo delata.
- Un hueco mayor que `max_gap_us` no se integra: se contabiliza como tiempo perdido, para no inventar carga.
- Unidades enteras: $\mu$A por $\mu$s son picocoulombs. Un entero de 64 bits admite unos 9,2 MC, muy por encima de cualquier celda de este capítulo.
- La entrada en sueño profundo y la programación del temporizador de despertar no se muestran: [VERIFICAR EN FUENTE: API de gestión de modos de sueño de ESP-IDF para temporizador RTC y entrada en Deep-sleep].
- No es reentrante.

```c
/* Acumulador de carga con cobertura temporal (Capitulo 9). C99 puro. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    int64_t  charge_pc;     /* Carga integrada, pC = uA * us */
    uint64_t observed_us;   /* Suma de duraciones de conversion */
    uint64_t span_us;       /* Tiempo integrado */
    uint64_t lost_us;       /* Huecos descartados */
    uint64_t last_us;
    uint32_t max_gap_us;
    int32_t  peak_ua;
    uint32_t samples;
    bool     started;
} charge_acc_t;

void charge_acc_init(charge_acc_t *a, uint32_t max_gap_us)
{
    const charge_acc_t zero = { 0 };
    *a = zero;
    a->max_gap_us = max_gap_us;
}

/* Devuelve false si la muestra es invalida o abre un hueco. */
bool charge_acc_add(charge_acc_t *a, uint64_t now_us, int32_t current_ua,
                    uint32_t conv_us)
{
    if ((a == NULL) || (conv_us == 0U)) {
        return false;
    }
    if (!a->started) {              /* La primera muestra solo fija el origen */
        a->started = true;
        a->last_us = now_us;
        a->peak_ua = current_ua;
        return true;
    }
    if (now_us <= a->last_us) {
        return false;               /* Tiempo no monotono: se ignora */
    }
    const uint64_t dt = now_us - a->last_us;
    a->last_us = now_us;
    if (current_ua > a->peak_ua) {
        a->peak_ua = current_ua;
    }
    if (dt > a->max_gap_us) {
        a->lost_us += dt;
        return false;
    }
    a->charge_pc += (int64_t)current_ua * (int64_t)dt;
    a->observed_us += (conv_us < dt) ? conv_us : dt;
    a->span_us += dt;
    a->samples++;
    return true;
}

/* Corriente media en uA y cobertura en tanto por mil. */
bool charge_acc_result(const charge_acc_t *a, int32_t *mean_ua, uint32_t *coverage_pm)
{
    if ((a == NULL) || (mean_ua == NULL) || (coverage_pm == NULL) || (a->span_us == 0U)) {
        return false;
    }
    *mean_ua = (int32_t)(a->charge_pc / (int64_t)a->span_us);
    const uint64_t total = a->span_us + a->lost_us;
    *coverage_pm = (uint32_t)((a->observed_us * 1000ULL) / total);
    return true;
}
```

Un criterio de aceptación razonable para una ventana de radio (decisión de proyecto) es exigir cobertura superior a 900 por mil y `lost_us` nulo. Con lecturas disparadas y `vTaskDelay()`, como en el controlador de la Sección 8.3.3, la cobertura será muy inferior: aquel controlador sirve para telemetría puntual, no para integrar ráfagas.

La viabilidad temporal también debe verificarse. Una lectura repetida del registro de corriente con puntero retenido requiere 27 pulsos, 67,5 $\mu$s a 400 kHz, más la latencia del software; con conversiones de 84 $\mu$s el margen es de apenas 16,5 $\mu$s, insuficiente en la práctica bajo un sistema operativo. Con 532 $\mu$s es holgado en tiempo de bus.

### 9.3.3 Simulación reproducible del submuestreo

Se simula una carga de 88 mA con pulsos de 340 mA de 1,1 ms cada 20 ms (supuestos) durante 2 s. Cada conversión promedia exactamente su ventana (modelo de la Ec. (8.14)) y se barren las fases iniciales.

```python
"""Capitulo 9: error de integracion segun conversion y cadencia de lectura."""
import math

BASE, PEAK = 88_000, 340_000       # uA
P, ON, W = 20_000, 1_100, 2_000_000  # us

def integral(t):
    n, r = divmod(t, P)
    return n * (BASE * P + (PEAK - BASE) * ON) + BASE * r + (PEAK - BASE) * min(r, ON)

REAL = integral(W) / W
assert REAL == 101_860

def barrido(t_conv, t_read):
    medias, picos = [], []
    for fase in range(0, P, 20):
        m = [(integral(fase + k + t_conv) - integral(fase + k)) / t_conv
             for k in range(0, W, t_read)]
        medias.append(sum(m) / len(m))
        picos.append(max(m))
    err = [round(100 * (x - REAL) / REAL, 1) + 0.0 for x in (min(medias), max(medias))]
    return err, (round(min(picos) / 1000, 1), round(max(picos) / 1000, 1))

esquemas = {
    "A": (532, 20_000),     # lectura conmensurada
    "B": (532, 20_500),     # casi conmensurada
    "C": (532, 532),        # contigua
    "D": (68_100, 68_100),  # 128 muestras contiguas
    "E": (532, 1_064),      # shunt y bus alternados
    "F": (84, 100_000),     # 9 bits leidos cada 100 ms
}
res = {k: barrido(*v) for k, v in esquemas.items()}
assert res["A"] == ([-13.6, 233.8], (88.0, 340.0))
assert res["B"] == ([-2.6, 3.4], (340.0, 340.0))
assert res["C"] == ([0.0, 0.0], (340.0, 340.0))
assert res["D"] == ([0.0, 0.1], (104.3, 104.3))
assert res["E"] == ([0.0, 0.1], (340.0, 340.0))
assert res["F"] == ([-13.6, 233.8], (88.0, 340.0))

d = ON / P
sigma = (PEAK - BASE) / 1000 * math.sqrt(d * (1 - d) / 100)
assert round(sigma, 2) == 5.75 and round(100 * sigma / (REAL / 1000), 1) == 5.6
assert abs(27 / 400e3 - 67.5e-6) < 1e-12
for k, v in res.items():
    print(k, "error %:", v[0], "pico mA:", v[1])
```

**Tabla 9.3 — Resultados de la simulación (media verdadera 101,86 mA; pico verdadero 340 mA).**

| Esquema | Conversión / cadencia | Error de la media según la fase | Pico observado |
|---|---|---|---|
| A | 532 $\mu$s cada 20,0 ms | $-13{,}6$ a $+233{,}8$ % | 88 o 340 mA según la fase |
| B | 532 $\mu$s cada 20,5 ms | $-2{,}6$ a $+3{,}4$ % | 340 mA |
| C | 532 $\mu$s contiguas | 0,0 % | 340 mA |
| D | 68,10 ms contiguas | 0,0 a $+0{,}1$ % | 104,3 mA |
| E | 532 $\mu$s cada 1,064 ms | 0,0 a $+0{,}1$ % | 340 mA |
| F | 84 $\mu$s cada 100 ms | $-13{,}6$ a $+233{,}8$ % | 88 o 340 mA según la fase |

La lectura de la tabla evita dos conclusiones erróneas. El esquema E acierta aquí con la mitad del tiempo ciego porque 20 ms y 1,064 ms no son conmensurables; con otra periodicidad puede fallar. El esquema D acierta la carga y es inútil para dimensionar la fuente: informa un «pico» de 104,3 mA donde hay 340 mA. La elección depende de la pregunta que se quiera responder.

### 9.3.4 Erratas y discrepancias detectadas en las fuentes

1. **F03:** la portada identifica el documento como `BST-BME280-DS001-24` (febrero de 2024), pero los pies de las pp. 8, 9, 51 y 52 rotulan `BST-BME280-DS001-23`, revisión 1.23 (enero de 2022).
2. **F03, Tabla 1:** las corrientes de medida aparecen en la columna «Typ» con la condición «Max value at» 85 °C o $-40$ °C; deben tratarse como valores de temperatura extrema, no como típicos a 25 °C.
3. **F05, p. 3:** el texto remite el consumo a la «Table 1», que es la de humedad; las cifras eléctricas están en la Tabla 2 (p. 2).
4. **F05, p. 2:** la tabla de consumo no declara máximo para la corriente de medida ni valor típico para la de reposo.

---

## 9.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 9.4 — Decisiones del presupuesto energético.**

| Decisión | Alternativas | Criterio cuantitativo |
|---|---|---|
| Modo entre ciclos | Sueño profundo o ligero | Comparar $T_d$ con $t_{\text{eq}}$ (Ec. 9.9) medido en la placa |
| Dominios RTC | Con periféricos RTC (8 $\mu$A) o solo memoria (7 $\mu$A) | La diferencia de 1 $\mu$A solo compensa si no se necesitan |
| Arranque | Verificado o rápido sin validar | La seguridad de la cadena de arranque prevalece |
| Frecuencia de CPU | 240 MHz breve o 80 MHz prolongada | Decidir por carga $I \cdot t$ medida, no por corriente |
| Transmisión | Cada ciclo o por lotes | La carga fija de asociación se reparte entre muestras; limita la latencia admisible |
| Monitor | `INA219` en *power-down*, desconectado o no montado | Nunca en continuo durante el sueño |
| Periodo | Fijo o adaptativo según tensión | Ec. (9.8); alargar con batería baja |

**Tabla 9.5 — Modos de fallo.**

| Modo de fallo | Causa raíz | Detección | Mitigación |
|---|---|---|---|
| Autonomía de semanas en lugar de meses | `INA219` activo, LED, puente USB o pin que alimenta un periférico apagado | Corriente de sueño medida muy superior a la suma de la Tabla 9.2 | Auditoría por tramos del reposo |
| Integral de energía sesgada | Lectura conmensurada con la carga | Resultados que cambian al desplazar la fase | Conversiones contiguas; registrar $\kappa$ |
| Pico subestimado | Promediado largo | Pico muy inferior a la Tabla 9.1 | Conversión corta para dimensionar la fuente |
| Presupuesto optimista | Solo valores típicos y red ideal | Dispersión de $t_k$ en campo | Percentil alto medido y margen explícito |
| Descarga rápida sin red | Reintentos de radio sin límite | Ventanas activas largas | Tiempo máximo por ventana y retroceso creciente |
| Reinicios al final de la vida | Corte por resistencia interna y caída del regulador durante la ráfaga | Código `0x0F` con batería a media carga | Corte de radio por tensión y Sección 7.3.3 |
| Consumo fantasma en el bus | *Pull-ups* energizados hacia un sensor sin alimentación | Corriente de reposo dependiente de la rama apagada | Conmutar *pull-ups* con el riel (Sección 13.2.4) |
| Calentamiento del sensor | Medidas demasiado frecuentes en `AHT20` | Sesgo de temperatura | Cadencia de 2 s o mayor, como recomienda su manual |

---

## 9.5 Caso de estudio cuantitativo: autonomía de un nodo de telemetría cada 15 minutos

### Planteamiento del problema

Nodo con ESP32-S3 sin PSRAM, `BME280`, `AHT20`, `MCP1700` como regulador de referencia e `INA219` en *power-down* durante el sueño; periodo de 900 s.

**Advertencia de arquitectura:** el dictamen de la Sección 7.2.6 sigue vigente: este regulador no cumple los 500 mA exigidos como fuente única. Se usa aquí su $I_q$ como referencia numérica de un regulador de ultra bajo consumo; al elegir el sustituto debe rehacerse la fila correspondiente.

**Supuestos declarados** (no son datos de fabricante): duraciones de la Tabla 9.6; $\delta_{\text{TX}} = 0{,}05$; fugas de placa de 2 $\mu$A; celda de $C_{\text{bat}} = 2600$ mA·h, $k_u = 0{,}80$ y $s_m = 0{,}02$. Sobre la celda: [VERIFICAR EN DATASHEET: capacidad, aprovechamiento y autodescarga de la celda elegida].

Se pide la autonomía, la sensibilidad a las variables principales y el periodo mínimo para durar un año (8766 h).

### Resolución paso a paso

#### Paso 1 — Fase activa

Con la Ec. (9.6), $I_{\text{radio}} = 0{,}95 \times 88 + 0{,}05 \times 340 = 100{,}6$ mA.

**Tabla 9.6 — Perfil activo del nodo.**

| Estado | Corriente (origen) | Duración supuesta | Carga |
|---|---|---|---|
| Arranque | 66,2 mA (240 MHz, Tabla 5-9) | 0,30 s | 19,86 mC |
| Sensores | 36,1 mA (80 MHz `WAITI`, relojes encendidos) | 0,10 s | 3,61 mC |
| Radio | 100,6 mA (Ec. 9.6) | 2,00 s | 201,20 mC |
| Cierre | 66,2 mA | 0,05 s | 3,31 mC |
| Cargas de sensores | Ecs. (9.1) y (9.3) | Incluidas en el intervalo | 0,0054 mC |
| **Total** | | **2,45 s** | **227,99 mC** |

La corriente de masa del regulador durante la actividad, decenas de microamperios sobre decenas de miliamperios (menos del 0,1 %), se desprecia. $D = 2{,}45/900 = 0{,}272$ %.

#### Paso 2 — Reposo

**Tabla 9.7 — Corriente de sueño.**

| Componente | Caso nominal | Caso alto |
|---|---|---|
| ESP32-S3 con memoria y periféricos RTC | 8 $\mu$A | 8 $\mu$A (sin máximo publicado) |
| `MCP1700` | 1,6 $\mu$A | 4 $\mu$A |
| `BME280` | 0,1 $\mu$A | 0,3 $\mu$A |
| `AHT20` | 0,25 $\mu$A (máximo, conservador) | 0,25 $\mu$A |
| `INA219` en *power-down* | 6 $\mu$A | 15 $\mu$A |
| Fugas de placa (supuesto) | 2 $\mu$A | 2 $\mu$A |
| **Total** | **17,95 $\mu$A** | **29,55 $\mu$A** |

El monitor, puesto en reposo, sigue siendo el segundo consumidor.

#### Paso 3 — Corriente media y autonomía

$Q_{\text{sleep}} = 17{,}95\ \mu\text{A} \times 897{,}55\ \text{s} = 16{,}11$ mC. La carga por ciclo es 244,10 mC y la Ec. (9.5) da $I_{\text{avg}} = 271{,}2\ \mu$A. La autodescarga equivale a $2600 \times 0{,}02/730{,}5 = 71{,}2\ \mu$A. Con la Ec. (9.7):

$$
t_{\text{vida}} = \frac{0{,}80 \times 2600}{0{,}2712 + 0{,}0712} = 6075\ \text{h} \approx 253\ \text{días}
$$

El prototipo no alcanza un año.

#### Paso 4 — Sensibilidad

**Tabla 9.8 — Autonomía al cambiar una variable respecto del caso base.**

| Escenario | $I_{\text{avg}}$ ($\mu$A) | Autonomía (días) |
|---|---|---|
| Base | 271,2 | 253 |
| `INA219` continuo durante el sueño (700 $\mu$A típ.) | 963,3 | 84 |
| `INA219` no montado | 265,2 | 258 |
| Corrientes de reposo en caso alto | 282,8 | 245 |
| Regulador con 50 $\mu$A de reposo en lugar de 1,6 $\mu$A | 319,5 | 222 |
| $\delta_{\text{TX}} = 0{,}20$ | 355,2 | 203 |
| Ventana de radio de 4 s | 494,7 | 153 |
| Periodo de 3600 s | 81,3 | 568 |

La jerarquía es clara. Duplicar la ventana de radio cuesta unos 100 días; olvidar el monitor activo, 169; pasar del `MCP1700` a un regulador de 50 $\mu$A, 31; retirar el monitor ya dormido gana solo 5. La autodescarga supuesta, ajena al diseño electrónico, equivale a una cuarta parte de la corriente media y debe verificarse antes de prometer cifras.

#### Paso 5 — Periodo mínimo para un año

La corriente admisible es $I_{\text{lim}} = 2080/8766 - 0{,}0712 = 0{,}1661$ mA. Con la Ec. (9.8):

$$
T_{\text{cycle,min}} = \frac{227{,}99 - 0{,}01795 \times 2{,}45}{0{,}1661 - 0{,}01795} \approx 1539\ \text{s}
$$

unos 25,6 minutos. Alternativamente, se conserva el periodo de 15 minutos reduciendo la ventana de radio o agrupando dos medidas por transmisión.

#### Paso 6 — Incertidumbre de la cifra base

Se aplican las Ecs. (9.13) y (9.14) con incertidumbres relativas **supuestas**: 30 % en la carga de radio, 20 % en la de arranque, 15 % en $k_u$ y 50 % en $s_m$.

**Tabla 9.9 — Contribuciones a la incertidumbre de la autonomía base.**

| Variable | $S_x$ | $u_x$ supuesta | $\lvert S_x\rvert\,u_x$ |
|---|---|---|---|
| Carga de radio | $-0{,}653$ | 0,30 | 0,196 |
| Aprovechamiento $k_u$ | $+1{,}000$ | 0,15 | 0,150 |
| Autodescarga $s_m$ | $-0{,}208$ | 0,50 | 0,104 |
| Carga de arranque | $-0{,}064$ | 0,20 | 0,013 |

La Ec. (9.14) da 26,8 %, es decir unos 68 días sobre 253. Prometer «253 días» sería falsa precisión. Las dos primeras filas se reducen con medidas propias (ventana de radio en campo y descarga de la celda hasta el corte real); afinar el arranque apenas aporta. La sensibilidad al periodo, $S_T = 0{,}740$, indica que alargarlo un 10 % mejora la vida en torno a un 7 %.

#### Paso 7 — Dictamen y plan de verificación

Se adopta un periodo de 1800 s (margen del 17 % sobre el mínimo), `INA219` en *power-down* y un límite de ventana de radio. Antes de liberar: medir $t_k$ y $\delta_{\text{TX}}$ en la red real, medir el reposo en al menos varias unidades a temperatura máxima, sustituir los supuestos de celda por datos de su hoja técnica y repetir el cálculo con el regulador definitivo.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 9.5: presupuesto de carga y autonomia."""
q_bme_uc = (205 + 350 * 2 + 714 * 2.5 + 340 * 2.5) / 1000
q_aht_uc = 23 * 0.080
assert abs(q_bme_uc - 3.54) < 1e-9 and abs(q_aht_uc - 1.84) < 1e-9
assert 1 + 2 + 2.5 + 2.5 == 8.0 and abs(1.25 + 2.3 + 2.875 + 2.875 - 9.3) < 1e-9
assert abs((205 + 350 * 2 + 340 * 2.5) / 1000 - 1.755) < 1e-9
assert round(3.3 * (23 * 0.080 / 2 + 0.065), 2) == 3.25

def radio(delta):
    return (1 - delta) * 88 + delta * 340     # mA

assert abs(radio(0.05) - 100.6) < 1e-9
q_sens = (q_bme_uc + q_aht_uc) / 1000         # mC

def q_activa(delta=0.05, t_radio=2.0):
    return 66.2 * 0.30 + 36.1 * 0.10 + radio(delta) * t_radio + 66.2 * 0.05 + q_sens

def vida(i_sleep_ua=17.95, delta=0.05, t_radio=2.0, T=900.0):
    t_act = 0.45 + t_radio
    q = q_activa(delta, t_radio) + i_sleep_ua / 1000 * (T - t_act)  # mC
    i_avg = q / T                              # mA
    i_self = 2600 * 0.02 / 730.5
    return i_avg * 1000, 0.80 * 2600 / (i_avg + i_self) / 24

nom = 8 + 1.6 + 0.1 + 0.25 + 6 + 2
alto = 8 + 4 + 0.3 + 0.25 + 15 + 2
assert abs(nom - 17.95) < 1e-9 and abs(alto - 29.55) < 1e-9
assert round(q_activa(), 2) == 227.99
q_sleep = nom / 1000 * (900 - 2.45)
assert round(q_sleep, 2) == 16.11 and round(q_activa() + q_sleep, 2) == 244.10
assert round(2600 * 0.02 / 730.5 * 1000, 1) == 71.2
assert round(vida()[1] * 24) == 6075
assert round(100 * 2.45 / 900, 3) == 0.272

casos = {
    "base": vida(),
    "ina_continuo": vida(i_sleep_ua=nom - 6 + 700),
    "sin_ina": vida(i_sleep_ua=nom - 6),
    "reposo_alto": vida(i_sleep_ua=alto),
    "reg_50uA": vida(i_sleep_ua=nom - 1.6 + 50),
    "delta_020": vida(delta=0.20),
    "radio_4s": vida(t_radio=4.0),
    "T_3600": vida(T=3600.0),
}
tabla = {k: (round(i, 1), round(d)) for k, (i, d) in casos.items()}
assert tabla == {
    "base": (271.2, 253), "ina_continuo": (963.3, 84), "sin_ina": (265.2, 258),
    "reposo_alto": (282.8, 245), "reg_50uA": (319.5, 222),
    "delta_020": (355.2, 203), "radio_4s": (494.7, 153), "T_3600": (81.3, 568),
}, tabla

i_lim = 2080 / 8766 - 2600 * 0.02 / 730.5
assert round(i_lim, 4) == 0.1661
t_min = (q_activa() - nom / 1000 * 2.45) / (i_lim - nom / 1000)
assert round(t_min) == 1539 and round(100 * (1800 / t_min - 1)) == 17
assert vida(T=1800.0)[1] * 24 > 8766

t_eq = (66.2 * 0.30 - 66.2 * 0.005) / (0.240 - 0.008)
t_eq_rapido = (66.2 * 0.15 - 66.2 * 0.005) / (0.240 - 0.008)
assert round(t_eq, 1) == 84.2 and round(t_eq_rapido, 1) == 41.4
for k, v in tabla.items():
    print(f"{k:13s} Iavg={v[0]:6.1f} uA  vida={v[1]} dias")

i_tot = q_activa() + q_sleep
i_sum = i_tot / 900 + 2600 * 0.02 / 730.5       # mA
i_self = 2600 * 0.02 / 730.5
s_radio = -201.2 / 900 / i_sum
s_boot = -66.2 * 0.30 / 900 / i_sum
s_self = -i_self / i_sum
s_t = (q_activa() - nom / 1000 * 2.45) / 900 / i_sum
assert [round(x, 3) for x in (s_radio, s_boot, s_self, s_t)] == [-0.653, -0.064, -0.208, 0.740]
contrib = [abs(s_radio) * 0.30, 0.15, abs(s_self) * 0.50, abs(s_boot) * 0.20]
assert [round(c, 3) for c in contrib] == [0.196, 0.15, 0.104, 0.013]
u_rel = sum(c * c for c in contrib) ** 0.5
assert round(100 * u_rel, 1) == 26.8 and round(u_rel * vida()[1]) == 68
print(f"T minimo para 1 año: {t_min:.0f} s")
```

---

## 9.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico

**A1.** Un presupuesto asigna 340 mA a los 2 s completos de la ventana Wi-Fi y 7 $\mu$A al sueño del nodo completo. Identifique los dos errores.

*Criterio de verificación:* 340 mA es el pico de transmisión al 100 % de ciclo; la ventana mezcla recepción, proceso y transmisión (Ec. 9.6). Los 7 $\mu$A son solo del SoC con memoria RTC; faltan regulador, sensores, monitor y fugas, y la configuración con periféricos RTC consume 8 $\mu$A.

**A2.** Un nodo debe despertar cada 20 s. ¿Qué modo de sueño conviene con los supuestos de la sección 9.2.5, y qué podría invertir la conclusión?

*Criterio de verificación:* $20\ \text{s} < t_{\text{eq}} = 84{,}2$ s: sueño ligero. La invierten una PSRAM de alto consumo en sueño ligero, un arranque mucho más corto que el supuesto (con $t_{\text{eq}} < 20$ s) o no cumplir las condiciones de la Tabla 5-10 (`VDD_SPI` encendido altera la comparación en favor del sueño profundo).

**A3.** Un registro de energía lee una conversión de 532 $\mu$s una vez por segundo y arroja cifras muy distintas entre días. Explique y corrija.

*Criterio de verificación:* La cobertura es del orden de 0,05 %. Las cargas periódicas respecto de 1 s producen sesgos dependientes de la fase (Ec. 9.11). Se requieren conversiones contiguas y registrar $\kappa$; o integrar con promediado largo cuando solo interese la carga.

**A4.** ¿Es aceptable activar `CONFIG_SECURE_BOOT_INSECURE` en producción para poder usar el arranque rápido?

*Criterio de verificación:* No para un producto cuya cadena de confianza dependa de *Secure Boot*: la ganancia energética no justifica la degradación declarada por el propio nombre y condiciones de la opción. Deben buscarse ahorros en duración de radio o periodo.

**A5.** ¿Por qué `charge_acc_add()` descarta un hueco largo en lugar de atribuirle la corriente de la muestra siguiente?

*Criterio de verificación:* Extrapolar una muestra a un intervalo no observado inventa carga con error no acotado. Registrar `lost_us` mantiene la integral honesta y hace visible que la medida no cumple el criterio.

### B. Problemas cuantitativos

**B1.** Calcule la carga y el tiempo típico de una medida del `BME280` con sobremuestreo $\times 2$ de temperatura, $\times 16$ de presión y $\times 1$ de humedad.

*Criterio de verificación:* $Q = (205 + 350 \times 4 + 714 \times 32{,}5 + 340 \times 2{,}5)/1000 = 25{,}66\ \mu$C. $t_{\text{typ}} = 1 + 4 + 32{,}5 + 2{,}5 = 40$ ms.

**B2.** Un ciclo de 600 s tiene 3 s activos a 90 mA y reposo de 25 $\mu$A. Halle $I_{\text{avg}}$ y $D$.

*Criterio de verificación:* $Q = 270\ \text{mC} + 0{,}025 \times 597 = 284{,}9$ mC; $I_{\text{avg}} = 474{,}9\ \mu$A; $D = 0{,}5$ %.

**B3.** Recalcule $t_{\text{eq}}$ para un módulo cuya PSRAM añade 140 $\mu$A en sueño ligero, con las mismas cargas de despertar.

*Criterio de verificación:* $I_{\text{LS}} - I_{\text{DS}} = 372\ \mu$A; $t_{\text{eq}} = 19{,}529/0{,}372 = 52{,}5$ s. Se supone que la PSRAM no añade consumo en sueño profundo; debe verificarse en la placa.

**B4.** Una carga periódica de 9,766 Hz se muestrea cada 100 ms. Calcule $f_a$ y comente la duración necesaria de registro.

*Criterio de verificación:* $f_s = 10$ Hz; $f_a = |9{,}766 - 10| = 0{,}234$ Hz, un batido de periodo 4,27 s. Un registro corto frente a ese periodo arroja una media dependiente de la fase.

**B5.** Para el caso base, ¿qué autonomía se obtiene con $s_m = 0$ y qué fracción del resultado nominal se atribuye a la autodescarga?

*Criterio de verificación:* $t = 2080/0{,}2712 = 7669$ h (unos 320 días), frente a 6075 h: la autodescarga supuesta reduce la autonomía un 21 %.

---

## 9.7 Resumen de estado

1. El presupuesto se construye en carga por estados con las Tablas 5-7 a 5-10 de **F07** (340 mA de pico en transmisión, 88 mA en recepción, 240 $\mu$A en sueño ligero y 7 a 8 $\mu$A en sueño profundo), separando datos, supuestos y medidas.
2. Los sensores cuestan microcoulombs por medida; dominan el tiempo con el SoC despierto, la ventana de radio, la autodescarga y cualquier consumidor olvidado, como un `INA219` en modo continuo.
3. La carga pulsada exige conversiones contiguas y registrar la cobertura: una lectura conmensurada produce errores de $-13{,}6$ a $+233{,}8$ % en el ejemplo, y el promediado de 68,10 ms conserva la carga pero oculta el pico.
4. El nodo del caso alcanza 253 días cada 900 s con supuestos declarados de celda y necesita al menos 1539 s de periodo para un año; el regulador definitivo y la celda quedan por verificar en hoja técnica.
5. Cerrado el Módulo 3 (regulación, metrología y presupuesto), la obra continúa con los buses de sensores en el Capítulo 10 (Sección 10.2).
