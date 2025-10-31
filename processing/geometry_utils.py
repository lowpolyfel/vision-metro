"""
geometry_utils.py
Funciones geométricas de soporte.
"""

import math
import cv2
import numpy as np


def get_box_points(rotated_rect):
    """
    rotated_rect viene de cv2.minAreaRect(contour)
    Regresa np.array shape (4,2) con esquinas en orden.
    """
    box = cv2.boxPoints(rotated_rect)
    box = np.array(box, dtype="float32")
    return box


def pairwise_dist(a, b):
    """
    Distancia Euclidiana entre dos puntos (x1,y1) y (x2,y2).
    """
    (x1, y1) = a
    (x2, y2) = b
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def rect_size_mm(rotated_rect, pixel_to_mm):
    """
    A partir de un minAreaRect y la escala pixel->mm,
    regresa (long_mm, ancho_mm) ordenados de mayor a menor.

    rotated_rect = ((cx,cy), (w_px,h_px), angle_deg)
    """

    # OpenCV ya te da w_px, h_px directamente en rotated_rect[1]
    (_, _), (w_px, h_px), _ = rotated_rect

    # convertimos a mm
    w_mm = w_px * pixel_to_mm
    h_mm = h_px * pixel_to_mm

    # ordenamos largo primero
    if w_mm >= h_mm:
        return (w_mm, h_mm)
    else:
        return (h_mm, w_mm)

