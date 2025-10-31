"""
webcam.py
Manejo de la webcam usando OpenCV.
"""

import cv2
from config import settings


class WebcamError(Exception):
    """Errores relacionados con la webcam."""
    pass


class Webcam:
    def __init__(self, index=None, width=None, height=None):
        """
        Inicializa la cámara pero no lee frames todavía.
        Intenta configurar la resolución.
        """
        cam_index = settings.CAMERA_INDEX if index is None else index
        self.cap = cv2.VideoCapture(cam_index)

        if not self.cap.isOpened():
            raise WebcamError(f"No se pudo abrir la cámara en el índice {cam_index}")

        # Set resolution si se dió o si hay default en settings
        w = settings.FRAME_WIDTH if width is None else width
        h = settings.FRAME_HEIGHT if height is None else height

        # Intentamos configurar la resolución. Algunas cámaras no respetan esto.
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)

    def read(self):
        """
        Lee un frame de la cámara.
        Regresa (ok, frame). ok=False si falló.
        """
        ok, frame = self.cap.read()
        return ok, frame

    def release(self):
        """
        Libera la cámara. LLAMAR SIEMPRE antes de salir del programa.
        """
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def get_resolution(self):
        """
        Regresa la resolución actual que está dando la cámara realmente.
        (Puede no coincidir exactamente con lo que pedimos.)
        """
        if self.cap is None:
            return None, None
        w_actual = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h_actual = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return w_actual, h_actual

