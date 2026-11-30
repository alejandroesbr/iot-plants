# Capítulo 12 — Adquisición analógica y conversión ADC en sensores capacitivos de campo (`SEN0193` v1.2)

**Módulo 4 — Buses de sensores, manufactura térmica y adquisición de señales de campo**

**Prerrequisitos:** dominios de alimentación, restricciones de arranque y selección segura de GPIO (Secciones 1.2.5 y 1.2.6); medida de temperatura por bus digital y disciplina de aceptación metrológica (Secciones 10.2.3 y 10.2.4).

**Fuentes primarias de este capítulo:**

- Espressif Systems (2026). *ESP32-S3 Hardware Design Guidelines*. Archivo: `fuentes/ESP32_S3_Hardware_Design_Guidelines.pdf` (**F01**), Tabla 10 y sección 1.3.11 (pp. 17–18 impresas).
- Espressif Systems (2026). *ESP32-S3 Series Datasheet* (versión 2.2). Archivo: `fuentes/ESP32_S3_Datasheet.pdf` (**F07**), Tablas 5-2 y 5-4 a 5-6 (pp. 64–66).
- Espressif Systems (2026). *ESP32-S3 Technical Reference Manual* (versión 1.8). Archivo: `fuentes/ESP32_S3_Technical_Reference_Manual.pdf` (**F08**), capítulo 39, sección 39.3 (pp. 1465–1475).
- DFRobot (2025). *Wiki SEN0193*. Archivo: `fuentes/DFRobot_SEN0193_Wiki.html` (**F15**).
- DFRobot (2015). *Capacitive Soil Moisture Sensor, SKU SEN0193, rev. V1.0* (27 de agosto de 2015). Archivo: `fuentes/DFRobot_SEN0193_Schematic_v1.0.pdf` (**F16**), una página.
- Espressif Systems (2026). *ADC Oneshot Mode Driver*, ESP-IDF v6.1.1. Archivo: `fuentes/ESP_IDF_ADC_Oneshot.html` (**F17**).
- Espressif Systems (2026). *ADC Calibration Driver*, ESP-IDF v6.1.1. Archivo: `fuentes/ESP_IDF_ADC_Calibration.html` (**F18**).

**Advertencia sobre la revisión «v1.2».** El título del capítulo usa la denominación comercial habitual. Entre las fuentes no existe documentación oficial de una revisión v1.2: DFRobot publica la wiki (**F15**) y el esquemático **V1.0** (**F16**). Aquí toda placa rotulada «v1.2» se trata como **placa compatible de terceros**, y nada de lo que se deduce de **F16** se le atribuye sin inspección.

---

## 12.1 Objetivos de aprendizaje y alcance técnico

### Objetivos verificables

Al finalizar este capítulo, el lector será capaz de:

1. **Reconstruir** la topología del esquemático V1.0, calcular la frecuencia ideal del oscilador y la dinámica del detector, y separar lo confirmado por el documento de lo supuesto. Se verifica con las preguntas A1 y A2 y los problemas B1 y B2.
2. **Dimensionar** la interfaz con el ADC1 del ESP32-S3 (atenuación, divisor, condensador de 100 nF, arranque) a partir de los rangos y errores calibrados publicados. Se verifica con la pregunta A3 y los problemas B3 y B4.
3. **Programar** en ESP-IDF una adquisición con excitación conmutada, calibración por *eFuses*, estadística robusta y fallos explícitos. Se verifica en la sección 12.3.
4. **Ajustar y validar** una curva no lineal de $\hat{\theta}$ con normalización por unidad, compensación térmica y métricas sobre unidades no usadas en el ajuste, e implementarla en aritmética entera. Se verifica con el problema B5 y la pregunta A4.
5. **Construir** un presupuesto de incertidumbre y decidir frente a una consigna de riego sin atribuir al dato más resolución que la demostrada. Se verifica en el caso 12.5 y la pregunta A5.

### Alcance técnico

- **Incluye:** el circuito del módulo, el acondicionamiento analógico, la conversión en el ESP32-S3, la excitación conmutada, el firmware y la implementación numérica de la calibración.
- **No incluye:** la física dieléctrica del suelo, la determinación gravimétrica de $\theta_{\text{ref}}$, el protocolo de empaquetado de muestras ni la agronomía de las consignas. Pertenecen al volumen compañero *Agronomía Cuantitativa*, cuyos símbolos $\theta$, $\hat{\theta}$, $\theta_{\text{ref}}$, $x$, $T$, RMSE, MAE, $u_c$, $U_{95}$ y $\theta_{on}$ se conservan aquí. Tampoco incluye la protección de cables exteriores (Secciones 13.2.3 y 13.3.1).
- **Datos:** **todas** las lecturas de calibración, coeficientes térmicos, incertidumbres de referencia y casos numéricos son **sintéticos e ilustrativos**. No proceden de ensayo alguno y no deben cargarse en un producto.

---

## 12.2 Fundamento físico, matemático y normativo

### 12.2.1 Lo que el fabricante especifica

**Tabla 12.1 — Especificaciones publicadas del `SEN0193` (F15).**

| Parámetro | Valor |
|---|---|
| Tensión de operación | 3,3 a 5,5 V CC, con regulador en placa |
| Tensión de salida | 0 a 3,0 V CC |
| Corriente de operación | 5 mA |
| Conector | PH2.0-3P |
| Dimensiones | 3,86 × 0,905 pulgadas (98,0 × 23,0 mm) |
| Calibración propuesta | Lectura en aire y en agua como límites seco y húmedo |

La wiki no publica exactitud, repetibilidad, curva tensión-humedad, dependencia térmica, sensibilidad a la salinidad, tiempo de asentamiento ni impedancia de salida. Cada uno de esos parámetros es una medida pendiente del integrador: `[VERIFICAR EN DATASHEET: exactitud, tiempo de asentamiento, impedancia de salida y coeficiente térmico del SEN0193]`.

La especificación de alimentación empieza en 3,3 V. Un riel nominal de 3,3 V con tolerancia, y menos aún tras la caída de un interruptor, no garantiza ese mínimo (Sección 7.2.2). El regulador de la placa necesita además un margen entre entrada y salida que las fuentes no dan: `[VERIFICAR EN DATASHEET: tensión de caída del XC6206P302 a la corriente del módulo]`.

### 12.2.2 Topología confirmada del esquemático V1.0

La topología siguiente se leyó del texto de **F16** y se confirmó sobre la imagen renderizada de la página, siguiendo nodos y puntos de unión.

**Tabla 12.2 — Interconexión del esquemático V1.0 (F16).**

| Bloque | Componente | Conexión |
|---|---|---|
| Conector `J1` | pin 1 | `GND` |
| | pin 2 | `VCC` |
| | pin 3 | nodo de salida |
| Regulador `IC1` `XC6206P302` | pin 3 (`Vin`) | `VCC`, con `C6` 100 nF y `C8` 4,7 µF a `GND` |
| | pin 2 (`+Vout`) | red «3.0V», con `C1` 100 nF y `C2` 4,7 µF a `GND` |
| | pin 1 (rotulado `ADJ`) | `GND` |
| Temporizador `IC2` `TLC555CDR` | pines 8 y 4 | red «3.0V», con `C4` 100 nF a `GND` |
| | pin 1 | `GND` |
| | pin 5 | `C7` 10 nF a `GND` |
| | pin 7 | unión de `R3` 330 Ω (hacia «3.0V») y `R4` 1,6 kΩ |
| | pines 6 y 2 | unidos al otro extremo de `R4` y a `C5` 470 pF hacia `GND` |
| | pin 3 | `R2` 10 kΩ |
| Detector | `D1` `1N4148WS` | ánodo en `R2`, cátodo en el nodo de salida |
| | `R1` 1 MΩ y `C3` 1 µF | en paralelo entre el nodo de salida y `GND` |

Hay una constatación importante: **el esquemático no dibuja ningún elemento sensor**. No aparece un condensador, electrodo ni punto de conexión identificado como la sonda impresa. `C5` es el condensador de temporización del 555 y `C3` está en el nodo de salida con 1 µF. Tal como está dibujado, ningún componente del circuito depende de la humedad. Por tanto, **F16** no permite afirmar dónde se conecta eléctricamente el electrodo: `[VERIFICAR EN DATASHEET: nodo eléctrico y capacitancia del electrodo sensor, ausentes en F16]`.

En consecuencia, el modelo de 12.2.4 introduce una capacitancia $C_{\text{son}}$ entre el ánodo de `D1` y `GND` como **hipótesis de trabajo**, no como dato del fabricante. Se elige porque es la rama donde una capacitancia atenúa la señal antes del detector. Se confirma o se refuta con continuidad sobre la placa desenergizada.

Para una placa de terceros, la inspección de entrada debe comprobar al menos: presencia y referencia del regulador; referencia del temporizador; valores de `R1` a `R4`, `C3` y `C5`; continuidad de `R1` a `GND`; tipo de diodo; conexión del electrodo; y tensión de la red regulada. Cualquier diferencia respecto de la Tabla 12.2 se registra como `[VERIFICAR EN DATASHEET: componentes de la placa v1.2 de terceros frente al esquemático V1.0]`.

### 12.2.3 Oscilador astable idealizado

