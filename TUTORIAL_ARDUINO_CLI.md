# Tutorial: cum folosim Arduino CLI pe acest PC

Ghid pas cu pas, adaptat pentru **Debian 13 aarch64**, placa **NEXTLAB TECH A1**
(ATmega328PB) și repo-ul `~/NEXTLAB_TECH`. Pentru referință completă de
instalare/depanare vezi [ARDUINO_CLI.md](ARDUINO_CLI.md).

## 1. Ideea de bază

`arduino-cli` face din terminal tot ce făcea Arduino IDE:

```
config → core (placa) → librării → compile → upload → monitor serial
```

`compile` nu atinge placa și îl poți rula oricând. Placa este accesată doar de
`upload` și `monitor`.

## 2. Verificări rapide

```bash
arduino-cli version
arduino-cli config dump          # vezi URL-ul MiniCore adăugat
arduino-cli core list            # MiniCore:avr 3.1.3
arduino-cli lib list             # DHT, Adafruit Unified Sensor, LiquidCrystal_I2C
arduino-cli board list           # vezi portul /dev/ttyUSB0
```

Output așteptat pentru placă: `/dev/ttyUSB0` (convertor CH340).

## 3. FQBN — „adresa completă” a plăcii

Cel mai important concept. Pentru placa ta:

```bash
FQBN='MiniCore:avr:328:variant=modelPB,clock=16MHz_external,BOD=2v7,LTO=Os_flto,bootloader=uart0'
```

| Parte | Înseamnă |
|---|---|
| `MiniCore` | core-ul care adaugă suport ATmega328PB |
| `avr:328` | familia/modelul |
| `variant=modelPB` | varianta **328PB**, nu 328P |
| `clock=16MHz_external` | **cristal extern 16 MHz** — critic |
| `BOD=2v7` | brown-out la 2.7 V |
| `LTO=Os_flto` | optimizare la link |
| `bootloader=uart0` | bootloader pe UART0 |

> ⚠️ FQBN-ul definește `F_CPU`, iar toate timings-urile (`Serial`, `Wire`/I2C,
> DHT22) depind de el. Cu `clock=8MHz_internal` am avut serial la 19200 în loc
> de 9600, LCD gol și `EROARE_SENZOR`. Folosește întotdeauna `16MHz_external`.

## 4. Compilare

```bash
cd ~/NEXTLAB_TECH
arduino-cli compile --fqbn "$FQBN" \
  --output-dir arduino_code/incubator_usb/build \
  arduino_code/incubator_usb
```

Afișaj tipic:

```
Sketch uses 8554 bytes (26%) of program storage space.
Global variables use 512 bytes (25%) of dynamic memory.
```

În `build/` găsești `.hex`, `.elf`, `.lst`, `.eep`. Artefactele sunt excluse
din Git prin `.gitignore`.

## 5. Încărcare pe placă

`arduino-cli upload` nu funcționează aici: adaugă opțiunea `-xnometadata`,
necunoscută de avrdude 8.0 din pachetul MiniCore. Se folosește direct avrdude:

```bash
AVRDUDE=/home/sebi/.arduino15/packages/MiniCore/tools/avrdude/8.0-arduino.1/bin/avrdude
CONF=/home/sebi/.arduino15/packages/MiniCore/tools/avrdude/8.0-arduino.1/etc/avrdude.conf
"$AVRDUDE" -C "$CONF" -V -patmega328pb -carduino -P/dev/ttyUSB0 -b115200 -D \
  -Uflash:w:arduino_code/incubator_usb/build/incubator_usb.ino.hex:i
```

Reguli:
- închide widget-ul Python înainte de upload;
- bootloaderul e la **115200 baud**, protocol `arduino` (nu `urclock`);
- la deschiderea portului placa se resetează o dată (linia DTR a CH340) —
  comportament normal; textele de start de pe LCD apar timp de ~2 secunde.

## 6. Serial monitor

```bash
arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=9600
```

Sau fără monitor, direct Python:

```bash
python3 - <<'EOF'
import serial, time
s = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)              # așteaptă resetul la deschiderea portului
s.reset_input_buffer()
for _ in range(3):
    print(repr(s.readline()))
s.close()
EOF
```

Output așteptat:

```
b'28.7,49.0\r\n'
b'28.7,48.9\r\n'
b'28.6,49.0\r\n'
```

Formatul este `temperatură,umiditate`, exact ce citește
`python/widget_incubator.py`.

## 7. Librării și core-uri

```bash
arduino-cli lib search DHT
arduino-cli lib install 'Numele librăriei'
arduino-cli lib update-index

arduino-cli core update-index
arduino-cli core upgrade
```

## 8. Exercițiu practic

Exersare fără să atingi placa:

1. Copiază sketch-ul: `cp -r arduino_code/incubator_usb arduino_code/test_1s`
2. În `test_1s/test_1s.ino`, schimbă `delay(2000)` în `delay(1000)`.
3. Compilează cu același FQBN.
4. Compară valorile de flash/RAM afișate.
5. Când ești gata, încarcă sketch-ul (închide widget-ul primul).

## 9. Resurse

- În repo: [ARDUINO_CLI.md](ARDUINO_CLI.md),
  [python/README.md](python/README.md), [README.md](README.md)
- În terminal: `arduino-cli --help`, `arduino-cli compile --help`,
  `arduino-cli board details -b MiniCore:avr:328`
