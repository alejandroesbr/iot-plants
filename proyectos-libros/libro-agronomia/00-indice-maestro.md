---
title: "Agronomía Cuantitativa — Ingeniería del Agua, Física de Suelos y Calibración de Sensado en Campo y Contenedores"
subtitle: "Fase 1 — Arquitectura e Índice Maestro"
lang: es
estado: "Borrador pendiente de APROBAR ÍNDICE"
---

# Fase 1 — Arquitectura e Índice Maestro

Este documento fija la arquitectura del libro antes de redactar capítulos. Se basa en una revisión de las fuentes que hay en `./libro-agronomia/fuentes/`, hecha con `pdftotext`. No contiene todavía ecuaciones empíricas ni coeficientes. Cuando un capítulo necesita un dato que no está en esas fuentes, se marca como faltante en la sección (c).

## Inventario de fuentes disponibles

| Código | Archivo | Documento | Páginas | Qué aporta |
|---|---|---|---|---|
| F1 | `FAO56_2025_Rev1.pdf` | Santos Pereira, L., Allen, R. G., Paredes, P., López-Urrea, R., Raes, D., Smith, M., Kilic, A. y Salman, M. (2025). *Crop evapotranspiration — Guidelines for computing crop water requirements*. Segunda edición, revisada 2025. FAO Irrigation and Drainage Paper No. 56 Rev. 1. https://doi.org/10.4060/cd6621en | 440 | Caps. 1–4: ET, Penman-Monteith, variables meteorológicas, datos faltantes y QA/QC. Caps. 5–7: ETc, $K_c$ simple y dual, límite superior $K_{c,\max}$. Cap. 8: estrés hídrico y salino, TAW, RAW, $K_s$. Caps. 9–10: ETc real y manejo (DU, EU). Anexo 1: nomenclatura. |
| F2 | `DYNA_Ultisol_Capacitive.pdf` | Jiménez, A. A. C., Almeida, C. D. G. C., Santos Júnior, J. A. y dos Santos, C. S. (2020). Calibration of two capacitive soil moisture sensors in Ultisol. *DYNA*, 87(213), 75–79. https://doi.org/10.15446/dyna.v87n213.75361 | 5 | Conversión $\theta = U \times D_s$ (Ec. 1). Calibración de los sensores 5TE y EC-5 en un Ultisol arenoso, en baldes de 5 L durante 51 días. Modelos exponenciales específicos y métricas RMSE, $R^2$, índice de Willmott $d$ y desempeño $c$. Curva de fábrica frente a calibración local y pérdida de sensibilidad desde unos 0,26 m³/m³. |
| F3 | `UF_IFAS_Nursery_Irrigation.pdf` | Yeager, T. H. y Steed, S. *Nursery Irrigation System Checklist* (ENH1208). UF/IFAS. https://doi.org/10.32473/edis-ep469-2013 | 5 | Lista de verificación de sistemas de riego en vivero: boquillas, presión, fricción, fugas, desgaste de orificios, reguladores y emisores compensados. Solo remite a la prueba de uniformidad; no describe el procedimiento. |
| F4 | `VTech_Container_Irrigation.pdf` | Criscione, K. *Measuring Nursery Plant Water Use in Containers* (SPES-750P). Virginia Cooperative Extension. | 3 | Protocolo gravimétrico en contenedor: saturar, drenar 1 hora, pesar y volver a pesar a las 24 horas. Agua disponible hasta el marchitamiento. Factores de evaporación y transpiración. Remite a la fracción de lixiviación (SPES-128P), que no está en las fuentes. |
| F5 | `FAO_PPP217_Greenhouse_GAP_2013.pdf` | Gallardo, M., Thompson, R. B. y Fernández, M. D. (2013). Water requirements and irrigation management in Mediterranean greenhouses. En *Good Agricultural Practices for greenhouse vegetable crops*, FAO Plant Production and Protection Paper 217, cap. 6. https://www.fao.org/4/i3284e/i3284e.pdf | 640 | Demanda evaporativa dentro de invernaderos de plástico mediterráneos, $ET_o$ interior (Penman-Monteith con resistencia aerodinámica de 295 s/m, Hargreaves, método de radiación de Almería), $K_c$ de cultivos de invernadero, programación del riego. Descargado con exa el 28-nov-2026. |
| F6 | `FAO_IrrigationManual_Module9_Localized_2002.pdf` | Savva, A. P. y Frenken, K. (2002). *Irrigation Manual. Module 9: Localized irrigation systems: planning, design, operation and maintenance*. FAO-SAFR, Harare. https://www.fao.org/4/ai598e/ai598e.pdf | 96 | Diseño agronómico del riego localizado: lámina neta y bruta, $E_a = K_s \times EU$ (aquí $C_s$), requerimiento de lixiviación $LR_t$, área mojada $P_w$, emisores por planta, duración del riego $T_a$, EU de diseño y clasificación de $C_v$ (ASAE). Descargado con exa y curl el 28-nov-2026. |
| F7 | `FAO_GLOSOLAN_SOP22_BulkDensity_2023.pdf` | FAO (2023). *Standard operating procedure for soil bulk density, cylinder method*. GLOSOLAN-SOP-22, v1. https://doi.org/10.4060/cc7568en | 21 | Método del cilindro (100–250 cm³), estufa 105 ± 5 °C, $D_s = m_s/V$, porosidad con $D_p$, rangos típicos, Tabla 1 de textura frente a raíces, control de calidad. Erratas: "× 100" en $D_s$ y "<1,58" en Tabla 1. Descargado con exa y curl el 28-nov-2026. |
| F8 | `USDA_NRCS_BulkDensity_Moisture_Aeration_2019.pdf` | USDA-NRCS (2019). *Soil Health — Bulk Density/Moisture/Aeration*. Guides for Educators. | 11 | $D_p$ = 2,65 g/cm³ por defecto, ejemplo completo $U 	o D_s 	o 	heta 	o \phi$, poros llenos de agua (umbral 60 %), Tabla 1 original de $D_s$ frente a raíces. Descargado con exa y curl el 28-nov-2026. |
| F9 | `NCSU_Porometer_Manual_2003.pdf` | Fonteno, W. C. y Harden, C. T. (2003). *Procedures for determining physical properties of horticultural substrates using the NCSU Porometer*. NCSU. | 27 | Sustratos: TP, capacidad de contenedor, espacio de aire, $D_s$, humedad en base húmeda frente a base seca, empaque a $U$ objetivo, valores orientativos por material. Descargado con exa y curl el 28-nov-2026. |
| F10 | `JCGM_100_2008_GUM.pdf` | JCGM 100:2008. *Evaluation of measurement data — Guide to the expression of uncertainty in measurement*. BIPM. https://doi.org/10.59161/JCGM100-2008E | 134 | Propagación de incertidumbre (5.1.2, Ec. 10; 5.1.6, Ec. 12), tipo A (4.2.3), tipo B rectangular (4.3.7), factor de cobertura y Tabla G.2 de $t_p(\nu)$. Descargado con curl el 28-nov-2026. |
| F11 | `vanGenuchten_1980_SSSAJ.pdf` | van Genuchten, M. Th. (1980). A closed-form equation for predicting the hydraulic conductivity of unsaturated soils. *Soil Sci. Soc. Am. J.*, 44, 892–898. https://doi.org/10.2136/sssaj1980.03615995004400050002x (reimpresión USDA-ARS, escaneada) | 8 | Modelo $\theta(h)$ con $m = 1 - 1/n$ (Ecs. 21–22), inversa (24), pendiente (23), punto de inflexión y método gráfico (29–31), Tabla 1 de cinco suelos. Errata: $\alpha$ de la arenisca Hygiene en p. 896. Descargado con exa y curl el 28-nov-2026. |
| F12 | `EPA_RETC_vanGenuchten_1991.pdf` | van Genuchten, M. Th., Leij, F. J. y Yates, S. R. (1991). *The RETC code for quantifying the hydraulic functions of unsaturated soils*. EPA/600/2-91/065 (escaneado) | 100 | Brooks-Corey y van Genuchten (Ecs. 4–7), significado de $\theta_r$ y $\theta_s$, función objetivo (58), $r^2$ (61), recomendaciones de ajuste, Tablas 3 (Rawls) y 4 (Carsel y Parrish) de parámetros por textura. Descargado con exa y curl el 28-nov-2026. |
| F13 | `USDA_NRCS_NEH652_IrrigationGuide.pdf` | USDA-NRCS (1997). *National Engineering Handbook, Part 652: Irrigation Guide* (210-vi-NEH) | 754 | Cap. 2: capacidad de campo a 0,1 bar (gruesos) y 1/3 bar (medios y finos), punto de marchitez a 15 bar (pp. 2–4, 2–5, 2–9). Descargado con exa y curl el 28-nov-2026. |
| F14 | `NgoCong_2021_SSSAJ_Compaction.pdf` | Ngo-Cong, D. *et al.* (2021). A modeling framework to quantify the effects of compaction on soil water retention and infiltration. *SSSAJ* 85:1931–1945. doi 10.1002/saj2.20328 (acceso abierto, repositorio Utrecht) | 16 | Ecs. 3, 6–8 y 11 (p. 1936): $\theta_{sc}$, $\theta_{rc}$, $\theta_{wc}$, $\alpha_c$; Tabla 4 (7 suelos, +10 y +20 % de $D_s$); reducción de agua disponible 3–49 % |
| F15 | `Altland_2018_HortScience_PineBark.pdf` | Altland, J. E. *et al.* (2018). Physical and hydraulic properties of commercial pine-bark substrate products used in production of containerized crops. *HortScience* 53(12):1883–1890 (copia USDA-ARS) | 8 | Tabla 1: AS, CC, TP y $D_s$ de corteza fresca, en envejecimiento y envejecida; Tabla 4: parámetros vG de 3 fuentes; rangos recomendados AS 10–30 %, CC 45–65 % |
| F16 | `IAEA_TCS30_FieldEstimation_SoilWater_2008.pdf` | IAEA (2008). *Field Estimation of Soil Water Content: A Practical Guide to Methods, Instrumentation and Sensor Technology*. Training Course Series 30 | 141 | Gravimetría a 105 °C hasta masa constante (p. 24), cilindros y control de calidad (pp. 23–37), magnitudes sustitutas y volúmenes de medida (Tablas 1.2 y 1.4), TDR y ecuación de Topp (pp. 59, 71), capacitivos (pp. 75–77), sensores resistivos de yeso y matriz granular (pp. 123–125). Página impresa = PDF − 9 |
| F17 | `Kulmany_2022_JHH_SEN0193_Calibration.pdf` | Kulmány, I. M. *et al.* (2022). Calibration of an Arduino-based low-cost capacitive soil moisture sensor for smart agriculture. *J. Hydrol. Hydromech.* 70(3):330–340 (CC BY-NC-ND) | 11 | SEN0193 v1.2; dispersión entre sensores (58–76 % de la varianza); modelos con R² ≥ 0,89; costo del sistema 16,23 € |
| F18 | `Adla_2020_Sensors_LowCost_Capacitive_Resistive.pdf` | Adla, S. *et al.* (2020). Laboratory calibration and performance evaluation of low-cost capacitive and very low-cost resistive soil moisture sensors. *Sensors* 20(2):363 (CC BY; copia TU Delft) | 28 | Precios (Tabla 1), dependencia iónica de sensores resistivos (p. 4), RMSE capacitivo 2,62 % frente a resistivo 5,38 % (p. 14), temperatura (p. 16) y salinidad (p. 18) |
| F19 | `Chowdhury_2022_arXiv_Resistive_vs_Capacitive.pdf` | Chowdhury, S., Sen, S. y Janardhanan, S. (2022). arXiv:2210.03019 (CC BY-NC-ND; preprint) | 7 | Corrosión de sondas resistivas tras 5–6 mediciones; recubrimiento polimérico del capacitivo |
| F20 | `Nandi_Shrestha_2024_Sensors_PMC11435841.html` | Nandi, R. y Shrestha, D. (2024). Assessment of low-cost and higher-end soil moisture sensors. *Sensors* 24(18):5886 (CC BY; texto completo PMC) | HTML | Ecs. 1–3 (divisor resistivo, filtro RC del SEN0193 a 870 kHz, Topp); Tabla 1 de RMSE; costos aproximados |
| F21 | `DFRobot_SEN0193_*.html` (4 archivos) | DFRobot. Wiki (rev. 17-dic-2025) y página de producto del SKU:SEN0193 | HTML | Especificaciones; procedimiento de aire y agua (índice relativo, no humedad); inconsistencias de bandas y de tensión de salida |
| F22 | `METER_AN13392_Calibration_EC5_TE_5TE_2011.pdf` | Decagon Devices (2011). *Calibration Equations for the ECH2O EC-5, ECH2O-TE and 5TE Sensors*. Application Note 13392-03 | 3 | Ecuaciones por medio (mineral, maceta, lana de roca, perlita) en lectura cruda; 5TE en unidades Serial = 50 εa (Ecs. 13–17) |
| F23 | `METER_5TE_Manual_20435.pdf` | METER Group. *5TE Manual* (20435; PDF de 2019) | 27 | Especificaciones (p. 8); Hilhorst y εp(T) (p. 13); Topp ±3 % (p. 15); medios sin suelo (p. 16). Página impresa = PDF − 4 |
| F24 | `Decagon_5TE_Manual_v6_2010.pdf` | Decagon Devices. *5TE Operator's Manual* v6 (©2007–2010). Copia alojada por un distribuidor (labcell.com), no por el fabricante | 38 | Solo como contraste con F23: signo de la lana de roca, especificaciones de la versión anterior. Página impresa = PDF − 4 |
| F25 | `METER_AN13492_LowCost_SMS_Calibration.pdf` | Campbell, C. S., Campbell, G. S., Cobos, D. R. y Bissey, L. L. *Calibration and Evaluation of an Improved Low-Cost Soil Moisture Sensor*. Decagon Application Note 13492 (PDF de 2009) | 13 | Modelo de mezcla y sensibilidades (Tabla 1, pp. 2–3); frecuencia, CE y agua ligada (pp. 3–5); pendientes del EC-5 por suelo y CE (Tabla 3, p. 8) |
| F26 | `Dean_1994_IH_Report125_Capacitance_Probe.pdf` | Dean, T. J. (1994). *The IH capacitance probe for measurement of soil water content*. Institute of Hydrology Report 125, Wallingford (repositorio NORA) | 43 | Permitividad de agua, aire y sólidos; C = gκ; frecuencia del oscilador LC; ventana de 30 MHz a 1–2 GHz (pp. impresas 3–4 = PDF 8–9) |
| F27 | `METER_SOLYX14_Manual_20829.pdf` | METER Group. *SOLYX 14 Manual* (20829) | 36 | Modelo de mezcla generalizado (Ecs. 12–14) y ecuaciones mineral y de maceta (Ecs. 15–16), pp. 22–23 |
| F28 | `METER_SoilMoisture301_Presentation_2015.pdf` | Cobos, D. R. / Campbell, C. S. *Water Content Measurement Methods and Field Applications* (presentación METER/Decagon, PDF de 2015; material retirado) | 53 diapositivas | Permitividad de minerales 3–16 (diap. 6) y "typically 3-7" (diap. 25); agua 71–85 de 45 a 5 °C (diap. 26); cuándo fallan las calibraciones genéricas (diap. 30) |
| F29 | `Zhu_2019_AEA_TDR_FDR_texto_exa.txt` | Zhu, Y., Irmak, S., Jhala, A. J., Vuran, M. C. y Diotto, A. (2019). Time-domain and frequency-domain reflectometry type soil moisture sensor performance and soil temperature effects in fine- and coarse-textured soils. *Appl. Eng. Agric.* 35(2):117–134. doi:10.13031/aea.12908 | texto | Texto completo obtenido con exa del repositorio abierto de UNL (curl recibió un desafío de Cloudflare). Se cita por sección y tabla. Tablas 1, 2 y 5 (RMSE con calibración de fábrica) |
| F30 | `METER_AN13393_Calibrating_ECH2O_2010.pdf` | Cobos, D. R. y Chambers, C. *Calibrating ECH2O Soil Moisture Sensors*. Decagon Application Note 13393-04 (revisada el 17-nov-2010; retirada) | 7 | Exactitud genérica ±3–4 % (mineral) y ±5 % (sustratos) frente a ±1–2 % calibrada (p. 1); radio de suelo continuo ≥5 cm (p. 3); 4–6 puntos y secado a 60–70 °C en suelos orgánicos (p. 4); tolerancia de densidad de ~20 % (p. 5) |
| F31 | `METER_MethodA_SoilSpecificCalibration.pdf` | METER Group. *Method A: Soil-specific calibrations for METER soil moisture sensors* (artículo web, sin fecha) | 11 | Método por pesaje del recipiente completo (recomendado): báscula de 10 kg con 0,1 g (p. 2); 1 mL de agua por 10 mL de suelo, 4 a 6 puntos, hasta 1 h por punto (pp. 6–7); tolerancia de ~20 % en densidad (p. 10) |
| F32 | `METER_MethodB_SoilSpecificCalibration.pdf` | METER Group. *Method B: Soil-specific calibrations for METER soil moisture sensors* (artículo web, sin fecha) | 10 | Método por submuestreo con cilindro volumétrico (10 a 14 recipientes de secado) |
| F33 | `NIDIS_SoilMoistureDataQuality_Ch6_2024.pdf` | Cosh, M., Rivera, L., Ayres, E., Sehgal, V., Becker, E., Caldwell, T. y Gaur, N. (2024). Chapter 6 en *Soil Moisture Data Quality Guidance*. NOAA/NIDIS, diciembre de 2024 | 15 (pp. 30–44) | Tabla 5: exactitud de fábrica frente a específica (p. 31); al menos 4–6 puntos, empaque a ±0,2 g/cm³ de la densidad de campo, documentación (pp. 36–37). Página impresa = PDF + 29 |
| F34 | `Genovez_2025_BABT_SEN0193_Calibration.pdf` | Genovez, J. G. F. *et al.* (2025). Enhancing the accuracy of the low-cost capacitive soil moisture sensor SEN0193 for IoT applications. *Braz. Arch. Biol. Technol.* 68:e25240380 (CC BY) | 13 | Dos puntos (fábrica y específica del suelo) frente a lineal, polinómica y exponencial con 3–5 puntos; MBE y R² (Tablas 3–4, pp. 7–9) |
| F35 | `Rosenbaum_2009_DBG_SensorToSensor_ECH2O.pdf` | Rosenbaum, U., Huisman, J. A., Weuthen, A., Vereecken, H. y Bogena, H. R. (2009). *Sensor-to-sensor variability of ECH2O EC-5, TE and 5TE sensors used for wireless sensor networks*. Contribución a la Jahrestagung DBG Kommission I, Bonn (publicación en línea sin revisión por pares). Zenodo, https://doi.org/10.5281/zenodo.20294190 (CC BY 4.0). Versión arbitrada: *Vadose Zone J.* 9:181–186 (2010), no obtenida | 3 | 105 EC-5, 55 TE y 105 5TE en líquidos patrón de permitividad 2,2–34,82; ANOVA sensor frente a ruido (p. 2); RMSE de $K_a$ 0,7 específica frente a 3,5 universal (TE) y mejora de 0,01–0,015 cm³/cm³ (p. 3) |
| F36 | `DominguezNino_2019_Sensors_10HS_FactoryCalibration.pdf` | Domínguez-Niño, J. M., Bogena, H. R., Huisman, J. A., Schilling, B. y Casadesús, J. (2019). On the accuracy of factory-calibrated low-cost soil water content sensors. *Sensors*, 19(14), 3101. https://doi.org/10.3390/s19143101 (CC BY) | 18 | 16 sondas 10HS en cinco medios de referencia a 25 °C (pp. 3–4); modelo SRP $K_a = \gamma + 1/(\alpha+\beta/\nu)$, Ec. 2 (p. 4); DE 13,8 mV y CV 1,41 % entre sondas (pp. 6–7); Tabla 6, RMSE específica frente a universal (p. 9); fábrica 5,33 frente a dos pasos 1,03 % vol. (p. 1) |
| F37 | `Pereira_2022_REVENG_SEN0193_Cerrado.pdf` | Pereira, R. M., Sandri, D. y da Silva Júnior, J. J. (2022). Evaluation of low-cost capacitive moisture sensors in three types of soils in the Cerrado, Brazil. *Rev. Eng. Agric.* 30:262–272. https://doi.org/10.13083/reveng.v30i1.14017 (CC BY) | 11 (pp. 262–272) | SEN0193 a 3,3 y 5,0 V: ANOVA y CV de $V_{out}$ en aire (26 °C) y agua (24 °C), Tabla 4 (p. 267); RMSE 0,08–0,15 cm³/cm³ (p. 262); variabilidad por densidad y construcción (p. 268) |
| F38 | `Abdelmoneim_2025_Sensors_SEN0193_Calibration.pdf` | Abdelmoneim, A. A., Al Kalaany, C. M., Khadra, R., Derardja, B. y Dragonetti, G. (2025). Calibration of low-cost capacitive soil moisture sensors for irrigation management applications. *Sensors*, 25(2), 343. https://doi.org/10.3390/s25020343 (CC BY) | 16 | 12 SEN0193 con ADC de 12 bits del ESP32; 5 humedades gravimétricas × 3 réplicas; lecturas brutas completas en la Tabla 1 (pp. 9–11); calibración lineal $a$ = −0,025, $b$ = 66,967 (p. 11); CV entre sondas, Tabla 2 (p. 13); método (p. 7) |
| F39 | `METER_CorrectingTemperatureSensitivity_ECH2O.pdf` | METER Group. *Correcting temperature sensitivity of ECH2O soil moisture sensors*. Artículo técnico (PDF de 2021–2022) | 13 | Signos opuestos de $\varepsilon'$ y $\varepsilon''$ con la temperatura; no hay corrección genérica (p. 1); profundidad > 15 cm y regresión múltiple $VWC_c = C_1 VWC_m + C_2 T + C_3$ (p. 2); ejemplo de coeficientes (p. 11); lectura diaria y promedio de 24 h (pp. 11–12); Saito *et al.* 2013 (p. 13) |
| F40 | `METER_AN13390_ECH2O_FAQ_2010.pdf` | Decagon Devices. *Frequently Asked Questions about the ECH2O Soil Moisture Probes and Accessories*. Application Note 13390-01 (PDF de 2010) | 7 | Dependencia térmica de 0,003 m³/m³ por °C como máximo y típica de ~0,001 (p. 2) |
| F41 | `Kizito_2008_JHydrol_resumen_CZO.html` | Kizito, F. *et al.* (2008). Frequency, electrical conductivity and temperature analysis of a low-cost capacitance soil moisture sensor. *J. Hydrol.* 352:367–378. https://doi.org/10.1016/j.jhydrol.2008.01.021. **Solo el resumen**, publicado en el archivo del Critical Zone Observatory; texto completo de pago, no obtenido | HTML | 70 MHz; error de ~2 % en $\theta$ hasta ~12 dS/m de CE de la solución; 10 °C cambian $\theta$ en ~0,02 cm³/cm³ y $EC_b$ en ~0,02 dS/m |
| F42 | `VCE_SPES128P_LeachingFraction_2019.pdf` | Owen, J. S., LeBude, A. V., Fulcher, A., Stanley, J. y Oki, L. R. (2019). *Leaching Fraction: A Tool to Schedule Irrigation for Container-Grown Nursery Crops* (SPES-128P). Virginia Cooperative Extension. Citada por F4 | 9 | Definición de fracción de lixiviación (p. 1); Tabla 1 de LF según la CE del agua (p. 3); métodos por volumen (p. 4–5) y por peso (pp. 5–6); factor de captura y LF > 1 (p. 4); LF objetivo 0,15–0,30 y ajuste $T_A = t(LF_T - LF_M)$ (pp. 6–7); limitaciones (p. 7) |
| F43 | `UF_IFAS_ENH1197_IrrigationRequirement_2012.pdf` | Million, J. y Yeager, T. (2012). *Measuring the Irrigation Requirement of Container-Grown Nursery Plants* (ENH1197/EP458). UF/IFAS EDIS, https://doi.org/10.32473/edis-ep458-2012. Copia de archivo | 4 | ET del contenedor por pesada al alba y al final del día (p. 2); conversión a lámina por área superior (p. 2); factor de captura con ejemplo (pp. 2–3); DU del cuarto inferior (pp. 3–4); requerimiento $= (ET/CF)(100/DU)$ y tiempo de riego (p. 4) |
| F44 | `Million_Yeager_2015_HortSci_CaptureFactor_texto_exa.txt` | Million, J. B. y Yeager, T. H. (2015). Capture of sprinkler irrigation water by container-grown ornamental plants. *HortScience* 50(3):442–446. https://doi.org/10.21273/HORTSCI.50.3.442 (acceso libre). Texto HTML leído con exa (el sitio bloquea curl); las ecuaciones se publican como imagen | TXT | $CF = V_p/V_o$; CF de 1,2 a 4,2 en 11 especies; CF > 1 cuando el índice de tamaño ≈ diámetro del contenedor; razón de áreas AR y CF máximo con captura del 80 % del agua entre contenedores; aspersores wobbler +7 % |
| F45 | `McCauley_2021_HortTech_MiniLysimeter_texto_exa.txt` | McCauley, D., Levin, A. y Nackley, L. (2021). Reviewing mini-lysimeter controlled irrigation in container crop systems. *HortTechnology* 31(6):634–641. https://doi.org/10.21273/HORTTECH04826-21 (acceso abierto). Texto HTML leído con exa | TXT | Lisímetros de plataforma y suspensión; balance válido salvo durante riego y drenaje; calibración de celdas de carga en seis puntos de carga y descarga; deriva térmica de hasta 5 g/°C; redefinir el peso de consigna por crecimiento de biomasa; reposición del consumo diario |
| F46 | `Kremer_2021_IJANR_Opuntia_GrowthCorrection.pdf` | Kremer, C., Faúndez, C., Beyá-Marshall, V., Franck, N. y Muñoz-Aravena, V. (2021). Transpiration-use efficiency of young cactus pear plants (*Opuntia ficus-indica* L.). *Int. J. Agric. Nat. Resour.* 48(2):115–124. https://doi.org/10.7764/ijanr.v48i2.2255 (CC BY 4.0) | 10 (pp. 115–124) | Lisímetro de pesada en macetas de 55 L; Ec. 1 $A_{ti} = M_{ai} - M_{bi} - E_i + G_f$ con factor de crecimiento por masa fresca y macetas sin planta para la evaporación (p. 117); ajuste exponencial de la masa fresca, $R^2$ 0,99 (p. 118) |
| F47 | `Warsaw_2009_HortSci_DailyWaterUse_texto_exa.txt` | Warsaw, A. L., Fernandez, R. T., Cregg, B. M. y Andresen, J. A. (2009). Water conservation, growth, and water use efficiency of container-grown woody ornamentals irrigated based on daily water use. *HortScience* 44(5):1308–1318. https://doi.org/10.21273/HORTSCI.44.5.1308 (acceso libre). Texto HTML leído con exa | TXT | Consumo diario entre 1 h y ~24 h tras el riego; contenedor de 10,2 L con corteza:turba 85:15 (AS 38 %, CC 43 %, TP 82 %); control de 19 mm = 1,07 L por contenedor; totales estacionales en mm y L; $K_C$ de 1,6 a 6,8 respecto de ETP |
| F48 | `Merriam_Keller_1978_FarmIrrigationSystemEvaluation.pdf` | Merriam, J. L. y Keller, J. (1978). *Farm Irrigation System Evaluation: A Guide for Management*. 3.ª ed. Utah State University (USAID, contrato AID/csd-2459). Registro: https://digitalcommons.usu.edu/cee_facpub/3779. Copia escaneada con OCR de agedweb.org | 275 (pp. impresas 1–271) | Definiciones de DU, PELQ y AELQ (pp. 10–12); UC de Christiansen y tabla UC–DU (pp. 39–40); cap. VIII de riego por goteo: equipo, procedimiento de 16 plantas × 2 emisores, formulario VIII-1 con ejemplo de cítricos, EU del cuarto inferior, DCF, ERF, PELQ = 0,9 EU, $D_{aw}$ y $D_a$ (pp. 129–143) |
| F49 | `UF_IFAS_AE094_MicroirrigationUniformity_1997.pdf` | Smajstrla, A. G., Boman, B. J., Haman, D. Z., Pitts, D. J. y Zazueta, F. S. (1997). *Field Evaluation of Microirrigation Water Application Uniformity* (BUL265/AE094). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae094-1997 | 8 | Uniformidad estadística $U_s = 100(1 - V_q)$; uniformidad hidráulica $U_{sh} = 100(1 - x V_h)$; mínimo de 18 puntos; método de sextos con nomograma (Bralts y Kesner, 1983); variación de fabricación $V_m$ (Tabla 2); ejemplo de 18 presiones y tiempos (Tabla 3); límites de confianza al 90 % (Tabla 4) |
| F50 | `UF_IFAS_AE193_NurseryMicroirrigationUniformity_2001.pdf` | Haman, D. Z. y Yeager, T. H. (2001). *Field Evaluation of Container Nursery Irrigation Systems: Measuring Uniformity of Water Application of Microirrigation Systems* (FS981/AE193). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae193-2001 | 3 | Prueba de llenado de botella en 18 emisores de vivero en contenedor; ejemplo con tiempos (Tabla 1); causas de baja uniformidad |
| F51 | `UF_IFAS_AE437_SMS_Controllers_2025.pdf` | Cardenas-Lailhacar, B., Dukes, M. D. y Shedd, M. L. *Smart Irrigation Controllers: How Do Soil Moisture Sensor (SMS) Systems Work?* (AE437). UF/IFAS EDIS, revisión de marzo de 2025. https://doi.org/10.32473/edis-ae437-2009 | 4 | Sistemas de derivación (*bypass*) y bajo demanda; instalación de la sonda en la zona más seca; consigna por autocalibración: saturar, esperar 24 h a capacidad de campo y fijar la consigna entre el 50 y el 75 % de esa lectura |
| F52 | `UF_IFAS_AE442_SmartControllers.pdf` | Dukes, M. D. y Cardenas, B. *Smart Irrigation Controllers: What Makes an Irrigation Controller Smart?* (AE442). UF/IFAS EDIS. https://doi.org/10.32473/edis-ae442-2009 | 4 | Controlador bajo demanda con umbral bajo (inicio) y alto (fin); derivación como interruptor del común; ahorros publicados de controladores por sensor y por ET |
| F53 | `UF_IFAS_AE354_AutomaticIrrigation_SoilMoisture_2024.pdf` | Muñoz-Carpena, R., Dukes, M. D. y Cardenas, B. *Automatic Irrigation Based on Soil Moisture for Vegetable Crops* (AE354). UF/IFAS EDIS, revisión de agosto de 2024 (CC BY-NC-ND 4.0). https://doi.org/10.32473/edis-ae354-2005 | 4 | Consignas en tensión o en humedad volumétrica; tensiómetros conmutados a 10 y 15 kPa en arena fina (40–50 % de ahorro en tomate); fallos por respuesta lenta de bloques granulares; variabilidad espacial y mantenimiento |
| F54 | `Bayer_2013_HortSci_SensorThresholds_texto_exa.txt` | Bayer, A., Mahbub, I., Chappell, M., Ruter, J. y van Iersel, M. W. (2013). Water use and growth of *Hibiscus acetosella* 'Panama Red' grown with a soil moisture sensor-controlled irrigation system. *HortScience* 48(8):980–987. https://doi.org/10.21273/HORTSCI.48.8.980 (acceso libre). Texto HTML leído con exa | TXT | Umbrales de θ de 0,10 a 0,45 m³/m³ en contenedores de 3,8 L; calibraciones EC-5 y 10HS por sustrato; 45 o 60 mL por pulso; crecimiento y volumen de riego frente al umbral; EUA decreciente por encima de 0,35; contraste con ThetaProbe (pendientes 0,62–0,78) |
| F55 | `Belayneh_2013_HortTech_SensorControlledNursery_texto_exa.txt` | Belayneh, B. E., Lea-Cox, J. D. y Lichtenberg, E. (2013). Costs and benefits of implementing sensor-controlled irrigation in a commercial pot-in-pot container nursery. *HortTechnology* 23(6):760–769. https://doi.org/10.21273/HORTTECH.23.6.760 (acceso completo). Texto HTML leído con exa | TXT | Consigna de 0,46 m³/m³ (punto medio del agua disponible del sustrato) con cuatro 10HS; micropulsos de 2 min y 3 min de pausa; 0,92 frente a 0,34 gal/árbol·día (cornejo) y 1,72 frente a 1,13 (arce); costes y beneficios |
| F56 | `NIDIS_SoilMoistureDataQuality_Ch7_QAQC_2024.pdf` | Cosh, M., Ayres, E., Caldwell, T., Sehgal, V., Libohova, Z. y Gaur, N. (2024). Chapter 7: Quality control and quality assurance of soil moisture data. En Gaur, N., Levi, M. R. y Knox, P. (eds.), *Soil Moisture Data Quality Guidance*. NOAA/NIDIS, diciembre de 2024. https://www.drought.gov/documents/soil-moisture-data-quality-guidance | 10 (pp. 45–54) | Errores de tipo I y II (p. 45); pruebas automáticas de rango, valor constante, pico, corte y temperatura (pp. 46–47); deriva por mínimos tras secados de más de 60 días y cuatro causas de error (p. 48); bandera diaria de NEON (<10 % de fallos, >80 % evaluado) y frecuencia de banderas (p. 49); error aleatorio de 0,02–0,05 m³/m³ (p. 50) |
| F57 | `IA_SWAT_SoilMoistureSensorControllers_Protocol_v3_2011.pdf` | Irrigation Association (2011). *Smart Water Application Technologies (SWAT): Soil Moisture Sensor-Based Controllers. Laboratory and Operational Tests*, versión 3.0, agosto de 2011 | 26 | No da aprobado o suspenso (Introducción); fase 1: 10 puntos por curva y 2 fuera de cada límite, 15/25/35 °C y −5 °C, CE <0,5/2,5/5,0 dS/m, seis ciclos de humectación y secado (cl. 6–8, Tablas 1–3); fase 2: balance diario, déficit y excedente, RT y Rt_max, 30 días con ≥0,40 in de lluvia y ≥2,50 in de ETo (cl. 9–11, Tablas 4–8, Apéndice 13.2) |
| F58 | `SJRWMD_UF_SMS_FieldGuide_2008.pdf` | Philpot, B. T., Dukes, M. D. y Ruppert, K. C. (2008). *Field Guide to Soil Moisture Sensor Use in Florida*. St. Johns River Water Management District y Program for Resource Efficient Communities, University of Florida | 44 (página impresa = PDF − 4) | Consigna del 75 % de la capacidad de campo a 24 h de saturar (p. 25); corte de cables como principal amenaza (p. 19); mantenimiento: revisión de consumo, arranque manual con el sensor en espera, observación (pp. 29–30); recalibración anual y Tabla 4 de pruebas de funcionamiento (p. 31) |

