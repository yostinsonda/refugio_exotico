def obtener_adopciones(conexion):
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT idadopcion, idanimal, nombre_adoptante, fecha_adopcion, costo_cuota FROM adopciones ORDER BY idadopcion ASC")
    filas = cursor.fetchall()
    cursor.close()
    return filas

def actualizar_adopcion(conexion, idadopcion, idanimal, nombre_adoptante, fecha_adopcion, costo_cuota):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE adopciones 
        SET idanimal = %s, nombre_adoptante = %s, fecha_adopcion = %s, costo_cuota = %s 
        WHERE idadopcion = %s
    """, (idanimal, nombre_adoptante, fecha_adopcion, costo_cuota, idadopcion))
    conexion.commit()
    cursor.close()