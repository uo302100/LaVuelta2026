class Noticias {

    constructor(busqueda) {
        this.busqueda = busqueda;
        this.url = "https://api.thenewsapi.com/v1/news/all";
    }

    buscar() {
        const parametros = new URLSearchParams({
            api_token: "o5e5vJYLC60mMM1mW5CZZ1j8TuutmwG4psfIVyCn",
            search: this.busqueda,
            language: "es",
            published_after: "2026-01-01"
        });
        return fetch(this.url + "?" + parametros)
            .then(function (respuesta) {
                return respuesta.json();
            });
    }

    procesarInformacion(datos) {
        const seccion = $("<section>");
        seccion.append($("<h2>").text("Noticias"));
        datos.data.forEach(function (noticia) {
            seccion.append($("<h3>").text(noticia.title));
            seccion.append($("<p>").text(noticia.description));
            seccion.append($("<a>").attr({
                href: noticia.url,
                title: "Leer la noticia completa en " + noticia.source
            }).text(noticia.source));
        });
        $("main").append(seccion);
    }
}
