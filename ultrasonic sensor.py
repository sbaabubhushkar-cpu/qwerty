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
cursor.execute("CREATE DATABASE IF NOT EXISTS ultrasonic_db")
cursor.execute("USE ultrasonic_db")

# ---------- CREATE TABLE ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS distance_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    distance_cm float,
    timestamp DATETIME
)
""")

print("Database and table ready")

# ---------- MQTT CONFIG ----------
BROKER = "broker.emqx.io"
PORT = 1883
TOPIC = "esp32/ultrasonic/distance"

# ---------- CALLBACK WHEN CONNECT ----------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker")
        client.subscribe(TOPIC)
    else:
        print("Failed to connect, rc =", rc)

# ---------- CALLBACK WHEN MESSAGE RECEIVED ----------
def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print("Received:", payload)



        sql = """
        INSERT INTO distance_data (distance_cm, timestamp)
        VALUES (%s, %s)
        """
        values = (payload, datetime.now())

        cursor.execute(sql, values)
        db.commit()

        print("Distance data inserted into database")

    except Exception as e:
        print("Error:", e)

# ---------- MQTT CLIENT ----------
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_forever()
