class Buscador {

    constructor() {
        const lupa = document.querySelector("search label img");
        lupa.addEventListener("click", this.buscar.bind(this));

        const entrada = document.querySelector("search input");
        entrada.addEventListener("keypress", function (event) {
            if (event.key === "Enter") {
                this.buscar(event);
            }
        }.bind(this));
    }

    buscar(event) {
        this.limpiar_busqueda();
        const resultados = [];
        const texto_buscar = document.querySelector("search input").value;

        if (texto_buscar !== "") {
            const regexp = new RegExp(texto_buscar, "gi");
            const nodos = document.createTreeWalker(document.querySelector("body"), NodeFilter.SHOW_TEXT);
            let nodo = nodos.nextNode();

            while (nodo) {
                if (regexp.test(nodo.textContent)) {
                    resultados.push(nodo);
                }
                regexp.lastIndex = 0;
                nodo = nodos.nextNode();
            }

            resultados.forEach(function (node) {
                const partes = node.textContent.split(new RegExp(`(${texto_buscar})`, 'gi'));
                node.replaceWith(...partes.map((parte, indice) => {
                    if (indice % 2 === 0) return document.createTextNode(parte);
                    const marca = document.createElement('mark');
                    marca.textContent = parte;
                    return marca;
                }));
            });

            const primero = document.querySelector("main :not(option) > mark");
            if (primero) {
                event.preventDefault();
                primero.scrollIntoView({ block: "center" });
            }
        }
    }

    limpiar_busqueda() {
        document.querySelectorAll("mark").forEach(function (marca) {
            marca.replaceWith(document.createTextNode(marca.textContent));
        });
        document.body.normalize();
    }
}

const buscador = new Buscador();
