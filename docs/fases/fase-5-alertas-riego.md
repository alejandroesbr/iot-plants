# Fase 5 — API, alertas y riego (semanas 14–16, ~32 h)

**Objetivo:** que el sistema avise, se configure desde el celular y riegue con **una bomba y 2 zonas de goteo (huerta y ornamentales)**, cada una con sus límites seguros, y **ajustado al clima del día** (evapotranspiración y calor). El patio tiene techo de teja, así que la lluvia **no** riega las macetas: el agua la pone solo el sistema.
**Resultado visible:** sacas el sensor de la tierra → llega un Telegram. Cada zona riega con su propio umbral y cada maceta recibe su dosis calibrada; las suculentas te avisan cuando toca regarlas a mano. Si el depósito se vacía, la bomba no arranca y te avisa. En un día caluroso y seco (ET0 alta) el umbral sube solo, **dentro de los límites que fija el firmware**, y te avisa.

## Grupos de plantas: 2 zonas de riego + suculentas a mano

Las plantas no piden lo mismo, así que **una bomba alimenta 2 líneas de goteo, cada una con su válvula**. Cada línea es una zona de riego con su propio umbral, horario y límites.

| Grupo | Plantas | Cómo le gusta el agua | Sondas | Riego |
|---|---|---|---|---|
| **Zona de riego 1 — Huerta** | Comida (ver "Huerta" abajo) | Tierra húmeda siempre; riegos cortos y frecuentes | 2, en `nodo-b` | Válvula 1, automático |
| **Zona de riego 2 — Ornamentales** | Flores y plantas de hoja | Que se seque la capa de arriba entre riegos | 2, en `nodo-a` (por el conducto) | Válvula 2, automático |
| **Suculentas** | Suculentas y cactus | Que se seque del todo; riego cada 2–3 semanas | 1, en `nodo-a` | **Sin gotero:** solo monitoreo y alerta para regar a mano |

**¿Por qué las suculentas van sin gotero?** Riegan tan poco que una tercera válvula (COP 39.500) no se justifica, y el exceso de agua las pudre: el riesgo de un riego automático equivocado es mayor que el beneficio. El firmware maneja **N zonas** por configuración, así que agregar una tercera válvula después es solo hardware y configuración, no código nuevo.

**Valores de arranque** (ajústalos por especie y con los datos de las primeras semanas):

| | Huerta | Ornamentales | Suculentas |
|---|---|---|---|
| Riega por debajo de | 40 % | 30 % | Alerta "riégala a mano" por debajo de 10 % |
| No vuelve a regar hasta superar | 55 % | 45 % | — |
| Banda en la que la nube puede mover el umbral | 35–50 % | 25–40 % | — |
| Encharcada (pausa el riego y avisa) | > 80 % | > 70 % | Alerta si pasa de 40 % |
| Máximo de riegos por día | 3 | 2 | — |
| Mínimo de horas entre riegos | 4 | 6 | — |

## Hardware (tanda 2)

Bomba de diafragma R385 12 V · **2 válvulas solenoides 12 V normalmente cerradas** · 3 IRLZ44N (bomba + 2 válvulas) · 3 diodos 1N5819 · **fuente 12 V 2 A** aparte · jack-bornera · resistencias 220 Ω (compuerta) y 10 kΩ (pull-down) · condensador 470 µF/25 V · sensor de nivel (flotador) · goteros ajustables de 8 salidas + manguera 4/7 mm + conectores en T · adaptadores de rosca 1/2" a manguera · bidón opaco de ~5 L con tapa · caja IP65 + PG7. Opcional: caudalímetro YF-S401.

## Circuito del controlador de riego (nodo B)

Bomba y válvulas usan **el mismo circuito**, cada una con su MOSFET y su diodo:

