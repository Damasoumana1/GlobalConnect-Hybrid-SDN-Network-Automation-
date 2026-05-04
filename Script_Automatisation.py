import sdn_monitoring
import network_automation_odl

def main():
    print("=== Début du Programme d'Automatisation SDN ===")
    print("1. Récupération de la Topologie")
    network_automation_odl.get_topology()
    
    print("\n2. Analyse des Nœuds et des Interfaces Trunk")
    nodes_data = sdn_monitoring.get_network_nodes()
    report = sdn_monitoring.analyze_interfaces(nodes_data)
    
    print("\n3. Génération des rapports (JSON/CSV)")
    sdn_monitoring.generate_reports(report)
    print("=== Fin du Programme ===")

if __name__ == "__main__":
    main()
