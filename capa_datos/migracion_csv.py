# =============================================================
# MÓDULO: capa_datos/migracion_csv.py  (CAPA DE DATOS)
# Si la bodega ya usaba la v3.0 (cuentas.csv y movimientos.csv),
# copia esos datos a SQLite una sola vez y renombra los CSV a
# *.migrado para no volver a importarlos.
# Temas: archivos CSV (5.3), conversión de tipos y excepciones.
# =============================================================

import csv
import os

from capa_datos.conexion import CARPETA_DATOS, obtener_conexion

ARCHIVO_CUENTAS = os.path.join(CARPETA_DATOS, "cuentas.csv")
ARCHIVO_MOVIMIENTOS = os.path.join(CARPETA_DATOS, "movimientos.csv")

TIPOS_MOV = ("COMPRA", "PAGO", "DESCUENTO", "DEPOSITO", "ANULACION")


def hay_datos_antiguos():
    return os.path.exists(ARCHIVO_CUENTAS)


def migrar(usuario):
    """Importa los CSV de la v3.0. Debe llamarse dentro de una transacción.
    Devuelve (cuentas_importadas, movimientos_importados, filas_omitidas)."""
    con = obtener_conexion()
    equivalencia = {}            # id antiguo de cuenta -> id nuevo en SQLite
    omitidas = 0

    with open(ARCHIVO_CUENTAS, "r", newline="", encoding="utf-8") as archivo:
        lector = csv.reader(archivo)
        next(lector, None)
        for fila in lector:
            try:
                id_antiguo, nombre, tipo = int(fila[0]), fila[1].strip(), fila[2]
                monto, fecha = round(float(fila[3]), 2), fila[4]
                if tipo not in ("Fiado", "Saldo") or monto < 0 or nombre == "":
                    raise ValueError
            except (ValueError, IndexError):
                omitidas += 1
                continue
            cursor = con.execute(
                "INSERT OR IGNORE INTO cuentas (nombre, tipo, monto, fecha_pago) "
                "VALUES (?, ?, ?, ?)", (nombre, tipo, monto, fecha))
            if cursor.rowcount == 1:
                equivalencia[id_antiguo] = cursor.lastrowid
            else:
                omitidas += 1    # nombre repetido

    movimientos = 0
    if os.path.exists(ARCHIVO_MOVIMIENTOS):
        with open(ARCHIVO_MOVIMIENTOS, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.reader(archivo)
            next(lector, None)
            for fila in lector:
                try:
                    id_cuenta = equivalencia[int(fila[1])]
                    monto = round(float(fila[5]), 2)
                    if fila[3] not in TIPOS_MOV or fila[6] not in ("ACTIVO", "ANULADA") or monto <= 0:
                        raise ValueError
                except (ValueError, IndexError, KeyError):
                    omitidas += 1
                    continue
                con.execute(
                    "INSERT INTO movimientos (id_cuenta, fecha, tipo, concepto, monto, "
                    "estado, motivo, usuario) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (id_cuenta, fila[2], fila[3], fila[4], monto, fila[6], fila[7], usuario))
                movimientos += 1
    return len(equivalencia), movimientos, omitidas


def marcar_como_migrado():
    """Renombra los CSV para que no se importen otra vez."""
    for ruta in (ARCHIVO_CUENTAS, ARCHIVO_MOVIMIENTOS):
        if os.path.exists(ruta):
            os.replace(ruta, ruta + ".migrado")
