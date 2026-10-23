# =============================================================
# MÓDULO: cuentas.py  (CAPA DE LÓGICA DE NEGOCIO)
# Reglas para crear, buscar, modificar, ordenar y eliminar
# cuentas. No usa input() ni print(): recibe datos por parámetro
# y devuelve resultados, por eso puede probarse por separado.
# Temas aplicados: inserción, búsqueda, modificación y
# eliminación en arreglos (3.2), ordenamiento burbuja y
# selección (3.3), búsqueda textual (4.4), encapsulamiento con
# funciones privadas "_" (2.4).
# =============================================================

import datos
from utilidades import normalizar_nombre, es_nombre_valido, texto_a_fecha

MAX_CUENTAS = 50
TIPOS_VALIDOS = ("Fiado", "Saldo")


# ---------- Búsquedas ----------

def buscar_posicion(id_cuenta):
    """Búsqueda lineal: devuelve la posición de la cuenta o -1."""
    for i in range(len(datos.id_cuentas)):
        if datos.id_cuentas[i] == id_cuenta:
            return i
    return -1


def buscar_por_nombre(texto):
    """Búsqueda textual sin distinguir mayúsculas: devuelve la lista de
    posiciones cuyos nombres contienen el texto buscado."""
    patron = texto.strip().lower()
    encontradas = []
    if patron == "":
        return encontradas
    for i in range(len(datos.nombres)):
        if datos.nombres[i].lower().find(patron) != -1:
            encontradas.append(i)
    return encontradas


def _nombre_repetido(nombre, excepto_posicion=-1):
    for i in range(len(datos.nombres)):
        if i != excepto_posicion and datos.nombres[i].lower() == nombre.lower():
            return True
    return False


def _validar_nombre(nombre, excepto_posicion=-1):
    """Devuelve un mensaje de error o una cadena vacía si es correcto."""
    if not es_nombre_valido(nombre):
        return "El nombre debe tener al menos 3 letras y no incluir números ni símbolos."
    if _nombre_repetido(nombre, excepto_posicion):
        return "Ya existe una cuenta con ese nombre."
    return ""


# ---------- Inserción ----------

def crear_cuenta(nombre, tipo, fecha_pago=""):
    """Registra una cuenta nueva. Devuelve (exito, mensaje)."""
    if len(datos.id_cuentas) >= MAX_CUENTAS:
        return False, f"Se alcanzó el máximo de {MAX_CUENTAS} cuentas."
    nombre = normalizar_nombre(nombre)
    error = _validar_nombre(nombre)
    if error:
        return False, error
    if tipo not in TIPOS_VALIDOS:
        return False, "Tipo de cuenta no válido."
    if tipo == "Saldo":
        fecha_pago = ""                 # las cuentas de saldo no tienen fecha
    elif fecha_pago != "" and texto_a_fecha(fecha_pago) is None:
        return False, "Fecha aproximada de pago no válida."

    nuevo_id = datos.nuevo_id_cuenta()
    datos.id_cuentas.append(nuevo_id)
    datos.nombres.append(nombre)
    datos.tipos.append(tipo)
    datos.montos.append(0.0)
    datos.fechas_pago.append(fecha_pago)
    return True, f"Cuenta '{nombre}' creada con ID {nuevo_id}."


# ---------- Modificación ----------

def cambiar_nombre(id_cuenta, nuevo_nombre):
    pos = buscar_posicion(id_cuenta)
    if pos == -1:
        return False, "No existe una cuenta con ese ID."
    nuevo_nombre = normalizar_nombre(nuevo_nombre)
    error = _validar_nombre(nuevo_nombre, pos)
    if error:
        return False, error
    anterior = datos.nombres[pos]
    datos.nombres[pos] = nuevo_nombre
    return True, f"Nombre actualizado: '{anterior}' -> '{nuevo_nombre}'."


def cambiar_fecha_pago(id_cuenta, fecha):
    """Registra o actualiza la fecha aproximada de pago de una cuenta Fiado."""
    pos = buscar_posicion(id_cuenta)
    if pos == -1:
        return False, "No existe una cuenta con ese ID."
    if datos.tipos[pos] != "Fiado":
        return False, "Solo las cuentas Fiado tienen fecha de pago."
    if fecha != "" and texto_a_fecha(fecha) is None:
        return False, "Fecha no válida."
    datos.fechas_pago[pos] = fecha
    return True, f"Fecha aproximada de pago: {fecha if fecha else 'sin fecha'}."


# ---------- Ordenamiento ----------

def _intercambiar(i, j):
    """Intercambia dos cuentas en TODOS los arreglos paralelos para que
    los datos de cada cuenta permanezcan juntos."""
    for lista in (datos.id_cuentas, datos.nombres, datos.tipos,
                  datos.montos, datos.fechas_pago):
        lista[i], lista[j] = lista[j], lista[i]


def ordenar_por_nombre():
    """Ordenamiento burbuja (A-Z). Se detiene si una pasada no intercambia."""
    n = len(datos.nombres)
    for pasada in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - pasada):
            if datos.nombres[j].lower() > datos.nombres[j + 1].lower():
                _intercambiar(j, j + 1)
                hubo_cambio = True
        if not hubo_cambio:
            break


def ordenar_por_monto():
    """Ordenamiento por selección: de mayor a menor deuda o saldo."""
    n = len(datos.montos)
    for i in range(n - 1):
        pos_mayor = i
        for j in range(i + 1, n):
            if datos.montos[j] > datos.montos[pos_mayor]:
                pos_mayor = j
        if pos_mayor != i:
            _intercambiar(i, pos_mayor)


# ---------- Eliminación ----------

def eliminar_cuenta(id_cuenta):
    """Elimina una cuenta solo si su deuda o saldo es cero, para no
    perder dinero pendiente. También elimina sus movimientos."""
    pos = buscar_posicion(id_cuenta)
    if pos == -1:
        return False, "No existe una cuenta con ese ID."
    if datos.montos[pos] != 0:
        estado = "deuda pendiente" if datos.tipos[pos] == "Fiado" else "saldo a favor"
        return False, (f"No se puede eliminar: la cuenta tiene {estado} de "
                       f"S/ {datos.montos[pos]:.2f}. Primero debe quedar en cero.")
    nombre = datos.nombres[pos]
    # Se recorre de atrás hacia adelante para no saltar filas al borrar.
    for i in range(len(datos.movimientos) - 1, -1, -1):
        if datos.movimientos[i][datos.COL_CUENTA] == id_cuenta:
            del datos.movimientos[i]
    for lista in (datos.id_cuentas, datos.nombres, datos.tipos,
                  datos.montos, datos.fechas_pago):
        del lista[pos]
    return True, f"Cuenta '{nombre}' eliminada junto con sus movimientos."
