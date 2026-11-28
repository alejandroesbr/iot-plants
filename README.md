# Proyecto IoT de plantas — PC como servidor + Docker

Plan de trabajo derivado de la *Guía de estudio: proyecto IoT de plantas con PC + Docker* (25-nov-2026), adaptado a tres decisiones:

1. **Este PC (MacBook Pro 2015 con Debian 13) reemplaza a la Raspberry Pi** como servidor.
2. **Presupuesto con precios reales** de tiendas colombianas (consultados el 26-nov-2026), buscando el menor costo sin perder funcionalidad.
3. **Todas las plantas están juntas en el patio, bajo un techo de teja** (no les cae lluvia), pero el sistema se diseña con **aislamiento demostrable** (identidad, red, datos y fallas) para que tenga valor de portafolio y CV.

## Documentos

| # | Documento | Para qué |
|---|-----------|----------|
| 01 | [Servidor: este PC en lugar de la Raspberry Pi](docs/01-servidor-pc.md) | Capacidad del equipo, preparación del host, riesgos (batería, movilidad, RAM), comparación con una Pi 5 y modo ahorro (suspender y despertar solo) |
| 02 | [Presupuesto y lista de compras](docs/02-presupuesto-y-compras.md) | Lista por tandas con precio, tienda y enlace; plan recomendado y plan de ahorro máximo |
| 03 | [Arquitectura y aislamiento](docs/03-arquitectura-y-aislamiento.md) | Cómo un solo patio se convierte en un sistema con zonas, red IoT separada y pruebas de aislamiento automáticas |
| 04 | [Dónde se aplica ingeniería](docs/04-ingenieria-aplicada.md) | Ramas de ingeniería por fase, método de decisión y las 5 mediciones de verificación (M1–M5) |
| 05 | [Matemáticas y física](docs/calculos/guia-calculos.md) | Fórmulas, de dónde sacar los datos y 19 cálculos que **haces tú** (C1–C19) |
| F0 | [Fase 0 — Preparación](docs/fases/fase-0-preparacion.md) | Repo, ESP-IDF, Wokwi, preparar el PC como servidor |
| F1 | [Fase 1 — Sensores](docs/fases/fase-1-sensores.md) | ADC, I2C, calibración; luz y temperatura bajo teja, RSSI |
| F2 | [Fase 2 — MVP local](docs/fases/fase-2-mvp-local.md) | Mosquitto → bridge → TimescaleDB → Grafana con redes Docker separadas |
| F3 | [Fase 3 — Seguridad y aislamiento](docs/fases/fase-3-seguridad-aislamiento.md) | mTLS, CA propia, ACL, red Wi-Fi IoT sin internet, firewall |
| F4 | [Fase 4 — OTA y CI](docs/fases/fase-4-ota-ci.md) | OTA con rollback desde espejo local, CI con pruebas de aislamiento |
| F5 | [Fase 5 — Alertas y riego](docs/fases/fase-5-alertas-riego.md) | FastAPI, Telegram, Open-Meteo (evapotranspiración, no lluvia: hay techo), una bomba con 2 zonas de goteo (huerta y ornamentales), suculentas con riego manual, DLI para elegir cultivos |
| F6 | [Fase 6 — Batería y Secure Boot (opcional)](docs/fases/fase-6-bateria-secure-boot.md) | Solo si sobra tiempo |
| F7 | [Fase 7 — Portafolio](docs/fases/fase-7-portafolio.md) | README en inglés, video, ADR, métricas, líneas para el CV |

## Resumen en 30 segundos

- **Servidor:** el MacBook ya tiene Docker 29, Compose v5, Tailscale y OpenSSL 3.5. Comprar una Raspberry Pi 5 4 GB costaría al menos **COP 481.950** solo la placa (Sigma Electrónica, en oferta); usar el PC cuesta **COP 0** más unos **COP 9.000/mes** de energía (estimado). Con el **modo ahorro** opcional (el PC se suspende y se despierta solo cada hora) baja a ≈ **COP 2.100/mes**, sin perder lecturas.
- **Hardware:** el plan recomendado (2 nodos físicos + riego por goteo con una bomba y 2 zonas: huerta y ornamentales + cajas herméticas + multímetro) suma **≈ COP 492.000**; el plan de ahorro máximo baja a **≈ COP 438.000**. El detalle está en [02](docs/02-presupuesto-y-compras.md).
- **Aislamiento:** 2 nodos físicos (zona A y zona B) y 1 nodo virtual en Docker, cada uno con su certificado, sus tópicos y su rol en la base de datos. Los nodos van en una **red Wi-Fi propia que crea el mismo MacBook**, sin acceso a internet ni a tu LAN. Un contenedor **"nodo intruso"** intenta romper las reglas en cada ejecución del CI.
- **Alcance mínimo viable:** fases 0–4. La 5 es el diferenciador visible y la 6 es opcional.

## Estructura de repositorio sugerida

```
iot-plantas/
├── firmware/          # ESP-IDF v6.1 (C, FreeRTOS)
├── backend/
│   ├── bridge/        # Python: MQTT → TimescaleDB
│   ├── api/           # FastAPI mínima
│   └── alerts/        # Telegram + Open-Meteo
├── infra/
│   ├── docker-compose.yml
│   ├── mosquitto/     # mosquitto.conf, acl (sin certificados)
│   ├── grafana/       # provisioning
│   ├── host/          # hostapd, dnsmasq, nftables, logind (archivos del PC)
│   └── pki/           # scripts de la CA (las llaves NUNCA se suben)
├── tools/
│   ├── sim-node/      # nodo virtual (zona C)
│   └── intruder/      # pruebas de aislamiento
└── docs/              # ADR, modelo de amenazas, calibración, métricas
```
