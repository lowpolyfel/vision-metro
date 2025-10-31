"""
overlay.py
Dibuja bounding boxes, ID y dimensiones convertidas a la unidad elegida.
"""

import cv2
import numpy as np
from config import settings
from processing.measure import convert_dims


def draw_objects(frame, objects, unit="mm"):
    """
    Dibuja bounding boxes, IDs y dimensiones (en la unidad elegida).
    unit puede ser "mm", "cm", "in".
    """

    for obj in objects:
        # --- Bounding box ---
        if settings.USE_ROTATED_BBOX:
            rect = cv2.boxPoints(obj["rotated_rect"])
            rect = np.intp(rect)
            cv2.polylines(frame, [rect], isClosed=True, color=(0, 255, 0), thickness=2)
            text_x, text_y = rect[0][0], rect[0][1]
        else:
            (x, y, w, h) = obj["bbox"]
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )
            text_x, text_y = x, y - 5

        # --- ID ---
        if settings.DRAW_ID:
            _put_label(frame, f"ID {obj['id']}", text_x, text_y)

        # --- Dimensiones físicas ---
        if settings.DRAW_DIMS and "dims_mm" in obj:
            L_mm, W_mm = obj["dims_mm"]

            # convertimos según unidad seleccionada
            L_u, W_u, unit_label = convert_dims((L_mm, W_mm), unit)

            label_dims = f"{L_u:.2f}{unit_label} x {W_u:.2f}{unit_label}"

            # lo dibujamos debajo del ID
            _put_label(frame, label_dims, text_x, text_y + 15)

    return frame


def _put_label(frame, text, x, y):
    if y < 10:
        y = 10

    cv2.putText(
        frame,
        text,
        (int(x), int(y)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        1,
        cv2.LINE_AA
    )