El 555 está cableado como astable: `C5` se carga a través de `R3` + `R4` y se descarga por `R4` hacia el pin 7. Las fuentes no incluyen la hoja del `TLC555`. Se **supone** que conmuta a un tercio y dos tercios de su alimentación, que el pin de descarga es un cortocircuito ideal y que la salida va de 0 a 3,0 V: `[VERIFICAR EN DATASHEET: umbrales, niveles de salida y frecuencia máxima del TLC555CDR a 3,0 V]`. Cada transición de un condensador entre esas dos fracciones dura la constante de tiempo multiplicada por $\ln 2$:

$$
t_{\text{alto}} = (R_3 + R_4)\,C_5 \ln 2, \qquad t_{\text{bajo}} = R_4\,C_5 \ln 2
\tag{12.1}
$$

donde $t_{\text{alto}}$ y $t_{\text{bajo}}$ son las duraciones de los niveles alto y bajo en s, $R_3$ y $R_4$ las resistencias en Ω y $C_5$ la capacitancia en F. Resultan:

$$
f_{555} = \frac{1}{(R_3 + 2R_4)\,C_5 \ln 2}, \qquad \delta_{555} = \frac{R_3 + R_4}{R_3 + 2R_4}
\tag{12.2}
$$

donde $f_{555}$ es la frecuencia en Hz y $\delta_{555}$ la fracción de periodo en nivel alto, adimensional. Con los valores de **F16**: 628,8 ns en alto, 521,2 ns en bajo, $f_{555} = 869{,}6$ kHz y $\delta_{555} = 0{,}5467$. La sensibilidad de primer orden a tolerancias es:

$$
\frac{\Delta f_{555}}{f_{555}} \approx -\frac{\Delta C_5}{C_5} - \frac{\Delta R_3 + 2\,\Delta R_4}{R_3 + 2R_4}
\tag{12.3}
$$

donde $\Delta$ denota la desviación de cada magnitud en sus unidades. **F16** no indica tolerancias ni dieléctricos. Con tolerancias **hipotéticas** de ±5 % en `C5` y ±1 % en las resistencias, la frecuencia ideal recorrería de 820,0 a 924,6 kHz: una dispersión que nace antes de que la sonda toque el suelo. A ella se suman la geometría del electrodo, la máscara de soldadura y el encapsulado, para los que no hay tolerancias publicadas.

### 12.2.4 Detector, salida y respuesta dinámica

Con la hipótesis de $C_{\text{son}}$ en el ánodo, en cada semiperiodo alto el nodo sube hacia $V_{\text{osc}}$ con constante $\tau_a = R_2 C_{\text{son}}$ hasta que el diodo conduce, a la tensión $V_{\text{sal}} + V_D$. En el semiperiodo bajo se descarga hacia cero. Suponiendo $V_{\text{sal}}$ constante durante un periodo (cierto porque $R_1 C_3 = 1$ s frente a 1,15 µs), el retardo hasta la conducción es:

$$
t_{\text{cond}} = \tau_a \ln\!\left(\frac{V_{\text{osc}} - V_c\,\exp(-t_{\text{bajo}}/\tau_a)}{V_{\text{osc}} - V_c}\right), \qquad V_c = V_{\text{sal}} + V_D < V_{\text{osc}}
\tag{12.4}
$$

y la corriente media que entrega el diodo:

$$
\bar{I}_D(V_{\text{sal}}) = \frac{V_{\text{osc}} - V_c}{R_2}\,\max(0,\; t_{\text{alto}} - t_{\text{cond}})\,f_{555}
\tag{12.5}
$$

donde $t_{\text{cond}}$ está en s (nulo si $C_{\text{son}} = 0$), $V_c$ es la tensión de fijación del ánodo en V, $V_{\text{osc}} = 3{,}0$ V la amplitud supuesta, $V_D$ la caída del diodo en conducción, supuesta constante, y $\bar{I}_D$ la corriente en A. Si $V_c \ge V_{\text{osc}}$, la corriente es nula. Se toma $V_D = 0{,}6$ V como valor ilustrativo: `[VERIFICAR EN DATASHEET: caída directa del 1N4148WS en función de corriente y temperatura]`.

La salida obedece al balance de carga en `C3`:

$$
C_3 \frac{dV_{\text{sal}}}{dt} = \bar{I}_D(V_{\text{sal}}) - \frac{V_{\text{sal}}}{R_{\text{car}}}
\tag{12.6}
$$

donde $R_{\text{car}}$ es la resistencia total de carga en Ω, igual a $R_1$ si no se conecta nada a la salida. En el estado estacionario sin capacitancia de sonda se obtiene la forma cerrada:

$$
V_{\text{sal},0} = (V_{\text{osc}} - V_D)\,\frac{\delta_{555}\,R_{\text{car}}}{R_2 + \delta_{555}\,R_{\text{car}}}
\tag{12.7}
$$

donde $V_{\text{sal},0}$ está en V. El script resuelve las Ecuaciones (12.4) a (12.6) para capacitancias hipotéticas:

```python
# Cadena analogica del esquematico F16 (V1.0). Modelo IDEALIZADO.
import math
R1, R2, R3, R4 = 1e6, 10e3, 330.0, 1.6e3        # ohm (F16)
C3, C5 = 1e-6, 470e-12                          # F (F16)
VS = 3.0          # V, red "3.0V" (F16); salida ideal 0/VS es una suposicion
VD = 0.6          # V, caida SUPUESTA del diodo, no consta en las fuentes

# Astable con umbrales SUPUESTOS en VS/3 y 2*VS/3
TH = math.log(2) * (R3 + R4) * C5
TL = math.log(2) * R4 * C5
f = 1.0 / (TH + TL)
D = TH / (TH + TL)
print("TH=%.1f ns TL=%.1f ns f=%.1f kHz D=%.4f" % (TH*1e9, TL*1e9, f/1e3, D))
assert abs(f - 869.6e3) < 100 and abs(D - 0.5466) < 1e-3

# Sensibilidad de f a tolerancias hipoteticas (C5 +-5 %, R +-1 %)
fmin = 1/(math.log(2)*(R3*1.01 + 2*R4*1.01)*C5*1.05)
fmax = 1/(math.log(2)*(R3*0.99 + 2*R4*0.99)*C5*0.95)
print("f: %.1f a %.1f kHz" % (fmin/1e3, fmax/1e3))
assert 817e3 < fmin < 822e3 and 922e3 < fmax < 927e3

def i_media(vo, cp):
    """Corriente media del diodo con vo constante y electrodo HIPOTETICO cp."""
    vc = vo + VD
    if vc >= VS:
        return 0.0
    tr = 0.0
    if cp > 0:
        tau = R2 * cp
        tr = tau * math.log((VS - vc * math.exp(-TL / tau)) / (VS - vc))
    return (VS - vc) / R2 * max(0.0, TH - tr) * f

def vo_est(cp, rl=R1):
    a, b = 0.0, VS - VD
    for _ in range(60):
        m = 0.5 * (a + b)
        if i_media(m, cp) > m / rl:
            a = m
        else:
            b = m
    return 0.5 * (a + b)

for cp in (0, 50e-12, 100e-12, 200e-12, 400e-12):
    print("Cp=%3.0f pF  Vo=%.4f V" % (cp*1e12, vo_est(cp)))
v0 = (VS - VD) * D * R1 / (R2 + D * R1)
assert abs(vo_est(0) - v0) < 1e-9
vals = [vo_est(c*1e-12) for c in (0, 50, 100, 200, 400)]
assert all(a > b for a, b in zip(vals, vals[1:]))

def asentamiento(v_ini, cp, tol=1e-3, rl=R1, c=C3, dt=1e-4):
    """Tiempo hasta quedar a menos de tol del valor final (Euler explicito)."""
    vf, v, t = vo_est(cp, rl), v_ini, 0.0
    while abs(v - vf) > tol:
        v += dt * (i_media(v, cp) - v / rl) / c
        t += dt
        assert t < 30
    return t

v100, v200 = vo_est(100e-12), vo_est(200e-12)
t_on = asentamiento(0.0, 100e-12)
t_baja = asentamiento(v100, 200e-12)
t_sube = asentamiento(v200, 100e-12)
t_gran = asentamiento(vo_est(0), 400e-12)
print("encendido %.4f s | bajada %.4f s | subida %.4f s" % (t_on, t_baja, t_sube))
print("escalon grande a la baja %.4f s" % t_gran)
assert 0.10 < t_on < 0.13 and t_baja > 1.5 * t_sube and t_gran > 0.7

# Divisor de entrada Ra/Rb en paralelo con R1
Ra, Rb = 120e3, 100e3
rl = R1 * (Ra + Rb) / (R1 + Ra + Rb)
print("RL'=%.1f kohm tau=%.3f s" % (rl/1e3, rl*C3))
for cp in (0, 100e-12, 400e-12):
    v = vo_est(cp, rl)
    print("Cp=%3.0f pF Vo'=%.4f V en pin=%.4f V" % (cp*1e12, v, v*Rb/(Ra+Rb)))
t_on_d = asentamiento(0.0, 100e-12, rl=rl)
t_gran_d = asentamiento(vo_est(0, rl), 400e-12, rl=rl)
print("con divisor: encendido %.4f s, escalon grande %.4f s" % (t_on_d, t_gran_d))
assert t_gran_d < 0.25
```

