# Capítulo 8 — Metrología digital de corriente y potencia en lado alto por I2C con `INA219`

**Módulo 3 — Gestión energética, regulación de voltaje y metrología de potencia**

**Prerrequisitos:** las Secciones 7.2.2 y 7.2.6; para el bus, la Sección 10.3.2.

**Fuentes primarias de este capítulo:**

- Texas Instruments (2011). *INA219 Zerø-Drift, Bi-Directional Current/Power Monitor with I2C Interface* (SBOS448F, agosto 2008, rev. septiembre 2011). Archivo: `fuentes/INA219_Datasheet.pdf` (**F02**), pp. 1–31.
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8, marzo 2026). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulo 27.
- Espressif Systems (2026). *Inter-Integrated Circuit (I2C) — ESP-IDF Programming Guide v6.1.1 (ESP32-S3)*. Archivo: `fuentes/ESP_IDF_I2C.html` (**F19**).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tablas 5-7 y 5-10 (pp. 66 y 68).

---

## 8.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Diseñar** la conexión en lado alto del `INA219`, seleccionando alimentación, dirección I2C, rango de bus (`BRNG`) y ganancia del amplificador programable (PGA). Se verifica en las secciones 8.2.1 y 8.2.2 y la pregunta A1.
2. **Dimensionar** la resistencia *shunt* equilibrando resolución, caída de tensión en la ráfaga de radio y disipación. Se verifica con el problema B1 y el caso de estudio 8.5.
3. **Derivar** $\text{Current\_LSB}$, $\text{Cal}$ y $\text{Power\_LSB}$ a partir de las ecuaciones del fabricante, incluida la pérdida del bit `D0` del registro de calibración. Se verifica con los problemas B2 y B3 y la pregunta A2.
4. **Cuantificar** la incertidumbre de la medida antes y después de una calibración de un punto, y los errores introducidos por las corrientes de entrada y el filtro. Se verifica con el problema B4 y la pregunta A3.
5. **Programar** en C un controlador con conversión disparada, comprobación de desbordamiento y modo de bajo consumo, y **seleccionar** el modo de conversión según la dinámica de la carga. Se verifica en la sección 8.3, el problema B5 y las preguntas A4 y A5.

### Alcance técnico

- **Incluye:** arquitectura de medida, registros `0x00` a `0x05`, rangos, calibración, filtrado de entrada, protección, temporización de conversión y de bus, presupuesto de incertidumbre y firmware.
- **No incluye:** la reconstrucción de carga en perfiles dinámicos ni el cálculo de autonomía (Secciones 9.2.4 y 9.2.6), ni la recuperación de un bus bloqueado (Sección 13.3.2).

---

## 8.2 Fundamento físico, matemático y normativo

### 8.2.1 Cadena de medida y conexión en lado alto

El `INA219` intercala una resistencia de muestreo $R_{\text{SHUNT}}$ en serie con el conductor positivo del bus. Mide dos tensiones (**F02**, p. 14, Fig. 19):

$$
V_{\text{SHUNT}} = V_{IN+} - V_{IN-} = I_{\text{SHUNT}}\,R_{\text{SHUNT}}, \qquad V_{\text{BUS}} = V_{IN-} - V_{\text{GND}}
\tag{8.1}
$$

donde:

- $V_{IN+}$ y $V_{IN-}$ son las tensiones en los terminales de entrada, del lado de la fuente y del lado de la carga, en V;
- $V_{\text{SHUNT}}$ es la caída diferencial, en V;
- $I_{\text{SHUNT}}$ es la corriente que atraviesa la resistencia, en A (positiva de `VIN+` a `VIN-`);
- $V_{\text{BUS}}$ es la tensión entregada a la carga, medida en `VIN-`, en V.

La conexión en lado alto conserva la masa de la carga unida a la masa del sistema, cosa que un *shunt* en el retorno no permite, y detecta cortocircuitos de la carga a masa. A cambio, ambos terminales trabajan con una tensión de modo común igual a la del bus, para lo que el dispositivo admite de 0 a 26 V.

**Tabla 8.1 — Parámetros eléctricos de diseño (F02, pp. 2–4; ensayo a $V_S = 3{,}3$ V; límites en negrita de la hoja válidos de $-25$ a $+85$ °C).**

| Parámetro | Valor | Observación |
|---|---|---|
| Alimentación $V_S$ | 3,0 a 5,5 V | Máximo absoluto 6 V |
| Corriente propia activa | 0,7 mA típ.; 1 mA máx. | No incluye el consumo de los *pull-ups* |
| Corriente en *power-down* | 6 $\mu$A típ.; 15 $\mu$A máx. | Recuperación completa en 40 $\mu$s (p. 14) |
| Escalas de bus (`BRNG`) | 16 V o 32 V | Nunca aplicar más de 26 V |
| Escalas de *shunt* | $\pm 40$, $\pm 80$, $\pm 160$, $\pm 320$ mV | PGA $\div 1$, $\div 2$, $\div 4$, $\div 8$ |
| LSB de *shunt* / de bus | 10 $\mu$V / 4 mV | Fijos en todas las escalas |
| *Offset* grado A (máx.) | 100, 125, 150, 200 $\mu$V | Según PGA $\div 1$ a $\div 8$ |
| *Offset* grado B (máx.) | 50, 75, 75, 100 $\mu$V | Mismo orden |
| Deriva de *offset* | 0,1 $\mu$V/°C típ. | Sin máximo |
| Error de medida de corriente, grado A | $\pm 0{,}5$ % máx.; $\pm 1$ % en temperatura | Grado B: $\pm 0{,}3$ % y $\pm 0{,}5$ % |
| Error de ganancia del sensado | $\pm 40$ m% típ.; 1 m%/°C | Valores típicos |
| Corriente de entrada, activo | `VIN+`: 20 $\mu$A; `VIN-`: 20 $\mu$A en paralelo con 320 k$\Omega$ | Típicos |
| Fuga de entrada, *power-down* | $\pm 0{,}5\ \mu$A máx. por terminal | |
| Máximo diferencial en entradas | $\pm 26$ V | Cada terminal entre $-0{,}3$ y $+26$ V |
| `SCL` / `SDA`, máximo absoluto | $V_S + 0{,}3$ V / 6 V | `SCL` no es tolerante con $V_S$ apagada |

La última fila condiciona la gestión de energía: si se corta $V_S$ para ahorrar y los *pull-ups* permanecen energizados, `SCL` supera su máximo absoluto. El fabricante sí declara que puede haber tensión de bus con $V_S$ apagada y viceversa (p. 14), pero eso se refiere a las entradas de medida, no a `SCL`.

### 8.2.2 Rangos, direccionamiento y registro de configuración

El `INA219` admite 16 direcciones mediante `A1` y `A0`, cada uno unido a `GND`, `VS`, `SDA` o `SCL` (**F02**, Tabla 2, p. 10). Con la codificación $a = 0, 1, 2, 3$ para esas cuatro conexiones, la tabla del fabricante equivale a:

$$
\text{Dir} = \mathtt{0x40} + 4\,a_{A1} + a_{A0}
\tag{8.2}
$$

