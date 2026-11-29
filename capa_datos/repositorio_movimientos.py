# =============================================================
# MÓDULO: capa_datos/repositorio_movimientos.py  (CAPA DE DATOS)
# Consultas parametrizadas de la tabla "movimientos".
# =============================================================

from capa_datos.conexion import obtener_conexion


def insertar(id_cuenta, fecha, tipo, concepto, monto, motivo, usuario):
    cursor = obtener_conexion().execute(
        "INSERT INTO movimientos (id_cuenta, fecha, tipo, concepto, monto, estado, motivo, usuario) "
        "VALUES (?, ?, ?, ?, ?, 'ACTIVO', ?, ?)",
        (id_cuenta, fecha, tipo, concepto, monto, motivo, usuario))
    return cursor.lastrowid


def buscar_por_id(id_mov):
    fila = obtener_conexion().execute(
        "SELECT * FROM movimientos WHERE id = ?", (id_mov,)).fetchone()
    return None if fila is None else dict(fila)


def listar_por_cuenta(id_cuenta):
    filas = obtener_conexion().execute(
        "SELECT * FROM movimientos WHERE id_cuenta = ? ORDER BY id", (id_cuenta,)).fetchall()
    return [dict(f) for f in filas]


def contar():
    return obtener_conexion().execute("SELECT COUNT(*) FROM movimientos").fetchone()[0]


def marcar_anulada(id_mov, motivo):
    obtener_conexion().execute(
        "UPDATE movimientos SET estado = 'ANULADA', motivo = ? WHERE id = ?",
        (motivo, id_mov))
