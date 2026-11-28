---
name: libro-iot
description: Planifica, redacta y audita el libro técnico de Ingeniería de Sistemas IoT de Grado Industrial con ESP32-S3, OTA rollback, potencia INA219/MCP1700 y buses de sensores en ./libro-iot/.
---

# LIBRO_ACTIVO: Ingeniería de Sistemas IoT de Grado Industrial — Hardware ESP32-S3, Firmware Resiliente y Metrología de Campo

- **Directorio de trabajo:** `./libro-iot/`
- **Carpeta exclusiva de fuentes:** `./libro-iot/fuentes/`
- **Carpeta de salida de capítulos:** `./libro-iot/capitulos/`

## Audiencia y enfoque
Dirigido a ingenieros electrónicos, desarrolladores embebidos, integradores de telemetría y diseñadores de producto IoT. El enfoque debe llevar al lector del prototipo a dispositivos mantenibles en campo, priorizando integridad eléctrica, eficiencia energética, tolerancia a fallos de actualización y precisión metrológica.

## Estructura temática obligatoria (organízala en módulos y capítulos equilibrados en la Fase 1)
- **Módulo 1 — Arquitectura de hardware y diseño de PCB con ESP32-S3:**
  - Integración del SoC ESP32-S3 siguiendo las guías oficiales de diseño de hardware de Espressif: lista de verificación de esquemático, fuentes de alimentación, temporización de encendido y reinicio (power-up y reset), memoria Flash y PSRAM, fuente de reloj, diseño de radiofrecuencia (RF) y trazado de PCB, buses UART/SPI y gestión segura de pines de strapping.
- **Módulo 2 — Arquitectura de firmware resiliente y actualizaciones OTA en producción:**
  - Limitaciones de depender únicamente de dos ranuras de firmware OTA sin validaciones adicionales: máquina de estados de arranque, autopruebas de salud posarranque (health checks), mecanismo de rollback automático en ESP-IDF, límites anti-rollback y verificación criptográfica de actualizaciones firmadas (incluyendo escenarios sin Secure Boot completo por hardware).
  - Protocolo de pruebas de fallo inducido antes de liberar actualizaciones remotas.
- **Módulo 3 — Gestión energética, regulación de voltaje y metrología de potencia:**
  - Diseño de etapas de alimentación para nodos autónomos tomando como caso de análisis el componente `MCP1700-3302E/TO` (extrayendo topología, voltaje nominal, corriente de reposo, capacitores recomendados y límites térmicos estrictamente desde su hoja técnica completa en `./libro-iot/fuentes/`, sin asumir valores de memoria).
  - Caracterización de consumo con monitores bidireccionales de corriente y potencia por I2C (caso Texas Instruments `INA219`): alimentación de 3.0 a 5.5 V, rangos de voltaje de bus de 16 V y 32 V, ganancia programable sobre resistencia shunt hasta 320 mV, dimensionamiento de la resistencia shunt para corrientes bajas y cálculo de presupuesto energético en ciclos activo/reposo.
- **Módulo 4 — Buses de sensores, manufactura térmica y adquisición de señales de campo:**
  - Integración digital de sensores ambientales (casos Bosch Sensortec `BME280` —temperatura, humedad y presión, compatible en registros y desempeño con BMP280— y Aosong `AHT20` por I2C).
  - Riesgos de ensamblaje y retrabajo en producción: deriva permanente de offset en encapsulados sensibles al superar los límites térmicos y temporales de desoldadura manual especificados por el fabricante (como el umbral de 260 °C y el tiempo máximo definido en la guía oficial de manejo del BME280).
  - Adquisición analógica y conversión ADC en sensores capacitivos de campo (como módulos `v1.2` / `SKU:SEN0193`): estabilidad de referencia de voltaje, dispersión unidad a unidad por tolerancias de encapsulado y geometría, compensación térmica e implementación en firmware de curvas de calibración no lineales (puente técnico con el Libro de Agronomía sin duplicar la teoría edafológica).
- **Módulo 5 — Pruebas de validación, depuración de campo y ciclo de vida en producción:**
  - Bancos de prueba automatizados, telemetría de diagnóstico remoto (voltaje de bus, corriente en transmisión RF, contador de reinicios y estado de partición OTA) y listas de verificación predespliegue.

## Criterios de calidad para este libro
- Todo fragmento de firmware (ESP-IDF / C / C++) o cálculo electrónico (resistencias shunt, divisores, presupuestos de batería) debe explicitar sus suposiciones y advertir los modos de fallo físico o lógico.
- No des por válidos pines, direcciones I2C, registros ni curvas eléctricas de memoria: si una hoja técnica oficial no está cargada en `./libro-iot/fuentes/`, inserta `[VERIFICAR EN DATASHEET: ...]` en el parámetro exacto.