```
12V fuente ─┬──────────── (+) carga (−) ──┬── Drain IRLZ44N
            │                              │
           470µF        1N5819 (cátodo a +12V, ánodo al Drain) — flyback
            │
GND fuente ─┴──────────── Source IRLZ44N ── GND común con el ESP32
GPIO ──220Ω── Gate IRLZ44N ──10kΩ── GND   (carga APAGADA por defecto)

Carga             GPIO
bomba             4
válvula huerta    15
válvula ornament. 16
flotador          5   (pull-up interno, a GND)
caudalímetro      6   (opcional; YF-S401 a 5 V, señal por divisor 10kΩ/20kΩ)
```

- **Tierra común** entre la fuente de 12 V y el ESP32. Nunca alimentes nada de esto desde el pin 5V del DevKit, y que los 12 V **nunca** toquen un pin del ESP32.
- **Corriente:** la bomba consume 0,5–0,7 A y cada válvula unos cuantos cientos de mA (mídela con el multímetro en el rango de 10 A). Como se riega una zona a la vez, una fuente de **12 V 2 A** sobra.
- **Las válvulas necesitan presión (≥ 0,02 MPa) para abrir bien.** La R385 da bastante más, pero **no** funcionan por gravedad desde un tanque.
- **Flotador:** comprueba con el multímetro si cierra o abre cuando baja el agua. Configura la lógica en NVS, no la adivines en el código.
- **Caudalímetro:** cuenta los pulsos con el periférico **PCNT** del ESP32-S3 y calíbralo con un vaso medidor (pulsos por litro reales, no los de la ficha).
- La electrónica va **por encima** de las macetas y del depósito, dentro de la caja IP65, con lazos de goteo.
- **Depósito de ~5 L: es el límite físico** de agua que puede salir aunque todo falle. Ponlo **más abajo que los goteros**: si queda más alto, el agua sigue saliendo por sifón con la bomba apagada.

## Red de goteo: una bomba, dos zonas

```
bidón 5 L ─► bomba ─► (caudalímetro) ─► T ─┬─ válvula 1 ─► línea huerta ──────┬─► gotero H1
(flotador)                                 │                                  └─► gotero H2 ...
                                           └─ válvula 2 ─► línea ornamentales ─┬─► gotero flor
                                                                               └─► gotero hoja ...
suculentas: sin gotero (sonda + alerta, riego a mano)
```

**Secuencia segura** (va en el firmware, con pruebas de host):

1. Revisa el flotador. Si el depósito está vacío, no sigue.
2. Abre la válvula de la zona y espera 300 ms.
3. Enciende la bomba, con el temporizador duro de la zona.
4. Apaga la bomba, espera 1 s a que baje la presión y cierra la válvula.

- **La bomba nunca enciende con todas las válvulas cerradas.** Una bomba de diafragma empujando contra una válvula cerrada sube la presión hasta soltar mangueras. `pump_on()` se niega si no hay una válvula abierta, y hay un test para eso.
- **Una zona a la vez:** todo el caudal va a una línea, así las dosis son repetibles.
- **Al arrancar o al reiniciarse, todo apagado:** las válvulas normalmente cerradas se cierran solas sin corriente.

**Calibración:**

- **Por maceta:** cada gotero se abre o se cierra girando la tapa. Haz un riego de 20 s por zona con un vaso en cada salida y ajusta hasta que cada maceta reciba su dosis. Las macetas grandes reciben más; si una es muy grande, ponle 2 goteros.
- **Con datos:** después de 1–2 semanas, si una maceta queda siempre más húmeda que las otras de su zona, cierra un poco su gotero. La gráfica de humedad por maceta en Grafana es tu herramienta de calibración.
- **Acoples:** las válvulas tienen rosca de 1/2" y la bomba su propia espiga. Usa adaptadores de rosca a manguera y tramos cortos de manguera de silicona. Prueba fugas con la bomba encendida **antes** de cerrar la caja de la electrónica.

## Huerta: qué sembrar bajo la teja

