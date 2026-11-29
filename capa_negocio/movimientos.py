# =============================================================
# MÓDULO: capa_negocio/movimientos.py  (CAPA DE NEGOCIO)
# Compras, pagos, descuentos, depósitos y anulaciones.
# Ningún movimiento se borra: una anulación cambia el estado de
# la compra a "ANULADA", guarda el motivo y crea una fila nueva.
# Cada operación actualiza el monto de la cuenta, inserta el
# movimiento y la auditoría en UNA transacción (todo o nada).
# Temas: estructuras de decisión (1.3), funciones (2.1),
# validación y excepciones (5.2), SQLite (5.4).
# =============================================================

from capa_datos import repositorio_cuentas, repositorio_movimientos
from capa_datos.conexion import transaccion
from capa_negocio import auditoria, sesion
from capa_negocio.comun import operacion
from capa_negocio.validaciones import (error_monto, error_texto, limpiar_texto,
                                       fecha_hora_actual, LARGO_CONCEPTO, LARGO_MOTIVO)

TIPOS_MOVIMIENTO = ("COMPRA", "PAGO", "DESCUENTO", "DEPOSITO", "ANULACION")


def _validar_operacion(id_cuenta, monto, tipo_requerido=None):
    """Comprobaciones comunes. Devuelve (cuenta, mensaje_error)."""
    error = error_monto(monto)
    if error:
        return None, error
    cuenta = repositorio_cuentas.buscar_por_id(id_cuenta)
    if cuenta is None:
        return None, "No existe una cuenta con ese ID."
    if tipo_requerido is not None and cuenta["tipo"] != tipo_requerido:
        return None, f"Esta operación solo es válida para cuentas {tipo_requerido}."
    return cuenta, ""


def _guardar(cuenta, nuevo_monto, tipo, concepto, monto, motivo, accion_auditoria,
             limpiar_fecha=False):
    """Actualiza la cuenta, agrega el movimiento y la auditoría juntos."""
    with transaccion():
        repositorio_cuentas.actualizar_monto(cuenta["id"], nuevo_monto)
        if limpiar_fecha:                 # deuda cancelada: sin fecha pendiente
            repositorio_cuentas.actualizar_fecha_pago(cuenta["id"], "")
        id_mov = repositorio_movimientos.insertar(cuenta["id"], fecha_hora_actual(), tipo,
                                                  concepto, monto, motivo, sesion.usuario())
        auditoria.registrar(accion_auditoria, "movimientos",
                            f"#{id_mov} {tipo} cuenta #{cuenta['id']} S/ {monto:.2f} "
                            f"({concepto}) saldo/deuda: {cuenta['monto']:.2f} -> {nuevo_monto:.2f}")
    return id_mov


# ---------- Compras ----------

@operacion()
def registrar_compra(id_cuenta, concepto, monto):
    """Fiado: aumenta la deuda. Saldo: descuenta del saldo disponible."""
    concepto = limpiar_texto(concepto)
    error = error_texto(concepto, "concepto", LARGO_CONCEPTO)
    if error:
        return False, error
    cuenta, error = _validar_operacion(id_cuenta, monto)
    if error:
        return False, error
    monto = round(monto, 2)
    if cuenta["tipo"] == "Saldo" and monto > cuenta["monto"]:
        return False, (f"Saldo insuficiente (disponible S/ {cuenta['monto']:.2f}). "
                       "Sugiera un depósito o el pago normal de la compra.")
    if cuenta["tipo"] == "Fiado":
        nuevo = round(cuenta["monto"] + monto, 2)
        estado = f"Nueva deuda: S/ {nuevo:.2f}"
    else:
        nuevo = round(cuenta["monto"] - monto, 2)
        estado = f"Saldo restante: S/ {nuevo:.2f}"
    id_mov = _guardar(cuenta, nuevo, "COMPRA", concepto, monto, "", auditoria.INSERTAR)
    return True, f"Compra #{id_mov} registrada. {estado}"


# ---------- Pagos, descuentos y depósitos ----------

