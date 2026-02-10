"""Aplicación Flask simple con persistencia básica en JSON."""
import json
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = "cambiar-en-produccion"

# Lista de tareas en memoria: cada una es {'id': ..., 'texto': ..., 'hecho': ...}
tareas = []
_next_id = 1
DATA_FILE = Path("tareas.json")


def _obtener_siguiente_id():
    global _next_id
    n = _next_id
    _next_id += 1
    return n

def guardar_datos():
    """Persistir el estado actual en disco para sobrevivir reinicios."""
    payload = {
        "siguiente_id": _next_id,
        "tareas": tareas,
    }
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def cargar_datos():
    """Intentar restaurar tareas previamente guardadas."""
    global tareas, _next_id
    if not DATA_FILE.exists():
        return
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tareas = data.get("tareas", [])
    _next_id = data.get("siguiente_id", 1)


def agregar_tarea(texto):
    """Crear una nueva tarea en memoria y guardarla en disco."""
    nueva_tarea = {
        "id": _obtener_siguiente_id(),
        "texto": texto,
        "hecho": False,
    }
    tareas.append(nueva_tarea)
    guardar_datos()
    return nueva_tarea


def completar_tarea(task_id):
    """Marcar la tarea como hecha, si existe, y persistir el cambio."""
    actualizado = False
    for t in tareas:
        if t["id"] == task_id:
            t["hecho"] = True
            actualizado = True
            break
    if actualizado:
        guardar_datos()
    return actualizado


def eliminar_tarea(task_id):
    """Eliminar la tarea indicada del listado y guardar."""
    global tareas
    cantidad_original = len(tareas)
    tareas = [t for t in tareas if t["id"] != task_id]
    if len(tareas) != cantidad_original:
        guardar_datos()
        return True
    return False


cargar_datos()


@app.route("/")
def index():
    """Página principal: lista de tareas y formulario para añadir."""
    tareas_ordenadas = sorted(tareas, key=lambda t: t['id'])
    return render_template("index.html", tareas=tareas_ordenadas)

@app.route("/agregar", methods=["POST"])
def agregar():
    """Procesar el formulario de nueva tarea y redirigir a /."""
    texto = (request.form.get("tarea") or "").strip()
    if texto:
        agregar_tarea(texto)
    return redirect(url_for("index"))


@app.route("/completar/<int:id>")
def completar(id):
    """Marcar la tarea con el id dado como completada y redirigir a /."""
    completar_tarea(id)
    return redirect(url_for("index"))


@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    """Eliminar la tarea indicada y redirigir a la lista."""
    eliminar_tarea(id)
    return redirect(url_for("index"))


@app.route("/saludo/<nombre>")
def saludo(nombre):
    return render_template("saludo.html", nombre=nombre)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
