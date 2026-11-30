from functools import wraps
from flask import Flask, request, session, redirect, render_template, make_response
from flask_bcrypt import Bcrypt
import mysql.connector

# Importación de modelos
from models.animal import obtener_animales, actualizar_animal
from models.adopcion import obtener_adopciones, actualizar_adopcion
from models.control_medico import obtener_controles, actualizar_control
from models.especie import obtener_especies, actualizar_especie
from models.rescatista import obtener_rescatistas, actualizar_rescatista
import os
from flask import Flask, render_template, request, redirect, url_for, session



app = Flask(__name__, template_folder='view', static_folder='view/static')
app.secret_key = 'clave_secreta_refugio_exotico'
bcrypt = Bcrypt(app)


def conectar_bd():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='TU_PASSWORD_MYSQL',  # Pon aquí la contraseña de tu MySQL Workbench
        database='refugio_exotico_db',
    )



@app.after_request
def agregar_headers_sin_cache(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


def login_requerido(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if 'usuario_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorada


def solo_admin(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if 'usuario_id' not in session:
            return redirect('/login')
        if session.get('rol') not in ('administrador', 'admin'):
            return redirect('/cliente')
        return f(*args, **kwargs)
    return decorada

import os


def obtener_imagen_animal(idanimal):
    carpeta_img = os.path.join(app.root_path, "view", "static", "img")
    for ext in ("jpg", "jpeg", "png", "webp", "JPG", "JPEG", "PNG", "WEBP"):
        nombre_archivo = f"{idanimal}.{ext}"
        if os.path.isfile(os.path.join(carpeta_img, nombre_archivo)):
            return f"img/{nombre_archivo}"
    return None


@app.route('/')
def inicio():
    if 'usuario_id' in session:
        if session.get('rol') in ('administrador', 'admin'):
            return redirect('/admin')
        return redirect('/cliente')
    return redirect('/login')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['username'].strip()
        password = request.form['password']

        conexion = conectar_bd()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, nombre, correo, password_hash, rol, activo FROM usuarios WHERE correo = %s OR nombre = %s",
            (usuario, usuario),
        )
        registro = cursor.fetchone()
        cursor.close()
        conexion.close()

        password_valido = False
        if registro and registro['activo'] == 1 and registro.get('password_hash'):
            try:
                password_valido = bcrypt.check_password_hash(registro['password_hash'], password)
            except ValueError:
                password_valido = False

        if password_valido:
            session.clear()
            session['usuario_id'] = registro['id']
            session['nombre'] = registro['nombre']
            session['rol'] = registro['rol']

            if registro['rol'] in ('administrador', 'admin'):
                return redirect('/admin')
            return redirect('/cliente')

        return 'Usuario o contraseña incorrectos', 401

    return render_template('login.html')


@app.route('/admin', methods=['GET', 'POST'])
@solo_admin
def panel_admin():
    tabla_actual = request.args.get('tabla', 'animales')
    mensaje = None
    conexion = conectar_bd()

    if request.method == 'POST':
        accion_tabla = request.form.get('accion_tabla')

        if accion_tabla == 'animales':
            actualizar_animal(
                conexion,
                request.form['idanimal'],
                request.form['nombre'],
                request.form['idespecie'],
                request.form['idrescatista'],
                request.form['edad_estimada_meses'],
                request.form['estado_salud'],
            )
            tabla_actual = 'animales'
            mensaje = f"Animal #{request.form['idanimal']} actualizado con éxito."

        elif accion_tabla == 'adopciones':
            actualizar_adopcion(
                conexion,
                request.form['idadopcion'],
                request.form['idanimal'],
                request.form['nombre_adoptante'],
                request.form['fecha_adopcion'],
                request.form['costo_cuota'],
            )
            tabla_actual = 'adopciones'
            mensaje = f"Adopción #{request.form['idadopcion']} actualizada con éxito."

        elif accion_tabla == 'controles_medicos':
            actualizar_control(
                conexion,
                request.form['idcontrol'],
                request.form['idanimal'],
                request.form['fecha_revision'],
                request.form['veterinario'],
                request.form['diagnostico'],
            )
            tabla_actual = 'controles_medicos'
            mensaje = f"Control médico #{request.form['idcontrol']} actualizado con éxito."

        elif accion_tabla == 'especies':
            actualizar_especie(
                conexion,
                request.form['idespecie'],
                request.form['nombre_comun'],
                request.form['nombre_cientifico'],
                request.form['tipo_dieta'],
            )
            tabla_actual = 'especies'
            mensaje = f"Especie #{request.form['idespecie']} actualizada con éxito."

        elif accion_tabla == 'rescatistas':
            actualizar_rescatista(
                conexion,
                request.form['idrescatista'],
                request.form['nombre'],
                request.form['especialidad'],
                request.form['telefono'],
            )
            tabla_actual = 'rescatistas'
            mensaje = f"Rescatista #{request.form['idrescatista']} actualizado con éxito."

    datos = {
        'animales': obtener_animales(conexion),
        'adopciones': obtener_adopciones(conexion),
        'controles_medicos': obtener_controles(conexion),
        'especies': obtener_especies(conexion),
        'rescatistas': obtener_rescatistas(conexion),
    }
    conexion.close()

    return render_template(
        'admin.html',
        usuario_id=session['usuario_id'],
        nombre=session.get('nombre', ''),
        rol=session['rol'],
        tabla_actual=tabla_actual,
        datos=datos,
        mensaje=mensaje,
    )


@app.route('/cliente')
@login_requerido
def panel_cliente():
    conexion = conectar_bd()
    lista_animales = obtener_animales(conexion)
    conexion.close()

    return render_template(
        'cliente.html',
        usuario_id=session['usuario_id'],
        nombre=session.get('nombre', ''),
        rol=session['rol'],
        animales=lista_animales,
        animales_adoptados=session.get('animales_adoptados', []),
    )


@app.route('/adoptar/<int:idanimal>', methods=['GET', 'POST'])
@login_requerido
def requisitos_adopcion(idanimal):
    conexion = conectar_bd()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT
            a.idanimal,
            a.nombre,
            a.idespecie,
            COALESCE(e.nombre_comun, 'Sin especie') AS nombre_especie,
            a.idrescatista,
            a.edad_estimada_meses,
            a.estado_salud
        FROM animales a
        LEFT JOIN especies e ON a.idespecie = e.idespecie
        WHERE a.idanimal = %s
        """,
        (idanimal,),
    )
    animal = cursor.fetchone()
    cursor.close()
    conexion.close()

    if not animal:
        return "Animal no encontrado", 404

    imagen_relativa = obtener_imagen_animal(idanimal)

    adoptados = session.get('animales_adoptados', [])
    mensaje_confirmacion = None

    if request.method == 'POST':
        if idanimal not in adoptados:
            adoptados.append(idanimal)
            session['animales_adoptados'] = adoptados
            session.modified = True
        mensaje_confirmacion = (
            f"Has confirmado la adopción de {animal['nombre']}. "
            "Este animal ahora está bloqueado y marcado como no disponible."
        )

    esta_adoptado = idanimal in adoptados

    requisitos = [
        "Ser mayor de edad y contar con identificación oficial vigente.",
        "Contar con un espacio seguro, adecuado y limpio para la especie exótica.",
        "Comprometerse a brindar alimentación especializada y seguimiento veterinario periódico.",
        "Aceptar una visita de verificación o entrevista previa con el equipo del refugio.",
        "Firmar la carta compromiso de tenencia responsable y no reventa ni abandono.",
    ]

    return render_template(
        'requisitos_adopcion.html',
        usuario_id=session['usuario_id'],
        nombre=session.get('nombre', ''),
        rol=session['rol'],
        animal=animal,
        imagen_animal=imagen_relativa,
        requisitos=requisitos,
        esta_adoptado=esta_adoptado,
        mensaje_confirmacion=mensaje_confirmacion,
    )


@app.route('/logout')
def logout():
    session.clear()
    resp = make_response(redirect('/login'))
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return resp



import os
from flask import send_from_directory


@app.route('/media/img/<path:filename>')
def media_img(filename):
    carpeta_img = os.path.join(app.root_path, 'view', 'static', 'img')
    return send_from_directory(carpeta_img, filename)

if __name__ == '__main__':
    app.run(debug=True)

