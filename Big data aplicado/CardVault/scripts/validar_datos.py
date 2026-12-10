
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def cargar(carpeta, archivo):
    return pd.read_csv(DATA_DIR / carpeta / archivo)

def comprobar(condicion, mensaje):
    estado = "CORRECTO" if condicion else "ERROR"
    print(f"[{estado}] {mensaje}")
    return condicion

def main():
    print("\nVALIDACION DE DATOS DE CARDVAULT\n")

    clientes = cargar("clientes", "clientes.csv")
    productos = cargar("productos", "productos.csv")
    pedidos = cargar("pedidos", "pedidos.csv")
    detalles = cargar("detalles_pedidos", "detalles_pedidos.csv")
    inventario = cargar("inventario", "inventario.csv")
    resenas = cargar("resenas", "resenas.csv")

    resultados = []

    # Identificadores unicos
    resultados.append(comprobar(
        clientes["cliente_id"].is_unique,
        "Identificadores de clientes unicos"
    ))

    resultados.append(comprobar(
        productos["producto_id"].is_unique,
        "Identificadores de productos unicos"
    ))

    resultados.append(comprobar(
        pedidos["pedido_id"].is_unique,
        "Identificadores de pedidos unicos"
    ))

    resultados.append(comprobar(
        detalles["detalle_id"].is_unique,
        "Identificadores de detalles unicos"
    ))

    resultados.append(comprobar(
        resenas["resena_id"].is_unique,
        "Identificadores de resenas unicos"
    ))

    # Relaciones entre tablas
    resultados.append(comprobar(
        pedidos["cliente_id"].isin(clientes["cliente_id"]).all(),
        "Todos los pedidos pertenecen a clientes existentes"
    ))

    resultados.append(comprobar(
        detalles["pedido_id"].isin(pedidos["pedido_id"]).all(),
        "Todos los detalles pertenecen a pedidos existentes"
    ))

    resultados.append(comprobar(
        detalles["producto_id"].isin(productos["producto_id"]).all(),
        "Todos los detalles hacen referencia a productos existentes"
    ))

    resultados.append(comprobar(
        inventario["producto_id"].isin(productos["producto_id"]).all(),
        "Todo el inventario corresponde a productos existentes"
    ))

    resultados.append(comprobar(
        resenas["cliente_id"].isin(clientes["cliente_id"]).all()
        and resenas["producto_id"].isin(productos["producto_id"]).all(),
        "Todas las resenas tienen clientes y productos validos"
    ))

    # Coherencia economica
    totales = detalles.groupby("pedido_id")["subtotal"].sum()

    pedidos_con_detalles = pedidos[
        pedidos["pedido_id"].isin(totales.index)
    ].copy()

    importes_calculados = pedidos_con_detalles["pedido_id"].map(totales)

    diferencia = (
        pedidos_con_detalles["importe_total"] - importes_calculados
    ).abs()

    resultados.append(comprobar(
        (diferencia < 0.011).all(),
        "Los importes de los pedidos coinciden con sus detalles"
    ))

    resultados.append(comprobar(
        (detalles["subtotal"] == (
            detalles["cantidad"] * detalles["precio_unitario"]
        ).round(2)).all(),
        "Los subtotales estan correctamente calculados"
    ))

    # Valores validos
    resultados.append(comprobar(
        productos["precio"].gt(0).all(),
        "Todos los productos tienen precios positivos"
    ))

    resultados.append(comprobar(
        resenas["puntuacion"].between(1, 5).all(),
        "Las puntuaciones de las resenas estan entre 1 y 5"
    ))

    resultados.append(comprobar(
        inventario["unidades_disponibles"].ge(0).all(),
        "No existen unidades de inventario negativas"
    ))

    # Resumen de ventas
    pedidos_cancelados = pedidos[
        pedidos["estado"] == "cancelado"
    ]

    pedidos_validos = pedidos[
        pedidos["estado"] != "cancelado"
    ]

    print("\nRESUMEN DE VENTAS")
    print("-------------------------")
    print(f"Pedidos totales: {len(pedidos)}")
    print(f"Pedidos cancelados: {len(pedidos_cancelados)}")
    print(f"Pedidos no cancelados: {len(pedidos_validos)}")
    print(
        "Importe de pedidos no cancelados: "
        f"{pedidos_validos['importe_total'].sum():.2f} EUR"
    )
    print(
        "Importe de pedidos cancelados: "
        f"{pedidos_cancelados['importe_total'].sum():.2f} EUR"
    )

    print("\nRESULTADO FINAL")
    print("-------------------------")
    print(f"Comprobaciones superadas: {sum(resultados)}/{len(resultados)}")

    if all(resultados):
        print("TODAS LAS VALIDACIONES HAN SIDO SUPERADAS.")
    else:
        print("SE HAN DETECTADO ERRORES. Revisar los datos.")

if __name__ == "__main__":
    main()
