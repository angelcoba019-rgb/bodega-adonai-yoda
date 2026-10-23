# =============================================================
# PROYECTO: BODEGA ADONAI YODA - Gestión de cuentas Fiado y Saldo
# Curso: Fundamentos de Programación - CIIN1205P (UPN, 2026-2)
# Versión 1: programa base de un solo archivo con arreglos
# paralelos, validaciones y correcciones a la versión del avance.
# =============================================================

import os

# 1. VARIABLES Y LISTAS

# Listas para almacenar las cuentas.
id_cuentas = []
nombres = []
tipos = []
montos = []

# Listas para almacenar las ventas.
id_ventas = []
id_cuenta_venta = []
conceptos = []
precios = []

# Cantidad máxima de registros permitidos.
MAX_CUENTAS = 50
MAX_VENTAS = 100

# Identificadores para las cuentas y las ventas.
siguiente_id = 1
siguiente_id_venta = 1

# 2. FUNCIONES AUXILIARES

def leer_entero(mensaje):
    """Solicita un número entero y valida la entrada."""
    while True:
        try:
            valor = int(input(mensaje))
            return valor
        except ValueError:
            print("Error: debe ingresar un número entero.")

def leer_real(mensaje):
    """Solicita un número decimal y valida la entrada."""
    while True:
        try:
            entrada = input(mensaje).strip().replace(",", ".")
            valor = round(float(entrada), 2)   # montos con 2 decimales
            return valor
        except ValueError:
            print("Error: debe ingresar un número válido.")

def limpiar_terminal():
    """Limpia la consola con el comando del sistema operativo."""
    os.system("cls" if os.name == "nt" else "clear")

def normalizar_nombre(texto):
    """Quita espacios repetidos y pone mayúscula inicial: 'ana  ROJAS' -> 'Ana Rojas'."""
    return " ".join(texto.split()).title()

def nombre_repetido(nombre):
    """Comprueba si ya existe una cuenta con el mismo nombre."""
    for registrado in nombres:
        if registrado.lower() == nombre.lower():
            return True
    return False

def pausar():
    input("\nPresione Enter para continuar...")
    limpiar_terminal()

# 3. ADMINISTRACIÓN DE CUENTAS

def crear_cuenta():
    global siguiente_id

    if len(id_cuentas) >= MAX_CUENTAS:
        print(f"No se pueden crear más de {MAX_CUENTAS} cuentas.")
        return

    nombre = normalizar_nombre(input("Ingrese el nombre del cliente: "))

    if nombre == "":
        print("El nombre no puede estar vacío.")
        return

    if nombre_repetido(nombre):
        print("Ya existe una cuenta con ese nombre.")
        return

    print("\nTipo de cuenta:")
    print("1. Fiado")
    print("2. Saldo")

    while True:
        tipo_cuenta = leer_entero("Seleccione el tipo de cuenta: ")

        if tipo_cuenta == 1:
            tipo = "Fiado"
            break
        elif tipo_cuenta == 2:
            tipo = "Saldo"
            break
        else:
            print("Opción no válida. Seleccione 1 o 2.")

    # Registramos los datos en sus respectivas listas.
    id_cuentas.append(siguiente_id)
    nombres.append(nombre)
    tipos.append(tipo)
    montos.append(0.0)

    print("\nCuenta creada correctamente.")
    print(f"ID asignado: {siguiente_id}")

    siguiente_id += 1

def consultar_cuentas():
    if len(id_cuentas) == 0:
        print("No hay cuentas registradas.")
        return

    print("\n===== LISTA DE CUENTAS =====")

    for i in range(len(id_cuentas)):
        print(f"ID: {id_cuentas[i]}")
        print(f"Nombre: {nombres[i]}")
        print(f"Tipo: {tipos[i]}")

        if tipos[i] == "Fiado":
            print(f"Deuda actual: S/ {montos[i]:.2f}")
        else:
            print(f"Saldo disponible: S/ {montos[i]:.2f}")

        print("---------------------------")

