
import random
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

# --------------------------------------------------
# CONFIGURACION GENERAL
# --------------------------------------------------

fake = Faker("es_ES")
Faker.seed(42)
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

NUM_CLIENTES = 2000
NUM_PRODUCTOS = 500
NUM_PEDIDOS = 10000
NUM_RESENAS = 5000

FECHA_INICIO = pd.Timestamp("2025-01-01")
FECHA_FIN = pd.Timestamp("2026-12-01")

JUEGOS = [
    "Pokemon",
    "Magic: The Gathering",
    "Yu-Gi-Oh!",
    "One Piece Card Game",
    "Disney Lorcana",
]

TIPOS_PRODUCTO = [
    "singles",
    "boosters",
    "decks",
    "accessories",
]

ALMACENES = [
    "Madrid",
    "Barcelona",
    "Sevilla",
]

ESTADOS_PEDIDO = [
    "entregado",
    "enviado",
    "procesando",
    "cancelado",
]

# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

def guardar_csv(datos, carpeta, nombre):
    ruta = DATA_DIR / carpeta / nombre
    ruta.parent.mkdir(parents=True, exist_ok=True)

    datos.to_csv(
        ruta,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Generado: {ruta.relative_to(BASE_DIR)} ({len(datos)} registros)")


def generar_fecha_aleatoria(inicio, fin, cantidad):
    diferencia = (fin - inicio).total_seconds()

    segundos = np.random.uniform(
        0,
        diferencia,
        cantidad
    )

    return [
        inicio + pd.Timedelta(seconds=float(s))
        for s in segundos
    ]


# --------------------------------------------------
# 1. CLIENTES
# --------------------------------------------------

def generar_clientes():
    clientes = []

    for i in range(1, NUM_CLIENTES + 1):
        clientes.append({
            "cliente_id": f"CLI{i:05d}",
            "nombre": fake.first_name(),
            "apellidos": fake.last_name(),
            "email": f"cliente{i}@cardvault.es",
            "ciudad": fake.city(),
            "fecha_registro": fake.date_between(
                start_date="-3y",
                end_date="today"
            ).isoformat(),
            "nivel_cliente": random.choice([
                "bronce",
                "plata",
                "oro",
                "platino"
            ]),
        })

    df = pd.DataFrame(clientes)
    guardar_csv(df, "clientes", "clientes.csv")

    return df


# --------------------------------------------------
# 2. PRODUCTOS
# --------------------------------------------------

def generar_productos():
    productos = []

    nombres_cartas = [
        "Dragon",
        "Mago",
        "Caballero",
        "Guerrero",
        "Hechicero",
        "Demonio",
        "Fenix",
        "Guardian",
        "Coloso",
        "Explorador",
        "Rey",
        "Princesa",
        "Bestia",
        "Espadachin",
        "Invocador",
    ]

    rarezas = [
        "comun",
        "poco_comun",
        "rara",
        "ultra_rara",
        "secreta",
    ]

    for i in range(1, NUM_PRODUCTOS + 1):
        juego = random.choice(JUEGOS)
        tipo = random.choice(TIPOS_PRODUCTO)

        if tipo == "singles":
            nombre = (
                f"{random.choice(nombres_cartas)} "
                f"{random.choice(nombres_cartas)} "
                f"{i}"
            )
            precio = round(random.uniform(0.5, 150), 2)
            rareza = random.choice(rarezas)

        elif tipo == "boosters":
            nombre = f"Sobre {juego} {i}"
            precio = round(random.uniform(3, 12), 2)
            rareza = "no_aplica"

        elif tipo == "decks":
            nombre = f"Baraja {juego} {i}"
            precio = round(random.uniform(12, 45), 2)
            rareza = "no_aplica"

        else:
            nombre = f"Accesorio {juego} {i}"
            precio = round(random.uniform(2, 35), 2)
            rareza = "no_aplica"

        productos.append({
            "producto_id": f"PRO{i:05d}",
            "nombre": nombre,
            "juego": juego,
            "tipo": tipo,
            "rareza": rareza,
            "precio": precio,
            "activo": random.choice([True, True, True, False]),
        })

    df = pd.DataFrame(productos)
    guardar_csv(df, "productos", "productos.csv")

    return df


# --------------------------------------------------
# 3. PEDIDOS Y DETALLES
# --------------------------------------------------

def generar_pedidos(clientes, productos):
    pedidos = []
    detalles = []

    ids_clientes = clientes["cliente_id"].tolist()
    productos_por_id = productos.set_index("producto_id")

    fechas = generar_fecha_aleatoria(
        FECHA_INICIO,
        FECHA_FIN,
        NUM_PEDIDOS
    )

    for i in range(1, NUM_PEDIDOS + 1):
        pedido_id = f"PED{i:06d}"
        cliente_id = random.choice(ids_clientes)
        fecha = fechas[i - 1]

        cantidad_lineas = random.randint(1, 4)

        productos_elegidos = productos.sample(
            n=cantidad_lineas,
            replace=False
        )

        total = 0

        for _, producto in productos_elegidos.iterrows():
            cantidad = random.randint(1, 3)
            precio_unitario = float(producto["precio"])
            subtotal = round(cantidad * precio_unitario, 2)

            total += subtotal

            detalles.append({
                "detalle_id": f"DET{len(detalles) + 1:07d}",
                "pedido_id": pedido_id,
                "producto_id": producto["producto_id"],
                "cantidad": cantidad,
                "precio_unitario": precio_unitario,
                "subtotal": subtotal,
            })

        estado = random.choices(
            ESTADOS_PEDIDO,
            weights=[75, 12, 10, 3],
            k=1
        )[0]

        pedidos.append({
            "pedido_id": pedido_id,
            "cliente_id": cliente_id,
            "fecha_pedido": fecha.strftime("%Y-%m-%d %H:%M:%S"),
            "importe_total": round(total, 2),
            "estado": estado,
            "metodo_pago": random.choice([
                "tarjeta",
                "paypal",
                "transferencia",
            ]),
        })

    df_pedidos = pd.DataFrame(pedidos)
    df_detalles = pd.DataFrame(detalles)

    guardar_csv(df_pedidos, "pedidos", "pedidos.csv")
    guardar_csv(df_detalles, "detalles_pedidos", "detalles_pedidos.csv")

    return df_pedidos, df_detalles


# --------------------------------------------------
# 4. INVENTARIO
# --------------------------------------------------

def generar_inventario(productos):
    inventario = []

    for _, producto in productos.iterrows():
        for almacen in ALMACENES:
            inventario.append({
                "producto_id": producto["producto_id"],
                "almacen": almacen,
                "unidades_disponibles": random.randint(0, 250),
                "stock_minimo": random.randint(5, 30),
                "ultima_actualizacion": fake.date_time_between(
                    start_date="-30d",
                    end_date="now"
                ).strftime("%Y-%m-%d %H:%M:%S"),
            })

    df = pd.DataFrame(inventario)
    guardar_csv(df, "inventario", "inventario.csv")

    return df


# --------------------------------------------------
# 5. RESENAS
# --------------------------------------------------

def generar_resenas(clientes, productos):
    resenas = []

    for i in range(1, NUM_RESENAS + 1):
        cliente = clientes.sample(n=1).iloc[0]
        producto = productos.sample(n=1).iloc[0]
        puntuacion = random.randint(1, 5)

        if puntuacion >= 4:
            comentario = random.choice([
                "Excelente producto, muy recomendable.",
                "Muy buena calidad y envio rapido.",
                "Volvere a comprar sin duda.",
                "Producto en perfecto estado.",
            ])
        elif puntuacion == 3:
            comentario = random.choice([
                "Producto correcto, aunque mejorable.",
                "Cumple con lo esperado.",
                "Calidad aceptable.",
            ])
        else:
            comentario = random.choice([
                "No era lo que esperaba.",
                "El producto llego en mal estado.",
                "No estoy satisfecho con la compra.",
            ])

        resenas.append({
            "resena_id": f"RES{i:06d}",
            "cliente_id": cliente["cliente_id"],
            "producto_id": producto["producto_id"],
            "puntuacion": puntuacion,
            "comentario": comentario,
            "fecha_resena": fake.date_between(
                start_date="-2y",
                end_date="today"
            ).isoformat(),
        })

    df = pd.DataFrame(resenas)
    guardar_csv(df, "resenas", "resenas.csv")

    return df


# --------------------------------------------------
# EJECUCION PRINCIPAL
# --------------------------------------------------

def main():
    print("\nGENERANDO DATOS DE CARDVAULT\n")

    clientes = generar_clientes()
    productos = generar_productos()

    pedidos, detalles = generar_pedidos(
        clientes,
        productos
    )

    inventario = generar_inventario(productos)
    resenas = generar_resenas(clientes, productos)

    total_registros = (
        len(clientes)
        + len(productos)
        + len(pedidos)
        + len(detalles)
        + len(inventario)
        + len(resenas)
    )

    print("\nRESUMEN DE GENERACION")
    print("---------------------")
    print(f"Clientes:          {len(clientes)}")
    print(f"Productos:         {len(productos)}")
    print(f"Pedidos:           {len(pedidos)}")
    print(f"Detalles pedidos:  {len(detalles)}")
    print(f"Inventario:        {len(inventario)}")
    print(f"Resenas:           {len(resenas)}")
    print("---------------------")
    print(f"TOTAL:             {total_registros}")
    print("\nGeneracion completada.")


if __name__ == "__main__":
    main()
