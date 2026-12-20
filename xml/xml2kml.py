import xml.etree.ElementTree as ET

class KmlGenerator:
    """Genera la planimetría de la etapa en formato KML."""

    def __init__(self, xml_filename, kml_filename):
        self.xml_filename = xml_filename
        self.kml_filename = kml_filename
        self.namespaces = {'ns': 'http://www.uniovi.es'}

    def cargar_xml(self):
        tree = ET.parse(self.xml_filename)
        return tree.getroot()

    def obtener_estilos_kml(self):
        return """
    <Style id="estiloRojo">
      <IconStyle>
        <color>ff0000ff</color>
        <scale>1.2</scale>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/pushpin/red-pushpin.png</href>
        </Icon>
      </IconStyle>
    </Style>
    <Style id="estiloVerde">
      <IconStyle>
        <color>ff00ff00</color>
        <scale>1.1</scale>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/pushpin/grn-pushpin.png</href>
        </Icon>
      </IconStyle>
    </Style>
    <Style id="estiloAzul">
      <IconStyle>
        <color>ffff0000</color>
        <scale>1.1</scale>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/pushpin/blue-pushpin.png</href>
        </Icon>
      </IconStyle>
    </Style>
    <Style id="estiloAmarillo">
      <IconStyle>
        <color>ff00ffff</color>
        <scale>0.8</scale>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/pushpin/ylw-pushpin.png</href>
        </Icon>
      </IconStyle>
    </Style>
    <Style id="estiloLinea">
      <LineStyle>
        <color>ff0000ff</color>
        <width>4</width>
      </LineStyle>
    </Style>
"""

    def obtener_coordenadas_elemento(self, elem):
        """Devuelve la longitud, la latitud, la altitud y la distancia a la salida de un punto."""
        lon = elem.find('ns:longitud_geo', self.namespaces).text.strip()
        lat = elem.find('ns:latitud_geo', self.namespaces).text.strip()
        alt = elem.find('ns:altitud_geo', self.namespaces).text.strip()
        
        dist_elem = elem.find('ns:distancia_salida', self.namespaces)
        dist = float(dist_elem.text.strip()) if dist_elem is not None else 0.0
        
        return lon, lat, alt, dist

    def generar_kml(self):
        root = self.cargar_xml()

        # Salida
        salida = root.find('ns:coordenadas_salida', self.namespaces)
        l_salida, lat_salida, alt_salida, _ = self.obtener_coordenadas_elemento(salida)
        lugar_salida = root.find('ns:lugar_salida', self.namespaces).text.strip()

        # Llegada
        llegada = root.find('ns:coordenadas_llegada', self.namespaces)
        l_llegada, lat_llegada, alt_llegada, _ = self.obtener_coordenadas_elemento(llegada)
        lugar_llegada = root.find('ns:lugar_llegada', self.namespaces).text.strip()

        # Hitos y puntos anónimos
        hitos = root.findall('.//ns:hito', self.namespaces)
        puntos_anonimos = root.findall('.//ns:punto_anonimo', self.namespaces)

        lista_puntos = []

        for h in hitos:
            lon, lat, alt, dist = self.obtener_coordenadas_elemento(h)
            nombre = h.find('ns:nombre_hito', self.namespaces).text.strip()
            tipo = h.find('ns:tipo_hito', self.namespaces).text.strip()
            lista_puntos.append({
                'tipo_nodo': 'hito',
                'nombre': f"{nombre} ({tipo})",
                'tipo': tipo,
                'lon': lon, 'lat': lat, 'alt': alt, 'dist': dist
            })

        for i, p in enumerate(puntos_anonimos, 1):
            lon, lat, alt, dist = self.obtener_coordenadas_elemento(p)
            lista_puntos.append({
                'tipo_nodo': 'anonimo',
                'nombre': f"Punto intermedio {i}",
                'lon': lon, 'lat': lat, 'alt': alt, 'dist': dist
            })

        # Ordenar los puntos por distancia a la salida
        lista_puntos.sort(key=lambda x: x['dist'])

        with open(self.kml_filename, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<kml xmlns="http://www.opengis.net/kml/2.2">\n')
            f.write('  <Document>\n')
            f.write('    <name>Planimetría Etapa 16</name>\n')
            f.write(self.obtener_estilos_kml())

            # Salida en rojo
            f.write('    <Placemark>\n')
            f.write(f'      <name>Salida: {lugar_salida}</name>\n')
            f.write('      <styleUrl>#estiloRojo</styleUrl>\n')
            f.write('      <Point>\n')
            f.write(f'        <coordinates>{l_salida},{lat_salida},{alt_salida}</coordinates>\n')
            f.write('      </Point>\n')
            f.write('    </Placemark>\n')

            coordenadas_linea = [f"{l_salida},{lat_salida},{alt_salida}"]

            # Puertos en verde, sprints en azul y puntos anónimos en amarillo
            for punto in lista_puntos:
                if punto['tipo_nodo'] == 'hito':
                    estilo = "#estiloVerde" if "Puerto" in punto['tipo'] else "#estiloAzul"
                else:
                    estilo = "#estiloAmarillo"

                f.write('    <Placemark>\n')
                f.write(f'      <name>{punto["nombre"]}</name>\n')
                f.write(f'      <styleUrl>{estilo}</styleUrl>\n')
                f.write('      <Point>\n')
                f.write(f'        <coordinates>{punto["lon"]},{punto["lat"]},{punto["alt"]}</coordinates>\n')
                f.write('      </Point>\n')
                f.write('    </Placemark>\n')

                coordenadas_linea.append(f"{punto['lon']},{punto['lat']},{punto['alt']}")

            # Llegada en rojo
            f.write('    <Placemark>\n')
            f.write(f'      <name>Llegada: {lugar_llegada}</name>\n')
            f.write('      <styleUrl>#estiloRojo</styleUrl>\n')
            f.write('      <Point>\n')
            f.write(f'        <coordinates>{l_llegada},{lat_llegada},{alt_llegada}</coordinates>\n')
            f.write('      </Point>\n')
            f.write('    </Placemark>\n')

            coordenadas_linea.append(f"{l_llegada},{lat_llegada},{alt_llegada}")

            # Línea del recorrido
            f.write('    <Placemark>\n')
            f.write('      <name>Recorrido Etapa 16</name>\n')
            f.write('      <styleUrl>#estiloLinea</styleUrl>\n')
            f.write('      <LineString>\n')
            f.write('        <extrude>1</extrude>\n')
            f.write('        <tessellate>1</tessellate>\n')
            f.write('        <coordinates>\n')
            for coord in coordenadas_linea:
                f.write(f'          {coord}\n')
            f.write('        </coordinates>\n')
            f.write('      </LineString>\n')
            f.write('    </Placemark>\n')

            f.write('  </Document>\n')
            f.write('</kml>\n')

        print("Archivo etapa.kml generado")

if __name__ == '__main__':
    generador = KmlGenerator('etapaEsquema.xml', 'etapa.kml')
    generador.generar_kml()