@operacion()
def registrar_pago(id_cuenta, monto):
    """Pago total o parcial de una cuenta Fiado. No admite pagar de más."""
    cuenta, error = _validar_operacion(id_cuenta, monto, "Fiado")
    if error:
        return False, error
    monto = round(monto, 2)
    if monto > cuenta["monto"]:
        return False, f"El pago supera la deuda actual (S/ {cuenta['monto']:.2f})."
    nuevo = round(cuenta["monto"] - monto, 2)
    _guardar(cuenta, nuevo, "PAGO", "Pago de deuda", monto, "", auditoria.INSERTAR,
             limpiar_fecha=(nuevo == 0))
    if nuevo == 0:
        return True, "Pago registrado. La deuda quedó cancelada."
    return True, f"Pago parcial registrado. Deuda pendiente: S/ {nuevo:.2f}"


@operacion(solo_admin=True)
def registrar_descuento(id_cuenta, monto, motivo):
    """Rebaja acordada sobre la deuda; el motivo es obligatorio."""
    motivo = limpiar_texto(motivo)
    error = error_texto(motivo, "motivo", LARGO_MOTIVO)
    if error:
        return False, error
    cuenta, error = _validar_operacion(id_cuenta, monto, "Fiado")
    if error:
        return False, error
    monto = round(monto, 2)
    if monto > cuenta["monto"]:
        return False, f"El descuento supera la deuda actual (S/ {cuenta['monto']:.2f})."
    nuevo = round(cuenta["monto"] - monto, 2)
    _guardar(cuenta, nuevo, "DESCUENTO", "Descuento a la deuda", monto, motivo, auditoria.INSERTAR)
    return True, f"Descuento registrado. Deuda pendiente: S/ {nuevo:.2f}"


@operacion()
def registrar_deposito(id_cuenta, monto):
    """Dinero que el cliente deja a su favor en una cuenta Saldo."""
    cuenta, error = _validar_operacion(id_cuenta, monto, "Saldo")
    if error:
        return False, error
    monto = round(monto, 2)
    nuevo = round(cuenta["monto"] + monto, 2)
    _guardar(cuenta, nuevo, "DEPOSITO", "Depósito a cuenta", monto, "", auditoria.INSERTAR)
    return True, f"Depósito registrado. Saldo disponible: S/ {nuevo:.2f}"


# ---------- Anulaciones ----------

@operacion(solo_admin=True)
def anular_compra(id_mov, motivo):
    """Revierte una compra sin borrarla y deja constancia del motivo."""
    motivo = limpiar_texto(motivo)
    error = error_texto(motivo, "motivo", LARGO_MOTIVO)
    if error:
        return False, error
    if isinstance(id_mov, bool) or not isinstance(id_mov, int):
        return False, "ID de movimiento no válido."
    fila = repositorio_movimientos.buscar_por_id(id_mov)
    if fila is None:
        return False, "No existe un movimiento con ese ID."
    if fila["tipo"] != "COMPRA":
        return False, "Solo se pueden anular compras."
    if fila["estado"] == "ANULADA":
        return False, "Esta compra ya fue anulada."
    cuenta = repositorio_cuentas.buscar_por_id(fila["id_cuenta"])
    monto = fila["monto"]
    if cuenta["tipo"] == "Fiado":
        if monto > cuenta["monto"]:
            return False, ("No se puede anular: la deuda actual es menor que la compra "
                           "(ya fue pagada). Registre un descuento si corresponde.")
        nuevo = round(cuenta["monto"] - monto, 2)
    else:
        nuevo = round(cuenta["monto"] + monto, 2)          # devuelve el saldo

    with transaccion():
        repositorio_movimientos.marcar_anulada(id_mov, motivo)
        repositorio_cuentas.actualizar_monto(cuenta["id"], nuevo)
        id_nuevo = repositorio_movimientos.insertar(
            cuenta["id"], fecha_hora_actual(), "ANULACION",
            f"Anula #{id_mov} {fila['concepto']}"[:LARGO_CONCEPTO], monto, motivo, sesion.usuario())
        auditoria.registrar(auditoria.MODIFICAR, "movimientos",
                            f"Compra #{id_mov} ANULADA (fila #{id_nuevo}). Motivo: {motivo}")
    return True, f"Compra #{id_mov} anulada. Monto actual de la cuenta: S/ {nuevo:.2f}"


# ---------- Consultas ----------

def movimientos_de_cuenta(id_cuenta):
    return repositorio_movimientos.listar_por_cuenta(id_cuenta)
