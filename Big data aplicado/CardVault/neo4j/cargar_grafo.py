import csv
from pathlib import Path
from neo4j import GraphDatabase

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
ENV_FILE = BASE_DIR / "docker" / "neo4j" / "neo4j.env"

# Leer configuración
config = {}
with open(ENV_FILE, encoding="utf-8-sig") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            config[key] = value

auth = config["NEO4J_AUTH"].split("/", 1)
usuario, password = auth

driver = GraphDatabase.driver(
    "bolt://localhost:7687",
    auth=(usuario, password)
)

def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def lotes(datos, tamano=1000):
    for i in range(0, len(datos), tamano):
        yield datos[i:i + tamano]

try:
    driver.verify_connectivity()
    print("Conexión con Neo4j correcta.")

    clientes = leer_csv(DATA_DIR / "clientes" / "clientes.csv")
    productos = leer_csv(DATA_DIR / "productos" / "productos.csv")
    pedidos = leer_csv(DATA_DIR / "pedidos" / "pedidos.csv")
    detalles = leer_csv(DATA_DIR / "detalles_pedidos" / "detalles_pedidos.csv")

    # Solo consideramos compras entregadas
    pedidos_entregados = [
        p for p in pedidos if p["estado"] == "entregado"
    ]
    ids_entregados = {p["pedido_id"] for p in pedidos_entregados}

    with driver.session() as session:

        # Restricciones de unicidad
        session.run("""
            CREATE CONSTRAINT cliente_id_unique IF NOT EXISTS
            FOR (c:Cliente) REQUIRE c.cliente_id IS UNIQUE
        """).consume()

        session.run("""
            CREATE CONSTRAINT producto_id_unique IF NOT EXISTS
            FOR (p:Producto) REQUIRE p.producto_id IS UNIQUE
        """).consume()

        session.run("""
            CREATE CONSTRAINT pedido_id_unique IF NOT EXISTS
            FOR (p:Pedido) REQUIRE p.pedido_id IS UNIQUE
        """).consume()

        # Crear clientes
        for lote in lotes(clientes):
            session.run("""
                UNWIND $filas AS row
                MERGE (c:Cliente {cliente_id: row.cliente_id})
                SET c.nombre = row.nombre,
                    c.apellidos = row.apellidos,
                    c.ciudad = row.ciudad,
                    c.nivel_cliente = row.nivel_cliente,
                    c.email = row.email
            """, filas=lote).consume()

        print(f"Clientes cargados: {len(clientes)}")

        # Crear productos
        filas_productos = [
            {
                **p,
                "precio": float(p["precio"]),
                "activo": p["activo"].lower() == "true"
            }
            for p in productos
        ]

        for lote in lotes(filas_productos):
            session.run("""
                UNWIND $filas AS row
                MERGE (p:Producto {producto_id: row.producto_id})
                SET p.nombre = row.nombre,
                    p.juego = row.juego,
                    p.tipo = row.tipo,
                    p.rareza = row.rareza,
                    p.precio = row.precio,
                    p.activo = row.activo
            """, filas=lote).consume()

        print(f"Productos cargados: {len(productos)}")

        # Crear pedidos y relación con clientes
        for lote in lotes(pedidos_entregados):
            filas = [
                {
                    **p,
                    "importe_total": float(p["importe_total"])
                }
                for p in lote
            ]

            session.run("""
                UNWIND $filas AS row
                MATCH (c:Cliente {cliente_id: row.cliente_id})
                MERGE (p:Pedido {pedido_id: row.pedido_id})
                SET p.fecha_pedido = row.fecha_pedido,
                    p.importe_total = row.importe_total,
                    p.estado = row.estado,
                    p.metodo_pago = row.metodo_pago
                MERGE (c)-[:REALIZO]->(p)
            """, filas=filas).consume()

        print(f"Pedidos entregados cargados: {len(pedidos_entregados)}")

        # Crear relaciones entre pedidos y productos
        detalles_validos = [
            {
                **d,
                "cantidad": int(d["cantidad"]),
                "precio_unitario": float(d["precio_unitario"]),
                "subtotal": float(d["subtotal"])
            }
            for d in detalles
            if d["pedido_id"] in ids_entregados
        ]

        for lote in lotes(detalles_validos):
            session.run("""
                UNWIND $filas AS row
                MATCH (p:Pedido {pedido_id: row.pedido_id})
                MATCH (pr:Producto {producto_id: row.producto_id})
                MERGE (p)-[r:INCLUYE {detalle_id: row.detalle_id}]->(pr)
                SET r.cantidad = row.cantidad,
                    r.precio_unitario = row.precio_unitario,
                    r.subtotal = row.subtotal
            """, filas=lote).consume()

        print(f"Relaciones de productos cargadas: {len(detalles_validos)}")

        # Resumen del grafo
        resultado = session.run("""
            MATCH (n)
            RETURN labels(n)[0] AS tipo, count(n) AS total
            ORDER BY tipo
        """)
        print("\nRESUMEN DE NODOS")
        for registro in resultado:
            print(f"{registro['tipo']}: {registro['total']}")

        resultado = session.run("""
            MATCH ()-[r]->()
            RETURN type(r) AS relacion, count(r) AS total
            ORDER BY relacion
        """)
        print("\nRESUMEN DE RELACIONES")
        for registro in resultado:
            print(f"{registro['relacion']}: {registro['total']}")

    print("\nIMPORTACIÓN DEL GRAFO FINALIZADA.")

finally:
    driver.close()