donde $\text{Dir}$ es la dirección de 7 bits y $a_{A1}$, $a_{A0}$ son los códigos de cada pin. El rango resultante es `0x40` a `0x4F`. El estado de los pines se muestrea en cada comunicación y debe estar fijado antes de cualquier actividad.

**Tabla 8.2 — Mapa de registros (F02, Tabla 4, p. 25, y pp. 26–31). Todos son de 16 bits, byte alto primero.**

| Dirección | Registro | Valor tras reinicio | Acceso | Contenido |
|---|---|---|---|---|
| `0x00` | Configuración | `0x399F` | L/E | `RST`[15], `BRNG`[13], `PG`[12:11], `BADC`[10:7], `SADC`[6:3], `MODE`[2:0] |
| `0x01` | Tensión *shunt* | — | L | Complemento a dos, LSB 10 $\mu$V, signo extendido según PGA |
| `0x02` | Tensión de bus | — | L | Dato en [15:3], `CNVR`[1], `OVF`[0], LSB 4 mV |
| `0x03` | Potencia | `0x0000` | L | $\text{Power\_LSB}$ por cuenta |
| `0x04` | Corriente | `0x0000` | L | Complemento a dos, $\text{Current\_LSB}$ por cuenta |
| `0x05` | Calibración | `0x0000` | L/E | Valor en [15:1]; `D0` siempre 0 |

La configuración tras reinicio, `0x399F`, corresponde a `BRNG` = 32 V, PGA $\div 8$ ($\pm 320$ mV), 12 bits en ambos canales y conversión continua de *shunt* y bus. Corriente y potencia leen cero hasta que se programa la calibración (nota 2 de la Tabla 4). Los registros son volátiles: hay que reprogramarlos tras cada pérdida de alimentación (p. 16).

**Tabla 8.3 — Codificación de `MODE` (F02, Tabla 7, p. 27).**

| `MODE`[2:0] | Modo |
|---|---|
| 000 | *Power-down* |
| 001 / 010 / 011 | Disparado: *shunt* / bus / ambos |
| 100 | ADC deshabilitado |
| 101 / 110 / 111 | Continuo: *shunt* / bus / ambos |

Escribir un modo disparado, aunque ya esté programado, lanza una conversión única (p. 14).

### 8.2.3 Dimensionamiento de la resistencia *shunt*

La resistencia queda acotada por arriba por dos desigualdades y por abajo por la resolución:

$$
R_{\text{SHUNT}} \le \min\left(\frac{V_{\text{SHUNT\_MAX}}}{I_{\text{MAX\_EXPECTED}}},\; \frac{\Delta V_{\text{serie}}}{I_{\text{pk}}}\right), \qquad \delta I = \frac{10\ \mu\text{V}}{R_{\text{SHUNT}}}
\tag{8.3}
$$

donde:

- $V_{\text{SHUNT\_MAX}}$ es el fondo de escala del PGA elegido, en V;
- $I_{\text{MAX\_EXPECTED}}$ es la corriente máxima que se quiere medir, en A;
- $\Delta V_{\text{serie}}$ es la caída que el presupuesto del riel admite en la resistencia, en V;
- $I_{\text{pk}}$ es la corriente pico, en A;
- $\delta I$ es la resolución de la medida directa de $V_{\text{SHUNT}}$, en A por cuenta.

La disipación es:

$$
P_{\text{shunt}} = I_{\text{SHUNT}}^2\,R_{\text{SHUNT}}
\tag{8.4}
$$

donde $P_{\text{shunt}}$ es la potencia disipada, en W; la potencia nominal comercial debe exceder con margen el valor de peor caso, incluido el cortocircuito si la fuente lo puede sostener.

**Tabla 8.4 — Alternativas de *shunt* para medir hasta 500 mA, evaluadas a 340 mA de pico (cálculo con la Ec. (8.3) y la Ec. (8.4)).**

| $R_{\text{SHUNT}}$ | PGA mínimo | Fondo de escala | $\delta I$ | Caída a 340 mA | Disipación a 340 mA | Equivalente de 100 $\mu$V de *offset* |
|---|---|---|---|---|---|---|
| 0,05 $\Omega$ | $\div 1$ | 0,80 A | 200 $\mu$A | 17 mV | 5,8 mW | 2,0 mA |
| 0,1 $\Omega$ | $\div 2$ | 0,80 A | 100 $\mu$A | 34 mV | 11,6 mW | 1,0 mA |
| 0,5 $\Omega$ | $\div 8$ | 0,64 A | 20 $\mu$A | 170 mV | 57,8 mW | 0,2 mA |
| 1,0 $\Omega$ | $\div 8$ | 0,32 A (satura) | 10 $\mu$A | 340 mV | 115,6 mW | 0,1 mA |

Insertado después del regulador de 3,3 V, el *shunt* resta tensión al SoC. Con la salida de peor caso de 3,153 V calculada en la Sección 7.2.2, Ec. (7.1), 0,1 $\Omega$ dejan 3,119 V a 340 mA; 0,5 $\Omega$ dejarían 2,983 V, por debajo de los 3,0 V mínimos del SoC. Antes del regulador la caída se descuenta de la entrada mínima, y la corriente medida incluye la de masa del LDO.

### 8.2.4 Motor de calibración: ecuaciones del fabricante

**F02** (pp. 17–18) establece el procedimiento. Primero la corriente máxima medible (Ec. 1 del fabricante):

$$
I_{\text{MAX\_POSSIBLE}} = \frac{V_{\text{SHUNT\_MAX}}}{R_{\text{SHUNT}}}
\tag{8.5}
$$

Segundo, el intervalo para el LSB de corriente (Ecs. 2 y 3 del fabricante), del que se elige un valor redondo próximo al mínimo:

$$
\frac{I_{\text{MAX\_EXPECTED}}}{32767} < \text{Current\_LSB} < \frac{I_{\text{MAX\_EXPECTED}}}{4096}
\tag{8.6}
$$

Tercero, el registro de calibración y el LSB de potencia (Ecs. 4 y 5):

$$
\text{Cal} = \operatorname{trunc}\left[\frac{0{,}04096}{\text{Current\_LSB}\cdot R_{\text{SHUNT}}}\right], \qquad \text{Power\_LSB} = 20\,\text{Current\_LSB}
\tag{8.7}
$$

donde:

- $\text{Current\_LSB}$ es la corriente representada por una cuenta del registro `0x04`, en A;
- $\text{Cal}$ es el entero sin dimensión cargado en `0x05`;
- $0{,}04096$ es la constante interna del dispositivo, que absorbe las unidades de la expresión;
- $\text{Power\_LSB}$ es la potencia representada por una cuenta del registro `0x03`, en W.

El hardware calcula (**F02**, p. 30), con $N_{\text{sh}}$, $N_{\text{bus}}$, $N_I$ y $N_P$ las cuentas de *shunt*, bus (ya desplazada), corriente y potencia:

