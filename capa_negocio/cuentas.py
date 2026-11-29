# =============================================================
# MÓDULO: capa_negocio/cuentas.py  (CAPA DE NEGOCIO)
# Reglas para crear, buscar, modificar, ordenar y eliminar
# cuentas Fiado y Saldo. Cada cambio se guarda en SQLite junto
# con su fila de auditoría, dentro de una misma transacción.
# Temas: inserción, búsqueda, modificación y eliminación (3.2),
# burbuja y selección (3.3), búsqueda textual (4.4), estructuras
# combinadas: lista de registros (4.3), encapsulamiento (2.4).
# =============================================================

from capa_datos import repositorio_cuentas
from capa_datos.conexion import transaccion
from capa_negocio import auditoria
from capa_negocio.comun import operacion
from capa_negocio.validaciones import (normalizar_nombre, error_nombre,
                                       texto_a_fecha, limpiar_texto)

MAX_CUENTAS = 500
TIPOS_VALIDOS = ("Fiado", "Saldo")


# ---------- Consultas ----------

def obtener(id_cuenta):
    """Devuelve la cuenta como diccionario o None."""
    if isinstance(id_cuenta, bool) or not isinstance(id_cuenta, int):
        return None
    return repositorio_cuentas.buscar_por_id(id_cuenta)


def listar():
    return repositorio_cuentas.listar()


def buscar_por_nombre(texto):
    """Búsqueda textual sin distinguir mayúsculas: recorre la lista y
    devuelve las cuentas cuyo nombre contiene el texto buscado."""
    patron = limpiar_texto(texto).lower()
    encontradas = []
    if patron == "":
        return encontradas
    for cuenta in repositorio_cuentas.listar():
        if cuenta["nombre"].lower().find(patron) != -1:
            encontradas.append(cuenta)
    with transaccion():
        auditoria.registrar(auditoria.BUSCAR, "cuentas",
                            f"Buscó '{patron[:40]}': {len(encontradas)} coincidencia(s)")
    return encontradas


# ---------- Inserción ----------

@operacion()
def crear_cuenta(nombre, tipo, fecha_pago=""):
    if repositorio_cuentas.contar() >= MAX_CUENTAS:
        return False, f"Se alcanzó el máximo de {MAX_CUENTAS} cuentas."
    nombre = normalizar_nombre(nombre)
    error = error_nombre(nombre)
    if error:
        return False, error
    if tipo not in TIPOS_VALIDOS:
        return False, "Tipo de cuenta no válido."
    fecha_pago = limpiar_texto(fecha_pago)
    if tipo == "Saldo":
        fecha_pago = ""                    # las cuentas de saldo no tienen fecha
    elif fecha_pago != "" and texto_a_fecha(fecha_pago) is None:
        return False, "Fecha aproximada de pago no válida (use dd/mm/aaaa)."
    if repositorio_cuentas.buscar_por_nombre_exacto(nombre) is not None:
        return False, "Ya existe una cuenta con ese nombre."

    with transaccion():
        nuevo_id = repositorio_cuentas.insertar(nombre, tipo, fecha_pago)
        auditoria.registrar(auditoria.INSERTAR, "cuentas",
                            f"Cuenta #{nuevo_id} '{nombre}' tipo {tipo}")
    return True, f"Cuenta '{nombre}' creada con ID {nuevo_id}."


# ---------- Modificación ----------

@operacion()
def cambiar_nombre(id_cuenta, nuevo_nombre):
    cuenta = obtener(id_cuenta)
    if cuenta is None:
        return False, "No existe una cuenta con ese ID."
    nuevo_nombre = normalizar_nombre(nuevo_nombre)
    error = error_nombre(nuevo_nombre)
    if error:
        return False, error
    otra = repositorio_cuentas.buscar_por_nombre_exacto(nuevo_nombre)
    if otra is not None and otra["id"] != id_cuenta:
        return False, "Ya existe una cuenta con ese nombre."
    with transaccion():
        repositorio_cuentas.actualizar_nombre(id_cuenta, nuevo_nombre)
        auditoria.registrar(auditoria.MODIFICAR, "cuentas",
                            f"Cuenta #{id_cuenta}: nombre '{cuenta['nombre']}' -> '{nuevo_nombre}'")
    return True, f"Nombre actualizado: '{cuenta['nombre']}' -> '{nuevo_nombre}'."


@operacion()
def cambiar_fecha_pago(id_cuenta, fecha):
    cuenta = obtener(id_cuenta)
    if cuenta is None:
        return False, "No existe una cuenta con ese ID."
    if cuenta["tipo"] != "Fiado":
        return False, "Solo las cuentas Fiado tienen fecha de pago."
    fecha = limpiar_texto(fecha)
    if fecha != "" and texto_a_fecha(fecha) is None:
        return False, "Fecha no válida (use dd/mm/aaaa)."
    with transaccion():
        repositorio_cuentas.actualizar_fecha_pago(id_cuenta, fecha)
        auditoria.registrar(auditoria.MODIFICAR, "cuentas",
                            f"Cuenta #{id_cuenta}: fecha de pago "
                            f"'{cuenta['fecha_pago'] or '-'}' -> '{fecha or '-'}'")
    return True, f"Fecha aproximada de pago: {fecha if fecha else 'sin fecha'}."


# ---------- Ordenamiento (sobre una copia de la lista) ----------

def _intercambiar(lista, i, j):
    lista[i], lista[j] = lista[j], lista[i]


def ordenar_por_nombre(lista):
    """Ordenamiento burbuja (A-Z) con bandera de parada.
    Devuelve una lista nueva; no altera la original."""
    copia = lista[:]
    n = len(copia)
    for pasada in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - pasada):
            if copia[j]["nombre"].lower() > copia[j + 1]["nombre"].lower():
                _intercambiar(copia, j, j + 1)
                hubo_cambio = True
        if not hubo_cambio:
            break
    return copia


def ordenar_por_monto(lista):
    """Ordenamiento por selección: de mayor a menor deuda o saldo."""
    copia = lista[:]
    n = len(copia)
    for i in range(n - 1):
        pos_mayor = i
        for j in range(i + 1, n):
            if copia[j]["monto"] > copia[pos_mayor]["monto"]:
                pos_mayor = j
        if pos_mayor != i:
            _intercambiar(copia, i, pos_mayor)
    return copia


# ---------- Eliminación ----------

@operacion(solo_admin=True)
def eliminar_cuenta(id_cuenta):
    """Solo el administrador; y solo si la deuda o el saldo es cero."""
    cuenta = obtener(id_cuenta)
    if cuenta is None:
        return False, "No existe una cuenta con ese ID."
    if cuenta["monto"] != 0:
        estado = "deuda pendiente" if cuenta["tipo"] == "Fiado" else "saldo a favor"
        return False, (f"No se puede eliminar: la cuenta tiene {estado} de "
                       f"S/ {cuenta['monto']:.2f}. Primero debe quedar en cero.")
    with transaccion():
        repositorio_cuentas.eliminar(id_cuenta)
        auditoria.registrar(auditoria.ELIMINAR, "cuentas",
                            f"Cuenta #{id_cuenta} '{cuenta['nombre']}' y sus movimientos")
    return True, f"Cuenta '{cuenta['nombre']}' eliminada junto con sus movimientos."
