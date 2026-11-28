Este documento **no trae resultados**: trae el concepto, la fórmula, de dónde sacar cada dato y una tabla vacía para que hagas el cálculo. Los resultados son tuyos y van al repositorio como evidencia.

## Reglas para entregar cada cálculo

1. **Un archivo por cálculo** en `docs/calculos/` (Markdown, hoja de cálculo o un notebook de Python/Jupyter).
2. **Unidades en cada número.** Convierte todo al Sistema Internacional antes de operar (mm → m, L/min → m³/s, kPa → Pa).
3. **Cita la fuente de cada dato:** hoja de datos (_datasheet_) con página, medición propia con fecha, u Open-Meteo con la fecha consultada.
4. **Haz una estimación a ojo antes de calcular.** Si el resultado se aleja mucho de tu estimación, revisa unidades.
5. **Cierra con una verificación:** compara el cálculo con una medición real (las mediciones M1–M5 están en [04](../04-ingenieria-aplicada.md)). Si no coinciden, explica por qué: ahí está la ingeniería.

**Herramientas:** calculadora, una hoja de cálculo (LibreOffice Calc) o Python con `numpy` y `pandas`. Para las gráficas, Grafana o `matplotlib`.

**Cómo leer las fórmulas:** `R_DS(on)` es R con subíndice "DS(on)" (el subíndice es parte del nombre) · `·` y `×` multiplican · `/` y las rayas `───` dividen · `²` `⁴` son potencias · `√` raíz cuadrada · `Σ` suma de todos los valores · `x̄` promedio · `Δ` "cambio de" · `≈` aproximadamente · `ρ` densidad · `μ` viscosidad · `σ` desviación estándar · `π` ≈ 3,1416.

---

## 1. Electricidad y electrónica (fase 5)

### 1.1 Corriente y fuente de 12 V

**Física:** potencia eléctrica y ley de Ohm.

```
P = V · I          V = I · R
```

**Datos:** corriente de la bomba (ficha: 0,5–0,7 A) y de cada válvula (**mídela** con el multímetro en el rango de 10 A, en serie con la válvula).

| Carga                                        | Corriente medida (A) | Potencia (W) |
| -------------------------------------------- | -------------------- | ------------ |
| Bomba                                        |                      |              |
| Válvula huerta                               |                      |              |
| Válvula ornamentales                         |                      |              |
| **Peor caso simultáneo** (bomba + 1 válvula) |                      |              |

**Tu cálculo:** ¿la fuente de 12 V 2 A alcanza? ¿Con qué margen (%)? ¿Y si por un error de firmware se abrieran las 2 válvulas a la vez?

### 1.2 Calor en el MOSFET

**Física:** efecto Joule y resistencia térmica.

```
P_MOSFET = I² · R_DS(on)          ΔT = P_MOSFET · Rθ_JA
```

**Datos (hoja de datos del IRLZ44N):** `R_DS(on)` al voltaje de compuerta que da el ESP32 (busca la curva para `V_GS` cercano a 3,3 V, no el valor a 10 V) y `Rθ_JA` (sin disipador).

| Dato                            | Valor | Fuente (página de la hoja de datos) |
| ------------------------------- | ----- | ----------------------------------- |
| `R_DS(on)` a `V_GS` ≈ 3,3 V |       |                                     |
| `Rθ_JA`                 |       |                                     |
| Corriente de la bomba           |       |                                     |

**Tu cálculo:** potencia disipada y aumento de temperatura. ¿Hace falta disipador? Compara con el mismo cálculo para un IRF520 a 3,3 V: ahí está la justificación del ADR.

### 1.3 Por qué el diodo flyback

**Física:** inducción. Una bobina se opone a cambios bruscos de corriente:

```
         di
V = L · ────
         dt
```

**Para entender (no hace falta un número exacto):** cuando el MOSFET corta, la corriente intenta ir de 0,6 A a 0 en microsegundos. Con cualquier inductancia razonable, ¿qué pasa con `di/dt` y con `V`? Compáralo con el voltaje máximo drain-source del IRLZ44N. Si quieres verlo, simúlalo en **Falstad** con y sin diodo.

### 1.4 Divisor de voltaje del caudalímetro

```
                R₂
Vout = Vin · ─────────
             R₁ + R₂
```

**Datos:** `Vin` = 5 V (salida del YF-S401), `R₁` = 10 kΩ (arriba), `R₂` = 20 kΩ (abajo).

**Tu cálculo:** `Vout`. Compáralo con el voltaje máximo permitido en un GPIO del ESP32-S3 (búscalo en su hoja de datos). ¿Queda margen? Si el margen te parece poco, ¿qué valores de resistencias usarías?