Bajo techo, **la luz decide qué comida se puede sembrar**. En la fase 1 el BH1750 ya mide luz; aquí se convierte en **DLI** (integral diaria de luz, mol/m²/día): PPFD ≈ lux ÷ 54 para luz solar, sumado durante el día. Mídelo **una semana en el sitio donde irá la huerta** antes de sembrar.

| DLI medido (aprox.) | Qué se da bien |
|---|---|
| < 6 | Muy poca luz, incluso para hojas. Mueve la huerta al borde del techo; si no se puede, la mejora es una lámpara LED de cultivo |
| 6–12 | Hojas y aromáticas de sombra: lechuga, espinaca, acelga, cilantro, perejil, cebollín, hierbabuena |
| 12–20 | Lo anterior con mejor crecimiento, más albahaca y rábano |
| > 20 | De fruto: tomate cherry, pimentón, fresa |

> Los rangos son referencias aproximadas de horticultura. Confírmalos para la variedad que compres.

**Cuidados por ser comida:**

- **Bidón opaco y tapado:** sin luz no crecen algas (tapan los goteros) y tapado no crían zancudos.
- **Agua de la llave** en el bidón.
- **El gotero moja la tierra, no las hojas:** menos hongos y hojas limpias para comer.
- **El abono no va en el bidón,** al menos al principio: llegaría a las 2 zonas y tapa los goteros. Abona a mano por maceta. El fertirriego con un depósito aparte queda como mejora futura.
- **Sondas en macetas de comida:** el esmalte o el termoencogible de la fase 1 también protege la tierra; solo se entierra la parte bajo la línea.
- Las válvulas de Electronilab dicen "no clasificadas para seguridad alimentaria". Eso se refiere a agua para beber; para regar tierra es su uso normal.

## Paso a paso

1. **Reglas de riego como lógica pura** en `firmware/components/irrigation/`, con ≥ 8 pruebas de host:
   - **Cada zona con sus reglas** (tabla de valores de arranque): umbral, histéresis, máximo de riegos por día y mínimo de horas entre riegos. El máximo de segundos por riego **se calcula con el caudal medido de esa zona** (p. ej. si 25 s entregan la dosis de la huerta, el máximo duro es 50 s).
   - **Decide con las macetas de la zona:** riega cuando el promedio de sus sondas válidas baja del umbral. **No riega** si alguna maceta de la zona está encharcada, y te avisa. Regar por la maceta más seca ahogaría a las demás: el equilibrio fino lo hacen los goteros.
   - **Huerta: decisión 100 % local.** Sus sondas están en el mismo `nodo-b`, así que la comida no depende ni del PC ni de `nodo-a`.
   - **Ornamentales: datos por el conducto.** Lee las sondas de `nodo-a` por el conducto de solo lectura del broker (ver [03](../03-arquitectura-y-aislamiento.md)) e ignora las de más de 15 min. Si lleva **más de 24 h sin datos** (PC fuera de casa o `nodo-a` caído), hace un **riego de respaldo** con el 50 % de la dosis, máximo 1 al día, y lo reporta en `events`.
   - Una zona sin ninguna lectura válida (y sin respaldo aplicable) no riega. Todo arranca apagado.
   - Secuencia segura válvula → bomba → bomba → válvula, y la regla "la bomba nunca con todas las válvulas cerradas" (ver arriba).
   - **Depósito vacío** (flotador abajo): la bomba no arranca y se emite un evento. Con caudalímetro: si la bomba lleva 3 s encendida y no pasa agua, se apaga (aire, obstrucción o depósito vacío).
   - La nube solo puede **mover el umbral de cada zona dentro de su banda fija del firmware** o **bloquear** el riego de una zona (`hold=true`). Nunca puede forzar un riego ni pasar los límites de tiempo y de riegos por día.
   - Temporizador por hardware (`esp_timer`/`gptimer`) que apaga la bomba aunque la tarea se cuelgue, más el watchdog.
