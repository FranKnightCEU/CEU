# Actividad 5

## Contexto del problema

Una empresa comercializadora de electricidad dispone de información sobre el consumo de diferentes viviendas. El departamento de análisis quiere desarrollar una aplicación que permita identificar perfiles de consumo similares para ofrecer recomendaciones de ahorro adaptadas a cada tipo de vivienda.

## Datos disponibles

Se dispone del fichero consumo_viviendas.csv, que contiene datos simulados de 160 viviendas. Cada registro representa el consumo medio diario de una vivienda durante un mismo periodo de observación.

Por ampliar los datos de algunas columnas, el "consumo_nocturno_pct" es el porcentaje del consumo diario realizado entre las 22h y las 6h

## Qué se pide

El objetivo es agrupar las viviendas según sus hábitos de consumo y determinar qué número de grupos resulta más adecuado utilizando K-Means.

Una vez determinado el número de grupos/perfiles, ¿qué recomendaciones podría ofrecer la empresa a cada grupo? ¿Podemos afirmar que una vivienda consume de forma ineficiente únicamente por pertenecer a un grupo de consumo elevado?