**Tabla 12.3 — Resultados del modelo idealizado (hipótesis, no datos del sensor).**

| $C_{\text{son}}$ supuesta | $V_{\text{sal}}$ sin carga externa | $V_{\text{sal}}$ con divisor (12.2.6) | En el pin con divisor |
|---|---|---|---|
| 0 pF | 2,357 V | 2,179 V | 0,990 V |
| 50 pF | 1,743 V | no calculado | no calculado |
| 100 pF | 1,425 V | 1,330 V | 0,604 V |
| 200 pF | 1,234 V | no calculado | no calculado |
| 400 pF | 1,133 V | 1,078 V | 0,490 V |

El modelo reproduce la tendencia cualitativa de un detector de este tipo: más capacitancia, menos tensión, con sensibilidad decreciente. Los valores absolutos dependen de $V_D$, de los niveles del 555 y de la conexión hipotética.

La dinámica es **asimétrica**. Cuando la salida debe subir, el diodo inyecta carga a través de `R2`. Cuando debe bajar mucho, el diodo queda bloqueado y solo `R1` descarga `C3`, con constante de 1 s. Con $R_{\text{car}} = 1$ MΩ y un criterio de 1 mV, el modelo da 0,113 s tras el encendido desde cero (100 pF), 0,167 s para un paso de 100 a 200 pF, 0,084 s para el paso inverso y 0,750 s para un salto de 0 a 400 pF partiendo cargado. Con el divisor de 12.2.6 la carga baja a 180,3 kΩ y el encendido y el salto grande quedan en 0,100 s y 0,161 s. Estos tiempos no sustituyen una captura con osciloscopio: la puesta en régimen del regulador y del oscilador no está modelada.

### 12.2.5 El ADC SAR del ESP32-S3

El ESP32-S3 integra dos ADC SAR de 12 bits con hasta 20 entradas (**F08**, p. 1465). `ADC1` atiende `GPIO1` a `GPIO10` y `ADC2` atiende `GPIO11` a `GPIO20` (**F01**, Tabla 11; **F08**, Tabla 39.3-1). Se usa `ADC1` por tres razones: **F01** lo recomienda; `ADC2` se comparte con Wi-Fi (**F17**); y el controlador digital de `ADC2` no funciona correctamente (**F08**, nota de la p. 1466).

La relación ideal entre código y tensión es (**F08**, sección 39.3.5, p. 1469):

$$
V_{\text{ADC}} = \frac{V_{\text{ref}}}{k_{\text{att}}} \cdot \frac{D_{\text{ADC}}}{4095}
\tag{12.8}
$$

donde $V_{\text{ADC}}$ es la tensión en el pin en mV, $V_{\text{ref}}$ la referencia interna (1100 mV de diseño), $k_{\text{att}}$ el coeficiente de atenuación (aproximadamente 1, 0,75, 0,50 y 0,25 para 0, 2,5, 6 y 12 dB) y $D_{\text{ADC}}$ el código de 0 a 4095. El paso ideal de cuantificación es:

$$
\Delta V_{\text{LSB}} = \frac{V_{\text{ref}}}{4095\,k_{\text{att}}}
\tag{12.9}
$$

donde $\Delta V_{\text{LSB}}$ está en mV por cuenta.

**Tabla 12.4 — Resolución ideal y error total calibrado (F07, Tablas 5-5 y 5-6, p. 66; F08).**

| Atenuación | Paso ideal | Rango efectivo | Error total tras calibración |
|---|---|---|---|
| `ATTEN0` (0 dB) | 0,269 mV | 0 a 850 mV | ±5 mV |
| `ATTEN1` (2,5 dB) | 0,358 mV | 0 a 1100 mV | ±6 mV |
| `ATTEN2` (6 dB) | 0,537 mV | 0 a 1600 mV | ±10 mV |
| `ATTEN3` (12 dB) | 1,074 mV | 0 a 2900 mV | ±50 mV |

Cuatro precisiones evitan leer mal la tabla:

1. La resolución **no es** exactitud. La no linealidad diferencial es de ±4 LSB y la integral de ±8 LSB (**F07**, Tabla 5-5); en `ATTEN2`, 8 LSB son 4,3 mV.
2. Las cifras se obtienen con un condensador externo de 100 nF, señales continuas, 25 °C y Wi-Fi desactivado, con muestreo máximo de 100 kSPS (**F07**, p. 66). Fuera de esas condiciones no hay garantía publicada: `[VERIFICAR EN DATASHEET: error del ADC en temperatura y con radio activa]`.
3. La referencia real varía de 1000 a 1200 mV entre chips (**F18**). Aplicar 1100 mV sin calibrar introduce hasta ±9,1 % de error de ganancia.
4. El producto $V_{\text{ref}}/k_{\text{att}}$ nominal no define el rango útil: en 12 dB la fórmula ideal llegaría a 4400 mV, pero el rango efectivo publicado termina en 2900 mV y la entrada no debe exceder los límites del pin (**F07**, Tabla 5-4).

La calibración de fábrica usa bits de *eFuses* y el esquema `ADC_CALI_SCHEME_VER_CURVE_FITTING`; Espressif indica que esos bits se graban durante la fabricación del módulo y que `ESP_ERR_NOT_SUPPORTED` señala bits incorrectos (**F18**). El ADC convierte frente a su referencia interna, no frente a la alimentación del sensor: la medida **no es ratiométrica**. La tensión $V_{\text{exc}}$ aplicada al módulo debe afectar poco a la salida mientras el regulador de 3,0 V esté en regulación, hipótesis que se comprueba variando $V_{\text{exc}}$ en el banco.

### 12.2.6 Interfaz: rango, divisor y ventana de arranque

La salida especificada llega a 3,0 V y excede el rango efectivo de 2900 mV. Además, **F01** exige que cada pin ADC esté **a 1,4 V o menos, o por encima de 2,0 V**, durante los primeros 5 ms desde que `CHIP_PU` alcanza $0{,}75\,V_{DD}$, en todos los arranques (p. 18). Un divisor $R_a$ (serie) y $R_b$ (a masa) resuelve ambas cosas de forma pasiva:

$$
\beta = \frac{R_b}{R_a + R_b}, \qquad R_{\text{car}} = \frac{R_1\,(R_a + R_b)}{R_1 + R_a + R_b}
\tag{12.10}
$$

donde $\beta$ es la relación de división, adimensional, y las resistencias están en Ω. Con $R_a = 120$ kΩ y $R_b = 100$ kΩ resultan $\beta = 0{,}4545$ y $R_{\text{car}} = 180{,}3$ kΩ. Aun con 3000 mV a la salida, el pin ve 1363,6 mV: por debajo de 1,4 V y dentro del rango de `ATTEN2`. Con resistencias del 1 % en el peor sentido sube a 1378,5 mV; con 0,1 %, a 1365,1 mV.

El divisor tiene costes que deben aceptarse expresamente:

- **Carga el detector:** $R_{\text{car}}$ pasa de 1 MΩ a 180 kΩ y la curva cambia (Tabla 12.3). La calibración se hace **con el divisor puesto**.
- **Impedancia:** el equivalente de las dos ramas, sin la resistencia de salida del sensor, es de 54,5 kΩ, que con 100 nF da 5,45 ms. El condensador recomendado (**F01**, p. 18; **F18**) actúa de reserva local. La corriente de fuga de la entrada analógica no consta; usando solo como orden de magnitud los 50 nA máximos de entrada digital (**F07**, Tabla 5-4), serían 2,7 mV: `[VERIFICAR EN DATASHEET: corriente de fuga y capacitancia de muestreo de la entrada ADC]`.
- **Señal más pequeña:** el error del ADC referido a la salida del sensor es $10/\beta = 22$ mV en `ATTEN2`, frente a 50 mV conectando directo en `ATTEN3`. La mejora existe, pero es menor que la que sugiere comparar 10 con 50.

Si no se usa divisor, la tensión de `C3` decae al cortar la alimentación según:

$$
V(t) = V_0\,\exp\!\left(-\frac{t}{R_{\text{car}} C_3}\right), \qquad t(V^{*}) = R_{\text{car}} C_3 \ln\frac{V_0}{V^{*}}
\tag{12.11}
$$

donde $V_0$ es la tensión en el instante de corte, $V^{*}$ el umbral de interés y $t$ está en s. Con $V_0 = 2{,}357$ V y 1 MΩ, la salida entra en la banda prohibida a los 0,164 s, no sale de ella hasta 0,521 s y tarda 5,46 s en bajar de 10 mV. Un reinicio por *watchdog* que apague el interruptor en mitad de una medida puede caer en esa banda **aunque la sonda esté conmutada**. Con el divisor, la salida cruza 2,0 V y 1,4 V antes (0,030 y 0,094 s), pero lo relevante es que el pin nunca supera 1,364 V.

El script reúne estas cifras y el coste energético de la excitación:

```python
# Rangos del ADC, divisor y ventana de arranque (F01 p.18, F07 T.5-4..5-6, F08 p.1469, F16)
import math
VREF = 1100.0                                   # mV, valor de diseno (F08, F18)
K = {0: 1.00, 1: 0.75, 2: 0.50, 3: 0.25}        # k aproximado (F08)
RANGO = {0: (850, 5), 1: (1100, 6), 2: (1600, 10), 3: (2900, 50)}  # F07 T.5-6, mV
for a in range(4):
    lsb = VREF / K[a] / 4095
    print("ATTEN%d LSB=%.4f mV  INL 8 LSB=%.2f mV  rango %d mV +-%d mV"
          % (a, lsb, 8 * lsb, *RANGO[a]))
assert abs(VREF/K[2]/4095 - 0.5372) < 1e-4 and abs(VREF/K[3]/4095 - 1.0745) < 1e-4

# Error de ganancia sin calibrar (F18: Vref real entre 1000 y 1200 mV)
for vr in (1000.0, 1200.0):
    print("Vref=%d: error relativo %.2f %%" % (vr, 100 * (vr / VREF - 1)))

Ra, Rb = 120e3, 100e3
beta = Rb / (Ra + Rb)
vmax = 3000 * beta
err_ref = RANGO[2][1] / beta
rth = Ra * Rb / (Ra + Rb)        # sin contar la resistencia de salida del sensor
print("beta=%.4f vmax=%.1f mV  error referido=%.1f mV  Rth=%.2f kohm" % (beta, vmax, err_ref, rth/1e3))
print("Rth*100nF=%.2f ms; fuga ilustrativa 50 nA -> %.2f mV en el pin" % (rth*100e-9*1e3, 50e-9*rth*1e3))
assert vmax <= 1400 and vmax <= RANGO[2][0] and abs(err_ref - 22.0) < 0.01
for tol in (0.01, 0.001):
    peor = Rb*(1+tol) / (Ra*(1-tol) + Rb*(1+tol))
    print("tolerancia %.1f %%: beta max %.5f (%+.2f %%), vmax %.1f mV" % (100*tol, peor, 100*(peor/beta-1), 3000*peor))
    assert 3000 * peor <= 1400

# Descarga de la salida tras cortar la alimentacion: v(t)=V0*exp(-t/(R C))
for nombre, r in (("sin divisor", 1e6), ("con divisor", 1e6*220e3/(1e6+220e3))):
    tau = r * 1e-6
    V0 = 2.357
    t20, t14 = tau * math.log(V0 / 2.0), tau * math.log(V0 / 1.4)
    t10mv = tau * math.log(V0 / 0.010)
    print("%s: tau=%.3f s entra en prohibida %.3f s, sale %.3f s, <10 mV %.2f s" % (nombre, tau, t20, t14, t10mv))
tau = 1.0
assert abs(math.log(2.357/2.0) - 0.1642) < 1e-3 and abs(math.log(2.357/1.4) - 0.5209) < 1e-3

# Energia por medida: 5 mA (F15) durante t_on, cada T_cycle
I_op, T_cycle = 5e-3, 600.0
for t_on in (0.2, 1.0, 7.0):
    Iavg = I_op * t_on / T_cycle
    print("t_on=%.1f s: I media %.3f uA" % (t_on, Iavg * 1e6))
assert abs(I_op * 0.2 / 600 * 1e6 - 1.6667) < 1e-3
```

### 12.2.7 Excitación conmutada y energía

Alimentar el módulo solo durante la medida reduce la corriente media a:

$$
I_{\text{avg,son}} = I_{\text{op}}\,\frac{t_{\text{on}}}{T_{\text{cycle}}}
\tag{12.12}
$$

donde $I_{\text{avg,son}}$ es la corriente media atribuible al sensor, $I_{\text{op}} = 5$ mA (**F15**), $t_{\text{on}}$ el tiempo encendido y $T_{\text{cycle}}$ el periodo, en s. Con un periodo de 600 s, encender 0,2 s cuesta 1,67 µA; 1 s, 8,33 µA; 7 s, 58,3 µA. La expresión no incluye la carga de los condensadores en cada encendido ni el consumo del microcontrolador despierto (Secciones 9.2.1 a 9.2.4).

Un GPIO no debe alimentar el módulo: su nivel alto garantizado es de $0{,}8\,V_{DD}$, es decir 2,64 V a 3,3 V (**F07**, Tabla 5-4), inferior al mínimo de 3,3 V del sensor. Se requiere un interruptor de lado alto gobernado por GPIO, con resistencia de reposo que lo deje apagado durante el reinicio. El pin de control se elige fuera de los afectados por los *glitches* de encendido de 60 µs de la Tabla 10 de **F01** (p. 17), que incluye `GPIO1` a `GPIO14`, entre otros.

### 12.2.8 Del voltaje a la humedad estimada

La lectura cruda es $x = V_{\text{ADC}}$ en mV. Para absorber diferencias entre unidades se normaliza con las dos referencias que propone el fabricante, aire y agua, medidas en la propia unidad:

$$
\nu = \frac{x_s - x_c}{x_s - x_h}
\tag{12.13}
$$

donde $\nu$ es el índice adimensional, 0 en la referencia seca y 1 en la húmeda, $x_s$ y $x_h$ las lecturas en aire y en agua en mV y $x_c$ la lectura corregida por temperatura en mV. El agua libre no es un suelo: $\nu = 1$ no significa suelo saturado, y $\nu$ no es una humedad. La compensación térmica de primer orden es:

$$
x_c = x - \kappa_T\,(T - T_{\text{ref}})
\tag{12.14}
$$

donde $\kappa_T$ es el coeficiente térmico de la lectura en mV/°C, $T$ la temperatura del medio en °C y $T_{\text{ref}}$ la temperatura de calibración. Ninguna fuente publica $\kappa_T$: `[VERIFICAR EN DATASHEET: coeficiente térmico del SEN0193 y de su cadena con el ADC]`. Se identifica con una muestra de humedad **constante y sellada** sometida a varias temperaturas, con la electrónica en el mismo estado térmico previsto en campo. El coeficiente así medido mezcla medio, sonda y convertidor; no se traslada a otro suelo sin comprobarlo. La interpretación física pertenece al volumen compañero.

La curva se ajusta como polinomio de grado $g$:

$$
\hat{\theta} = \sum_{j=0}^{g} a_j\,\nu^{\,j}, \qquad \frac{d\hat{\theta}}{d\nu} > 0 \quad \text{en el intervalo calibrado}
\tag{12.15}
$$

donde $\hat{\theta}$ está en m³/m³ y $a_j$ son coeficientes en las mismas unidades. La condición de monotonía es un requisito de diseño, no una propiedad automática del ajuste. Las métricas sobre $N$ pares son:

$$
\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^{N} (\hat{\theta}_i - \theta_{\text{ref},i})^2}, \qquad \text{MAE} = \frac{1}{N}\sum_{i=1}^{N} \lvert \hat{\theta}_i - \theta_{\text{ref},i} \rvert
\tag{12.16}
$$

donde $\theta_{\text{ref},i}$ es la referencia gravimétrica del par $i$. Para componentes independientes:

$$
u_c = \sqrt{u_{\text{mod}}^2 + \left(\frac{d\hat{\theta}}{dx}\right)^{\!2}\!\left(u_{\text{ADC}}^2 + u_{\text{ruido}}^2 + u_{\text{temp}}^2\right) + u_{\text{ref}}^2}, \qquad U_{95} = 2\,u_c
\tag{12.17}
$$

donde $u_{\text{mod}}$ es la incertidumbre del modelo en m³/m³; $u_{\text{ADC}}$, $u_{\text{ruido}}$ y $u_{\text{temp}}$ están en mV; $u_{\text{ref}}$ en m³/m³; y $d\hat{\theta}/dx$ en m³/m³ por mV, usada en magnitud. Un límite simétrico $\pm a$ sin distribución conocida se convierte en $u = a/\sqrt{3}$.

---

## 12.3 Implementación práctica paso a paso

### 12.3.1 Hardware de referencia

**Tabla 12.5 — Asignación propuesta (criterio de diseño).**

| Señal | Elemento | Justificación |
|---|---|---|
| Salida del sensor | divisor 120 kΩ / 100 kΩ, 0,1 %, y 100 nF en el pin | pin siempre bajo 1,4 V; **F01** pide 100 nF |
| Entrada ADC | `GPIO4` (`ADC1_CH3`) | `ADC1`; no es pin de *strapping*; la señal es una entrada |
| Atenuación | `ATTEN2` (6 dB) | pico teórico 1364 mV dentro de 1600 mV |
| Control de alimentación | `GPIO38` hacia interruptor de lado alto con *pull-down* | fuera de la Tabla 10 de **F01** |
| Alimentación del módulo | riel que garantice al menos 3,3 V en el conector | **F15** |

`GPIO4` figura entre los pines con *glitch* bajo de 60 µs; como aquí es entrada conectada a través de 120 kΩ, ese pulso no gobierna ningún actuador, pero se verifica en el prototipo. `GPIO38` aparece en la Tabla 12 de **F01** como salida en bajo en el modo de descarga por USB-OTG, estado compatible con un interruptor activo en alto. Si el nodo ya dispone de un riel externo conmutado (Sección 13.2.4), debe decidirse explícitamente si la sonda cuelga de él.

Con el sensor energizado desde otra fuente y el ESP32-S3 apagado, el pin recibiría tensión por encima del límite relativo a su alimentación (**F07**, Tabla 5-4), con corriente limitada por $R_a$. La solución de diseño es que sensor y microcontrolador compartan dominio de alimentación.

### 12.3.2 Protocolo de calibración