### 1.5 Energía y costo del servidor (01, sección 7)

```
E = P · t

P_prom = D · P_despierto + (1 − D) · P_suspendido
```

donde `D` es la fracción del tiempo despierto (_duty cycle_).

| Dato                 | Valor    | Fuente                                      |
| -------------------- | -------- | ------------------------------------------- |
| `P_despierto` (W)  |          | `powertop`, fase 0                          |
| `P_suspendido` (W) |          | Medición con el PC suspendido (ver la nota) |
| `D`                  |          | Tu ciclo (p. ej. 10 min de cada 60)         |
| Tarifa (COP/kWh)     | 1.016,94 | Enel, nov. 2026                             |

**Tu cálculo:** kWh/mes y COP/mes, en modo 24/7 y en modo ahorro. ¿Cuántos meses tardaría una Raspberry Pi 5 (COP 481.950) en "pagarse" con su menor consumo? Reemplaza en [01](../01-servidor-pc.md) los valores estimados por los tuyos.

> El consumo suspendido no se puede medir con `powertop`. Mide la descarga de la batería en una hora de suspensión (`upower -i` antes y después, en Wh) o usa un medidor de enchufe.

---

## 2. Señales, ADC y sensores (fase 1)

### 2.1 Resolución del ADC

El ADC del ESP32-S3 es de 12 bits:

```
niveles = 2¹²          LSB = V_fondo_de_escala / 2¹²
```

**Dato:** el fondo de escala depende de la atenuación configurada (búscalo en la documentación de ESP-IDF para el ESP32-S3).

**Tu cálculo:** milivoltios por nivel. Después, con tu calibración (`raw_seco`, `raw_mojado`), ¿cuántos puntos de humedad (%) vale **un** nivel del ADC?

### 2.2 Calibración de 2 puntos (interpolación lineal)

```
           raw_seco − raw
h (%) = ───────────────────── × 100
        raw_seco − raw_mojado
```

recortado a [0, 100]. (El sensor capacitivo da un valor **más bajo** cuanto más húmedo.)

| Sensor       | `raw_seco` (aire) | `raw_mojado` (agua) | Lectura de prueba | % calculado |
| ------------ | ------------------- | --------------------- | ----------------- | ----------- |
| Huerta 1     |                     |                       |                   |             |
| Huerta 2     |                     |                       |                   |             |
| Ornamental 1 |                     |                       |                   |             |
| Ornamental 2 |                     |                       |                   |             |
| Suculenta    |                     |                       |                   |             |

**Pregunta:** ¿por qué cada sensor necesita su propia calibración, si son el mismo modelo?

### 2.3 Promediar para bajar el ruido

Si el ruido es aleatorio e independiente, promediar `n` muestras reduce la desviación estándar así:

```
σ_promedio = σ / √n
```

**Tu cálculo:** con la `σ` de 1 muestra que midas en M1, ¿cuánto queda con 16 muestras? Luego **mídelo** (30 promedios de 16 muestras) y compara. Si no baja como dice la fórmula, el ruido no es independiente: ¿qué podría causarlo (Wi-Fi, fuente, cable largo)?

### 2.4 Rango del sensor de luz BH1750

Según su hoja de datos, en modo de alta resolución:

```
lux = (cuentas / 1,2) × (69 / MTreg)
```

con cuentas de 0 a 65.535 y MTreg entre 31 y 254 (69 por defecto).

**Tu cálculo:** lux máximos y lux por cuenta con MTreg = 69 y con MTreg = 31. Compara tu máximo con el "~100.000 lx" de la ficha de Electronilab. Si no coincide, ¿por qué podría ser?

### 2.5 Señal Wi-Fi: dBm y pérdida en espacio libre

```
P_mW = 10^(dBm / 10)

FSPL_dB = 20 · log₁₀(d_km) + 20 · log₁₀(f_MHz) + 32,44
```

**Datos:** distancia del PC a los nodos (mídela), frecuencia 2.437 MHz (canal 6, o el canal que uses), RSSI medido por cada nodo.

| Nodo   | Distancia (m) | FSPL calculada (dB) | RSSI medido (dBm) |
| ------ | ------------- | ------------------- | ----------------- |
| nodo-a |               |                     |                   |
| nodo-b |               |                     |                   |

**Tu cálculo:** ¿cuántos mW son −75 dBm comparados con −50 dBm? La diferencia entre lo que predice el espacio libre y lo que mides es la atenuación de paredes, teja y cuerpos: estímala.

---

