import pandas as pd
import qrcode
import os

# URL pública que dará Railway (ejemplo)
URL_BASE = "https://tu-proyecto.up.railway.app/registrar"

# Leer inventario
archivo_csv = "inventario.csv"
df = pd.read_csv(archivo_csv)

# Carpeta para QR
if not os.path.exists("qrs"):
    os.makedirs("qrs")

for idx, row in df.iterrows():
    producto_id = row["ID"]
    nombre = row["Nombre"]
    # Generar URL con parámetros
    url = f"{URL_BASE}?producto_id={producto_id}&nombre={nombre.replace(' ', '%20')}"
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    # Guardar QR
    filename = f"qrs/{producto_id}_{nombre}.png"
    img.save(filename)
    print(f"QR generado: {filename}")
