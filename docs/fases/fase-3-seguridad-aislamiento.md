# Fase 3 — Seguridad y aislamiento (semanas 6–9, ~45 h)

**Objetivo:** firmware en ESP-IDF + FreeRTOS, **TLS mutuo** con un certificado por nodo, ACL de mínimo privilegio, configuración por mensajes retenidos y **red IoT aislada**. Entra el **nodo B**.
**Resultado visible:** cambias el umbral de una maceta desde el PC y el nodo lo aplica, **y** `nodo-a` no logra publicar en los tópicos de `nodo-b`.

Es la fase que más pesa en el CV. Corresponde a las capas 1, 2 y 3 de [03-arquitectura-y-aislamiento.md](../03-arquitectura-y-aislamiento.md).

## Paso a paso

### 1. Firmware a ESP-IDF + FreeRTOS

- Tarea `sensing` → cola → tarea `mqtt`; watchdog de tareas (TWDT).
- Reconexión con *backoff* exponencial con jitter.
- **Store-and-forward en LittleFS:** partición de 4 MB en la flash de 16 MB (≈ 65.000 lecturas, más de 200 días). Este es el seguro para cuando el MacBook sale de casa.
- **Un mismo binario para A y B:** las capacidades (`soil×2+ambiente` o `soil×2+bomba`) llegan por `config/desired` y se guardan en NVS.

### 2. PKI propia con OpenSSL 3.5 (`infra/pki/`)

> Tu shell de inicio es **fish**, y `<(...)` es sintaxis de bash. Corre estos comandos dentro de `bash` o, mejor, en el script `infra/pki/emitir.sh` con `#!/usr/bin/env bash`.

```bash
# CA (curva elíptica: menos costo en el microcontrolador). La llave SALE del PC después.
openssl ecparam -name prime256v1 -genkey -noout -out ca.key
openssl req -x509 -new -key ca.key -sha256 -days 1825 -subj "/CN=Plantas Root CA" -out ca.crt

# Broker: el SAN debe incluir la IP IoT y el nombre; si no, el ESP32 rechaza la conexión
openssl ecparam -name prime256v1 -genkey -noout -out broker.key
openssl req -new -key broker.key -subj "/CN=plantas-srv" -out broker.csr
openssl x509 -req -in broker.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 825 -sha256 \
  -extfile <(printf "subjectAltName=IP:192.168.50.1,DNS:plantas-srv,DNS:plantas-srv.local\nextendedKeyUsage=serverAuth") \
  -out broker.crt

# Un certificado por identidad: nodo-a, nodo-b, nodo-c, intruso, bridge, api, alerts
for cn in nodo-a nodo-b nodo-c intruso bridge api alerts; do
  openssl ecparam -name prime256v1 -genkey -noout -out out/$cn.key
  openssl req -new -key out/$cn.key -subj "/CN=$cn" -out out/$cn.csr
  openssl x509 -req -in out/$cn.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 825 -sha256 \
    -extfile <(printf "extendedKeyUsage=clientAuth") -out out/$cn.crt
done
```

- Escribe un script `infra/pki/emitir.sh <cn>` y **nunca** subas `out/` ni `ca.key`.
- Guarda `ca.key` en la USB y bórrala del disco (`shred -u ca.key`).

### 3. Mosquitto con mTLS + plugin acl-file

Copia `mosquitto.conf` y `acl` de la capa 2 de [03](../03-arquitectura-y-aislamiento.md). Cambia el puerto publicado a `192.168.50.1:8883:8883` y **elimina el 1883**.

### 4. Secretos del nodo en NVS, no en el firmware

Con el *NVS Partition Generator* de ESP-IDF genera un `nvs_certs_nodo-a.bin` con su certificado y llave, y graba esa partición aparte. Así el binario de la OTA es el mismo para todos los nodos y nunca contiene llaves.

### 5. Red IoT aislada (si elegiste el plan A o B en la fase 0)

Convierte la prueba de la fase 0 en servicios permanentes del host (archivos en `infra/host/`):

**dnsmasq** (`/etc/dnsmasq.d/plantas-iot.conf`):