## 3. Hidráulica (fase 5)

### 3.1 Caudal y tiempo de riego

```
Q = V / t          t_riego = V_dosis / Q_gotero
```

**Datos:** los ml por gotero en 20 s de la medición M4.

| Gotero | Zona         | ml en 20 s (promedio de 3) | Q (ml/s) | Dosis objetivo (ml) | Tiempo necesario (s) |
| ------ | ------------ | -------------------------- | -------- | ------------------- | -------------------- |
| H1     | Huerta       |                            |          |                     |                      |
| H2     | Huerta       |                            |          |                     |                      |
| O1     | Ornamentales |                            |          |                     |                      |
| O2     | Ornamentales |                            |          |                     |                      |

**Tu cálculo:** como todos los goteros de una zona riegan a la vez, ¿qué gotero manda en el tiempo de riego? ¿Cómo ajustas los demás para que no se pasen? De aquí sale el **máximo duro** de segundos por zona (p. ej. el doble del tiempo normal).

### 3.2 Presión hidrostática y sifón

```
P = ρ · g · h
```

con `ρ` = 1.000 kg/m³ y `g` = 9,81 m/s². Equivalencia útil: 1 bar = 100 kPa.

**Tu cálculo:**

1. ¿Cuántos metros de columna de agua son 1 bar? ¿Y los 0,02 MPa que necesitan las válvulas para abrir?
2. Mide la altura `h` entre la superficie del agua del bidón y el gotero más bajo. ¿Qué presión empujaría el agua si el bidón quedara **por encima**? Con eso explica por qué existe el riesgo de sifón y por qué el bidón va abajo.

### 3.3 Pérdidas en la manguera: ¿flujo laminar o turbulento?

**Número de Reynolds:**

```
v = Q / A = Q / (π · D² / 4)          Re = ρ · v · D / μ
```

con `D` = 0,004 m (diámetro interior de la manguera 4/7) y `μ` ≈ 1,0 × 10⁻³ Pa·s (agua a 20 °C). Si `Re` < ~2.300, el flujo es laminar.

**Si es laminar, pérdida de presión en un tramo recto (Hagen-Poiseuille):**

```
ΔP = 128 · μ · L · Q / (π · D⁴)
```

**Datos:** el caudal total de una zona (de 3.1) y el largo de la manguera principal de esa zona (de tu modelo 3D o medido).

**Tu cálculo:** `Re` y `ΔP` en kPa. Compara `ΔP` con la presión que da la bomba (1–2,5 kg/cm² según la ficha; convierte a kPa). ¿La manguera se "come" una parte importante de la presión? Fíjate en el exponente de `D`: ¿qué pasaría con una manguera de la mitad del diámetro?

### 3.4 Uniformidad del riego (para M4)

```
x̄  = (1 / n) · Σ xᵢ                       (promedio)
s  = √( Σ (xᵢ − x̄)² / (n − 1) )           (desviación estándar)
CV = s / x̄                                (coeficiente de variación)
```

**Uniformidad de distribución:**

```
      promedio del 25 % de goteros con menos agua
DU = ─────────────────────────────────────────────
                promedio de todos
```

**Tu cálculo:** CV de las 3 repeticiones de cada gotero (¿el riego es repetible?) y DU de cada zona antes y después de ajustar los goteros. Con pocos goteros, "el 25 % más bajo" puede ser 1 o 2: dilo en el documento.

### 3.5 Autonomía del bidón

```
días = V_bidón / Σ (consumo diario de todas las macetas)
```

**Tu cálculo:** con las dosis y los riegos por día reales de las 2 zonas, ¿cada cuántos días hay que rellenar? ¿Y en una ola de calor (ET0 alta)? Si sale menos de 2 días, ¿qué cambias?

---

## 4. Agronomía y clima (fases 1 y 5)

### 4.1 Cuánta agua pierde una maceta: ET0 → ETc → litros

```
ETc = Kc · ET0
```

y como 1 mm de lámina de agua sobre 1 m² es 1 litro:

```
V_día (L) = ETc (mm) × A_maceta (m²)          A_maceta = π · r²
```

**Datos:** ET0 diaria de Open-Meteo (`et0_fao_evapotranspiration`), `Kc` del cultivo (tabla de coeficientes de cultivo de la guía FAO-56; búscala para lechuga, cilantro, etc.) y el radio de la boca de cada maceta.

| Maceta | Cultivo | `Kc` (fuente) | Radio (m) | Área (m²) | ET0 del día (mm) | Litros/día estimados |
| ------ | ------- | -------------- | --------- | --------- | ---------------- | -------------------- |
|        |         |                |           |           |                  |                      |

