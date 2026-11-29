# =============================================================
# MÓDULO: capa_negocio/comun.py  (CAPA DE NEGOCIO)
# Decorador que protege cada operación que modifica datos:
#   1) exige una sesión iniciada,
#   2) si se indica, exige el rol ADMIN (y audita el intento),
#   3) convierte cualquier error de SQLite en un mensaje claro;
#      como la operación corre en una transacción, nada se guarda.
# Temas: funciones como parámetros y funciones internas (2.1,
# 2.3), manejo de excepciones (5.2).
# =============================================================

import sqlite3
from functools import wraps

from capa_datos.conexion import transaccion
from capa_negocio import auditoria, sesion


def operacion(solo_admin=False):
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            if not sesion.activa():
                return False, "Debe iniciar sesión."
            if solo_admin and not sesion.es_admin():
                try:
                    with transaccion():
                        auditoria.registrar(auditoria.ACCESO_DENEGADO, "-",
                                            f"Intentó ejecutar {funcion.__name__} sin ser ADMIN")
                except sqlite3.Error:
                    pass
                return False, "Permiso denegado: esta operación es solo para el administrador."
            try:
                return funcion(*args, **kwargs)
            except sqlite3.IntegrityError:
                return False, "La base de datos rechazó la operación (dato duplicado o no válido)."
            except sqlite3.Error:
                return False, "Error de base de datos: no se guardó ningún cambio."
        return envoltura
    return decorador
