// =========================================================
// PSEUDOCÓDIGO - BODEGA ADONAI YODA (versión final EF, v4.0)
// Notación estilo PSeInt. Los datos se guardan en una base de
// datos SQLite (tablas usuarios, cuentas, movimientos y
// auditoria). Cada cambio y su auditoría se guardan juntos en
// una TRANSACCIÓN: si algo falla, no se guarda nada (ROLLBACK).
// =========================================================

Algoritmo BodegaAdonaiYoda
    Definir opcion, intentos Como Entero
    Definir acceso Como Logico

    AbrirBaseDeDatos("datos/bodega.db")              // crea las tablas si no existen
    Si ContarUsuarios() = 0 Entonces
        RegistrarAdministradorInicial()              // primera ejecución
    FinSi

    // ---- Autenticación: máximo 3 intentos por ejecución ----
    acceso <- Falso
    intentos <- 0
    Mientras NO acceso Y intentos < 3 Hacer
        Leer usuario
        Leer clave                                   // se lee sin mostrarla
        acceso <- IniciarSesion(usuario, clave)
        intentos <- intentos + 1
    FinMientras

    Si acceso Entonces
        Repetir                                      // bucle del menú principal
            Escribir "1.Cuentas 2.Compras 3.Pagos 4.Reportes/Exportar 5.Seguridad 6.Salir"
            opcion <- LeerEntero("Seleccione: ", 1, 6)
            Segun opcion Hacer
                1: MenuCuentas()       // crear, listar, buscar, modificar, ordenar, eliminar
                2: MenuCompras()       // registrar, estado de cuenta, anular (ADMIN)
                3: MenuPagos()         // pago, descuento(ADMIN), depósito
                4: MenuReportes()      // resumen, cobros, exportar CSV/JSON/TXT/BIN/PDF
                5: MenuSeguridad()     // auditoría, usuarios, cambiar contraseña
            FinSegun
        Hasta Que opcion = 6
        RegistrarAuditoria("CERRAR SESION", "usuarios", "Salida del sistema")
    SiNo
        Escribir "Demasiados intentos. El programa se cerrará."
    FinSi
    CerrarBaseDeDatos()
FinAlgoritmo


// ---- Inicio de sesión con bloqueo tras 5 fallos ----
Funcion acceso <- IniciarSesion(usuario, clave)
    fila <- ConsultarSQL("SELECT * FROM usuarios WHERE usuario = ?", usuario)  // usa "?"
    acceso <- Falso
    Si fila = NULO Entonces
        RegistrarAuditoria("ACCESO DENEGADO", "usuarios", "Usuario inexistente")
        Escribir "Usuario o contraseña incorrectos"
    SiNo
        Si fila.activo = 0 Entonces
            Escribir "Usuario bloqueado"
        SiNo
            Si PBKDF2(clave, fila.sal) = fila.hash_clave Entonces
                fila.intentos_fallidos <- 0
                GuardarSesion(fila.usuario, fila.rol)
                RegistrarAuditoria("INICIAR SESION", "usuarios", "Ingreso correcto")
                acceso <- Verdadero
            SiNo
                fila.intentos_fallidos <- fila.intentos_fallidos + 1
                Si fila.intentos_fallidos >= 5 Entonces
                    fila.activo <- 0                  // bloqueo
                FinSi
                RegistrarAuditoria("ACCESO DENEGADO", "usuarios", "Contraseña incorrecta")
                Escribir "Usuario o contraseña incorrectos"
            FinSi
        FinSi
    FinSi
FinFuncion


// ---- Lectura validada de un monto (rechaza texto, nan, inf, <= 0) ----
Funcion valor <- LeerMonto(mensaje)
    Definir valido Como Logico
    valido <- Falso
    Mientras NO valido Hacer
        Escribir mensaje
        Leer texto
        texto <- Reemplazar(texto, ",", ".")
        Si EsNumero(texto) Y EsFinito(texto) Y ConvertirANumero(texto) > 0 Y
           ConvertirANumero(texto) <= 100000 Entonces
            valor <- ConvertirANumero(texto)
            valido <- Verdadero
        SiNo
            Escribir "Error: el monto debe ser un número mayor que cero."
        FinSi
    FinMientras
FinFuncion