```conf
interface=ap0
bind-interfaces
dhcp-range=192.168.50.100,192.168.50.150,255.255.255.0,12h
dhcp-host=AA:BB:CC:DD:EE:01,nodo-a,192.168.50.11     # MAC reales de tus ESP32
dhcp-host=AA:BB:CC:DD:EE:02,nodo-b,192.168.50.12
dhcp-option=3                                         # opción 3 (router) vacía: sin gateway, no hay salida
dhcp-option=option:ntp-server,192.168.50.1
port=0                                                # sin DNS: los nodos usan la IP
```

**chrony** como servidor NTP solo para la red IoT: `allow 192.168.50.0/24`. Los certificados necesitan la hora correcta.

**nftables** (`/etc/nftables.d/plantas-iot.nft`):

```nft
table inet plantas_iot {
  chain input {
    type filter hook input priority filter; policy accept;
    iifname "ap0" ct state established,related accept
    iifname "ap0" udp dport { 67, 123 } accept          # DHCP, NTP
    iifname "ap0" drop                                    # nada más llega al host directamente
  }
  chain forward {
    type filter hook forward priority filter - 10; policy accept;
    # Docker activa ip_forward; sin esta regla, la red IoT podría salir a internet o a tu LAN
    iifname "ap0" ct status dnat tcp dport { 8883, 8443 } accept   # solo broker y espejo OTA
    iifname "ap0" drop
    oifname "ap0" ct state established,related accept
    oifname "ap0" drop
  }
}
```

> Los puertos publicados por Docker pasan por DNAT y luego por la cadena `forward`, no por `input`. Por eso 8883/8443 se permiten en `forward` con `ct status dnat`. Verifica con `sudo nft list ruleset` que tu regla quede antes de las de Docker, o usa la cadena `DOCKER-USER`.

Un servicio `systemd` (`plantas-ap.service`) crea `ap0`, asigna `192.168.50.1/24` y arranca hostapd y dnsmasq al iniciar el PC.

### 6. Estado deseado / reportado

La API (o por ahora un script) publica la configuración completa, retenida, en `devices/{cn}/config/desired`. El nodo la valida, la aplica, la guarda en NVS y responde en `config/reported`. Los límites duros del firmware **no** se pueden cambiar desde aquí (fase 5).

### 7. Pruebas de aislamiento (`tools/intruder/`)

Implementa los casos 1–6 y 8 de la tabla de [03](../03-arquitectura-y-aislamiento.md#pruebas-de-aislamiento-lo-que-va-al-ci-y-al-video). Deben correr con `docker compose run --rm intruso pytest`.

### 8. Modelo de amenazas STRIDE (1 página)

`docs/threat-model.md`: un flujo por fila (nodo→broker, API→nodo, OTA, Tailscale→Grafana, USB de la CA, **PC fuera de casa**, **red Wi-Fi IoT**).

## Fase terminada cuando

- [ ] Un cliente sin certificado no conecta, y uno con certificado de otra CA tampoco.
- [ ] `nodo-a` **no** puede publicar en `devices/nodo-b/...` (test en verde).
- [ ] `nodo-b` lee `devices/nodo-a/telemetry` pero **no** puede publicar ahí (conducto de solo lectura, test en verde).
- [ ] Cambiar `config/desired` cambia el comportamiento del nodo sin reflashear.
- [ ] 30 min sin Wi-Fi (o con el PC fuera) → **0 lecturas perdidas** según `seq`.
- [ ] Desde un teléfono conectado a `plantas-iot` no hay internet, no se ve la LAN de casa y no se ve el otro nodo.
- [ ] `git log -p | gitleaks detect` no encuentra secretos.

## Errores comunes

Broker sin SAN con la IP · ESP32 sin hora → TLS falla · `ca.key` olvidada en el disco · usar `acl_file` de tutoriales viejos · AP en un canal distinto al de `wlp3s0` · olvidar que `ip_forward=1` por Docker deja la red IoT con salida.

## Preguntas de entrevista

- *¿Qué haces si roban un nodo?* Lo revocas (CRL), emites otro, y el ACL ya limitaba el daño a sus propios tópicos. La red IoT tampoco le da salida a internet.
- *¿Por qué una red Wi-Fi propia si ya tienes mTLS?* Defensa en profundidad: si un nodo se compromete por firmware, no puede escanear tu LAN ni exfiltrar datos.
