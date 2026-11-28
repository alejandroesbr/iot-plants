# Fase 1 — Fundamentos y sensores (semanas 1–2, ~18 h)

**Objetivo:** leer y calibrar todos los sensores del **nodo A** con el ESP32-S3.
**Resultado visible:** el monitor serie muestra % de humedad de las 2 macetas, lux, temperatura, humedad y presión, con valores que cambian al regar o al tapar el sensor.

## Hardware de esta fase (tanda 1)

ESP32-S3 N16R8 · 2 sensores de suelo capacitivos (+1 de repuesto) · BH1750 · AHT20+BMP280 · protoboard · jumpers · cable de datos · multímetro.

## Conexiones del nodo A

| Señal | Pin ESP32-S3 | Nota |
|---|---|---|
| Suelo maceta A1 | GPIO1 (ADC1_CH0) | **Solo ADC1:** el ADC2 lo usa el Wi-Fi |
| Suelo maceta A2 | GPIO2 (ADC1_CH1) | |
| Suelo suculenta (desde la tanda 2) | GPIO4 (ADC1_CH3) | Solo monitoreo: las suculentas se riegan a mano |
| I2C SDA | GPIO8 | Bus compartido: BH1750 (0x23), AHT20 (0x38), BMP280 (0x76/0x77) |
| I2C SCL | GPIO9 | Los módulos ya traen pull-ups; verifica con el multímetro que haya ~3,3 V en reposo |
| Alimentación sensores | 3V3 | **Nunca 5 V** a las salidas que entran al ESP32 |

> Verifica los pines contra el pinout de **tu** placa: algunos clones cambian la numeración. Evita GPIO0, 3, 45 y 46 (*strapping*) y los pines 35–37, que usa la PSRAM octal en las N16R8.

## Paso a paso