def ordenar_cuentas():
    if len(id_cuentas) == 0:
        print("No hay cuentas para ordenar.")
        return
    
    # Ordenamiento de burbuja (Bubble sort) para los arreglos paralelos
    n = len(id_cuentas)
    for i in range(n):
        for j in range(0, n-i-1):
            if nombres[j].lower() > nombres[j+1].lower():
                # Intercambiar posiciones en todos los arreglos para mantener la relación
                nombres[j], nombres[j+1] = nombres[j+1], nombres[j]
                id_cuentas[j], id_cuentas[j+1] = id_cuentas[j+1], id_cuentas[j]
                tipos[j], tipos[j+1] = tipos[j+1], tipos[j]
                montos[j], montos[j+1] = montos[j+1], montos[j]
                
    print("\nCuentas ordenadas alfabéticamente por nombre de manera exitosa.")

def eliminar_cuenta():
    if len(id_cuentas) == 0:
        print("No hay cuentas para eliminar.")
        return

    print("\n===== ELIMINAR CUENTA =====")

    for i in range(len(id_cuentas)):
        print(f"ID: {id_cuentas[i]} - {nombres[i]} - {tipos[i]}")

    id_eliminar = leer_entero("\nIngrese el ID de la cuenta que desea eliminar: ")

    if id_eliminar not in id_cuentas:
        print("No existe una cuenta con ese ID.")
        return

    # Buscamos la posición de la cuenta.
    posicion = id_cuentas.index(id_eliminar)

    # No se elimina una cuenta con dinero pendiente.
    if montos[posicion] != 0:
        print(f"No se puede eliminar: la cuenta tiene S/ {montos[posicion]:.2f} pendientes.")
        return

    print(f"\nCuenta seleccionada: {nombres[posicion]}")
    print(f"Tipo: {tipos[posicion]}")

    confirmar = input("¿Confirma la eliminación? (SI/NO): ").strip().upper()

    if confirmar != "SI":
        print("Eliminación cancelada.")
        return

    # Eliminamos las ventas relacionadas con esta cuenta.
    # Se recorre de atrás hacia adelante para no saltar
    # registros cuando una venta es eliminada.
    for i in range(len(id_ventas) - 1, -1, -1):
        if id_cuenta_venta[i] == id_eliminar:
            del id_ventas[i]
            del id_cuenta_venta[i]
            del conceptos[i]
            del precios[i]

    # Eliminamos los datos de la cuenta.
    del id_cuentas[posicion]
    del nombres[posicion]
    del tipos[posicion]
    del montos[posicion]

    print("Cuenta y sus ventas asociadas eliminadas correctamente.")

def menu_cuentas():
    while True:
        print("\n===== ADMINISTRAR CUENTAS =====")
        print("1. Crear cuenta")
        print("2. Consultar cuentas")
        print("3. Ordenar cuentas (Alfabéticamente)")
        print("4. Eliminar cuenta")
        print("5. Volver al menú principal")

        opcion = leer_entero("Seleccione una opción: ")

        if opcion == 1:
            crear_cuenta()
            pausar()
        elif opcion == 2:
            consultar_cuentas()
            pausar()
        elif opcion == 3:
            ordenar_cuentas()
            pausar()
        elif opcion == 4:
            eliminar_cuenta()
            pausar()
        elif opcion == 5:
            limpiar_terminal()
            break
        else:
            print("Opción no válida.")
            pausar()

# 4. ADMINISTRACIÓN DE VENTAS

