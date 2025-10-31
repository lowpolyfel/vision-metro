"""
calibrate_camera.py
Calibración simple de escala pixel->mm.
USO (flujo manual):
1. Coloca una pieza / regla conocida sobre la mesa en la misma posición donde medirás.
2. Corre este script directamente: python3 camera/calibrate_camera.py
3. Se abrirá una ventana con la imagen congelada.
4. Haz click en dos puntos que estén exactamente a una distancia conocida en mm.
5. Te preguntará "cuantos mm reales hay entre esos dos puntos?"
6. Guardará ese factor en data/calibration/pixel_to_mm.json
"""

import json
import cv2
from config import settings
from camera.webcam import Webcam, WebcamError

CALIB_PATH = settings.CALIBRATION_FILE


def save_calibration(pixel_to_mm):
    data = {
        "pixel_to_mm": pixel_to_mm
    }
    with open(CALIB_PATH, "w") as f:
        json.dump(data, f, indent=4)
    print(f"[OK] Calibración guardada en {CALIB_PATH}: {pixel_to_mm} mm/px")


def load_calibration():
    try:
        with open(CALIB_PATH, "r") as f:
            data = json.load(f)
        return data.get("pixel_to_mm", None)
    except FileNotFoundError:
        return None


def main():
    # 1. tomar un frame de la cámara
    try:
        cam = Webcam()
    except WebcamError as e:
        print(f"[ERROR] {e}")
        return

    ok, frame = cam.read()
    cam.release()

    if not ok:
        print("[ERROR] No pude leer frame para calibrar.")
        return

    clone = frame.copy()
    pts = []

    def click_event(event, x, y, flags, param):
        nonlocal pts, clone, frame
        if event == cv2.EVENT_LBUTTONDOWN:
            pts.append((x, y))
            cv2.circle(clone, (x, y), 5, (0, 0, 255), -1)
            cv2.imshow("Calibracion", clone)

    print("Haz CLICK en dos puntos que estén a una distancia conocida (en mm).")
    print("Cierra la ventana cuando termines.")

    cv2.imshow("Calibracion", clone)
    cv2.setMouseCallback("Calibracion", click_event)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    if len(pts) != 2:
        print("[ERROR] Necesito exactamente 2 puntos.")
        return

    # distancia en pixeles
    (x1, y1), (x2, y2) = pts
    dist_px = ((x2 - x1)**2 + (y2 - y1)**2) ** 0.5
    print(f"Distancia medida en pixeles = {dist_px:.3f}px")

    # pedir distancia real en mm desde consola
    try:
        real_mm_str = input("¿Distancia real entre esos puntos (mm)? ")
        real_mm = float(real_mm_str)
    except ValueError:
        print("[ERROR] Valor no numérico.")
        return

    if dist_px <= 0:
        print("[ERROR] Distancia en pixeles inválida.")
        return

    pixel_to_mm = real_mm / dist_px  # mm por pixel
    print(f"1 pixel ≈ {pixel_to_mm:.6f} mm")

    save_calibration(pixel_to_mm)


if __name__ == "__main__":
    main()