$$
N_I = \frac{N_{\text{sh}}\cdot \text{Cal}}{4096}, \qquad N_P = \frac{N_I \cdot N_{\text{bus}}}{5000}
\tag{8.8}
$$

La hoja técnica no declara la regla de redondeo de estas divisiones: [VERIFICAR EN DATASHEET: redondeo o truncamiento interno de los registros de corriente y potencia del `INA219`].

Las dos relaciones permiten comprobar la coherencia. Sustituyendo $N_{\text{sh}} = I\,R_{\text{SHUNT}} / 10\ \mu\text{V}$ en la primera, el LSB **efectivo** que resulta del entero realmente almacenado es:

$$
\text{Current\_LSB}_{\text{ef}} = \frac{0{,}04096}{\text{Cal}_{\text{reg}}\cdot R_{\text{SHUNT}}}
\tag{8.9}
$$

donde $\text{Cal}_{\text{reg}}$ es el valor leído del registro. La p. 31 advierte que el bit `D0` no se usa y que no es posible escribir en él un 1: un $\text{Cal}$ impar queda almacenado como el par inferior. El Ejemplo 2 del propio fabricante calcula $\text{Cal} = 4311$, que el registro convertiría en 4310; con $R_{\text{SHUNT}} = 5\ \Omega$ el LSB efectivo pasa de 1,9000 a 1,9007 $\mu$A. El efecto es pequeño (0,04 %). Cuando $\text{Cal}$ procede del cálculo teórico y la resistencia se supone exacta, el firmware debe convertir con la Ec. (8.9) sobre el valor leído; el caso de una corrección de sistema es distinto y se trata tras la Ec. (8.10).

El desbordamiento se evalúa con $\text{Current\_LSB} \times 32767$ frente a $I_{\text{MAX\_POSSIBLE}}$ (Ecs. 6 y 7 del fabricante): la corriente útil es la menor de ambas. El indicador `OVF` señala que los cálculos de corriente o potencia están fuera de rango y pueden carecer de sentido (p. 30).

Para una calibración de sistema de un punto, la Ec. 9 del fabricante corrige el registro con un instrumento de referencia:

$$
\text{Cal}_{\text{corr}} = \operatorname{trunc}\left[\frac{\text{Cal}\cdot I_{\text{ref}}}{I_{\text{INA}}}\right]
\tag{8.10}
$$

donde $I_{\text{ref}}$ es la corriente medida por el patrón e $I_{\text{INA}}$ la informada por el `INA219` en el mismo instante, ambas en A. Es una corrección multiplicativa: no elimina el *offset*, que debe medirse con la carga desconectada y restarse en firmware. Como $N_I$ ya incorpora el factor $\text{Cal}/4096$ de la Ec. (8.8), tras escribir $\text{Cal}_{\text{corr}}$ las cuentas se siguen multiplicando por el $\text{Current\_LSB}$ **nominal**. Aplicar entonces la Ec. (8.9) con la resistencia nominal desharía la corrección.

### 8.2.5 Corrientes de entrada y filtro

El terminal `VIN-` se conecta al nodo de la carga y la corriente que absorbe procede del lado de la fuente **a través** de la resistencia *shunt*. Interpretando la especificación de la p. 3 como una fuente de 20 $\mu$A en paralelo con 320 k$\Omega$ a masa, a 3,3 V:

$$
I_{IN-} \approx 20\ \mu\text{A} + \frac{V_{\text{BUS}}}{320\ \text{k}\Omega} = 30{,}3\ \mu\text{A}
\tag{8.11}
$$

donde $I_{IN-}$ es la corriente típica del terminal negativo, en A. Este modelo es una lectura de ingeniería de un dato típico. Su consecuencia es que una carga nula se mide como unos 30 $\mu$A, casi cuatro veces el consumo de sueño profundo del SoC (7 a 8 $\mu$A; **F07**, Tabla 5-10).

La hoja propone un filtro con dos resistencias serie de 10 $\Omega$ y un condensador diferencial cerámico de 0,1 a 1,0 $\mu$F (p. 15, Fig. 20). Su frecuencia de corte es:

$$
f_c = \frac{1}{2\pi \cdot 2 R_{\text{FILTER}} \cdot C_{\text{FILTER}}}
\tag{8.12}
$$

donde $f_c$ es la frecuencia a $-3$ dB, en Hz; $R_{\text{FILTER}}$ cada resistencia serie, en $\Omega$; y $C_{\text{FILTER}}$ el condensador diferencial, en F. Resulta 79,6 kHz con 0,1 $\mu$F y 7,96 kHz con 1,0 $\mu$F.

El ADC delta-sigma muestrea a 500 kHz con tolerancia de $\pm 30$ %; el fabricante indica que el filtrado de entrada solo es necesario ante transitorios en armónicos exactos de esa frecuencia, por encima de 1 MHz, y recomienda la menor resistencia posible. Los 10 $\Omega$ cumplen una segunda función: en ensayos del fabricante protegen las entradas frente a fallos por $dV/dt$ excesivo, típicos de un cortocircuito franco sin electrolíticos que amortigüen (p. 16).

La p. 16 afirma que esas resistencias no tienen efecto significativo en la exactitud. Con el modelo de la Ec. (8.11), la asimetría de corrientes produce una tensión diferencial de $(30{,}3 - 20)\ \mu\text{A} \times 10\ \Omega = 103\ \mu\text{V}$, es decir unas 10 cuentas, equivalentes a 1,0 mA sobre 0,1 $\Omega$. La afirmación es razonable para *shunts* de miliohmios que miden amperios, pero **debe medirse** cuando se buscan resoluciones de miliamperio. El ajuste de cero en banco lo absorbe junto con el *offset*.

Las protecciones de sobretensión se completan con la advertencia de la p. 16: al retirar un cortocircuito, la reactancia inductiva puede superar los 26 V; se combate con supresores de tipo zéner y capacidad de almacenamiento.

### 8.2.6 Conversión, ancho de banda y tiempo de bus

**Tabla 8.5 — Ajustes de ADC, idénticos para `BADC` y `SADC` (F02, Tabla 6, p. 27, y p. 3).**

| Código [3:0] | Resolución o muestras | Tiempo de conversión (Tabla 6) | Máximo (p. 3) |
|---|---|---|---|
| 0x0 | 9 bits | 84 $\mu$s | 93 $\mu$s |
| 0x1 | 10 bits | 148 $\mu$s | 163 $\mu$s |
| 0x2 | 11 bits | 276 $\mu$s | 304 $\mu$s |
| 0x3 | 12 bits | 532 $\mu$s | 586 $\mu$s |
| 0x9 | 2 muestras | 1,06 ms | — |
| 0xA | 4 muestras | 2,13 ms | — |
| 0xB | 8 muestras | 4,26 ms | — |
| 0xC | 16 muestras | 8,51 ms | — |
| 0xD | 32 muestras | 17,02 ms | — |
| 0xE | 64 muestras | 34,05 ms | — |
| 0xF | 128 muestras | 68,10 ms | — |

En modo continuo de ambos canales se convierte primero el *shunt* y después el bus (p. 14), así que el periodo entre dos lecturas de corriente es:

