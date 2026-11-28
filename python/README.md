# Citirea datelor de pe USB (fără Raspberry Pi 4)

`widget_incubator.py` citește datele trimise de sketch-ul
`arduino_code/incubator_usb/incubator_usb.ino` prin portul serial USB și le
afișează într-un mic widget Tkinter. Rulează direct pe acest calculator
(aarch64 / Debian), deci nu mai este necesar un Raspberry Pi 4.

## Formatul datelor

Placa trimite la **9600 baud**, câte o linie la fiecare 2 secunde:

```
42.7,32.6
```

Adică `temperatura,umiditate`. În caz de eroare senzorul trimite
`EROARE_SENZOR`. Widget-ul colorează fundalul:

- roșu: > 38.0 °C
- albastru: < 37.0 °C
- verde: între 37.0 și 38.0 °C (ținta din cod: 37.5 °C)

## Instalare dependențe

```bash
sudo apt update
sudo apt install python3-serial python3-tk
```

Verifică portul serial (CH340 apare de obicei ca `/dev/ttyUSB0`):

```bash
ls -l /dev/ttyUSB* /dev/ttyACM*
```

Dacă portul diferă, modifică `PORT_USB` în `widget_incubator.py`.

## Rulare

```bash
python3 python/widget_incubator.py
```

⚠️ Portul serial poate fi deschis de un singur program. Închide widget-ul
înainte de `arduino-cli upload` sau `arduino-cli monitor`.

Dacă widget-ul arată valori ciudate sau `EROARE_SENZOR`, verifică mai întâi
clockul cu care a fost compilat sketch-ul: placa rulează la **16 MHz external**,
deci FQBN-ul trebuie să conțină `clock=16MHz_external`. Cu `8MHz_internal`,
datele apar la 19200 baud în loc de 9600, iar I2C-ul și DHT22 nu funcționează
corect. Detalii în [README.md](../README.md#compilare--încărcare-cu-arduino-cli).

## Pornire automată la login (opțional)

Creează `~/.config/autostart/incubator-widget.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Incubator ZIMBOR
Exec=/usr/bin/python3 /home/sebi/NEXTLAB_TECH/python/widget_incubator.py
Terminal=false
```
