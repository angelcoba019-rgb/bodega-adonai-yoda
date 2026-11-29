# =============================================================
# MÓDULO: capa_presentacion/consola.py  (CAPA DE PRESENTACIÓN)
# Lectura validada de datos desde el teclado y formato de pantalla.
# Temas: estructuras repetitivas (1.3), funciones (2.1), manejo
# de excepciones (5.2) y métodos de cadenas (4.1-4.2).
# =============================================================

import getpass
import math
import os
import warnings

from capa_negocio.validaciones import texto_a_fecha, limpiar_texto, MONTO_MAXIMO

LARGO_MAXIMO_ENTRADA = 200


def limpiar_terminal():
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    input("\nPresione Enter para continuar...")
    limpiar_terminal()


def titulo(texto):
    print("\n" + ("= " + texto.upper() + " =").center(60, "="))


def formato_soles(monto):
    return f"S/ {monto:,.2f}"


def _entrada(mensaje):
    """input() que limpia caracteres de control y limita el largo."""
    return limpiar_texto(input(mensaje))[:LARGO_MAXIMO_ENTRADA]


def leer_entero(mensaje, minimo=None, maximo=None):
    while True:
        texto = _entrada(mensaje)
        if not (texto.isdigit() and len(texto) <= 9):     # sin signos, sin decimales
            print("Error: debe ingresar un número entero positivo.")
            continue
        valor = int(texto)
        if minimo is not None and valor < minimo:
            print(f"Error: el valor mínimo permitido es {minimo}.")
        elif maximo is not None and valor > maximo:
            print(f"Error: el valor máximo permitido es {maximo}.")
        else:
            return valor


def leer_real(mensaje):
    """Acepta coma o punto. Rechaza 'nan', 'inf', negativos y montos
    con más de dos decimales."""
    while True:
        entrada = _entrada(mensaje).replace(",", ".")
        try:
            valor = float(entrada)
        except ValueError:
            print("Error: debe ingresar un número válido (ejemplo: 3.50).")
            continue
        if not math.isfinite(valor) or valor <= 0:
            print("Error: el monto debe ser un número mayor que cero.")
        elif valor > MONTO_MAXIMO:
            print(f"Error: el monto no puede superar S/ {MONTO_MAXIMO:,.2f}.")
        elif round(valor, 2) != valor:
            print("Error: use como máximo dos decimales.")
        else:
            return valor


def leer_texto(mensaje, obligatorio=True, largo_maximo=120):
    while True:
        texto = _entrada(mensaje)
        if texto == "" and obligatorio:
            print("Error: este dato no puede quedar vacío.")
        elif len(texto) > largo_maximo:
            print(f"Error: máximo {largo_maximo} caracteres.")
        else:
            return texto


def leer_clave(mensaje):
    """Lee una contraseña sin mostrarla en pantalla."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")        # algunos IDE no ocultan la clave
        return getpass.getpass(mensaje)[:LARGO_MAXIMO_ENTRADA]


def confirmar(mensaje):
    while True:
        respuesta = _entrada(mensaje + " (SI/NO): ").upper()
        if respuesta in ("SI", "S", "SÍ"):
            return True
        if respuesta in ("NO", "N"):
            return False
        print("Responda SI o NO.")


def leer_fecha(mensaje, opcional=True):
    while True:
        texto = _entrada(mensaje)
        if texto == "" and opcional:
            return ""
        if texto_a_fecha(texto) is not None:
            return texto
        print("Error: use el formato dd/mm/aaaa (ejemplo: 15/12/2026).")


def mostrar_resultado(exito, mensaje):
    print(("[OK] " if exito else "[X] ") + mensaje)
