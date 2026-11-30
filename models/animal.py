def obtener_animales(conexion):
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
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
        ORDER BY a.idanimal ASC
    """)
    filas = cursor.fetchall()
    cursor.close()
    return filas


def actualizar_animal(conexion, idanimal, nombre, idespecie, idrescatista, edad_estimada_meses, estado_salud):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE animales
        SET nombre = %s, idespecie = %s, idrescatista = %s, edad_estimada_meses = %s, estado_salud = %s
        WHERE idanimal = %s
    """, (nombre, idespecie, idrescatista, edad_estimada_meses, estado_salud, idanimal))
    conexion.commit()
    cursor.close()