1. Identificar la unidad (número de serie) e inspeccionarla frente a la Tabla 12.2.
2. Montar el nodo definitivo: mismo cable, divisor, condensador y atenuación.
3. Capturar con osciloscopio el asentamiento tras el encendido y tras el cambio de aire a agua; fijar la espera con margen.
4. Medir $x_s$ en aire y $x_h$ en agua, sumergiendo solo la zona de medida que indique la serigrafía o el fabricante, sin mojar componentes: `[VERIFICAR EN DATASHEET: profundidad máxima de inmersión del SEN0193]`. Registrar temperatura y tipo de agua.
5. Medir varias humedades del medio de destino con $\theta_{\text{ref}}$ determinada según el volumen compañero, usando varias unidades.
6. Identificar $\kappa_T$ (Ecuación 12.14).
7. Ajustar, comprobar monotonía y validar con **unidades excluidas** del ajuste.
8. Congelar coeficientes, intervalo válido de $\nu$, versión y suma de verificación; reservar muestras para validación posterior.

### 12.3.3 Ajuste y validación reproducibles

Los datos siguientes son **sintéticos**: cuatro unidades, diez niveles de $\theta$ de 0,00 a 0,45 m³/m³ y sus referencias en aire y agua. Se comparan polinomios sobre la tensión (en volts) y sobre $\nu$; la columna de validación excluye por turno una unidad completa del ajuste, pero usa sus dos referencias propias en el caso normalizado.

```python
# DATOS SINTETICOS E ILUSTRATIVOS: lecturas generadas, no medidas.
import math
THETA = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45]
# mV en el pin: (lectura en aire, lectura en agua) y lecturas en suelo
UNIDADES = {
    "S1": (986, 512, [986, 877, 791, 735, 689, 658, 634, 615, 601, 593]),
    "S2": (1021, 534, [1019, 904, 822, 759, 714, 679, 655, 637, 622, 612]),
    "S3": (948, 489, [949, 847, 766, 707, 667, 634, 612, 594, 583, 572]),
    "S4": (1004, 541, [1003, 899, 821, 764, 718, 687, 663, 647, 632, 625]),
}

def resolver(A, b):
    n = len(b)
    M = [fila[:] + [v] for fila, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(i + 1, n):
            m = M[r][i] / M[i][i]
            M[r] = [u - m * v for u, v in zip(M[r], M[i])]
    z = [0.0] * n
    for i in range(n - 1, -1, -1):
        z[i] = (M[i][n] - sum(M[i][j] * z[j] for j in range(i + 1, n))) / M[i][i]
    return z

def ajustar(xs, ys, g):
    A = [[sum(x ** (i + j) for x in xs) for j in range(g + 1)] for i in range(g + 1)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(g + 1)]
    return resolver(A, b)

def pol(c, x):
    return sum(a * x ** i for i, a in enumerate(c))

def metricas(res):
    return math.sqrt(sum(r * r for r in res) / len(res)), sum(map(abs, res)) / len(res)

def entrada(u, x, modo):
    xs, xh, _ = UNIDADES[u]
    return x / 1000.0 if modo == "mv" else (xs - x) / (xs - xh)

def agrupada(modo, grado, excluir=None):
    X, Y = [], []
    for u, (_, _, lect) in UNIDADES.items():
        if u != excluir:
            X += [entrada(u, x, modo) for x in lect]
            Y += THETA
    return ajustar(X, Y, grado)

def evaluar(c, u, modo):
    return [pol(c, entrada(u, x, modo)) - t for x, t in zip(UNIDADES[u][2], THETA)]

tabla = {}
for modo in ("mv", "norm"):
    for grado in (1, 2, 3, 4):
        c = agrupada(modo, grado)
        res = [r for u in UNIDADES for r in evaluar(c, u, modo)]
        loo = [r for u in UNIDADES for r in evaluar(agrupada(modo, grado, u), u, modo)]
        tabla[modo, grado] = (metricas(res), metricas(loo))
        print("%-4s g=%d ajuste RMSE=%.4f MAE=%.4f | unidad excluida RMSE=%.4f MAE=%.4f"
              % (modo, grado, *tabla[modo, grado][0], *tabla[modo, grado][1]))

assert tabla["norm", 3][1][0] < 0.5 * tabla["mv", 3][1][0]
assert tabla["norm", 3][1][0] < tabla["norm", 2][1][0]
c3 = agrupada("norm", 3)
print("coeficientes norm g=3:", [round(a, 5) for a in c3])
s = [i / 1000 for i in range(0, 961)]
v = [pol(c3, x) for x in s]
assert all(b > a for a, b in zip(v, v[1:]))   # monotona en el intervalo usado
print("rango de s calibrado: 0 a %.4f" % max(entrada(u, x, "norm") for u in UNIDADES for x in UNIDADES[u][2]))

# Dispersion entre unidades (mismas referencias)
for nombre, vals in (("aire", [UNIDADES[u][0] for u in UNIDADES]),
                     ("agua", [UNIDADES[u][1] for u in UNIDADES])):
    m = sum(vals) / 4
    sd = math.sqrt(sum((a - m) ** 2 for a in vals) / 3)
    print("%s media=%.2f mV s=%.2f mV CV=%.2f %%" % (nombre, m, sd, 100 * sd / m))
```

**Tabla 12.6 — Resultado sobre datos sintéticos (m³/m³).**

| Entrada y grado | RMSE de ajuste | MAE de ajuste | RMSE con unidad excluida | MAE con unidad excluida |
|---|---|---|---|---|
| tensión, 1 | 0,0549 | 0,0462 | 0,0585 | 0,0482 |
| tensión, 3 | 0,0388 | 0,0294 | 0,0531 | 0,0415 |
| $\nu$, 1 | 0,0499 | 0,0433 | 0,0500 | 0,0433 |
| $\nu$, 2 | 0,0222 | 0,0190 | 0,0228 | 0,0194 |
| $\nu$, 3 | 0,0125 | 0,0095 | 0,0144 | 0,0110 |
| $\nu$, 4 | 0,0103 | 0,0072 | 0,0133 | 0,0093 |

La dispersión sintética entre unidades es de 31,3 mV en aire (coeficiente de variación 3,16 %) y 23,5 mV en agua (4,53 %). Sobre la tensión, añadir grados mejora el ajuste pero no la predicción de una unidad nueva: el error dominante es entre unidades. Con $\nu$, la validación pasa a 0,0144 m³/m³ en grado 3. El grado 4 gana poco y añade libertad; se elige el 3:

$$
\hat{\theta} = -0{,}00291 + 0{,}45107\,\nu - 1{,}10129\,\nu^2 + 1{,}43892\,\nu^3
\tag{12.18}
$$

con $\hat{\theta}$ en m³/m³, válido para $\nu$ entre 0 y 0,84 y **solo** para estos datos ilustrativos. La ventaja de normalizar está construida en el generador sintético, en el que las unidades difieren sobre todo en cero y ganancia; con sondas reales debe demostrarse.

### 12.3.4 Firmware: parte numérica en aritmética entera

La Ecuación (12.18) se almacena como tabla de 29 puntos con paso de 1/32 en formato Q15 y valores en 0,0001 m³/m³, con interpolación lineal. El error máximo frente al polinomio es de 0,0006 m³/m³ para $\nu \ge 1/32$ y de 0,0020 m³/m³ en el primer tramo, donde el polinomio ligeramente negativo se recorta a cero. Los puntos por encima de $\nu = 0{,}84$ solo cierran el último tramo: la función devuelve un estado de fuera de rango.

