# 01 — Servidor: este PC en lugar de la Raspberry Pi

> Datos del equipo tomados directamente de este PC el 26-nov-2026. Los precios vienen de tiendas colombianas consultadas ese mismo día (ver [02](02-presupuesto-y-compras.md)).

## 1. Qué equipo es

| Recurso | Valor medido | ¿Alcanza para el stack? |
|---|---|---|
| Modelo | MacBook Pro 12,1 (13", principios de 2015) | — |
| CPU | Intel Core i5-5257U, 2 núcleos / 4 hilos, VT-x | Sí. El stack completo usa menos de 5 % de CPU en reposo |
| RAM | 7,7 GiB + 9,7 GiB swap (zram + disco) | **Justa.** Hoy hay 6,4 GiB en uso por el navegador, Discord, etc. Hay que limitar la memoria de cada contenedor |
| Disco | SSD Apple 128 GB, 36 GB libres | Sí. Un año de datos de 2–3 nodos ocupa menos de 100 MB; las imágenes Docker ≈ 1,5 GB |
| SO | Debian 13 (trixie), kernel 6.12 | Sí, amd64: todas las imágenes oficiales existen |
| Docker | 29.10.1 + Compose v5.8.0, servicio activo | Ya instalado |
| Tailscale | 1.104.7 instalado (sesión cerrada) | Hay que volver a iniciar sesión en casa |
| OpenSSL | 3.5.9 (rama LTS) | Es exactamente la versión que pide la guía para la CA |
| Python | 3.13.5 | Sí (la guía pide ≥ 3.11) |
| Wi-Fi | Broadcom BCM43602 (`brcmfmac`), modos `managed` + `AP` **simultáneos** | **Clave para el aislamiento:** el propio PC puede crear una red Wi-Fi solo para los nodos |
| Ethernet | No tiene puerto | Todo va por Wi-Fi (un adaptador Thunderbolt/USB-Ethernet es opcional) |
| Batería | 966 ciclos, 86,5 % de la capacidad de diseño (5.674 / 6.559 mAh) | Sirve de **UPS gratis** ante cortes de luz, pero hay que vigilarla (sección 5) |
| Escritorio | GNOME | Hay que desactivar la suspensión automática |

### Comparación con la Raspberry Pi de la guía

| Criterio | Este MacBook | Raspberry Pi 5 4 GB |
|---|---|---|
| Costo inicial | **COP 0** | Desde **COP 481.950** (Sigma, en oferta) o 547.000–559.300 (Dynamo, Didácticas). El kit con fuente y carcasa cuesta **COP 864.900** (Electronilab). Hay que sumar un SSD por USB, porque la microSD se desgasta |
| Energía 24/7 (estimada) | ~12 W → 8,8 kWh/mes → **≈ COP 8.900/mes** | ~5 W → 3,7 kWh/mes → ≈ COP 3.700/mes |
| UPS ante cortes | **Incluido** (batería, ~2–4 h estimadas) | Hay que comprarlo |
| Almacenamiento | SSD interno (no hay desgaste de microSD) | microSD o SSD extra |
| RAM | 8 GB, compartidos con tu uso diario | 4 GB dedicados |
| Disponibilidad | Se apaga para los nodos si te llevas el portátil | Siempre en casa |

**Recuperación de la inversión en una Pi 5:** la diferencia de energía es ≈ COP 5.200/mes, así que la Pi tardaría unos **93 meses (≈ 7,7 años)** en pagarse solo con el ahorro de luz. Para este proyecto, el PC gana con claridad.

> Tarifa usada: COP 1.016,94/kWh (Enel Bogotá, noviembre de 2026; es la tarifa plena de estrato 4 y la que pagan los estratos 1–3 por encima de los 130 kWh de subsistencia). El consumo de 12 W es una **estimación**: mídelo en la fase 0 (sección 6).

## 2. Presupuesto de memoria (el recurso crítico)

Con 8 GB compartidos con el navegador, cada contenedor lleva un límite (`mem_limit`) y TimescaleDB se ajusta para no reservar RAM pensando que tiene el equipo entero.

| Servicio | Límite | Nota |
|---|---|---|
| Mosquitto 2.1 | 64 MB | Usa < 10 MB con pocos nodos |
| TimescaleDB (PostgreSQL) | 512 MB | `TS_TUNE_MEMORY=512MB`, `TS_TUNE_NUM_CPUS=2`, `max_connections=20` |
| Grafana OSS | 256 MB | Sin plugins extra |
| Bridge (Python) | 128 MB | |
| API (FastAPI) | 128 MB | Fase 5 |
| Alertas (Telegram + Open-Meteo) | 96 MB | Fase 5 |
| Nginx (espejo OTA) | 32 MB | Fase 4 |
| Nodo virtual + nodo intruso | 64 MB c/u | Solo cuando se prueban |
| **Total** | **≈ 1,3 GB** | Cabe, siempre que cierres pestañas pesadas cuando el PC haga de servidor |

Si el sistema empieza a usar mucho swap, lo primero que se recorta es Grafana: se apaga y se consulta solo cuando se necesita.

## 3. Preparar el host (fase 0, ~1 hora)

Los archivos de configuración del host van en `infra/host/` del repositorio para que queden versionados.

### 3.1 Que no se duerma con la tapa cerrada

```ini
# /etc/systemd/logind.conf.d/10-servidor-iot.conf
[Login]
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
HandleLidSwitchDocked=ignore
```

```bash
sudo systemctl restart systemd-logind      # cierra la sesión gráfica: guarda tu trabajo antes
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
# (si luego activas el modo ahorro de la sección 7, desbloqueas sleep.target y suspend.target)
# GNOME: Configuración → Energía → Suspensión automática: Desactivada (con corriente y con batería)
gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-ac-type 'nothing'
gsettings set org.gnome.settings-daemon.plugins.power sleep-inactive-battery-type 'nothing'
```

Para revertir: `sudo systemctl unmask ...` y borrar el archivo `.conf`.

### 3.2 Docker arranca solo y los contenedores se reinician

```bash
sudo systemctl enable docker containerd
# en docker-compose.yml, cada servicio: restart: unless-stopped
```

### 3.3 Wi-Fi sin ahorro de energía (evita cortes de MQTT)

```ini
# /etc/NetworkManager/conf.d/wifi-powersave-off.conf
[connection]
wifi.powersave = 2
```

### 3.4 Direcciones estables

- **Lado IoT:** el PC será siempre `192.168.50.1` en la red Wi-Fi propia de los nodos (ver [03](03-arquitectura-y-aislamiento.md)). Esa IP no depende del router de tu casa, así que el certificado del broker nunca se rompe por un cambio de DHCP.
- **Lado casa:** pide una reserva DHCP en el router para la MAC de `wlp3s0`. El nombre `plantas-srv.local` lo publica `avahi-daemon`, que ya está instalado.
- **Acceso remoto:** con Tailscale, el PC conserva su IP `100.x.y.z` en cualquier red.

### 3.5 Puertos publicados solo donde corresponde

Docker **se salta las reglas de `ufw`** cuando publica puertos. Por eso nunca se publica en `0.0.0.0`:

```yaml
ports:
  - "192.168.50.1:8883:8883"     # MQTT/TLS solo en la red IoT
  - "100.x.y.z:3000:3000"        # Grafana solo por Tailscale
  - "127.0.0.1:5432:5432"        # (opcional) Postgres solo local, para depurar
```

### 3.6 Respaldo nocturno

Un `systemd timer` ejecuta `pg_dump` cada noche hacia `~/respaldos/` y conserva 14 días. La **llave privada de la CA no vive en el PC**: va en una USB guardada aparte.

## 4. Riesgo 1: el portátil sale de casa

Hoy el PC está conectado a la red **"Riwi Coders"**. Cuando te lo llevas, los nodos se quedan sin broker (y, con el diseño de [03](03-arquitectura-y-aislamiento.md), también sin su Wi-Fi).

La guía ya tiene la respuesta, y aquí la convertimos en un argumento a favor del proyecto:

- **Store-and-forward en flash:** el ESP32-S3 N16R8 tiene 16 MB de flash. Una partición LittleFS de 4 MB guarda unas 65.000 lecturas de 64 bytes, es decir **más de 200 días** a una lectura cada 5 minutos. Cuando el servidor vuelve, el nodo envía el atraso.
- **El riego no depende del servidor:** la decisión vive en el firmware (fase 5).
- **Métrica para el CV:** "Servidor fuera de línea X horas, **0 lecturas perdidas**" (se mide con el número de secuencia `seq`).

Lo que **sí** se pierde mientras el PC está fuera: las alertas de Telegram en tiempo real y ver Grafana. Para las semanas en que necesites datos continuos (las métricas de la fase 2), deja el PC en casa.

> **Tailscale en Riwi:** el health check de este PC muestra que un equipo **Fortinet** de esa red intercepta TLS (`x509: certificate signed by unknown authority`) y bloquea Tailscale. En casa funcionará. Desde Riwi, usa los datos del celular para ver Grafana.

## 5. Riesgo 2: la batería del portátil

- Tiene 966 ciclos y conserva el 86,5 %. Estar enchufada al 100 % todo el día con calor acelera el desgaste y, en Mac antiguos, puede **inflar la batería**.
- En este equipo, Linux no expone un límite de carga (no existe `charge_control_end_threshold` en `/sys/class/power_supply/BAT0/`).
- **Mitigación:** ubica el PC **dentro de la casa** (nunca en el patio), ventilado, con la tapa entreabierta o sobre una base. Revísalo una vez al mes: si el trackpad se levanta o la carcasa se abomba, **desconéctalo y cambia la batería**.
- A favor: la batería funciona como UPS. Un corte de luz corto no tumba el servidor y los nodos no notan nada.

## 6. Medir el consumo real (fase 0, 15 minutos)

```bash
# Desconecta el cargador 10 minutos con el stack corriendo y la pantalla apagada:
cat /sys/class/power_supply/BAT0/power_now      # µW (instantáneo)
sudo powertop --time=60 --html=consumo.html     # informe con el consumo en W
```

Anota los vatios en `docs/metricas.md`. Ese número reemplaza el "12 W estimado" en el costo mensual.

## 7. Modo ahorro: el PC se suspende y se despierta solo (opcional)

> Se activa **después** de que las fases 2–3 funcionen con el PC encendido 24/7. Así tienes una línea base para comparar.

### Qué soporta este PC (verificado el 26-nov-2026)

| Comprobación | Resultado |
|---|---|
| `/sys/power/state` | `freeze mem disk` |
| `/sys/power/mem_sleep` | `s2idle [deep]`: suspensión profunda S3 activa |
| Reloj con alarma de despertar | `/sys/class/rtc/rtc0` presente |
| `rtcwake` | Instalado (`/usr/sbin/rtcwake`) |

Se usa **suspender (S3) + alarma del RTC**, no apagado total. En los Mac, arrancar solo desde apagado no es fiable en Linux, y desde S3 el PC vuelve en segundos con los contenedores tal como estaban (la RAM queda alimentada).

### Cómo funciona el ciclo

```
 ┌─ despierta (RTC) ─► Wi-Fi y AP "plantas-iot" vuelven ─► nodos reconectan
 │                                                         y envían su atraso
 │   bridge guarda en TimescaleDB ─► alertas envían un resumen por Telegram
 │   ¿atraso vaciado y ≥ 10 min despierto? ── no ─► esperar
 │                    │ sí
 └── rtcwake -m no -s 3600 && systemctl suspend ◄─┘   (duerme 1 h)
```

0. **Desbloquea solo la suspensión** que bloqueaste en la sección 3.1. La tapa y GNOME siguen sin suspender solos; únicamente el script decide cuándo dormir:
   ```bash
   sudo systemctl unmask sleep.target suspend.target
   ```
1. **Prueba manual** (te suspende el PC; guarda tu trabajo antes):
   ```bash
   sudo rtcwake -m no -s 60 && sudo systemctl suspend   # programa la alarma y suspende vía systemd
   ```
   Se usa `-m no` + `systemctl suspend`, y no `rtcwake -m mem`, porque `-m mem` se salta systemd y entonces **no se ejecuta** el hook del paso 3.
   Verifica al volver: Wi-Fi conectado, `ap0` arriba, `docker ps` con todo *Up*.
2. **Script `infra/host/ciclo-servidor.sh`:** espera hasta que el bridge reporte "sin atraso" (p. ej., ningún mensaje con `ts` de más de 2 min de antigüedad durante el último minuto) y luego ejecuta `rtcwake -m no -s 3600 && systemctl suspend`. Lo dispara un `systemd timer`.
3. **Hook al despertar** `/usr/lib/systemd/system-sleep/plantas-iot`: en `post`, reinicia `plantas-ap.service` (hostapd + dnsmasq) y `chrony`. El driver `brcmfmac` a veces no recupera bien el modo AP tras suspender.
4. **No suspender si estás usando el PC:** el script sale sin suspender si hay una sesión gráfica activa o si existe `/run/plantas-no-dormir` (un interruptor manual: `sudo touch /run/plantas-no-dormir`).
5. **En los nodos:** cuando el AP desaparece, reintentan con *backoff* hasta 5 min y siguen guardando en LittleFS. Su reloj interno mantiene la hora entre ciclos de SNTP.

### En qué ahorramos

Cálculo estimado con 12 W despierto y ~1 W suspendido, despierto 10 min de cada hora, a COP 1.016,94/kWh. Reemplázalo con tu medición de la sección 6.

| Concepto | 24/7 encendido | Modo ahorro | Ahorro |
|---|---|---|---|
| Potencia promedio | ~12 W | ~2,8 W | −77 % |
| Energía al mes | ~8,8 kWh | ~2,1 kWh | ~6,7 kWh |
| Costo al mes | ≈ COP 8.900 | ≈ COP 2.100 | **≈ COP 6.800/mes (≈ COP 81.000/año)** |
| Horas de batería al 100 % y caliente | 24 h/día | ~4 h/día | Menos desgaste e hinchamiento |
| Calor y ruido del PC | Constante | Casi nulo | — |
| CPU/RAM para tu uso diario | El stack ocupa ~1,3 GB siempre | Igual cuando está despierto | — |

### Qué mantenemos (no cambia)

- **Cero lecturas perdidas:** los nodos guardan todo en flash y lo envían al despertar el servidor. Se sigue midiendo con `seq`.
- **Una lectura cada 5 min:** los nodos miden con la misma frecuencia; solo cambia **cuándo** llegan los datos al servidor.
- **Riego seguro:** la decisión, los límites duros y el temporizador viven en el nodo B y no dependen del servidor.
- **Seguridad y aislamiento:** mTLS, ACL, red IoT sin internet y roles de la base de datos funcionan igual en cada ciclo.
- **Historial completo en Grafana:** las curvas quedan iguales; solo se rellenan por bloques.
- **Respaldo nocturno:** el timer de `pg_dump` usa `WakeSystem=true` para despertar el PC si hace falta.

### Qué sacrificamos

| Se pierde | Impacto | Mitigación |
|---|---|---|
| Alertas en tiempo real | Una alerta ("sensor inválido", "nodo offline", calor) puede tardar **hasta 1 h** | Baja el ciclo a 30 min, o deja despierto el PC en semanas críticas |
| Ver Grafana por Tailscale en cualquier momento | Solo cuando el PC está despierto | Al despertar, Telegram envía un resumen con lo más importante |
| Detectar al instante un nodo caído | El LWT se publica, pero se ve en el siguiente ciclo | Aceptable: el nodo sigue guardando y regando |
| La red `plantas-iot` siempre arriba | Desaparece mientras el PC duerme | Los nodos ya toleran no tener servidor |
| Ajuste por clima (ET0) en tiempo real | Se calcula una vez por ciclo | El clima cambia en horas, no en minutos: sin impacto real |

### Métricas para el portafolio

- Consumo medido en W: 24/7 frente a modo ahorro (`powertop`, sección 6).
- Lecturas recuperadas por ciclo y **lecturas perdidas = 0**.
- Tiempo para vaciar el atraso después de despertar (p50/p95).

Línea para el CV: *"Implemented gateway duty-cycling (S3 suspend + RTC wake) with store-and-forward on the nodes, cutting server energy use by ~77 % with zero data loss."* Reemplaza el % con tu medición.

## 8. Checklist del servidor listo

- [ ] La tapa cerrada no suspende el equipo; `systemctl status sleep.target` aparece como *masked*.
- [ ] `docker compose up -d` y luego `sudo reboot`: todo vuelve a levantar solo.
- [ ] `docker stats` muestra el stack en menos de 1,3 GB.
- [ ] Ningún puerto está publicado en `0.0.0.0` (`ss -tlnp` lo confirma).
- [ ] El respaldo nocturno existe y se probó restaurarlo una vez.
- [ ] Hay una lectura de consumo en vatios en `docs/metricas.md`.
- [ ] (Opcional, modo ahorro) `rtcwake -m no -s 60 && systemctl suspend` vuelve solo con el Wi-Fi, `ap0` y Docker sanos.
