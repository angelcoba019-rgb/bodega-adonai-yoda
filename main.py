# =============================================================
# PROYECTO: BODEGA ADONAI YODA - Gestión de cuentas Fiado y Saldo
# Curso: Fundamentos de Programación - CIIN1205P (UPN, 2026-2)
# Versión 4.0 (EF): SQLite + inicio de sesión + auditoría +
# arquitectura en 3 capas + exportación CSV/JSON/TXT/BIN/PDF.
#
#   capa_presentacion -> menús y lectura de datos (input/print)
#   capa_negocio      -> reglas, permisos, auditoría, exportación
#   capa_datos        -> SQL parametrizado sobre datos/bodega.db
#
# Ejecutar con:  python main.py      (Python 3.8 o superior)
# =============================================================

import sqlite3
import sys

from capa_datos import conexion
from capa_negocio import autenticacion
from capa_presentacion.consola import limpiar_terminal, titulo
from capa_presentacion.menus import pantalla_acceso, menu_principal


def main():
    limpiar_terminal()
    titulo("Bodega Adonai Yoda - v4.0")
    try:
        conexion.obtener_conexion()           # abre o crea datos/bodega.db
    except sqlite3.Error:
        print("No se pudo abrir la base de datos 'datos/bodega.db'.")
        return 1
    try:
        if pantalla_acceso():
            menu_principal()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o cierre de la entrada: cada operación ya quedó guardada
        # en su propia transacción, así que no se pierde nada.
        print("\nSalida interrumpida por el usuario.")
    except sqlite3.Error:
        print("\nError inesperado de base de datos. Los cambios confirmados están a salvo.")
    finally:
        autenticacion.cerrar_sesion()         # registra CERRAR SESION en la auditoría
        conexion.cerrar()
    print("Gracias por usar el sistema de la Bodega Adonai Yoda.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
