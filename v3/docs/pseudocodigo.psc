// =========================================================
// PSEUDOCÓDIGO - BODEGA ADONAI YODA (versión final, v3)
// Notación estilo PSeInt. Los arreglos paralelos guardan las
// cuentas; la matriz "movimientos" guarda cada operación.
// =========================================================

Algoritmo BodegaAdonaiYoda
    // ---- Declaración de estructuras de datos ----
    Definir id_cuentas, montos Como Real            // arreglos paralelos
    Definir nombres, tipos, fechas_pago Como Cadena
    Definir movimientos Como Cadena                  // matriz N x 8
    Definir opcion Como Entero
    Dimension id_cuentas[50], nombres[50], tipos[50], montos[50], fechas_pago[50]
    Dimension movimientos[2000, 8]

    // ---- Recuperar datos guardados (persistencia) ----
    exito <- CargarDatos("cuentas.csv", "movimientos.csv")
    Si NO exito Entonces
        Escribir "No se pudieron leer los archivos de datos."
    SiNo
        Repetir                                      // bucle del menú principal
            Escribir "1.Cuentas 2.Compras 3.Pagos 4.Reportes 5.Guardar y salir"
            opcion <- LeerEntero("Seleccione: ", 1, 5)
            Segun opcion Hacer
                1: MenuCuentas()       // crear, listar, buscar, modificar, ordenar, eliminar
                2: MenuCompras()       // registrar, ver movimientos, anular con motivo
                3: MenuPagos()         // pago, descuento, depósito
                4: MenuReportes()      // estado de cuenta, .txt, resumen, cobros, historial
            FinSegun
        Hasta Que opcion = 5
        GuardarDatos()                               // escribe los CSV
        RegistrarHistorial("FIN DE SESION")          // agrega línea al .log
    FinSi
FinAlgoritmo

// ---- Lectura validada de un entero (bucle + excepción) ----
SubProceso valor <- LeerEntero(mensaje, minimo, maximo)
    Definir valido Como Logico
    valido <- Falso
    Mientras NO valido Hacer
        Escribir mensaje
        Leer texto
        Si EsNumeroEntero(texto) Y minimo <= ConvertirANumero(texto) <= maximo Entonces
            valor <- ConvertirANumero(texto)
            valido <- Verdadero
        SiNo
            Escribir "Error: ingrese un número entero dentro del rango."
        FinSi
    FinMientras
FinSubProceso

// ---- Crear cuenta ----
SubProceso CrearCuenta(nombre, tipo, fecha)
    nombre <- Normalizar(nombre)                     // strip, split, join, title
    Si Longitud(nombre) < 3 O ContieneDigitos(nombre) Entonces
        Escribir "Nombre no válido"
    SiNo
        Si BuscarNombre(nombre) <> -1 Entonces
            Escribir "Ya existe una cuenta con ese nombre"
        SiNo
            n <- n + 1
            id_cuentas[n] <- NuevoId(); nombres[n] <- nombre; tipos[n] <- tipo
            montos[n] <- 0;              fechas_pago[n] <- fecha
            Escribir "Cuenta creada con ID ", id_cuentas[n]
        FinSi
    FinSi
FinSubProceso

// ---- Registrar compra ----
SubProceso RegistrarCompra(id, concepto, monto)
    pos <- BuscarPosicion(id)                        // búsqueda lineal
    Si pos = -1 O monto <= 0 O concepto = "" Entonces
        Escribir "Datos no válidos"
    SiNo
        Si tipos[pos] = "Saldo" Y monto > montos[pos] Entonces
            Escribir "Saldo insuficiente: sugerir depósito o pago normal"
        SiNo
            Si tipos[pos] = "Fiado" Entonces
                montos[pos] <- montos[pos] + monto   // aumenta la deuda
            SiNo
                montos[pos] <- montos[pos] - monto   // descuenta el saldo
            FinSi
            AgregarMovimiento(id, "COMPRA", concepto, monto, "")
            GuardarDatos(); RegistrarHistorial("COMPRA")
        FinSi
    FinSi
FinSubProceso

// ---- Pago de deuda (solo Fiado) ----
SubProceso RegistrarPago(id, monto)
    pos <- BuscarPosicion(id)
    Si pos = -1 O tipos[pos] <> "Fiado" O monto <= 0 Entonces
        Escribir "Operación no válida para esta cuenta"
    SiNo
        Si monto > montos[pos] Entonces
            Escribir "El pago supera la deuda actual"
        SiNo
            montos[pos] <- montos[pos] - monto
            AgregarMovimiento(id, "PAGO", "Pago de deuda", monto, "")
            Si montos[pos] > 0 Entonces
                fechas_pago[pos] <- LeerFecha("Nueva fecha aproximada: ")
            FinSi
        FinSi
    FinSi
FinSubProceso

// ---- Anular compra sin borrarla ----
SubProceso AnularCompra(id_mov, motivo)
    i <- BuscarMovimiento(id_mov)
    Si motivo = "" O i = -1 O movimientos[i, TIPO] <> "COMPRA" O movimientos[i, ESTADO] = "ANULADA" Entonces
        Escribir "No se puede anular"
    SiNo
        pos <- BuscarPosicion(movimientos[i, CUENTA])
        Si tipos[pos] = "Fiado" Entonces
            montos[pos] <- montos[pos] - movimientos[i, MONTO]
        SiNo
            montos[pos] <- montos[pos] + movimientos[i, MONTO]
        FinSi
        movimientos[i, ESTADO] <- "ANULADA"; movimientos[i, MOTIVO] <- motivo
        AgregarMovimiento(movimientos[i, CUENTA], "ANULACION", "Anula #" + id_mov, movimientos[i, MONTO], motivo)
    FinSi
FinSubProceso

// ---- Ordenamiento por selección (mayor monto primero) ----
SubProceso OrdenarPorMonto()
    Para i <- 1 Hasta n - 1 Hacer
        mayor <- i
        Para j <- i + 1 Hasta n Hacer
            Si montos[j] > montos[mayor] Entonces mayor <- j FinSi
        FinPara
        Si mayor <> i Entonces IntercambiarEnTodosLosArreglos(i, mayor) FinSi
    FinPara
FinSubProceso

// ---- Suma recursiva de montos ----
Funcion total <- SumarRecursivo(valores, indice, n)
    Si indice > n Entonces
        total <- 0                                   // caso base
    SiNo
        total <- valores[indice] + SumarRecursivo(valores, indice + 1, n)
    FinSi
FinFuncion
