# Guía para subir las 3 versiones a GitHub con commits y ramas

Las carpetas `v1/`, `v2/` y `v3/` contienen el proyecto en tres etapas. La idea es
**no subir las carpetas**: se copian sus archivos, uno por uno, a la carpeta del repositorio
y se hace un commit en cada paso. Así el historial muestra cómo evolucionó el código y
qué aportó cada integrante en su rama. Cada commit de esta guía deja un programa que funciona.

> Reparto sugerido: **Yoel** trabaja `main` (v1) y la rama `feature/persistencia` (v3).
> **Angel** trabaja la rama `feature/modularizacion` (v2). Si quieren, pueden intercambiarlo.
> Lo importante es que **cada uno haga sus commits desde su propia cuenta**.

---

## 0. Preparación (una sola vez)

1. Uno de los dos crea en GitHub un repositorio **público** llamado `bodega-adonai-yoda`
   (sin README, porque ya lo traemos) y agrega al otro como colaborador
   (*Settings → Collaborators*).
2. Cada integrante configura su identidad en su computadora (Git Bash o PowerShell):

```bash
git config --global user.name "Arteaga Yoel"        # Angel pone su nombre
git config --global user.email "correo-de-github@ejemplo.com"
```

3. Clonen el repositorio vacío y entren a la carpeta:

```bash
git clone https://github.com/USUARIO/bodega-adonai-yoda.git
cd bodega-adonai-yoda
```

> En los pasos siguientes, “copiar” significa pegar el archivo de la carpeta `vX` indicada
> dentro de la carpeta `bodega-adonai-yoda` (con el Explorador de Windows o con `cp`).

---

## 1. Versión 1 en `main` (Yoel)

| # | Copiar desde | Archivos | Comando |
|---|---|---|---|
| 1 | `v1/` | `README.md`, `.gitignore` | `git add . && git commit -m "docs: agrega README y .gitignore del proyecto"` |
| 2 | `v1/` | `AdonaiYoda.py` | `git add . && git commit -m "feat(v1): sistema base de cuentas Fiado y Saldo con validaciones corregidas"` |

```bash
git tag v1.0
git push -u origin main --tags
```

## 2. Versión 2 en la rama `feature/modularizacion` (Angel)

Angel actualiza su copia y crea la rama:

```bash
git pull
git switch -c feature/modularizacion
```

| # | Copiar desde | Archivos | Mensaje del commit |
|---|---|---|---|
| 3 | `v2/` | `utilidades.py` | `refactor: extrae entrada, validación y cadenas a utilidades.py` |
| 4 | `v2/` | `datos.py` | `refactor: crea capa de datos con arreglos paralelos y matriz de movimientos` |
| 5 | `v2/` | `cuentas.py` | `feat: lógica de cuentas con búsqueda textual, burbuja y selección` |
| 6 | `v2/` | `movimientos.py` | `feat: pagos, descuentos, depósitos y anulación con motivo sin borrar registros` |
| 7 | `v2/` | `menus.py`, `main.py`, `README.md` y **borrar** `AdonaiYoda.py` | `feat: capa de presentación y main.py; reemplaza el archivo único` |

Para cada fila: copiar los archivos y luego `git add .` y `git commit -m "mensaje"`.
En el paso 7, para borrar el archivo antiguo use: `git rm AdonaiYoda.py`.

Subir la rama y unirla mediante **Pull Request** (queda como evidencia en GitHub):

```bash
git push -u origin feature/modularizacion
```

En GitHub: *Pull requests → New pull request → base: main ← compare: feature/modularizacion
→ Create → Merge pull request*. Después, en la computadora:

```bash
git switch main
git pull
git tag v2.0
git push --tags
```

## 3. Versión 3 en la rama `feature/persistencia` (Yoel)

```bash
git switch main
git pull
git switch -c feature/persistencia
```

| # | Copiar desde | Archivos | Mensaje del commit |
|---|---|---|---|
| 8 | `v3/` | `datos.py` | `feat: persistencia en CSV, historial .log y manejo de excepciones de archivos` |
| 9 | `v3/` | `reportes.py` | `feat: estado de cuenta, resumen con nonlocal, cobros vencidos y suma recursiva` |
| 10 | `v3/` | `menus.py`, `main.py` | `feat: guardado automático, exportación .txt y menú de reportes` |
| 11 | `v3/` | carpeta `docs/` y `README.md` | `docs: agrega pseudocódigo y actualiza README a la versión 3` |

```bash
git push -u origin feature/persistencia
```

Crear el Pull Request `feature/persistencia → main`, hacer *Merge* y luego:

```bash
git switch main
git pull
git tag v3.0
git push --tags
```

---

## 4. Capturas para el informe (sección 1.5)

1. `git log --oneline --graph --all` en la consola (muestra las ramas y los merges).
2. `git branch -a` (lista de ramas locales y remotas).
3. GitHub → pestaña **Commits** de `main` (se ven los autores de cada commit).
4. GitHub → **Pull requests → Closed** (los dos PR fusionados).
5. GitHub → **Insights → Network** (gráfico de ramas).
6. GitHub → **Tags** (v1.0, v2.0, v3.0).

Pegue el enlace público del repositorio en la sección 1.5 del informe.

## 5. Verificar que todo funciona

```bash
python main.py
```

La carpeta `datos/` se crea sola al primer guardado y **no se sube** a GitHub (`.gitignore`),
porque contiene nombres y deudas de clientes.