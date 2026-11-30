def obtener_rescatistas(conexion):
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT idrescatista, nombre, especialidad, telefono FROM rescatistas ORDER BY idrescatista ASC")
    filas = cursor.fetchall()
    cursor.close()
    return filas

def actualizar_rescatista(conexion, idrescatista, nombre, especialidad, telefono):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE rescatistas 
        SET nombre = %s, especialidad = %s, telefono = %s 
        WHERE idrescatista = %s
    """, (nombre, especialidad, telefono, idrescatista))
    conexion.commit()
    cursor.close()