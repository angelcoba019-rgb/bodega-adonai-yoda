# =============================================================
# PROYECTO: BODEGA ADONAI YODA - Gestión de cuentas Fiado y Saldo
# Curso: Fundamentos de Programación - CIIN1205P (UPN, 2026-2)
# Archivo principal (versión 2: programa modular en memoria).
# Ejecutar con:  python main.py
# =============================================================

from menus import menu_principal
from utilidades import limpiar_terminal, confirmar


def main():
    limpiar_terminal()
    while True:
        try:
            menu_principal()
        except (KeyboardInterrupt, EOFError):
            print("\nSalida interrumpida por el usuario.")
            break
        # En esta versión los datos solo existen en memoria.
        if confirmar("Los datos no se guardan al cerrar. ¿Desea salir?"):
            break
    print("Gracias por usar el sistema de la Bodega Adonai Yoda.")


if __name__ == "__main__":
    main()
