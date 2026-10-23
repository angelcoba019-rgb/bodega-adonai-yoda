# =============================================================
# MÓDULO: movimientos.py  (CAPA DE LÓGICA DE NEGOCIO)
# Compras, pagos, descuentos, depósitos y anulaciones.
# Ningún movimiento se borra: una anulación cambia el estado de
# la compra a "ANULADA", guarda el motivo y crea una fila nueva,
# así se evita la ambigüedad de las tachaduras del cuaderno.
# Temas aplicados: matriz de movimientos (3.1), inserción y
# modificación (3.2), paso por referencia de listas (2.2).
# =============================================================

import datos
from cuentas import buscar_posicion
from utilidades import fecha_hora_actual

MAX_MOVIMIENTOS = 2000
TIPOS_MOVIMIENTO = ("COMPRA", "PAGO", "DESCUENTO", "DEPOSITO", "ANULACION")


def _agregar_movimiento(id_cuenta, tipo, concepto, monto, motivo=""):
    """Inserta una fila en la matriz y devuelve su ID."""
    id_mov = datos.nuevo_id_movimiento()
    datos.movimientos.append([id_mov, id_cuenta, fecha_hora_actual(), tipo,
                              concepto, monto, "ACTIVO", motivo])
    return id_mov


def _validar_operacion(id_cuenta, monto, tipo_requerido=None):
    """Comprobaciones comunes. Devuelve (posicion, mensaje_error)."""
    if len(datos.movimientos) >= MAX_MOVIMIENTOS:
        return -1, "Se alcanzó el límite de movimientos registrados."
    pos = buscar_posicion(id_cuenta)
    if pos == -1:
        return -1, "No existe una cuenta con ese ID."
    if monto <= 0:
        return -1, "El monto debe ser mayor que cero."
    if tipo_requerido is not None and datos.tipos[pos] != tipo_requerido:
        return -1, f"Esta operación solo es válida para cuentas {tipo_requerido}."
    return pos, ""


# ---------- Compras ----------

def registrar_compra(id_cuenta, concepto, monto):
    """Fiado: aumenta la deuda. Saldo: descuenta del saldo disponible."""
    if concepto.strip() == "":
        return False, "El concepto no puede estar vacío."
    pos, error = _validar_operacion(id_cuenta, monto)
    if error:
        return False, error
    if datos.tipos[pos] == "Saldo" and monto > datos.montos[pos]:
        return False, (f"Saldo insuficiente (disponible S/ {datos.montos[pos]:.2f}). "
                       "Sugiera un depósito o el pago normal de la compra.")

    if datos.tipos[pos] == "Fiado":
        datos.montos[pos] = round(datos.montos[pos] + monto, 2)
        estado = f"Nueva deuda: S/ {datos.montos[pos]:.2f}"
    else:
        datos.montos[pos] = round(datos.montos[pos] - monto, 2)
        estado = f"Saldo restante: S/ {datos.montos[pos]:.2f}"
    id_mov = _agregar_movimiento(id_cuenta, "COMPRA", concepto.strip(), monto)
    return True, f"Compra #{id_mov} registrada. {estado}"


# ---------- Pagos, descuentos y depósitos ----------

def registrar_pago(id_cuenta, monto):
    """Pago total o parcial de una cuenta Fiado. No admite pagar de más."""
    pos, error = _validar_operacion(id_cuenta, monto, "Fiado")
    if error:
        return False, error
    if monto > datos.montos[pos]:
        return False, f"El pago supera la deuda actual (S/ {datos.montos[pos]:.2f})."
    datos.montos[pos] = round(datos.montos[pos] - monto, 2)
    _agregar_movimiento(id_cuenta, "PAGO", "Pago de deuda", monto)
    if datos.montos[pos] == 0:
        datos.fechas_pago[pos] = ""            # deuda cancelada: sin fecha pendiente
        return True, "Pago registrado. La deuda quedó cancelada."
    return True, f"Pago parcial registrado. Deuda pendiente: S/ {datos.montos[pos]:.2f}"


def registrar_descuento(id_cuenta, monto, motivo):
    """Rebaja acordada sobre la deuda; el motivo es obligatorio."""
    if motivo.strip() == "":
        return False, "Debe indicar el motivo del descuento."
    pos, error = _validar_operacion(id_cuenta, monto, "Fiado")
    if error:
        return False, error
    if monto > datos.montos[pos]:
        return False, f"El descuento supera la deuda actual (S/ {datos.montos[pos]:.2f})."
    datos.montos[pos] = round(datos.montos[pos] - monto, 2)
    _agregar_movimiento(id_cuenta, "DESCUENTO", "Descuento a la deuda", monto, motivo.strip())
    return True, f"Descuento registrado. Deuda pendiente: S/ {datos.montos[pos]:.2f}"


def registrar_deposito(id_cuenta, monto):
    """Dinero que el cliente deja a su favor en una cuenta Saldo."""
    pos, error = _validar_operacion(id_cuenta, monto, "Saldo")
    if error:
        return False, error
    datos.montos[pos] = round(datos.montos[pos] + monto, 2)
    _agregar_movimiento(id_cuenta, "DEPOSITO", "Depósito a cuenta", monto)
    return True, f"Depósito registrado. Saldo disponible: S/ {datos.montos[pos]:.2f}"


# ---------- Anulaciones ----------

def buscar_movimiento(id_mov):
    """Devuelve la posición del movimiento en la matriz o -1."""
    for i in range(len(datos.movimientos)):
        if datos.movimientos[i][datos.COL_ID] == id_mov:
            return i
    return -1


def anular_compra(id_mov, motivo):
    """Revierte una compra sin borrarla y deja constancia del motivo."""
    if motivo.strip() == "":
        return False, "Debe indicar el motivo de la anulación."
    i = buscar_movimiento(id_mov)
    if i == -1:
        return False, "No existe un movimiento con ese ID."
    fila = datos.movimientos[i]          # referencia: los cambios afectan la matriz
    if fila[datos.COL_TIPO] != "COMPRA":
        return False, "Solo se pueden anular compras."
    if fila[datos.COL_ESTADO] == "ANULADA":
        return False, "Esta compra ya fue anulada."
    pos = buscar_posicion(fila[datos.COL_CUENTA])
    if pos == -1:
        return False, "La cuenta de esta compra ya no existe."

    monto = fila[datos.COL_MONTO]
    if datos.tipos[pos] == "Fiado":
        if monto > datos.montos[pos]:
            return False, ("No se puede anular: la deuda actual es menor que la compra "
                           "(ya fue pagada). Registre un descuento si corresponde.")
        datos.montos[pos] = round(datos.montos[pos] - monto, 2)
    else:
        datos.montos[pos] = round(datos.montos[pos] + monto, 2)   # devuelve el saldo

    fila[datos.COL_ESTADO] = "ANULADA"
    fila[datos.COL_MOTIVO] = motivo.strip()
    _agregar_movimiento(fila[datos.COL_CUENTA], "ANULACION",
                        f"Anula #{id_mov} {fila[datos.COL_CONCEPTO]}",
                        monto, motivo.strip())
    return True, f"Compra #{id_mov} anulada. Monto actual de la cuenta: S/ {datos.montos[pos]:.2f}"


# ---------- Consultas ----------

def movimientos_de_cuenta(id_cuenta):
    """Devuelve una lista nueva con las filas de la cuenta (no la matriz
    original), así quien la reciba no puede alterar los datos."""
    resultado = []
    for fila in datos.movimientos:
        if fila[datos.COL_CUENTA] == id_cuenta:
            resultado.append(fila[:])
    return resultado
