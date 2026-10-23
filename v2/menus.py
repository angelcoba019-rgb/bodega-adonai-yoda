# =============================================================
# MÓDULO: menus.py  (CAPA DE PRESENTACIÓN)
# Es la única parte que conversa con el usuario: muestra menús,
# pide datos y presenta resultados. Las reglas y cálculos se
# delegan a cuentas.py y movimientos.py.
# =============================================================

import datos
import cuentas
import movimientos
from utilidades import (limpiar_terminal, pausar, titulo, formato_soles,
                        leer_entero, leer_real, leer_texto, leer_fecha, confirmar)


# =============================================================
# FUNCIONES DE APOYO DE LA PRESENTACIÓN
# =============================================================

def _mostrar_resultado(exito, mensaje):
    """Muestra el resultado de una operación con una marca visible."""
    print(("[OK] " if exito else "[X] ") + mensaje)


def _mostrar_tabla_cuentas(posiciones=None):
    """Imprime las cuentas indicadas (todas si no se indica ninguna)."""
    if posiciones is None:
        posiciones = range(len(datos.id_cuentas))
    print("ID".ljust(5) + "NOMBRE".ljust(26) + "TIPO".ljust(8)
          + "MONTO S/".rjust(15) + "  FECHA PAGO")
    print("-" * 66)
    for i in posiciones:
        etiqueta = "debe" if datos.tipos[i] == "Fiado" else "saldo"
        print(str(datos.id_cuentas[i]).ljust(5) + datos.nombres[i][:25].ljust(26)
              + datos.tipos[i].ljust(8) + etiqueta.ljust(6)
              + f"{datos.montos[i]:.2f}".rjust(9) + "  " + (datos.fechas_pago[i] or "-"))


def _seleccionar_cuenta(mensaje="Ingrese el ID de la cuenta: "):
    """Muestra las cuentas y devuelve un ID existente, o None."""
    if len(datos.id_cuentas) == 0:
        print("No hay cuentas registradas.")
        return None
    _mostrar_tabla_cuentas()
    id_cuenta = leer_entero("\n" + mensaje, minimo=1)
    if cuentas.buscar_posicion(id_cuenta) == -1:
        print("[X] No existe una cuenta con ese ID.")
        return None
    return id_cuenta


def _nombre_de(id_cuenta):
    return datos.nombres[cuentas.buscar_posicion(id_cuenta)]


# =============================================================
# 1. ADMINISTRAR CUENTAS
# =============================================================

def _crear_cuenta():
    titulo("Crear cuenta")
    nombre = leer_texto("Nombre del cliente o familia: ")
    print("Tipo de cuenta:  1. Fiado (compra al crédito)   2. Saldo (dinero a favor)")
    tipo = "Fiado" if leer_entero("Seleccione: ", 1, 2) == 1 else "Saldo"
    fecha = ""
    if tipo == "Fiado":
        fecha = leer_fecha("Fecha aproximada de pago dd/mm/aaaa (Enter para omitir): ")
    exito, mensaje = cuentas.crear_cuenta(nombre, tipo, fecha)
    _mostrar_resultado(exito, mensaje)


def _listar_cuentas():
    titulo("Lista de cuentas")
    if len(datos.id_cuentas) == 0:
        print("No hay cuentas registradas.")
        return
    _mostrar_tabla_cuentas()


def _buscar_cuenta():
    titulo("Buscar cuenta por nombre")
    texto = leer_texto("Escriba el nombre o parte de él: ")
    encontradas = cuentas.buscar_por_nombre(texto)
    if len(encontradas) == 0:
        print(f"No se encontraron cuentas que contengan '{texto}'.")
    else:
        print(f"Coincidencias: {len(encontradas)}\n")
        _mostrar_tabla_cuentas(encontradas)


def _editar_cuenta():
    titulo("Modificar cuenta")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    print("1. Cambiar nombre   2. Cambiar fecha aproximada de pago")
    if leer_entero("Seleccione: ", 1, 2) == 1:
        nuevo = leer_texto("Nuevo nombre: ")
        exito, mensaje = cuentas.cambiar_nombre(id_cuenta, nuevo)
        _mostrar_resultado(exito, mensaje)
    else:
        fecha = leer_fecha("Nueva fecha dd/mm/aaaa (Enter para quitarla): ")
        exito, mensaje = cuentas.cambiar_fecha_pago(id_cuenta, fecha)
        _mostrar_resultado(exito, mensaje)


def _ordenar_cuentas():
    titulo("Ordenar cuentas")
    if len(datos.id_cuentas) < 2:
        print("Se necesitan al menos dos cuentas para ordenar.")
        return
    print("1. Por nombre (A-Z, burbuja)   2. Por monto (mayor a menor, selección)")
    if leer_entero("Seleccione: ", 1, 2) == 1:
        cuentas.ordenar_por_nombre()
        criterio = "nombre"
    else:
        cuentas.ordenar_por_monto()
        criterio = "monto"
    _mostrar_resultado(True, f"Cuentas ordenadas por {criterio}.")
    _mostrar_tabla_cuentas()


def _eliminar_cuenta():
    titulo("Eliminar cuenta")
    id_cuenta = _seleccionar_cuenta("ID de la cuenta a eliminar: ")
    if id_cuenta is None:
        return
    if not confirmar(f"¿Eliminar la cuenta '{_nombre_de(id_cuenta)}' y sus movimientos?"):
        print("Eliminación cancelada.")
        return
    exito, mensaje = cuentas.eliminar_cuenta(id_cuenta)
    _mostrar_resultado(exito, mensaje)


