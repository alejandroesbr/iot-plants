# 03 — Arquitectura y aislamiento

## El problema

Todas las plantas están juntas en un mismo lugar del patio, bajo un techo de teja. Técnicamente bastaría con **un ESP32 con varios sensores**. Pero un sistema de un solo nodo no demuestra lo que piden las vacantes de IoT: identidad por dispositivo, mínimo privilegio, segmentación de red y contención de fallas.

## La solución: un patio, tres zonas lógicas

Las plantas se reparten en **zonas lógicas**, cada una atendida por un nodo distinto. Aunque estén a 30 cm, para el sistema son "sitios" independientes, igual que en una flota real.

| Zona | Nodo (CN del certificado) | Tipo | Qué hace | Capacidades |
|---|---|---|---|---|
| A | `nodo-a` | ESP32-S3 físico | Ornamentales (flores y hoja, 2 sondas) + suculenta (1 sonda, solo monitoreo) + **estación de ambiente** (luz, temperatura, humedad, presión) | `soil×3, light, air` |
| B | `nodo-b` | ESP32-S3 físico | Huerta (2 sondas) + **controlador de riego**: una bomba, 2 válvulas (zona huerta y zona ornamentales) y un flotador en el depósito | `soil×2, pump, valve×2, tank_level` |
| C | `nodo-c` | **Contenedor Docker** (Python) | "Invernadero virtual": genera datos realistas con su propio certificado | `soil×2` (simulado) |
| — | `intruso` | Contenedor Docker | Prueba **a propósito** romper las reglas (solo en pruebas/CI) | ninguna |

Por qué funciona para el CV:

- **Escala sin costo:** el nodo C demuestra que agregar el nodo N es emitir un certificado y levantar un contenedor, sin tocar el broker ni el backend.
- **Capacidades distintas:** solo `nodo-b` puede recibir órdenes de bomba. El ACL lo hace cumplir, aunque alguien intente mandarle una orden de riego al nodo A.
- **Conducto controlado entre zonas:** como la bomba también riega las ornamentales, `nodo-b` necesita la humedad de `nodo-a`. En lugar de abrir todo, el ACL le da **solo lectura** de `devices/nodo-a/telemetry`. Es el modelo de *zonas y conductos* de IEC 62443: el flujo entre zonas existe, está declarado, es de un solo sentido y tiene un test.
- **Evidencia automatizada:** el `intruso` corre en el CI y en un comando local. Un reclutador ve un test en verde que dice "nodo-a no puede publicar en los tópicos de nodo-b".

## Mapa del sistema

```mermaid
flowchart LR
  subgraph PATIO["Patio — red Wi-Fi IoT 'plantas-iot' 192.168.50.0/24 (sin internet)"]
    A["nodo-a<br/>ESP32-S3<br/>suelo×3 + ambiente"]
    B["nodo-b<br/>ESP32-S3<br/>suelo×2 + bomba + 2 válvulas"]
  end

  subgraph PC["MacBook (Debian 13) — 192.168.50.1 en ap0"]
    direction TB
    FW{{"nftables<br/>solo 8883, 8443, DHCP, NTP"}}
    subgraph EDGE["red Docker: edge"]
      MQ["Mosquitto 2.1<br/>mTLS :8883 + acl-file"]
      OTA["nginx :8443<br/>espejo OTA"]
      C["nodo-c (virtual)"]
      X["intruso (tests)"]
    end
    subgraph DATA["red Docker: data (internal, sin salida)"]
      BR["bridge Python"]
      DB[("TimescaleDB")]
    end
    subgraph FRONT["red Docker: front"]
      GF["Grafana"]
      API["FastAPI"]
    end
    subgraph EGRESS["red Docker: egress (solo salida)"]
      AL["alertas<br/>Telegram + Open-Meteo"]
      SYNC["ota-sync<br/>GitHub Releases"]
    end
  end

  A -- "TLS mutuo" --> FW
  B -- "TLS mutuo" --> FW
  FW --> MQ
  FW --> OTA
  C --> MQ
  X -. "debe fallar" .-> MQ
  MQ --> BR --> DB
  GF --> DB
  API --> DB
  API -- "config/desired" --> MQ
  AL --> DB
  SYNC --> OTA
  TS(["Tailscale 100.x<br/>tu celular"]) --> GF
  TS --> API
```

## Las 6 capas de aislamiento

Cada capa se puede **demostrar con una prueba**. Esa es la diferencia entre "dije que era seguro" y "lo muestro".

### Capa 1 — Identidad: un certificado por nodo

- Una CA propia (OpenSSL 3.5) emite un certificado X.509 por nodo, `CN=nodo-a`, `CN=nodo-b`, etc., más uno para cada servicio del backend (`bridge`, `api`, `alerts`).
- Ningún dispositivo comparte contraseña. Mosquitto usa `require_certificate true` y `use_identity_as_username true`, así que el CN se convierte en el usuario.
- La llave privada de la CA vive **en una USB fuera del PC**.
- **Prueba:** un cliente sin certificado, o con uno firmado por otra CA, no completa el handshake TLS.