```c
/* Parte pura (C11, sin ESP-IDF): indice normalizado, compensacion y tabla.
 * Suposiciones: x_aire_mv y x_agua_mv se midieron con el mismo nodo, divisor y
 * atenuacion; kappa_uv_c se identifico experimentalmente (no consta en fuentes).
 * La tabla procede de DATOS SINTETICOS: sustituirla por la calibracion propia.
 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define SONDA_N 29
#define SONDA_PASO_Q15 1024
#define SONDA_S_CAL_MAX_Q15 27519 /* s = 0,8398: maximo calibrado */

static const uint16_t SONDA_TABLA_E4[SONDA_N] = {
    0, 102, 213, 309, 391, 462, 524, 581, 635, 689,
    744, 805, 873, 951, 1041, 1148, 1272, 1416, 1585, 1779,
    2001, 2255, 2542, 2867, 3230, 3634, 4084, 4580, 5126};

typedef struct {
    int32_t x_aire_mv;
    int32_t x_agua_mv;
    int32_t kappa_uv_c;  /* microvoltios por grado Celsius, con signo */
    int32_t t_ref_cc;    /* centesimas de grado */
} sonda_cal_t;

typedef enum {
    SONDA_OK = 0,
    SONDA_E_CAL,       /* referencias incoherentes */
    SONDA_E_ENTRADA,   /* lectura o temperatura imposible */
    SONDA_FUERA_RANGO  /* resultado saturado o extrapolado: no usar para control */
} sonda_status_t;

sonda_status_t sonda_theta(const sonda_cal_t *c, int32_t x_mv, int32_t t_cc,
                           uint16_t *theta_e4)
{
    if (c == NULL || theta_e4 == NULL) return SONDA_E_ENTRADA;
    int32_t span = c->x_agua_mv > 0 ? c->x_aire_mv - c->x_agua_mv : 0;
    if (span < 100 || c->x_aire_mv > 1600 || c->kappa_uv_c < -20000 || c->kappa_uv_c > 20000)
        return SONDA_E_CAL;
    if (x_mv < 0 || x_mv > 1600 || t_cc < -4000 || t_cc > 8500) return SONDA_E_ENTRADA;

    /* x_c = x - kappa (T - T_ref); uV/C * cC / 100 = uV */
    int64_t corr_uv = (int64_t)c->kappa_uv_c * ((int64_t)t_cc - c->t_ref_cc) / 100;
    int64_t xc_uv = (int64_t)x_mv * 1000 - corr_uv;
    /* Redondeo al milivoltio mas proximo (xc_uv es positivo en uso valido). */
    int64_t xc_mv = (xc_uv + 500) / 1000;
    int64_t num = ((int64_t)c->x_aire_mv - xc_mv) * 32768;
    /* Division con redondeo hacia menos infinito, igual que el modelo Python. */
    int64_t s_q = num / span;
    if (num % span < 0) s_q -= 1;

    sonda_status_t st = SONDA_OK;
    if (s_q < -655 || s_q > SONDA_S_CAL_MAX_Q15) st = SONDA_FUERA_RANGO; /* -0,02 */
    if (s_q < 0) s_q = 0;
    int64_t tope = (int64_t)(SONDA_N - 1) * SONDA_PASO_Q15;
    if (s_q > tope) s_q = tope;
    int k = (int)(s_q / SONDA_PASO_Q15);
    int32_t r = (int32_t)(s_q % SONDA_PASO_Q15);
    if (k >= SONDA_N - 1) {
        *theta_e4 = SONDA_TABLA_E4[SONDA_N - 1];
    } else {
        int32_t d = (int32_t)SONDA_TABLA_E4[k + 1] - SONDA_TABLA_E4[k];
        *theta_e4 = (uint16_t)(SONDA_TABLA_E4[k] + d * r / SONDA_PASO_Q15);
    }
    return st;
}
```

Suposiciones y modos de fallo: el módulo no detecta referencias antiguas, coeficientes de otra unidad ni un cambio de suelo; la tabla debe persistirse con identificación y suma de verificación (Sección 4.3.1). Si $x_h$ y $x_s$ se intercambian, devuelve error de calibración. El estado `SONDA_FUERA_RANGO` entrega un número saturado que **no** debe alimentar un control. Este módulo se compiló y probó en el equipo de redacción con `gcc -std=c11 -Wall -Wextra -Wpedantic -Werror`; su salida coincidió con el modelo Python de 12.5 para todas las lecturas enteras de 480 a 1010 mV con las referencias 986 y 512 mV.

### 12.3.5 Firmware: adquisición con ESP-IDF

El adaptador usa los controladores `adc_oneshot` y `adc_cali` (**F17**, **F18**). La función de alimentación se inyecta para no acoplar el módulo al circuito concreto del interruptor. El enumerador de 12 dB documentado es `ADC_ATTEN_DB_12`; las fuentes no nombran el de 6 dB, por lo que la atenuación es un argumento: `[VERIFICAR EN FUENTE: identificador de adc_atten_t correspondiente a 6 dB en ESP-IDF v6.1.1]`.

```c
/* Adaptador ESP-IDF v6.1.1 (F17, F18). Suposiciones:
 * - una sola sonda y un solo propietario de ADC_UNIT_1 (una segunda llamada a
 *   adc_oneshot_new_unit() sobre la misma unidad falla);
 * - 'alim' gobierna un interruptor de lado alto con estado seguro apagado;
 * - 'atten' la fija el llamante: 6 dB (ATTEN2) para la red de 120k/100k.
 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "esp_err.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define SONDA_M 64
#define SONDA_ESPERA_MS 500 /* margen sobre el modelo ideal de 12.2.3 */
#define SONDA_RIC_MAX_MV 15 /* umbral supuesto de dispersion intercuartil */

typedef esp_err_t (*sonda_alim_fn)(bool encender, void *ctx);

typedef struct {
    adc_oneshot_unit_handle_t adc;
    adc_cali_handle_t cali;
    adc_channel_t canal;
    sonda_alim_fn alim;
    void *alim_ctx;
} sonda_adc_t;

esp_err_t sonda_adc_iniciar(sonda_adc_t *s, int gpio, adc_atten_t atten,
                            sonda_alim_fn alim, void *alim_ctx)
{
    if (s == NULL || alim == NULL) return ESP_ERR_INVALID_ARG;
    *s = (sonda_adc_t){ .alim = alim, .alim_ctx = alim_ctx };
    esp_err_t err = alim(false, alim_ctx);
    if (err != ESP_OK) return err;

    adc_unit_t unidad;
    err = adc_oneshot_io_to_channel(gpio, &unidad, &s->canal);
    if (err != ESP_OK) return err;
    if (unidad != ADC_UNIT_1) return ESP_ERR_NOT_SUPPORTED; /* ADC2 comparte con Wi-Fi */

    adc_oneshot_unit_init_cfg_t u = { .unit_id = ADC_UNIT_1,
                                      .ulp_mode = ADC_ULP_MODE_DISABLE };
    err = adc_oneshot_new_unit(&u, &s->adc);
    if (err != ESP_OK) return err;

    adc_oneshot_chan_cfg_t ch = { .atten = atten, .bitwidth = ADC_BITWIDTH_DEFAULT };
    err = adc_oneshot_config_channel(s->adc, s->canal, &ch);
    if (err == ESP_OK) {
        adc_cali_curve_fitting_config_t cc = {
            .unit_id = ADC_UNIT_1, .chan = s->canal,
            .atten = atten, .bitwidth = ADC_BITWIDTH_DEFAULT };
        /* Sin eFuses validos devuelve ESP_ERR_NOT_SUPPORTED: no hay plan B
         * silencioso con codigos crudos. */
        err = adc_cali_create_scheme_curve_fitting(&cc, &s->cali);
    }
    if (err != ESP_OK) {
        (void)adc_oneshot_del_unit(s->adc);
        s->adc = NULL;
    }
    return err;
}

static void ordenar(int *v, int n)
{
    for (int i = 1; i < n; i++) {
        int x = v[i], j = i - 1;
        while (j >= 0 && v[j] > x) { v[j + 1] = v[j]; j--; }
        v[j + 1] = x;
    }
}

/* x_mv: media del 50 % central; ric_mv: recorrido intercuartil. Solo son
 * validos si devuelve ESP_OK. La sonda queda apagada en todas las salidas. */
esp_err_t sonda_adc_medir(sonda_adc_t *s, int32_t *x_mv, int32_t *ric_mv)
{
    if (s == NULL || s->adc == NULL || x_mv == NULL || ric_mv == NULL)
        return ESP_ERR_INVALID_ARG;
    int v[SONDA_M];
    esp_err_t err = s->alim(true, s->alim_ctx);
    if (err == ESP_OK) vTaskDelay(pdMS_TO_TICKS(SONDA_ESPERA_MS));

    for (int i = 0; err == ESP_OK && i < SONDA_M; i++) {
        int crudo = 0;
        err = adc_oneshot_read(s->adc, s->canal, &crudo);
        if (err == ESP_OK && (crudo <= 0 || crudo >= 4095))
            err = ESP_ERR_INVALID_RESPONSE; /* saturado, abierto o en corto */
        if (err == ESP_OK)
            err = adc_cali_chan_raw_to_voltage(s->cali, s->canal, crudo, &v[i]);
    }
    esp_err_t err_off = s->alim(false, s->alim_ctx);
    if (err != ESP_OK) return err;
    if (err_off != ESP_OK) return err_off;

    ordenar(v, SONDA_M);
    int32_t suma = 0;
    for (int i = SONDA_M / 4; i < 3 * SONDA_M / 4; i++) suma += v[i];
    *x_mv = (suma + SONDA_M / 4) / (SONDA_M / 2);
    *ric_mv = v[3 * SONDA_M / 4] - v[SONDA_M / 4];
    return *ric_mv <= SONDA_RIC_MAX_MV ? ESP_OK : ESP_ERR_INVALID_RESPONSE;
}

esp_err_t sonda_adc_cerrar(sonda_adc_t *s)
{
    if (s == NULL || s->adc == NULL) return ESP_ERR_INVALID_ARG;
    esp_err_t e0 = s->alim(false, s->alim_ctx);
    esp_err_t e1 = adc_cali_delete_scheme_curve_fitting(s->cali);
    esp_err_t e2 = adc_oneshot_del_unit(s->adc);
    s->adc = NULL;
    return e0 != ESP_OK ? e0 : (e1 != ESP_OK ? e1 : e2);
}
```

Notas de integración y fallos conocidos:

- `adc_oneshot_read()` no se llama desde una interrupción y puede devolver `ESP_ERR_TIMEOUT`, en cuyo caso el dato no es válido (**F17**).
- Las funciones de conversión que reciben un descriptor de calibración no son seguras entre tareas (**F18**); esta estructura pertenece a una sola tarea.
- La API de lectura no está pensada para ejecutarse con la caché desactivada, lo que ocurre al borrar o escribir Flash, por ejemplo durante una OTA (**F17**). Secuencie ambas actividades.
- Mientras trabaja `adc_oneshot_read()`, el generador de números aleatorios que usa el ADC como fuente produce resultados menos aleatorios (**F17**); no solape medidas con generación de claves.
- Las 64 conversiones seguidas no son independientes si el ruido está correlacionado. El promedio reduce ruido aleatorio, **no** el error de ±10 mV ni un sesgo de la sonda.
- El rechazo de códigos 0 y 4095 detecta saturación. Un cable abierto deja el pin en cero a través de $R_b$; la comprobación de plausibilidad frente a $x_h$ la completa la capa numérica.
- El umbral de 15 mV de recorrido intercuartil y la espera de 500 ms son supuestos que deben fijarse en banco.
- El filtro IIR descrito en **F08** (sección 39.3.7.7) pertenece al controlador digital de modo continuo; este adaptador no lo usa.

El adaptador solo se compiló contra **declaraciones sustitutas** escritas para comprobar sintaxis y tipos básicos. **No se compiló con ESP-IDF ni se ejecutó en hardware.**

---

### 12.3.6 Erratas y discrepancias detectadas en las fuentes primarias

1. **Electrodo ausente (F16):** el esquemático V1.0 no dibuja el elemento sensor ni su punto de conexión, de modo que ningún componente representado depende de la humedad (Sección 12.2.2).
2. **Rotulado del regulador (F16):** el terminal de masa del `XC6206P302` aparece rotulado `ADJ`.
3. **Versión de la placa (F15 y F16):** las fuentes oficiales incorporadas describen el `SEN0193` y el esquemático V1.0; ninguna documenta una variante «v1.2».


## 12.4 Decisiones técnicas, modos de fallo conocidos y criterios de mitigación

**Tabla 12.7 — Matriz de decisiones, fallos y mitigaciones.**

| Subsistema | Decisión incorrecta | Modo de fallo | Mitigación verificable |
|---|---|---|---|
| Compra | Asumir que «v1.2» equivale a **F16** | Curva, consumo o dinámica distintos entre lotes | Inspección frente a la Tabla 12.2 y calibración por lote |
| Alimentación | Alimentar desde un GPIO | Menos de 3,3 V y salida dependiente de la carga | Interruptor de lado alto con estado seguro apagado |
| Arranque | Salida directa al pin | Banda 1,4 a 2,0 V en los primeros 5 ms, incluso tras apagar | Divisor con máximo bajo 1,4 V, o aislamiento activado tras arrancar |
| Dinámica | Leer a los pocos milisegundos | Sesgo por `C3` y $R_{\text{car}}$ | Espera medida en banco para subida y bajada |
| ADC | Usar `ADC2` con radio | Fallos o conflictos de acceso | `ADC1` |
| ADC | Convertir códigos con 1100 mV | Error de ganancia de hasta ±9,1 % | Esquema de calibración por *eFuses*; fallar si no existe |
| Ruido | Confundir 12 bits con exactitud | Umbrales con resolución ficticia | Presupuesto de incertidumbre |
| Radio | Medir transmitiendo | Condición distinta de la caracterizada | Medir con radio inactiva |
| Calibración | Una curva en mV para todas las unidades | Error entre unidades no corregido | Referencias propias y validación con unidades excluidas |
| Calibración | Polinomio fuera de su intervalo | Humedad no física o no monótona | Estado de fuera de rango |
| Temperatura | Aplicar un $\kappa_T$ genérico | Corrección que agrega error | Identificación propia y comparación con y sin corrección |
| Energía | Dejar la sonda encendida | 5 mA permanentes | Excitación conmutada y apagado en todas las salidas de error |
| Campo | Cortar y reiniciar en rápida sucesión | `C3` aún cargado | Divisor; descarga o espera según la Ecuación (12.11) |

La confirmación de campo no se agota en la calibración inicial. La verificación periódica frente a una referencia, la salinidad, el contacto con el suelo y la degradación del recubrimiento de la sonda requieren datos que las fuentes de este libro no contienen: `[VERIFICAR EN FUENTE: deriva en servicio y vida útil del recubrimiento del SEN0193]`.

---

## 12.5 Caso de estudio cuantitativo: lectura, incertidumbre y decisión en un nodo nuevo

### Planteamiento del problema

Datos **sintéticos e ilustrativos**. Un nodo nuevo, que no participó en el ajuste, registró $x_s = 970$ mV y $x_h = 500$ mV a 25 °C. En campo mide $x = 668$ mV con el medio a $T = 31$ °C. La consigna de inicio de riego es $\theta_{on} = 0{,}22$ m³/m³, valor de ejemplo. Una muestra sellada medida entre 10 y 40 °C permite identificar $\kappa_T$. Se supone una desviación de ruido de 2 mV con 32 conversiones útiles, $u(\kappa_T) = 0{,}2$ mV/°C y $u_{\text{ref}} = 0{,}010$ m³/m³. Como incertidumbre del modelo se toma el RMSE con unidad excluida, 0,0144 m³/m³.

### Resolución paso a paso

#### Paso 1 — Compensación térmica

La regresión de las cinco temperaturas produce $\kappa_T = -1{,}159$ mV/°C con desviación residual de 0,28 mV. Por la Ecuación (12.14), $x_c = 668 + 1{,}1587 \times 6 = 674{,}95$ mV.

#### Paso 2 — Índice y humedad estimada

Sin compensar, $\nu = 0{,}6426$ y $\hat{\theta} = 0{,}2143$ m³/m³. Compensando, $\nu = 0{,}6278$ y la tabla entrega $\hat{\theta} = 0{,}2022$ m³/m³. La corrección vale 0,012 m³/m³.

#### Paso 3 — Presupuesto de incertidumbre

En el punto de trabajo, $d\hat{\theta}/dx$ tiene magnitud 0,00164 m³/m³ por mV.

**Tabla 12.8 — Componentes de incertidumbre (sintéticas salvo el límite del ADC).**

| Componente | Origen | Contribución en m³/m³ |
|---|---|---|
| Modelo | validación con unidad excluida | 0,0144 |
| ADC | ±10 mV (**F07**), rectangular | 0,0095 |
| Ruido | 2 mV supuesto y 32 conversiones | 0,0006 |
| Temperatura | $u(\kappa_T)$ y 6 °C | 0,0020 |
| Referencia | supuesta | 0,0100 |
| Combinada $u_c$ |  | 0,0200 |
| Expandida $U_{95}$ |  | 0,0400 |

El ±10 mV se aplica íntegro aunque parte del error sistemático del ADC se cancele al calibrar $x_s$ y $x_h$ con el mismo nodo; es una elección conservadora. Puede además haber solapamiento entre la incertidumbre de referencia y el RMSE de validación. La propagación no incluye la incertidumbre de $x_s$ y $x_h$, el contacto sonda-suelo, la salinidad ni la heterogeneidad espacial, de modo que **no** es la incertidumbre de la humedad de una parcela.

#### Paso 4 — Alternativa sin divisor

Con conexión directa en `ATTEN3` y la hipótesis simplificadora de que la curva conserva su forma al escalar la señal por $1/\beta$, la componente del ADC sube a 0,0215 m³/m³, 2,27 veces la anterior, y $U_{95}$ a 0,056 m³/m³. La hipótesis es aproximada, porque al quitar el divisor cambia también la carga del detector.

#### Paso 5 — Decisión

El intervalo $\hat{\theta} \pm U_{95}$ va de 0,162 a 0,242 m³/m³ y **contiene** $\theta_{on} = 0{,}22$. Aunque la estimación puntual está por debajo de la consigna, la medida no demuestra a cuál lado está la humedad. La política ante la zona de indecisión (regar, esperar o promediar sondas) es agronómica y debe fijarse antes del despliegue. Promediar 64 lecturas más no reduce las dos componentes dominantes.

#### Paso 6 — Energía

Con 0,50 s de espera y 0,05 s reservados para conversión y apagado cada 600 s, la Ecuación (12.12) da 4,58 µA medios, una cantidad comparable al consumo de sueño profundo de 7 a 8 µA del SoC (**F07**) (Sección 9.2.1). Reducir la espera exige la captura de asentamiento del protocolo.

### Script reproducible del caso de estudio

