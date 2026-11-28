#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>

#define DHTPIN 13
#define DHTTYPE DHT22

LiquidCrystal_I2C lcd(0x27, 16, 2);
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  lcd.init();
  lcd.backlight();
  dht.begin();

  lcd.setCursor(0, 0);
  lcd.print("NEXTLAB TECH A1");
  lcd.setCursor(0, 1);
  lcd.print("Initializare...");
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
}
