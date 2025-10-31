"""
measure.py
Convierte contornos detectados en dimensiones físicas aproximadas
y soporta conversión de unidades para despliegue.
"""

from processing.geometry_utils import rect_size_mm


def annotate_measurements(objects, pixel_to_mm):
    """
    Para cada objeto agrega:
        obj["dims_mm"] = (long_mm, ancho_mm)
    donde long_mm >= ancho_mm
    """
    if pixel_to_mm is None:
        return objects

    for obj in objects:
        rotated_rect = obj["rotated_rect"]
        long_mm, ancho_mm = rect_size_mm(rotated_rect, pixel_to_mm)
        obj["dims_mm"] = (long_mm, ancho_mm)

    return objects


def convert_dims(dims_mm, unit):
    """
    dims_mm: tupla (L_mm, W_mm)
    unit: "mm", "cm", "in"

    return: (L_unit, W_unit, unit_label_string)
    """
    (L_mm, W_mm) = dims_mm

    if unit == "mm":
        return (L_mm, W_mm, "mm")

    elif unit == "cm":
        L_cm = L_mm / 10.0
        W_cm = W_mm / 10.0
        return (L_cm, W_cm, "cm")

    elif unit == "in":
        # 1 inch = 25.4 mm
        inch_factor = 25.4
        L_in = L_mm / inch_factor
        W_in = W_mm / inch_factor
        return (L_in, W_in, "in")

    # fallback seguro
    return (L_mm, W_mm, "mm")

