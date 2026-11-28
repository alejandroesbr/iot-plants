# Fase 6 — Batería y seguridad avanzada (semanas 17–18, OPCIONAL, ~20 h)

> **Esta es la fase que se recorta** si te falta tiempo. En el patio, los nodos A y B se alimentan con cargadores de celular. La batería es un ejercicio de medición, no una necesidad.

**Objetivo:** un nodo de prueba con batería y consumo medido, y un firmware que **solo** acepte imágenes firmadas por ti.
**Resultado visible:** una tabla de consumo medido con la autonomía calculada, y un binario sin firma rechazado por el chip.

## Compras (solo si haces esta fase) ≈ COP 96.200

ESP32-S3 extra, **dedicado** a Secure Boot (38.900) · Samsung 30Q (36.500) · TP4056 con DW01 (5.500) · MCP1700-3302 (2.800) · INA219 (12.500). Enlaces en [02](../02-presupuesto-y-compras.md#4-opcionales-solo-si-suman-a-tu-objetivo).

## Paso a paso

1. **Ciclo leer → publicar → dormir** (deep sleep de 15 min), con lo pendiente guardado en memoria RTC o LittleFS. Al despertar, el programa arranca desde cero.
2. **Medición:**
   - Corriente activa: INA219.
   - Reposo: rango de **2 mA del DT9205A** (resolución de 1 µA). El INA219 no alcanza a medir microamperios.
   - Compara el DevKit con la placa alimentada por MCP1700 directo a 3V3, saltándose el regulador del DevKit.
   - Fórmula: `I_prom = (I_act·t_act + I_rep·t_rep) / periodo`. Autonomía = 3000 mAh ÷ I_prom, menos ~20 % de pérdidas.
3. **Secure Boot v2 + cifrado de flash en modo desarrollo**, en la **placa dedicada** (los eFuses se queman una sola vez).
4. Firma de binarios en el CI. La llave de firma, igual que la de la CA, vive **fuera** del PC y del repo; en el CI va como secreto cifrado o se firma localmente.
5. **Revocación:** CRL en Mosquitto (`crlfile`) y el caso 7 de las pruebas de aislamiento (certificado revocado → no conecta).

## Fase terminada cuando

- [ ] Hay una tabla de consumo medido (activo y reposo) con la autonomía calculada, DevKit frente a MCP1700.
- [ ] Un binario sin firma no arranca ni se instala por OTA.
- [ ] Un certificado revocado no conecta (test).

## Errores comunes

Medir el reposo con el INA219 · activar Secure Boot en tu única placa · perder la llave de firma · cargar baterías de litio sin supervisión las primeras veces.
