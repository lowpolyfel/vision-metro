"""
detect_objects.py
Detecta contornos en la máscara binaria y genera bounding boxes.
"""

import cv2
from config import settings


def find_objects_from_mask(mask):
    """
    mask: imagen binaria (0/255) típica salida de Canny+morfología.
    return: lista de dicts con info de cada objeto detectado.
    """

    # cv2.findContours cambia leve entre versiones, pero este formato funciona en la mayoría:
    contours, _hier = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,        # solo contornos externos
        cv2.CHAIN_APPROX_SIMPLE
    )

    objects = []
    obj_id = 0

    for c in contours:
        area = cv2.contourArea(c)
        if area < settings.MIN_CONTOUR_AREA:
            # demasiado chico => probablemente ruido
            continue
        if area > settings.MAX_CONTOUR_AREA:
            # demasiado grande => probablemente la mesa entera o iluminación
            continue

        x, y, w, h = cv2.boundingRect(c)

        # minAreaRect nos da bounding box rotado
        rotated_rect = cv2.minAreaRect(c)
        # rotated_rect = ((cx, cy), (width, height), angle)

        obj_info = {
            "id": obj_id,
            "area": area,
            "bbox": (x, y, w, h),
            "rotated_rect": rotated_rect,
            "contour": c
        }
        objects.append(obj_info)
        obj_id += 1

    # Podríamos ordenar por área descendente o por posición Y. 
    # Por ahora lo dejamos como viene.
    return objects

