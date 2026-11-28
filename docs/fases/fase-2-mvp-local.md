# Fase 2 — MVP local (semanas 3–5, ~27 h)

**Objetivo:** flujo completo, todavía sin TLS: nodo A → Mosquitto → bridge → TimescaleDB → Grafana, **corriendo en el MacBook** con las redes Docker ya segmentadas.
**Resultado visible:** un dashboard con **7 días** de curvas reales de las macetas del nodo A y del nodo virtual C.

## Compras

Al final de esta fase, cuando el nodo A ya publique, haz el pedido de la **tanda 2** ([02](../02-presupuesto-y-compras.md)).

## Paso a paso

### 1. `infra/docker-compose.yml` (esqueleto)

```yaml
name: plantas

x-hardening: &hardening
  restart: unless-stopped
  security_opt: ["no-new-privileges:true"]
  cap_drop: ["ALL"]

networks:
  edge: {}
  data: { internal: true }        # sin salida a internet; la BD vive aquí
  front: {}
  egress: {}

volumes:
  tsdata: {}
  grafana: {}

services:
  mosquitto:
    <<: *hardening
    image: eclipse-mosquitto:2.1          # fija el tag exacto (p. ej. 2.1.x) cuando lo verifiques
    networks: [edge]
    ports:
      - "127.0.0.1:1883:1883"             # FASE 2: solo local + red IoT; se elimina en la fase 3
      - "192.168.50.1:1883:1883"
    volumes:
      - ./mosquitto/config:/mosquitto/config:ro
    mem_limit: 64m

  timescaledb:
    <<: *hardening
    image: timescale/timescaledb:latest-pg17   # fija el tag exacto cuando lo verifiques
    cap_add: [CHOWN, SETUID, SETGID, FOWNER, DAC_OVERRIDE]   # Postgres los necesita al iniciar
    networks: [data]                      # sin "ports": no se publica
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/pg_admin
      TS_TUNE_MEMORY: 512MB               # que no se dimensione para los 8 GB del PC
      TS_TUNE_NUM_CPUS: "2"
    secrets: [pg_admin]
    volumes: [tsdata:/var/lib/postgresql/data, ./db/init:/docker-entrypoint-initdb.d:ro]
    mem_limit: 512m

  bridge:
    <<: *hardening
    build: ../backend/bridge
    networks: [edge, data]
    read_only: true
    mem_limit: 128m
    depends_on: [mosquitto, timescaledb]

  grafana:
    <<: *hardening
    image: grafana/grafana-oss            # fija la versión
    networks: [data, front]
    ports: ["127.0.0.1:3000:3000"]        # fase 5: cambia a la IP de Tailscale
    volumes: [grafana:/var/lib/grafana, ./grafana/provisioning:/etc/grafana/provisioning:ro]
    mem_limit: 256m

  sim-node-c:
    <<: *hardening
    build: ../tools/sim-node
    networks: [edge]
    environment: { NODE_ID: nodo-c, PERIOD_S: "300" }
    mem_limit: 64m

secrets:
  pg_admin: { file: ../secrets/pg_admin.txt }   # en .gitignore
```

> `cap_drop: [ALL]` es el punto de partida. Si un servicio no arranca, lee el log y agrega **solo** la capacidad que pida. Por ejemplo, la imagen de Mosquitto arranca como root y baja al usuario `mosquitto`, así que necesita `cap_add: [SETUID, SETGID]`, o declara `user: "1883:1883"` y monta los archivos con ese dueño. Documenta cada excepción.
>
> Antes de publicar en `192.168.50.1`, esa IP tiene que existir en `ap0` (fase 0, paso 4). Si elegiste el plan C, publica en la IP LAN reservada del PC.

### 2. Base de datos (`infra/db/init/01-schema.sql`)

- Hypertable `readings(ts, node, zone, plant, metric, value, seq)` con índices por `(node, ts)` y `(plant, ts)`.
- Tablas `events`, `node_status`, `plant_config` y `dead_letter`.
- Política de compresión a los 7 días y retención de 1 año. Con el disco de 128 GB, sobra.
- Roles `bridge_writer` (solo INSERT) y `grafana_ro` (solo SELECT sobre vistas): **capa 5 de aislamiento**.

### 3. Bridge en Python

- Se suscribe a `devices/+/telemetry`, `events` y `status`.
- Valida contra un **JSON Schema versionado** en `docs/contracts/telemetry.v1.json`. Si un mensaje es inválido, va a `dead_letter` y la ingesta sigue.
- Deduplica por `(node, seq)` (QoS 1 puede duplicar) y calcula la **tasa de entrega** por nodo.
- `pytest`: mensaje válido, inválido, con campos faltantes, duplicado y fuera de orden (≥ 5 pruebas).

### 4. Firmware del nodo A (todavía con Arduino o ESP-IDF, lo que te desbloquee)

- Publica cada 5 min con QoS 1, `seq` en NVS/RTC, LWT `offline` en `devices/nodo-a/status` (retenido).
- Hora por SNTP. En la fase 3 el servidor se vuelve el NTP de la red IoT (`chrony` en `192.168.50.1`).

### 5. Nodo virtual C (`tools/sim-node/`)

Un script de ~80 líneas que publica una curva de secado realista: baja ~1 %/h y sube de golpe al "regar" cada 3 días. Desde ya prueba que el backend es **agnóstico al tipo de nodo**.

### 6. Grafana como código

Provisioning de la fuente de datos y de un dashboard con: humedad por maceta (bandas de color), luz (con marca de saturación) y DLI diario, temperatura y humedad del aire bajo la teja, RSSI por nodo, estado online/offline por nodo y **tasa de entrega por nodo**.

## Fase terminada cuando

- [ ] `docker compose up -d` levanta todo desde cero, y sobrevive a `sudo reboot`.
- [ ] `docker stats`: el stack usa < 1 GB.
- [ ] Grafana muestra **7 días** de nodo A y nodo C. Deja el PC en casa esa semana.
- [ ] Al desconectar el nodo A, su estado pasa a `offline` en < 2 min.
- [ ] La BD no tiene puertos publicados (`docker compose port timescaledb 5432` no devuelve nada).
- [ ] El bridge tiene ≥ 5 pruebas.

## Errores comunes

QoS 2 sin necesidad · tópicos sin estructura · olvidar `restart:` · publicar en `0.0.0.0` (Docker se salta `ufw`) · dejar que TimescaleDB se ajuste a toda la RAM del portátil.

## Preguntas de entrevista

- *¿Por qué la base de datos no tiene puerto?* Está en una red `internal`. Solo el bridge (que escribe) y Grafana/API (que leen) la alcanzan, cada uno con su rol.
- *¿Cómo detectas pérdidas?* Con el `seq` por nodo: (recibidos únicos ÷ esperados) = tasa de entrega.
