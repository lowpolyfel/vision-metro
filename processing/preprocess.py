"""
preprocess.py
Funciones de preprocesamiento de imagen para detección.
- Pasar a gris
- Blur
- Borde / binarización
- Limpieza morfológica
"""

import cv2
import numpy as np
from config import settings


def preprocess_frame(frame_bgr):
    """
    Recibe frame en BGR (cv2 default).
    Devuelve:
        gray        -> imagen en escala de grises
        edge_mask   -> máscara binaria después de Canny + morfología
    """

    # 1. gris
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)

    # 2. blur para bajar ruido
    # ksize tiene que ser impar positivo
    k = settings.BLUR_KERNEL_SIZE
    if k < 1:
        k = 1
    if k % 2 == 0:
        k += 1  # forzamos impar
    blurred = cv2.GaussianBlur(gray, (k, k), 0)

    # 3. edges (Canny)
    edges = cv2.Canny(
        blurred,
        threshold1=settings.CANNY_THRESH_1,
        threshold2=settings.CANNY_THRESH_2
    )

    # 4. opcional: dilate + erode para cerrar huecos / engrosar bordes
    mk = settings.MORPH_KERNEL_SIZE
    if mk < 1:
        mk = 1
    kernel = np.ones((mk, mk), dtype="uint8")

    edges_morph = cv2.dilate(edges, kernel, iterations=1)
    edges_morph = cv2.erode(edges_morph, kernel, iterations=1)

    return gray, edges_morph