### Capa 2 — Autorización: cada nodo solo toca sus tópicos

`infra/mosquitto/acl` (plugin `acl-file` de Mosquitto 2.1):

```text
# Nodos: solo su propio árbol, y con permisos mínimos por tópico
pattern write devices/%u/telemetry
pattern write devices/%u/events
pattern write devices/%u/status
pattern write devices/%u/config/reported
pattern read  devices/%u/config/desired
pattern read  devices/%u/ota

# Solo nodo-b tiene actuador
user nodo-b
topic read devices/nodo-b/cmd/pump
# Conducto de solo lectura: la bomba también riega las ornamentales,
# así que nodo-b lee la humedad de nodo-a. No puede escribir ahí.
topic read devices/nodo-a/telemetry

# Backend: cada servicio con lo justo
user bridge
topic read devices/+/telemetry
topic read devices/+/events
topic read devices/+/status
topic read devices/+/config/reported

user api
topic write devices/+/config/desired
topic write devices/+/ota
topic write devices/nodo-b/cmd/pump
```

`mosquitto.conf` (fragmento):

```conf
listener 8883
cafile   /mosquitto/certs/ca.crt
certfile /mosquitto/certs/broker.crt
keyfile  /mosquitto/certs/broker.key
require_certificate true
use_identity_as_username true
tls_version tlsv1.3
allow_anonymous false

global_plugin /usr/lib/mosquitto_acl_file.so
plugin_opt_acl_file /mosquitto/config/acl
```

> Comprueba la ruta del `.so` dentro de la imagen con `docker run --rm eclipse-mosquitto:2.1 find / -name 'mosquitto_acl_file.so'`. Según la documentación oficial, la sintaxis es `global_plugin` + `plugin_opt_acl_file`. La opción vieja `acl_file` está obsoleta desde la 2.1.

- **Prueba:** `nodo-a` publica en `devices/nodo-b/telemetry` y nadie suscrito lo recibe. `nodo-a` no puede suscribirse a `devices/nodo-b/cmd/pump`.

### Capa 3 — Red: Wi-Fi IoT propia, sin internet y sin acceso a tu LAN

La tarjeta Broadcom BCM43602 del MacBook acepta **un modo cliente y un AP al mismo tiempo** (`iw list`: `#{ managed } <= 1, #{ AP } <= 1, #channels <= 1`). Eso permite:

- `wlp3s0` → tu Wi-Fi de casa (internet para el PC).
- `ap0` → red **`plantas-iot`** (WPA2/WPA3), solo para los nodos, con DHCP de `dnsmasq` en `192.168.50.0/24`.
- `ap_isolate=1` en hostapd: **un nodo no puede hablar con otro**, ni siquiera dentro de la misma red.
- nftables: desde `ap0` solo se permite DHCP, NTP (para la hora de los certificados), MQTT/TLS 8883 y el espejo OTA 8443. **Nada sale a internet ni a la LAN**: aunque Docker activa `ip_forward`, la cadena `forward` descarta todo lo que viene de `ap0` salvo el tráfico ya traducido (DNAT) hacia el broker y el espejo OTA.

Restricción importante: `#channels <= 1` obliga a que el AP use **el mismo canal** que la conexión del PC con el router. El ESP32 solo usa 2,4 GHz, así que el PC debe conectarse a la banda de **2,4 GHz** de tu router (hoy está en 5 GHz, canal 48). Si el router mezcla las dos bandas en un mismo nombre de red, crea un SSID solo de 2,4 GHz o fija el BSSID.

**Plan B**, si el AP integrado resulta inestable (el driver `brcmfmac` tiene fama de quisquilloso): un adaptador USB con chipset RT5370 o MT7610U, de COP 25.000–53.000 ([02](02-presupuesto-y-compras.md)).

**Plan C**, sin comprar nada: los nodos van a la red de casa y el aislamiento queda en las capas 1, 2, 4, 5 y 6, con nftables que solo acepta 8883 desde la MAC de cada nodo.

> Vocabulario para entrevistas: esto es una versión casera de **"zonas y conductos" de IEC 62443** (segmentación OT/IT). La zona IoT solo habla con el servidor por dos conductos definidos (8883 y 8443). No afirmes cumplimiento de la norma: di que te inspiraste en el modelo.

### Capa 4 — Contenedores: redes Docker separadas y mínimo privilegio

| Red Docker | `internal` | Servicios | Por qué |
|---|---|---|---|
| `edge` | no | Mosquitto, nginx OTA, nodo-c, intruso | Lo único que recibe tráfico de los nodos |
| `data` | **sí** (sin salida) | bridge, TimescaleDB, API, Grafana, alertas | La base de datos **no tiene puertos publicados ni salida a internet** |
| `front` | no | Grafana, API | Publicados **solo en la IP de Tailscale** |
| `egress` | no | alertas, ota-sync | Los únicos que salen a internet (Telegram, Open-Meteo, GitHub) |

