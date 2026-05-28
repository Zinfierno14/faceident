from flask import Flask, render_template, request, jsonify, Response
import cv2
import os
import json
import base64
import numpy as np
from PIL import Image
import io
from deepface import DeepFace
from api_peru import consultar_dni

app = Flask(__name__)

FACES_DIR = "faces_db"
DB_PATH = "database/personas.json"

def cargar_db():
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            return json.load(f)
    return {}

def guardar_db(db):
    os.makedirs("database", exist_ok=True)
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

def analizar_imagen(img_array):
    """Analiza una imagen y retorna datos de la persona"""
    try:
        matches = DeepFace.find(
            img_path=img_array,
            db_path=FACES_DIR,
            model_name="Facenet512",
            enforce_detection=False,
            silent=True
        )
        if matches and not matches[0].empty:
            identity_path = matches[0]['identity'][0]
            dni = identity_path.replace("\\", "/").split("/")[-2]
            datos = consultar_dni(dni)
            if datos:
                return {"success": True, "datos": datos, "dni": dni}
            else:
                db = cargar_db()
                if dni in db:
                    return {"success": True, "datos": {"nombre_completo": db[dni]["nombre"], "numero": dni}, "dni": dni}
        return {"success": False, "mensaje": "Persona no encontrada"}
    except Exception as e:
        return {"success": False, "mensaje": str(e)}

# ── RUTAS ──────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/registro")
def registro():
    return render_template("register.html")

@app.route("/api/registrar", methods=["POST"])
def api_registrar():
    data = request.json
    dni = data.get("dni", "").strip()
    nombre = data.get("nombre", "").strip()
    foto_b64 = data.get("foto", "")

    if not dni or not nombre or not foto_b64:
        return jsonify({"success": False, "mensaje": "Faltan datos"})

    try:
        img_data = base64.b64decode(foto_b64.split(",")[1])
        img = Image.open(io.BytesIO(img_data))
        ruta = f"{FACES_DIR}/{dni}"
        os.makedirs(ruta, exist_ok=True)
        img.save(f"{ruta}/foto.jpg")

        db = cargar_db()
        db[dni] = {"dni": dni, "nombre": nombre}
        guardar_db(db)

        return jsonify({"success": True, "mensaje": f"{nombre} registrado correctamente"})
    except Exception as e:
        return jsonify({"success": False, "mensaje": str(e)})

@app.route("/api/analizar-foto", methods=["POST"])
def api_analizar_foto():
    if "foto" not in request.files:
        return jsonify({"success": False, "mensaje": "No se envió foto"})

    file = request.files["foto"]
    img = Image.open(file.stream).convert("RGB")
    img_array = np.array(img)

    resultado = analizar_imagen(img_array)
    return jsonify(resultado)

@app.route("/api/personas", methods=["GET"])
def api_personas():
    db = cargar_db()
    return jsonify({"success": True, "personas": list(db.values())})

if __name__ == "__main__":
    os.makedirs(FACES_DIR, exist_ok=True)
    os.makedirs("database", exist_ok=True)
    app.run(debug=True, port=5000)