def registrar_venta():
    """Registra una venta: aumenta la deuda (Fiado) o descuenta el saldo (Saldo)."""
    global siguiente_id_venta

    if len(id_cuentas) == 0:
        print("No hay cuentas registradas.")
        return

    if len(id_ventas) >= MAX_VENTAS:
        print("Se alcanzó el límite de ventas.")
        return

    print("\n===== CUENTAS DISPONIBLES =====")

    for i in range(len(id_cuentas)):
        print(f"ID: {id_cuentas[i]} - {nombres[i]} - {tipos[i]}")
    
    # Búsqueda de la cuenta
    id_buscado = leer_entero("\nIngrese el ID de la cuenta: ")

    if id_buscado not in id_cuentas:
        print("El ID ingresado no existe.")
        return

    posicion = id_cuentas.index(id_buscado)

    # Validación de datos
    concepto = input("Ingrese el concepto de la venta: ").strip()

    if concepto == "":
        print("El concepto no puede estar vacío.")
        return

    precio_venta = leer_real("Ingrese el precio total: ")

    if precio_venta <= 0:
        print("El precio debe ser mayor que cero.")
        return

    # Una cuenta de tipo Saldo no puede gastar más dinero del que tiene disponible.
    if tipos[posicion] == "Saldo" and precio_venta > montos[posicion]:
        print("Saldo insuficiente. Venta no registrada.")
        return

    # Registramos la venta.
    id_ventas.append(siguiente_id_venta)
    id_cuenta_venta.append(id_buscado)
    conceptos.append(concepto)
    precios.append(precio_venta)

    # Actualizamos la deuda o el saldo de la cuenta.
    if tipos[posicion] == "Fiado":
        montos[posicion] = round(montos[posicion] + precio_venta, 2)
    else:
        montos[posicion] = round(montos[posicion] - precio_venta, 2)

    print("\nVenta registrada correctamente.")
    print(f"ID de venta: {siguiente_id_venta}")

    siguiente_id_venta += 1

def consultar_ventas():
    if len(id_ventas) == 0:
        print("No hay ventas registradas.")
        return

    print("\n===== CUENTAS REGISTRADAS =====")

    for i in range(len(id_cuentas)):
        print(f"ID: {id_cuentas[i]} - {nombres[i]}")

    id_buscado = leer_entero("\nIngrese el ID de la cuenta: ")

    if id_buscado not in id_cuentas:
        print("No existe una cuenta con ese ID.")
        return

    posicion = id_cuentas.index(id_buscado)

    print(f"\n===== VENTAS DE {nombres[posicion]} =====")

    ventas_encontradas = 0

    for i in range(len(id_ventas)):
        if id_cuenta_venta[i] == id_buscado:
            print(f"ID Venta: {id_ventas[i]} | {conceptos[i]} - S/ {precios[i]:.2f}")
            ventas_encontradas += 1

    if ventas_encontradas == 0:
        print("Esta cuenta no tiene ventas registradas.")

    etiqueta = "Deuda actual" if tipos[posicion] == "Fiado" else "Saldo disponible"
    print(f"{etiqueta}: S/ {montos[posicion]:.2f}")

def eliminar_venta():
    if len(id_ventas) == 0:
        print("No hay ventas registradas.")
        return

    print("\n===== ELIMINAR VENTA =====")
    id_eliminar = leer_entero("Ingrese el ID de la venta que desea anular: ")

    if id_eliminar not in id_ventas:
        print("No existe una venta con ese ID.")
        return

    # Buscar la posición de la venta
    pos_venta = id_ventas.index(id_eliminar)
    id_cuenta = id_cuenta_venta[pos_venta]
    precio_venta = precios[pos_venta]
    concepto = conceptos[pos_venta]

    print(f"\nVenta encontrada: {concepto} - S/ {precio_venta:.2f}")
    confirmar = input("¿Confirma la anulación de esta venta? (SI/NO): ").strip().upper()

    if confirmar != "SI":
        print("Anulación cancelada.")
        return

    # Revertir el impacto económico en la cuenta
    if id_cuenta in id_cuentas:
        pos_cuenta = id_cuentas.index(id_cuenta)
        if tipos[pos_cuenta] == "Fiado":
            if precio_venta > montos[pos_cuenta]:
                print("No se puede anular: esa venta ya fue pagada.")
                return
            montos[pos_cuenta] = round(montos[pos_cuenta] - precio_venta, 2)
        else:
            montos[pos_cuenta] = round(montos[pos_cuenta] + precio_venta, 2)

    # Eliminar los registros de los arreglos
    del id_ventas[pos_venta]
    del id_cuenta_venta[pos_venta]
    del conceptos[pos_venta]
    del precios[pos_venta]

    print("Venta anulada y cuenta actualizada correctamente.")

