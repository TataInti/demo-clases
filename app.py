import sqlite3
import unicodedata
from contextlib import closing
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

CURSO = "Introducción a Python"
DB = Path(__file__).parent / "alumnos.db"

app = Flask(__name__)
app.secret_key = "clave-solo-para-desarrollo"  # necesaria para los mensajes flash


def conectar():
    return closing(sqlite3.connect(DB))


def crear_tabla():
    with conectar() as db, db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS alumnos (
                   id INTEGER PRIMARY KEY,
                   nombre TEXT NOT NULL,
                   email TEXT NOT NULL UNIQUE
               )"""
        )


def normalizar(texto):
    """Pasa a minúsculas y quita acentos, para que "jose" encuentre "José"."""
    descompuesto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


@app.route("/", methods=["GET", "POST"])
def inicio():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not nombre or not email:
            flash("Completá el nombre y el email.", "error")
        else:
            try:
                with conectar() as db, db:
                    db.execute(
                        "INSERT INTO alumnos (nombre, email) VALUES (?, ?)",
                        (nombre, email),
                    )
                flash(f"{nombre} quedó inscripto/a.", "ok")
            except sqlite3.IntegrityError:
                flash("Ese email ya está inscripto.", "error")

        # Redirigir evita que se reenvíe el formulario al recargar la página
        return redirect(url_for("inicio"))

    return render_template("index.html", curso=CURSO)


@app.route("/alumnos")
def lista_alumnos():
    filtro = request.args.get("q", "").strip()
    with conectar() as db:
        alumnos = db.execute("SELECT nombre, email FROM alumnos ORDER BY id").fetchall()

    if filtro:
        buscado = normalizar(filtro)
        alumnos = [
            (nombre, email)
            for nombre, email in alumnos
            if buscado in normalizar(nombre) or buscado in normalizar(email)
        ]

    return render_template("alumnos.html", curso=CURSO, alumnos=alumnos, filtro=filtro)


crear_tabla()

if __name__ == "__main__":
    # El puerto 5000 suele estar ocupado en macOS por AirPlay
    app.run(debug=True, port=5001)
