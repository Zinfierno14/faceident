import cv2
import os
import json

DB_PATH = "database/personas.json"
FACES_DIR = "faces_db"

def cargar_db():
    os.makedirs("database", exist_ok=True)
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            return json.load(f)
    return {}

def guardar_db(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

def registrar_persona():
    dni = input("Ingresa el DNI: ").strip()
    nombre = input("Ingresa el nombre completo: ").strip()

    ruta = f"{FACES_DIR}/{dni}"
    os.makedirs(ruta, exist_ok=True)

    cap = cv2.VideoCapture(0)
    print("\n📷 Cámara abierta. Presiona ESPACIO para capturar, Q para cancelar\n")

    capturado = False
    while True:
        ret, frame = cap.read()
        if not ret:
            print("No se pudo acceder a la cámara")
            break

        cv2.putText(frame, f"Registrando: {nombre}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        cv2.putText(frame, "ESPACIO=Capturar  Q=Cancelar", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.imshow("Registro de persona", frame)

        key = cv2.waitKey(1)
        if key == 32:  # ESPACIO
            foto_path = f"{ruta}/foto.jpg"
            cv2.imwrite(foto_path, frame)
            print(f"✅ Foto guardada en {foto_path}")
            capturado = True
            break
        elif key == ord('q'):
            print("❌ Registro cancelado")
            break

    cap.release()
    cv2.destroyAllWindows()

    if capturado:
        db = cargar_db()
        db[dni] = {"dni": dni, "nombre": nombre}
        guardar_db(db)
        print(f"✅ {nombre} registrado correctamente con DNI {dni}")

if __name__ == "__main__":
    registrar_persona()