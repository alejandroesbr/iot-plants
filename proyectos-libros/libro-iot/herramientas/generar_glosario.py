"""generar_glosario.py - Escribe glosario.md. Uso: python3 -I -W error herramientas/generar_glosario.py

Las definiciones se mantienen aquí; la columna «Cap.» se calcula buscando cada término en la
prosa y el código de los capítulos (en negrita, el capítulo que lo desarrolla). Falla si un
término no aparece en el capítulo declarado.
"""
import glob
import os
import re
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# término | definición | unidad | capítulo principal | expresión regular de búsqueda
DATOS = r"""
Adaptación conjugada (RF) | Condición en que la impedancia de carga es el complejo conjugado de la de la fuente, para máxima transferencia de potencia. | Ω | 3 | adaptaci[oó]n
ADC SAR | Convertidor analógico-digital de aproximaciones sucesivas integrado en el ESP32-S3 (12 bits). | cuentas | 12 | \bSAR\b
AHT20 | Sensor de humedad y temperatura de Aosong con interfaz I2C en `0x38`. | — | 10 | AHT20
Aliasing (submuestreo) | Aparición de una componente periódica a una frecuencia falsa al muestrearla por debajo del doble de su frecuencia. | Hz | 9 | aliasing|submuestre
Anti-rollback | Protección que impide arrancar imágenes con `security_version` inferior a la grabada en eFuses. | — | 5 | anti-?\*?rollback
Atenuación (ADC) | Ajuste del rango de entrada del ADC (`ADC_ATTEN_DB_*`). | dB | 12 | atenuaci[oó]n
Autocalentamiento | Elevación de la temperatura de un sensor por su propia disipación o la de la placa. | °C | 10 | autocalentamiento
Autodescarga | Pérdida de carga de una batería sin carga externa. | %/mes | 9 | autodescarga
Autoprueba posarranque (health check) | Verificación que ejecuta una imagen nueva antes de declararse válida. | — | 4 | health.?check|autoprueba
Back-powering (alimentación fantasma) | Alimentación no deseada de un circuito apagado a través de sus líneas de señal y diodos de protección. | V | 13 | fantasma|back-?powering
Banda de guarda | Margen que estrecha o ensancha un límite de aceptación en función de la incertidumbre. | unidad de la magnitud | 15 | banda.? de guarda
BME280 | Sensor de presión, humedad y temperatura de Bosch (`chip_id` `0x60`). | — | 10 | BME280
BMP280 | Sensor de presión y temperatura sin canal de humedad, compatible parcialmente en registros con el BME280. | — | 10 | BMP280
Bootloader (cargador de arranque) | Programa que selecciona y verifica la imagen de aplicación antes de ejecutarla. | — | 4 | bootloader|cargador de arranque
Brownout | Caída de la tensión de alimentación por debajo del umbral del detector interno, que reinicia el chip. | V | 1 | brownout
Bus clear | Procedimiento de nueve pulsos de `SCL` para liberar `SDA` retenida en bajo, seguido de `STOP`. | pulsos | 13 | bus.?\*?clear
Burst read (lectura en ráfaga) | Lectura consecutiva de varios registros en una sola transacción. | B | 10 | r[aá]faga
Capacitancia de bus | Capacitancia total entre una línea I2C y masa. | pF | 13 | capacitancia.{0,30}(bus|l[ií]nea)
Capacitancia de carga (cristal) | Capacitancia que debe ver un cristal para oscilar a su frecuencia nominal. | pF | 2 | C_L
CHIP_PU | Pin de habilitación y reinicio del ESP32-S3. | V | 1 | CHIP_PU
Ciclo de trabajo | Fracción del periodo en que el nodo o un transmisor está activo. | 1 o % | 9 | ciclo de trabajo
Clock stretching | Retención de `SCL` en bajo por un dispositivo para ganar tiempo. | s | 13 | clock.{0,3}stretching|estiramiento de reloj
Core Reset | Reinicio del núcleo digital que conserva el dominio RTC. | — | 1 | Core Reset
Corriente de masa | Corriente que un regulador consume y deriva a masa en función de la carga. | A | 7 | corriente de masa
Corriente de reposo | Corriente de un regulador o dispositivo sin carga o en inactividad. | µA | 7 | corriente de reposo
CPWG | Guía de onda coplanar con plano de masa, usada para la línea de RF de 50 Ω. | Ω | 3 | CPWG
CRC-8 | Suma de verificación de 8 bits; en el AHT20, polinomio $x^8+x^5+x^4+1$ con semilla `0xFF`. | — | 10 | CRC-?8
Current_LSB | Valor en amperios de una cuenta del registro de corriente del INA219. | A | 8 | Current.{0,2}LSB
Deep-sleep (sueño profundo) | Modo de bajo consumo en que solo permanece activo el dominio RTC. | µA | 9 | deep.?sleep|sue[ñn]o profundo
Desacoplo | Condensadores próximos a la carga que suministran los transitorios de corriente. | µF | 1 | desacoplo
Deriva (offset) | Cambio sistemático del error de un sensor con el tiempo o el estrés térmico. | unidad de la magnitud | 11 | deriva|offset
Dropout (caída) | Diferencia mínima entre entrada y salida para que un LDO mantenga la regulación. | V | 7 | dropout
eFuse | Bit programable una sola vez usado para configuración, claves y versiones. | — | 5 | eFuse
EMI | Interferencia electromagnética. | — | 13 | \bEMI\b
EPAD | Pad térmico expuesto bajo el encapsulado, retorno de masa y disipación. | — | 3 | EPAD
EOL (fin de línea) | Prueba funcional de cada unidad al final del ensamblaje. | — | 15 | \bEOL\b|fin de l[ií]nea
ESD | Descarga electrostática; se ensaya según IEC 61000-4-2. | kV | 13 | \bESD\b
ESP-IDF | Entorno de desarrollo oficial de Espressif. | — | 4 | ESP-IDF
ESR | Resistencia serie equivalente de un condensador o cristal. | Ω | 1 | \bESR\b
factory (partición) | Partición de aplicación de fábrica, distinta de las ranuras OTA. | — | 4 | factory
Falsa aceptación / falso rechazo | Aceptar una unidad no conforme o rechazar una conforme. | probabilidad | 15 | falsa aceptaci[oó]n|falso rechazo|P_\{\\text\{FA
Filtro IIR | Filtro recursivo del BME280 que atenúa perturbaciones de presión y temperatura. | — | 10 | \bIIR\b
Forced mode | Modo del BME280 que realiza una medida y vuelve a reposo. | — | 10 | forced
GUM | Guía para la expresión de la incertidumbre de medida. | — | 8 | \bGUM\b
HIL (hardware-in-the-loop) | Banco que excita y mide el dispositivo real bajo control automatizado. | — | 15 | \bHIL\b|Hardware-in-the-Loop
I2C | Bus serie de dos líneas (`SDA`, `SCL`) en drenador abierto. | Hz | 10 | \bI2C\b
INA219 | Monitor bidireccional de corriente y potencia de Texas Instruments con interfaz I2C. | — | 8 | INA219
Incertidumbre expandida | Incertidumbre combinada multiplicada por el factor de cobertura ($U_{95}$, $k=2$). | unidad de la magnitud | 12 | U_\{95\}
Inyección de fallos | Provocación controlada de fallos para verificar la respuesta del sistema. | — | 6 | inyecci[oó]n de fallos
IWDT | Watchdog de interrupciones de ESP-IDF. | s | 6 | \bIWDT\b
LDO | Regulador lineal de baja caída. | — | 7 | \bLDO\b
Light-sleep | Sueño ligero con retención de memoria y reanudación rápida. | µA | 9 | light.?sleep|sue[ñn]o ligero
MSL | Nivel de sensibilidad a la humedad de un encapsulado, que fija su vida en planta. | — | 11 | \bMSL\b
NVS | Almacenamiento no volátil clave-valor de ESP-IDF. | — | 4 | \bNVS\b|\bnvs\b
OTA | Actualización remota de firmware. | — | 4 | \bOTA\b
otadata | Partición de dos sectores que registra la ranura seleccionada y su estado. | B | 4 | otadata
Oversampling (sobremuestreo) | Promediado de varias conversiones para reducir ruido. | — | 10 | sobremuestreo
Partición | Región de la Flash definida en la tabla de particiones. | B | 4 | partici[oó]n
PENDING_VERIFY | Estado de una imagen OTA recién arrancada que aún no se ha confirmado. | — | 4 | PENDING_VERIFY
PGA | Amplificador de ganancia programable del INA219 sobre la tensión shunt. | mV | 8 | \bPGA\b
Power_LSB | Valor en vatios de una cuenta del registro de potencia: 20 veces `Current_LSB`. | W | 8 | Power.{0,2}LSB
PSRAM | Memoria RAM pseudoestática externa. | B | 2 | PSRAM
Pull-up | Resistencia que lleva una línea al riel positivo. | Ω | 10 | pull-?up
Reacondicionamiento (rehidratación) | Tratamiento que restablece la humedad del polímero sensor tras un proceso térmico. | h, % HR | 11 | rehidrataci[oó]n|reacondicionamiento
Reflujo | Soldadura de componentes de montaje superficial en horno con perfil térmico. | °C, s | 11 | reflujo
Resistencia shunt | Resistencia de muestreo en serie para medir corriente. | Ω | 8 | shunt
RF | Radiofrecuencia. | Hz | 3 | \bRF\b
RMSE | Raíz del error cuadrático medio de una calibración. | unidad de la magnitud | 12 | RMSE
Rollback | Regreso automático a la imagen válida anterior. | — | 5 | rollback
RSA-PSS | Esquema de firma RSA con relleno probabilístico usado por Secure Boot v2 en el ESP32-S3. | bit | 5 | RSA-?PSS
RTC (dominio) | Dominio de baja potencia que permanece alimentado en sueño profundo. | — | 1 | \bRTC\b
RWDT | Watchdog del dominio RTC, activo durante el arranque. | s | 6 | \bRWDT\b
Secure Boot v2 | Cadena de arranque que verifica firmas con claves cuyo resumen reside en eFuses. | — | 5 | Secure Boot
security_version | Número monótono de versión de seguridad de una imagen. | — | 5 | security_version
SEN0193 | Módulo capacitivo de humedad de suelo con salida analógica de DFRobot. | V | 12 | SEN0193
Shadowing | Copia coherente de los registros de datos mientras dura una lectura en ráfaga. | — | 10 | shadowing
Stack-up (apilamiento) | Secuencia de capas conductoras y dieléctricas de la PCB. | mil, mm | 3 | apilamiento
Stub | Ramal de línea sin terminar; en RF puede usarse como trampa de armónicos y en ESD debe evitarse. | mm | 3 | \bstub
Strapping (pines de) | Pines muestreados en el arranque para fijar la configuración. | — | 1 | strapping
Stuck bus (bus bloqueado) | Estado en que una línea I2C queda retenida en bajo. | — | 13 | bloqueado|stuck
Supervisor de tensión | Circuito que mantiene el reinicio hasta que la alimentación es válida. | V | 1 | supervisor
Tabla de particiones | Mapa binario de las particiones de la Flash. | — | 4 | tabla de particiones
Telemetría de salud (heartbeat) | Trama periódica con contadores, medidas y estado del nodo. | B | 14 | heartbeat|trama
TLC555 | Temporizador usado como oscilador en el esquemático del SEN0193. | Hz | 12 | TLC555|\b555\b
TUR | Razón entre la anchura de la tolerancia y la incertidumbre de ensayo. | adimensional | 15 | \bTUR\b
TVS | Diodo supresor de transitorios. | V | 13 | \bTVS\b
TWDT | Watchdog de tareas de ESP-IDF. | s | 5 | \bTWDT\b
t_fine | Variable intermedia de temperatura usada en la compensación del BME280. | cuentas | 10 | t_fine
UART | Interfaz serie asíncrona usada para descarga y diagnóstico. | Bd | 2 | \bUART
USB Serial/JTAG | Controlador USB integrado para consola, descarga y depuración. | — | 2 | USB Serial/JTAG
VDD_SPI | Dominio que alimenta la memoria Flash y PSRAM. | V | 1 | VDD_SPI
Watchdog | Temporizador que reinicia o alerta si el sistema deja de responder. | s | 6 | watchdog|perro guardi[aá]n
XTAL32K | Cristal externo de 32,768 kHz para el reloj RTC. | Hz | 2 | XTAL32K|32\{,\}768|32,768
"""


