import xml.etree.ElementTree as ET

class SvgGenerator:
    """
    Clase que procesa un archivo XML mediante XPath con namespaces
    y genera un gráfico vectorial SVG con el perfil de altimetría de la etapa.
    """

    def __init__(self, xml_filename, svg_filename):
        self.xml_filename = xml_filename
        self.svg_filename = svg_filename
        # Namespace obligatorio según el esquema etapa.xsd
        self.namespaces = {'ns': 'http://www.uniovi.es'}

    def cargar_xml(self):
        """Carga el documento XML y devuelve el nodo raíz."""
        tree = ET.parse(self.xml_filename)
        return tree.getroot()

    def obtener_datos_punto(self, elem):
        """Extrae altitud y distancia desde la salida de un elemento XML usando XPath."""
        alt_text = elem.find('ns:altitud_geo', self.namespaces).text.strip()
        dist_elem = elem.find('ns:distancia_salida', self.namespaces)
        dist_text = dist_elem.text.strip() if dist_elem is not None else "0.0"
        return float(alt_text), float(dist_text)

    def x_svg(self, dist):
        """Escala una distancia (km) a la coordenada X del lienzo SVG."""
        return self.margen_izq + (dist / self.longitud_total) * self.ancho_util

    def y_svg(self, alt):
        """Escala una altitud (m) a la coordenada Y del lienzo SVG."""
        return self.alto_svg - self.margen_inf - (alt / self.max_alt) * self.alto_util

    def obtener_iconos(self, tipo, bonificable):
        """Devuelve los iconos (texto y color) de un hito. Si es bonificable lleva dos."""
        if "especial" in tipo:
            iconos = [("E", "#f2a03d")]
        elif "Puerto" in tipo:
            categoria = [c for c in tipo if c.isdigit()]
            iconos = [(categoria[0] if categoria else "P", "#f2a03d")]
        else:
            iconos = [("SP", "#dfe487")]
        if bonificable == "si":
            iconos.append(("B", "#a9c065"))
        return iconos

    def obtener_rotulo(self, punto):
        """Texto de un punto con nombre: población, altitud y kilómetro."""
        return f"{punto['nombre']} / {int(punto['alt'])} m (km {punto['dist']:g})"

    def dibujar_icono(self, f, x, y, texto, color):
        """Dibuja un icono con forma de escudo cuya punta inferior está en (x, y)."""
        f.write(f'  <path d="M {x - 14:.1f} {y - 28:.1f} h 28 v 14 a 14 14 0 0 1 -28 0 z" fill="{color}" />\n')
        f.write(f'  <text x="{x:.1f}" y="{y - 11:.1f}" class="texto-icono" text-anchor="middle">{texto}</text>\n')

    def generar_svg(self):
        root = self.cargar_xml()

        # Extraer la longitud total de la etapa mediante XPath
        longitud_total = float(root.find('ns:longitud', self.namespaces).text.strip())

        desnivel = int(root.find('ns:desnivel', self.namespaces).text.strip())

        # Extraer Salida y Llegada
        salida = root.find('ns:coordenadas_salida', self.namespaces)
        alt_salida, _ = self.obtener_datos_punto(salida)
        lugar_salida = root.find('ns:lugar_salida', self.namespaces).text.strip()

        llegada = root.find('ns:coordenadas_llegada', self.namespaces)
        alt_llegada, _ = self.obtener_datos_punto(llegada)
        lugar_llegada = root.find('ns:lugar_llegada', self.namespaces).text.strip()

        # Extraer Hitos y Puntos Anónimos mediante expresiones XPath
        hitos = root.findall('.//ns:hito', self.namespaces)
        puntos_anonimos = root.findall('.//ns:punto_anonimo', self.namespaces)

        # Recopilar todos los puntos del perfil
        puntos = [{'dist': 0.0, 'alt': alt_salida, 'nombre': lugar_salida, 'iconos': [("S", "#5bc4e8")]}]

        for h in hitos:
            alt, dist = self.obtener_datos_punto(h)
            nombre = h.find('ns:nombre_hito', self.namespaces).text.strip()
            tipo = h.find('ns:tipo_hito', self.namespaces).text.strip()
            iconos = self.obtener_iconos(tipo, h.get('bonificable'))
            puntos.append({'dist': dist, 'alt': alt, 'nombre': nombre, 'iconos': iconos})

        for p in puntos_anonimos:
            alt, dist = self.obtener_datos_punto(p)
            # El nombre de los puntos anónimos es opcional
            nombre = p.findtext('ns:nombre_punto', '', self.namespaces).strip()
            puntos.append({'dist': dist, 'alt': alt, 'nombre': nombre, 'iconos': []})

        puntos.append({'dist': longitud_total, 'alt': alt_llegada, 'nombre': lugar_llegada, 'iconos': [("M", "#d3321d")]})

        # Ordenar cronológicamente por distancia recorrida
        puntos.sort(key=lambda x: x['dist'])

        # Parámetros de dimensionamiento del lienzo SVG
        ancho_svg = 800
        margen_izq = 90
        x_eje = margen_izq - 22  # la escala de altitud se separa para no pisar el icono de salida
        margen_der = 48
        margen_inf = 90

        ancho_util = ancho_svg - margen_izq - margen_der
        alto_util = 270

        max_alt = max(p['alt'] for p in puntos) + 100

        # El margen superior crece si el rótulo de un puerto alto no cabe
        margen_sup = 240
        for p in puntos:
            if p['nombre']:
                alto_rotulo = 24 + 32 * len(p['iconos']) + 8 * len(self.obtener_rotulo(p))
                espacio = (max_alt - p['alt']) / max_alt * alto_util
                margen_sup = max(margen_sup, int(alto_rotulo - espacio))
        alto_svg = margen_sup + alto_util + margen_inf

        # Parámetros que usan los métodos de escalado x_svg() e y_svg()
        self.longitud_total = longitud_total
        self.alto_svg = alto_svg
        self.margen_izq = margen_izq
        self.margen_inf = margen_inf
        self.ancho_util = ancho_util
        self.alto_util = alto_util
        self.max_alt = max_alt

        # Construcción de las listas de puntos para las etiquetas SVG polyline y polygon
        puntos_linea = []
        puntos_poligono = [f"{self.x_svg(0):.1f},{alto_svg - margen_inf}"]

        for p in puntos:
            x = self.x_svg(p['dist'])
            y = self.y_svg(p['alt'])
            puntos_linea.append(f"{x:.1f},{y:.1f}")
            puntos_poligono.append(f"{x:.1f},{y:.1f}")

        puntos_poligono.append(f"{self.x_svg(longitud_total):.1f},{alto_svg - margen_inf}")

        # Escritura del archivo vectorial SVG
        with open(self.svg_filename, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{ancho_svg}" height="{alto_svg}">\n')

            # Estilos CSS
            f.write('  <style>\n')
            f.write('    .perfil-relleno { fill: #e63e26; }\n')
            f.write('    .perfil-linea { fill: none; stroke: #a52412; stroke-width: 2; }\n')
            f.write('    .eje { stroke: #000000; stroke-width: 2; }\n')
            f.write('    .grid { stroke: #e0e0e0; stroke-dasharray: 4,4; stroke-width: 1; }\n')
            f.write('    .texto-eje { font-family: sans-serif; font-size: 15px; fill: #000; }\n')
            f.write('    .texto-marcador { font-family: sans-serif; font-size: 15px; font-weight: bold; fill: #111; }\n')
            f.write('    .linea-marcador { fill: none; stroke: #333333; stroke-width: 1; }\n')
            f.write('    .texto-icono { font-family: sans-serif; font-size: 15px; font-weight: bold; fill: #000; }\n')
            f.write('    .texto-pie { font-family: sans-serif; font-size: 19px; font-weight: bold; fill: #000; }\n')
            f.write('  </style>\n')

            # Fondo blanco
            f.write(f'  <rect width="{ancho_svg}" height="{alto_svg}" fill="#ffffff" />\n')

            # Grilla horizontal de altitud
            paso = 100 if max_alt <= 1000 else 200
            for alt_grid in range(0, int(max_alt), paso):
                y_grid = self.y_svg(alt_grid)
                f.write(f'  <line x1="{x_eje}" y1="{y_grid:.1f}" x2="{ancho_svg - margen_der}" y2="{y_grid:.1f}" class="grid" />\n')
                f.write(f'  <text x="{x_eje - 8}" y="{y_grid + 4:.1f}" class="texto-eje" text-anchor="end">{alt_grid} m</text>\n')

            # Dibuja el polígono de sombra y la polilínea del perfil altimétrico
            f.write(f'  <polygon points="{" ".join(puntos_poligono)}" class="perfil-relleno" />\n')
            f.write(f'  <polyline points="{" ".join(puntos_linea)}" class="perfil-linea" />\n')

            # Ejes X e Y
            f.write(f'  <line x1="{x_eje}" y1="{alto_svg - margen_inf}" x2="{ancho_svg - margen_der}" y2="{alto_svg - margen_inf}" class="eje" />\n')
            f.write(f'  <line x1="{x_eje}" y1="{margen_sup}" x2="{x_eje}" y2="{alto_svg - margen_inf}" class="eje" />\n')

            # Etiquetas del eje de distancias (X)
            for dist_grid in range(0, int(longitud_total) + 1, 20):
                x_grid = self.x_svg(dist_grid)
                f.write(f'  <line x1="{x_grid:.1f}" y1="{alto_svg - margen_inf}" x2="{x_grid:.1f}" y2="{alto_svg - margen_inf + 5}" class="eje" />\n')
                f.write(f'  <text x="{x_grid:.1f}" y="{alto_svg - margen_inf + 22}" class="texto-eje" text-anchor="middle">{dist_grid}</text>\n')

            f.write(f'  <text x="{ancho_svg - 5}" y="{alto_svg - margen_inf + 22}" class="texto-eje" text-anchor="end">km</text>\n')

            # Rotular los puntos con nombre (salida, hitos, poblaciones y meta) con rotación a -90°
            con_nombre = [p for p in puntos if p['nombre']]
            for i, p in enumerate(con_nombre):
                x = self.x_svg(p['dist'])
                y = self.y_svg(p['alt'])

                # Si el siguiente punto está muy cerca, el texto se desplaza a la izquierda para no pisarlo
                x_texto = x
                if i + 1 < len(con_nombre):
                    x_texto = min(x, self.x_svg(con_nombre[i + 1]['dist']) - 26)

                # Línea vertical desde el eje hasta el rótulo
                f.write(f'  <polyline points="{x:.1f},{alto_svg - margen_inf} {x:.1f},{y - 8:.1f} {x_texto:.1f},{y - 20:.1f}" class="linea-marcador" />\n')

                # Iconos, uno encima de otro
                y_texto = y - 24
                for texto, color in p['iconos']:
                    self.dibujar_icono(f, x_texto, y_texto + 4, texto, color)
                    y_texto -= 32

                # Texto rotado -90 grados para lectura vertical clara (estándar de altimetrías)
                f.write(f'  <text x="{x_texto + 5:.1f}" y="{y_texto:.1f}" class="texto-marcador" transform="rotate(-90 {x_texto + 5:.1f} {y_texto:.1f})">{self.obtener_rotulo(p)}</text>\n')

            # Desnivel positivo al pie del gráfico
            f.write(f'  <text x="{ancho_svg / 2}" y="{alto_svg - 20}" class="texto-pie" text-anchor="middle">Desnivel positivo: {desnivel} m</text>\n')

            f.write('</svg>\n')

        print("Archivo 'altimetria.svg' generado con éxito respetando las especificaciones.")

if __name__ == '__main__':
    generador = SvgGenerator('etapaEsquema.xml', 'altimetria.svg')
    generador.generar_svg()