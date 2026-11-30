def obtener_especies(conexion):
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT idespecie, nombre_comun, nombre_cientifico, tipo_dieta FROM especies ORDER BY idespecie ASC")
    filas = cursor.fetchall()
    cursor.close()
    return filas

def actualizar_especie(conexion, idespecie, nombre_comun, nombre_cientifico, tipo_dieta):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE especies 
        SET nombre_comun = %s, nombre_cientifico = %s, tipo_dieta = %s 
        WHERE idespecie = %s
    """, (nombre_comun, nombre_cientifico, tipo_dieta, idespecie))
    conexion.commit()
    cursor.close()