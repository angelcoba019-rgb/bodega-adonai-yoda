# =============================================================
# MÓDULO: utilidades.py
# Funciones reutilizables de entrada, validación y formato.
# Temas aplicados: funciones con retorno (2.1), estructuras
# repetitivas (1.3), manejo de excepciones (5.2) y métodos de
# cadenas: strip, split, join, title, replace, isdigit (4.1-4.2).
# =============================================================

import os
from datetime import datetime

FORMATO_FECHA = "%d/%m/%Y"


# ---------- Pantalla ----------

def limpiar_terminal():
    """Limpia la consola usando el comando propio del sistema operativo."""
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    """Detiene la ejecución hasta que el usuario presione Enter."""
    input("\nPresione Enter para continuar...")
    limpiar_terminal()


def titulo(texto):
    """Imprime un encabezado centrado de ancho fijo."""
    print("\n" + ("= " + texto.upper() + " =").center(50, "="))


def formato_soles(monto):
    """Devuelve el monto como cadena con dos decimales: S/ 12.50"""
    return f"S/ {monto:,.2f}"


# ---------- Lectura de números ----------

def leer_entero(mensaje, minimo=None, maximo=None):
    """Solicita un entero hasta que sea válido y esté dentro del rango."""
    while True:
        try:
            valor = int(input(mensaje).strip())
        except ValueError:
            print("Error: debe ingresar un número entero.")
            continue
        if minimo is not None and valor < minimo:
            print(f"Error: el valor mínimo permitido es {minimo}.")
        elif maximo is not None and valor > maximo:
            print(f"Error: el valor máximo permitido es {maximo}.")
        else:
            return valor


def leer_real(mensaje):
    """Solicita un número decimal. Acepta coma o punto como separador."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            return round(float(entrada), 2)
        except ValueError:
            print("Error: debe ingresar un número válido (ejemplo: 3.50).")


# ---------- Lectura de cadenas ----------

def leer_texto(mensaje, obligatorio=True):
    """Solicita un texto; si es obligatorio no acepta cadenas vacías."""
    while True:
        texto = " ".join(input(mensaje).split())   # elimina espacios repetidos
        if texto != "" or not obligatorio:
            return texto
        print("Error: este dato no puede quedar vacío.")


def confirmar(mensaje):
    """Pregunta SI/NO y devuelve True solo si la respuesta es SI."""
    while True:
        respuesta = input(mensaje + " (SI/NO): ").strip().upper()
        if respuesta in ("SI", "S", "SÍ"):
            return True
        if respuesta in ("NO", "N"):
            return False
        print("Responda SI o NO.")


def normalizar_nombre(texto):
    """Quita espacios sobrantes y pone mayúscula inicial en cada palabra.
    Ejemplo: '  familia   ROJAS ' -> 'Familia Rojas'"""
    palabras = texto.strip().split()
    return " ".join(palabras).title()


def es_nombre_valido(texto):
    """Un nombre válido tiene al menos 3 letras y solo letras, espacios,
    puntos o guiones (se recorre la cadena carácter por carácter)."""
    if len(texto.replace(" ", "")) < 3:
        return False
    for caracter in texto:
        if not (caracter.isalpha() or caracter in " .-"):
            return False
    return True


# ---------- Fechas ----------

def texto_a_fecha(texto):
    """Convierte 'dd/mm/aaaa' en fecha. Devuelve None si no es válida."""
    partes = texto.strip().split("/")
    if len(partes) != 3 or not all(p.isdigit() for p in partes):
        return None
    try:
        return datetime.strptime(texto.strip(), FORMATO_FECHA).date()
    except ValueError:          # ejemplo: 31/02/2026
        return None


def leer_fecha(mensaje, opcional=True):
    """Solicita una fecha dd/mm/aaaa. Si es opcional, Enter la omite."""
    while True:
        texto = input(mensaje).strip()
        if texto == "" and opcional:
            return ""
        if texto_a_fecha(texto) is not None:
            return texto
        print("Error: use el formato dd/mm/aaaa (ejemplo: 15/11/2026).")


def fecha_hora_actual():
    """Fecha y hora actual como cadena para registrar movimientos."""
    return datetime.now().strftime("%d/%m/%Y %H:%M")
