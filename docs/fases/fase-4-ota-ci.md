# Fase 4 — OTA y CI (semanas 10–13, ~38 h)

**Objetivo:** actualizar los nodos a distancia sin riesgo de dejarlos inservibles, y que cada cambio se compile y se pruebe solo, **incluidas las pruebas de aislamiento**.
**Resultado visible:** con un tag de Git, el CI publica el firmware; el espejo local lo descarga; ordenas la OTA primero al nodo A y luego al B, y una versión rota vuelve sola a la anterior.

## Adaptación clave: OTA desde un espejo local

Con la red IoT aislada, los nodos **no tienen internet** y no pueden descargar de GitHub Releases. Ese es justo el patrón de las redes industriales (OT), y suma al CV:

```
GitHub Actions ──(tag v1.3.0)──► GitHub Releases (firmware.bin + .sha256)
                                         │  (salida a internet solo desde la red Docker "egress")
                                   ota-sync (contenedor)
                                   verifica SHA-256 → copia al volumen
                                         │
nodos ◄──HTTPS :8443 (cert de tu CA)── nginx (red "edge", 192.168.50.1:8443)
```

- `ota-sync` consulta la API de Releases cada hora (o cuando lo disparas), verifica el hash y deja el binario en el volumen de nginx.
- El nodo descarga con `esp_https_ota` validando el certificado de **tu CA** (no hace falta el bundle de CAs públicas) y vuelve a comparar el SHA-256 con el de la orden `ota`.
- Plan C (nodos en la Wi-Fi de casa): se puede descargar directo de GitHub, pero el espejo sigue siendo mejor historia.

## Paso a paso

1. Tabla de particiones con `ota_0`, `ota_1` y `otadata`, la partición LittleFS (4 MB) y la NVS de certificados. Activa el **rollback**.
2. **Autoprueba:** si en 60 s el nodo no conecta al broker por mTLS, **no** marca la imagen como válida y en el próximo reinicio vuelve a la anterior.
3. **Workflow de CI** (`.github/workflows/ci.yml`):
   - `firmware`: compila con `espressif/esp-idf-ci-action` (v6.1) y corre `cppcheck`.
   - `firmware-host-tests`: pruebas de la lógica pura (calibración, reglas de riego, parseo de config) con Unity en Linux. Al menos 10.
   - `backend`: `pytest` del bridge y la API. Al menos 10.
   - **`isolation`:** levanta Mosquitto con la config real del repo y certificados **efímeros** generados en el job (nunca los reales), y corre `tools/intruder/`. Es la prueba que un reclutador recuerda.
   - `sbom`: `esp-idf-sbom` genera el SPDX del firmware.
   - `release` (solo en tags `v*`): adjunta `firmware.bin` + `firmware.sha256` + SBOM.
4. Script o endpoint que publica la orden `ota` retenida (`{version, url, sha256}`) **para un nodo**. Al terminar, **borra el retenido**.
5. **Despliegue por etapas:** primero `nodo-c` (virtual, simula la OTA), luego `nodo-a` y por último `nodo-b`, el que tiene bomba y es el más crítico.
6. **Prueba de rollback:** publica a propósito la versión `v1.3.1-roto` con un broker equivocado y **graba el video** de cómo vuelve sola.
7. Cada nodo reporta `fw` en la telemetría. En Grafana, un panel de "versión por nodo".

## Fase terminada cuando

- [ ] CI en verde, con el badge en el README.
- [ ] ≥ 10 pruebas en C, ≥ 10 en Python, y el job `isolation` en verde.
- [ ] Una OTA correcta y una rota (con rollback) grabadas en video.
- [ ] Grafana muestra la versión por nodo.
- [ ] Los nodos actualizan **sin salida a internet**, desde el espejo local.

## Errores comunes

Marcar la imagen válida apenas arranca · pruebas que dependen del hardware · dejar la orden `ota` retenida · **usar los certificados reales en el CI**.

## Preguntas de entrevista

- *¿Cómo actualizas dispositivos sin internet?* Con un espejo en la zona IoT que sincroniza desde la zona con salida, verifica la integridad y sirve por TLS con mi CA. Es el mismo patrón que en plantas industriales.
- *¿Cómo evitas dejar un nodo inservible?* Dos particiones, autoprueba, rollback, despliegue canario y la prueba hecha a propósito.
