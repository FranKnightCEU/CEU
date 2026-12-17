# Actividad 6

## Contexto del problema

Una empresa industrial dispone de sensores que registran la temperatura y la vibración de sus máquinas durante distintos momentos de funcionamiento. El departamento de mantenimiento quiere identificar perfiles habituales de funcionamiento y detectar lecturas poco frecuentes que merezcan una revisión.

El departamento no conoce de antemano el número de perfiles existentes. Además, quiere evitar tanto la generación de demasiados avisos como la agrupación de perfiles claramente diferentes.

## Datos disponibles

Un fichero "lecturas_maquinaria.csv" con datos sobre las máquinas.

## Qué se pide

Realiza una estimación inicial del número de grupos y de datos aislados que podamos interpretar como ruido.

Emplea el modelo DBSCAN con los parámetros eps igual a 0.5 y min_sample igual a 5. Recuerda haber escalado antes tus datos. Proporciona datos de la información suministrada y posibles agrupamientos, ruidos, etc.

Comprueba qué sucede si hacemos una revisión de casos para eps entre 0.2 y 0.8.

Explica tu estimación inicial, los datos obtenidos después y qué puedes decir/explicarles al equipo de mantenimiento.