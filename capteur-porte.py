import json
import os
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.will_set("maison/salon/porte/statut", "offline", retain=True)
client.username_pw_set(os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD"))
client.connect("broker", 1883)
client.loop_start()

# Signale que le capteur est en ligne.
client.publish("maison/salon/porte/statut", "online", retain=True)

while True:
    # Simule l'état de la porte.
    etatPort = random.choice(["ON", "OFF"])

    # Construit le message avec l'heure de cette mesure.
    message = {
        "id": "porte_salon",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": etatPort,
    }

    # Convertit le dictionnaire en JSON et l'envoie à Mosquitto.
    client.publish("maison/salon/porte/etat", json.dumps(message))
    time.sleep(5)   