2. **FastAPI** (3–4 endpoints): `GET /plants`, `GET /nodes`, `PATCH /plants/{id}/config` (publica `config/desired`) y `POST /nodes/{id}/ota`. Se autentica con su certificado `CN=api` ante el broker y usa el rol `api_rw` en la BD. Documentación en `/docs`.
3. **Alertas** (contenedor `alerts`, redes `data` + `egress`), con polling a la API de Telegram (sin abrir puertos) y estado por alerta, para no repetirlas:
   - "Maceta A2 necesita agua" · "Huerta regó 25 s (≈ 600 ml)" · "depósito vacío: rellénalo" · "maceta de flores encharcada: zona ornamentales en pausa" · "suculenta seca: riégala a mano" · "ornamentales sin datos 24 h: riego de respaldo" · "nodo-b offline" · "sensor inválido" · "ola de calor: umbral subido a 38 %" · "techo caliente: 34 °C bajo la teja".
   - **Servidor fuera de línea:** cuando el PC vuelve después de estar fuera, manda un resumen: "Estuve 9 h fuera, se recuperaron N lecturas, 0 perdidas".
4. **Open-Meteo con el patio techado:** la lluvia no cuenta, pero el clima sí cambia cuánta agua pierden las macetas. Cada hora el servicio pide, para las coordenadas de tu casa, `et0_fao_evapotranspiration` (diaria y horaria), `vapour_pressure_deficit` y `temperature_2m`:
   - **ET0 del día > 4 mm o VPD > 1,6 kPa** (aire seco: la planta transpira más) → sube el umbral de cada zona en +5 puntos, **sin salir de su banda** (huerta 35–50 %, ornamentales 25–40 %), que valida el firmware.
   - **ET0 < 2 mm y VPD < 0,4 kPa** (aire húmedo, nublado) → baja el umbral 5 puntos, dentro de la banda de cada zona.
   - Si el servicio falla, no cambia nada: el nodo sigue con su última configuración válida.
   - **Dato para el portafolio:** compara la temperatura del AHT20 **bajo la teja** con `temperature_2m` de Open-Meteo. La diferencia muestra cuánto calienta (o refresca) el techo, y es una gráfica que llama la atención en el README.
   - Si algunas macetas del borde sí reciben lluvia con viento, se puede agregar un bloqueo por `precipitation_probability`. Igual, el sensor de suelo ya ve la humedad real.