def menu_ventas():
    while True:
        print("\n===== ADMINISTRAR VENTAS =====")
        print("1. Registrar venta")
        print("2. Consultar ventas")
        print("3. Eliminar venta")
        print("4. Volver al menú principal")

        opcion = leer_entero("Seleccione una opción: ")

        if opcion == 1:
            registrar_venta()
            pausar()
        elif opcion == 2:
            consultar_ventas()
            pausar()
        elif opcion == 3:
            eliminar_venta()
            pausar()
        elif opcion == 4:
            limpiar_terminal()
            break
        else:
            print("Opción no válida.")
            pausar()

# 5. GESTIÓN DE DEUDAS Y SALDOS

def gestionar_deudas_saldos():
    if len(id_cuentas) == 0:
        print("No hay cuentas registradas para gestionar.")
        return

    print("\n===== GESTIÓN DE DEUDAS Y SALDOS =====")
    for i in range(len(id_cuentas)):
        estado = "Deuda" if tipos[i] == "Fiado" else "Saldo"
        print(f"ID: {id_cuentas[i]} - {nombres[i]} ({tipos[i]}) - {estado}: S/ {montos[i]:.2f}")

    id_buscado = leer_entero("\nIngrese el ID de la cuenta a gestionar: ")

    if id_buscado not in id_cuentas:
        print("El ID ingresado no existe.")
        return

    posicion = id_cuentas.index(id_buscado)
    tipo = tipos[posicion]

    if tipo == "Fiado":
        print("\n--- PAGO DE DEUDA ---")
        print(f"Deuda actual de {nombres[posicion]}: S/ {montos[posicion]:.2f}")
        pago = leer_real("Ingrese el monto a pagar: ")
        
        if pago <= 0:
            print("El pago debe ser mayor que cero.")
            return

        if pago > montos[posicion]:
            print(f"El pago no puede superar la deuda (S/ {montos[posicion]:.2f}).")
            return

        montos[posicion] = round(montos[posicion] - pago, 2)
        print(f"Pago registrado con éxito. Nueva deuda: S/ {montos[posicion]:.2f}")

    elif tipo == "Saldo":
        print("\n--- DEPÓSITO A CUENTA ---")
        print(f"Saldo actual de {nombres[posicion]}: S/ {montos[posicion]:.2f}")
        deposito = leer_real("Ingrese el monto a depositar: ")
        
        if deposito <= 0:
            print("El depósito debe ser mayor que cero.")
            return
            
        montos[posicion] = round(montos[posicion] + deposito, 2)
        print(f"Depósito registrado con éxito. Nuevo saldo: S/ {montos[posicion]:.2f}")

# 6. MENÚ PRINCIPAL
# Los menús organizan las operaciones por módulos. El ciclo principal mantiene la ejecución hasta
# que el usuario selecciona la opción de salida.
def menu_principal():
    limpiar_terminal()

    while True:
        print("\n===== BODEGA ADONAI YODA =====")
        print("1. Administrar cuentas")
        print("2. Administrar ventas")
        print("3. Gestionar deudas y saldos")
        print("4. Salir")

        opcion = leer_entero("Seleccione una opción: ")

        if opcion == 1:
            menu_cuentas()
        elif opcion == 2:
            menu_ventas()
        elif opcion == 3:
            gestionar_deudas_saldos()
            pausar()
        elif opcion == 4:
            print("Gracias por usar el sistema. Hasta pronto.")
            break
        else:
            print("Opción no válida. Intente nuevamente.")
            pausar()

# 7. INICIO DEL PROGRAMA
# Solo se ejecuta si el archivo se abre directamente.

if __name__ == "__main__":
    menu_principal()