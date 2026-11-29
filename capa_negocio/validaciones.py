# =============================================================
# MÓDULO: capa_negocio/validaciones.py  (CAPA DE NEGOCIO)
# Reglas de validación reutilizables: textos, nombres, montos y
# fechas. Toda entrada se revisa aquí aunque la interfaz ya la
# haya validado, porque la capa de negocio no confía en nadie.
# Temas: funciones con retorno (2.1), métodos de cadenas
# strip/split/join/title/isalpha/isdigit (4.1-4.2), excepciones.
# =============================================================

import math
import unicodedata
from datetime import datetime

FORMATO_FECHA = "%d/%m/%Y"
MONTO_MAXIMO = 100000.00            # tope razonable para una operación de bodega
LARGO_NOMBRE = 60
LARGO_CONCEPTO = 80
LARGO_MOTIVO = 120


def limpiar_texto(texto):
    """Quita caracteres de control (\\x00, \\x1b, saltos de línea, etc.)
    y deja un solo espacio entre palabras."""
    visibles = "".join(c for c in str(texto)
                       if not unicodedata.category(c).startswith("C"))
    return " ".join(visibles.split())


def normalizar_nombre(texto):
    """'  familia   ROJAS ' -> 'Familia Rojas'"""
    return limpiar_texto(texto).title()


def error_nombre(nombre):
    """Devuelve el mensaje de error o "" si el nombre es válido.
    Solo admite letras (con tildes y ñ), espacios, puntos y guiones."""
    if len(nombre) > LARGO_NOMBRE:
        return f"El nombre no debe superar {LARGO_NOMBRE} caracteres."
    if len(nombre.replace(" ", "")) < 3:
        return "El nombre debe tener al menos 3 letras."
    for caracter in nombre:
        if not (caracter.isalpha() or caracter in " .-"):
            return "El nombre solo puede tener letras, espacios, puntos o guiones."
    return ""


def error_texto(texto, campo, largo_maximo):
    if texto == "":
        return f"El {campo} no puede estar vacío."
    if len(texto) > largo_maximo:
        return f"El {campo} no debe superar {largo_maximo} caracteres."
    return ""


def error_monto(monto):
    """Rechaza montos no numéricos, NaN, infinito, cero, negativos y
    exageradamente grandes."""
    if isinstance(monto, bool) or not isinstance(monto, (int, float)):
        return "El monto debe ser un número."
    if not math.isfinite(monto):
        return "El monto debe ser un número finito."
    if monto <= 0:
        return "El monto debe ser mayor que cero."
    if monto > MONTO_MAXIMO:
        return f"El monto no puede superar S/ {MONTO_MAXIMO:,.2f}."
    return ""


def texto_a_fecha(texto):
    """Convierte 'dd/mm/aaaa' en fecha. Devuelve None si no es válida."""
    partes = str(texto).strip().split("/")
    if len(partes) != 3 or not all(p.isdigit() for p in partes) or len(partes[2]) != 4:
        return None
    try:
        return datetime.strptime(str(texto).strip(), FORMATO_FECHA).date()
    except ValueError:              # ejemplo: 31/02/2026
        return None


def fecha_hora_actual():
    """Fecha y hora con segundos, ordenable como texto."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
