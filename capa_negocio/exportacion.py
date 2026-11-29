# =============================================================
# MÓDULO: capa_negocio/exportacion.py  (CAPA DE NEGOCIO)
# Exporta un conjunto de datos (cuentas, estado de cuenta o
# auditoría) a cinco formatos, sin librerías externas:
#   CSV  -> módulo csv (protegido contra "inyección de fórmulas")
#   JSON -> módulo json
#   TXT  -> tabla de ancho fijo con ljust/rjust
#   BIN  -> formato binario propio con el módulo struct
#   PDF  -> documento PDF 1.4 escrito a mano (texto en Courier)
# Los nombres de archivo los arma el programa (nunca el usuario),
# así no se puede escribir fuera de la carpeta de exportaciones.
# Temas: archivos de texto y binarios (5.1-5.3), cadenas (4.2),
# matrices (3.1), excepciones (5.2), librerías estándar.
# =============================================================

import csv
import json
import os
import re
import struct
from datetime import datetime

from capa_datos.conexion import CARPETA_DATOS, transaccion
from capa_negocio import auditoria, sesion
from capa_negocio.comun import operacion

CARPETA_EXPORTACIONES = os.path.join(CARPETA_DATOS, "exportaciones")
FORMATOS = ("CSV", "JSON", "TXT", "BIN", "PDF")
FIRMA_BIN = b"BADY"               # "Bodega ADonai Yoda": identifica nuestros .bin
VERSION_BIN = 1
ANCHO_TABLA = 150


# =============================================================
# APOYO
# =============================================================

def _ruta_salida(dataset, extension):
    nombre = re.sub(r"[^a-z0-9_]", "", dataset["nombre"].lower()) or "reporte"
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs(CARPETA_EXPORTACIONES, exist_ok=True)
    return os.path.join(CARPETA_EXPORTACIONES, f"{nombre}_{marca}.{extension}")