def plano(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def main():
    caps = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, "capitulos", "cap-*.md"))):
        with open(f, encoding="utf-8") as h:
            caps[int(re.search(r"cap-(\d+)", f).group(1))] = h.read()
    filas, fallos = [], []
    for l in DATOS.strip().split("\n"):
        # la expresión regular es el último campo y puede contener «|»
        t, d, u, p, rx = l.split(" | ", 4)
        p = int(p)
        donde = [n for n, s in caps.items() if re.search(rx, s, re.I)]
        if p not in donde:
            fallos.append(f"{t}: no aparece en el capítulo {p} (aparece en {donde})")
        lista = ", ".join(f"**{n}**" if n == p else str(n) for n in donde)
        filas.append((plano(t), f"| {t} | {d} | {u} | {lista} |"))
    out = ["# Glosario técnico unificado", "",
           "Definiciones de los términos principales de la obra. La columna «Cap.» indica los capítulos "
           "donde aparece cada término; en negrita, el que lo desarrolla. Los símbolos matemáticos se "
           "definen en la tabla de notación del índice maestro y junto a cada ecuación.", "",
           "| Término | Definición | Unidad | Cap. |", "|:----|:----------|:--|:----|"]
    out += [f for _, f in sorted(filas)]
    with open(os.path.join(RAIZ, "glosario.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(out) + "\n")
    print(f"términos: {len(filas)}")
    for x in fallos:
        print("FALLO", x)
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
