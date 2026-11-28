# Fase 0 — Preparación (semana previa, ~8–10 h)

**Objetivo:** entorno listo, PC preparado como servidor y decisiones de red tomadas antes de comprar.
**Resultado visible:** repositorio creado, `hello_world` de ESP-IDF 6.1 compilando, LED parpadeando en Wokwi y el AP de prueba `plantas-iot` visible desde el celular.

## Compras de esta fase

Haz el pedido de la **tanda 1** ([02](../02-presupuesto-y-compras.md)) **el primer día**. Así el hardware llega mientras avanzas en el simulador.

## Paso a paso

### 1. Repositorio (30 min)

1. Crea `iot-plantas` en GitHub (público, para tener Actions gratis) con la estructura del [README](../../README.md).
2. **Escribe el `.gitignore` antes del primer commit:**
   ```gitignore
   *.key
   *.pem
   *.crt
   *.csr
   *.srl
   *.p12
   .env
   infra/pki/out/
   infra/mosquitto/certs/
   secrets/
   ```
3. Agrega un `pre-commit` con `detect-secrets` o `gitleaks`. Es la primera línea de defensa del riesgo "filtrar llaves en GitHub".

### 2. Toolchain (1–2 h)

- VS Code + extensión **ESP-IDF v6.1**. Usa el driver nuevo `i2c_master`; el viejo `driver/i2c.h` está en fin de vida.
- Compila `hello_world` para el `esp32s3`.
- Wokwi: ESP32-S3 + LED + potenciómetro en un pin **ADC1**.

### 3. Preparar el PC como servidor (1 h)

Sigue la sección 3 de [01-servidor-pc.md](../01-servidor-pc.md):

- [ ] `logind` ignora la tapa; los targets de suspensión quedan *masked*; GNOME no suspende.
- [ ] `systemctl enable docker containerd`.
- [ ] Wi-Fi sin ahorro de energía.
- [ ] Reserva DHCP en el router para la MAC de `wlp3s0`.
- [ ] `sudo tailscale up` **en casa** (en Riwi, Fortinet lo bloquea).
- [ ] Medir el consumo en W con `powertop` y anotarlo en `docs/metricas.md` (es el dato del cálculo C4 de [05](../calculos/guia-calculos.md)).

### 4. Prueba de concepto del AP aislado (1–2 h) — decide el plan de red

Esto define si necesitas comprar el adaptador USB (plan B) o no.

```bash
sudo apt install hostapd
iw dev wlp3s0 info | grep channel          # anota el canal; debe ser 2,4 GHz (1–13)
# Si está en 5 GHz: conéctate a la banda de 2,4 GHz del router primero.
sudo iw dev wlp3s0 interface add ap0 type __ap
```

`infra/host/hostapd-plantas.conf` (mínimo de prueba):

```conf
interface=ap0
driver=nl80211
ssid=plantas-iot
hw_mode=g
channel=6              # ← EL MISMO canal que wlp3s0
wpa=2
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
wpa_passphrase=cambia-esta-clave-larga
ap_isolate=1
```

```bash
sudo ip addr add 192.168.50.1/24 dev ap0
sudo hostapd infra/host/hostapd-plantas.conf
# Desde el celular: ¿aparece "plantas-iot"? ¿Conecta? ¿El PC sigue navegando por wlp3s0?
```

| Resultado | Decisión |
|---|---|
| Aparece, conecta y el PC mantiene internet durante 30 min | **Plan A:** AP integrado. COP 0 |
| Se cae, no aparece o tumba `wlp3s0` | **Plan B:** adaptador USB RT5370/MT7610U (≈ COP 25–53k) |
| No quieres complicarte ahora | **Plan C:** los nodos en la Wi-Fi de casa. El aislamiento de red se agrega después |

Documenta el resultado en `docs/adr/0001-red-iot.md`: es tu **primer ADR**.

### 5. Requisitos y amenazas en una página (1 h)

`docs/requisitos.md`: qué se mide (humedad de suelo ×5: huerta ×2, ornamentales ×2 y suculenta ×1; luz, temperatura, humedad y presión del aire), cada cuánto (5 min), qué pasa si se cae la red (store-and-forward) o si el PC sale de casa, y las condiciones del sitio: patio bajo techo de teja (**¿opaca o translúcida? ¿zinc?**), sin lluvia directa, con salpicaduras del riego. Anota qué plantas tienes y en qué grupo va cada una: huerta, ornamentales (flores y hoja) o suculentas.

### 6. Señal Wi-Fi en el sitio final (15 min)

Con el celular conectado a `plantas-iot`, párate donde irán los nodos, bajo la teja, y mira la intensidad de la señal (en Android: *Ajustes → Wi-Fi → red*, o una app de análisis Wi-Fi). Si es muy débil, acerca el PC al patio (siempre dentro de la casa) antes de decidir el plan de red.

## Fase terminada cuando

- [ ] El repo existe con `.gitignore`, README y un hook de secretos.
- [ ] `hello_world` compila con ESP-IDF 6.1.
- [ ] El checklist del servidor de [01](../01-servidor-pc.md) va al menos por la mitad.
- [ ] El ADR 0001 dice qué plan de red se usará.
- [ ] El pedido de la tanda 1 está hecho.

## Preguntas de entrevista

- *¿Por qué un ESP32 como nodo y un PC como servidor?* Consumo, costo, arranque instantáneo y menos superficie de ataque en el borde. El servidor necesita Linux, Docker y disco.
- *¿Por qué reutilizar un portátil y no comprar una Pi?* Costo 0 frente a más de COP 482k, UPS incluido y SSD sin desgaste de microSD. La desventaja (la movilidad) se resolvió con store-and-forward.