def _encabezado(dataset):
    return [dataset["titulo"],
            f"Generado por: {sesion.usuario()}   Fecha: "
            f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"]


def _celda_texto(valor):
    if isinstance(valor, float):
        return f"{valor:.2f}"
    return str(valor)


def tabla_en_texto(dataset, ancho_maximo=ANCHO_TABLA):
    """Convierte el conjunto de datos en líneas de una tabla de ancho
    fijo. Si no entra, reduce primero la columna más ancha."""
    columnas = dataset["columnas"]
    filas = [[_celda_texto(v) for v in fila] for fila in dataset["filas"]]
    anchos = []
    for j, col in enumerate(columnas):
        mayor = max([len(col)] + [len(f[j]) for f in filas])
        anchos.append(min(mayor, 45))
    while sum(anchos) + 2 * (len(anchos) - 1) > ancho_maximo and max(anchos) > 6:
        anchos[anchos.index(max(anchos))] -= 1

    def formatear(valores, numericas):
        partes = []
        for j, valor in enumerate(valores):
            if len(valor) > anchos[j]:
                valor = valor[:anchos[j] - 1] + "~"          # recorte visible
            partes.append(valor.rjust(anchos[j]) if numericas[j] else valor.ljust(anchos[j]))
        return "  ".join(partes).rstrip()

    numericas = [all(isinstance(f[j], (int, float)) for f in dataset["filas"]) and
                 len(dataset["filas"]) > 0 for j in range(len(columnas))]
    total = min(sum(anchos) + 2 * (len(anchos) - 1), ancho_maximo)
    lineas = _encabezado(dataset) + ["=" * total,
                                     formatear([c.upper() for c in columnas], numericas),
                                     "-" * total]
    if not filas:
        lineas.append("(sin registros)")
    for fila in filas:
        lineas.append(formatear(fila, numericas))
    lineas.append("-" * total)
    lineas += dataset.get("resumen", [])
    return lineas


def _proteger_formula(valor):
    """Evita la inyección de fórmulas en Excel: un texto que empieza con
    = + - @ se guarda precedido de un apóstrofo."""
    if isinstance(valor, float):
        return f"{valor:.2f}"
    if isinstance(valor, str) and valor[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + valor
    return valor


# =============================================================
# ESCRITORES POR FORMATO
# =============================================================

def _escribir_csv(dataset, ruta):
    # utf-8-sig agrega la marca BOM para que Excel muestre bien las tildes
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(dataset["columnas"])
        for fila in dataset["filas"]:
            escritor.writerow([_proteger_formula(v) for v in fila])


def _escribir_json(dataset, ruta):
    registros = [dict(zip(dataset["columnas"], fila)) for fila in dataset["filas"]]
    contenido = {"titulo": dataset["titulo"], "generado_por": sesion.usuario(),
                 "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                 "total_registros": len(registros), "registros": registros,
                 "resumen": dataset.get("resumen", [])}
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(contenido, archivo, ensure_ascii=False, indent=2)


def _escribir_txt(dataset, ruta):
    with open(ruta, "w", encoding="utf-8") as archivo:
        for linea in tabla_en_texto(dataset):
            archivo.write(linea + "\n")


# ---------- Binario propio ----------
# Estructura (big-endian ">"):
#   firma "BADY" | versión (B) | título (texto) | n.º columnas (H)
#   | nombres de columnas (texto) | n.º filas (I) | celdas
# Cada celda: 1 byte de tipo  i=entero(q)  f=real(d)  s=texto
# Cada texto: longitud (I) + bytes UTF-8.

def _bin_texto(texto):
    datos = str(texto).encode("utf-8")
    return struct.pack(">I", len(datos)) + datos


def _escribir_bin(dataset, ruta):
    with open(ruta, "wb") as archivo:                    # "wb": escritura binaria
        archivo.write(FIRMA_BIN + struct.pack(">B", VERSION_BIN))
        archivo.write(_bin_texto(dataset["titulo"]))
        archivo.write(struct.pack(">H", len(dataset["columnas"])))
        for columna in dataset["columnas"]:
            archivo.write(_bin_texto(columna))
        archivo.write(struct.pack(">I", len(dataset["filas"])))
        for fila in dataset["filas"]:
            for valor in fila:
                if isinstance(valor, int) and not isinstance(valor, bool):
                    archivo.write(b"i" + struct.pack(">q", valor))
                elif isinstance(valor, float):
                    archivo.write(b"f" + struct.pack(">d", valor))
                else:
                    archivo.write(b"s" + _bin_texto(valor))


def leer_binario(ruta):
    """Lee un .bin creado por este programa y devuelve el conjunto de
    datos. Lanza ValueError si el archivo no tiene nuestro formato."""
    with open(ruta, "rb") as archivo:
        contenido = archivo.read()
    posicion = 0

    def tomar(cantidad):
        nonlocal posicion
        if posicion + cantidad > len(contenido):
            raise ValueError("Archivo binario incompleto o dañado.")
        trozo = contenido[posicion:posicion + cantidad]
        posicion += cantidad
        return trozo

    def leer_texto():
        largo = struct.unpack(">I", tomar(4))[0]
        return tomar(largo).decode("utf-8")

    if tomar(4) != FIRMA_BIN:
        raise ValueError("El archivo no es una exportación binaria de la bodega.")
    version = struct.unpack(">B", tomar(1))[0]
    if version != VERSION_BIN:
        raise ValueError(f"Versión de archivo no soportada: {version}.")
    titulo = leer_texto()
    columnas = [leer_texto() for _ in range(struct.unpack(">H", tomar(2))[0])]
    filas = []
    for _ in range(struct.unpack(">I", tomar(4))[0]):
        fila = []
        for _ in columnas:
            tipo = tomar(1)
            if tipo == b"i":
                fila.append(struct.unpack(">q", tomar(8))[0])
            elif tipo == b"f":
                fila.append(struct.unpack(">d", tomar(8))[0])
            elif tipo == b"s":
                fila.append(leer_texto())
            else:
                raise ValueError("Tipo de dato desconocido en el archivo binario.")
        filas.append(fila)
    return {"nombre": "lectura", "titulo": titulo, "columnas": columnas, "filas": filas}


# ---------- PDF escrito a mano ----------

def _pdf_escapar(texto):
    return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _escribir_pdf(dataset, ruta):
    """Genera un PDF A4 horizontal con la tabla en letra Courier 8 pt.
    Un PDF es texto con objetos numerados y una tabla (xref) con la
    posición en bytes de cada objeto."""
    lineas = tabla_en_texto(dataset)
    ancho, alto, margen, interlineado = 842, 595, 36, 10
    por_pagina = (alto - 2 * margen) // interlineado
    paginas = [lineas[i:i + por_pagina] for i in range(0, len(lineas), por_pagina)] or [[]]

    objetos = []                       # contenido de cada objeto, en orden
    objetos.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    hijos = " ".join(f"{3 + 2 * i + 1} 0 R" for i in range(len(paginas)))
    objetos.append(f"<< /Type /Pages /Kids [{hijos}] /Count {len(paginas)} >>".encode())
    objetos.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier "
                   b"/Encoding /WinAnsiEncoding >>")
    for numero, pagina in enumerate(paginas, start=1):
        flujo = [f"BT /F1 8 Tf {interlineado} TL {margen} {alto - margen} Td"]
        for linea in pagina:
            flujo.append(f"({_pdf_escapar(linea)}) Tj T*")
        flujo.append(f"ET BT /F1 8 Tf {ancho - margen - 70} {margen - 18} Td "
                     f"(Pagina {numero} de {len(paginas)}) Tj ET")
        datos = "\n".join(flujo).encode("cp1252", errors="replace")   # tildes y ñ
        id_flujo = 3 + 2 * (numero - 1) + 2
        objetos.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {ancho} {alto}] "
                       f"/Resources << /Font << /F1 3 0 R >> >> "
                       f"/Contents {id_flujo} 0 R >>".encode())
        objetos.append(f"<< /Length {len(datos)} >>\nstream\n".encode() + datos
                       + b"\nendstream")

    salida = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    posiciones = []
    for indice, cuerpo in enumerate(objetos, start=1):
        posiciones.append(len(salida))
        salida += f"{indice} 0 obj\n".encode() + cuerpo + b"\nendobj\n"
    inicio_xref = len(salida)
    salida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    for posicion in posiciones:
        salida += f"{posicion:010d} 00000 n \n".encode()
    salida += (f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
               f"startxref\n{inicio_xref}\n%%EOF\n").encode()
    with open(ruta, "wb") as archivo:
        archivo.write(salida)


