import cv2
import os
import json
from deepface import DeepFace
from api_peru import consultar_dni

FACES_DIR = "faces_db"

def reconocer():
    if not os.path.exists(FACES_DIR) or not os.listdir(FACES_DIR):
        print("❌ No hay personas registradas. Corre register.py primero.")
        return

    cap = cv2.VideoCapture(0)
    print("🎥 Sistema activo. Presiona Q para salir\n")

    resultado = None
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Analizar cada 40 frames para no saturar la CPU
        if frame_count % 40 == 0:
            try:
                matches = DeepFace.find(
                    img_path=frame,
                    db_path=FACES_DIR,
                    model_name="Facenet512",
                    enforce_detection=False,
                    silent=True
                )

                if matches and not matches[0].empty:
                    identity_path = matches[0]['identity'][0]
                    # Extraer DNI del path
                    dni = identity_path.replace("\\", "/").split("/")[-2]

                    # Consultar apiperu.dev
                    datos_api = consultar_dni(dni)

                    if datos_api:
                        resultado = datos_api
                    else:
                        # Si la API falla, usar nombre local
                        db_path = "database/personas.json"
                        if os.path.exists(db_path):
                            with open(db_path) as f:
                                db = json.load(f)
                            if dni in db:
                                resultado = {"nombre_completo": db[dni]["nombre"], "numero": dni}
                else:
                    resultado = None

            except Exception as e:
                pass

        # Dibujar resultado en pantalla
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (640, 110), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

        if resultado:
            nombre = resultado.get("nombre_completo", "Desconocido")
            dni_num = resultado.get("numero", "")
            apellido_p = resultado.get("apellido_paterno", "")
            apellido_m = resultado.get("apellido_materno", "")

            cv2.putText(frame, f"✅ IDENTIFICADO", (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.putText(frame, f"Nombre: {nombre}", (20, 65),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"DNI: {dni_num}", (20, 95),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "🔍 Buscando persona...", (20, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)

        cv2.imshow("FaceIdent - Sistema de Reconocimiento", frame)
        frame_count += 1

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    reconocer()