# =============================================================
# MÓDULO: capa_presentacion/menus.py  (CAPA DE PRESENTACIÓN)
# Pantalla de acceso, menús y presentación de resultados. Las
# reglas y el acceso a la base de datos se delegan a la capa de
# negocio: aquí solo se pide, se muestra y se confirma.
# =============================================================

import os

from capa_negocio import (autenticacion, auditoria, cuentas, exportacion,
                          migracion, movimientos, reportes, sesion)
from capa_presentacion.consola import (limpiar_terminal, pausar, titulo, formato_soles,
                                       leer_entero, leer_real, leer_texto, leer_fecha,
                                       leer_clave, confirmar, mostrar_resultado)

MAX_INTENTOS_PANTALLA = 3


# =============================================================
# ACCESO AL SISTEMA
# =============================================================

def _registrar_administrador():
    titulo("Configuración inicial")
    print("No hay usuarios registrados. Cree la cuenta del ADMINISTRADOR.")
    print("Usuario: 3-20 caracteres (letras, números, punto o guion bajo).")
    print("Contraseña: 8-64 caracteres, combinando letras y números.\n")
    while True:
        usuario = leer_texto("Usuario administrador: ", largo_maximo=20)
        clave = leer_clave("Contraseña: ")
        if clave != leer_clave("Repita la contraseña: "):
            print("[X] Las contraseñas no coinciden.\n")
            continue
        exito, mensaje = autenticacion.crear_administrador_inicial(usuario, clave)
        mostrar_resultado(exito, mensaje)
        if exito:
            return
        print()


def pantalla_acceso():
    """Devuelve True si el usuario inició sesión correctamente."""
    if not autenticacion.hay_usuarios():
        _registrar_administrador()
    titulo("Iniciar sesión")
    for intento in range(1, MAX_INTENTOS_PANTALLA + 1):
        usuario = leer_texto("Usuario: ", largo_maximo=30)
        clave = leer_clave("Contraseña: ")
        exito, mensaje = autenticacion.iniciar_sesion(usuario, clave)
        mostrar_resultado(exito, mensaje)
        if exito:
            return True
        restantes = MAX_INTENTOS_PANTALLA - intento
        if restantes > 0:
            print(f"Le quedan {restantes} intento(s).\n")
    print("Demasiados intentos. El programa se cerrará.")
    return False


def _ofrecer_migracion():
    if sesion.es_admin() and migracion.hay_datos_por_migrar():
        print("\nSe encontraron los archivos CSV de la versión 3.0 (cuentas.csv).")
        if confirmar("¿Desea importarlos a la base de datos SQLite?"):
            mostrar_resultado(*migracion.importar_csv_v3())


# =============================================================
# APOYO
# =============================================================

def _mostrar_tabla_cuentas(lista):
    print("ID".ljust(5) + "NOMBRE".ljust(26) + "TIPO".ljust(8)
          + "MONTO S/".rjust(15) + "  FECHA PAGO")
    print("-" * 66)
    for c in lista:
        etiqueta = "debe" if c["tipo"] == "Fiado" else "saldo"
        print(str(c["id"]).ljust(5) + c["nombre"][:25].ljust(26) + c["tipo"].ljust(8)
              + etiqueta.ljust(6) + f"{c['monto']:.2f}".rjust(9) + "  " + (c["fecha_pago"] or "-"))


def _seleccionar_cuenta(mensaje="Ingrese el ID de la cuenta: "):
    lista = cuentas.listar()
    if not lista:
        print("No hay cuentas registradas.")
        return None
    _mostrar_tabla_cuentas(lista)
    id_cuenta = leer_entero("\n" + mensaje, minimo=1)
    if cuentas.obtener(id_cuenta) is None:
        print("[X] No existe una cuenta con ese ID.")
        return None
    return id_cuenta


def _imprimir(lineas):
    print()
    for linea in lineas:
        print(linea)


# =============================================================
# 1. ADMINISTRAR CUENTAS
# =============================================================

def _crear_cuenta():
    titulo("Crear cuenta")
    nombre = leer_texto("Nombre del cliente o familia: ", largo_maximo=60)
    print("Tipo de cuenta:  1. Fiado (compra al crédito)   2. Saldo (dinero a favor)")
    tipo = "Fiado" if leer_entero("Seleccione: ", 1, 2) == 1 else "Saldo"
    fecha = ""
    if tipo == "Fiado":
        fecha = leer_fecha("Fecha aproximada de pago dd/mm/aaaa (Enter para omitir): ")
    mostrar_resultado(*cuentas.crear_cuenta(nombre, tipo, fecha))


def _listar_cuentas():
    titulo("Lista de cuentas")
    lista = cuentas.listar()
    if not lista:
        print("No hay cuentas registradas.")
    else:
        _mostrar_tabla_cuentas(lista)


