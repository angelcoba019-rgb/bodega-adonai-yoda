# =============================================================
# MÓDULO: capa_datos/repositorio_cuentas.py  (CAPA DE DATOS)
# Consultas parametrizadas de la tabla "cuentas".
# =============================================================

from capa_datos.conexion import obtener_conexion


def _a_diccionario(fila):
    return None if fila is None else dict(fila)


def insertar(nombre, tipo, fecha_pago):
    cursor = obtener_conexion().execute(
        "INSERT INTO cuentas (nombre, tipo, monto, fecha_pago) VALUES (?, ?, 0, ?)",
        (nombre, tipo, fecha_pago))
    return cursor.lastrowid


def buscar_por_id(id_cuenta):
    return _a_diccionario(obtener_conexion().execute(
        "SELECT * FROM cuentas WHERE id = ?", (id_cuenta,)).fetchone())


def buscar_por_nombre_exacto(nombre):
    return _a_diccionario(obtener_conexion().execute(
        "SELECT * FROM cuentas WHERE nombre = ?", (nombre,)).fetchone())


def listar():
    """Devuelve todas las cuentas como lista de diccionarios (orden por ID)."""
    filas = obtener_conexion().execute("SELECT * FROM cuentas ORDER BY id").fetchall()
    return [dict(f) for f in filas]


def contar():
    return obtener_conexion().execute("SELECT COUNT(*) FROM cuentas").fetchone()[0]


def actualizar_nombre(id_cuenta, nombre):
    obtener_conexion().execute("UPDATE cuentas SET nombre = ? WHERE id = ?",
                               (nombre, id_cuenta))


def actualizar_fecha_pago(id_cuenta, fecha):
    obtener_conexion().execute("UPDATE cuentas SET fecha_pago = ? WHERE id = ?",
                               (fecha, id_cuenta))


def actualizar_monto(id_cuenta, monto):
    obtener_conexion().execute("UPDATE cuentas SET monto = ? WHERE id = ?",
                               (monto, id_cuenta))


def eliminar(id_cuenta):
    """Sus movimientos se eliminan solos por ON DELETE CASCADE."""
    obtener_conexion().execute("DELETE FROM cuentas WHERE id = ?", (id_cuenta,))
