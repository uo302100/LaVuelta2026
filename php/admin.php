<?php
//Declarar el uso estricto de tipos
declare(strict_types=1);
//Cargar controladorAdmin.php
require_once 'controladorAdmin.php';
//Crear instancia de la clase ControladorAdmin
$controlador = new ControladorAdmin();
//Invocar al metodo para obtener el contenido completo que se incorpora a <main> de Admin
$contenidoMain = $controlador->obtenerContenidoMain();
?>
<!DOCTYPE HTML>

<html lang="es">
<head>
    <!-- Datos que describen el documento -->
    <meta charset="UTF-8" />
    <title>LaVuelta2026: Administración</title>

    <meta name="author" content="Álvaro Pérez-Arango Ramos" />
    <meta name="description" content="Zona privada de administración de la base de datos del proyecto LaVuelta2026" />

    <meta name="viewport" content="width=device-width, initial-scale=1.0" />

    <!--Enlace a las hojas de estilo-->
    <link rel="stylesheet" type="text/css" href="../estilo/estilo.css" />
    <link rel="stylesheet" type="text/css" href="../estilo/layout.css" />
    <link rel="icon" type="image/x-icon" href="../multimedia/favicon.ico" />
    <script src="../js/menu.js" defer="defer"></script>
    <script src="../js/buscador.js" defer="defer"></script>
</head>

<body>
    <header>
        <h1><a href="../index.html" title="Página principal de LaVuelta2026">LaVuelta2026</a></h1>
        <button type="button" aria-label="Abrir menú de navegación" aria-expanded="false">☰</button>
        <nav>
            <a href="../index.html" title="Página principal de LaVuelta2026">Inicio</a>
            <a href="../ciclista.html" title="Información sobre el ciclista">Ciclista</a>
            <a href="../equipo.html" title="Información sobre el equipo">Equipo</a>
            <a href="../etapa.html" title="Información sobre la etapa">Etapa</a>
            <a href="../meteorologia.html" title="Información meteorológica de la etapa">Meteorología</a>
            <a href="../clasificaciones.php" title="Clasificaciones de la carrera">Clasificaciones</a>
            <a href="../juegos.html" title="Juego de preguntas sobre la etapa">Juegos</a>
            <a href="../ayuda.html" title="Ayuda y guía del sitio web">Ayuda</a>
        </nav>
    </header>
    <!-- Herramientas -->
    <div>
        <search aria-label="Buscador">
            <label for="busqueda"><img src="../multimedia/buscador.png" alt="icono lupa" width="16" height="16" /></label>
            <input type="search" id="busqueda" aria-label="Buscar" placeholder="Buscar…" />
        </search>
        <a href="admin.php" title="Zona privada de administración" aria-current="page"><img src="../multimedia/admin.png" alt="icono admin" width="16" height="16" /> Admin</a>
    </div>
    <nav aria-label="migas">
        <ol>
            <li><a href="../index.html" title="Página principal de LaVuelta2026">Inicio</a></li>
            <li aria-hidden="true">&gt;&gt;</li>
            <li>Admin</li>
        </ol>
    </nav>
    <main>
        <?= $contenidoMain ?>
    </main>

    <footer>
        <p>Álvaro Pérez-Arango Ramos</p>
        <address>
            <a href="mailto:UO302100@uniovi.es" title="Enviar un correo electrónico al autor">UO302100@uniovi.es</a>
        </address>
    </footer>
</body>

</html>
