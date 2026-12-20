import xml.etree.ElementTree as ET

class SvgGenerator:
    """Genera el perfil de altimetría de la etapa en formato SVG."""

    def __init__(self, xml_filename, svg_filename):
        self.xml_filename = xml_filename
        self.svg_filename = svg_filename
        self.namespaces = {'ns': 'http://www.uniovi.es'}

    def cargar_xml(self):
        """Carga el documento XML y devuelve el nodo raíz."""
        tree = ET.parse(self.xml_filename)
        return tree.getroot()

    def obtener_datos_punto(self, elem):
        """Devuelve la altitud y la distancia a la salida de un punto."""
        alt_text = elem.find('ns:altitud_geo', self.namespaces).text.strip()
        dist_elem = elem.find('ns:distancia_salida', self.namespaces)
        dist_text = dist_elem.text.strip() if dist_elem is not None else "0.0"
        return float(alt_text), float(dist_text)

    def x_svg(self, dist):
        """Pasa una distancia en km a la coordenada X."""
        return self.margen_izq + (dist / self.longitud_total) * self.ancho_util

    def y_svg(self, alt):
        """Pasa una altitud en metros a la coordenada Y."""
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
        """Devuelve el texto con la población, la altitud y el kilómetro."""
        return f"{punto['nombre']} / {int(punto['alt'])} m (km {punto['dist']:g})"

    def dibujar_icono(self, f, x, y, texto, color):
        """Dibuja un icono con la punta en (x, y)."""
        f.write(f'  <path d="M {x - 14:.1f} {y - 28:.1f} h 28 v 14 a 14 14 0 0 1 -28 0 z" fill="{color}" />\n')
        f.write(f'  <text x="{x:.1f}" y="{y - 11:.1f}" class="texto-icono" text-anchor="middle">{texto}</text>\n')

    def generar_svg(self):
        root = self.cargar_xml()

        longitud_total = float(root.find('ns:longitud', self.namespaces).text.strip())

        desnivel = int(root.find('ns:desnivel', self.namespaces).text.strip())

        # Salida y llegada
        salida = root.find('ns:coordenadas_salida', self.namespaces)
        alt_salida, _ = self.obtener_datos_punto(salida)
        lugar_salida = root.find('ns:lugar_salida', self.namespaces).text.strip()

        llegada = root.find('ns:coordenadas_llegada', self.namespaces)
        alt_llegada, _ = self.obtener_datos_punto(llegada)
        lugar_llegada = root.find('ns:lugar_llegada', self.namespaces).text.strip()

        # Hitos y puntos anónimos
        hitos = root.findall('.//ns:hito', self.namespaces)
        puntos_anonimos = root.findall('.//ns:punto_anonimo', self.namespaces)

        # Puntos del perfil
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

        puntos.sort(key=lambda x: x['dist'])

        # Medidas del gráfico
        ancho_svg = 800
        margen_izq = 90
        x_eje = margen_izq - 22  # separado para no pisar el icono de salida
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

        # Los usan x_svg() e y_svg()
        self.longitud_total = longitud_total
        self.alto_svg = alto_svg
        self.margen_izq = margen_izq
        self.margen_inf = margen_inf
        self.ancho_util = ancho_util
        self.alto_util = alto_util
        self.max_alt = max_alt

        # Puntos de la línea y del relleno
        puntos_linea = []
        puntos_poligono = [f"{self.x_svg(0):.1f},{alto_svg - margen_inf}"]

        for p in puntos:
            x = self.x_svg(p['dist'])
            y = self.y_svg(p['alt'])
            puntos_linea.append(f"{x:.1f},{y:.1f}")
            puntos_poligono.append(f"{x:.1f},{y:.1f}")

        puntos_poligono.append(f"{self.x_svg(longitud_total):.1f},{alto_svg - margen_inf}")

        with open(self.svg_filename, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{ancho_svg}" height="{alto_svg}">\n')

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

            f.write(f'  <rect width="{ancho_svg}" height="{alto_svg}" fill="#ffffff" />\n')

            # Líneas de altitud
            paso = 100 if max_alt <= 1000 else 200
            for alt_grid in range(0, int(max_alt), paso):
                y_grid = self.y_svg(alt_grid)
                f.write(f'  <line x1="{x_eje}" y1="{y_grid:.1f}" x2="{ancho_svg - margen_der}" y2="{y_grid:.1f}" class="grid" />\n')
                f.write(f'  <text x="{x_eje - 8}" y="{y_grid + 4:.1f}" class="texto-eje" text-anchor="end">{alt_grid} m</text>\n')

            # Perfil
            f.write(f'  <polygon points="{" ".join(puntos_poligono)}" class="perfil-relleno" />\n')
            f.write(f'  <polyline points="{" ".join(puntos_linea)}" class="perfil-linea" />\n')

            # Ejes
            f.write(f'  <line x1="{x_eje}" y1="{alto_svg - margen_inf}" x2="{ancho_svg - margen_der}" y2="{alto_svg - margen_inf}" class="eje" />\n')
            f.write(f'  <line x1="{x_eje}" y1="{margen_sup}" x2="{x_eje}" y2="{alto_svg - margen_inf}" class="eje" />\n')

            # Escala de distancias
            for dist_grid in range(0, int(longitud_total) + 1, 20):
                x_grid = self.x_svg(dist_grid)
                f.write(f'  <line x1="{x_grid:.1f}" y1="{alto_svg - margen_inf}" x2="{x_grid:.1f}" y2="{alto_svg - margen_inf + 5}" class="eje" />\n')
                f.write(f'  <text x="{x_grid:.1f}" y="{alto_svg - margen_inf + 22}" class="texto-eje" text-anchor="middle">{dist_grid}</text>\n')

            f.write(f'  <text x="{ancho_svg - 5}" y="{alto_svg - margen_inf + 22}" class="texto-eje" text-anchor="end">km</text>\n')

            # Rótulos de los puntos con nombre
            con_nombre = [p for p in puntos if p['nombre']]
            for i, p in enumerate(con_nombre):
                x = self.x_svg(p['dist'])
                y = self.y_svg(p['alt'])

                # Si el siguiente punto está muy cerca, el texto se mueve a la izquierda
                x_texto = x
                if i + 1 < len(con_nombre):
                    x_texto = min(x, self.x_svg(con_nombre[i + 1]['dist']) - 26)

                f.write(f'  <polyline points="{x:.1f},{alto_svg - margen_inf} {x:.1f},{y - 8:.1f} {x_texto:.1f},{y - 20:.1f}" class="linea-marcador" />\n')

                y_texto = y - 24
                for texto, color in p['iconos']:
                    self.dibujar_icono(f, x_texto, y_texto + 4, texto, color)
                    y_texto -= 32

                f.write(f'  <text x="{x_texto + 5:.1f}" y="{y_texto:.1f}" class="texto-marcador" transform="rotate(-90 {x_texto + 5:.1f} {y_texto:.1f})">{self.obtener_rotulo(p)}</text>\n')

            f.write(f'  <text x="{ancho_svg / 2}" y="{alto_svg - 20}" class="texto-pie" text-anchor="middle">Desnivel positivo: {desnivel} m</text>\n')

            f.write('</svg>\n')

        print("Archivo altimetria.svg generado")

if __name__ == '__main__':
    generador = SvgGenerator('etapaEsquema.xml', 'altimetria.svg')
    generador.generar_svg()