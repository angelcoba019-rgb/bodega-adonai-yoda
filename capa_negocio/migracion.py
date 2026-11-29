# =============================================================
# MÓDULO: capa_negocio/migracion.py  (CAPA DE NEGOCIO)
# Pasa los datos de la v3.0 (CSV) a la base de datos SQLite.
# =============================================================

from capa_datos import migracion_csv, repositorio_cuentas
from capa_datos.conexion import transaccion
from capa_negocio import auditoria
from capa_negocio.comun import operacion


def hay_datos_por_migrar():
    return migracion_csv.hay_datos_antiguos() and repositorio_cuentas.contar() == 0


@operacion(solo_admin=True)
def importar_csv_v3():
    if not hay_datos_por_migrar():
        return False, "No hay datos de la versión anterior para importar."
    try:
        with transaccion():
            n_cuentas, n_movs, omitidas = migracion_csv.migrar("migracion_v3")
            auditoria.registrar(auditoria.INSERTAR, "cuentas",
                                f"Migración desde CSV v3.0: {n_cuentas} cuentas, "
                                f"{n_movs} movimientos, {omitidas} filas omitidas")
        migracion_csv.marcar_como_migrado()
    except (OSError, UnicodeError):
        return False, "No se pudieron leer los archivos CSV de la versión anterior."
    return True, (f"Se importaron {n_cuentas} cuentas y {n_movs} movimientos"
                  + (f" ({omitidas} filas dañadas omitidas)." if omitidas else "."))
