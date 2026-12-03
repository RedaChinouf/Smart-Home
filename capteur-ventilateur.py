import json
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

TOPIC_COMMANDE = "maison/salon/ventilateur/commande"
TOPIC_ETAT = "maison/salon/ventilateur/etat"

# Le ventilateur simulé démarre éteint.
ventilateur = {"etat": "OFF"}


def publier_etat(client):
    # Confirmer l'état actuel du ventilateur au format JSON.
    message = {
        "id": "ventilateur_salon",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": ventilateur["etat"]
    }
    client.publish(TOPIC_ETAT, json.dumps(message), qos=1, retain=True)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        # S'abonner aux commandes à chaque connexion au broker.
        client.subscribe(TOPIC_COMMANDE, qos=1)
        publier_etat(client)
        print("Ventilateur connecté. État actuel :", ventilateur["etat"])


def on_message(client, userdata, message):
    # Lire la commande JSON envoyée par Node-RED.
    try:
        commande = json.loads(message.payload)
    except (ValueError, UnicodeDecodeError):
        print("Commande ignorée : JSON invalide")
        return

    if (
        not isinstance(commande, dict)
        or commande.get("id") != "ventilateur_salon"
        or not isinstance(commande.get("horodatage"), str)
        or not commande["horodatage"].strip()
        or commande.get("valeur") not in ("ON", "OFF")
    ):
        print("Commande ignorée : id, horodatage et valeur ON/OFF attendus")
        return

    # Appliquer la commande puis confirmer le nouvel état.
    ventilateur["etat"] = commande["valeur"]
    publier_etat(client)
    print(f"Commande JSON reçue : {json.dumps(commande)}. Ventilateur : {ventilateur['etat']}")


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker", 1883)
client.loop_forever()