def menu_cuentas():
    opciones = {1: _crear_cuenta, 2: _listar_cuentas, 3: _buscar_cuenta,
                4: _editar_cuenta, 5: _ordenar_cuentas, 6: _eliminar_cuenta}
    while True:
        titulo("Administrar cuentas")
        print("1. Crear cuenta\n2. Listar cuentas\n3. Buscar por nombre\n"
              "4. Modificar nombre o fecha de pago\n5. Ordenar cuentas\n"
              "6. Eliminar cuenta\n7. Volver al menú principal")
        opcion = leer_entero("Seleccione una opción: ", 1, 7)
        if opcion == 7:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# 2. COMPRAS Y MOVIMIENTOS
# =============================================================

def _registrar_compra():
    titulo("Registrar compra")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    concepto = leer_texto("Producto o concepto: ")
    monto = leer_real("Precio total S/: ")
    exito, mensaje = movimientos.registrar_compra(id_cuenta, concepto, monto)
    _mostrar_resultado(exito, mensaje)


def _ver_movimientos():
    titulo("Movimientos de una cuenta")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    filas = movimientos.movimientos_de_cuenta(id_cuenta)
    if len(filas) == 0:
        print("La cuenta no tiene movimientos.")
        return
    print()
    for f in filas:
        print(f"#{f[datos.COL_ID]}  {f[datos.COL_FECHA]}  {f[datos.COL_TIPO].ljust(10)}"
              f"  {f[datos.COL_CONCEPTO].ljust(22)}  {formato_soles(f[datos.COL_MONTO])}"
              f"  {f[datos.COL_ESTADO]}  {f[datos.COL_MOTIVO]}")
    pos = cuentas.buscar_posicion(id_cuenta)
    etiqueta = "Deuda actual" if datos.tipos[pos] == "Fiado" else "Saldo disponible"
    print(f"\n{etiqueta}: {formato_soles(datos.montos[pos])}")


def _anular_compra():
    titulo("Anular compra")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    compras = [f for f in movimientos.movimientos_de_cuenta(id_cuenta)
               if f[datos.COL_TIPO] == "COMPRA" and f[datos.COL_ESTADO] == "ACTIVO"]
    if len(compras) == 0:
        print("La cuenta no tiene compras vigentes para anular.")
        return
    print("\nCompras vigentes:")
    for f in compras:
        print(f"  #{f[datos.COL_ID]}  {f[datos.COL_FECHA]}  {f[datos.COL_CONCEPTO]}"
              f"  {formato_soles(f[datos.COL_MONTO])}")
    id_mov = leer_entero("ID de la compra a anular: ", minimo=1)
    if id_mov not in [f[datos.COL_ID] for f in compras]:
        print("[X] Esa compra no pertenece a la cuenta o no está vigente.")
        return
    motivo = leer_texto("Motivo de la anulación (ej. error de registro, devolución): ")
    if not confirmar(f"¿Confirma la anulación de la compra #{id_mov}?"):
        print("Anulación cancelada.")
        return
    exito, mensaje = movimientos.anular_compra(id_mov, motivo)
    _mostrar_resultado(exito, mensaje)


def menu_compras():
    opciones = {1: _registrar_compra, 2: _ver_movimientos, 3: _anular_compra}
    while True:
        titulo("Compras y movimientos")
        print("1. Registrar compra\n2. Ver movimientos de una cuenta\n"
              "3. Anular compra (con motivo)\n4. Volver al menú principal")
        opcion = leer_entero("Seleccione una opción: ", 1, 4)
        if opcion == 4:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# 3. PAGOS, DESCUENTOS Y DEPÓSITOS
# =============================================================

def _registrar_pago():
    titulo("Pago de deuda (Fiado)")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    monto = leer_real("Monto pagado S/: ")
    exito, mensaje = movimientos.registrar_pago(id_cuenta, monto)
    _mostrar_resultado(exito, mensaje)
    pos = cuentas.buscar_posicion(id_cuenta)
    if exito and datos.montos[pos] > 0:
        # Como en el cuaderno: tras un pago parcial se acuerda una nueva fecha.
        fecha = leer_fecha("Nueva fecha aproximada de pago (Enter para mantener): ")
        if fecha:
            exito, mensaje = cuentas.cambiar_fecha_pago(id_cuenta, fecha)
            _mostrar_resultado(exito, mensaje)


def _registrar_descuento():
    titulo("Descuento a la deuda (Fiado)")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    monto = leer_real("Monto del descuento S/: ")
    motivo = leer_texto("Motivo del descuento: ")
    exito, mensaje = movimientos.registrar_descuento(id_cuenta, monto, motivo)
    _mostrar_resultado(exito, mensaje)


def _registrar_deposito():
    titulo("Depósito a cuenta (Saldo)")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    monto = leer_real("Monto depositado S/: ")
    exito, mensaje = movimientos.registrar_deposito(id_cuenta, monto)
    _mostrar_resultado(exito, mensaje)


def menu_pagos():
    opciones = {1: _registrar_pago, 2: _registrar_descuento, 3: _registrar_deposito}
    while True:
        titulo("Pagos, descuentos y depósitos")
        print("1. Registrar pago de deuda (Fiado)\n2. Registrar descuento (Fiado)\n"
              "3. Registrar depósito (Saldo)\n4. Volver al menú principal")
        opcion = leer_entero("Seleccione una opción: ", 1, 4)
        if opcion == 4:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# MENÚ PRINCIPAL
# =============================================================

def menu_principal():
    while True:
        titulo("Bodega Adonai Yoda")
        print("1. Administrar cuentas\n2. Compras y movimientos\n"
              "3. Pagos, descuentos y depósitos\n4. Salir")
        opcion = leer_entero("Seleccione una opción: ", 1, 4)
        limpiar_terminal()
        if opcion == 1:
            menu_cuentas()
        elif opcion == 2:
            menu_compras()
        elif opcion == 3:
            menu_pagos()
        else:
            return
