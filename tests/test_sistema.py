# =============================================================
# PRUEBAS AUTOMÁTICAS (unittest) - Bodega Adonai Yoda v4.0
# Usan una base de datos temporal: no tocan datos/bodega.db.
# Ejecutar desde la carpeta del proyecto:
#     python -m unittest discover -s tests -v
# =============================================================

import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from capa_datos import conexion
from capa_negocio import (autenticacion, auditoria, cuentas, exportacion,
                          movimientos, reportes, sesion)

CLAVE_ADMIN = "Bodega2026"
CLAVE_VENDEDOR = "Ventas2026"


class PruebaBase(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        conexion.configurar_ruta(os.path.join(self.carpeta, "prueba.db"))
        exportacion.CARPETA_EXPORTACIONES = os.path.join(self.carpeta, "exportaciones")
        sesion.cerrar()
        autenticacion.crear_administrador_inicial("admin", CLAVE_ADMIN)
        autenticacion.iniciar_sesion("admin", CLAVE_ADMIN)

    def tearDown(self):
        sesion.cerrar()
        conexion.cerrar()
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def ultima_auditoria(self):
        return auditoria.consultar(1)[0]


class PruebasAutenticacion(PruebaBase):
    def test_login_correcto_y_auditado(self):
        self.assertTrue(sesion.activa())
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.INICIAR_SESION)

    def test_clave_incorrecta(self):
        sesion.cerrar()
        exito, _ = autenticacion.iniciar_sesion("admin", "otraClave1")
        self.assertFalse(exito)
        self.assertFalse(sesion.activa())

    def test_inyeccion_sql_en_login(self):
        sesion.cerrar()
        for intento in ("' OR '1'='1", "admin'--", "admin' OR 1=1;--"):
            exito, _ = autenticacion.iniciar_sesion(intento, "' OR '1'='1")
            self.assertFalse(exito, intento)
        self.assertFalse(sesion.activa())

    def test_bloqueo_tras_cinco_fallos(self):
        autenticacion.crear_usuario("vendedor1", CLAVE_VENDEDOR, sesion.ROL_VENDEDOR)
        sesion.cerrar()
        for _ in range(5):
            autenticacion.iniciar_sesion("vendedor1", "malaClave1")
        exito, mensaje = autenticacion.iniciar_sesion("vendedor1", CLAVE_VENDEDOR)
        self.assertFalse(exito)
        self.assertIn("bloqueado", mensaje)

    def test_clave_debil_rechazada(self):
        exito, _ = autenticacion.crear_usuario("pepe", "123", sesion.ROL_VENDEDOR)
        self.assertFalse(exito)

    def test_clave_guardada_como_hash(self):
        fila = conexion.obtener_conexion().execute(
            "SELECT hash_clave FROM usuarios WHERE usuario = 'admin'").fetchone()
        self.assertNotIn(CLAVE_ADMIN, fila[0])
        self.assertEqual(len(fila[0]), 64)

    def test_vendedor_no_puede_eliminar(self):
        cuentas.crear_cuenta("Familia Rojas", "Fiado")
        autenticacion.crear_usuario("vendedor1", CLAVE_VENDEDOR, sesion.ROL_VENDEDOR)
        autenticacion.iniciar_sesion("vendedor1", CLAVE_VENDEDOR)
        exito, mensaje = cuentas.eliminar_cuenta(1)
        self.assertFalse(exito)
        self.assertIn("Permiso denegado", mensaje)

    def test_sin_sesion_no_hay_operaciones(self):
        sesion.cerrar()
        exito, _ = cuentas.crear_cuenta("Familia Rojas", "Fiado")
        self.assertFalse(exito)


