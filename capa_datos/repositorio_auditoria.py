# =============================================================
# MÓDULO: capa_datos/repositorio_auditoria.py  (CAPA DE DATOS)
# Historial de cambios: solo INSERT y SELECT. Los triggers de la
# base de datos impiden UPDATE y DELETE sobre esta tabla.
# =============================================================

from capa_datos.conexion import obtener_conexion


def insertar(usuario, accion, tabla, detalle, fecha_hora):
    obtener_conexion().execute(
        "INSERT INTO auditoria (usuario, accion, tabla, detalle, fecha_hora) "
        "VALUES (?, ?, ?, ?, ?)", (usuario, accion, tabla, detalle, fecha_hora))


def listar(limite, usuario="", accion=""):
    """Últimos registros, filtrando opcionalmente por usuario y/o acción."""
    sql = "SELECT * FROM auditoria WHERE 1 = 1"
    parametros = []
    if usuario:
        sql += " AND usuario = ?"
        parametros.append(usuario)
    if accion:
        sql += " AND accion = ?"
        parametros.append(accion)
    sql += " ORDER BY id DESC LIMIT ?"
    parametros.append(limite)
    filas = obtener_conexion().execute(sql, parametros).fetchall()
    return [dict(f) for f in filas]
