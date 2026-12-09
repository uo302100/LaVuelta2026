class Carrusel {

    constructor(busqueda) {
        this.busqueda = busqueda;
        this.actual = 0;
        this.maximo = 4;
    }

    getFotografias() {
        $.ajax({
            dataType: "json",
            url: "https://api.flickr.com/services/feeds/photos_public.gne?jsoncallback=?",
            data: {
                tags: this.busqueda,
                tagmode: "any",
                format: "json"
            },
            success: function (datos) {
                this.procesarJSONFotografias(datos);
                this.mostrarFotografias();
            }.bind(this)
        });
    }

    procesarJSONFotografias(datos) {
        this.fotografias = [];
        for (let i = 0; i <= this.maximo; i++) {
            const foto = datos.items[i];
            this.fotografias.push({
                titulo: foto.title,
                url: foto.media.m.replace("_m.", "_z.")
            });
        }
    }

    mostrarFotografias() {
        const articulo = $("<article>");
        articulo.append($("<h2>").text("Instantáneas de LaVuelta"));
        articulo.append($("<img>").attr({
            src: this.fotografias[this.actual].url,
            alt: this.fotografias[this.actual].titulo
        }));
        $("main > h2").after(articulo);
        setInterval(this.cambiarFotografia.bind(this), 3000);
    }

    cambiarFotografia() {
        if (this.actual < this.maximo) {
            this.actual++;
        } else {
            this.actual = 0;
        }
        $("article h2 + img").attr({
            src: this.fotografias[this.actual].url,
            alt: this.fotografias[this.actual].titulo
        });
    }
}
