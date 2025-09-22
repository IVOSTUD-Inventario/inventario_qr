from flask import Flask, request, render_template_string
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)

MOVIMIENTOS_CSV = "movimientos.csv"
INVENTARIO_CSV = "inventario.csv"

# Crear CSV de movimientos si no existe
if not os.path.exists(MOVIMIENTOS_CSV):
    pd.DataFrame(columns=["Timestamp", "ProductoID", "Nombre", "Movimiento", "Usuario", "Cantidad"]).to_csv(MOVIMIENTOS_CSV, index=False)

USUARIOS = ["Brandon L.", "Alejandro P.", "Sandra L.", "Juan M.", "Alejandro G."]  # Lista de compañeros

@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    df_inv = pd.read_csv(INVENTARIO_CSV) if os.path.exists(INVENTARIO_CSV) else pd.DataFrame(columns=["ID","Nombre","Cantidad"])

    if request.method == "POST":
        producto_id = request.form.get("producto_id")
        nombre = request.form.get("nombre")
        tipo_mov = request.form.get("movimiento")
        usuario = request.form.get("usuario")
        cantidad = int(request.form.get("cantidad", 1))

        if not producto_id or not tipo_mov or not usuario or cantidad < 1:
            return "❌ Faltan datos o cantidad inválida", 400

        # Registrar movimiento
        df_mov = pd.read_csv(MOVIMIENTOS_CSV)
        nuevo = {"Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                 "ProductoID": producto_id,
                 "Nombre": nombre,
                 "Movimiento": tipo_mov,
                 "Usuario": usuario,
                 "Cantidad": cantidad}
        df_mov = pd.concat([df_mov, pd.DataFrame([nuevo])], ignore_index=True)
        df_mov.to_csv(MOVIMIENTOS_CSV, index=False)

        # Actualizar inventario
        if producto_id and int(producto_id) in df_inv["ID"].values:
            idx = df_inv.index[df_inv["ID"] == int(producto_id)][0]
            df_inv.at[idx, "Cantidad"] += cantidad if tipo_mov == "entrada" else -cantidad
            df_inv.to_csv(INVENTARIO_CSV, index=False)

        return f"<h2 style='color:green'>✅ {cantidad} unidades de {nombre} registradas como '{tipo_mov}' por {usuario}</h2>"

    producto_id = request.args.get("producto_id")
    nombre = "Desconocido"
    if producto_id and int(producto_id) in df_inv["ID"].values:
        nombre = df_inv.loc[df_inv["ID"] == int(producto_id), "Nombre"].values[0]

    html_form = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Registrar Movimiento</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body { font-family: Arial; background: #f2f2f2; padding: 20px; }
            .container { background: white; padding: 20px; border-radius: 10px; max-width: 400px; margin: auto; box-shadow: 0 2px 8px rgba(0,0,0,0.2);}
            h1 { text-align:center; color:#333;}
            select, input, button { width:100%; padding:10px; margin-top:10px; border-radius:5px; border:1px solid #ccc; font-size:16px;}
            button { background:#4CAF50; color:white; border:none; cursor:pointer;}
            button:hover {background:#45a049;}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>{{nombre}}</h1>
            <form method="post">
                <input type="hidden" name="producto_id" value="{{producto_id}}">
                <input type="hidden" name="nombre" value="{{nombre}}">
                <label>Movimiento:</label>
                <select name="movimiento">
                    <option value="entrada">Entrada</option>
                    <option value="salida">Salida</option>
                </select>
                <label>Cantidad:</label>
                <input type="number" name="cantidad" value="1" min="1" required>
                <label>Usuario:</label>
                <select name="usuario" required>
                    {% for u in usuarios %}
                    <option value="{{u}}">{{u}}</option>
                    {% endfor %}
                </select>
                <button type="submit">Registrar</button>
            </form>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_form, nombre=nombre, producto_id=producto_id, usuarios=USUARIOS)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
