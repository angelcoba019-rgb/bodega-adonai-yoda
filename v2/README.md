# Bodega Adonai Yoda – Gestión de cuentas Fiado y Saldo

Prototipo en Python (consola) que reemplaza el cuaderno de cuentas de la bodega
Adonai Yoda (Celendín, Cajamarca). Curso **Fundamentos de Programación – CIIN1205P**, UPN 2026-2.

## Cómo ejecutar
```
python main.py
```
Requiere Python 3.8 o superior. No usa librerías externas.
En esta versión los datos se mantienen solo mientras el programa está abierto.

## Funciones
- Cuentas **Fiado** (deuda con fecha aproximada de pago) y **Saldo** (dinero a favor).
- Compras, pagos totales/parciales, descuentos con motivo y depósitos.
- Anulación de compras **sin borrarlas**: queda el estado `ANULADA` y el motivo.
- Búsqueda por nombre, ordenamiento por nombre (burbuja) y por monto (selección).
- Consulta de movimientos por cuenta.

## Estructura (arquitectura en capas)
| Archivo | Capa | Responsabilidad |
|---|---|---|
| `main.py` | Coordinación | Inicia el menú principal |
| `menus.py` | Presentación | Menús, lectura de datos y mensajes al usuario |
| `cuentas.py` | Lógica de negocio | Crear, buscar, modificar, ordenar y eliminar cuentas |
| `movimientos.py` | Lógica de negocio | Compras, pagos, descuentos, depósitos y anulaciones |
| `datos.py` | Datos | Arreglos paralelos y matriz de movimientos (en memoria) |
| `utilidades.py` | Apoyo | Validación de entradas, cadenas y fechas |

## Versiones
- **v1.0** – Programa base de un solo archivo (`AdonaiYoda.py`) con validaciones corregidas.
- **v2.0** – Programa modular por capas, historial de movimientos y anulación con motivo.

## Privacidad
La carpeta `datos/` está excluida en `.gitignore` porque contiene nombres y deudas de clientes.

## Autores
- Arteaga Atalaya, Yoel Leonidas
- Coba Saucedo, Angel Michael
