class Formulario {

    constructor() {
        this.puntuacion = 0;
        const boton = document.querySelector("form button[type=\"submit\"]");
        boton.addEventListener("click", this.analizar.bind(this));
    }

    analizar(event) {
        event.preventDefault();
        const form = event.target.closest("form");
        if (!form.reportValidity()) {
            return;
        }
        this.formulario = form;
        this.puntuacion = 0;

        const numero = form.querySelector('input[name="numero-etapa"]');
        const fecha = form.querySelector('input[name="fecha"]');
        const salida = form.querySelector('select[name="salida"]');
        const llegada = form.querySelector('select[name="llegada"]');
        const tipo = form.querySelector('input[name="tipo_etapa"]:checked');
        const hitos = form.querySelectorAll('input[name="hitos"]:checked');
        const hitosMarcados = [...hitos].map(h => h.value).join(", ");
        const hitosCorrectos = form.querySelector('input[name="hitos"]').closest("fieldset").dataset.respuesta;
        const longitud = form.querySelector('input[name="longitud"]');
        const desnivel = form.querySelector('input[name="desnivel"]');

        if (numero.value === numero.dataset.respuesta) this.puntuacion++;
        if (fecha.value === fecha.dataset.respuesta) this.puntuacion++;
        if (salida.value === salida.dataset.respuesta) this.puntuacion++;
        if (llegada.value === llegada.dataset.respuesta) this.puntuacion++;
        if (tipo.value === tipo.closest("fieldset").dataset.respuesta) this.puntuacion++;
        if (hitosMarcados === hitosCorrectos) this.puntuacion++;
        if (Number(longitud.value) === Number(longitud.dataset.respuesta)) this.puntuacion++;
        if (desnivel.value === desnivel.dataset.respuesta) this.puntuacion++;

        this.dureza = form.querySelector('input[name="dureza"]').value;
        this.descripcion = form.querySelector('textarea[name="descripcion"]').value;
        this.usuario = form.querySelector('input[name="usuario"]').value;

        this.calificar();
    }

    calificar() {
        const parrafo = document.createElement("p");
        parrafo.textContent = this.usuario + " has obtenido " + this.puntuacion
            + " puntos, la dureza que has asignado a la etapa es " + this.dureza
            + " y tu descripción " + this.descripcion;
        this.formulario.insertAdjacentElement("afterend", parrafo);
    }
}

const formulario = new Formulario();
