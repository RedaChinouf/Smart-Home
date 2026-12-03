import json
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# Préfixe commun aux topics MQTT de la lampe.
BASE = "maison/salon/eclairage"

# La lampe simulée démarre éteinte.
lampe = {"etat": "OFF"}


def publier_etat(client):
    # Confirme en JSON l'état réellement appliqué par la lampe simulée.
    message = {
        "id": "lampe_salon",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": lampe["etat"],
    }
    client.publish(f"{BASE}/etat", json.dumps(message), qos=1, retain=True)


def on_connect(client, userdata, flags, reason_code, properties):
    # Paho appelle cette fonction quand Mosquitto répond à la connexion.
    # Le code 0 indique que la connexion a réussi.
    if reason_code == 0:
        # La lampe s'abonne au topic sur lequel Node-RED envoie ses commandes.
        client.subscribe(f"{BASE}/commande", qos=1)

        # Mosquitto conserve le dernier statut pour les futurs abonnés.
        client.publish(f"{BASE}/statut", "online", retain=True)
        publier_etat(client)


def on_message(client, userdata, message):
    # Node-RED envoie un objet JSON, pas le texte brut ON/OFF.
    try:
        commande = json.loads(message.payload)
    except (ValueError, UnicodeDecodeError):
        print("Commande ignorée : JSON invalide")
        return

    if (
        not isinstance(commande, dict)
        or commande.get("id") != "lampe_salon"
        or not isinstance(commande.get("horodatage"), str)
        or not commande["horodatage"].strip()
        or commande.get("valeur") not in ("ON", "OFF")
    ):
        print("Commande ignorée : id, horodatage et valeur ON/OFF attendus")
        return

    # La décision et le filtrage restent dans Node-RED.
    lampe["etat"] = commande["valeur"]
    publier_etat(client)
    print(f"Commande JSON reçue : {json.dumps(commande)}. Lampe : {lampe['etat']}")


# Crée le client MQTT et enregistre les fonctions à appeler.
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

# Si la lampe perd sa connexion de façon inattendue,
# Mosquitto publie « offline » à sa place.
client.will_set(f"{BASE}/statut", "offline", retain=True)

# « broker » est le nom du service Mosquitto dans Docker Compose.
client.connect("broker", 1883)

# Garde le programme actif pour recevoir les commandes en continu.
client.loop_forever()