1. **Wokwi:** potenciómetro en ADC1 → milivoltios con el esquema de calibración `adc_cali` de ESP-IDF.
2. **Hardware real:** flashea el LED; usa el puerto USB **nativo** de la placa (el que trae JTAG).
3. **Revisa los sensores de suelo:** confirma que el chip diga **TLC555** (CMOS). Con NE555 las lecturas a 3,3 V son malas: usa el de repuesto o devuélvelo.
4. **Calibración de 2 puntos por sensor:** lectura en aire (0 %) y sumergido hasta la línea máxima (100 %). Promedia 16 muestras, aplica un rango válido y guarda los valores en NVS.
5. **I2C:** escaneo del bus → deben aparecer 0x23, 0x38 y 0x76 (o 0x77). Lee el chip ID del BMP280 (0x58).
6. **Identifica el tipo de teja y ajusta el BH1750.** Mide la luz al mediodía, a la altura de las plantas, durante 2–3 días:
   - **Teja opaca** (barro, fibrocemento tipo Eternit, zinc): la luz es indirecta, típicamente de cientos a pocos miles de lux. El BH1750 en modo normal (1–65.535 lx) sobra. Aquí **la luz es probablemente el factor limitante de las plantas**, así que este dato se vuelve el más valioso del sistema: te dice qué maceta poner en el borde del techo.
   - **Teja translúcida** (policarbonato, acrílico, teja plástica transparente): pueden entrar decenas de miles de lux. Si la lectura se queda clavada en 65.535, baja el registro **MTreg** de 69 a ~31. El rango máximo sube unas 2,2× (~100.000 lx, como indica la ficha de Electronilab) a cambio de menos resolución.
   - **Luz para la huerta (DLI):** en el firmware o en el backend, convierte lux a PPFD (≈ lux ÷ 54 para luz solar) y súmalo durante el día: es la **integral diaria de luz** en mol/m²/día. Mide una semana en el sitio donde irá la huerta; la [fase 5](fase-5-alertas-riego.md#huerta-qué-sembrar-bajo-la-teja) dice qué comida se da con cada nivel.
   - En ambos casos, marca `light_saturated: true` cuando la lectura llegue al máximo y anota el tipo de teja en `docs/requisitos.md`.
7. **Protección contra humedad:** termoencogible o esmalte transparente sobre la electrónica del sensor de suelo. **Solo se entierra la parte bajo la línea.**
8. **Separa la lógica pura** (conversión raw→%, validación de rango, compensación) en `firmware/components/sensing/` **sin dependencias de hardware**. En la fase 4 se prueba en el PC.
9. Documenta en `docs/calibracion.md` una tabla seco/mojado por sensor, con fecha.
10. **Mediciones de verificación** (protocolos en [04](../04-ingenieria-aplicada.md#3-mediciones-de-verificación)):
    - **M1 — Incertidumbre de los sensores de suelo:** repetibilidad (30 lecturas), comparación entre 2 sondas en la misma maceta y deriva con la temperatura (3–7 días sin regar).
    - **M2 — Transmitancia de la teja y DLI:** 7 días de DLI bajo la teja contra el DLI exterior calculado con `shortwave_radiation` de Open-Meteo.
    - **M3 — Temperatura de la caja IP65:** publica `chip_t_c` con el driver `temperature_sensor` de ESP-IDF y compárala 7 días con el AHT20 (fuera de la caja).
11. **Cálculos de esta fase** (los haces tú, ver [05](../calculos/guia-calculos.md)): C5 (resolución del ADC), C6 (rango del BH1750), C7 (Wi-Fi), C14 (VPD), C15 (DLI) y C17 (capacidad de la flash).

## Particularidades del patio techado

- **El techo cambia la temperatura:** el zinc y el fibrocemento irradian calor hacia abajo al mediodía. Monta el AHT20 **a la altura de las macetas**, fuera de la caja y lejos de la teja. Así mides lo que vive la planta, no el techo. Si en la mañana o la tarde entra sol en ángulo y le da al sensor, protégelo con un "escudo de radiación" casero (2–3 platos plásticos blancos apilados con separadores).
- **No llueve encima, pero hay humedad:** salpicaduras del riego, rocío y lluvia con viento por los lados. Por eso se mantienen la caja IP65 con sílica gel y un lazo de goteo en cada cable.
- **Wi-Fi bajo teja de zinc:** el metal refleja y atenúa la señal. Publica el **RSSI** en la telemetría desde el día 1. Si queda por debajo de −75 dBm, acerca el PC al patio (dentro de la casa) o usa el adaptador USB con antena del plan B.

## Fase terminada cuando

- [ ] El escaneo I2C muestra las 3 direcciones.
- [ ] El suelo va de ~0 % en aire a ~100 % en agua, en los dos sensores.
- [ ] Con un sensor desconectado, la lectura se marca como **inválida** (no 0 %).
- [ ] Está documentado el tipo de teja, con lux típicos al mediodía. Si es translúcida, el BH1750 no se queda clavado en 65.535 o queda marcado como saturado.
- [ ] El RSSI de cada nodo en su sitio final es mejor que −75 dBm.
- [ ] Hay al menos una semana de DLI medido donde irá la huerta.
- [ ] M1, M2 y M3 están en `docs/mediciones/` con datos crudos, cálculo y conclusión.
- [ ] Los cálculos C5, C6, C7, C14, C15 y C17 están en `docs/calculos/`, cada uno comparado con una medición.
- [ ] `docs/calibracion.md` está escrito y la lógica pura está separada del hardware.

## Evidencia para el portafolio

Una foto del montaje y, si compraste el analizador lógico, una **captura de PulseView del bus I2C** con las direcciones decodificadas, guardada en `docs/img/`.

## Preguntas de entrevista

- *¿Por qué no ADC2?* Lo comparte el controlador Wi-Fi.
- *¿Cómo detectas un sensor dañado?* Por el rango válido, la varianza entre muestras y el chip ID por I2C.
- *¿Por qué mides luz si las plantas están bajo techo?* Precisamente por eso: bajo teja la luz suele ser el factor limitante, y los datos dicen qué maceta mover al borde. Con el DLI elegí qué comida sembrar, en vez de adivinar.
