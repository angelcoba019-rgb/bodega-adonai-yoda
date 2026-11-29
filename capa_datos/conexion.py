# =============================================================
# MÓDULO: capa_datos/conexion.py  (CAPA DE DATOS)
# Abre la base de datos SQLite, crea las tablas y ofrece una
# transacción: si una operación falla a la mitad, se deshace
# todo (ROLLBACK) y la información nunca queda incompleta.
# Temas: almacenamiento persistente con SQLite (5.4), manejo de
# excepciones (5.2), variables globales (2.3).
# =============================================================

import os
import sqlite3
from contextlib import contextmanager

CARPETA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(CARPETA_BASE, "datos")
RUTA_BD = os.path.join(CARPETA_DATOS, "bodega.db")

_ruta_actual = RUTA_BD
_conexion = None

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario           TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    hash_clave        TEXT    NOT NULL,
    sal               TEXT    NOT NULL,
    rol               TEXT    NOT NULL CHECK (rol IN ('ADMIN', 'VENDEDOR')),
    activo            INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    intentos_fallidos INTEGER NOT NULL DEFAULT 0,
    creado_en         TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS cuentas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    tipo        TEXT    NOT NULL CHECK (tipo IN ('Fiado', 'Saldo')),
    monto       REAL    NOT NULL DEFAULT 0 CHECK (monto >= 0),
    fecha_pago  TEXT    NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS movimientos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cuenta   INTEGER NOT NULL REFERENCES cuentas(id) ON DELETE CASCADE,
    fecha       TEXT    NOT NULL,
    tipo        TEXT    NOT NULL CHECK (tipo IN
                    ('COMPRA', 'PAGO', 'DESCUENTO', 'DEPOSITO', 'ANULACION')),
    concepto    TEXT    NOT NULL,
    monto       REAL    NOT NULL CHECK (monto > 0),
    estado      TEXT    NOT NULL DEFAULT 'ACTIVO' CHECK (estado IN ('ACTIVO', 'ANULADA')),
    motivo      TEXT    NOT NULL DEFAULT '',
    usuario     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS auditoria (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario     TEXT    NOT NULL,
    accion      TEXT    NOT NULL,
    tabla       TEXT    NOT NULL,
    detalle     TEXT    NOT NULL,
    fecha_hora  TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_mov_cuenta ON movimientos(id_cuenta);
CREATE INDEX IF NOT EXISTS idx_aud_fecha  ON auditoria(fecha_hora);

-- La auditoría es de solo inserción: nadie puede editarla ni borrarla,
-- ni siquiera con una sentencia SQL escrita fuera del programa.
CREATE TRIGGER IF NOT EXISTS auditoria_sin_modificar
BEFORE UPDATE ON auditoria
BEGIN
    SELECT RAISE(ABORT, 'La auditoria no se puede modificar');
END;

CREATE TRIGGER IF NOT EXISTS auditoria_sin_eliminar
BEFORE DELETE ON auditoria
BEGIN
    SELECT RAISE(ABORT, 'La auditoria no se puede eliminar');
END;
"""


def configurar_ruta(ruta):
    """Permite usar otra base de datos (las pruebas usan una temporal)."""
    global _ruta_actual
    cerrar()
    _ruta_actual = ruta


def obtener_conexion():
    """Devuelve la conexión abierta; la crea la primera vez (patrón único)."""
    global _conexion
    if _conexion is None:
        if _ruta_actual != ":memory:":
            os.makedirs(os.path.dirname(_ruta_actual), exist_ok=True)
        _conexion = sqlite3.connect(_ruta_actual)
        _conexion.row_factory = sqlite3.Row          # filas accesibles por nombre
        _conexion.execute("PRAGMA foreign_keys = ON")
        _conexion.executescript(ESQUEMA)
    return _conexion


@contextmanager
def transaccion():
    """Agrupa varias sentencias: COMMIT si todo sale bien, ROLLBACK si
    ocurre cualquier excepción (la excepción se vuelve a lanzar)."""
    con = obtener_conexion()
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise


def cerrar():
    global _conexion
    if _conexion is not None:
        _conexion.close()
        _conexion = None
