import sqlite3



def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cedula TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            nro_telefono TEXT NOT NULL,
            servicio TEXT NOT NULL,
            ciudad TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            foto TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def add_personas(cedula, nombre, apellido, nro_telefono, servicio, ciudad, descripcion, foto):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO personas (cedula, nombre, apellido, nro_telefono, servicio, ciudad, descripcion, foto) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                (cedula, nombre, apellido, nro_telefono, servicio, ciudad, descripcion, foto))
    conn.commit()
    conn.close()

def get_personas():
    conn = get_db_connection()
    cursor = conn.cursor()
    personas = cursor.execute('SELECT * FROM personas').fetchall()
    conn.close()
    return personas

def get_persona_by_id(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    persona = cursor.execute('SELECT * FROM personas WHERE id = ?', (id,)).fetchone()
    conn.close()
    return persona

def get_persona_by_cedula(cedula):
    conn = get_db_connection()
    cursor = conn.cursor()
    persona = cursor.execute('SELECT * FROM personas WHERE cedula = ?', (cedula,)).fetchone()
    conn.close()
    return persona

def delete_persona_by_id(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM personas WHERE id = ?', (id,))
    conn.commit()
    conn.close()

def delete_personas():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM personas')
    conn.commit()
    conn.close()

def filter_by_ciudad(ciudad, servicio):
    conn = get_db_connection()
    cursor = conn.cursor()
    personas = cursor.execute('SELECT * FROM personas WHERE ciudad = ? AND servicio = ?', (ciudad, servicio)).fetchall()
    conn.close()
    return personas

def filter_by_servicio(servicio):
    conn = get_db_connection()
    cursor = conn.cursor()
    personas = cursor.execute('SELECT * FROM personas WHERE servicio = ?', (servicio,)).fetchall()
    conn.close()
    return personas

def filter_solo_por_ciudad(ciudad):
    conn = get_db_connection()
    cursor = conn.cursor()
    personas = cursor.execute('SELECT * FROM personas WHERE ciudad = ?', (ciudad,)).fetchall()
    conn.close()
    return personas

# (Esto va al final de models.py)

def get_ciudades():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Obtenemos las ciudades únicas de la tabla personas
    ciudades = cursor.execute(
        'SELECT DISTINCT ciudad AS nombre FROM personas WHERE ciudad IS NOT NULL AND ciudad != "" ORDER BY nombre ASC'
    ).fetchall()
    conn.close()
    return ciudades

def get_servicios():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Hacemos lo mismo para los servicios
    servicios = cursor.execute(
        'SELECT DISTINCT servicio AS nombre FROM personas WHERE servicio IS NOT NULL AND servicio != "" ORDER BY nombre ASC'
    ).fetchall()
    conn.close()
    return servicios

def modify_personas(cedula, nombre, apellido, nro_telefono, servicio, ciudad, descripcion, foto):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE personas SET 
            nombre = ?, 
            apellido = ?, 
            nro_telefono = ?, 
            servicio = ?, 
            ciudad = ?, 
            descripcion = ?, 
            foto = ?
        WHERE cedula = ?
    ''', (nombre, apellido, nro_telefono, servicio, ciudad, descripcion, foto, cedula))
    conn.commit()
    conn.close()