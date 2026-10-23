# =============================================================
# PROYECTO: BODEGA ADONAI YODA - Gestión de cuentas Fiado y Saldo
# Curso: Fundamentos de Programación - CIIN1205P (UPN, 2026-2)
# Archivo principal: coordina la carga de datos, el menú y el
# guardado final. Ejecutar con:  python main.py
# =============================================================

import datos
from menus import menu_principal
from utilidades import limpiar_terminal, titulo


def main():
    limpiar_terminal()
    titulo("Bodega Adonai Yoda")
    exito, mensaje = datos.cargar_datos()
    print(mensaje)
    if not exito:
        print("Revise la carpeta 'datos' antes de continuar.")
        return
    datos.registrar_historial("INICIO DE SESION")

    try:
        menu_principal()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o cierre inesperado de la entrada: se guarda igual.
        print("\nSalida interrumpida por el usuario.")
    finally:
        guardado, aviso = datos.guardar_datos()
        datos.registrar_historial("FIN DE SESION")
        print(aviso if guardado else "ADVERTENCIA: " + aviso)
        print("Gracias por usar el sistema de la Bodega Adonai Yoda.")


if __name__ == "__main__":
    main()