En cada servicio: `read_only: true` cuando se pueda, `cap_drop: [ALL]`, `security_opt: [no-new-privileges:true]`, usuario no-root, `mem_limit` (ver [01](01-servidor-pc.md)) y secretos por `secrets:`, no por variables de entorno.

### Capa 5 — Datos: roles mínimos en PostgreSQL

| Rol | Permisos |
|---|---|
| `bridge_writer` | `INSERT` en `readings`, `events`, `node_status`. Sin `SELECT` ni `DELETE` |
| `grafana_ro` | `SELECT` en vistas, no en tablas crudas |
| `api_rw` | `SELECT` + `UPDATE` en `plant_config` |
| (opcional) RLS por zona | Un usuario de Grafana por zona que solo ve sus filas (`ALTER TABLE ... ENABLE ROW LEVEL SECURITY`). Demuestra multi-tenant |

- **Prueba:** con las credenciales de `grafana_ro`, un `INSERT` falla.

### Capa 6 — Fallas: un nodo caído no arrastra a los demás

- `nodo-b` decide el riego **localmente**, con límites duros (fase 5). La huerta depende solo de sus propias sondas; si `nodo-a` o el PC no están más de 24 h, las ornamentales pasan a un riego de respaldo reducido.
- El bridge valida cada mensaje contra el esquema JSON. Un mensaje inválido va a una tabla `dead_letter` y no tumba la ingesta de los demás nodos.
- LWT + `status` retenido por nodo: Grafana muestra `nodo-b: offline` mientras A y C siguen en verde.
- Store-and-forward por nodo (flash del ESP32-S3).
- **Prueba:** desconectas `nodo-b` 30 minutos. La tasa de entrega de A y C sigue al 100 %, y B recupera sus lecturas al volver.

## Contrato de tópicos

```
devices/{cn}/telemetry        nodo → broker   QoS 1   JSON con seq, ts, fw, lecturas
devices/{cn}/events           nodo → broker   QoS 1   riego, sensor inválido, reinicio
devices/{cn}/status           nodo → broker   QoS 1   retenido; LWT = "offline"
devices/{cn}/config/desired   api  → nodo     QoS 1   retenido; umbrales y límites
devices/{cn}/config/reported  nodo → broker   QoS 1   retenido; lo que el nodo aplicó
devices/{cn}/ota              api  → nodo     QoS 1   retenido; versión, URL, sha256
devices/nodo-b/cmd/pump       api  → nodo-b   QoS 1   solo nodo-b; el firmware limita
devices/nodo-a/telemetry      broker → nodo-b         conducto de solo lectura para el riego
```

Ejemplo de telemetría (`schema_version` permite evolucionarla sin romper el bridge):

```json
{
  "schema_version": 1,
  "seq": 18234,
  "ts": "2026-12-03T14:05:00Z",
  "fw": "1.4.2",
  "zone": "A",
  "soil": [{"ch": 0, "pct": 41.2, "raw": 2311}, {"ch": 1, "pct": 37.9, "raw": 2402}],
  "light_lux": 3840,
  "rssi_dbm": -63,
  "chip_t_c": 41.3,
  "air": {"t_c": 24.8, "rh": 61.0, "p_hpa": 752.4}
}
```

## Pruebas de aislamiento (lo que va al CI y al video)

`tools/intruder/test_isolation.py` (pytest + paho-mqtt) levanta Mosquitto con la configuración real del repo y comprueba:

| # | Caso | Resultado esperado |
|---|---|---|
| 1 | Cliente sin certificado | Falla el handshake TLS |
| 2 | Certificado de otra CA | Falla el handshake TLS |
| 3 | `nodo-a` publica en `devices/nodo-b/telemetry` | El suscriptor `bridge` no recibe nada |
| 4 | `nodo-a` se suscribe a `devices/+/telemetry` | No recibe datos de otros nodos |
| 5 | `nodo-a` publica en `devices/nodo-b/cmd/pump` | Denegado |
| 6 | `nodo-a` publica en `devices/nodo-a/config/desired` | Denegado (solo lo escribe la API) |
| 7 | Certificado revocado (CRL) | Falla la conexión (fase 6) |
| 8 | `grafana_ro` hace `INSERT` | Error de permisos en PostgreSQL |
| 9 | Desde `ap0`, intento de salir a 1.1.1.1:443 | Sin respuesta (manual, documentado con captura) |
| 10 | `nodo-b` publica en `devices/nodo-a/telemetry` | Denegado: el conducto es solo de lectura |
| 11 | `nodo-c` se suscribe a `devices/nodo-a/telemetry` | No recibe nada: solo `nodo-b` tiene ese conducto |

**Lo que dices en una entrevista:** *"Aunque las plantas están en un solo patio, modelé el sistema como una flota de tres sitios: identidad X.509 por dispositivo, ACL de mínimo privilegio, una red Wi-Fi IoT sin salida a internet creada por el propio servidor, redes Docker segmentadas y roles de base de datos. Cada garantía tiene un test automático en el CI."*
