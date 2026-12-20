class Etapa {

    constructor() {
        const entrada = document.querySelector("input[type=\"file\"]");
        entrada.addEventListener("change", this.cargarArchivo.bind(this));
    }

    cargarArchivo(event) {
        const archivo = event.target.files[0];
        const lector = new FileReader();
        lector.onload = function () {
            this.xml = $.parseXML(lector.result);
            this.procesarXML();
        }.bind(this);
        lector.readAsText(archivo);
    }

    procesarXML() {
        this.actualizarTitulo();
        this.generarInformacionGeneral();
        this.generarClasificaciones();
        this.generarMultimedia();
        this.generarAltimetria();
        const cargador = new CargadorKML();
        cargador.leerArchivoKML();
        this.limpiarSelector();
    }

    actualizarTitulo() {
        const xml = $(this.xml);
        const numero = xml.find("numero").text();
        const salida = xml.find("lugar_salida").text();
        const meta = xml.find("lugar_llegada").text();
        const fecha = xml.find("fecha").text().split("-").reverse().join("/");
        $("main > h2").text("Etapa " + numero + ": " + salida + " a " + meta + " (" + fecha + ")");
    }

    generarInformacionGeneral() {
        const xml = $(this.xml);
        const salida = xml.find("coordenadas_salida");
        const meta = xml.find("coordenadas_llegada");

        const seccion = $("<section>");
        seccion.append($("<h3>").text("Datos"));

        const datos = $("<ul>");
        datos.append($("<li>").text("Longitud: " + xml.find("longitud").text() + " km"));
        datos.append($("<li>").text("Desnivel: " + xml.find("desnivel").text() + " m"));
        datos.append($("<li>").text("Coordenadas de la salida: latitud " + salida.find("latitud_geo").text()
            + ", longitud " + salida.find("longitud_geo").text() + ", altitud " + salida.find("altitud_geo").text() + " m"));
        datos.append($("<li>").text("Coordenadas de la meta: latitud " + meta.find("latitud_geo").text()
            + ", longitud " + meta.find("longitud_geo").text() + ", altitud " + meta.find("altitud_geo").text() + " m"));
        datos.append($("<li>").text("Tiempo del ganador: " + xml.find("tiempo_ganador").text()));
        seccion.append(datos);

        seccion.append($("<h4>").text("Referencias"));
        const referencias = $("<ul>");
        xml.find("referencia").each(function () {
            const enlace = $("<a>").attr({
                href: $(this).text(),
                target: "_blank",
                title: "Abrir la referencia en una nueva pestaña"
            }).text($(this).text());
            referencias.append($("<li>").append(enlace));
        });
        seccion.append(referencias);

        $("main").append(seccion);
    }

    generarClasificaciones() {
        const xml = $(this.xml);
        const seccion = $("<section>");
        seccion.append($("<h3>").text("Clasificaciones"));

        seccion.append($("<h4>").text("Clasificación de la etapa"));
        const etapa = $("<ol>");
        xml.find("clasificacion_etapa ciclista").each(function () {
            etapa.append($("<li>").text($(this).find("nombre_ciclista").text() + " (" + $(this).find("equipo").text() + ")"));
        });
        seccion.append(etapa);

        seccion.append($("<h4>").text("Clasificación general"));
        const general = $("<ol>");
        xml.find("clasificacion_general ciclista").each(function () {
            general.append($("<li>").text($(this).find("nombre_ciclista").text() + " (" + $(this).find("equipo").text() + ")"));
        });
        seccion.append(general);

        seccion.append($("<h4>").text("Clasificación general por equipos"));
        const equipos = $("<ol>");
        xml.find("clasificacion_equipos equipo_clasificado").each(function () {
            equipos.append($("<li>").text($(this).find("nombre_equipo").text()));
        });
        seccion.append(equipos);

        $("main").append(seccion);
    }

    generarMultimedia() {
        const xml = $(this.xml);
        const seccion = $("<section>");
        seccion.append($("<h3>").text("Multimedia"));

        xml.find("fotografia").each(function () {
            const ruta = $(this).text();
            const nombre = ruta.replace("multimedia/", "").replace(".png", "").replaceAll("_", " ");
            seccion.append($("<img>").attr({ src: ruta, alt: "Fotografía de la etapa: " + nombre }));
        });

        xml.find("video").each(function () {
            const video = $("<video>").attr("controls", "controls");
            video.append($("<source>").attr({ src: $(this).text(), type: "video/mp4" }));
            video.append("Tu navegador no soporta el elemento de vídeo.");
            seccion.append(video);
        });

        xml.find("podcast").each(function () {
            const audio = $("<audio>").attr("controls", "controls");
            audio.append($("<source>").attr({ src: $(this).text(), type: "audio/mpeg" }));
            audio.append("Tu navegador no soporta el elemento de audio.");
            seccion.append(audio);
        });

        $("main").append(seccion);
    }

    generarAltimetria() {
        const seccion = $("<section>");
        seccion.append($("<h3>").text("Altimetría"));
        seccion.append($("<img>").attr({
            src: "xml/altimetria.svg",
            alt: "Gráfico de altimetría de la etapa 16"
        }));
        $("main").append(seccion);
    }

    limpiarSelector() {
        $("main > label").remove();
        $("main > input").remove();
        $("main > p").remove();
    }
}

class CargadorKML {

    constructor() {
        this.ruta_kml = "xml/etapa.kml";
    }

    leerArchivoKML() {
        fetch(this.ruta_kml)
            .then(function (respuesta) {
                return respuesta.text();
            })
            .then(function (texto) {
                this.xml = $.parseXML(texto);
                this.procesarArchivoKML();
                this.insertarCapaKML();
            }.bind(this));
    }

    procesarArchivoKML() {
        this.puntos_kml = [];
        $(this.xml).find("Placemark Point coordinates").each(function (indice, coordenadas) {
            const valores = $(coordenadas).text().trim().split(",");
            this.puntos_kml.push([Number(valores[1]), Number(valores[0])]);
        }.bind(this));
        this.salida = this.puntos_kml[0];
    }

    insertarCapaKML() {
        const seccion = $("<section>");
        seccion.append($("<h3>").text("Mapa dinámico"));
        const contenedor = $("<div>");
        seccion.append(contenedor);
        $("main").append(seccion);

        const mapa = L.map(contenedor[0]);
        const salida = this.salida;
        const simetricos = this.puntos_kml.map(function (punto) {
            return [2 * salida[0] - punto[0], 2 * salida[1] - punto[1]];
        });
        const zoom = mapa.getBoundsZoom(L.latLngBounds(this.puntos_kml.concat(simetricos)));
        mapa.setView(this.salida, zoom);
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            attribution: "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a>"
        }).addTo(mapa);
        L.marker(this.salida).addTo(mapa).bindPopup("Salida: Cortegana");
        L.polyline(this.puntos_kml, { color: "red", weight: 4 }).addTo(mapa);
    }
}

const etapa = new Etapa();