---

## (a) Perfil del lector y requisitos previos

### Perfil del lector

- **Lectores principales:** ingenieros agrónomos, ingenieros agrícolas y técnicos de riego que diseñan o ajustan programas de riego en campo abierto, invernadero y vivero en contenedor.
- **Lectores secundarios:** productores tecnificados que quieren pasar del riego por calendario al riego por medición, y estudiantes de últimos semestres o de posgrado en ciencias del suelo, riego o agricultura de precisión.
- **Al terminar el libro, el lector sabrá:**
  1. Calcular la demanda hídrica diaria de un cultivo con FAO-56 Rev. 1 y convertirla en láminas y tiempos de riego.
  2. Caracterizar físicamente un suelo o sustrato: densidad aparente, porosidad y agua disponible.
  3. Calibrar un sensor capacitivo contra el método gravimétrico con un protocolo multipunto y medir su error.
  4. Medir el consumo real y la uniformidad de riego en contenedores.
  5. Definir umbrales de riego y los requisitos metrológicos mínimos antes de automatizar válvulas.

### Requisitos previos

| Área | Nivel esperado | Se usa en |
|---|---|---|
| Matemáticas | Álgebra, logaritmos y exponenciales, derivadas básicas e interpretación de gráficas semilogarítmicas | Caps. 2, 6, 10 |
| Estadística | Media, varianza, regresión lineal por mínimos cuadrados e interpretación de $R^2$ | Caps. 10, 11 |
| Física | Unidades SI, conservación de masa y energía, nociones de presión y de campo eléctrico | Caps. 1, 5, 9, 13 |
| Ciencia del suelo | Textura, estructura y horizonte; nivel de curso introductorio de edafología | Caps. 5–7 |
| Fisiología vegetal | Estomas, transpiración y estrés hídrico | Caps. 1, 3, 4 |
| Herramientas | Hoja de cálculo, o Python con `numpy`, `pandas` y `scipy`, para ajustes y balances | Todos los casos de estudio |
| Laboratorio | Manejo de balanza (resolución de 0,1 g o mejor), estufa y cilindros muestreadores | Caps. 5, 8, 10, 12 |

