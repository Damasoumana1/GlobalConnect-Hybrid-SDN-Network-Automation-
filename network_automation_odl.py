import requests
import json
from requests.auth import HTTPBasicAuth

# --- Configuration du Contrôleur OpenDaylight ---
ODL_IP = "10.10.10.1" # IP du contrôleur SDN d'après le tableau d'adressage
ODL_PORT = "8181"
ODL_USER = "admin"
ODL_PASS = "admin"

# URLs de l'API RESTCONF
BASE_URL = f"http://{ODL_IP}:{ODL_PORT}/restconf/operational"
TOPOLOGY_URL = f"{BASE_URL}/network-topology:network-topology"

HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

def get_topology():
    """
    Récupère la topologie complète du réseau via le contrôleur ODL.
    Utile pour visualiser les liens entre les switchs OVS.
    """
    print(f"[*] Récupération de la topologie réseau depuis {ODL_IP}...")
    try:
        response = requests.get(
            TOPOLOGY_URL,
            auth=HTTPBasicAuth(ODL_USER, ODL_PASS),
            headers=HEADERS,
            verify=False,
            timeout=10
        )
        if response.status_code == 200:
            print("[+] Topologie récupérée avec succès.")
            topology_data = response.json()
            # Afficher un résumé de la topologie
            if 'network-topology' in topology_data and 'topology' in topology_data['network-topology']:
                for topo in topology_data['network-topology']['topology']:
                    topo_id = topo.get('topology-id', 'Unknown')
                    nodes_count = len(topo.get('node', []))
                    links_count = len(topo.get('link', []))
                    print(f"    -> Topologie: {topo_id}")
                    print(f"    -> Nombre de switchs/nœuds: {nodes_count}")
                    print(f"    -> Nombre de liens: {links_count}")
            return topology_data
        else:
            print(f"[-] Erreur {response.status_code} lors de la récupération de la topologie.")
            return None
    except Exception as e:
        print(f"[-] Erreur de connexion: {e}")
        return None

if __name__ == "__main__":
    print("=== Network Automation ODL ===")
    get_topology()
    print("=== Fin de l'exécution ===")
