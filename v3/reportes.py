# =============================================================
# MÓDULO: reportes.py  (CAPA DE LÓGICA DE NEGOCIO)
# Construye estados de cuenta, resúmenes y alertas de cobro.
# Devuelve listas de cadenas: la capa de presentación decide si
# las muestra en pantalla o las guarda en un archivo .txt.
# Temas aplicados: recursividad (7), variable nonlocal (2.3),
# formato de cadenas con ljust/rjust (4.2), fechas.
# =============================================================

from datetime import date

import datos
from cuentas import buscar_posicion
from movimientos import movimientos_de_cuenta
from utilidades import texto_a_fecha

ANCHO = 64
DIAS_AVISO = 3      # días de anticipación para avisar un cobro


def sumar_recursivo(valores, indice=0):
    """Suma una lista de forma recursiva.
    Caso base: el índice llegó al final -> 0.
    Caso recursivo: valor actual + suma del resto de la lista."""
    if indice >= len(valores):
        return 0.0
    return valores[indice] + sumar_recursivo(valores, indice + 1)


def _totales_por_tipo(filas):
    """Agrupa los montos ACTIVOS por tipo de movimiento y los suma."""
    totales = {}
    for tipo in ("COMPRA", "PAGO", "DESCUENTO", "DEPOSITO"):
        montos = [f[datos.COL_MONTO] for f in filas
                  if f[datos.COL_TIPO] == tipo and f[datos.COL_ESTADO] == "ACTIVO"]
        totales[tipo] = round(sumar_recursivo(montos), 2)
    return totales


def estado_de_cuenta(id_cuenta):
    """Devuelve (exito, lineas) con el detalle de una cuenta."""
    pos = buscar_posicion(id_cuenta)
    if pos == -1:
        return False, ["No existe una cuenta con ese ID."]

    tipo = datos.tipos[pos]
    filas = movimientos_de_cuenta(id_cuenta)
    lineas = ["BODEGA ADONAI YODA - ESTADO DE CUENTA".center(ANCHO),
              "=" * ANCHO,
              f"Cuenta: {datos.nombres[pos]} (ID {id_cuenta})   Tipo: {tipo}"]
    if tipo == "Fiado":
        fecha = datos.fechas_pago[pos] or "sin fecha registrada"
        lineas.append(f"Fecha aproximada de pago: {fecha}")
    lineas.append("-" * ANCHO)
    lineas.append("ID".ljust(5) + "FECHA".ljust(17) + "TIPO".ljust(11)
                  + "CONCEPTO".ljust(21) + "MONTO".rjust(10))
    lineas.append("-" * ANCHO)

    if len(filas) == 0:
        lineas.append("Sin movimientos registrados.")
    for f in filas:
        concepto = f[datos.COL_CONCEPTO]
        if len(concepto) > 20:
            concepto = concepto[:17] + "..."           # recorte de cadena
        marca = " (A)" if f[datos.COL_ESTADO] == "ANULADA" else ""
        lineas.append(str(f[datos.COL_ID]).ljust(5) + f[datos.COL_FECHA].ljust(17)
                      + f[datos.COL_TIPO].ljust(11) + concepto.ljust(21)
                      + f"{f[datos.COL_MONTO]:.2f}".rjust(10) + marca)
        if f[datos.COL_MOTIVO]:
            lineas.append("     Motivo: " + f[datos.COL_MOTIVO])

    t = _totales_por_tipo(filas)
    lineas.append("-" * ANCHO)
    lineas.append(f"Compras vigentes: S/ {t['COMPRA']:.2f}")
    if tipo == "Fiado":
        lineas.append(f"Pagos: S/ {t['PAGO']:.2f}   Descuentos: S/ {t['DESCUENTO']:.2f}")
        lineas.append(f"DEUDA ACTUAL: S/ {datos.montos[pos]:.2f}")
    else:
        lineas.append(f"Depósitos: S/ {t['DEPOSITO']:.2f}")
        lineas.append(f"SALDO DISPONIBLE: S/ {datos.montos[pos]:.2f}")
    lineas.append("(A) = compra anulada, no suma al total")
    return True, lineas


def resumen_general():
    """Totales del negocio. La función interna acumula con nonlocal."""
    total_deuda = 0.0
    total_saldo = 0.0
    cuentas_con_deuda = 0

    def acumular(posicion):
        nonlocal total_deuda, total_saldo, cuentas_con_deuda
        if datos.tipos[posicion] == "Fiado":
            total_deuda += datos.montos[posicion]
            if datos.montos[posicion] > 0:
                cuentas_con_deuda += 1
        else:
            total_saldo += datos.montos[posicion]

    for i in range(len(datos.id_cuentas)):
        acumular(i)

    fiado = datos.tipos.count("Fiado")
    return ["RESUMEN GENERAL".center(ANCHO), "=" * ANCHO,
            f"Cuentas registradas: {len(datos.id_cuentas)} "
            f"(Fiado: {fiado} | Saldo: {len(datos.tipos) - fiado})",
            f"Cuentas con deuda pendiente: {cuentas_con_deuda}",
            f"Total por cobrar (Fiado): S/ {total_deuda:.2f}",
            f"Total de saldos a favor de clientes: S/ {total_saldo:.2f}",
            f"Movimientos registrados: {len(datos.movimientos)}"]


def cobros_pendientes(hoy=None):
    """Cuentas Fiado con deuda cuya fecha aproximada ya pasó o vence en
    los próximos días. Devuelve una lista de tuplas (posicion, dias)."""
    if hoy is None:
        hoy = date.today()
    alertas = []
    for i in range(len(datos.id_cuentas)):
        if datos.tipos[i] == "Fiado" and datos.montos[i] > 0:
            fecha = texto_a_fecha(datos.fechas_pago[i])
            if fecha is not None:
                dias = (fecha - hoy).days        # negativo = vencida
                if dias <= DIAS_AVISO:
                    alertas.append((i, dias))
    return alertas


def nombre_archivo_reporte(id_cuenta):
    """Arma un nombre de archivo seguro a partir del nombre de la cuenta."""
    pos = buscar_posicion(id_cuenta)
    base = datos.nombres[pos].lower().replace(" ", "_").replace(".", "")
    return f"estado_{id_cuenta}_{base}.txt"
