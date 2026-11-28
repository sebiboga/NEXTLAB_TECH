import tkinter as tk
import serial
import threading
import time

# --- CONFIGURARE PORT USB ---
PORT_USB = '/dev/ttyUSB0'
VITEZA = 9600

# --- CREARE FEREASTRA TIP WIDGET ---
root = tk.Tk()
root.title("Incubator ZIMBOR 2026")
root.geometry("340x165")
root.resizable(False, False)
root.attributes("-topmost", True) # Ramane mereu vizibil deasupra altor ferestre
root.configure(bg="#1b263b")

# Permite mutarea ferestrei tragand de oriunde cu mouse-ul
def start_move(event):
    root.x = event.x
    root.y = event.y

def do_move(event):
    x = root.winfo_x() + (event.x - root.x)
    y = root.winfo_y() + (event.y - root.y)
    root.geometry(f"+{x}+{y}")

root.bind("<ButtonPress-1>", start_move)
root.bind("<B1-Motion>", do_move)

# --- ASPECT DE ECRAN LCD ---
frame_lcd = tk.Frame(root, bg="#2b9348", bd=4, relief="sunken")
frame_lcd.pack(padx=12, pady=12, fill="both", expand=True)

lbl_titlu = tk.Label(
    frame_lcd, text="NEXTLAB TECH A1 - ZIMBOR", 
    font=("Courier", 10, "bold"), bg="#2b9348", fg="#d8f3dc"
)
lbl_titlu.pack(pady=(6, 2))

lbl_temp = tk.Label(
    frame_lcd, text="Temp: --.- °C", 
    font=("Courier", 20, "bold"), bg="#2b9348", fg="#ffffff"
)
lbl_temp.pack(anchor="w", padx=15)

lbl_umid = tk.Label(
    frame_lcd, text="Umid: --.- %", 
    font=("Courier", 20, "bold"), bg="#2b9348", fg="#ffffff"
)
lbl_umid.pack(anchor="w", padx=15)

lbl_status = tk.Label(
    frame_lcd, text="Conectare la USB0...", 
    font=("Courier", 9), bg="#2b9348", fg="#081c15"
)
lbl_status.pack(side="bottom", pady=2)

# --- CITIRE DATE DE LA ARDUINO IN FUNDAL ---
def citeste_arduino():
    while True:
        try:
            ser = serial.Serial(PORT_USB, VITEZA, timeout=3)
            time.sleep(2) # Asteapta reset-ul initial al Arduino
            lbl_status.config(text="Conectat | Tintă: 37.5°C")
            
            while True:
                linie = ser.readline().decode('utf-8', errors='ignore').strip()
                if "," in linie:
                    parti = linie.split(",")
                    if len(parti) == 2:
                        temp = parti[0].strip()
                        umid = parti[1].strip()
                        lbl_temp.config(text=f"Temp: {temp} °C")
                        lbl_umid.config(text=f"Umid: {umid} %")
                        
                        # Schimba culoarea fundalului daca temperatura iese din interval
                        try:
                            t_val = float(temp)
                            if t_val > 38.0:
                                frame_lcd.config(bg="#d00000") # Rosu - prea cald
                                for w in (lbl_titlu, lbl_temp, lbl_umid, lbl_status): w.config(bg="#d00000")
                            elif t_val < 37.0:
                                frame_lcd.config(bg="#0077b6") # Albastru - inca se incalzeste
                                for w in (lbl_titlu, lbl_temp, lbl_umid, lbl_status): w.config(bg="#0077b6")
                            else:
                                frame_lcd.config(bg="#2b9348") # Verde - temperatura ideala!
                                for w in (lbl_titlu, lbl_temp, lbl_umid, lbl_status): w.config(bg="#2b9348")
                        except ValueError:
                            pass
                elif linie == "EROARE_SENZOR":
                    lbl_status.config(text="EROARE SENZOR DHT22!")
        except Exception as e:
            lbl_status.config(text="Reconectare USB0...")
            time.sleep(3)

# Porneste citirea in fundal ca fereastra sa nu se blocheze
thread = threading.Thread(target=citeste_arduino, daemon=True)
thread.start()

root.mainloop()
