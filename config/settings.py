"""
settings.py
Configuraciones globales del sistema de visión.
"""

# --- Cámara ---
CAMERA_INDEX = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# --- Ventana / UI ---
WINDOW_NAME = "vision-metro :: live"

# --- Runtime ---
EXIT_KEY = "q"  # tecla histórica, en Tk usamos botón Salir

# --- Debug / Overlay ---
VERBOSE_INIT = True
DRAW_ID = True
DRAW_DIMS = True     # mostramos dimensiones físicas estimadas en overlay

# --- Procesamiento / Detección ---
BLUR_KERNEL_SIZE = 5
CANNY_THRESH_1 = 50
CANNY_THRESH_2 = 150
MORPH_KERNEL_SIZE = 3

MIN_CONTOUR_AREA = 80         # filtra mugre/polvo muy chico
MAX_CONTOUR_AREA = 500000     # evita que toda la mesa cuente como 1 blob
USE_ROTATED_BBOX = True       # usar minAreaRect para bounding box rotado

# --- Calibración ---
CALIBRATION_FILE = "data/calibration/pixel_to_mm.json"

# Valor de arranque si aún no hemos calibrado
DEFAULT_PIXEL_TO_MM = 0.05  # mm por pixel (placeholder; se reemplaza con calibración real)

