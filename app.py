"""
Aplicación Flask simple - esqueleto base.
"""
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = "cambiar-en-produccion"

# Lista de tareas en memoria: cada una es {'id': ..., 'texto': ..., 'hecho': ...}
tareas = []
_next_id = 1


def _obtener_siguiente_id():
    global _next_id
    n = _next_id
    _next_id += 1
    return n


@app.route("/")
def index():
    """Página principal: lista de tareas y formulario para añadir."""
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["POST"])
def agregar():
    """Procesar el formulario de nueva tarea y redirigir a /."""
    texto = (request.form.get("tarea") or "").strip()
    if texto:
        tareas.append({
            "id": _obtener_siguiente_id(),
            "texto": texto,
            "hecho": False,
        })
    return redirect(url_for("index"))


@app.route("/completar/<int:id>")
def completar(id):
    """Marcar la tarea con el id dado como completada y redirigir a /."""
    for t in tareas:
        if t["id"] == id:
            t["hecho"] = True
            break
    return redirect(url_for("index"))


@app.route("/saludo/<nombre>")
def saludo(nombre):
    """Ruta de ejemplo con parámetro."""
    return render_template("saludo.html", nombre=nombre)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