$$
T_{\text{conv}} = t_{\text{sh}} + t_{\text{bus}}, \qquad f_{\text{ciego}} = \frac{t_{\text{bus}}}{t_{\text{sh}} + t_{\text{bus}}}
\tag{8.13}
$$

donde $t_{\text{sh}}$ y $t_{\text{bus}}$ son los tiempos de conversión de cada canal, en s, y $f_{\text{ciego}}$ la fracción del tiempo en la que el canal de corriente no observa la carga, adimensional. Con 12 bits en ambos, $T_{\text{conv}} = 1{,}064$ ms típico (1,172 ms máximo) y $f_{\text{ciego}} = 0{,}5$. Con 128 muestras en ambos, 136,2 ms; la p. 15 señala que pueden transcurrir hasta 68 ms entre el muestreo de corriente y el de tensión, por lo que su producto no es una potencia instantánea. El modo continuo solo de *shunt* (101) elimina el intervalo ciego a cambio de no actualizar la tensión de bus. Si el cálculo de potencia usa entonces la última tensión convertida: [VERIFICAR EN DATASHEET: valor de bus empleado por el registro de potencia en modo de solo *shunt*].

Como modelo de ancho de banda se supone que cada conversión promedia uniformemente la señal durante su duración $t_{\text{sh}}$:

$$
|H(f)| = \left|\frac{\sin(\pi f\,t_{\text{sh}})}{\pi f\,t_{\text{sh}}}\right|
\tag{8.14}
$$

donde $|H(f)|$ es la ganancia relativa a una componente de frecuencia $f$, en Hz. Es una idealización: **F02** muestra una respuesta en frecuencia (Fig. 1, p. 6) sin dar su expresión analítica. El primer nulo está en $1/t_{\text{sh}}$: 1,88 kHz a 12 bits y 14,7 Hz con 128 muestras.

El bus también limita. Escribir el puntero y leer 2 bytes con condición de inicio repetida requiere 45 pulsos de reloj para los cinco bytes (dirección, puntero, dirección y dos datos, cada uno con su bit de reconocimiento):

$$
t_{\text{I2C}} \approx \frac{N_{\text{clk}}}{f_{\text{SCL}}}
\tag{8.15}
$$

donde $t_{\text{I2C}}$ es el tiempo mínimo de la transacción, en s, $N_{\text{clk}}$ el número de pulsos y $f_{\text{SCL}}$ la frecuencia de reloj, en Hz. A 400 kHz son 112,5 $\mu$s; a 100 kHz, 450 $\mu$s, sin contar condiciones de inicio y parada ni la latencia del controlador de software. Si se relee el mismo registro, el puntero se conserva (p. 10) y bastan 27 pulsos. El `INA219` admite modo rápido hasta 400 kHz y modo de alta velocidad hasta 3,4 MHz; el controlador del ESP32-S3 se usa aquí a 400 kHz (Sección 10.2.1). Además, su interfaz se reinicia si `SCL` o `SDA` permanecen en bajo más de 28 ms (35 ms máximo; nota 6, p. 4).

---

## 8.3 Implementación práctica paso a paso

### 8.3.1 Conexión de hardware

1. **Alimentación:** `VS` al riel de 3,3 V con 0,1 $\mu$F cerámico lo más cerca posible de `VS` y `GND` (p. 9). El ejemplo de la Fig. 23 añade 10 $\mu$F.
2. **Posición de `VS`:** tomada **aguas arriba** del *shunt*, el consumo propio del monitor (hasta 1 mA) no se mide como carga; tomada aguas abajo, sí. Debe decidirse y documentarse.
3. **Shunt:** resistencia de cuatro terminales o huella con tomas de sensado separadas, de modo que el cobre de potencia no sume resistencia a la medida (regla de ingeniería; 1 m$\Omega$ de pista es un 1 % de 0,1 $\Omega$).
4. **Filtro:** huellas para dos resistencias de 10 $\Omega$ y el condensador diferencial; **F02** sugiere montar 0 $\Omega$ si no se sabe si se necesita filtrar (p. 9). Si existe riesgo de cortocircuito franco, montar los 10 $\Omega$.
5. **Dirección:** `A1` y `A0` a `GND` para `0x40`.
6. **Bus:** `SDA` y `SCL` con resistencias de *pull-up* a un riel que no quede por encima de $V_S$; el dimensionamiento se trata en la Sección 13.2.1.
7. **Puente de derivación:** un camino de baja resistencia seleccionable en paralelo con el *shunt* permite medir el reposo con un instrumento externo sin la influencia del monitor.

### 8.3.2 Protocolo de verificación y calibración

1. Con la carga desconectada y el bus energizado, registrar 64 lecturas de `0x01`; su media es el cero del sistema (incluye *offset* y corrientes de entrada) y su desviación típica, el ruido.
2. Conectar una carga estable cercana a la corriente de interés, en serie con un patrón de incertidumbre conocida.
3. Calcular $\text{Cal}_{\text{corr}}$ con la Ec. (8.10) usando las lecturas ya corregidas de cero; escribirlo, releerlo y conservar el LSB nominal para la conversión.
4. Verificar en un segundo punto (por ejemplo, 25 % del primero) sin ajustar; aceptación según el presupuesto de la sección 8.5.
5. Guardar por unidad: cero, $\text{Cal}_{\text{reg}}$, temperatura y fecha.
6. Reprogramar `0x00` y `0x05` en cada arranque y comprobar por lectura.

### 8.3.3 Controlador en C sobre `i2c_master`

El módulo usa el controlador orientado a bus de ESP-IDF (**F19**): `i2c_master_bus_add_device()`, `i2c_master_transmit()` e `i2c_master_transmit_receive()`.

**Suposiciones y modos de fallo:**

- El bus ya está creado por el llamador; dirección `0x40`; *shunt* de 0,1 $\Omega$; 16 V y PGA $\div 2$.
- El llamador entrega el par $\text{Cal}$ y LSB de conversión: 20480 y 20000 nA sin calibrar; $\text{Cal}_{\text{corr}}$ y los mismos 20000 nA tras la corrección de sistema.
- Cada adquisición es disparada y termina cuando `CNVR` vale 1. La p. 15 y la p. 30 describen condiciones distintas de borrado de `CNVR` (véase 8.3.5); el controlador evita depender de ellas porque reescribe el modo antes de cada medida y lee la potencia al final.
- El retardo `vTaskDelay()` tiene la granularidad del *tick* de FreeRTOS; la espera real puede ser mayor que la conversión.
- La función no es reentrante respecto del mismo dispositivo; si varias tareas la usan, debe protegerse con exclusión mutua.
- Un reinicio del monitor sin reinicio del SoC borra la calibración: se detecta releyendo `0x05` antes de cada medida.
- El código no se ha compilado contra ESP-IDF; la sintaxis solo se revisó con cabeceras sustitutas.