---

## (b) Módulos y capítulos

El libro tiene 5 módulos y 15 capítulos. Cada capítulo seguirá la estructura obligatoria de 7 secciones de la Fase 2. La columna **Prerrequisitos** indica los capítulos que deben leerse antes.

### Módulo 1 — Demanda hídrica y balance de agua según FAO-56 (edición revisada 2025)

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 1 | Evapotranspiración: procesos, unidades y métodos de medición | Distinguir evaporación, transpiración, ETo, ETc y ETc real. Convertir entre mm/día, m³/ha·día y MJ/m²·día (equivalente de energía) sin errores dimensionales. Clasificar los métodos de medición (balance de energía, balance de agua del suelo, lisímetros, flujo de savia, teledetección) según su escala y costo. | — |
| 2 | ETo con la ecuación FAO Penman-Monteith a partir de datos diarios | Calcular ETo diaria con la Ec. FAO-PM y desglosar cada término ($\Delta$, $\gamma$, $R_n$, $G$, $e_s - e_a$, $u_2$). Aplicar los procedimientos para datos faltantes (radiación desde temperatura, viento por defecto, PM con solo temperatura). Aplicar los controles de calidad (QA/QC) de radiación y humedad. Obtener un error menor que 0,1 mm/día frente a un ejemplo resuelto de F1. | 1 |
| 3 | ETc con coeficiente de cultivo simple, dual y el límite superior $K_{c,\max}$ | Construir la curva de $K_c$ por etapas, ajustar $K_{c,mid}$ y $K_{c,end}$ por clima, y separar $K_{cb}$ de $K_e$. Acotar $K_c$ con $K_{c,\max}$. Calcular ETc diaria de un cultivo hortícola durante su ciclo. | 2 |
| 4 | Balance hídrico de la zona radicular: TAW, RAW, $K_s$, láminas y tiempos de riego | Calcular TAW y RAW a partir de $\theta_{FC}$, $\theta_{WP}$, $Z_r$ y $p$. Llevar el agotamiento diario $D_r$. Calcular $K_s$ por estrés hídrico y salino. Programar fecha, lámina neta y bruta, y tiempo de riego por goteo. | 3; 5 (para $\theta$) |