ESCRITORES = {"CSV": (_escribir_csv, "csv"), "JSON": (_escribir_json, "json"),
              "TXT": (_escribir_txt, "txt"), "BIN": (_escribir_bin, "bin"),
              "PDF": (_escribir_pdf, "pdf")}


# =============================================================
# OPERACIÓN PRINCIPAL
# =============================================================

@operacion()
def exportar(dataset, formatos):
    """Exporta el conjunto de datos a los formatos pedidos.
    Devuelve (True, lista_de_rutas) o (False, mensaje)."""
    if dataset is None:
        return False, "No hay datos para exportar (o no tiene permiso)."
    formatos = [f for f in formatos if f in ESCRITORES]
    if not formatos:
        return False, "Formato no válido."
    rutas = []
    try:
        for formato in formatos:
            funcion, extension = ESCRITORES[formato]
            ruta = _ruta_salida(dataset, extension)
            funcion(dataset, ruta)
            rutas.append(ruta)
    except PermissionError:
        return False, "No se pudo escribir: el archivo está abierto o la carpeta está protegida."
    except OSError:
        return False, "No se pudo escribir el archivo por un error del sistema."
    with transaccion():
        auditoria.registrar(auditoria.EXPORTAR, dataset["nombre"],
                            f"{len(dataset['filas'])} registros a {', '.join(formatos)}")
    return True, rutas
