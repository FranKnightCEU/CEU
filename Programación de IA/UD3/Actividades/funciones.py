# Extraer csv
import pandas

def extraer_csv(file):
    archivo = pandas.read_csv(file)
    return archivo


# Preparacion de los datos

def filtro_datos(datos):
    datos_filtrados = datos.dropna().drop_duplicates()
    return datos_filtrados