### Módulo 2 — Física del medio poroso, densidad aparente y retención hídrica

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 5 | Relaciones masa-volumen en suelos minerales y sustratos | Determinar densidad aparente con cilindro de volumen conocido. Calcular porosidad total. Convertir humedad gravimétrica a volumétrica con $\theta = U \times D_s$ y propagar la incertidumbre de $D_s$ a $\theta$. Expresar $\theta$ como lámina equivalente (mm de agua por m de suelo). | 1 |
| 6 | Curvas de retención hídrica y el modelo de van Genuchten | Interpretar la curva $\theta(h)$. Ajustar los parámetros de van Genuchten ($\theta_r$, $\theta_s$, $\alpha$, $n$) a pares medidos por regresión no lineal. Obtener $\theta_{FC}$ y $\theta_{WP}$ de la curva ajustada y comparar con los valores tabulados de F1. | 5 |
| 7 | Densidad aparente, agua disponible y sustratos en contenedor | Cuantificar cómo un cambio de $D_s$ (compactación o asentamiento) modifica el agua disponible. Comparar suelo mineral con sustratos orgánicos e inertes (macroporos, evaporación superficial). Describir el cambio físico del sustrato en el tiempo y su efecto en la programación del riego. | 5, 6 |

### Módulo 3 — Medición de humedad y calibración de sensores

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 8 | Métodos de medición de humedad: gravimetría de referencia, sensores resistivos, capacitivos y TDR | Ejecutar el método gravimétrico estándar (estufa a 105 °C durante 24 h) y explicar por qué es destructivo y sirve solo como referencia de calibración. Explicar las fallas de los sensores resistivos (electrólisis por corriente continua, sensibilidad a sales). Comparar capacitivo AC y TDR en exactitud, costo, volumen de influencia y respuesta a salinidad y temperatura. | 5 |
| 9 | Permitividad dieléctrica y principio capacitivo | Explicar por qué la permitividad relativa del agua (cerca de 80) domina sobre la del aire (cerca de 1) y la del suelo mineral seco (3 a 7). Relacionar permitividad aparente, capacitancia, frecuencia y lectura del sensor. Justificar con datos de F2 por qué la curva genérica de fábrica falla según textura, Ultisoles y sustratos. | 8 |
| 10 | Protocolo de calibración multipunto y ajuste de modelos | Diseñar una calibración de 6 a 8 puntos desde seco hasta saturación y compararla con el método rápido de dos puntos. Ajustar modelos lineal, polinómico, potencial y exponencial. Elegir el modelo con MAE, RMSE, $R^2$, $d$ de Willmott y $c$. Reproducir el procedimiento de F2 en un Ultisol arenoso. | 5, 8, 9 |
| 11 | Incertidumbre del sensor: dispersión entre unidades, temperatura, salinidad y recalibración | Cuantificar la dispersión unidad a unidad en un lote de sondas de bajo costo. Estimar el efecto de la temperatura y de la conductividad eléctrica sobre la lectura. Definir criterios de recalibración periódica y de rechazo de sondas. | 10 |

