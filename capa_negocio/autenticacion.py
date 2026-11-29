# =============================================================
# MÓDULO: capa_negocio/autenticacion.py  (CAPA DE NEGOCIO)
# Inicio de sesión con usuario y contraseña, roles y bloqueo.
# - Las contraseñas NUNCA se guardan: se guarda su hash
#   PBKDF2-SHA256 (100 000 iteraciones) con una sal aleatoria.
# - Tras 5 intentos fallidos seguidos el usuario queda bloqueado.
# - El mismo mensaje para "usuario no existe" y "clave errónea"
#   evita revelar qué usuarios existen.
# Temas: funciones (2.1), cadenas (4.1), excepciones (5.2),
# librerías estándar hashlib, hmac y secrets (autoaprendizaje).
# =============================================================

import hashlib
import hmac
import secrets
import sqlite3

from capa_datos import repositorio_usuarios
from capa_datos.conexion import transaccion
from capa_negocio import auditoria, sesion
from capa_negocio.comun import operacion
from capa_negocio.validaciones import fecha_hora_actual, limpiar_texto

ITERACIONES = 100_000
MAX_FALLIDOS = 5
ROLES = (sesion.ROL_ADMIN, sesion.ROL_VENDEDOR)


# ---------- Contraseñas ----------

def _calcular_hash(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"),
                               bytes.fromhex(sal), ITERACIONES).hex()


def _nuevo_hash(clave):
    sal = secrets.token_hex(16)
    return _calcular_hash(clave, sal), sal


def _clave_correcta(clave, fila):
    # compare_digest compara en tiempo constante (no da pistas por demora)
    return hmac.compare_digest(_calcular_hash(clave, fila["sal"]), fila["hash_clave"])


def error_usuario(usuario):
    if not 3 <= len(usuario) <= 20:
        return "El usuario debe tener entre 3 y 20 caracteres."
    for caracter in usuario:
        if not (caracter.isascii() and (caracter.isalnum() or caracter in "._")):
            return "El usuario solo puede tener letras sin tilde, números, punto o guion bajo."
    return ""


def error_clave(clave):
    if not 8 <= len(clave) <= 64:
        return "La contraseña debe tener entre 8 y 64 caracteres."
    if not any(c.isalpha() for c in clave) or not any(c.isdigit() for c in clave):
        return "La contraseña debe combinar letras y números."
    if clave != clave.strip():
        return "La contraseña no debe empezar ni terminar con espacios."
    return ""


# ---------- Registro de usuarios ----------

def hay_usuarios():
    return repositorio_usuarios.contar() > 0


def _insertar_usuario(usuario, clave, rol):
    usuario = limpiar_texto(usuario).lower()
    error = error_usuario(usuario) or error_clave(clave)
    if error:
        return False, error
    if rol not in ROLES:
        return False, "Rol no válido."
    hash_clave, sal = _nuevo_hash(clave)
    try:
        with transaccion():
            repositorio_usuarios.insertar(usuario, hash_clave, sal, rol, fecha_hora_actual())
            auditoria.registrar(auditoria.INSERTAR, "usuarios",
                                f"Usuario '{usuario}' creado con rol {rol}",
                                usuario=sesion.usuario() if sesion.activa() else usuario)
    except sqlite3.IntegrityError:
        return False, "Ese nombre de usuario ya existe."
    return True, f"Usuario '{usuario}' ({rol}) registrado."


def crear_administrador_inicial(usuario, clave):
    """Solo funciona cuando la base de datos no tiene ningún usuario."""
    if hay_usuarios():
        return False, "Ya existe un administrador registrado."
    return _insertar_usuario(usuario, clave, sesion.ROL_ADMIN)


@operacion(solo_admin=True)
def crear_usuario(usuario, clave, rol):
    return _insertar_usuario(usuario, clave, rol)


# ---------- Inicio y cierre de sesión ----------

