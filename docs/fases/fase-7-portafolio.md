# Fase 7 — Portafolio (semanas 19–20, ~16 h)

**Objetivo:** que alguien con 2 minutos entienda qué hiciste y por qué importa.
**Resultado visible:** repo público con README en inglés, video de 3 minutos, métricas reales y el proyecto en tu CV y LinkedIn.

## Paso a paso

1. **README en inglés:** una frase de qué hace, el diagrama de [03](../03-arquitectura-y-aislamiento.md), el video, las métricas, cómo reproducirlo, una sección **Security & Isolation** y los próximos pasos.
2. **Video de 3 minutos:** problema → diagrama → dashboard con semanas de datos → alerta + umbral de riego ajustado por evapotranspiración → gráfica "temperatura bajo la teja vs. Open-Meteo" → **job `isolation` en verde** → OTA + rollback → "PC fuera de casa 9 h, 0 lecturas perdidas".
3. **ADR** en `docs/adr/`, como mínimo:
   - 0001: red IoT propia desde el portátil (plan A/B/C).
   - 0002: **reutilizar el portátil en lugar de una Raspberry Pi** (costo, UPS, riesgo de movilidad y cómo se mitigó).
   - 0003: TimescaleDB en lugar de InfluxDB 3 Core.
   - 0004: la decisión de riego vive en el dispositivo; la nube solo ajusta el umbral dentro de una banda fija (por ET0/VPD) o bloquea el riego.
   - 0006: patio bajo teja: sin bloqueo por lluvia; el clima se usa por evapotranspiración.
   - 0007: una sola bomba con 2 zonas de goteo con válvula (huerta y ornamentales), suculentas con riego manual, interlock válvula-bomba y conducto de solo lectura `nodo-a → nodo-b`.
   - 0008: elección de cultivos de la huerta según el DLI medido bajo la teja.
   - 0005: zonas lógicas y nodo virtual para demostrar aislamiento con un solo patio.
4. **Modelo de amenazas** (STRIDE) y tabla de equivalencias con AWS IoT Core: Mosquitto + CA + ACL ≈ IoT Core + políticas; retenidos ≈ Device Shadow; tópico `ota` + espejo ≈ IoT Jobs + S3.
5. Fija el repo en tu perfil de GitHub y publica un post en LinkedIn con el video.

## Métricas a publicar (reales, nunca inventadas)

| Métrica | De dónde sale |
|---|---|
| Días de operación continua | Grafana (`node_status`) |
| Tasa de entrega por nodo (%) | `seq` en el bridge |
| Lecturas recuperadas tras ausencias del servidor | Store-and-forward + `seq` |
| Latencia sensor → Grafana (p50/p95) | `ts` del nodo frente a `ts` de inserción |
| OTA exitosas / rollbacks | Eventos `ota` |
| Riegos fuera de límites | Debe ser **0** |
| Intentos de violación de aislamiento bloqueados | Job `isolation` (casos) + logs de Mosquitto |
| RAM total del stack | `docker stats` (< 1,3 GB en un portátil de 2015) |
| Incertidumbre de los sensores y uniformidad del riego | M1 y M4 ([04](../04-ingenieria-aplicada.md)) |
| Transmitancia de la teja y DLI de la huerta | M2 |
| Costo del servidor | COP 0 + ≈ COP 9k/mes de energía frente a ≥ COP 482k de una Pi 5 |

## Líneas para el CV (plantilla: rellena con tus números reales)

- *Built an end-to-end IoT plant-monitoring system (ESP32-S3, ESP-IDF/FreeRTOS, MQTT 5 over mutual TLS, TimescaleDB, Grafana, Docker) running on a repurposed 2015 laptop, with **N days** of continuous operation and **XX.X %** message delivery.*
- *Designed **multi-zone isolation**: per-device X.509 identities from a private CA, least-privilege MQTT ACLs, an internet-less IoT Wi-Fi segment created by the server itself, segmented Docker networks and least-privilege database roles, verified by an automated adversarial test suite in CI.*
- *Implemented fail-safe OTA (A/B partitions, self-test, automatic rollback) served from a local mirror, and edge-side irrigation safety limits that cloud configuration can only restrict, never override (0 out-of-bounds watering events).*

## Fase terminada cuando

- [ ] Una persona que no conoce el proyecto entiende el README en 2 minutos.
- [ ] El video dura ≤ 3 min y muestra el rollback y el test de aislamiento.
- [ ] Puedes defender en voz alta cada ADR, incluido "¿por qué no compraste una Raspberry Pi?".
- [ ] No hay secretos en el historial de Git (`gitleaks`).