def _buscar_cuenta():
    titulo("Buscar cuenta por nombre")
    texto = leer_texto("Escriba el nombre o parte de él: ", largo_maximo=60)
    encontradas = cuentas.buscar_por_nombre(texto)
    if not encontradas:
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
        nuevo = leer_texto("Nuevo nombre: ", largo_maximo=60)
        mostrar_resultado(*cuentas.cambiar_nombre(id_cuenta, nuevo))
    else:
        fecha = leer_fecha("Nueva fecha dd/mm/aaaa (Enter para quitarla): ")
        mostrar_resultado(*cuentas.cambiar_fecha_pago(id_cuenta, fecha))


def _ordenar_cuentas():
    titulo("Ordenar cuentas")
    lista = cuentas.listar()
    if len(lista) < 2:
        print("Se necesitan al menos dos cuentas para ordenar.")
        return
    print("1. Por nombre (A-Z, burbuja)   2. Por monto (mayor a menor, selección)")
    if leer_entero("Seleccione: ", 1, 2) == 1:
        _mostrar_tabla_cuentas(cuentas.ordenar_por_nombre(lista))
    else:
        _mostrar_tabla_cuentas(cuentas.ordenar_por_monto(lista))


def _eliminar_cuenta():
    titulo("Eliminar cuenta (solo administrador)")
    if not sesion.es_admin():
        mostrar_resultado(*cuentas.eliminar_cuenta(0))           # queda auditado
        return
    id_cuenta = _seleccionar_cuenta("ID de la cuenta a eliminar: ")
    if id_cuenta is None:
        return
    nombre = cuentas.obtener(id_cuenta)["nombre"]
    if not confirmar(f"¿Eliminar la cuenta '{nombre}' y sus movimientos?"):
        print("Eliminación cancelada.")
        return
    mostrar_resultado(*cuentas.eliminar_cuenta(id_cuenta))


def menu_cuentas():
    opciones = {1: _crear_cuenta, 2: _listar_cuentas, 3: _buscar_cuenta,
                4: _editar_cuenta, 5: _ordenar_cuentas, 6: _eliminar_cuenta}
    while True:
        titulo("Administrar cuentas")
        print("1. Crear cuenta\n2. Listar cuentas\n3. Buscar por nombre\n"
              "4. Modificar nombre o fecha de pago\n5. Ordenar cuentas\n"
              "6. Eliminar cuenta (ADMIN)\n7. Volver al menú principal")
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
    concepto = leer_texto("Producto o concepto: ", largo_maximo=80)
    monto = leer_real("Precio total S/: ")
    mostrar_resultado(*movimientos.registrar_compra(id_cuenta, concepto, monto))


def _ver_movimientos():
    titulo("Estado de cuenta")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    _imprimir(reportes.estado_de_cuenta(id_cuenta)[1])


def _anular_compra():
    titulo("Anular compra (solo administrador)")
    if not sesion.es_admin():
        mostrar_resultado(*movimientos.anular_compra(0, "-"))    # queda auditado
        return
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    compras = [f for f in movimientos.movimientos_de_cuenta(id_cuenta)
               if f["tipo"] == "COMPRA" and f["estado"] == "ACTIVO"]
    if not compras:
        print("La cuenta no tiene compras vigentes para anular.")
        return
    print("\nCompras vigentes:")
    for f in compras:
        print(f"  #{f['id']}  {f['fecha']}  {f['concepto']}  {formato_soles(f['monto'])}")
    id_mov = leer_entero("ID de la compra a anular: ", minimo=1)
    if id_mov not in [f["id"] for f in compras]:
        print("[X] Esa compra no pertenece a la cuenta o no está vigente.")
        return
    motivo = leer_texto("Motivo de la anulación (ej. error de registro, devolución): ")
    if not confirmar(f"¿Confirma la anulación de la compra #{id_mov}?"):
        print("Anulación cancelada.")
        return
    mostrar_resultado(*movimientos.anular_compra(id_mov, motivo))


def menu_compras():
    opciones = {1: _registrar_compra, 2: _ver_movimientos, 3: _anular_compra}
    while True:
        titulo("Compras y movimientos")
        print("1. Registrar compra\n2. Ver estado de cuenta\n"
              "3. Anular compra con motivo (ADMIN)\n4. Volver al menú principal")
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
    mostrar_resultado(exito, mensaje)
    if exito and cuentas.obtener(id_cuenta)["monto"] > 0:
        # Como en el cuaderno: tras un pago parcial se acuerda una nueva fecha.
        fecha = leer_fecha("Nueva fecha aproximada de pago (Enter para mantener): ")
        if fecha:
            mostrar_resultado(*cuentas.cambiar_fecha_pago(id_cuenta, fecha))


