# Actividad 1 | 3.2 Regresión

Una empresa tecnológica dispone de varios servidores que alojan Aplicaciones Web. Con el objetivo de anticiparse a posibles problemas de rendimiento, el departamento de sistemas quiere desarrollar una aplicación que permita estimar el tiempo de respuesta de un servidor a partir de sus condiciones de funcionamiento.

Se dispone de un fichero denominado lecturas_servidores.csv con los registros históricos del funcionamiento de los servidores.

El objetivo es desarrollar un modelo de regresión que permita predecir el tiempo de respuesta de un servidor a partir de sus condiciones de funcionamiento.

**Preparación de los datos**
Carga los datos del fichero CSV y realiza las siguientes acciones:
- Elimina los registros duplicados y los registros incompletos.
- Muestra los primeros registros y la información del DataFrame.
- Selecciona las variables de entrada y la variable de salida del modelo.

Prepara y entrena un modelo de regresión que permita estimar el tiempo de respuesta de los servidores:
- Utiliza el 75% de los registros para entrenamiento y el 25% para pruebas.
- Utiliza un modelo de regresión lineal (por ejemplo el visto en teoría LinearRegression).
- Entrena el modelo.
- Obtén las predicciones correspondientes a los registros de prueba.

Crea un DataFrame denominado resultados que contenga las siguientes columnas:
- real              Tiempo de respuesta real
- estimado          Tiempo de respuesta estimado
- error             Diferencia entre el tiempo real y el estimado
- error_absoluto    Valor absoluto del error

Calcula:
- El error absoluto medio (MAE)
- La raíz del error cuadrático medio (RMSE)
- El coeficiente de determinación (R²)
- ¿El modelo proporciona buenas predicciones?

Genera las siguientes gráficas:
- Tiempo de respuesta real frente al estimado 
- Histograma de 10 intervalos la distribución de los errores de predicción
- Representa mediante una gráfica de líneas los valores reales y estimados de los primeros diez registros de prueba
- Guarda todas las gráficas en ficheros jpg
- ¿Existen grandes desviaciones? ¿El modelo tiende a sobreestimar o subestimar los tiempos de respuesta?