5. **Tailscale:** Grafana y la API se publican **solo en la IP 100.x del PC**. Instala Tailscale en el celular.
6. **M4 — Uniformidad del riego** ([protocolo en 04](../04-ingenieria-aplicada.md#m4--uniformidad-del-riego-fase-5)): mide la **dosis por maceta y por zona** (ml en 20 s) con vasos, **3 repeticiones**, y guárdala en `plant_config`. Así los riegos se expresan en mililitros. Con el caudalímetro opcional, cada riego reporta los mililitros reales y se compara con lo esperado: una diferencia grande indica una fuga o un gotero tapado.
7. **M5 — Umbrales por especie** (después de 3–4 semanas de datos): tasa de secado por maceta con regresión lineal, comparada con la ET0, y ajuste de los valores de arranque. Repite también **M3** (temperatura de la caja) ahora que la caja tiene bomba y válvulas cerca.
8. **Cálculos de esta fase** (los haces tú, ver [05](../calculos/guia-calculos.md)): C1 (fuente), C2 (MOSFET), C3 (divisor), C8 (tiempos de riego), C9 (sifón), C10 (pérdidas en la manguera), C11 (uniformidad), C12 (bidón), C13 (ET0 → litros) y C16 (histéresis). **Haz C1, C2 y C9 antes de conectar la bomba.**
9. **(Opcional) Modo ahorro del servidor:** cuando todo lo anterior funcione, activa el ciclo de suspender y despertar de [01, sección 7](../01-servidor-pc.md#7-modo-ahorro-el-pc-se-suspende-y-se-despierta-solo-opcional). Las alertas pasan a un resumen por ciclo. Mide el consumo antes y después, y confirma 0 lecturas perdidas durante una semana.

## Fase terminada cuando

- [ ] Con el sensor desconectado no se riega y llega una alerta.
- [ ] Con el depósito vacío la bomba no arranca y llega una alerta.
- [ ] La bomba **no** enciende si ninguna válvula está abierta (test de host y prueba real).
- [ ] Huerta y ornamentales riegan por separado, cada una con su umbral.
- [ ] La suculenta seca genera la alerta de riego manual.
- [ ] Hay una semana de DLI medido en el sitio de la huerta, y la elección de cultivos está anotada en `docs/requisitos.md`.
- [ ] Al apagar la bomba deja de salir agua de inmediato (sin sifón).
- [ ] Cada maceta recibe su dosis ± 20 % y el CV de las repeticiones de cada gotero es < 10 % (M4).
- [ ] Los umbrales están revisados con datos reales (M5) y la nueva versión está en esta fase.
- [ ] Los cálculos de esta fase están en `docs/calculos/`, cada uno comparado con una medición.
- [ ] Con `nodo-a` apagado, la huerta sigue regando normal y las ornamentales pasan a riego de respaldo después de 24 h.
- [ ] Ningún riego supera el máximo, ni colgando el firmware a propósito.
- [ ] Una orden de bomba enviada a `nodo-a` es **denegada** por el ACL (test).
- [ ] Un ET0 alto simulado sube el umbral, y uno absurdo (p. ej. 80 %) es **rechazado** por el firmware (test de host).
- [ ] Ves Grafana desde el celular fuera de casa, sin puertos abiertos en el router.
- [ ] La API tiene `/docs`.

## Errores comunes

Bomba en el 5V del DevKit · sin tierra común · depósito más alto que los goteros (sifón) · bomba encendida con las válvulas cerradas · abono en el bidón · suculentas en la misma línea que la huerta · bomba sumergible débil para varias salidas · regar según la maceta más seca · IRF520 en vez de IRLZ44N · la nube con poder de forzar riegos · consultar Open-Meteo cada minuto · abrir puertos del router.

## Preguntas de entrevista

- *¿Qué pasa si el firmware se cuelga con la bomba encendida?* Temporizador independiente, watchdog, válvulas normalmente cerradas, todo apagado al arrancar y depósito pequeño como límite físico.
- *¿Por qué la nube solo ajusta dentro de una banda y no puede forzar riegos?* Porque la seguridad funcional vive en el borde: un atacante con acceso a la API, en el peor caso, mueve el umbral dentro de 25–40 % o detiene el riego. No puede inundar.
- *¿Cómo riegas plantas con necesidades distintas con una sola bomba?* Las agrupé por necesidad en 2 zonas con válvula propia (huerta y ornamentales); dentro de cada zona, el equilibrio lo dan los goteros calibrados con vasos y con los datos. Las suculentas quedaron con monitoreo y riego manual porque el riesgo de regarlas de más era mayor que el beneficio.
- *¿Cómo evitas romper la tubería?* Con un interlock en el firmware: la bomba no puede encender si no hay una válvula abierta, y se abre la válvula antes de la bomba y se cierra después. Tiene pruebas de host.
- *¿Por qué la huerta decide sin el servidor?* Es la zona más sensible y sus sondas están en el mismo nodo que la bomba: si el PC sale de casa, la comida se sigue regando igual.
- *¿No rompe el aislamiento que `nodo-b` lea a `nodo-a`?* No: es un conducto explícito de solo lectura en el ACL, con tests que prueban que `nodo-b` no puede escribir en los tópicos de A y que nadie más puede leerlos. Así se modela en IEC 62443: zonas más conductos controlados.
- *Si el patio tiene techo, ¿para qué el clima?* La lluvia no riega, pero la evapotranspiración y el déficit de presión de vapor sí cambian cuánta agua pierde la planta. Usé ET0 (FAO-56), que es lo que usa el riego agrícola real.