def iniciar_sesion(usuario, clave):
    usuario = limpiar_texto(usuario).lower()[:30]
    fila = repositorio_usuarios.buscar_por_usuario(usuario) if usuario else None

    if fila is None:
        with transaccion():
            auditoria.registrar(auditoria.ACCESO_DENEGADO, "usuarios",
                                "Usuario inexistente", usuario=usuario or "(vacío)")
        return False, "Usuario o contraseña incorrectos."

    if not fila["activo"]:
        with transaccion():
            auditoria.registrar(auditoria.ACCESO_DENEGADO, "usuarios",
                                "Intento de ingreso con usuario bloqueado", usuario=usuario)
        return False, "Usuario bloqueado. Solicite al administrador que lo desbloquee."

    if not _clave_correcta(clave, fila):
        intentos = fila["intentos_fallidos"] + 1
        activo = 0 if intentos >= MAX_FALLIDOS else 1
        with transaccion():
            repositorio_usuarios.actualizar_intentos(fila["id"], intentos, activo)
            auditoria.registrar(auditoria.ACCESO_DENEGADO, "usuarios",
                                f"Contraseña incorrecta (intento {intentos})", usuario=usuario)
        if not activo:
            return False, "Usuario bloqueado por demasiados intentos fallidos."
        return False, "Usuario o contraseña incorrectos."

    with transaccion():
        repositorio_usuarios.actualizar_intentos(fila["id"], 0, 1)
        auditoria.registrar(auditoria.INICIAR_SESION, "usuarios",
                            f"Ingreso correcto ({fila['rol']})", usuario=usuario)
    sesion.abrir(fila["id"], fila["usuario"], fila["rol"])
    return True, f"Bienvenido(a), {fila['usuario']} [{fila['rol']}]."


def cerrar_sesion():
    if sesion.activa():
        try:
            with transaccion():
                auditoria.registrar(auditoria.CERRAR_SESION, "usuarios", "Salida del sistema")
        except sqlite3.Error:
            pass
        sesion.cerrar()


# ---------- Administración de usuarios ----------

@operacion()
def cambiar_clave(clave_actual, clave_nueva):
    fila = repositorio_usuarios.buscar_por_usuario(sesion.usuario())
    if fila is None or not _clave_correcta(clave_actual, fila):
        return False, "La contraseña actual no es correcta."
    error = error_clave(clave_nueva)
    if error:
        return False, error
    if clave_nueva == clave_actual:
        return False, "La nueva contraseña debe ser distinta de la actual."
    hash_clave, sal = _nuevo_hash(clave_nueva)
    with transaccion():
        repositorio_usuarios.actualizar_clave(fila["id"], hash_clave, sal)
        auditoria.registrar(auditoria.MODIFICAR, "usuarios", "Cambió su contraseña")
    return True, "Contraseña actualizada."


def listar_usuarios():
    if not sesion.es_admin():
        return []
    return [dict(f) for f in repositorio_usuarios.listar()]


@operacion(solo_admin=True)
def cambiar_estado_usuario(usuario, activar):
    """Bloquea o desbloquea a un usuario (no a uno mismo)."""
    usuario = limpiar_texto(usuario).lower()
    fila = repositorio_usuarios.buscar_por_usuario(usuario)
    if fila is None:
        return False, "No existe ese usuario."
    if fila["id"] == sesion.id_usuario():
        return False, "No puede bloquearse a sí mismo."
    if (not activar and fila["rol"] == sesion.ROL_ADMIN
            and repositorio_usuarios.contar_admins_activos() <= 1):
        return False, "Debe quedar al menos un administrador activo."
    with transaccion():
        repositorio_usuarios.actualizar_intentos(fila["id"], 0, 1 if activar else 0)
        auditoria.registrar(auditoria.MODIFICAR, "usuarios",
                            f"Usuario '{usuario}' {'desbloqueado' if activar else 'bloqueado'}")
    return True, f"Usuario '{usuario}' {'desbloqueado' if activar else 'bloqueado'}."
