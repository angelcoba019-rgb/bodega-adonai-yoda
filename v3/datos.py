# =============================================================
# MÓDULO: datos.py  (CAPA DE DATOS)
# Guarda la información en memoria y la conserva en archivos.
# No contiene reglas del negocio ni mensajes para el usuario.
# Temas aplicados: arreglos paralelos (4.3), matriz o lista
# bidimensional (3.1), variables globales y la palabra global
# (2.3), archivos CSV y de texto (5.2-5.4) y excepciones.
# =============================================================

import os
import csv
from datetime import datetime

# ---------- Rutas de los archivos ----------
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")
ARCHIVO_CUENTAS = os.path.join(CARPETA, "cuentas.csv")
ARCHIVO_MOVIMIENTOS = os.path.join(CARPETA, "movimientos.csv")
ARCHIVO_HISTORIAL = os.path.join(CARPETA, "historial.log")
CARPETA_REPORTES = os.path.join(CARPETA, "reportes")

ENCABEZADO_CUENTAS = ["id", "nombre", "tipo", "monto", "fecha_pago"]
ENCABEZADO_MOVIMIENTOS = ["id", "id_cuenta", "fecha", "tipo",
                          "concepto", "monto", "estado", "motivo"]

# ---------- Cuentas: arreglos paralelos ----------
# La posición i de cada lista corresponde a la misma cuenta.
id_cuentas = []
nombres = []
tipos = []          # "Fiado" o "Saldo"
montos = []         # deuda (Fiado) o saldo disponible (Saldo)
fechas_pago = []    # fecha aproximada de pago (solo Fiado)

# ---------- Movimientos: matriz (lista de filas) ----------
# Cada fila: [id, id_cuenta, fecha, tipo, concepto, monto, estado, motivo]
movimientos = []
COL_ID, COL_CUENTA, COL_FECHA, COL_TIPO = 0, 1, 2, 3
COL_CONCEPTO, COL_MONTO, COL_ESTADO, COL_MOTIVO = 4, 5, 6, 7

# ---------- Contadores de identificadores ----------
siguiente_id_cuenta = 1
siguiente_id_movimiento = 1


def nuevo_id_cuenta():
    """Entrega un ID nuevo. Usa global porque reasigna el contador."""
    global siguiente_id_cuenta
    nuevo = siguiente_id_cuenta
    siguiente_id_cuenta += 1
    return nuevo


def nuevo_id_movimiento():
    global siguiente_id_movimiento
    nuevo = siguiente_id_movimiento
    siguiente_id_movimiento += 1
    return nuevo


def _vaciar_memoria():
    """Limpia las listas sin reemplazarlas (se modifican, no se reasignan),
    así los demás módulos siguen apuntando a los mismos objetos."""
    for lista in (id_cuentas, nombres, tipos, montos, fechas_pago, movimientos):
        lista.clear()


# =============================================================
# LECTURA DE ARCHIVOS
# =============================================================

def _leer_cuentas():
    """Lee cuentas.csv y llena los arreglos paralelos.
    Devuelve la cantidad de filas dañadas que se omitieron."""
    omitidas = 0
    with open(ARCHIVO_CUENTAS, "r", newline="", encoding="utf-8") as archivo:
        lector = csv.reader(archivo)
        next(lector, None)                      # salta el encabezado
        for fila in lector:
            try:
                # Primero se convierten todos los campos; si alguno falla,
                # no se agrega nada y los arreglos siguen alineados.
                id_cuenta, monto = int(fila[0]), float(fila[3])
                nombre, tipo, fecha = fila[1], fila[2], fila[4]
            except (ValueError, IndexError):
                omitidas += 1
                continue
            id_cuentas.append(id_cuenta)
            nombres.append(nombre)
            tipos.append(tipo)
            montos.append(monto)
            fechas_pago.append(fecha)
    return omitidas


