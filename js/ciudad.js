class Ciudad {

    constructor(ciudad, pais, gentilicio) {
        this.ciudad = ciudad;
        this.pais = pais;
        this.gentilicio = gentilicio;
    }

    rellenarAtributos(cantidadPoblacion, latitud, longitud, altitud) {
        this.cantidadPoblacion = cantidadPoblacion;
        this.latitud = latitud;
        this.longitud = longitud;
        this.altitud = altitud;
    }

    getCiudad() {
        return this.ciudad;
    }

    getPais() {
        return this.pais;
    }

    getInformacionSecundaria() {
        return "<ul><li>Gentilicio: " + this.gentilicio + "</li>"
             + "<li>Población: " + this.cantidadPoblacion + " habitantes</li></ul>";
    }

    escribeCoordenadas() {
        const parrafo = document.createElement("p");
        parrafo.textContent = "Coordenadas: latitud " + this.latitud
            + ", longitud " + this.longitud + ", altitud " + this.altitud + " m";
        document.querySelector("main section").appendChild(parrafo);
    }

    getMeteorologia() {
        $.ajax({
            dataType: "xml",
            url: "https://api.openweathermap.org/data/2.5/weather",
            data: {
                lat: this.latitud,
                lon: this.longitud,
                appid: "893690e18f57b488a1878a7c5d4065a3",
                mode: "xml",
                units: "metric",
                lang: "es"
            },
            success: function (datos) {
                this.procesarXML(datos);
            }.bind(this)
        });
    }

    procesarXML(datos) {
        const xml = $(datos);
        const hora = function (fecha) {
            return new Date(fecha + "Z").toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit" });
        };
        const temperatura = xml.find("temperature").attr("value") + " ºC";
        const sensacion = xml.find("feels_like").attr("value") + " ºC";
        const humedad = xml.find("humidity").attr("value") + " %";
        const presion = xml.find("pressure").attr("value") + " hPa";
        const velocidad = xml.find("wind speed").attr("value") + " m/s";
        const direccion = xml.find("wind direction").attr("value") + "º (" + xml.find("wind direction").attr("code") + ")";
        const amanecer = hora(xml.find("sun").attr("rise"));
        const atardecer = hora(xml.find("sun").attr("set"));
        const icono = xml.find("weather").attr("icon");
        const descripcion = xml.find("weather").attr("value");

        const seccion = $("<section>");
        seccion.append($("<h3>").text("El tiempo meteorológico hoy (" + new Date().toLocaleDateString("es-ES", { day: "2-digit", month: "2-digit", year: "numeric" }) + ")"));
        seccion.append($("<img>").attr({
            src: "https://openweathermap.org/img/wn/" + icono + "@2x.png",
            alt: descripcion
        }));
        const lista = $("<ul>");
        lista.append($("<li>").text("Temperatura: " + temperatura));
        lista.append($("<li>").text("Sensación térmica: " + sensacion));
        lista.append($("<li>").text("Humedad: " + humedad));
        lista.append($("<li>").text("Presión atmosférica: " + presion));
        lista.append($("<li>").text("Velocidad del viento: " + velocidad));
        lista.append($("<li>").text("Dirección del viento: " + direccion));
        lista.append($("<li>").text("Salida del sol: " + amanecer));
        lista.append($("<li>").text("Puesta del sol: " + atardecer));
        seccion.append(lista);
        $("main").append(seccion);
    }
}

const ciudad = new Ciudad("Cortegana", "España", "corteganés/corteganesa");
ciudad.rellenarAtributos(4618, 37.914523, -6.819944, 612);

const seccion = document.createElement("section");
const titulo = document.createElement("h3");
titulo.textContent = ciudad.getCiudad() + " (" + ciudad.getPais() + ")";
seccion.appendChild(titulo);
seccion.insertAdjacentHTML("beforeend", ciudad.getInformacionSecundaria());

document.querySelector("main h2").insertAdjacentElement("afterend", seccion);
ciudad.escribeCoordenadas();
ciudad.getMeteorologia();