```c
/* Controlador INA219 con conversion disparada (Capitulo 8).
 * Fuentes: F02 (SBOS448F, pp. 14-18 y 25-31) y F19 (i2c_master).
 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "driver/i2c_master.h"
#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define INA219_ADDR               0x40
#define INA219_REG_CONFIG         0x00
#define INA219_REG_SHUNT          0x01
#define INA219_REG_BUS            0x02
#define INA219_REG_POWER          0x03
#define INA219_REG_CURRENT        0x04
#define INA219_REG_CALIB          0x05

/* BRNG=0 (16 V), PG=01 (+/-80 mV), BADC=SADC=0011 (12 bits) */
#define INA219_CFG_BASE           0x0998U
#define INA219_MODE_POWER_DOWN    0x0000U
#define INA219_MODE_TRIG_BOTH     0x0003U

#define INA219_BUS_CNVR           (1U << 1)
#define INA219_BUS_OVF            (1U << 0)
#define INA219_SHUNT_LIMIT        8000     /* 80 mV / 10 uV */

#define INA219_XFER_TIMEOUT_MS    20
#define INA219_POLL_LIMIT         5

typedef struct {
    i2c_master_dev_handle_t dev;
    uint16_t cal_reg;       /* Valor efectivo: D0 siempre 0 */
    uint32_t lsb_na;        /* LSB de conversion, nA (20000 en este diseno) */
    int32_t  zero_ua;       /* Cero medido en banco, uA */
} ina219_t;

typedef struct {
    int32_t  shunt_uv;
    uint32_t bus_mv;
    int32_t  current_ua;
    uint64_t power_uw;
} ina219_sample_t;

static esp_err_t ina_write(const ina219_t *s, uint8_t reg, uint16_t value)
{
    const uint8_t tx[3] = { reg, (uint8_t)(value >> 8), (uint8_t)(value & 0xFFU) };
    return i2c_master_transmit(s->dev, tx, sizeof(tx), INA219_XFER_TIMEOUT_MS);
}

static esp_err_t ina_read(const ina219_t *s, uint8_t reg, uint16_t *value)
{
    uint8_t rx[2] = { 0U, 0U };
    esp_err_t err = i2c_master_transmit_receive(s->dev, &reg, 1, rx, sizeof(rx),
                                                INA219_XFER_TIMEOUT_MS);
    if (err == ESP_OK) {
        *value = (uint16_t)(((uint16_t)rx[0] << 8) | rx[1]);
    }
    return err;
}

static esp_err_t ina_load_calibration(ina219_t *s, uint16_t cal)
{
    const uint16_t wanted = (uint16_t)(cal & 0xFFFEU);
    uint16_t readback = 0U;
    if (wanted == 0U) {
        return ESP_ERR_INVALID_ARG;
    }
    esp_err_t err = ina_write(s, INA219_REG_CALIB, wanted);
    if (err == ESP_OK) {
        err = ina_read(s, INA219_REG_CALIB, &readback);
    }
    if (err != ESP_OK) {
        return err;
    }
    if (readback != wanted) {
        return ESP_ERR_INVALID_STATE;
    }
    s->cal_reg = readback;
    return ESP_OK;
}

esp_err_t ina219_init(i2c_master_bus_handle_t bus, ina219_t *s, uint16_t cal,
                      uint32_t lsb_na, int32_t zero_ua)
{
    if ((s == NULL) || (bus == NULL) || (lsb_na == 0U)) {
        return ESP_ERR_INVALID_ARG;
    }
    const i2c_device_config_t cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = INA219_ADDR,
        .scl_speed_hz = 400000,
    };
    esp_err_t err = i2c_master_bus_add_device(bus, &cfg, &s->dev);
    if (err != ESP_OK) {
        return err;
    }
    s->lsb_na = lsb_na;
    s->zero_ua = zero_ua;
    err = ina_write(s, INA219_REG_CONFIG, INA219_CFG_BASE | INA219_MODE_POWER_DOWN);
    if (err == ESP_OK) {
        err = ina_load_calibration(s, cal);
    }
    return err;
}

esp_err_t ina219_measure(ina219_t *s, ina219_sample_t *out)
{
    uint16_t cal = 0U, bus = 0U, shunt = 0U, cur = 0U, pwr = 0U;
    if ((s == NULL) || (out == NULL)) {
        return ESP_ERR_INVALID_ARG;
    }
    esp_err_t err = ina_read(s, INA219_REG_CALIB, &cal);
    if (err != ESP_OK) {
        return err;
    }
    if (cal != s->cal_reg) {           /* El monitor se reinicio por su cuenta */
        err = ina_load_calibration(s, s->cal_reg);
        if (err != ESP_OK) {
            return err;
        }
    }
    err = ina_write(s, INA219_REG_CONFIG, INA219_CFG_BASE | INA219_MODE_TRIG_BOTH);
    if (err != ESP_OK) {
        return err;
    }
    bool ready = false;
    for (int i = 0; (i < INA219_POLL_LIMIT) && !ready; ++i) {
        vTaskDelay(pdMS_TO_TICKS(2) + 1);  /* >= 1.172 ms maximos */
        err = ina_read(s, INA219_REG_BUS, &bus);
        if (err != ESP_OK) {
            return err;
        }
        ready = (bus & INA219_BUS_CNVR) != 0U;
    }
    if (!ready) {
        return ESP_ERR_TIMEOUT;
    }
    err = ina_read(s, INA219_REG_SHUNT, &shunt);
    if (err == ESP_OK) {
        err = ina_read(s, INA219_REG_CURRENT, &cur);
    }
    if (err == ESP_OK) {
        err = ina_read(s, INA219_REG_POWER, &pwr);  /* Borra CNVR (p. 30) */
    }
    if (err != ESP_OK) {
        return err;
    }
    const int16_t sh = (int16_t)shunt;
    if (((bus & INA219_BUS_OVF) != 0U) ||
        (sh >= INA219_SHUNT_LIMIT) || (sh <= -INA219_SHUNT_LIMIT)) {
        return ESP_ERR_INVALID_STATE;  /* Saturacion: dato no utilizable */
    }
    out->shunt_uv = (int32_t)sh * 10;
    out->bus_mv = (uint32_t)(bus >> 3) * 4U;
    out->current_ua = (int32_t)(((int64_t)(int16_t)cur * s->lsb_na) / 1000) - s->zero_ua;
    /* Power_LSB = 20 * Current_LSB; incluye el cero no corregido */
    out->power_uw = ((uint64_t)pwr * 20ULL * s->lsb_na) / 1000ULL;
    return ESP_OK;
}

/* Reposo: 6 uA tipicos (F02). Recuperacion posterior: 40 us. */
esp_err_t ina219_power_down(const ina219_t *s)
{
    return ina_write(s, INA219_REG_CONFIG, INA219_CFG_BASE | INA219_MODE_POWER_DOWN);
}
```

La potencia del registro `0x03` se obtiene de la corriente sin restar el cero. Si el cero es relevante, conviene calcular la potencia en firmware como producto de la corriente corregida por la tensión de bus.

### 8.3.4 Modelo reproducible de registros

El script reproduce el ejemplo de configuración, medida y cálculo del fabricante (Tabla 3, p. 24), sus dos ejemplos de calibración y los valores de diseño del capítulo.

