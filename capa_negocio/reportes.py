# =============================================================
# MÓDULO: capa_negocio/reportes.py  (CAPA DE NEGOCIO)
# Estados de cuenta, resumen del negocio, cobros vencidos y los
# "conjuntos de datos" (título + columnas + filas) que luego se
# exportan a CSV, JSON, TXT, BIN o PDF.
# Temas: recursividad (7), variable nonlocal (2.3), formato de
# cadenas con ljust/rjust/center (4.2), matrices (3.1), fechas.
# =============================================================

from datetime import date

from capa_datos import repositorio_movimientos
from capa_datos.conexion import transaccion
from capa_negocio import auditoria, cuentas, sesion
from capa_negocio.validaciones import texto_a_fecha

ANCHO = 72
DIAS_AVISO = 3            # días de anticipación para avisar un cobro


def sumar_recursivo(valores, inicio=0, fin=None):
    """Suma recursiva por "divide y vencerás".
    Caso base: 0 o 1 elemento. Caso recursivo: suma de la mitad
    izquierda + suma de la mitad derecha. La profundidad es log2(n),
    así no se supera el límite de recursión de Python aunque una
    cuenta tenga miles de movimientos."""
    if fin is None:
        fin = len(valores)
    if fin - inicio <= 0:
        return 0.0
    if fin - inicio == 1:
        return float(valores[inicio])
    medio = (inicio + fin) // 2
    return sumar_recursivo(valores, inicio, medio) + sumar_recursivo(valores, medio, fin)


def _totales_por_tipo(filas):
    totales = {}
    for tipo in ("COMPRA", "PAGO", "DESCUENTO", "DEPOSITO"):
        montos = [f["monto"] for f in filas if f["tipo"] == tipo and f["estado"] == "ACTIVO"]
        totales[tipo] = round(sumar_recursivo(montos), 2)
    return totales


def _recortar(texto, largo):
    return texto if len(texto) <= largo else texto[:largo - 3] + "..."


# ---------- Estado de cuenta ----------

def estado_de_cuenta(id_cuenta, auditar=True):
    """Devuelve (exito, lineas) con el detalle de una cuenta."""
    cuenta = cuentas.obtener(id_cuenta)
    if cuenta is None:
        return False, ["No existe una cuenta con ese ID."]
    filas = repositorio_movimientos.listar_por_cuenta(id_cuenta)
    if auditar:
        with transaccion():
            auditoria.registrar(auditoria.BUSCAR, "movimientos",
                                f"Consultó el estado de la cuenta #{id_cuenta}")

    lineas = ["BODEGA ADONAI YODA - ESTADO DE CUENTA".center(ANCHO), "=" * ANCHO,
              f"Cuenta: {cuenta['nombre']} (ID {id_cuenta})   Tipo: {cuenta['tipo']}"]
    if cuenta["tipo"] == "Fiado":
        lineas.append(f"Fecha aproximada de pago: {cuenta['fecha_pago'] or 'sin fecha registrada'}")
    lineas += ["-" * ANCHO,
               "ID".ljust(6) + "FECHA".ljust(20) + "TIPO".ljust(11)
               + "CONCEPTO".ljust(23) + "MONTO".rjust(10), "-" * ANCHO]
    if not filas:
        lineas.append("Sin movimientos registrados.")
    for f in filas:
        marca = " (A)" if f["estado"] == "ANULADA" else ""
        lineas.append(str(f["id"]).ljust(6) + f["fecha"][:19].ljust(20) + f["tipo"].ljust(11)
                      + _recortar(f["concepto"], 22).ljust(23)
                      + f"{f['monto']:.2f}".rjust(10) + marca)
        if f["motivo"]:
            lineas.append("      Motivo: " + _recortar(f["motivo"], ANCHO - 14))
    t = _totales_por_tipo(filas)
    lineas += ["-" * ANCHO, f"Compras vigentes: S/ {t['COMPRA']:.2f}"]
    if cuenta["tipo"] == "Fiado":
        lineas.append(f"Pagos: S/ {t['PAGO']:.2f}   Descuentos: S/ {t['DESCUENTO']:.2f}")
        lineas.append(f"DEUDA ACTUAL: S/ {cuenta['monto']:.2f}")
    else:
        lineas.append(f"Depósitos: S/ {t['DEPOSITO']:.2f}")
        lineas.append(f"SALDO DISPONIBLE: S/ {cuenta['monto']:.2f}")
    lineas.append("(A) = compra anulada, no suma al total")
    return True, lineas


