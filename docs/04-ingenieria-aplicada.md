# 04 — Dónde se aplica ingeniería

Lo que separa este proyecto de un montaje casero es el método: cada decisión tiene un **requisito**, una **alternativa descartada con razones**, un **número medido** y una **prueba que la verifica**. Este documento muestra dónde pasa eso y qué mediciones lo respaldan.

Las matemáticas y la física de cada parte están en [05 — Matemáticas y física](calculos/guia-calculos.md).

## 1. Ramas de ingeniería en el proyecto

| Rama | Dónde aparece | Decisión de ingeniería | Fase |
|---|---|---|---|
| **Electrónica** | Circuito de bomba y válvulas | MOSFET de nivel lógico IRLZ44N, no IRF520 (no conduce bien a 3,3 V). Diodo flyback contra el pico inductivo de las bobinas. Pull-down en la compuerta: apagado por defecto. Tierra común. Fuente dimensionada por corriente | [5](fases/fase-5-alertas-riego.md) |
| **Instrumentación** | Sensores | Calibración de 2 puntos por sensor. Solo ADC1. Chip TLC555. Saturación del BH1750 y MTreg. Divisor de voltaje para el caudalímetro. Lectura inválida ≠ 0 % | [1](fases/fase-1-sensores.md) |
| **Sistemas embebidos** | ESP32-S3 + FreeRTOS | Store-and-forward en flash. OTA A/B con rollback. Temporizador por hardware y watchdog. Lógica pura separada del hardware para probarla en el PC | [1](fases/fase-1-sensores.md), [4](fases/fase-4-ota-ci.md) |
| **Hidráulica** | Red de goteo | Bomba de diafragma (los goteros piden 1–3 bar). Depósito por debajo de los goteros (sin sifón). Equilibrio de caudales con goteros ajustables. Presión mínima de las válvulas | [5](fases/fase-5-alertas-riego.md) |
| **Control y seguridad funcional** | Reglas de riego | Control on-off con histéresis. Límites duros en el borde. Interlock válvula → bomba. Fallo seguro (todo apagado al arrancar, válvulas normalmente cerradas). Riego de respaldo con datos faltantes. La nube solo restringe | [5](fases/fase-5-alertas-riego.md) |
| **Agronomía aplicada** | Huerta y zonas | Agrupación por demanda hídrica. ET0 FAO-56 y VPD para ajustar el riego. DLI para elegir cultivos | [1](fases/fase-1-sensores.md), [5](fases/fase-5-alertas-riego.md) |
| **Redes y ciberseguridad** | Aislamiento | X.509 por dispositivo con CA propia. ACL de mínimo privilegio. Red IoT sin internet. nftables. Zonas y conductos (IEC 62443). STRIDE. Pruebas adversarias en CI | [3](fases/fase-3-seguridad-aislamiento.md), [03](03-arquitectura-y-aislamiento.md) |
| **Software y datos** | Backend | Contrato JSON versionado. Deduplicación por `seq`. Dead letter. Series de tiempo. Roles de BD | [2](fases/fase-2-mvp-local.md) |
| **Confiabilidad** | Todo el sistema | Contención de fallas por nodo. Tasa de entrega medida. Recuperación tras ausencias del servidor. Despliegue canario | [2](fases/fase-2-mvp-local.md), [4](fases/fase-4-ota-ci.md) |
| **Energía y costos** | Servidor | Reutilizar el portátil (Pi 5 ≥ COP 482k). Consumo medido. Duty cycling. Presupuesto con plan de ahorro sin tocar la seguridad | [01](01-servidor-pc.md), [02](02-presupuesto-y-compras.md) |
| **Ingeniería de sistemas** | El método | Requisitos → ADR → fases con criterio de terminado → pruebas → métricas reales | Todas |

## 2. El método en cada decisión

Para cada decisión importante, el ADR responde estas 5 preguntas:

1. **Requisito:** ¿qué tiene que cumplir? (p. ej. "ningún riego puede superar X ml aunque el firmware se cuelgue").
2. **Alternativas:** ¿qué otras opciones había? (p. ej. relé, IRF520, IRLZ44N).
3. **Criterio:** ¿con qué se decidió? (costo, seguridad, disponibilidad, consumo).
4. **Evidencia:** ¿qué cálculo o medición lo respalda? (ver [05](calculos/guia-calculos.md) y la sección 3).
5. **Verificación:** ¿qué prueba demuestra que se cumple? (test de host, test de aislamiento o medición con criterio de aceptación).

## 3. Mediciones de verificación

Hoy algunas decisiones se apoyan en reglas prácticas. Estas 5 mediciones las vuelven ingeniería. Cada una deja un archivo en `docs/mediciones/` con **fecha, montaje, datos crudos (CSV), cálculo, resultado y conclusión**.

### M1 — Incertidumbre de los sensores de suelo (fase 1)

**Pregunta:** ¿cuánto confío en un "32 %"?

**Procedimiento:**

1. **Repetibilidad:** con la sonda en una maceta que no se riega, toma 30 lecturas seguidas (cada 10 s). Calcula media, desviación estándar y rango.
2. **Entre sensores:** pon 2 sondas en la misma maceta, a la misma profundidad. Compara sus promedios.
3. **Deriva con la temperatura:** una maceta sin regar durante 3–7 días. Grafica la humedad contra la temperatura del aire. Si la humedad "sube" cuando sube la temperatura sin que nadie riegue, eso es deriva térmica: calcula su pendiente (%/°C).

