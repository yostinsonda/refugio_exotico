def obtener_controles(conexion):
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT idcontrol, idanimal, fecha_revision, veterinario, diagnostico FROM controles_medicos ORDER BY idcontrol ASC")
    filas = cursor.fetchall()
    cursor.close()
    return filas

def actualizar_control(conexion, idcontrol, idanimal, fecha_revision, veterinario, diagnostico):
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE controles_medicos 
        SET idanimal = %s, fecha_revision = %s, veterinario = %s, diagnostico = %s 
        WHERE idcontrol = %s
    """, (idanimal, fecha_revision, veterinario, diagnostico, idcontrol))
    conexion.commit()
    cursor.close()