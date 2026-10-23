# Bodega Adonai Yoda – Gestión de cuentas Fiado y Saldo

Prototipo en Python (consola) que reemplaza el cuaderno de cuentas de la bodega
Adonai Yoda (Celendín, Cajamarca). Curso **Fundamentos de Programación – CIIN1205P**, UPN 2026-2.

## Cómo ejecutar
```
python main.py
```
Requiere Python 3.8 o superior. No usa librerías externas.
Al cerrar con la opción 5 (o Ctrl+C) los datos se guardan en la carpeta `datos/`.

## Funciones
- Cuentas **Fiado** (deuda con fecha aproximada de pago) y **Saldo** (dinero a favor).
- Compras, pagos totales/parciales, descuentos con motivo y depósitos.
- Anulación de compras **sin borrarlas**: queda el estado `ANULADA` y el motivo.
- Búsqueda por nombre, ordenamiento por nombre (burbuja) y por monto (selección).
- Estado de cuenta en pantalla o exportado a `.txt`, resumen general y cobros vencidos.
- Persistencia en `cuentas.csv` y `movimientos.csv`; historial de operaciones en `historial.log`.

## Estructura (arquitectura en capas)
| Archivo | Capa | Responsabilidad |
|---|---|---|
| `main.py` | Coordinación | Carga datos, inicia el menú y guarda al salir |
| `menus.py` | Presentación | Menús, lectura de datos y mensajes al usuario |
| `cuentas.py` | Lógica de negocio | Crear, buscar, modificar, ordenar y eliminar cuentas |
| `movimientos.py` | Lógica de negocio | Compras, pagos, descuentos, depósitos y anulaciones |
| `reportes.py` | Lógica de negocio | Estado de cuenta, resumen, cobros, suma recursiva |
| `datos.py` | Datos | Arreglos paralelos, matriz de movimientos y archivos |
| `utilidades.py` | Apoyo | Validación de entradas, cadenas y fechas |
| `docs/pseudocodigo.psc` | Documentación | Pseudocódigo del algoritmo |

## Versiones
- **v1.0** – Programa base de un solo archivo (`AdonaiYoda.py`) con validaciones corregidas.
- **v2.0** – Programa modular por capas, historial de movimientos y anulación con motivo.
- **v3.0** – Persistencia en archivos, historial `.log`, reportes y recursividad.

## Privacidad
La carpeta `datos/` está excluida en `.gitignore` porque contiene nombres y deudas de clientes.

## Autores
- Arteaga Atalaya, Yoel Leonidas
- Coba Saucedo, Angel Michael
