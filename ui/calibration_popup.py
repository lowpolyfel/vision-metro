"""
calibration_popup.py
Popup Tkinter para calibración 'manual_input'.

Flujo:
1. Se congela un frame y se muestra en un canvas.
2. El usuario hace click en dos puntos sobre ese frame (extremos del objeto patrón).
3. El usuario ingresa la distancia real entre esos dos puntos y selecciona la unidad (mm/cm/in).
4. Calculamos pixel_to_mm = distancia_real_en_mm / distancia_px.
5. Guardamos pixel_to_mm en disco y se lo mandamos al dashboard.
"""

import tkinter as tk
from PIL import Image, ImageTk
import math
import json
from config import settings
import cv2


def convert_to_mm(value, unit):
    """
    Convierte la distancia real ingresada por el usuario a mm.
    unit puede ser "mm", "cm", "in".
    """
    if unit == "mm":
        return value
    elif unit == "cm":
        return value * 10.0
    elif unit == "in":
        # 1 in = 25.4 mm
        return value * 25.4
    # fallback seguro
    return value


class CalibrationPopup:
    def __init__(self, parent, frame_bgr, on_calibrated_callback):
        """
        parent: root principal (Tk)
        frame_bgr: frame congelado (BGR de OpenCV)
        on_calibrated_callback(pixel_to_mm: float) -> None
        """
        self.parent = parent
        self.on_calibrated_callback = on_calibrated_callback

        # Estados internos
        self.points = []             # lista de puntos [(x1,y1),(x2,y2)]
        self.preview_shapes = []     # ids de dibujitos en el canvas
        self.dist_px = None          # distancia en pixeles entre los 2 clics
        self.pixel_to_mm = None      # resultado final mm/px

        # ===== Ventana popup =====
        self.top = tk.Toplevel(parent)
        self.top.title("Calibración manual (clic-clic + distancia real)")
        # hacemos modal-ish pero SIN bloquear teclas del Entry
        # (grab_set puede a veces robar foco raro en algunas distros)
        self.top.transient(parent)

        # ----- convertir frame BGR -> RGB -> ImageTk -----
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        self.pil_img = Image.fromarray(frame_rgb)
        self.tk_img = ImageTk.PhotoImage(image=self.pil_img)
        w, h = self.pil_img.size

        # ----- canvas con la imagen congelada -----
        self.canvas = tk.Canvas(self.top, width=w, height=h, bg="black", highlightthickness=1, highlightbackground="#444")
        self.canvas.pack(padx=10, pady=10)
        self.canvas_image_id = self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)

        # bind clicks
        # usamos bind con función wrapper que ya llama a _on_canvas_click
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # ----- instrucciones -----
        self.instruction_label = tk.Label(
            self.top,
            text=(
                "Paso 1: Haz CLICK en un extremo del objeto de referencia.\n"
                "Paso 2: Haz CLICK en el otro extremo del MISMO objeto.\n"
                "Paso 3: Ingresa cuánto mide esa distancia real."
            ),
            justify="left",
            anchor="w"
        )
        self.instruction_label.pack(fill="x", padx=10, pady=(0, 10))

        # ----- frame para distancia real + unidad -----
        dist_frame = tk.Frame(self.top)
        dist_frame.pack(fill="x", padx=10, pady=(0,10))

        tk.Label(dist_frame, text="Distancia real: ").pack(side="left")

        self.real_mm_var = tk.StringVar(value="")
        self.real_mm_entry = tk.Entry(dist_frame, textvariable=self.real_mm_var, width=10)
        self.real_mm_entry.pack(side="left")

        # menú desplegable de unidad
        tk.Label(dist_frame, text="Unidad: ").pack(side="left", padx=(10,0))
        self.unit_var = tk.StringVar(value="mm")
        unit_menu = tk.OptionMenu(dist_frame, self.unit_var, "mm", "cm", "in")
        unit_menu.pack(side="left")

        # nos aseguramos que el Entry agarre foco para que sí puedas escribir
        self.real_mm_entry.focus_set()

        # ----- botones Calibrar / Cancelar -----
        btn_frame = tk.Frame(self.top)
        btn_frame.pack(fill="x", padx=10, pady=(0,10))

        self.save_btn = tk.Button(
            btn_frame,
            text="Calibrar y Guardar",
            command=self._finalize,
            bg="#006400",
            fg="white"
        )
        self.save_btn.pack(side="left")

        self.cancel_btn = tk.Button(
            btn_frame,
            text="Cancelar",
            command=self._cancel,
            bg="#aa0000",
            fg="white"
        )
        self.cancel_btn.pack(side="right")

        # Nota: NO usamos grab_set aquí para no romper el foco del Entry en algunas configs.
        # Pero sí hacemos transient() para que flote y se quede arriba visualmente.

    def _on_canvas_click(self, event):
        """
        Guardar coordenada clickeada,
        dibujar marcador rojo,
        y si ya hay 2 puntos, dibujar línea verde y calcular distancia_px.
        Si haces más de 2 clics, se resetea.
        """
        x, y = event.x, event.y
        self.points.append((x, y))

        # dibujar punto rojo donde se hizo click
        r = 4
        dot_id = self.canvas.create_oval(
            x - r, y - r, x + r, y + r,
            outline="#ff0000",
            fill="#ff0000"
        )
        self.preview_shapes.append(dot_id)

        if len(self.points) == 2:
            (x1, y1), (x2, y2) = self.points
            line_id = self.canvas.create_line(
                x1, y1, x2, y2,
                fill="#00ff00",
                width=2
            )
            self.preview_shapes.append(line_id)

            # calcular distancia en pixeles
            self.dist_px = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            self.instruction_label.config(
                text=(
                    "Puntos listos.\n"
                    f"Distancia en pixeles: {self.dist_px:.2f} px\n"
                    "Ahora ingresa la distancia real y presiona Calibrar y Guardar."
                )
            )

        if len(self.points) > 2:
            # si clickean más veces, reseteamos
            for sid in self.preview_shapes:
                self.canvas.delete(sid)
            self.preview_shapes.clear()

            self.points = [(x, y)]
            self.dist_px = None

            # dibujar primer punto rojo nuevo
            dot_id = self.canvas.create_oval(
                x - r, y - r, x + r, y + r,
                outline="#ff0000",
                fill="#ff0000"
            )
            self.preview_shapes.append(dot_id)

            self.instruction_label.config(
                text=(
                    "Reinicio de medición.\n"
                    "Clic 1 = extremo A.\n"
                    "Clic 2 = extremo B.\n"
                    "Luego ingresa distancia real y calibra."
                )
            )

    def _finalize(self):
        """
        1. Validar que tengamos exactamente 2 puntos (dist_px).
        2. Leer distancia real y unidad.
        3. Convertir a mm.
        4. Calcular pixel_to_mm = mm_real / dist_px.
        5. Guardar en JSON global.
        6. Regresar el valor al dashboard.
        """
        # Validar que sí tenemos medición en pixeles
        if self.dist_px is None or self.dist_px <= 0:
            self.instruction_label.config(
                text="ERROR: Marca exactamente dos puntos antes de calibrar."
            )
            return

        # Leer la distancia real escrita por el usuario
        real_str = self.real_mm_var.get().strip()
        try:
            real_val = float(real_str)
        except ValueError:
            self.instruction_label.config(
                text="ERROR: Distancia real debe ser un número. Ejemplo: 100"
            )
            return

        if real_val <= 0:
            self.instruction_label.config(
                text="ERROR: Distancia real debe ser > 0."
            )
            return

        # Convertir a mm según la unidad seleccionada
        unidad_sel = self.unit_var.get()
        dist_real_mm = convert_to_mm(real_val, unidad_sel)

        # Calcular mm/px
        self.pixel_to_mm = dist_real_mm / self.dist_px  # mm por pixel

        # Guardar en archivo global de calibración
        data = {"pixel_to_mm": self.pixel_to_mm}
        try:
            with open(settings.CALIBRATION_FILE, "w") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            # Guardado falló en disco, pero igual seguimos en RAM
            self.instruction_label.config(
                text=(
                    f"WARNING: No pude guardar el archivo ({e}). "
                    "Se usará la nueva escala en esta sesión."
                )
            )

        # Avisar al dashboard (para actualizar escala en vivo)
        if self.on_calibrated_callback is not None:
            self.on_calibrated_callback(self.pixel_to_mm)

        # Cerrar popup
        self.top.destroy()

    def _cancel(self):
        # No devolvemos nada nuevo, el dashboard seguirá con la escala vieja
        self.top.destroy()