**Criterio de aceptación** (de arranque): la desviación estándar de la repetibilidad es menor que la mitad del ancho de la histéresis (la huerta usa 40→55 %, o sea 15 puntos). Si no se cumple, el control va a "rebotar".

**Resultado:** `docs/mediciones/M1-sensores-suelo.md` y la incertidumbre en `docs/calibracion.md`.

### M2 — Transmitancia de la teja y error del DLI (fase 1)

**Pregunta:** ¿cuánta luz deja pasar la teja, y qué tan bueno es el DLI calculado con un sensor de lux?

**Procedimiento:**

1. Calcula el DLI diario **bajo la teja** con el BH1750 durante 7 días.
2. Pide a Open-Meteo la radiación de onda corta horaria (`shortwave_radiation`, W/m²) de esos días y calcula el DLI **exterior**.
3. Calcula la transmitancia diaria de la teja: DLI bajo teja ÷ DLI exterior.
4. Mira la variación de ese cociente entre días despejados y nublados.

**Criterio de aceptación:** no hay un valor "correcto"; el resultado es el número y su variación. Si la transmitancia cambia mucho de un día a otro, la conversión lux → PPFD o la ubicación del sensor necesitan revisión (por ejemplo, si le llega sol directo en ángulo solo algunas horas).

**Resultado:** `docs/mediciones/M2-luz-teja.md`. Es la base de la elección de cultivos (ADR 0008).

### M3 — Temperatura dentro de la caja IP65 (fase 1, repetir en la fase 5)

**Pregunta:** ¿la electrónica sobrevive al mediodía bajo la teja dentro de una caja cerrada?

**Procedimiento:**

1. Publica la temperatura interna del chip con el driver `temperature_sensor` de ESP-IDF, como `chip_t_c` en la telemetría.
2. Compárala con la temperatura del aire del AHT20 (que va **fuera** de la caja), durante 7 días.
3. Calcula la diferencia caja − aire: máxima, media y a qué hora ocurre.

**Criterio de aceptación:** la temperatura máxima medida queda con margen frente al rango de operación de los componentes (búscalo en las hojas de datos del ESP32-S3 y de la fuente). Si el margen es chico: caja de color claro, sombra, o ventilación con un respiradero que no deje entrar agua.

**Resultado:** `docs/mediciones/M3-termica-caja.md`.

### M4 — Uniformidad del riego (fase 5)

**Pregunta:** ¿cada maceta recibe lo que el diseño dice?

**Procedimiento:**

1. Por zona, haz un riego de 20 s con un vaso medidor en cada gotero. Anota los ml por gotero.
2. Repite **3 veces** por zona.
3. Por gotero, calcula media y desviación estándar. Por zona, calcula el coeficiente de variación (CV) y la uniformidad de distribución (fórmulas en [05](calculos/guia-calculos.md)).
4. Compara cada media con la dosis objetivo de su maceta.

**Criterio de aceptación:** cada gotero queda dentro de ± 20 % de su dosis objetivo y el CV de las repeticiones de un mismo gotero es menor al 10 % (si no, el riego no es repetible: aire en la línea, presión inestable o gotero sucio).

**Resultado:** `docs/mediciones/M4-uniformidad-riego.md`. Las dosis medidas van a `plant_config`.

### M5 — Umbrales por especie con curvas de secado (fase 5, después de 3–4 semanas de datos)

**Pregunta:** ¿los umbrales de arranque (40 % huerta, 30 % ornamentales) son los correctos para **tus** plantas?

**Procedimiento:**

1. De Grafana, exporta la humedad de cada maceta entre riegos.
2. Para cada maceta, calcula la **tasa de secado** (%/h) en el tramo después de un riego: es la pendiente de una recta ajustada por mínimos cuadrados.
3. Compara la tasa de secado con la ET0 del día: ¿las macetas secan más rápido los días de ET0 alta?
4. Revisa las plantas (hojas caídas, hojas amarillas, tierra encharcada) y anota en qué valor de humedad aparecieron.

**Criterio de aceptación:** el umbral de cada zona queda **por encima** del valor donde viste estrés en la planta más sensible de la zona, con un margen igual a la incertidumbre de M1. Si una maceta seca mucho más rápido que las demás de su zona, ajusta su gotero (no el umbral).

**Resultado:** `docs/mediciones/M5-umbrales.md` y una nueva versión de los valores de arranque en la fase 5.

## 4. Para la entrevista

- *"¿Dónde aplicaste ingeniería?"* Elige una rama y cuéntala completa con las 5 preguntas de la sección 2. Ejemplo: *"El requisito era que ningún riego superara X ml aunque el firmware fallara. Descarté el control solo por software. Usé un temporizador por hardware, válvulas normalmente cerradas y un depósito de 5 L como límite físico, y lo verifiqué con un test que cuelga el firmware a propósito."*
- *"¿Cómo sabes que tus datos son buenos?"* Con M1: *"Mis sensores tienen una repetibilidad de ± X % y una deriva de Y %/°C; por eso la histéresis es de 15 puntos."*
