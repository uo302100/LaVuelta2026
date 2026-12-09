class Ciclista {
    constructor(dorsal, nombre, apellidos, fechaNacimiento, nacionalidad, nacionalidadCodigo) {
        this.dorsal = dorsal;
        this.nombre = nombre;
        this.apellidos = apellidos;
        this.fechaNacimiento = fechaNacimiento;
        this.nacionalidad = nacionalidad;
        this.nacionalidadCodigo = nacionalidadCodigo;
    }

    getNombreCompleto() {
        return this.nombre + " - " + this.apellidos;
    }

    getDorsal() {
        return this.dorsal;
    }

    getInformacionAdicional() {
        return this.fechaNacimiento + ", " + this.nacionalidad;
    }
}

class Equipo {
    constructor(nombre, codigoUCI, pais) {
        this.nombre = nombre;
        this.codigoUCI = codigoUCI;
        this.pais = pais;
        this.alineacion = [];
    }

    rellenarAtributos(nombreDirector, categoria, direccion) {
        this.nombreDirector = nombreDirector;
        this.categoria = categoria;
        this.direccion = direccion;
    }

    datosBasicos() {
        return this.nombre + " (" + this.codigoUCI + ")";
    }

    getPais() {
        return this.pais;
    }

    getInformacionSecundaria() {
        return "<ul><li>Director: " + this.nombreDirector + "</li>"
             + "<li>Categoría: " + this.categoria + "</li></ul>";
    }

    getPaginaWeb() {
        const parrafo = document.createElement("p");
        const enlace = document.createElement("a");
        enlace.href = this.direccion;
        enlace.textContent = "Ficha del equipo en La Vuelta";
        parrafo.appendChild(enlace);
        document.querySelector("main section").appendChild(parrafo);
    }

    async leerEquipo() {
        const respuesta = await fetch("js/recursos/lavuelta.json");
        const datos = await respuesta.json();
        const miEquipo = datos.equipos.find(e => e.codigo_uci === this.codigoUCI);
        this.alinearCiclistas(miEquipo.corredores);
    }

    alinearCiclistas(corredores) {
        corredores.forEach(c => {
            this.alineacion.push(new Ciclista(c.dorsal, c.nombre, c.apellidos,
                c.fecha_nacimiento, c.nacionalidad, c.nacionalidad_codigo));
        });
    }

    mostrarAlineacion() {
        const seccion = document.querySelector("main > section:last-of-type");
        const ordenados = [...this.alineacion].sort((a, b) => a.getDorsal() - b.getDorsal());
        ordenados.forEach(ciclista => {
            const tarjeta = "<article><h4>" + ciclista.getNombreCompleto() + "</h4>"
                + "<img src=\"multimedia/ciclista.png\" alt=\"Icono genérico de un ciclista\" width=\"128\" height=\"128\" />"
                + "<p>Dorsal " + ciclista.getDorsal() + "</p>"
                + "<p>" + ciclista.getInformacionAdicional() + "</p></article>";
            seccion.insertAdjacentHTML("beforeend", tarjeta);
        });
    }
}

const equipo = new Equipo("Burgos Burpellet BH", "BBH", "España");
equipo.rellenarAtributos("Jesús Ezquerra", "UCI ProTeam",
    "https://www.lavuelta.es/es/equipo/BBH/burgos-burpellet-bh");

const seccion = document.createElement("section");
const titulo = document.createElement("h3");
titulo.textContent = equipo.datosBasicos() + " - " + equipo.getPais();
seccion.appendChild(titulo);
seccion.insertAdjacentHTML("beforeend", equipo.getInformacionSecundaria());

document.querySelector("main h2").insertAdjacentElement("afterend", seccion);
equipo.getPaginaWeb();
equipo.leerEquipo().then(() => equipo.mostrarAlineacion());