### Módulo 4 — Hidráulica en contenedores, viveros y uniformidad de riego

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 12 | Balance gravimétrico directo en contenedores | Aplicar el protocolo de F4 (saturar, drenar 1 h, pesar y repesar a las 24 h) para medir ET real en mL/contenedor·día y convertirla a mm/día por área de dosel o de contenedor. Medir el agua disponible hasta el marchitamiento. Estimar la interceptación por dosel y la fracción de lixiviación. | 4, 5, 7 |
| 13 | Uniformidad de aplicación en microrriego | Ejecutar una prueba de uniformidad y calcular DU y EU. Diagnosticar causas de desuniformidad con la lista de F3 (presión, cambios de cota, fricción, desgaste de orificios, boquillas distintas). Dimensionar la sobreaplicación necesaria para compensar la desuniformidad. | 4, 12 |

### Módulo 5 — Reglas de decisión agronómica y transición a telemetría

| Cap. | Título | Objetivos medibles (el lector podrá…) | Prerrequisitos |
|---|---|---|---|
| 14 | Umbrales de riego basados en humedad medida | Traducir RAW y $p$ a una consigna de $\theta$ para cada cultivo y medio. Identificar la zona donde baja la sensibilidad del sensor (por ejemplo, desde unos 0,26 m³/m³ para el 5TE en F2) y ajustar el umbral para no subestimar la humedad alta. Combinar la consigna de humedad con el balance FAO-56 como respaldo. | 4, 10, 11, 12 |
| 15 | Requisitos metrológicos mínimos antes de automatizar válvulas | Escribir una especificación metrológica (exactitud máxima admisible, resolución, deriva, frecuencia de muestreo, plan de recalibración). Definir modos de falla seguros (sensor desconectado, lectura fuera de rango, deriva). Verificar con una lista de aceptación antes de pasar el control a nodos electrónicos. | 11, 13, 14 |

