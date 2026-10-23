# =============================================================
# MÓDULO: datos.py  (CAPA DE DATOS)
# Guarda la información del programa en memoria.
# No contiene reglas del negocio ni mensajes para el usuario.
# Temas aplicados: arreglos paralelos (4.3), matriz o lista
# bidimensional (3.1), variables globales y la palabra global (2.3).
# Versión 2: los datos se pierden al cerrar (persistencia en v3).
# =============================================================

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
