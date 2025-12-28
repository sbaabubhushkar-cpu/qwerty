import paho.mqtt.client as mqtt
import mysql.connector
import json
from datetime import datetime

# ---------- MYSQL CONFIG ----------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=""
)

cursor = db.cursor()

# ---------- CREATE DATABASE ----------
cursor.execute("CREATE DATABASE IF NOT EXISTS mq2_db")
cursor.execute("USE mq2_db")

# ---------- CREATE TABLE ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS gas_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gas_value INT,
    timestamp DATETIME
)
""")

print("Database and table ready")

# ---------- MQTT CONFIG ----------
BROKER = "broker.emqx.io"
PORT = 1883
TOPIC = "esp32/mq2/data"

# ---------- CALLBACK WHEN CONNECT ----------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker")
        client.subscribe(TOPIC)
    else:
        print("Failed to connect, rc=", rc)

# ---------- CALLBACK WHEN MESSAGE RECEIVED ----------
def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print("Received:", payload)

        data = json.loads(payload)
        gas_value = data["gas_value"]

        sql = "INSERT INTO gas_data (gas_value, timestamp) VALUES (%s, %s)"
        values = (gas_value, datetime.now())

        cursor.execute(sql, values)
        db.commit()

        print("Data inserted into database")

    except Exception as e:
        print("Error:", e)

# ---------- MQTT CLIENT ----------
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_forever()
