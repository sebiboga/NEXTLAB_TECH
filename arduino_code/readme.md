# Monitorizare Temperatură și Umiditate (DHT22 + LCD I2C) - NEXTLAB TECH A1

Acest proiect citește temperatura și umiditatea folosind senzorul **DHT22** (conectat pe pinul digital `D13`) și afișează valorile în timp real pe un ecran **LCD 16x2 cu modul I2C**, utilizând placa de dezvoltare **NEXTLAB TECH A1** (ATmega328PB).

---

## 1. Configurare Placă (Board Manager)

Pentru ca Arduino IDE să recunoască microcontrolerul **ATmega328PB** de pe placa NEXTLAB TECH A1, trebuie instalat pachetul **MiniCore**:

1. Deschide **File > Preferences**.
2. La câmpul **Additional Boards Manager URLs**, adaugă:
   ```text
   https://github.io
   ```
3. Mergi la **Tools > Board > Board Manager**, caută **MiniCore** și instalează pachetul.
4. Selectează următoarele opțiuni în meniul **Tools**:
   * **Board:** `MiniCore > ATmega328`
   * **Variant:** `328PB`
   * **Clock:** `Internal 8MHz`
   * **Port:** portul USB activ (ex. `/dev/ttyUSB0` pe Linux sau `COMx` pe Windows)

> **Notă pentru Linux:** Dacă portul `/dev/ttyUSB0` nu poate fi accesat (*Permission denied*), rulează în terminal `sudo usermod -aG dialout $USER` și dă **Log Out / Log In**.

---

## 2. Biblioteci Necesare (Library Manager)

Pentru a evita erorile de compilare (`No such file or directory`), instalează următoarele biblioteci din **Sketch > Include Library > Manage Libraries...**:

| Bibliotecă | Autor | Rol în proiect | Observații la instalare |
| :--- | :--- | :--- | :--- |
| **LiquidCrystal I2C** | *Frank de Brabander* | Controlează afișajul LCD 16x2 prin protocolul I2C | Rezolvă eroarea `LiquidCrystal_I2C.h: No such file or directory` |
| **DHT sensor library** | *Adafruit* | Citește datele de temperatură și umiditate de la DHT22 | Rezolvă eroarea `DHT.h: No such file or directory` |
| **Adafruit Unified Sensor** | *Adafruit* | Bibliotecă de bază necesară pentru senzorii Adafruit | Se instalează automat dacă apeși **Install All** la instalarea *DHT sensor library* |

*(Biblioteca `Wire.h` pentru comunicația I2C este inclusă implicit în Arduino IDE și nu necesită instalare separată.)*

---

## 3. Schema de Conectare (Pinout)

| Componentă | Pin Modul | Pin NEXTLAB TECH A1 |
| :--- | :--- | :--- |
| **DHT22** | VCC (+) | `5V` |
| **DHT22** | DATA (OUT) | `D13` |
| **DHT22** | GND (-) | `GND` |
| **LCD I2C** | VCC | `5V` |
| **LCD I2C** | GND | `GND` |
| **LCD I2C** | SDA | `A4` |
| **LCD I2C** | SCL | `A5` |

---

## 4. Încărcarea Codului și Depanare

1. **Încărcare (Upload):** Apasă butonul **Upload** (săgeata spre dreapta `→` sau `Ctrl + U`). *Nu folosi butonul „Start Debugging” (iconița cu gândac), deoarece necesită un programator hardware extern.*
2. **Ecranul LCD este aprins, dar nu afișează text:** Verifică potențiometrul albastru de contrast de pe spatele modulului I2C sau schimbă adresa din cod din `0x27` în `0x3F`:
   ```cpp
   LiquidCrystal_I2C lcd(0x3F, 16, 2);
   ```
3. **Mesaj „Eroare senzor” pe ecran:** Dacă folosești senzorul DHT22 simplu (cu 4 pini, fără plăcuță adaptor), conectează o rezistență pull-up de **4.7kΩ – 10kΩ** între pinul `DATA (D13)` și `5V`.