def _registrar_descuento():
    titulo("Descuento a la deuda (solo administrador)")
    if not sesion.es_admin():
        mostrar_resultado(*movimientos.registrar_descuento(0, 1, "-"))
        return
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    monto = leer_real("Monto del descuento S/: ")
    motivo = leer_texto("Motivo del descuento: ")
    mostrar_resultado(*movimientos.registrar_descuento(id_cuenta, monto, motivo))


def _registrar_deposito():
    titulo("Depósito a cuenta (Saldo)")
    id_cuenta = _seleccionar_cuenta()
    if id_cuenta is None:
        return
    monto = leer_real("Monto depositado S/: ")
    mostrar_resultado(*movimientos.registrar_deposito(id_cuenta, monto))


def menu_pagos():
    opciones = {1: _registrar_pago, 2: _registrar_descuento, 3: _registrar_deposito}
    while True:
        titulo("Pagos, descuentos y depósitos")
        print("1. Registrar pago de deuda (Fiado)\n2. Registrar descuento (ADMIN)\n"
              "3. Registrar depósito (Saldo)\n4. Volver al menú principal")
        opcion = leer_entero("Seleccione una opción: ", 1, 4)
        if opcion == 4:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# 4. REPORTES Y EXPORTACIÓN
# =============================================================

def _elegir_formatos():
    print("Formato:  1. CSV  2. JSON  3. TXT  4. BIN (binario)  5. PDF  6. Todos")
    opcion = leer_entero("Seleccione: ", 1, 6)
    return list(exportacion.FORMATOS) if opcion == 6 else [exportacion.FORMATOS[opcion - 1]]


def _exportar():
    titulo("Exportar datos")
    print("¿Qué desea exportar?\n1. Lista de cuentas\n2. Estado de cuenta de un cliente\n"
          "3. Auditoría - historial de cambios (ADMIN)")
    opcion = leer_entero("Seleccione: ", 1, 3)
    if opcion == 1:
        dataset = reportes.dataset_cuentas()
    elif opcion == 2:
        id_cuenta = _seleccionar_cuenta()
        if id_cuenta is None:
            return
        dataset = reportes.dataset_estado_cuenta(id_cuenta)
    else:
        dataset = reportes.dataset_auditoria()
        if dataset is None:
            print("[X] Permiso denegado: la auditoría es solo para el administrador.")
            return
    exito, resultado = exportacion.exportar(dataset, _elegir_formatos())
    if not exito:
        mostrar_resultado(False, resultado)
        return
    print(f"[OK] Se crearon {len(resultado)} archivo(s) en datos/exportaciones:")
    for ruta in resultado:
        print("   - " + os.path.basename(ruta))


def _verificar_binario():
    titulo("Leer archivo binario exportado")
    carpeta = exportacion.CARPETA_EXPORTACIONES
    archivos = sorted(a for a in os.listdir(carpeta) if a.endswith(".bin")) \
        if os.path.isdir(carpeta) else []
    if not archivos:
        print("No hay archivos .bin exportados.")
        return
    for i, nombre in enumerate(archivos, start=1):
        print(f"{i}. {nombre}")
    elegido = archivos[leer_entero("Seleccione: ", 1, len(archivos)) - 1]
    try:
        dataset = exportacion.leer_binario(os.path.join(carpeta, elegido))
    except (ValueError, OSError) as error:
        print(f"[X] {error}")
        return
    dataset["resumen"] = [f"Archivo leído correctamente: {len(dataset['filas'])} registros."]
    _imprimir(exportacion.tabla_en_texto(dataset, ancho_maximo=110))


def _cobros_pendientes():
    titulo("Cobros vencidos o próximos")
    alertas = reportes.cobros_pendientes()
    if not alertas:
        print(f"No hay cobros vencidos ni por vencer en {reportes.DIAS_AVISO} días.")
        return
    for cuenta, dias in alertas:
        if dias < 0:
            estado = f"VENCIDO hace {-dias} día(s)"
        elif dias == 0:
            estado = "VENCE HOY"
        else:
            estado = f"vence en {dias} día(s)"
        print(f"{cuenta['nombre'][:24].ljust(25)} {formato_soles(cuenta['monto']).rjust(12)}"
              f"  {cuenta['fecha_pago']}  {estado}")


def menu_reportes():
    opciones = {1: _ver_movimientos, 2: lambda: _imprimir(reportes.resumen_general()),
                3: _cobros_pendientes, 4: _exportar, 5: _verificar_binario}
    while True:
        titulo("Reportes y exportación")
        print("1. Estado de cuenta en pantalla\n2. Resumen general del negocio\n"
              "3. Cobros vencidos o próximos\n4. Exportar (CSV, JSON, TXT, BIN, PDF)\n"
              "5. Leer un archivo binario exportado\n6. Volver al menú principal")
        opcion = leer_entero("Seleccione una opción: ", 1, 6)
        if opcion == 6:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# 5. SEGURIDAD Y AUDITORÍA
