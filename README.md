# Bodega Adonai Yoda – Gestión de cuentas Fiado y Saldo (v4.0 – EF)

Prototipo en Python (consola) que reemplaza el cuaderno de cuentas de la bodega
Adonai Yoda (Celendín, Cajamarca). Curso **Fundamentos de Programación – CIIN1205P**, UPN 2026-2.

## Cómo ejecutar
```
python main.py
```
Requiere Python 3.8 o superior. **No usa librerías externas** (solo la biblioteca estándar:
`sqlite3`, `hashlib`, `csv`, `json`, `struct`, etc.).

- En la **primera ejecución** el programa pide crear el usuario **ADMINISTRADOR**.
- La base de datos se crea sola en `datos/bodega.db`.
- Los archivos exportados se guardan en `datos/exportaciones/`.
- Si existe `datos/cuentas.csv` de la v3.0, el administrador puede importarlo a SQLite.

## Pruebas automáticas
```
python -m unittest discover -s tests -v
```
26 pruebas: login, inyección SQL, bloqueo, permisos, reglas de negocio, auditoría y los 5 formatos de exportación.

## Requisitos del EF y dónde se cumplen
| Requisito | Implementación |
|---|---|
| Base de datos | SQLite (`capa_datos/conexion.py`): tablas `usuarios`, `cuentas`, `movimientos`, `auditoria`, con `CHECK`, `UNIQUE`, `FOREIGN KEY` y transacciones |
| Autenticación | `capa_negocio/autenticacion.py`: usuario + contraseña con hash PBKDF2-SHA256 y sal, roles ADMIN/VENDEDOR, bloqueo tras 5 fallos |
| Arquitectura | **3 capas**: `capa_presentacion` → `capa_negocio` → `capa_datos` |
| Auditoría | `capa_negocio/auditoria.py`: usuario, acción (INSERTAR, MODIFICAR, ELIMINAR, BUSCAR, EXPORTAR, sesiones) y fecha/hora; triggers impiden editarla o borrarla |
| Exportación | `capa_negocio/exportacion.py`: **CSV, JSON, TXT, BIN y PDF** (texto y binario) |
| Control de versiones | Git y GitHub: ramas por integrante, Pull Requests y etiquetas v1.0 → v4.0 |

## Seguridad
- Todas las consultas SQL usan parámetros `?` (protección contra inyección SQL).
- Las contraseñas nunca se guardan: solo su hash con sal.
- Validación de entradas en dos capas (presentación y negocio): textos, montos (`nan`, `inf`, negativos), fechas.
- El CSV protege contra inyección de fórmulas (`=`, `+`, `-`, `@`).
- Los nombres de los archivos exportados los genera el programa.

## Estructura (arquitectura en 3 capas)
| Carpeta / archivo | Capa | Responsabilidad |
|---|---|---|
| `main.py` | Inicio | Abre la BD, pide el inicio de sesión y lanza el menú |
| `capa_presentacion/consola.py` | Presentación | Lectura validada de datos y formato de pantalla |
| `capa_presentacion/menus.py` | Presentación | Pantalla de acceso y menús |
| `capa_negocio/autenticacion.py`, `sesion.py` | Negocio | Usuarios, contraseñas, roles y sesión |
| `capa_negocio/cuentas.py`, `movimientos.py` | Negocio | Reglas de cuentas Fiado/Saldo, compras, pagos, anulaciones |
| `capa_negocio/reportes.py` | Negocio | Estado de cuenta, resumen, cobros, suma recursiva |
| `capa_negocio/auditoria.py` | Negocio | Historial de cambios |
| `capa_negocio/exportacion.py` | Negocio | CSV, JSON, TXT, BIN y PDF |
| `capa_negocio/validaciones.py`, `comun.py` | Negocio | Validaciones y control de permisos/errores |
| `capa_datos/conexion.py` | Datos | Conexión, esquema y transacciones |
| `capa_datos/repositorio_*.py` | Datos | SQL parametrizado por tabla |
| `capa_datos/migracion_csv.py` | Datos | Importación de los CSV de la v3.0 |
| `tests/test_sistema.py` | Pruebas | Pruebas automáticas con `unittest` |
| `docs/pseudocodigo.psc` | Documentación | Pseudocódigo del algoritmo |

## Versiones
- **v1.0** – Programa base de un solo archivo (`AdonaiYoda.py`) con validaciones corregidas.
- **v2.0** – Programa modular por capas, historial de movimientos y anulación con motivo.
- **v3.0** – Persistencia en archivos CSV, historial `.log`, reportes y recursividad.
- **v4.0** – SQLite, inicio de sesión con roles, auditoría, 3 capas y exportación CSV/JSON/TXT/BIN/PDF.

## Privacidad
La carpeta `datos/` (base de datos y exportaciones) está excluida en `.gitignore`
porque contiene nombres y deudas de clientes.

## Autores (Grupo 6)
- Arteaga Atalaya, Yoel Leonidas
- Chávez Espinoza, Jailer Edwin
- Coba Saucedo, Angel Michael
- Sempertegui Rios, Bayron Iyoncarol
