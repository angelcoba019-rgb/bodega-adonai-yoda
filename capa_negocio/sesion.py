# =============================================================
# MÓDULO: capa_negocio/sesion.py  (CAPA DE NEGOCIO)
# Guarda quién inició sesión y con qué rol. Las demás funciones
# consultan este módulo para saber a nombre de quién se registra
# cada operación en la auditoría y si tiene permiso para hacerla.
# Temas: variables globales con la palabra global (2.3) y
# encapsulamiento (2.4).
# =============================================================

ROL_ADMIN = "ADMIN"
ROL_VENDEDOR = "VENDEDOR"

_usuario_actual = None          # diccionario {"id", "usuario", "rol"} o None


def abrir(id_usuario, usuario, rol):
    global _usuario_actual
    _usuario_actual = {"id": id_usuario, "usuario": usuario, "rol": rol}


def cerrar():
    global _usuario_actual
    _usuario_actual = None


def activa():
    return _usuario_actual is not None


def usuario():
    return _usuario_actual["usuario"] if _usuario_actual else "(sin sesión)"


def id_usuario():
    return _usuario_actual["id"] if _usuario_actual else None


def rol():
    return _usuario_actual["rol"] if _usuario_actual else ""


def es_admin():
    return rol() == ROL_ADMIN
