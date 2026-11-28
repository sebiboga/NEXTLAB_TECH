# Arduino CLI pe Debian/aarch64 — NEXTLAB TECH A1

Acest document descrie mediul de lucru folosit pe acest calculator (Debian 13,
ARM64) pentru a scrie cod și a încărca pe placa **NEXTLAB TECH A1**
(ATmega328PB) **fără Arduino IDE și fără Raspberry Pi 4**.

Dacă vrei un ghid pas cu pas, începe cu
[TUTORIAL_ARDUINO_CLI.md](TUTORIAL_ARDUINO_CLI.md).

## 1. Ce este instalat

| Componentă | Versiune | Observații |
|---|---|---|
| `arduino-cli` | 1.6.0 | pachet `arduino-cli_1.6.0-1_arm64.deb` |
| MiniCore | 3.1.3 | URL: `https://mcudude.github.io/MiniCore/package_MCUdude_MiniCore_index.json` |
| avrdude | 8.0-arduino.1 | din pachetul MiniCore |
| DHT sensor library | 1.4.7 | dependență: Adafruit Unified Sensor 1.1.15 |
| LiquidCrystal_I2C | 2.0.0 | afișaj LCD 16x2 pe I2C, adresa `0x27` |

Configurarea CLI se află în `~/.arduino15/arduino-cli.yaml`.

## 2. instalare (replicabilă)

```bash
# Arduino CLI
curl -fL -o /tmp/arduino-cli.deb \
  https://downloads.arduino.cc/arduino-cli/arduino-cli_1.6.0-1_arm64.deb
sudo apt install -y /tmp/arduino-cli.deb

# MiniCore + librării
arduino-cli config init
arduino-cli config add board_manager.additional_urls \
  https://mcudude.github.io/MiniCore/package_MCUdude_MiniCore_index.json
arduino-cli core update-index
arduino-cli core install MiniCore:avr
arduino-cli lib install 'DHT sensor library' 'Adafruit Unified Sensor' 'LiquidCrystal_I2C'
```

Verificare:

```bash
arduino-cli core list
arduino-cli board details -b MiniCore:avr:328
```

## 3. Setări plăcii (FQBN)

Placa fizică are **ATmega328PB** și rulează la **16 MHz external**. FQBN-ul
corect este:

```
MiniCore:avr:328:variant=modelPB,clock=16MHz_external,BOD=2v7,LTO=Os_flto,bootloader=uart0
```

| Opțiune | Valoare | Sens |
|---|---|---|
| `variant` | `modelPB` | ATmega328PB (nu 328P) |
| `clock` | `16MHz_external` | Cristal extern 16 MHz |
| `BOD` | `2v7` | Brown-out 2.7 V |
| `LTO` | `Os_flto` | Link-time optimization |
| `bootloader` | `uart0` | UART0, 115200 baud |

> **Atenție:** documentația veche din README menționa `8 MHz internal`. Dacă se
> compilează cu `clock=8MHz_internal`, toate timings-urile Bazate pe `F_CPU`
> sunt jumătate din cele reale: `Serial` la 9600 apare la 19200, I2C-ul nu
> inițializează LCD-ul corect, iar DHT22 returnează `EROARE_SENZOR`.

## 4. Compilare

```bash
cd ~/NEXTLAB_TECH
FQBN='MiniCore:avr:328:variant=modelPB,clock=16MHz_external,BOD=2v7,LTO=Os_flto,bootloader=uart0'
arduino-cli compile --fqbn "$FQBN" \
  --output-dir arduino_code/incubator_usb/build \
  arduino_code/incubator_usb
```

Rezultat verificat: **8554 bytes** flash (26%), **512 bytes** RAM (25%).
Artefactele de build sunt excluse prin `.gitignore`.

## 5. Încărcare pe placă

`arduino-cli upload` adaugă opțiunea `-xnometadata`, pe care avrdude 8.0 din
MiniCore nu o cunoaște. Prin urmare se folosește direct avrdude:

```bash
AVRDUDE=/home/sebi/.arduino15/packages/MiniCore/tools/avrdude/8.0-arduino.1/bin/avrdude
CONF=/home/sebi/.arduino15/packages/MiniCore/tools/avrdude/8.0-arduino.1/etc/avrdude.conf
"$AVRDUDE" -C "$CONF" -V -patmega328pb -carduino -P/dev/ttyUSB0 -b115200 -D \
  -Uflash:w:arduino_code/incubator_usb/build/incubator_usb.ino.hex:i
```

Placa are bootloaderul clasic Arduino (STK500v1) la **115200 baud**, semnătură
`1E 95 16`, deci **nu** protocolul `urclock` specific MiniCore.

⚠️ Închide widget-ul Python înainte de upload. Deschiderea portului `/dev/ttyUSB0`
comută linia DTR a convertorului CH340 și resetează microcontrollerul — este
comportament normal, nu o defecțiune.

## 6. Verificare după upload

```bash
python3 - <<'EOF'
import serial, time
s = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)          # așteaptă resetul la deschiderea portului
s.reset_input_buffer()
for _ in range(3):
    print(repr(s.readline()))
s.close()
EOF
```

Output așteptat (temperatură, umiditate):

```
b'28.7,49.0\r\n'
b'28.7,48.9\r\n'
b'28.6,49.0\r\n'
```

Apoi poți porni interfața:

```bash
python3 python/widget_incubator.py
```

## 7. Depanare

| Simptom | Cauză probabilă | Rezolvare |
|---|---|---|
| Date ilegibile la 9600, dar corecte la 19200 | Sketch compilat cu `8MHz_internal` | Recompilează cu `clock=16MHz_external` |
| `EROARE_SENZOR` pe serială / LCD | `F_CPU` greșit → DHT22 temporizat greșit | Idem |
| LCD gol sau caractere aleatorii | I2C prea rapid din cauza `F_CPU` | Idem |
| `not in sync` la avrdude | Baud/protocol greșit | Folosește `-carduino -b115200` |
| `invalid extended parameter -x nometadata` | `arduino-cli upload` + avrdude MiniCore | Folosește comanda avrdude directă de mai sus |
| `could not open port /dev/ttyUSB0` | Widget-ul sau alt proces ține portul | Închide widget-ul/monitorul |
| Placa se resetează la citire | DTR pe CH340 | Normal; așteaptă 2 s după deschidere |

## 8. Fișierele proiectului

- `arduino_code/incubator_usb/incubator_usb.ino` — DHT22 + LCD I2C + serial `temp,umid`
- `python/widget_incubator.py` — widget Tkinter care citește `/dev/ttyUSB0`
- `python/README.md` — instrucțiuni pentru partea Python
- `README.md` — documentația generală a plăcii