# ---------- Resumen y cobros ----------

def resumen_general():
    """Totales del negocio. La función interna acumula con nonlocal."""
    lista = cuentas.listar()
    total_deuda = 0.0
    total_saldo = 0.0
    con_deuda = 0

    def acumular(cuenta):
        nonlocal total_deuda, total_saldo, con_deuda
        if cuenta["tipo"] == "Fiado":
            total_deuda += cuenta["monto"]
            if cuenta["monto"] > 0:
                con_deuda += 1
        else:
            total_saldo += cuenta["monto"]

    for cuenta in lista:
        acumular(cuenta)
    fiado = len([c for c in lista if c["tipo"] == "Fiado"])
    return ["RESUMEN GENERAL".center(ANCHO), "=" * ANCHO,
            f"Cuentas registradas: {len(lista)} (Fiado: {fiado} | Saldo: {len(lista) - fiado})",
            f"Cuentas con deuda pendiente: {con_deuda}",
            f"Total por cobrar (Fiado): S/ {total_deuda:.2f}",
            f"Total de saldos a favor de clientes: S/ {total_saldo:.2f}",
            f"Movimientos registrados: {repositorio_movimientos.contar()}"]


def cobros_pendientes(hoy=None):
    """Cuentas Fiado con deuda cuya fecha ya pasó o vence pronto.
    Devuelve una lista de tuplas (cuenta, dias)."""
    if hoy is None:
        hoy = date.today()
    alertas = []
    for cuenta in cuentas.listar():
        if cuenta["tipo"] == "Fiado" and cuenta["monto"] > 0:
            fecha = texto_a_fecha(cuenta["fecha_pago"])
            if fecha is not None:
                dias = (fecha - hoy).days         # negativo = vencida
                if dias <= DIAS_AVISO:
                    alertas.append((cuenta, dias))
    return alertas


# ---------- Conjuntos de datos para exportar ----------

def dataset_cuentas():
    filas = [[c["id"], c["nombre"], c["tipo"], round(c["monto"], 2), c["fecha_pago"]]
             for c in cuentas.ordenar_por_nombre(cuentas.listar())]
    return {"nombre": "cuentas", "titulo": "LISTA DE CUENTAS - BODEGA ADONAI YODA",
            "columnas": ["id", "nombre", "tipo", "monto", "fecha_pago"],
            "filas": filas, "resumen": resumen_general()[2:]}


def dataset_estado_cuenta(id_cuenta):
    cuenta = cuentas.obtener(id_cuenta)
    if cuenta is None:
        return None
    filas = [[m["id"], m["fecha"], m["tipo"], m["concepto"], round(m["monto"], 2),
              m["estado"], m["motivo"], m["usuario"]]
             for m in repositorio_movimientos.listar_por_cuenta(id_cuenta)]
    etiqueta = "Deuda actual" if cuenta["tipo"] == "Fiado" else "Saldo disponible"
    return {"nombre": f"estado_cuenta_{id_cuenta}",
            "titulo": f"ESTADO DE CUENTA - {cuenta['nombre']} (ID {id_cuenta}, {cuenta['tipo']})",
            "columnas": ["id", "fecha", "tipo", "concepto", "monto", "estado", "motivo", "usuario"],
            "filas": filas, "resumen": [f"{etiqueta}: S/ {cuenta['monto']:.2f}"]}


def dataset_auditoria(limite=500):
    if not sesion.es_admin():
        return None
    registros = auditoria.consultar(limite)
    filas = [[r["id"], r["fecha_hora"], r["usuario"], r["accion"], r["tabla"], r["detalle"]]
             for r in registros]
    return {"nombre": "auditoria", "titulo": "AUDITORIA - HISTORIAL DE CAMBIOS",
            "columnas": ["id", "fecha_hora", "usuario", "accion", "tabla", "detalle"],
            "filas": filas, "resumen": [f"Registros exportados: {len(filas)}"]}