```python
# Caso de estudio 12.5. DATOS SINTETICOS E ILUSTRATIVOS.
import math
C = [-0.00291, 0.45107, -1.10129, 1.43892]       # polinomio theta(s) de 12.3.3

def g(s):  return sum(a * s ** i for i, a in enumerate(C))
def dg(s): return sum(i * a * s ** (i - 1) for i, a in enumerate(C) if i)

# Tabla de firmware: s en Q15, paso 1024 (1/32), theta en 1e-4 m3/m3
TABLA = [max(0, round(1e4 * g(k / 32))) for k in range(29)]
print("TABLA =", TABLA)
assert TABLA[0] == 0 and TABLA[-1] == 5126 and all(b >= a for a, b in zip(TABLA, TABLA[1:]))

def theta_fw(x_mv, x_s, x_h):
    s_q = (x_s - x_mv) * 32768 // (x_s - x_h)
    s_q = min(max(s_q, 0), 28 * 1024)
    k, r = divmod(s_q, 1024)
    if k == 28:
        return TABLA[28]
    return TABLA[k] + (TABLA[k + 1] - TABLA[k]) * r // 1024

peor = max(abs(theta_fw(x, 986, 512) / 1e4 - max(0.0, g((986 - x) / 474)))
           for x in range(590, 987))
print("error maximo tabla frente a polinomio: %.5f m3/m3" % peor)
resto = max(abs(theta_fw(x, 986, 512) / 1e4 - g((986 - x) / 474))
            for x in range(590, 971))          # s >= 1/32
print("error maximo para s >= 1/32: %.5f" % resto)
assert peor < 0.0021 and resto < 0.0007

# Coeficiente termico (muestra fija, 5 temperaturas; SINTETICO)
T = [10.0, 17.5, 25.0, 32.5, 40.0]
X = [702.0, 693.5, 684.6, 676.4, 667.1]
mt, mx = sum(T) / 5, sum(X) / 5
kappa = sum((a - mt) * (b - mx) for a, b in zip(T, X)) / sum((a - mt) ** 2 for a in T)
res = [b - mx - kappa * (a - mt) for a, b in zip(T, X)]
s_res = math.sqrt(sum(r * r for r in res) / 3)
print("kappa=%.4f mV/C  s_res=%.3f mV" % (kappa, s_res))
assert -1.18 < kappa < -1.14

# Nodo nuevo
x_s, x_h, x, Ts = 970, 500, 668, 31.0
xc = x - kappa * (Ts - 25.0)
s0, s1 = (x_s - x) / (x_s - x_h), (x_s - xc) / (x_s - x_h)
th0, th1 = theta_fw(x, x_s, x_h) / 1e4, theta_fw(round(xc), x_s, x_h) / 1e4
print("x_c=%.2f mV s=%.4f -> %.4f  theta sin comp=%.4f  con comp=%.4f" % (xc, s0, s1, th0, th1))
sens = dg(s1) / (x_s - x_h)                       # m3/m3 por mV
u = {
    "modelo": 0.0144,                             # RMSE con unidad excluida
    "adc": sens * 10 / math.sqrt(3),              # F07 T.5-6, rectangular
    "ruido": sens * 2.0 / math.sqrt(32),          # sigma 2 mV supuesta, 32 utiles
    "temp": sens * 0.2 * abs(Ts - 25.0),          # u(kappa)=0,2 mV/C supuesta
    "referencia": 0.010,                          # supuesta
}
uc = math.sqrt(sum(v * v for v in u.values()))
U95 = 2 * uc
print("sens=%.6f por mV" % sens)
print({k: round(v, 5) for k, v in u.items()})
print("u_c=%.4f U95=%.4f" % (uc, U95))
sens_dir = dg(s1) / ((x_s - x_h) / (100 / 220))
u_dir = sens_dir * 50 / math.sqrt(3)
uc_dir = math.sqrt(uc**2 - u["adc"]**2 + u_dir**2)
print("sin divisor ATTEN3: u_adc=%.4f u_c=%.4f U95=%.4f" % (u_dir, uc_dir, 2 * uc_dir))
th_on = 0.22
print("intervalo %.4f..%.4f frente a theta_on=%.2f" % (th1 - U95, th1 + U95, th_on))
assert th1 - U95 < th_on < th1 + U95
assert 2.2 < u_dir / u["adc"] < 2.3
# Autonomia: 5 mA (F15) durante 0,55 s cada 600 s
t_on = 0.50 + 0.05
print("I media sonda %.3f uA" % (5e-3 * t_on / 600 * 1e6))
assert abs(5e-3 * t_on / 600 * 1e6 - 4.5833) < 1e-3
```

### Conclusiones del caso

1. El divisor reduce la componente del ADC y resuelve la restricción de arranque, a cambio de exigir calibración con el circuito final.
2. El modelo y la referencia dominan el presupuesto: la siguiente inversión va a la calibración, no a más bits.
3. La temperatura corrige 0,012 m³/m³ en este ejemplo, pero ese beneficio solo existe si $\kappa_T$ representa a la unidad y al medio reales.
4. La salida del firmware debe incluir $\hat{\theta}$, estado de validez y versión de calibración, además de $x$ y $T$ crudos para recalcular (Sección 14.2.5).

---

## 12.6 Autoevaluación técnica

### A. Preguntas de diseño y concepto

**A1.** Un informe afirma que «el esquemático V1.0 muestra la sonda en paralelo con `C3`». Evalúelo.

*Criterio de verificación:* **F16** no dibuja ninguna sonda. `C3` (1 µF) está con `R1` entre la salida y `GND`. La conexión del electrodo queda `[VERIFICAR EN DATASHEET: nodo del electrodo sensor]`; cualquier ubicación es hipótesis hasta comprobar continuidad.

**A2.** ¿Por qué la respuesta del módulo puede ser más lenta al humedecerse que al secarse en el modelo de 12.2.4?

*Criterio de verificación:* Al humedecerse, en el modelo sube $C_{\text{son}}$ y la salida debe bajar; si el salto es grande, `D1` se bloquea y `C3` se descarga solo por $R_{\text{car}}$. Al secarse, el diodo inyecta carga a través de `R2`, con una resistencia mucho menor.

**A3.** Un diseñador conecta la salida a `GPIO4` sin divisor y afirma que, como la sonda está apagada al arrancar, se cumple **F01**. ¿Qué escenario lo contradice?

*Criterio de verificación:* Un reinicio inmediatamente después de apagar o durante la medida, con `C3` descargándose: desde 2,357 V la salida está entre 2,0 y 1,4 V de 0,164 a 0,521 s. Se requiere divisor, aislamiento posterior al arranque o descarga garantizada.

**A4.** ¿Por qué un RMSE de ajuste bajo no basta para liberar una curva?

*Criterio de verificación:* Mide la capacidad de reproducir los datos usados. Debe comprobarse con unidades o muestras excluidas, la monotonía, el intervalo válido y la temperatura; en la Tabla 12.6 la tensión pasa de 0,0388 a 0,0531 al excluir unidades.

**A5.** Una lectura tiene resolución ideal de 0,537 mV. ¿Puede informarse $\hat{\theta}$ con exactitud de 0,001 m³/m³?

*Criterio de verificación:* No. El error calibrado del ADC es ±10 mV y en el caso 12.5 $U_{95} = 0{,}040$ m³/m³. La resolución numérica de la tabla no mejora la exactitud.

### B. Problemas cuantitativos

**B1.** En una placa de terceros `C5` mide 520 pF y las resistencias coinciden con **F16**. Estime $f_{555}$ ideal.

*Criterio de verificación:* Por la Ecuación (12.2), $f_{555} = 869{,}6 \times 470/520 = 786{,}0$ kHz.

**B2.** Calcule $V_{\text{sal},0}$ con $V_D = 0{,}5$ V y $R_{\text{car}} = 1$ MΩ.

*Criterio de verificación:* Ecuación (12.7): $2{,}5 \times (0{,}5467 \times 10^6)/(10^4 + 0{,}5467 \times 10^6) = 2{,}455$ V.

**B3.** Convierta $D_{\text{ADC}} = 2048$ en `ATTEN2` con la fórmula ideal e indique si el resultado es una medida calibrada.

*Criterio de verificación:* Ecuación (12.8): $(1100/0{,}50) \times 2048/4095 = 1100{,}3$ mV. No está calibrada: ignora la referencia real y las correcciones por *eFuses*.

**B4.** Sin divisor y con $V_0 = 2{,}5$ V, determine el intervalo en que la salida decae por la banda prohibida.

*Criterio de verificación:* Ecuación (12.11) con 1 s: de $\ln(2{,}5/2{,}0) = 0{,}223$ s a $\ln(2{,}5/1{,}4) = 0{,}580$ s.

**B5.** Con $x_s = 986$ mV, $x_h = 512$ mV, $T = T_{\text{ref}}$ y $x = 700$ mV, ejecute a mano la interpolación entera.

*Criterio de verificación:* $\nu_{Q15} = \lfloor 286 \times 32768/474 \rfloor = 19771$; $k = 19$, resto 315; $1779 + \lfloor (2001 - 1779) \times 315/1024 \rfloor = 1847$, es decir, 0,1847 m³/m³.

---

## 12.7 Resumen de estado

1. **F16** (V1.0) confirma regulador de 3,0 V, astable `TLC555CDR` y detector `D1`, `R2`, `C3` y `R1` con constante de descarga de 1 s, pero no dibuja el electrodo; toda placa «v1.2» se trata como compatible de terceros pendiente de inspección.
2. Un divisor de 120 kΩ y 100 kΩ con 100 nF en un pin de `ADC1` limita el pin a 1364 mV, permite `ATTEN2` (±10 mV en las condiciones de **F07**) y cumple pasivamente la restricción de arranque, pero modifica la curva y obliga a calibrar con él.
3. La sonda se excita por un interruptor de lado alto, se espera un asentamiento medido en banco y se apaga en todas las rutas; la calibración por *eFuses* es obligatoria y el promedio no elimina errores sistemáticos.
4. La curva se aplica sobre un índice normalizado por unidad, con corrección térmica identificada, validación con unidades excluidas, tabla entera monótona y estado de fuera de rango; todas las cifras de ajuste de este capítulo son sintéticas.
5. Cada $\hat{\theta}$ se entrega con validez e incertidumbre, y el Capítulo 13 aborda cómo mantener en pie, ante fallos de cable, bus y descargas, la cadena de sensores construida en este módulo.