```python
"""Capitulo 8: modelo entero del INA219 segun SBOS448F."""
import math

def cal_reg(lsb_a, r_ohm):
    return int(0.04096 / (lsb_a * r_ohm) + 1e-9)

def corriente(n_sh, cal):
    return n_sh * cal // 4096

def potencia(n_i, n_bus):
    return n_i * n_bus // 5000

def lsb_ef(cal, r_ohm):
    return 0.04096 / ((cal & ~1) * r_ohm)

# Tabla 3 (p. 24): 10 A, 2 mohm, VBUS 11.98 V
assert cal_reg(1e-3, 0.002) == 20480 == 0x5000
n_i = corriente(0x07D0, 20480)
n_bus = 0x5D98 >> 3
n_p = potencia(n_i, n_bus)
assert (n_i, n_bus, n_p) == (10000, 2995, 5990)
assert abs(n_p * 20e-3 - 119.8) < 1e-9 and 0x019F >> 13 & 1 == 0

# Ejemplos 1 y 2 (pp. 17-21)
assert cal_reg(20e-6, 0.5) == 4096
assert cal_reg(1.9e-6, 5.0) == 4311
assert abs(lsb_ef(4311, 5.0) * 1e6 - 1.9007) < 1e-4
assert round(0.6 / 4096 * 1e6, 3) == 146.484 and round(0.6 / 4095 * 1e6, 2) == 146.52

# Direcciones, Ec. (8.2)
assert 0x40 + 4 * 1 + 0 == 0x44 and 0x40 + 4 * 3 + 3 == 0x4F

# Configuracion del capitulo
base = (0 << 13) | (0b01 << 11) | (0b0011 << 7) | (0b0011 << 3)
assert base == 0x0998 and base | 0b111 == 0x099F

# Diseno: R = 0.1 ohm, Current_LSB = 20 uA, 340 mA, 3.119 V
cal = cal_reg(20e-6, 0.1)
n_sh = round(0.340 * 0.1 / 10e-6)
n_i = corriente(n_sh, cal)
n_bus = round(3.119 / 4e-3)
n_p = potencia(n_i, n_bus)
assert (cal, n_sh, n_i, n_bus, n_p) == (20480, 3400, 17000, 780, 2652)
assert (n_bus << 3) | 0b10 == 0x1862
assert abs(n_p * 400e-6 - 1.0608) < 1e-9

# Entradas, filtro, temporizacion
i_inm = 20e-6 + 3.3 / 320e3
assert round(i_inm * 1e6, 1) == 30.3
assert round((i_inm - 20e-6) * 10 * 1e6) == 103
assert [round(1 / (2 * math.pi * 20 * c)) for c in (0.1e-6, 1e-6)] == [79577, 7958]
assert round(1 / 532e-6 / 1e3, 2) == 1.88 and round(1 / 68.1e-3, 1) == 14.7
assert abs(45 / 400e3 - 112.5e-6) < 1e-12 and abs(45 / 100e3 - 450e-6) < 1e-12
print(f"Cal={cal} N_I={n_i} N_P={n_p} P={n_p*400e-6:.4f} W")
```

### 8.3.5 Erratas y discrepancias detectadas en las fuentes

1. **F02, pp. 17 y 20:** el LSB máximo se define dividiendo entre 4096, pero los resultados impresos (146,520 $\mu$A y 14,652 $\mu$A) corresponden a dividir entre 4095; los correctos son 146,484 $\mu$A y 14,648 $\mu$A. No altera el LSB elegido.
2. **F02, p. 15 frente a p. 30:** las condiciones de borrado de `CNVR` difieren. La p. 15 cita la lectura de un «registro de estado» y el disparo mediante un «pin Convert», elementos ausentes del mapa de registros y de los terminales; la p. 30 indica escritura de un modo nuevo o lectura del registro de potencia.
3. **F02, pp. 20 y 31:** el $\text{Cal} = 4311$ del Ejemplo 2 no puede almacenarse porque `D0` es siempre 0.
4. **F02, pp. 6–7:** los ejes de las Figuras 2 y 4 rotulan el *offset* en mV y los de las Figuras 9 y 11 la corriente de apagado en mA, incompatibles en magnitud con los microvoltios y microamperios de las tablas de las pp. 3–4.

---

## 8.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 8.6 — Decisiones de diseño.**

| Decisión | Opción A | Opción B | Criterio |
|---|---|---|---|
| Posición del *shunt* | Antes del regulador: mide el consumo total desde la batería | Después: mide la carga de 3,3 V | Para presupuesto de batería, A; para diagnóstico del SoC, B, con caída verificada |
| Alimentación `VS` | Aguas arriba del *shunt* | Aguas abajo | Arriba excluye el consumo del monitor de la lectura; el presupuesto debe sumarlo aparte |
| Grado | A | B | B reduce a la mitad o menos el *offset* máximo en las escalas bajas |
| Modo | Disparado y *power-down* entre medidas | Continuo | Disparado en nodos de batería; continuo solo de *shunt* en banco o durante ventanas de radio |
| Promediado | 12 bits sin promediar | 128 muestras | Poco promedio para ver ráfagas; mucho para cargas estables |
| Filtro | 0 $\Omega$ | 10 $\Omega$ más condensador | Montar 10 $\Omega$ si hay riesgo de $dV/dt$; calibrar el cero después |

**Tabla 8.7 — Modos de fallo.**

| Modo de fallo | Causa raíz | Síntoma | Mitigación verificable |
|---|---|---|---|
| Corriente y potencia siempre cero | Registro `0x05` sin programar o monitor reiniciado | `0x01` varía y `0x04` no | Releer calibración antes de medir |
| Corriente saturada y plausible | PGA insuficiente o desbordamiento | Valor fijo en el fondo de escala; `OVF` | Rechazar $\lvert N_{\text{sh}}\rvert$ en el límite y `OVF = 1` |
| Error de escala | Resistencia de pistas en el sensado | Sesgo proporcional | Tomas de Kelvin; calibración de un punto |
| Lectura de reposo de decenas de microamperios | Corriente de `VIN-` a través del *shunt* | Cero distinto de cero sin carga | No usar el monitor para sueño profundo; restar cero |
| *Brownout* al insertar el monitor | Caída en *shunt* sobre el riel de 3,3 V | Reinicios en transmisión | Ec. (8.3) con presupuesto de las Ecs. (7.1)–(7.3) |
| Daño de entradas | Cortocircuito franco o retroceso inductivo | Lecturas erráticas permanentes | Resistencias de 10 $\Omega$, supresor y capacidad |
| Potencia incoherente | Corriente y tensión muestreadas con hasta 68 ms de diferencia | Picos de potencia imposibles | Menos promediado; no multiplicar muestras no simultáneas en cargas pulsadas |
| Bus bloqueado | Esclavo desincronizado | Tiempos de espera | Límite de espera finito y Sección 13.3.2 |
| Consumo oculto | Monitor en modo continuo durante el sueño | Autonomía reducida en dos órdenes de magnitud | `ina219_power_down()` antes de dormir |

---

