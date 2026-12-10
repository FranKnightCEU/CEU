import csv
from pathlib import Path
from datetime import datetime, timezone

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BASE_DIR / "docker" / "influxdb" / "influxdb.env"
CSV_FILE = BASE_DIR / "data" / "pedidos" / "pedidos.csv"

# Leer la configuración de InfluxDB
config = {}

with open(ENV_FILE, "r", encoding="utf-8-sig") as file:
    for line in file:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            config[key] = value

token = config["DOCKER_INFLUXDB_INIT_ADMIN_TOKEN"]
org = config["DOCKER_INFLUXDB_INIT_ORG"]
bucket = config["DOCKER_INFLUXDB_INIT_BUCKET"]

url = "http://localhost:8086"

client = InfluxDBClient(
    url=url,
    token=token,
    org=org
)

write_api = client.write_api(write_options=SYNCHRONOUS)

procesados = 0

try:
    with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            fecha = datetime.strptime(
                row["fecha_pedido"],
                "%Y-%m-%d %H:%M:%S"
            ).replace(tzinfo=timezone.utc)

            point = (
                Point("pedidos")
                .tag("estado", row["estado"])
                .tag("metodo_pago", row["metodo_pago"])
                .field("pedido_id", row["pedido_id"])
                .field("cliente_id", row["cliente_id"])
                .field("importe_total", float(row["importe_total"]))
                .time(fecha, WritePrecision.S)
            )

            write_api.write(
                bucket=bucket,
                org=org,
                record=point
            )

            procesados += 1

    print(f"Importación finalizada: {procesados} pedidos.")
    print(f"Organización: {org}")
    print(f"Bucket: {bucket}")

finally:
    write_api.close()
    client.close()
