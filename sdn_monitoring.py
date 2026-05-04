import requests
import json
import csv
from datetime import datetime
import urllib3
from requests.auth import HTTPBasicAuth

# Désactiver les avertissements liés à la vérification SSL si on n'utilise pas de certificat
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Configuration du Contrôleur OpenDaylight ---
ODL_IP = "10.10.10.1" # IP du contrôleur SDN d'après le tableau d'adressage
ODL_PORT = "8181"
ODL_USER = "admin"
ODL_PASS = "admin"

# URLs de l'API RESTCONF
BASE_URL = f"http://{ODL_IP}:{ODL_PORT}/restconf/operational"
NODES_URL = f"{BASE_URL}/opendaylight-inventory:nodes"
TOPOLOGY_URL = f"{BASE_URL}/network-topology:network-topology"

# Headers pour les requête
HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

def get_auth_token():
    """
    [BONNE PRATIQUE - SÉCURISATION API]
    Fonction pour récupérer un token d'authentification (ex: OpenDaylight AAA).
    Au lieu d'envoyer les identifiants en clair à chaque requête, on utilise un token.
    (Commenté pour le lab, mais c'est la réponse à la problématique de sécurisation).
    """
    token_url = f"http://{ODL_IP}:{ODL_PORT}/oauth2/token"
    # response = requests.post(token_url, data={"grant_type": "password", "username": ODL_USER, "password": ODL_PASS})
    # return response.json().get("access_token")
    return "example_token_12345"

def get_network_nodes():
    """
    Récupère l'état de santé de tous les équipements (nœuds) du réseau depuis le contrôleur ODL.
    """
    try:
        print(f"[*] Connexion au contrôleur OpenDaylight ({ODL_IP})...")
        response = requests.get(
            NODES_URL, 
            auth=HTTPBasicAuth(ODL_USER, ODL_PASS), 
            headers=HEADERS, 
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            print("[+] Données des nœuds récupérées avec succès.")
            return response.json()
        else:
            print(f"[-] Erreur {response.status_code}: Impossible de récupérer les nœuds.")
            return None
    except Exception as e:
        print(f"[-] Erreur de connexion au contrôleur: {e}")
        return None

def analyze_interfaces(nodes_data):
    """
    Analyse les interfaces des équipements pour détecter celles qui sont DOWN,
    en particulier les interfaces considérées comme des Trunks.
    """
    report_data = []
    
    if not nodes_data or 'nodes' not in nodes_data or 'node' not in nodes_data['nodes']:
        print("[-] Aucune donnée de nœud à analyser.")
        return report_data

    for node in nodes_data['nodes']['node']:
        node_id = node.get('id', 'Unknown')
        
        # Ignorer le contrôleur lui-même s'il apparaît dans les nœuds
        if 'controller' in node_id.lower():
            continue
            
        print(f"[*] Analyse du nœud: {node_id}")
        
        # Parcourir les connecteurs (interfaces) du nœud
        for interface in node.get('node-connector', []):
            interface_id = interface.get('id', 'Unknown')
            
            # Dans ODL, l'état du lien est souvent stocké ici
            # Les clés peuvent varier selon la version d'ODL, ceci est une structure classique
            port_name = interface.get('flow-node-inventory:name', interface_id)
            state = interface.get('flow-node-inventory:state', {})
            link_down = state.get('link-down', False)
            
            status = "DOWN" if link_down else "UP"
            
            # Logique métier adaptée à l'architecture GLOBAL-CONNECT (Site B)
            # On suppose que l'interface Trunk est celle qui remonte vers PE2 (ex: eth1, g1/0, ou explicitement trunk)
            is_trunk = False
            if 'trunk' in port_name.lower() or 'eth1' in port_name.lower() or 'g1/0' in port_name.lower():
                is_trunk = True
            
            # Enregistrer les informations pour le rapport
            report_data.append({
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Node_ID": node_id,
                "Interface": port_name,
                "Status": status,
                "Is_Trunk": is_trunk
            })
            
            # Alerte si un Trunk est down
            if is_trunk and status == "DOWN":
                print(f"   [!] ALERTE CRITIQUE : L'interface Trunk {port_name} sur {node_id} est DOWN !")

    return report_data

def generate_reports(report_data):
    """
    Génère les rapports au format JSON et CSV.
    """
    if not report_data:
        print("[-] Aucune donnée à exporter.")
        return

    # Génération du fichier JSON
    json_filename = "network_health_report.json"
    with open(json_filename, 'w') as json_file:
        json.dump(report_data, json_file, indent=4)
    print(f"[+] Rapport JSON généré : {json_filename}")

    # Génération du fichier CSV
    csv_filename = "network_health_report.csv"
    with open(csv_filename, 'w', newline='') as csv_file:
        fieldnames = ["Timestamp", "Node_ID", "Interface", "Status", "Is_Trunk"]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        
        writer.writeheader()
        for data in report_data:
            writer.writerow(data)
    print(f"[+] Rapport CSV généré : {csv_filename}")

if __name__ == "__main__":
    print("=== Début du Monitoring SDN ===")
    
    # 1. Récupérer l'état de santé
    nodes_data = get_network_nodes()
    
    # 2. Analyser les interfaces et détecter les Trunks tombés
    report = analyze_interfaces(nodes_data)
    
    # 3. Générer les rapports JSON et CSV
    generate_reports(report)
    
    print("=== Fin du Monitoring ===")
