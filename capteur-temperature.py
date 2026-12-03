import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# Topics MQTT du capteur de température
TOPIC_STATUT = "maison/salon/temperature/statut"
TOPIC_MESURE = "maison/salon/temperature/mesure"

# Créer le client MQTT
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Si le capteur perd la connexion, Mosquitto publie "offline"
client.will_set(TOPIC_STATUT, "offline", retain=True)

# Se connecter au service "broker" de Docker Compose
client.connect("broker", 1883)
client.loop_start()

# Signaler que le capteur est en ligne
client.publish(TOPIC_STATUT, "online", retain=True)

temperature = round(random.uniform(18, 32), 1)

while True:
    # Simuler une température entre 18 et 32 °C, arrondie à une décimale
    temperature = round(min(32, max(18, temperature + random.uniform(-0.3, 0.3))), 1)

    # Associer la valeur à son capteur et à son heure de lecture
    mesure = {
        "id": "temperature_salon",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": temperature,
        "unite": "°C"
    }

    # Convertir la mesure en texte JSON pour l'envoyer à Mosquitto
    message = json.dumps(mesure, ensure_ascii=False)
    client.publish(TOPIC_MESURE, message)
    print("Mesure publiée :", message)

    # Attendre 60 secondes avant la prochaine mesure
    time.sleep(60)