## 8.5 Caso de estudio cuantitativo: instrumentación del riel de 3,3 V de un nodo con Wi-Fi

### Planteamiento del problema

Se instrumenta el riel de 3,3 V de un nodo ESP32-S3 para registrar, en producción, la corriente de recepción (88 mA) y los picos de transmisión (340 mA), con capacidad de ver hasta 500 mA, el mínimo de la fuente exigido en la Sección 7.2.6. Salida de peor caso del regulador: 3,153 V; piso del riel: 3,05 V. **Supuestos declarados:** *shunt* de tolerancia $\pm 1$ % y coeficiente térmico de 100 ppm/°C; excursión térmica de 35 K; `INA219` grado A; patrón de calibración con $\pm 0{,}1$ %.

### Resolución paso a paso

#### Paso 1 — Resistencia y rango

La caída admisible es $3{,}153 - 3{,}05 = 103$ mV, de la que se reservan 53 mV para pistas y conectores, quedando $\Delta V_{\text{serie}} = 50$ mV. La Ec. (8.3) da $R_{\text{SHUNT}} \le 50\ \text{mV}/0{,}5\ \text{A} = 0{,}1\ \Omega$ y $V_{\text{SHUNT\_MAX}} = 80$ mV (PGA $\div 2$). La Ec. (8.5) resulta en 0,8 A. A 340 mA el riel queda en 3,119 V y la resistencia disipa 11,6 mW; a 500 mA, 25 mW y 3,103 V.

#### Paso 2 — Calibración

Con $I_{\text{MAX\_EXPECTED}} = 0{,}5$ A la Ec. (8.6) permite entre 15,26 y 122,1 $\mu$A. Se elige 20 $\mu$A: $\text{Cal} = 20480$ (`0x5000`), par; $\text{Power\_LSB} = 400\ \mu$W. El registro de corriente alcanza $32767 \times 20\ \mu\text{A} = 0{,}655$ A, menor que 0,8 A: la corriente útil antes de desbordar es 0,655 A, suficiente.

#### Paso 3 — Registros esperados a 340 mA

$N_{\text{sh}} = 3400$; $N_I = 3400 \times 20480 / 4096 = 17000$, es decir 340,00 mA; con 3,119 V, $N_{\text{bus}} = 780$ y el registro `0x02` leído con `CNVR` activo es `0x1862`; $N_P = 17000 \times 780 / 5000 = 2652$, equivalente a 1,0608 W.

#### Paso 4 — Incertidumbre sin calibrar

Se tratan los límites como distribuciones rectangulares independientes, de modo que cada semiamplitud $a_k$ aporta $a_k/\sqrt{3}$, y se expande con $k = 2$ (convención de propagación supuesta; [VERIFICAR EN FUENTE: guía GUM para la distribución asignada a límites de especificación]):

$$
U_{95} = 2\sqrt{\sum_k \left(\frac{a_k}{\sqrt{3}}\right)^2}
\tag{8.16}
$$

donde $a_k$ es la semiamplitud de la contribución $k$, en A, y $U_{95}$ la incertidumbre expandida, en A. Contribuciones: *offset* $125\ \mu\text{V}/R_{\text{SHUNT}} = 1{,}25$ mA; error de medida en temperatura 1 % de la lectura; tolerancia de la resistencia 1 %; coeficiente térmico 0,35 %; cuantificación de media cuenta, 0,05 mA. Sumar el error de medida del fabricante y el *offset* puede contar dos veces parte del segundo; es una elección conservadora.

#### Paso 5 — Tras calibración de un punto y ajuste de cero

La calibración elimina tolerancia, ganancia inicial y *offset* a la temperatura de ajuste. Quedan: deriva de *offset* ($0{,}1\ \mu\text{V/°C} \times 35 / 0{,}1\ \Omega = 35\ \mu$A, típica), deriva de ganancia (0,035 %, típica), coeficiente de la resistencia (0,35 %), patrón (0,1 %) y cuantificación. Como dos de ellas son valores típicos, el resultado no es una cota garantizada.

**Tabla 8.8 — Incertidumbre expandida de la corriente.**

| Corriente | Sin calibrar | Sin calibrar, relativa | Calibrado | Calibrado, relativa |
|---|---|---|---|---|
| 340 mA | 5,90 mA | 1,74 % | 1,44 mA | 0,42 % |
| 88 mA | 2,07 mA | 2,35 % | 0,38 mA | 0,43 % |
| 1 mA | 1,44 mA | 144 % | 0,07 mA | 7,1 % |

Un ejemplo de ajuste: si el patrón indica 340,0 mA y el monitor 343,6 mA, la Ec. (8.10) entrega $\text{Cal}_{\text{corr}} = 20265$, que el registro almacena como 20264. La conversión posterior sigue usando 20 $\mu$A por cuenta, y la lectura vuelve al valor del patrón con un residuo inferior a 0,03 mA. La trampa consiste en recalcular el LSB con la Ec. (8.9) y la resistencia nominal: daría 20,213 $\mu$A y reintroduciría el error recién corregido. Esa cifra indica, en cambio, que el conjunto se comporta como si la resistencia efectiva difiriese en torno a un 1 % de la nominal. En producción, la función `ina219_init()` recibe por tanto $\text{Cal} = 20265$ y `lsb_na = 20000`, y la relectura de `0x05` queda como control de integridad.

#### Paso 6 — Reposo y dictamen

En sueño profundo, 8,35 $\mu$A sobre 0,1 $\Omega$ producen 0,835 $\mu$V, 0,08 cuentas, muy por debajo del *offset* y de la corriente de `VIN-`. El monitor **no puede** medir el reposo con este *shunt*. La relación entre 340 mA y 8,35 $\mu$A es de unas 40 700 veces, frente a 8000 cuentas disponibles en la escala elegida. El diseño se aprueba para radio y actividad; el reposo se verifica con instrumento externo en el puente de derivación.

### Script reproducible del caso de estudio