### Grafo de dependencias

- **Ruta principal:** 1 → 2 → 3 → 4.
- **Física del medio:** 5 → 6 → 7.
- **Medición:** 5 → 8 → 9 → 10 → 11.
- **Contenedores:** 4 + 5 + 7 → 12 → 13.
- **Integración:** 4 + 10 + 11 + 12 → 14 → 15.
- **Atajo para viveristas:** 1 → 5 → 7 → 12 → 13. Requiere repasar los capítulos 3 y 4 antes del 14.

---

## (c) Fuentes primarias por capítulo

**Estado:** ✅ disponible en `./fuentes/` · ⚠️ disponible pero incompleta para el objetivo · ❌ falta.

En la columna "Fuentes que faltan" se describe el tipo de documento que hay que conseguir. No se inventan ni la referencia ni su contenido.

| Cap. | Fuentes disponibles | Estado | Fuentes que faltan |
|---|---|---|---|
| 1 | F1 cap. 1; F5 cap. 6 (límite de aplicación en invernadero) | ✅ | — |
| 2 | F1 caps. 2–4 y Anexos 2–3; F5 cap. 6, Tabla 3 ($ET_o$ en invernadero) | ✅ | — |
| 3 | F1 caps. 5–7, incluida la sección "Upper limit $K_{c,\max}$"; F5 cap. 6, Tabla 4 ($K_c$ en invernadero) | ✅ | Tablas de $K_c$ de cultivos locales que no estén en F1, si se usan en ejemplos. |
| 4 | F1 cap. 8 (TAW, RAW, $K_s$, salinidad) y cap. 10; F6 cap. 2 (lámina bruta, $E_a$, $LR_t$, $P_w$, $T_a$, EU) | ✅ | — (F6 descargada para la hidráulica de goteo) |
| 5 | F2 (Ec. 1, cilindros de 100 cm³, $D_s$ = 1,43), F7 (método del cilindro), F8 ($D_p$ = 2,65, ejemplo resuelto), F9 (sustratos), F10 (incertidumbre) | ✅ | — |
| 6 | F11 (modelo y método gráfico), F12 (ajuste y parámetros por textura), F13 (succiones de $\theta_{FC}$ y $\theta_{WP}$), F1 Tabla 7.5, F10 (incertidumbre) | ✅ | Rosetta (Schaap et al., 2001) no está en acceso abierto; no se usa. |
| 7 | F4, F2, F9, F13 (NEH 652 cap. 2 y 9), F14 (modelo de compactación), F15 (sustrato de corteza y envejecimiento) | ✅ | Saxton y Rawls (2006) no está en acceso abierto; no se encontró estudio de Diotto *et al.* sobre $D_s$ (solo Zhu *et al.* 2019, sensores, para caps. 9–11). |
| 8 | F2, F5, F16 (IAEA TCS-30), F17–F21 (SEN0193, sensores resistivos y capacitivos de bajo costo) | ✅ | Topp *et al.* (1980) no está en acceso abierto; su ecuación se toma de F16 (Ec. 4.3) y F20. ASTM D2216 e ISO 11461 son de pago; el secado a 105 °C se apoya en F16 (p. 24). |
| 9 | F2, F16 (IAEA), F17 (KUL), F20 (NAN), F22–F29 | ✅ | Agua cerca de 80 y aire 1 (F23, F26); minerales de 3 a 7 (F28) o de 3 a 5 (F26); modelo de mezcla (F25, F27); ecuaciones por sustrato (F22, F23); calibración de fábrica frente a específica por textura (F29), Ultisol (F2) y sustrato (F22, F25). Topp et al. (1980) sigue tomada de IAEA (no hay copia abierta). |
| 10 | F2, F17 (KUL), F18 (ADLA), F22, F25, F30–F34 | ✅ | Protocolo multipunto y empaque por densidad (F30, F31, F32, F33); dos puntos frente a multipunto (F33, F34); modelos y métricas (F2: RMSE, $d$, $c$; F18: MAE, RMSE; F34: MBE, $R^2$; F17: lineal, cúbico, exponencial). La validación cruzada se aplica como método estadístico estándar (criterio editorial). Sakaki *et al.* (2008, 2011), con el modelo α de dos puntos, son de pago y no se usan. |
| 11 | F17 (KUL), F18 (ADLA), F23 (MAN), F25 (AN2), F27 (SOL), F29 (ZHU), F33, F34, F35–F41 | ✅ | Dispersión entre unidades (F17, F34, F35, F36, F37, F38: datos brutos de 12 SEN0193); temperatura (F18, F39, F40, F41, F25, F27); conductividad eléctrica (F18, F23, F25, F27, F41); recalibración y validación posterior a la instalación (F33). No obtenidos: texto completo de Kizito 2008 y Rosenbaum 2010 (VZJ), artículo de VZJ 2015 sobre temperatura en 5TE, EC-5 y EC-TM (doi 10.2136/vzj2015.07.0098; desafío antibots) y CABI 2025 (HTML sin PDF). |
| 12 | F4, F5 (cap. 6 y cap. 12), F9 (NCSU), F15 (ALT18), F42–F47 | ✅ | Protocolo de 1 h y 24 h y agua disponible hasta el marchitamiento (F4, F47); ET por pesada y lámina por área (F43, F47); fracción de lixiviación (F42, F5); interceptación por dosel o factor de captura (F42, F43, F44); lisimetría de pesada, celdas de carga y corrección por crecimiento de biomasa (F45, F46); propiedades del sustrato (F9, F15, F47). No obtenidos: PDF de ASHS (bloqueo de CloudFront; se usa el texto HTML), UT PB1836 (enlace roto) y artículos de pago sobre lisímetros (Beeson 2011; Misra *et al.* 2011). |
| 13 | F3, F6 (diseño de EU y $C_v$), F13 (NEH 652, cap. 9: evaluación detallada de microrriego), F43 (DU por vasos), F48–F50 | ✅ | Procedimiento de evaluación con 16 plantas y EU del cuarto inferior (F48, F13); uniformidad estadística, hidráulica y por emisor con 18 puntos y límites de confianza (F49, F50); UC de Christiansen y relación UC–DU (F48); EU de diseño, $C_v$ de fabricación y variación admisible de presión (F6); lista de causas (F3). No obtenidas: normas ASABE EP458 y EP405 (de pago; se usan a través de F49 y F6) y Bralts y Kesner (1983). |
| 14 | F1 cap. 8 ($p$, RAW, $\theta_t$), F2 (pérdida de sensibilidad desde unos 0,26 m³/m³), F11–F12 (van Genuchten), F13 (MAD y tensiómetros), F51–F55 | ✅ | Traducción de RAW a $\theta_t$ y $\psi_t$ (F1, F11, F12); MAD por cultivo y rango útil de tensiómetros (F13); lógica de derivación y bajo demanda y autocalibración de consignas (F51, F52, F53); umbrales de θ frente a respuesta de cultivos en contenedor y micropulsos (F54, F55). No obtenidos: Incrocci *et al.* (2019), *Agric. Water Manage.* (el repositorio devolvió 403), y Nemali y van Iersel (2006) (de pago). |
| 15 | F10 (GUM), F33 y F56 (NIDIS), F57 (SWAT v3.0), F58 (SJRWMD/UF), F1 y F51–F55 | ✅ | Presupuesto y resolución (F10, 5.1.2, 4.3.7, F.2.2.1); pruebas automáticas de plausibilidad, deriva y banderas (F56); ensayos de estabilidad y balance de déficit y excedente (F57); pruebas funcionales y recalibración (F58). No obtenidos: ASABE S627 (de pago) y la especificación WaterSense para controladores por humedad del suelo (solo existe el aviso de intención de 2023, sin criterios numéricos). |