**Ojo:** la ET0 de Open-Meteo es para campo abierto. Bajo la teja hay menos sol y menos viento. **Verificación:** compara tu estimado con la tasa de secado real (M5). El cociente "real ÷ estimado" es un factor de corrección propio de tu patio.

### 4.2 Déficit de presión de vapor (VPD)

Con la ecuación de FAO-56 para la presión de saturación (T en °C, resultado en kPa):

```
es(T) = 0,6108 · exp( 17,27 · T / (T + 237,3) )     (presión de saturación)
ea    = es · HR / 100                              (presión real)
VPD   = es − ea
```

**Datos:** temperatura y humedad relativa del AHT20.

**Tu cálculo:** VPD bajo la teja a las 7:00, 13:00 y 18:00 de un mismo día. Compáralo con `vapour_pressure_deficit` de Open-Meteo a las mismas horas. ¿El aire bajo la teja es más seco o más húmedo que afuera? Eso afecta las reglas de la fase 5 (umbral de VPD > 1,6 kPa).

### 4.3 Luz para cultivos: PPFD y DLI

**Bajo la teja (BH1750):**

```
PPFD ≈ lux / 54          (µmol/m²/s, aproximación para luz solar)
```

```
DLI = Σ (PPFDᵢ · Δt) / 10⁶          (mol/m²/día)
```

con `Δt` = 300 s si mides cada 5 min.

**Exterior (Open-Meteo, `shortwave_radiation` en W/m², promedio horario):**

```
PAR ≈ 0,48 · SW          PPFD ≈ 4,57 · PAR
```

(aproximaciones usuales: ~48 % de la radiación solar es fotosintética, y 1 W/m² de PAR ≈ 4,57 µmol/m²/s). Para el DLI horario, `Δt` = 3.600 s.

