/*
 * NEXTLAB TECH A1 - Incubator ZIMBOR 2026
 * DHT22 pe pinul D13 + LCD 16x2 I2C (adresa 0x27) + trimiteri pe USB.
 *
 * Format serial la 9600 baud: "temperatura,umiditate\r\n"
 * Exemplu: 42.7,32.6
 * Compatibil cu widget_incubator.py (care citeste /dev/ttyUSB0).
 * Compilat pentru ATmega328PB la 16 MHz external (FQBN cu clock=16MHz_external).
 *
 * Acest fisier e separat de DHT22_D13_I2C.ino (care afiseaza doar pe LCD).
 */
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>

#define DHTPIN 13
#define DHTTYPE DHT22

LiquidCrystal_I2C lcd(0x27, 16, 2);
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  dht.begin();

  lcd.setCursor(0, 0);
  lcd.print("NEXTLAB TECH A1");
  lcd.setCursor(0, 1);
  lcd.print("ZIMBOR 2026");
  delay(2000);
  lcd.clear();
}

void loop() {
  delay(2000);

  float umiditate = dht.readHumidity();
  float temperatura = dht.readTemperature();

  if (isnan(umiditate) || isnan(temperatura)) {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Eroare senzor");
    lcd.setCursor(0, 1);
    lcd.print("Verifica pin 13");
    Serial.println("EROARE_SENZOR");
    return;
  }

  lcd.setCursor(0, 0);
  lcd.print("Temp: ");
  lcd.print(temperatura, 1);
  lcd.print((char)223);
  lcd.print("C   ");

  lcd.setCursor(0, 1);
  lcd.print("Umid: ");
  lcd.print(umiditate, 1);
  lcd.print(" %   ");

  Serial.print(temperatura, 1);
  Serial.print(",");
  Serial.println(umiditate, 1);
}
