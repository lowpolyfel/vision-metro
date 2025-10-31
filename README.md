# 📏 vision-metro
Sistema de detección y medición automática de piezas mediante cámara (OpenCV + Tkinter)

---

## 🚀 Descripción general

**vision-metro** es una herramienta desarrollada en Python para realizar **detección, medición y trazabilidad de piezas** usando una cámara USB o CSI.

El sistema:
- Detecta contornos y objetos en tiempo real.
- Calcula medidas físicas (mm, cm o pulgadas).
- Permite calibrar fácilmente la escala mm/píxel:
  - **Modo fijo** → usa la última calibración guardada.
  - **Modo manual** → tú colocas un objeto conocido, marcas dos puntos y escribes su medida real.
  - **Modo automático (auto_pattern)** → preparado para futuras calibraciones automáticas con patrón fijo.

Diseñado para aplicaciones industriales ligeras, inspección de calidad y trazabilidad de producción con Raspberry Pi o Linux.

---

## 🧱 Estructura del proyecto

```
vision-metro/
├── main.py
├── config/
│   └── settings.py
├── camera/
│   └── webcam.py
├── processing/
│   ├── preprocess.py
│   ├── detect_objects.py
│   ├── measure.py
├── ui/
│   ├── dashboard.py
│   ├── calibration_popup.py
│   └── overlay.py
├── data/
│   └── calibration/
│       └── pixel_to_mm.json   # archivo generado automáticamente
└── requirements.txt
```

---

## ⚙️ Instalación

### 1️⃣ Clonar el repositorio o copiar el proyecto

```bash
git clone https://github.com/tuusuario/vision-metro.git
cd vision-metro
```

### 2️⃣ Crear entorno virtual (opcional pero recomendado)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3️⃣ Instalar dependencias

```bash
pip install -r requirements.txt
```

> En **Debian / Raspberry Pi**, también asegúrate de instalar Tkinter:
> ```bash
> sudo apt install python3-tk python3-opencv python3-pil
> ```

---

## 🎥 Uso

Ejecuta el sistema:

```bash
python3 main.py
```

### Controles principales:
- 📸 **Video en vivo** desde la cámara USB.
- ⚙️ **Menú “Unidad”**: selecciona mm / cm / in.
- 🧩 **Menú “Calibración”**:
  - `fixed` → usa escala guardada (por defecto).
  - `manual_input` → abre un popup para calibrar:
    1. Marca dos puntos en el objeto de referencia.
    2. Escribe su longitud real (y unidad).
    3. Guarda y aplica automáticamente.
  - `auto_pattern` → modo preparado para detectar patrones fijos (futuro).

---

## 📂 Archivos importantes

| Archivo | Función |
|----------|----------|
| `main.py` | Punto de entrada principal. |
| `ui/dashboard.py` | Interfaz principal con menús, video y calibración. |
| `ui/calibration_popup.py` | Popup de calibración manual. |
| `processing/` | Módulos de visión (detección, medición, etc.). |
| `data/calibration/pixel_to_mm.json` | Guarda la última calibración mm/píxel. |
| `config/settings.py` | Parámetros globales (cámara, procesamiento, etc.). |

---

## 🧪 Calibración manual (modo `manual_input`)

1. Coloca un objeto de longitud conocida (por ejemplo, una regla de 100 mm).
2. En el menú “Calibración”, selecciona **manual_input**.
3. Se abrirá una ventana:
   - Haz **clic** en dos extremos del objeto.
   - Escribe la distancia real y elige la **unidad** (mm, cm o in).
   - Presiona “Calibrar y Guardar”.
4. La app calculará automáticamente la escala (mm/px) y la aplicará.

---

## 💾 Datos y configuración

El factor de calibración se guarda en:
```
data/calibration/pixel_to_mm.json
```
Ejemplo:
```json
{
  "pixel_to_mm": 0.04632
}
```

Al iniciar, el sistema carga este valor y lo usa en modo `fixed`.

---

## 🧭 Futuras mejoras

- Implementación del modo `auto_pattern` (detección automática de patrón fijo).
- Registro histórico de calibraciones.
- Soporte multi-cámara.
- Exportación de mediciones a CSV.
- Interfaz táctil moderna (PyQt o Flet).

---

## 🧑‍💻 Autor

**Proyecto:** CODIGOS / vision-metro  
**Lenguaje:** Python 3.11  
**Dependencias:** OpenCV, Pillow, Tkinter  
**Compatibilidad:** Linux / Debian / Raspberry Pi

---

> 🔹 *Desarrollado para mejorar la trazabilidad y medición visual en procesos industriales.*

