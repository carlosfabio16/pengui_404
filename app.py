from flask import Flask, render_template, request, redirect, url_for, flash
import models
import os
from werkzeug.utils import secure_filename
from flask import jsonify

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

models.init_db()

# Rutas Principales
@app.route('/')
def index():
    return render_template('index.html')

# Ruta de ofrecer servicios (página intermedia)
@app.route('/ofrecer_servicio.html')
def ofrecer_servicio():
    return render_template('ofrecer_servicio.html')

# Ruta de REGISTRO de nuevos proveedores
@app.route('/registro.html', methods=['GET', 'POST'])
def registro():

    ciudades = models.get_ciudades()
    servicios = models.get_servicios()

    if request.method == 'POST':

        cedula = request.form['cedula']
        nombres = request.form['nombres']
        apellidos = request.form['apellidos']
        telefono = request.form['telefono']
        descripcion = request.form['descripcion']

        # --- LÓGICA PARA "AGREGAR NUEVO" ---
        ciudad = request.form['ciudad']
        if ciudad == 'nueva':
            ciudad = request.form['nueva_ciudad'].strip()

        servicio = request.form['servicio']
        if servicio == 'nuevo':
            servicio = request.form['nuevo_servicio'].strip()

        # 2. Verificar si la cédula ya existe
        existing_person = models.get_persona_by_cedula(cedula)
        if existing_person:
            flash('Esta cédula ya está registrada', 'error')

            return render_template('registro.html', ciudades=ciudades, servicios=servicios)
        from flask import jsonify
    
        # 3. --- Manejo de la foto ---
        foto = request.files['foto']
        foto_filename = 'default.png' # Usar una foto por defecto si no suben nada
        
        if foto and foto.filename != '':

            foto_filename = secure_filename(foto.filename)

            ruta_guardado = os.path.join(app.config['UPLOAD_FOLDER'], foto_filename)

            foto.save(ruta_guardado)

        try:

            models.add_personas(cedula, nombres, apellidos, telefono, servicio, ciudad, descripcion, foto_filename)
            return redirect(url_for('registro_exitoso'))
        except Exception as e:
            flash(f'Error al registrar: {str(e)}', 'error')
            # Volvemos a cargar las listas si hay un error
            return render_template('registro.html', ciudades=ciudades, servicios=servicios)

    return render_template('registro.html', ciudades=ciudades, servicios=servicios)

@app.route('/registro_exitoso.html')
def registro_exitoso():
    return render_template('registro_exitoso.html')


# 1. Página para BUSCAR la cédula a actualizar (Usa 'actualizar.html')
@app.route('/actualizar', methods=['GET'])
def actualizar():
    cedula = request.args.get('cedula')
    persona = None
    error = None

    if cedula:
        persona = models.get_persona_by_cedula(cedula)
        if persona:
            # ¡Encontrado! Renderiza el formulario de EDICIÓN
            # --- Cargar listas DINÁMICAS ---
            ciudades = models.get_ciudades()
            servicios = models.get_servicios()

            return render_template('Actualizar_datos.html', 
                                 persona=persona,
                                 ciudades=ciudades, 
                                 servicios=servicios)
        else:
            error = "No se encontró un proveedor con esa cédula. Ingrese de vuelta!"

    return render_template('actualizar.html', error=error)

# 2. Ruta que RECIBE los datos del formulario de EDICIÓN (desde 'Actualizar_datos.html')
@app.route('/actualizar_datos/<string:cedula>', methods=['POST'])
def actualizar_datos(cedula):
    # Obtener la persona actual para saber la foto anterior
    persona_actual = models.get_persona_by_cedula(cedula)
    if not persona_actual:
        flash('Error: No se encontró la persona para actualizar.', 'error')
        return redirect(url_for('actualizar'))

    if request.method == 'POST':
        # 1. Obtener datos del formulario de edición
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']
        descripcion = request.form['descripcion']

        # --- LÓGICA PARA "AGREGAR NUEVO" (en actualización) ---
        ciudad = request.form['ciudad']
        if ciudad == 'nueva':
            ciudad = request.form['nueva_ciudad'].strip()

        servicio = request.form['servicio']
        if servicio == 'nuevo':
            servicio = request.form['nuevo_servicio'].strip()
        # ------------------------------------

        # 2. --- Manejo de la foto (actualización) ---
        foto = request.files['foto']
        foto_filename = persona_actual['foto'] # Mantener la foto anterior por defecto
        
        if foto and foto.filename != '':
            # Si el usuario sube una NUEVA foto
            foto_filename = secure_filename(foto.filename)
            ruta_guardado = os.path.join(app.config['UPLOAD_FOLDER'], foto_filename)
            foto.save(ruta_guardado)
        # ------------------------------------
        
        try:
            # 3. Llamada corregida a modify_personas (ahora espera 8 argumentos)
            models.modify_personas(cedula, nombre, apellido, telefono, servicio, ciudad, descripcion, foto_filename)
            return redirect(url_for('actualizacion_exitosa'))
        except Exception as e:
            flash(f'Error al actualizar: {str(e)}', 'error')

            return redirect(url_for('actualizar', cedula=cedula))

@app.route('/actualizacion_exitosa.html')
def actualizacion_exitosa():
    return render_template('actualizacion_exitosa.html')

# --- RUTA DE CONTRATAR (BÚSQUEDA Y FILTRADO) ---
@app.route('/contratar.html')
def contratar():
    # 1. Obtener los parámetros de filtro de la URL
    ciudad = request.args.get('ciudad', 'Todas')
    servicio = request.args.get('servicio', 'Todos')

    # --- Cargar listas DINÁMICAS ---
    ciudades = models.get_ciudades()
    servicios = models.get_servicios()

    # 2. Lógica de filtrado (Esta lógica ya estaba bien)
    personas = []
    if ciudad != 'Todas' and servicio != 'Todos':
        personas = models.filter_by_ciudad(ciudad, servicio)
    elif servicio != 'Todos':
        personas = models.filter_by_servicio(servicio)
    elif ciudad != 'Todas':
        personas = models.filter_solo_por_ciudad(ciudad) 
    else:
        personas = models.get_personas()

    # 4. Renderizar la página con los resultados
    return render_template('contratar.html', 
                           personas=personas, 
                           ciudad_seleccionada=ciudad, 
                           servicio_seleccionado=servicio,
                           ciudades=ciudades,  
                           servicios=servicios) 

# --- Punto de entrada de la aplicación ---
if __name__ == '__main__':
    app.run(debug=True)