```python
"""Caso de estudio 8.5: shunt, calibracion e incertidumbre."""
import math

R, I_MAX = 0.1, 0.5
dv = 0.050
assert abs(dv / I_MAX - R) < 1e-12
assert round(0.08 / R, 3) == 0.8
assert [round(I_MAX / n * 1e6, 2) for n in (32767, 4096)] == [15.26, 122.07]
lsb = 20e-6
cal = int(0.04096 / (lsb * R) + 1e-9)
assert cal == 20480 and abs(32767 * lsb - 0.65534) < 1e-9
assert round(3.153 - 0.340 * R, 3) == 3.119 and round(3.153 - 0.5 * R, 3) == 3.103
assert round(0.340**2 * R * 1e3, 1) == 11.6 and round(0.5**2 * R * 1e3, 1) == 25.0

def u95(semis):
    return 2 * math.sqrt(sum((a / math.sqrt(3))**2 for a in semis))

def crudo(i):
    return u95([125e-6 / R, 0.01 * i, 0.01 * i, 0.0035 * i, 10e-6 / R / 2])

def calibrado(i):
    return u95([0.1e-6 * 35 / R, 0.00035 * i, 0.0035 * i, 0.001 * i, 10e-6 / R / 2])

res = [(round(crudo(i) * 1e3, 2), round(calibrado(i) * 1e3, 2)) for i in (0.340, 0.088, 0.001)]
assert res == [(5.9, 1.44), (2.07, 0.38), (1.44, 0.07)], res
assert [round(100 * crudo(i) / i, 2) for i in (0.340, 0.088)] == [1.74, 2.35]
assert round(100 * crudo(0.001) / 0.001) == 144
assert [round(100 * calibrado(i) / i, 2) for i in (0.340, 0.088)] == [0.42, 0.43]
assert round(100 * calibrado(0.001) / 0.001, 1) == 7.1

cal_c = int(cal * 340.0 / 343.6)
assert cal_c == 20265 and cal_c & ~1 == 20264
assert round(0.04096 / ((cal_c & ~1) * R) * 1e6, 3) == 20.213
# Con LSB nominal la lectura corregida vuelve al patron
n_sh_real = 343.6e-3 / lsb * 4096 / cal
n_i = n_sh_real * (cal_c & ~1) / 4096
assert abs(n_i * lsb - 0.340) < 3e-5

v_sleep = 8.35e-6 * R
assert round(v_sleep * 1e6, 3) == 0.835 and round(v_sleep / 10e-6, 2) == 0.08
assert round(0.340 / 8.35e-6, -2) == 40700
print(res, cal_c)
```

---

## 8.6 Autoevaluación técnica

### A. Preguntas de diseño y diagnóstico

**A1.** Para medir un bus de panel solar que puede alcanzar 24 V en circuito abierto, ¿qué valor de `BRNG` se requiere y qué margen queda?

*Criterio de verificación:* `BRNG = 1` (32 V); el límite físico es 26 V, no 32 V, así que el margen es de 2 V y obliga a limitar transitorios.

**A2.** Un desarrollador escribe $\text{Cal} = 13981$ y calcula la corriente con el LSB nominal usado para obtenerlo. ¿Qué dos efectos de cuantificación aparecen?

*Criterio de verificación:* El truncamiento de la Ec. (8.7) y la pérdida de `D0` (queda 13980). El LSB efectivo, con la resistencia supuesta exacta, es el de la Ec. (8.9) sobre 13980.

**A3.** Tras añadir las resistencias de 10 $\Omega$, la lectura sin carga aumenta alrededor de 1 mA sobre 0,1 $\Omega$. Explíquelo y proponga la corrección.

*Criterio de verificación:* Las corrientes de entrada desiguales producen unos 103 $\mu$V según el modelo de la sección 8.2.5. Se mide el cero con el filtro montado y se resta; se verifica su variación con la tensión de bus.

**A4.** Para ahorrar energía se corta `VS` del `INA219` con un interruptor, dejando los *pull-ups* a 3,3 V. Evalúe la propuesta.

*Criterio de verificación:* `SCL` quedaría a 3,3 V con $V_S = 0$, por encima de $V_S + 0{,}3$ V (máximo absoluto). Debe usarse *power-down* (6 $\mu$A típicos) o conmutar los *pull-ups* junto con `VS`, sin dejar el resto del bus sin referencia.

**A5.** ¿Por qué el controlador lee la potencia al final y trata como error una conversión saturada en lugar de devolver el fondo de escala?

*Criterio de verificación:* Según la p. 30, leer el registro de potencia borra `CNVR`; leerlo antes de tiempo ocultaría el estado. Un valor saturado es una cota inferior, no una medida, y falsearía la energía integrada.

### B. Problemas cuantitativos

**B1.** Dimensione el *shunt* para medir hasta 150 mA con PGA $\div 1$ y caída máxima de 30 mV. Indique resolución y disipación.

*Criterio de verificación:* $R \le \min(40/150,\ 30/150) = 0{,}2\ \Omega$; $\delta I = 50\ \mu$A; $P = 0{,}15^2 \times 0{,}2 = 4{,}5$ mW.

**B2.** Con $R = 0{,}2\ \Omega$ e $I_{\text{MAX\_EXPECTED}} = 150$ mA, elija $\text{Current\_LSB} = 5\ \mu$A y calcule $\text{Cal}$ y $\text{Power\_LSB}$.

*Criterio de verificación:* El intervalo es 4,58 a 36,6 $\mu$A. $\text{Cal} = 0{,}04096/(5 \times 10^{-6} \times 0{,}2) = 40960$ (`0xA000`), par y representable en 16 bits; $\text{Power\_LSB} = 100\ \mu$W. El registro alcanza 163,8 mA, mientras la escala del PGA llega a 200 mA.

**B3.** Los registros leídos son `0x01` = `0xF830` y `0x05` = 20480 con 0,1 $\Omega$. Obtenga tensión, cuenta y corriente.

*Criterio de verificación:* `0xF830` es $-2000$; $V_{\text{SHUNT}} = -20$ mV; $N_I = -10000$; $I = -200$ mA (flujo inverso).

**B4.** Repita la incertidumbre sin calibrar a 340 mA con grado B (*offset* 75 $\mu$V; error 0,5 % en temperatura), conservando los demás supuestos.

*Criterio de verificación:* Semiamplitudes 0,75; 1,70; 3,40; 1,19 y 0,05 mA; la Ec. (8.16) da $U_{95} \approx 4{,}68$ mA (1,38 %). La resistencia domina.

**B5.** Calcule el periodo de actualización y la fracción ciega para 9 bits en bus y 12 bits en *shunt*, y la ganancia del modelo de la Ec. (8.14) para una componente de 1 kHz.

*Criterio de verificación:* $T_{\text{conv}} = 616\ \mu$s; $f_{\text{ciego}} = 0{,}136$; $|H| = |\sin(0{,}532\pi)/(0{,}532\pi)| = 0{,}595$.

---

## 8.7 Resumen de estado

1. El `INA219` mide $V_{\text{SHUNT}}$ (LSB de 10 $\mu$V, hasta $\pm 320$ mV) y $V_{\text{BUS}}$ en `VIN-` (LSB de 4 mV, 16 o 32 V, nunca más de 26 V), consume hasta 1 mA activo y 6 $\mu$A típicos en *power-down*.
2. El diseño de referencia usa 0,1 $\Omega$, PGA $\div 2$, $\text{Current\_LSB} = 20\ \mu$A, $\text{Cal} = 20480$ y $\text{Power\_LSB} = 400\ \mu$W; el bit `D0` de calibración no almacena unos.
3. La calibración de un punto con ajuste de cero reduce la incertidumbre a 340 mA de 1,74 % a 0,42 % bajo los supuestos declarados; el reposo de microamperios queda fuera del alcance del monitor.
4. La conversión va de 84 $\mu$s a 68,10 ms; convertir *shunt* y bus deja ciego el canal de corriente parte del tiempo, y las ráfagas exigen elegir modo y promediado según la dinámica de la carga.
5. Con el instrumento definido, el Capítulo 9 integra sus muestras sin submuestreo y construye el presupuesto energético en las Secciones 9.2.3 a 9.2.6 del Capítulo 9.
