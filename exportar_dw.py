"""Exporta la bodega (PostgreSQL) a CSV.
  - data/lecturas_dw.csv        -> para el dashboard (mismas columnas de siempre)
  - orange/dataset_orange.csv   -> para Orange (agrega lectura_key, el id del registro original)

Uso con el túnel SSH abierto (ssh -f -N -L 5433:localhost:5432 ... ubuntu@140.84.169.80):
    pip install psycopg2-binary pandas
    python exportar_dw.py
La contraseña se pide al ejecutar; no se guarda en el código.
"""
import os, getpass
from pathlib import Path
import pandas as pd, psycopg2

HOST, PORT = os.getenv("DW_HOST", "localhost"), int(os.getenv("DW_PORT", "5433"))
DB, USER = os.getenv("DW_DB", "cloudsense_dw"), os.getenv("DW_USER", "etl_user")

Q = """SELECT f.lectura_key, f.muestra, f.fecha_hora, f.mq2, f.mq3, f.mq5, f.mq6, f.mq7, f.mq8, f.mq135,
       c.clase, h.turno, m.anio_mes, m.nombre_mes, m.trimestre, s.anio, s.nombre_semestre
FROM fact_lectura_sensor f
JOIN dim_clase_gas c ON c.clase_key = f.clase_key
JOIN dim_hora h ON h.hora_key = f.hora_key
JOIN dim_fecha d ON d.fecha_key = f.fecha_key
JOIN dim_mes m ON m.mes_key = d.mes_key
JOIN dim_semestre s ON s.semestre_key = m.semestre_key
ORDER BY f.lectura_key"""

DASH_COLS = ["fecha_hora", "mq2", "mq3", "mq5", "mq6", "mq7", "mq8", "mq135", "clase", "turno",
             "anio_mes", "nombre_mes", "trimestre", "anio", "nombre_semestre"]

con = psycopg2.connect(host=HOST, port=PORT, dbname=DB, user=USER, password=getpass.getpass(f"Contraseña de {USER}: "))
df = pd.read_sql(Q, con)
con.close()

Path("data").mkdir(exist_ok=True); Path("orange").mkdir(exist_ok=True)
df[DASH_COLS].to_csv("data/lecturas_dw.csv", index=False)
df.to_csv("orange/dataset_orange.csv", index=False)
print(len(df), "filas exportadas ->", "data/lecturas_dw.csv y orange/dataset_orange.csv")
print(df["clase"].value_counts().to_string())