### Resumen de faltantes, por prioridad

1. **Alta (bloquean capítulos completos):** van Genuchten (cap. 6), permitividad y ecuación de Topp (cap. 9), dispersión y efectos de temperatura y salinidad (cap. 11), metrología (cap. 15).
2. **Media (completan capítulos parciales):** norma gravimétrica de 105 °C (cap. 8), procedimiento de uniformidad (cap. 13), fracción de lixiviación SPES-128P (cap. 12), física de sustratos (cap. 7).
3. **Baja:** hoja técnica del sensor de bajo costo concreto (cap. 9) y tablas locales de $K_c$ (cap. 3).

Mientras falten estas fuentes, los capítulos afectados llevarán etiquetas `[VERIFICAR EN FUENTE: ...]` en lugar de cifras.

---

## (d) Convención de notación matemática y nomenclatura

### Reglas generales

- Las ecuaciones van en LaTeX: `$...$` en línea y `$$...$$` en bloque. Se numeran por capítulo: (4.1), (4.2)…
- Unidades en texto plano y SI. Se admiten mm/día y mm para láminas, y g/cm³ junto a kg/m³, porque F1 y F2 las usan. Al lado de una unidad no SI se dará su conversión.
- Decimales con coma (0,26 m³/m³). En bloques de código, punto decimal.
- Los símbolos de evapotranspiración y balance hídrico siguen el **Anexo 1 de F1** para que coincidan con la fuente principal. Cuando otra fuente use un símbolo distinto, se indicará la equivalencia la primera vez que aparezca.
- Subíndices descriptivos en redonda: $K_{c,\text{mid}}$, $\theta_{\text{ref}}$. Variables en cursiva.

### Evapotranspiración y balance hídrico (según F1, Anexo 1)