class PruebasNegocio(PruebaBase):
    def setUp(self):
        super().setUp()
        cuentas.crear_cuenta(" familia   ROJAS ", "Fiado", "20/12/2026")   # ID 1
        cuentas.crear_cuenta("Ana Torres", "Saldo")                        # ID 2

    def test_nombre_normalizado_y_auditado(self):
        self.assertEqual(cuentas.obtener(1)["nombre"], "Familia Rojas")
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.INSERTAR)

    def test_nombres_invalidos(self):
        for nombre in ("familia rojas", "Ju4n P3rez", "x'); DROP TABLE cuentas;--", "ab"):
            exito, _ = cuentas.crear_cuenta(nombre, "Fiado")
            self.assertFalse(exito, nombre)
        self.assertEqual(len(cuentas.listar()), 2)       # la tabla sigue intacta

    def test_compra_pago_y_limites(self):
        self.assertTrue(movimientos.registrar_compra(1, "Arroz 5 kg", 18.5)[0])
        self.assertFalse(movimientos.registrar_pago(1, 40)[0])          # pago > deuda
        self.assertTrue(movimientos.registrar_pago(1, 10)[0])
        self.assertEqual(cuentas.obtener(1)["monto"], 8.5)

    def test_montos_no_validos(self):
        for monto in (0, -5, float("nan"), float("inf"), 1e9, "10", True):
            exito, _ = movimientos.registrar_compra(1, "Prueba", monto)
            self.assertFalse(exito, monto)

    def test_saldo_insuficiente_y_deposito(self):
        self.assertFalse(movimientos.registrar_compra(2, "Leche Gloria", 4.2)[0])
        movimientos.registrar_deposito(2, 50)
        movimientos.registrar_compra(2, "Leche Gloria", 4.2)
        self.assertEqual(cuentas.obtener(2)["monto"], 45.8)

    def test_anulacion_sin_borrar(self):
        movimientos.registrar_compra(1, "Arroz 5 kg", 18.5)
        exito, _ = movimientos.anular_compra(1, "Producto devuelto")
        self.assertTrue(exito)
        filas = movimientos.movimientos_de_cuenta(1)
        self.assertEqual(filas[0]["estado"], "ANULADA")
        self.assertEqual(filas[1]["tipo"], "ANULACION")
        self.assertEqual(cuentas.obtener(1)["monto"], 0)
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.MODIFICAR)

    def test_no_eliminar_con_deuda(self):
        movimientos.registrar_compra(1, "Aceite 1 L", 9.9)
        self.assertFalse(cuentas.eliminar_cuenta(1)[0])

    def test_eliminar_en_cero_auditado(self):
        self.assertTrue(cuentas.eliminar_cuenta(2)[0])
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.ELIMINAR)

    def test_busqueda_auditada(self):
        self.assertEqual(len(cuentas.buscar_por_nombre("roj")), 1)
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.BUSCAR)

    def test_ordenamientos(self):
        movimientos.registrar_deposito(2, 80)
        movimientos.registrar_compra(1, "Arroz", 20)
        lista = cuentas.listar()
        self.assertEqual([c["nombre"] for c in cuentas.ordenar_por_nombre(lista)],
                         ["Ana Torres", "Familia Rojas"])
        self.assertEqual(cuentas.ordenar_por_monto(lista)[0]["monto"], 80)

    def test_suma_recursiva_grande(self):
        self.assertEqual(reportes.sumar_recursivo([1.0] * 5000), 5000.0)

    def test_auditoria_no_se_puede_borrar(self):
        with self.assertRaises(sqlite3.DatabaseError):
            conexion.obtener_conexion().execute("DELETE FROM auditoria")
        with self.assertRaises(sqlite3.DatabaseError):
            conexion.obtener_conexion().execute("UPDATE auditoria SET usuario = 'x'")


class PruebasExportacion(PruebaBase):
    def setUp(self):
        super().setUp()
        cuentas.crear_cuenta("Familia Rojas", "Fiado")
        movimientos.registrar_compra(1, "=HYPERLINK(\"x\")", 18.5)

    def test_cinco_formatos(self):
        exito, rutas = exportacion.exportar(reportes.dataset_estado_cuenta(1),
                                            list(exportacion.FORMATOS))
        self.assertTrue(exito)
        self.assertEqual(sorted(os.path.splitext(r)[1] for r in rutas),
                         [".bin", ".csv", ".json", ".pdf", ".txt"])
        for ruta in rutas:
            self.assertTrue(os.path.getsize(ruta) > 0)
        self.assertEqual(self.ultima_auditoria()["accion"], auditoria.EXPORTAR)

    def test_csv_protege_formulas(self):
        _, rutas = exportacion.exportar(reportes.dataset_estado_cuenta(1), ["CSV"])
        with open(rutas[0], encoding="utf-8-sig") as archivo:
            self.assertIn("'=HYPERLINK", archivo.read())

    def test_json_valido(self):
        _, rutas = exportacion.exportar(reportes.dataset_cuentas(), ["JSON"])
        with open(rutas[0], encoding="utf-8") as archivo:
            self.assertEqual(json.load(archivo)["total_registros"], 1)

    def test_binario_ida_y_vuelta(self):
        dataset = reportes.dataset_estado_cuenta(1)
        _, rutas = exportacion.exportar(dataset, ["BIN"])
        leido = exportacion.leer_binario(rutas[0])
        self.assertEqual(leido["filas"], dataset["filas"])

    def test_binario_ajeno_rechazado(self):
        ruta = os.path.join(self.carpeta, "falso.bin")
        with open(ruta, "wb") as archivo:
            archivo.write(b"no soy un binario de la bodega")
        with self.assertRaises(ValueError):
            exportacion.leer_binario(ruta)

    def test_pdf_estructura(self):
        _, rutas = exportacion.exportar(reportes.dataset_auditoria(), ["PDF"])
        with open(rutas[0], "rb") as archivo:
            contenido = archivo.read()
        self.assertTrue(contenido.startswith(b"%PDF-1.4"))
        self.assertTrue(contenido.rstrip().endswith(b"%%EOF"))


if __name__ == "__main__":
    unittest.main()