**Tu cálculo (es la medición M2):** DLI bajo teja, DLI exterior y transmitancia (cociente) durante 7 días. Con tu DLI promedio, elige los cultivos de la tabla de la [fase 5](../fases/fase-5-alertas-riego.md#huerta-qué-sembrar-bajo-la-teja).

**Pregunta:** ¿qué error introduce usar 54 si la luz bajo la teja es **reflejada** (en parte de paredes de colores) y no sol directo?

### 4.4 Temperatura bajo la teja

**Física:** una teja calentada por el sol irradia calor hacia abajo (radiación térmica, ley de Stefan-Boltzmann, `P ∝ T⁴` en kelvin) y calienta el aire por convección. No hace falta calcularlo: **mídelo**.

**Tu cálculo:** diferencia diaria máxima entre AHT20 (bajo la teja) y `temperature_2m` (Open-Meteo), y a qué hora ocurre. ¿Coincide con la hora de máxima radiación?

---

## 5. Control (fase 5)

### 5.1 Control on-off con histéresis: cada cuánto se riega

Sin histéresis, el control encendería y apagaría la bomba cada vez que el ruido cruza el umbral. Con histéresis, entre riegos la humedad baja de `h_alto` a `h_bajo`:

```
t_entre_riegos ≈ (h_alto − h_bajo) / tasa de secado (%/h)
```

**Tu cálculo:** con la tasa de secado de M5, ¿cada cuánto riega cada zona? ¿Respeta el "mínimo de horas entre riegos" de la tabla de la fase 5? ¿Y el "máximo de riegos por día"? Si un límite se activa seguido, o el umbral o la dosis están mal.

### 5.2 Histéresis frente a ruido

**Tu cálculo:** compara el ancho de la histéresis (15 puntos) con la incertidumbre de los sensores (M1, en ± puntos). Una regla práctica es que la histéresis sea varias veces el ruido. ¿Cuántas veces es en tu caso?

### 5.3 Tasa de secado: regresión lineal por mínimos cuadrados

```
     Σ (tᵢ − t̄) · (hᵢ − h̄)
m = ────────────────────────
         Σ (tᵢ − t̄)²
```

`m` es la pendiente en %/h (negativa: la tierra se seca). Con `numpy.polyfit(t, h, 1)` o la función PENDIENTE de la hoja de cálculo.

**Tu cálculo:** la pendiente de cada maceta en 3 tramos entre riegos. Mira además el coeficiente de determinación `R²`: si es bajo, el secado no es lineal en ese tramo (por ejemplo, porque se seca más rápido de día que de noche).

---

## 6. Datos, almacenamiento y estadística (fases 1, 2 y 7)

### 6.1 Cuántas lecturas caben en la flash

```
N = tamaño de la partición (bytes) / bytes por registro

días = N · periodo (s) / 86.400
```

**Datos:** la partición LittleFS de tu tabla de particiones y el tamaño de **tu** formato de registro (súmalo campo por campo: `seq`, `ts`, las lecturas, etc.).

**Tu cálculo:** `N` y días de autonomía. El plan dice "~65.000 lecturas, más de 200 días": ¿se cumple con tu formato? Si usas JSON en vez de binario, ¿cuánto cambia?

### 6.2 Tamaño de la base de datos en un año

```
filas/año = métricas por lectura × (86.400 / periodo) × 365 × nodos
```

**Tu cálculo:** filas por año y GB aproximados (estima bytes por fila; después compáralo con `SELECT pg_size_pretty(hypertable_size('readings'));`). ¿Cuánto ahorra la compresión de TimescaleDB? ¿Cabe en el SSD de 128 GB?

### 6.3 Tasa de entrega y latencia

```
tasa de entrega = (lecturas únicas recibidas / lecturas esperadas) × 100
```

Latencia: `ts_inserción − ts_nodo`. Reporta la **mediana (p50)** y el **percentil 95 (p95)**, no el promedio. **Pregunta:** ¿por qué el promedio engaña cuando el PC estuvo 9 horas fuera de casa?

### 6.4 Reintentos con espera exponencial (_backoff_)

```
t_n = mín(t₀ · 2ⁿ, t_máx)
```

**Tu cálculo:** con `t₀` = 1 s y `t_máx` = 300 s, ¿en qué intento se llega al máximo? ¿Cuántos intentos hace un nodo en las 9 horas que el PC está fuera? ¿Por qué conviene sumar un componente aleatorio (_jitter_) cuando hay varios nodos?

---

## 7. Lista de cálculos para entregar

| #   | Cálculo                                           | Fase  | Se verifica con                          | Archivo                      |
| --- | ------------------------------------------------- | ----- | ---------------------------------------- | ---------------------------- |
| C1  | Corriente total y margen de la fuente 12 V        | 5     | Multímetro                               | `docs/calculos/C1-fuente.md` |
| C2  | Disipación del MOSFET (IRLZ44N vs IRF520)         | 5     | Tocar/medir temperatura tras 60 s        | `C2-mosfet.md`               |
| C3  | Divisor del caudalímetro                          | 5     | Multímetro en el pin                     | `C3-divisor.md`              |
| C4  | Energía y costo del servidor, 24/7 vs modo ahorro | 0 y 5 | `powertop` y batería                     | `C4-energia.md`              |
| C5  | Resolución del ADC en % de humedad                | 1     | M1                                       | `C5-adc.md`                  |
| C6  | Rango del BH1750 con MTreg 69 y 31                | 1     | Lectura real al mediodía                 | `C6-bh1750.md`               |
| C7  | FSPL vs RSSI                                      | 1     | RSSI en la telemetría                    | `C7-wifi.md`                 |
| C8  | Tiempos de riego y máximo duro por zona           | 5     | M4                                       | `C8-tiempos-riego.md`        |
| C9  | Presión hidrostática y sifón                      | 5     | Prueba de sifón (checklist de la fase 5) | `C9-sifon.md`                |
| C10 | Reynolds y pérdida en la manguera                 | 5     | Caudal al inicio vs al final de la línea | `C10-perdidas.md`            |
| C11 | Uniformidad (CV y DU)                             | 5     | M4                                       | `C11-uniformidad.md`         |
| C12 | Autonomía del bidón                               | 5     | Nivel real tras una semana               | `C12-bidon.md`               |
| C13 | ET0 → ETc → litros por maceta                     | 5     | M5 (secado real)                         | `C13-etc.md`                 |
| C14 | VPD bajo la teja vs Open-Meteo                    | 1 y 5 | AHT20                                    | `C14-vpd.md`                 |
| C15 | DLI y transmitancia de la teja                    | 1     | M2                                       | `C15-dli.md`                 |
| C16 | Tiempo entre riegos con histéresis                | 5     | Eventos de riego reales                  | `C16-histeresis.md`          |
| C17 | Capacidad de la flash                             | 1 y 2 | Prueba de 9 h sin PC                     | `C17-flash.md`               |
| C18 | Tamaño de la BD en un año                         | 2     | `hypertable_size`                        | `C18-bd.md`                  |
| C19 | Backoff de reconexión                             | 2     | Logs del nodo                            | `C19-backoff.md`             |

**Prioridad si tienes poco tiempo:** C1, C2, C8, C9, C11 y C15. Son los que respaldan la seguridad del riego y la elección de cultivos.
