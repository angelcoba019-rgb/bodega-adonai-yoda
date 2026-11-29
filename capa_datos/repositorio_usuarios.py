# =============================================================
# MÓDULO: capa_datos/repositorio_usuarios.py  (CAPA DE DATOS)
# Consultas de la tabla "usuarios". Todas las sentencias usan
# parámetros "?": el texto del usuario nunca se pega dentro del
# SQL, por eso una entrada como  ' OR '1'='1  no puede alterar
# la consulta (protección contra inyección SQL).
# =============================================================

from capa_datos.conexion import obtener_conexion


def contar():
    return obtener_conexion().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def buscar_por_usuario(usuario):
    """Devuelve la fila del usuario (sqlite3.Row) o None."""
    return obtener_conexion().execute(
        "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()


def insertar(usuario, hash_clave, sal, rol, creado_en):
    cursor = obtener_conexion().execute(
        "INSERT INTO usuarios (usuario, hash_clave, sal, rol, creado_en) "
        "VALUES (?, ?, ?, ?, ?)", (usuario, hash_clave, sal, rol, creado_en))
    return cursor.lastrowid


def listar():
    return obtener_conexion().execute(
        "SELECT id, usuario, rol, activo, intentos_fallidos, creado_en "
        "FROM usuarios ORDER BY id").fetchall()


def actualizar_intentos(id_usuario, intentos, activo):
    obtener_conexion().execute(
        "UPDATE usuarios SET intentos_fallidos = ?, activo = ? WHERE id = ?",
        (intentos, activo, id_usuario))


def actualizar_clave(id_usuario, hash_clave, sal):
    obtener_conexion().execute(
        "UPDATE usuarios SET hash_clave = ?, sal = ?, intentos_fallidos = 0 "
        "WHERE id = ?", (hash_clave, sal, id_usuario))


def contar_admins_activos():
    return obtener_conexion().execute(
        "SELECT COUNT(*) FROM usuarios WHERE rol = 'ADMIN' AND activo = 1").fetchone()[0]
