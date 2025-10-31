"""
dashboard.py
Interfaz Tkinter principal:
- Video en vivo desde la cámara
- Detección de piezas
- Medición física estimada
- Menú de unidad (mm/cm/in)
- Menú de calibración:
    - fixed: usa escala actual
    - manual_input: abre popup para calibrar con objeto de referencia
    - auto_pattern: placeholder futuro

Flujo manual_input:
 - Se congela el frame actual.
 - Abre CalibrationPopup.
 - El usuario marca dos puntos del objeto patrón.
 - Ingresa distancia real + unidad (mm/cm/in).
 - Se calcula nueva escala mm/px.
 - Se guarda.
 - Se aplica en vivo.
 - Se regresa a "fixed".
"""

import tkinter as tk
from PIL import Image, ImageTk
import json
import cv2

from camera.webcam import Webcam, WebcamError
from config import settings
from processing.preprocess import preprocess_frame
from processing.detect_objects import find_objects_from_mask
from processing.measure import annotate_measurements
from ui.overlay import draw_objects
from ui.calibration_popup import CalibrationPopup


def load_pixel_to_mm_from_file():
    """
    Intenta leer pixel_to_mm del archivo de calibración.
    Si no se puede, regresa None.
    """
    try:
        with open(settings.CALIBRATION_FILE, "r") as f:
            data = json.load(f)
            val = data.get("pixel_to_mm", None)
            if val is not None:
                return float(val)
    except FileNotFoundError:
        pass
    except (ValueError, json.JSONDecodeError):
        pass
    return None


class VisionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("vision-metro :: live (Tkinter)")

        # ---------- estado interno ----------
        # unidad seleccionada para mostrar medidas
        self.current_unit_var = tk.StringVar(value="mm")          # "mm", "cm", "in"
        # modo de calibración
        self.calibration_mode_var = tk.StringVar(value="fixed")   # "fixed", "manual_input", "auto_pattern"

        # escala mm/px inicial
        loaded_scale = load_pixel_to_mm_from_file()
        if loaded_scale is not None:
            self.pixel_to_mm = loaded_scale
        else:
            self.pixel_to_mm = settings.DEFAULT_PIXEL_TO_MM

        # bandera para evitar popups múltiples
        self.is_manual_popup_open = False

        # ---------- UI principal ----------
        # video en vivo
        self.video_label = tk.Label(self.root)
        self.video_label.pack(padx=10, pady=10)

        # barra inferior con controles
        controls_frame = tk.Frame(self.root)
        controls_frame.pack(fill="x", padx=10, pady=5)

        # selector de unidad
        unit_label = tk.Label(controls_frame, text="Unidad:")
        unit_label.pack(side="left")

        unit_menu = tk.OptionMenu(
            controls_frame,
            self.current_unit_var,
            "mm", "cm", "in"
        )
        unit_menu.pack(side="left", padx=5)

        # selector de calibración
        calib_label = tk.Label(controls_frame, text="Calibración:")
        calib_label.pack(side="left", padx=(15, 0))

        calib_menu = tk.OptionMenu(
            controls_frame,
            self.calibration_mode_var,
            "fixed",
            "manual_input",
            "auto_pattern"
        )
        calib_menu.pack(side="left", padx=5)

        # barra de estado
        self.status_label = tk.Label(
            controls_frame,
            text="Inicializando cámara...",
            anchor="w"
        )
        self.status_label.pack(side="left", expand=True, fill="x", padx=10)

        # botón salir
        exit_btn = tk.Button(
            controls_frame,
            text="Salir",
            command=self.on_exit,
            bg="#aa0000",
            fg="white"
        )
        exit_btn.pack(side="right")

        # ---------- cámara ----------
        try:
            self.cam = Webcam()
            w, h = self.cam.get_resolution()
            self.status_label.config(
                text=f"Cámara OK {w}x{h} | escala ~{self.pixel_to_mm:.4f} mm/px"
            )
        except WebcamError as e:
            self.cam = None
            self.status_label.config(text=f"ERROR cámara: {e}")
            return

        # mantener referencia de la imagen actual de Tk (para que no se libere)
        self._tk_frame_ref = None

        # arrancar loop principal
        self.update_loop()

    def _open_manual_input_popup(self, frozen_frame_bgr):
        """
        Lanza el popup de calibración manual_input si no hay uno abierto.
        """
        if self.is_manual_popup_open:
            return

        self.is_manual_popup_open = True

        def _on_done(new_pixel_to_mm):
            """
            Callback que recibe el valor mm/px desde el popup.
            """
            if new_pixel_to_mm is not None and new_pixel_to_mm > 0:
                self.pixel_to_mm = new_pixel_to_mm
                self.status_label.config(
                    text=(
                        f"Calibración aplicada: {self.pixel_to_mm:.4f} mm/px "
                        "| modo fijo activo"
                    )
                )
            else:
                self.status_label.config(
                    text="Calibración cancelada / inválida. Se mantiene escala anterior."
                )

            # regresar a fixed
            self.calibration_mode_var.set("fixed")
            self.is_manual_popup_open = False

        CalibrationPopup(
            parent=self.root,
            frame_bgr=frozen_frame_bgr,
            on_calibrated_callback=_on_done
        )

    def _try_auto_pattern_calibration(self, frame_bgr):
        """
        placeholder para modo 'auto_pattern'.
        De momento no cambia self.pixel_to_mm, solo avisa.
        """
        self.status_label.config(
            text=(
                "auto_pattern seleccionado. "
                "Calibración automática aún no implementada. "
                "Usando escala previa."
            )
        )

    def update_loop(self):
        # 1. checar cámara
        if self.cam is None:
            self.root.after(500, self.update_loop)
            return

        # 2. leer frame
        ok, frame_bgr = self.cam.read()
        if not ok:
            self.status_label.config(text="WARN: no se pudo leer frame de la cámara.")
            self.root.after(100, self.update_loop)
            return

        # 3. manejar modo de calibración actual
        mode = self.calibration_mode_var.get()

        if mode == "fixed":
            # modo normal: no recalibramos
            pass

        elif mode == "manual_input":
            # abrir popup UNA VEZ con frame congelado
            if not self.is_manual_popup_open:
                self._open_manual_input_popup(frame_bgr.copy())
            # seguimos mostrando video con la escala actual
            # la escala se actualizará cuando se cierre el popup

        elif mode == "auto_pattern":
            # todavía no calibramos automático,
            # pero podemos llamar el placeholder para dar feedback en la barra de estado
            self._try_auto_pattern_calibration(frame_bgr)

        # 4. procesamiento de imagen
        gray, mask = preprocess_frame(frame_bgr)
        objects = find_objects_from_mask(mask)
        annotate_measurements(objects, self.pixel_to_mm)

        # 5. overlay con bounding boxes y dimensiones (en mm/cm/in según el menú)
        annotated = frame_bgr.copy()
        draw_objects(
            annotated,
            objects,
            unit=self.current_unit_var.get()
        )

        # 6. mostrar frame anotado en Tkinter
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(annotated_rgb)
        tk_img = ImageTk.PhotoImage(image=pil_img)

        self.video_label.configure(image=tk_img)
        self._tk_frame_ref = tk_img  # evita que el GC destruya la imagen

        # 7. actualizar barra de estado
        self.status_label.config(
            text=(
                f"Objetos: {len(objects)} | "
                f"escala {self.pixel_to_mm:.4f} mm/px | "
                f"unidad {self.current_unit_var.get()} | "
                f"calib {self.calibration_mode_var.get()} | "
                f"MIN_AREA={settings.MIN_CONTOUR_AREA}"
            )
        )

        # 8. loop continuo (~33fps aprox)
        self.root.after(30, self.update_loop)

    def on_exit(self):
        if self.cam is not None:
            self.cam.release()
            self.cam = None
        self.root.destroy()