def _leer_movimientos():
    omitidas = 0
    with open(ARCHIVO_MOVIMIENTOS, "r", newline="", encoding="utf-8") as archivo:
        lector = csv.reader(archivo)
        next(lector, None)
        for fila in lector:
            try:
                movimientos.append([int(fila[0]), int(fila[1]), fila[2], fila[3],
                                    fila[4], float(fila[5]), fila[6], fila[7]])
            except (ValueError, IndexError):
                omitidas += 1
    return omitidas


def cargar_datos():
    """Recupera la información guardada. Devuelve (exito, mensaje)."""
    global siguiente_id_cuenta, siguiente_id_movimiento
    _vaciar_memoria()
    try:
        omitidas = _leer_cuentas() + _leer_movimientos()
    except FileNotFoundError:
        _vaciar_memoria()
        return True, "Primera ejecución: se iniciará un registro nuevo."
    except PermissionError:
        _vaciar_memoria()
        return False, "No hay permiso para leer los archivos de datos."
    except (OSError, UnicodeError):
        _vaciar_memoria()
        return False, "Los archivos de datos no se pudieron interpretar."

    # Los contadores continúan desde el mayor ID guardado.
    siguiente_id_cuenta = max(id_cuentas, default=0) + 1
    ids_mov = [fila[COL_ID] for fila in movimientos]
    siguiente_id_movimiento = max(ids_mov, default=0) + 1

    mensaje = f"Datos recuperados: {len(id_cuentas)} cuentas y {len(movimientos)} movimientos."
    if omitidas > 0:
        mensaje += f" Se omitieron {omitidas} filas dañadas."
    return True, mensaje


# =============================================================
# ESCRITURA DE ARCHIVOS
# =============================================================

def guardar_datos():
    """Escribe cuentas y movimientos en sus archivos CSV (modo "w")."""
    try:
        os.makedirs(CARPETA, exist_ok=True)
        with open(ARCHIVO_CUENTAS, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(ENCABEZADO_CUENTAS)
            for i in range(len(id_cuentas)):
                escritor.writerow([id_cuentas[i], nombres[i], tipos[i],
                                   f"{montos[i]:.2f}", fechas_pago[i]])
        with open(ARCHIVO_MOVIMIENTOS, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(ENCABEZADO_MOVIMIENTOS)
            for fila in movimientos:
                copia = fila[:]                         # no altera la original
                copia[COL_MONTO] = f"{fila[COL_MONTO]:.2f}"
                escritor.writerow(copia)
        return True, "Cambios guardados."
    except PermissionError:
        return False, "No se pudo guardar: el archivo está abierto o protegido."
    except OSError:
        return False, "No se pudo guardar por un error del sistema de archivos."


def registrar_historial(evento):
    """Agrega una línea al historial (modo "a" = no borra lo anterior)."""
    try:
        os.makedirs(CARPETA, exist_ok=True)
        with open(ARCHIVO_HISTORIAL, "a", encoding="utf-8") as registro:
            marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            registro.write(f"{marca} | {evento}\n")
    except OSError:
        pass        # el historial es auxiliar: si falla, no detiene el programa


def leer_historial(cantidad):
    """Devuelve las últimas 'cantidad' líneas del historial."""
    try:
        with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as registro:
            lineas = registro.readlines()
        return [linea.strip() for linea in lineas[-cantidad:]]
    except FileNotFoundError:
        return []


def guardar_reporte(nombre_archivo, lineas):
    """Crea un archivo de texto con las líneas recibidas.
    Devuelve la ruta creada o None si ocurrió un error."""
    try:
        os.makedirs(CARPETA_REPORTES, exist_ok=True)
        ruta = os.path.join(CARPETA_REPORTES, nombre_archivo)
        with open(ruta, "w", encoding="utf-8") as reporte:
            for linea in lineas:
                reporte.write(linea + "\n")
        return ruta
    except OSError:
        return None