# =============================================================

def _ver_auditoria():
    titulo("Auditoría - historial de cambios")
    print("Filtrar por acción:  0. Todas")
    for i, accion in enumerate(auditoria.ACCIONES, start=1):
        print(f"  {i}. {accion}")
    opcion = leer_entero("Seleccione: ", 0, len(auditoria.ACCIONES))
    accion = "" if opcion == 0 else auditoria.ACCIONES[opcion - 1]
    usuario = leer_texto("Filtrar por usuario (Enter = todos): ", obligatorio=False, largo_maximo=30)
    registros = auditoria.consultar(30, usuario, accion)
    if not registros:
        print("No hay registros con ese filtro.")
        return
    print("\n" + "FECHA Y HORA".ljust(20) + "USUARIO".ljust(14) + "ACCIÓN".ljust(16) + "DETALLE")
    print("-" * 100)
    for r in reversed(registros):          # del más antiguo al más reciente
        print(r["fecha_hora"].ljust(20) + r["usuario"][:13].ljust(14)
              + r["accion"].ljust(16) + f"[{r['tabla']}] {r['detalle']}"[:62])


def _crear_usuario():
    titulo("Registrar usuario")
    usuario = leer_texto("Nuevo usuario: ", largo_maximo=20)
    print("Rol:  1. VENDEDOR (registra compras, pagos y depósitos)   2. ADMIN")
    rol = sesion.ROL_VENDEDOR if leer_entero("Seleccione: ", 1, 2) == 1 else sesion.ROL_ADMIN
    clave = leer_clave("Contraseña (8+ caracteres, letras y números): ")
    if clave != leer_clave("Repita la contraseña: "):
        print("[X] Las contraseñas no coinciden.")
        return
    mostrar_resultado(*autenticacion.crear_usuario(usuario, clave, rol))


def _listar_usuarios():
    titulo("Usuarios")
    print("USUARIO".ljust(22) + "ROL".ljust(10) + "ESTADO".ljust(11) + "CREADO")
    print("-" * 64)
    for u in autenticacion.listar_usuarios():
        estado = "activo" if u["activo"] else "BLOQUEADO"
        print(u["usuario"].ljust(22) + u["rol"].ljust(10) + estado.ljust(11) + u["creado_en"])


def _bloquear_usuario():
    titulo("Bloquear o desbloquear usuario")
    _listar_usuarios()
    usuario = leer_texto("\nUsuario: ", largo_maximo=30)
    activar = leer_entero("1. Desbloquear   2. Bloquear: ", 1, 2) == 1
    mostrar_resultado(*autenticacion.cambiar_estado_usuario(usuario, activar))


def _cambiar_clave():
    titulo("Cambiar mi contraseña")
    actual = leer_clave("Contraseña actual: ")
    nueva = leer_clave("Nueva contraseña: ")
    if nueva != leer_clave("Repita la nueva contraseña: "):
        print("[X] Las contraseñas no coinciden.")
        return
    mostrar_resultado(*autenticacion.cambiar_clave(actual, nueva))


def menu_seguridad():
    while True:
        titulo("Seguridad y auditoría")
        if sesion.es_admin():
            opciones = {1: _ver_auditoria, 2: _crear_usuario, 3: _listar_usuarios,
                        4: _bloquear_usuario, 5: _cambiar_clave}
            print("1. Ver auditoría (historial de cambios)\n2. Registrar usuario\n"
                  "3. Listar usuarios\n4. Bloquear o desbloquear usuario\n"
                  "5. Cambiar mi contraseña\n6. Volver al menú principal")
            salir = 6
        else:
            opciones = {1: _cambiar_clave}
            print("1. Cambiar mi contraseña\n2. Volver al menú principal")
            salir = 2
        opcion = leer_entero("Seleccione una opción: ", 1, salir)
        if opcion == salir:
            limpiar_terminal()
            return
        opciones[opcion]()
        pausar()


# =============================================================
# MENÚ PRINCIPAL
# =============================================================

def menu_principal():
    _ofrecer_migracion()
    while True:
        titulo("Bodega Adonai Yoda")
        print(f"Sesión: {sesion.usuario()} [{sesion.rol()}]\n")
        print("1. Administrar cuentas\n2. Compras y movimientos\n"
              "3. Pagos, descuentos y depósitos\n4. Reportes y exportación\n"
              "5. Seguridad y auditoría\n6. Cerrar sesión y salir")
        opcion = leer_entero("Seleccione una opción: ", 1, 6)
        limpiar_terminal()
        if opcion == 1:
            menu_cuentas()
        elif opcion == 2:
            menu_compras()
        elif opcion == 3:
            menu_pagos()
        elif opcion == 4:
            menu_reportes()
        elif opcion == 5:
            menu_seguridad()
        else:
            return
