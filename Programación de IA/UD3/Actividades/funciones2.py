# leer archivo
import pandas

def leer_archivo(file):
    archivo = pandas.read_csv(file)
    return archivo


# limpiar datos

def limpiar_datos(datos):
    datos_limpios = datos.dropna().drop_duplicates()
    return datos_limpios