// ---- Registrar compra (CORE del negocio) ----
SubProceso RegistrarCompra(id, concepto, monto)
    cuenta <- ConsultarSQL("SELECT * FROM cuentas WHERE id = ?", id)
    Si cuenta = NULO O monto <= 0 O concepto = "" Entonces
        Escribir "Datos no válidos"
    SiNo
        Si cuenta.tipo = "Saldo" Y monto > cuenta.monto Entonces
            Escribir "Saldo insuficiente: sugerir depósito o pago normal"
        SiNo
            Si cuenta.tipo = "Fiado" Entonces
                nuevo <- cuenta.monto + monto        // aumenta la deuda
            SiNo
                nuevo <- cuenta.monto - monto        // descuenta el saldo
            FinSi
            IniciarTransaccion()
                EjecutarSQL("UPDATE cuentas SET monto = ? WHERE id = ?", nuevo, id)
                EjecutarSQL("INSERT INTO movimientos ... VALUES (?, ?, 'COMPRA', ?, ?)", ...)
                RegistrarAuditoria("INSERTAR", "movimientos", "COMPRA " + concepto)
            ConfirmarTransaccion()                   // COMMIT (o ROLLBACK si hubo error)
            Escribir "Compra registrada. Nuevo monto: ", nuevo
        FinSi
    FinSi
FinSubProceso


// ---- Pago de deuda (solo Fiado) ----
SubProceso RegistrarPago(id, monto)
    cuenta <- ConsultarSQL("SELECT * FROM cuentas WHERE id = ?", id)
    Si cuenta = NULO O cuenta.tipo <> "Fiado" O monto <= 0 Entonces
        Escribir "Operación no válida para esta cuenta"
    SiNo
        Si monto > cuenta.monto Entonces
            Escribir "El pago supera la deuda actual"
        SiNo
            IniciarTransaccion()
                EjecutarSQL("UPDATE cuentas SET monto = ? WHERE id = ?", cuenta.monto - monto, id)
                EjecutarSQL("INSERT INTO movimientos ... 'PAGO' ...")
                RegistrarAuditoria("INSERTAR", "movimientos", "PAGO")
            ConfirmarTransaccion()
        FinSi
    FinSi
FinSubProceso


// ---- Anular compra sin borrarla (solo ADMIN) ----
SubProceso AnularCompra(id_mov, motivo)
    Si Rol() <> "ADMIN" Entonces
        RegistrarAuditoria("ACCESO DENEGADO", "-", "AnularCompra sin permiso")
        Escribir "Permiso denegado"
    SiNo
        mov <- ConsultarSQL("SELECT * FROM movimientos WHERE id = ?", id_mov)
        Si motivo = "" O mov = NULO O mov.tipo <> "COMPRA" O mov.estado = "ANULADA" Entonces
            Escribir "No se puede anular"
        SiNo
            IniciarTransaccion()
                EjecutarSQL("UPDATE movimientos SET estado='ANULADA', motivo=? WHERE id=?", ...)
                RevertirMontoDeLaCuenta(mov)
                EjecutarSQL("INSERT INTO movimientos ... 'ANULACION' ...")
                RegistrarAuditoria("MODIFICAR", "movimientos", "Compra anulada: " + motivo)
            ConfirmarTransaccion()
        FinSi
    FinSi
FinSubProceso


// ---- Exportar un conjunto de datos ----
SubProceso Exportar(datos, formatos)
    Para cada formato en formatos Hacer
        Segun formato Hacer
            "CSV":  EscribirCSV(datos)               // protege = + - @ con '
            "JSON": EscribirJSON(datos)
            "TXT":  EscribirTablaAnchoFijo(datos)
            "BIN":  EscribirBinario(datos)           // firma BADY + struct
            "PDF":  EscribirPDF(datos)               // PDF 1.4 generado sin librerías
        FinSegun
    FinPara
    RegistrarAuditoria("EXPORTAR", datos.nombre, "Formatos: " + formatos)
FinSubProceso


// ---- Ordenamiento por selección (mayor monto primero) ----
SubProceso lista <- OrdenarPorMonto(lista, n)
    Para i <- 1 Hasta n - 1 Hacer
        mayor <- i
        Para j <- i + 1 Hasta n Hacer
            Si lista[j].monto > lista[mayor].monto Entonces mayor <- j FinSi
        FinPara
        Si mayor <> i Entonces Intercambiar(lista[i], lista[mayor]) FinSi
    FinPara
FinSubProceso


// ---- Suma recursiva por divide y vencerás ----
Funcion total <- SumarRecursivo(valores, inicio, fin)
    Si fin - inicio <= 0 Entonces
        total <- 0                                   // caso base: vacío
    SiNo
        Si fin - inicio = 1 Entonces
            total <- valores[inicio]                 // caso base: un elemento
        SiNo
            medio <- Trunc((inicio + fin) / 2)
            total <- SumarRecursivo(valores, inicio, medio) +
                     SumarRecursivo(valores, medio, fin)
        FinSi
    FinSi
FinFuncion