| Símbolo | Significado | Unidad |
|---|---|---|
| $ET_o$ | Evapotranspiración de referencia | mm/día |
| $ET_c$ | Evapotranspiración del cultivo en condiciones estándar | mm/día |
| $ET_{c,\text{act}}$ | Evapotranspiración real del cultivo | mm/día |
| $K_c$, $K_{cb}$, $K_e$ | Coeficiente de cultivo simple, basal y de evaporación del suelo | adimensional |
| $K_{c,\max}$ | Límite superior de $K_c$ tras lluvia o riego | adimensional |
| $K_s$ | Coeficiente de estrés hídrico o salino | adimensional |
| $R_n$, $G$ | Radiación neta y flujo de calor del suelo | MJ/(m²·día) |
| $\Delta$ | Pendiente de la curva de presión de vapor de saturación | kPa/°C |
| $\gamma$ | Constante psicrométrica | kPa/°C |
| $e_s$, $e_a$ | Presión de vapor de saturación y real | kPa |
| $u_2$ | Velocidad del viento a 2 m | m/s |
| $Z_r$ | Profundidad radicular efectiva | m |
| TAW, RAW | Agua total disponible y agua fácilmente disponible | mm |
| $p$ | Fracción de TAW que se puede agotar sin estrés | adimensional |
| $D_r$ | Agotamiento de la zona radicular | mm |
| DU, EU | Uniformidad de distribución y de emisión | % |

### Física del medio poroso

| Símbolo | Significado | Unidad |
|---|---|---|
| $U$ | Humedad gravimétrica (masa de agua / masa de sólidos secos) | g/g |
| $\theta$ | Humedad volumétrica | m³/m³ (equivale a cm³/cm³) |
| $D_s$ | Densidad aparente del suelo o sustrato seco (notación de F2) | g/cm³; 1 g/cm³ = 1000 kg/m³ |
| $D_p$ | Densidad de partícula | g/cm³ |
| $\rho_w$ | Densidad del agua | kg/m³ |
| $\phi$ | Porosidad total | m³/m³ |
| $\theta_{FC}$, $\theta_{WP}$ | Humedad a capacidad de campo y en el punto de marchitez permanente | m³/m³ |
| $\theta_s$, $\theta_r$ | Humedad de saturación y residual (van Genuchten) | m³/m³ |
| $h$ | Potencial mátrico expresado como altura de columna de agua | m (o kPa, indicando la conversión) |
| $\alpha$, $n$, $m$ | Parámetros de forma de van Genuchten | 1/m (los capítulos 6 y 14 usan 1/cm, como VG80 y RETC, con la conversión indicada), adimensional, adimensional |
| $\phi_a$ | Porosidad ocupada por aire | m³/m³ |
| $\psi_m$ | Potencial mátrico (negativo en suelo no saturado); $|\psi_m| = \rho_w g h$ | kPa |
| $S_e$ | Saturación efectiva de van Genuchten | adimensional |
| $C_w(h)$ | Capacidad hídrica específica, $|d\theta/dh|$ | 1/cm |

Nota: en el capítulo 5 se explicará que $\theta = U \times D_s$ (Ec. 1 de F2) es dimensionalmente correcta solo si $D_s$ está expresada en relación con $\rho_w$ (g/cm³ con $\rho_w$ = 1 g/cm³). La forma general es $\theta = U \, D_s / \rho_w$.

### Sensores y calibración

| Símbolo | Significado | Unidad |
|---|---|---|
| $\varepsilon_r$ | Permitividad relativa | adimensional |
| $\varepsilon_a$ | Permitividad aparente del medio | adimensional |
| $C$ | Capacitancia | F |
| $f$ | Frecuencia de excitación | Hz |
| $x$ | Lectura cruda del sensor (cuentas ADC, mV o salida de fábrica) | según el sensor |
| $\theta_{\text{ref}}$ | Humedad de referencia gravimétrica | m³/m³ |
| $\hat{\theta}$ | Humedad estimada por la ecuación de calibración | m³/m³ |
| $\theta_{\text{fab}}$ | Humedad según la curva de fábrica (en F2: $\theta_{5TE}$, $\theta_{EC\text{-}5}$) | m³/m³ |
| $N$ | Número de pares de calibración | adimensional |
| MAE, RMSE | Error absoluto medio y raíz del error cuadrático medio | m³/m³ |
| $R^2$ | Coeficiente de determinación | adimensional |
| $d$, $c$ | Índice de concordancia de Willmott e índice de desempeño (notación de F2) | adimensional |
| $T$ | Temperatura del medio | °C |
| $EC$ | Conductividad eléctrica | dS/m ($EC_b$ del suelo, $EC_p$ del agua de poro, $EC_{25}$ a 25 °C) |
| $\delta_{\text{res}}$ | Resolución de la lectura expresada en humedad | m³/m³ por cuenta |

### Metrología, incertidumbre y control (capítulos 5, 11, 14 y 15)

| Símbolo | Significado | Unidad |
|---|---|---|
| $u_i$, $u_c$ | Incertidumbre típica de una componente y combinada (GUM) | unidad de la magnitud |
| $k$ | Factor de cobertura (en el capítulo 11, $n_u$ es el número de unidades) | adimensional |
| $U_{95}$ | Incertidumbre expandida, $k\,u_c$ con $k$ = 2 (se evita $U$, reservada a la humedad gravimétrica) | m³/m³ |
| $\sigma$, $s$ | Desviación típica (ruido de lectura) y su estimación muestral | según la magnitud |
| $\delta_{\max}$, $f_\delta$ | Sesgo máximo admisible y su fracción de RAW | m³/m³, adimensional |
| $\theta_t$, $\theta_{on}$, $\theta_{off}$ | Umbral fisiológico y consignas de inicio y de parada | m³/m³ |
| $\Delta\theta_b$, $\Delta\theta_{b,\min}$ | Banda muerta del controlador y su mínimo frente al ruido | m³/m³ |
| $W_\theta$ | Ventana agronómica $\theta_{FC} - \theta_t$ | m³/m³ |
| $v_d$, $t_{\text{rec}}$ | Tasa de deriva e intervalo de recalibración | m³/m³ por día, días |
| DEF, EXC | Déficit de transpiración y excedente drenado del ensayo de aceptación | mm |
| $x_e$ | Exponente de descarga del emisor ($q = K_d H^{x_e}$) | adimensional |
| $V_q$ | Coeficiente de variación de caudales de los emisores | adimensional |

**Excepciones aceptadas en la auditoría de la Fase 3.** Se conservan los símbolos de F1 aunque coincidan con otros de esta tabla, porque la regla general da prioridad al Anexo 1 de F1: $h$ como altura del cultivo (capítulo 3) y $N$ como duración máxima de insolación (capítulo 2). También se conservan, definidos en su capítulo, símbolos con subíndice tomados de las fuentes: $T_a$ (duración del riego, Mód. 9), $T_A$ (corrección de tiempo, capítulo 12), $C_s$ (coeficiente de almacenamiento, capítulo 4) y $ET_c$ en cm sobre el área del contenedor (capítulo 12, notación de Million y Yeager).

### Nomenclatura y estilo

- Se usan "evapotranspiración de referencia" y "coeficiente de cultivo" (no "factor de cultivo").
- "Densidad aparente" en el texto, $D_s$ en las fórmulas.
- "Sustrato" designa un medio de cultivo en contenedor; "suelo", un medio mineral in situ.
- "Calibración" es el ajuste de $\hat{\theta} = f(x)$ contra $\theta_{\text{ref}}$. "Validación" es la evaluación con datos que no se usaron en el ajuste. "Verificación" es la comprobación periódica en campo.
- Las siglas se definen en su primer uso en cada capítulo (ETo, TAW, RAW, TDR, FDR, DU, EU, MAE, RMSE) y se recogen en el glosario de la Fase 3.

---

**Siguiente paso:** esperar la confirmación `APROBAR ÍNDICE` (con o sin cambios) antes de redactar el capítulo 1.
