# =============================================================
# MÓDULO: capa_negocio/auditoria.py  (CAPA DE NEGOCIO)
# Historial de cambios: cada operación deja una fila con el
# usuario, la acción (INSERTAR, MODIFICAR, ELIMINAR, BUSCAR...),
# la tabla afectada, el detalle y la fecha y hora exactas.
# Reemplaza al historial.log de la v3.0.
# =============================================================

from capa_datos import repositorio_auditoria
from capa_negocio import sesion
from capa_negocio.validaciones import fecha_hora_actual, limpiar_texto

INSERTAR = "INSERTAR"
MODIFICAR = "MODIFICAR"
ELIMINAR = "ELIMINAR"
BUSCAR = "BUSCAR"
EXPORTAR = "EXPORTAR"
INICIAR_SESION = "INICIAR SESION"
CERRAR_SESION = "CERRAR SESION"
ACCESO_DENEGADO = "ACCESO DENEGADO"

ACCIONES = (INSERTAR, MODIFICAR, ELIMINAR, BUSCAR, EXPORTAR,
            INICIAR_SESION, CERRAR_SESION, ACCESO_DENEGADO)


def registrar(accion, tabla, detalle, usuario=None):
    """Agrega una fila de auditoría. Se llama DENTRO de la misma
    transacción que el cambio: o se guardan ambos o ninguno."""
    if usuario is None:
        usuario = sesion.usuario()
    repositorio_auditoria.insertar(limpiar_texto(usuario)[:30], accion, tabla,
                                   limpiar_texto(detalle)[:250], fecha_hora_actual())


def consultar(limite=30, usuario="", accion=""):
    """Solo el administrador puede revisar el historial."""
    if not sesion.es_admin():
        return []
    limite = max(1, min(int(limite), 1000))
    return repositorio_auditoria.listar(limite, limpiar_texto(usuario).lower(), accion)
