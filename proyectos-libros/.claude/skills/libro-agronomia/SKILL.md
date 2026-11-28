---
name: libro-agronomia
description: Planifica, redacta y audita el libro técnico de Agronomía Cuantitativa, física de suelos, FAO-56 y calibración de sensores capacitivos en ./libro-agronomia/.
---

# LIBRO_ACTIVO: Agronomía Cuantitativa — Ingeniería del Agua, Física de Suelos y Calibración de Sensado en Campo y Contenedores

- **Directorio de trabajo:** `./libro-agronomia/`
- **Carpeta exclusiva de fuentes:** `./libro-agronomia/fuentes/`
- **Carpeta de salida de capítulos:** `./libro-agronomia/capitulos/`

## Audiencia y enfoque
Dirigido a ingenieros agrónomos, técnicos de riego, productores tecnificados y estudiantes avanzados. El enfoque debe combinar rigor fisiológico y físico-matemático con protocolos reproducibles de calibración y programación de riego en campo abierto, invernadero y vivero en contenedor.

## Estructura temática obligatoria (organízala en módulos y capítulos equilibrados en la Fase 1)
- **Módulo 1 — Demanda hídrica y balance de agua bajo FAO-56 (Edición revisada 2025):**
  - Evapotranspiración de referencia, coeficientes de cultivo, límite superior $K_{c,\max}$, integración de variables meteorológicas diarias y cálculo de láminas y tiempos de riego conforme a la segunda edición revisada de FAO-56 (DOI `10.4060/cd6621en`).
- **Módulo 2 — Física del medio poroso, densidad aparente y retención hídrica:**
  - Relaciones masa-volumen en suelos minerales y sustratos orgánicos/inertes, conversión de humedad gravimétrica a volumétrica mediante $$\theta = U \times D_s$$, curvas de retención hídrica mediante el modelo de van Genuchten y efecto de la densidad aparente sobre el agua disponible.
- **Módulo 3 — Principios de medición de humedad y calibración de sensores:**
  - Comparación crítica entre el método gravimétrico estándar (secado en estufa a 105 °C durante 24 horas), sensores resistivos (sus fallos por electrólisis de electrodos bajo corriente continua y sensibilidad a sales disueltas por fertilización), sensores capacitivos de excitación AC y reflectometría en el dominio del tiempo (TDR).
  - Física de la permitividad dieléctrica (agua líquida cerca de 80 frente a aire ~1 y suelo mineral seco en rango 3–7), principio capacitivo y limitaciones de las curvas genéricas de fábrica frente a calibraciones específicas por textura (suelos arenosos, franco-limosos, arcillosos, Ultisoles) y por sustrato.
  - Protocolo multipunto de calibración (6 a 8 puntos desde estado seco hasta saturación frente al método rápido de dos puntos), ajuste mediante regresión lineal, polinómica, potencial o exponencial, métricas de error (MAE, RMSE, $R^2$), dispersión unidad a unidad entre sondas de bajo costo, efecto de la temperatura y criterios de recalibración periódica.
- **Módulo 4 — Hidráulica aplicada a contenedores, viveros y uniformidad de riego:**
  - Balance gravimétrico directo en contenedores (saturación completa de poros, drenaje aproximado de 1 hora para equilibrio, pesaje inicial y repesaje a las 24 horas para cuantificar pérdida por evaporación y transpiración), interceptación por dosel, variación física del sustrato con el tiempo y medición de uniformidad de aplicación en sistemas de microrriego.
- **Módulo 5 — Reglas de decisión agronómica y transición a telemetría:**
  - Definición de umbrales de riego sin subestimación en humedades altas, identificación de zonas donde la sensibilidad del sensor decae y requisitos metrológicos mínimos antes de automatizar válvulas mediante nodos electrónicos.

## Criterios de calidad para este libro
- Cada fórmula de calibración o balance hídrico debe incluir un ejemplo numérico realista con unidades explícitas (g/g, m³/m³, kg/m³, cm³/cm³, mm/día).
- Indica explícitamente cuándo una técnica destructiva (gravimetría) solo sirve para calibración y cuándo las mediciones indirectas requieren ajuste por salinidad, temperatura, densidad aparente o textura local.
- Si una ecuación empírica, estudio de campo o coeficiente específico no está presente en `./libro-agronomia/fuentes/`, márcalo con `[VERIFICAR EN FUENTE: ...]` sin inventar valores.
