# Projet de Recherche Réseaux et Services : Vers l'Infrastructure Hybride et Automatisée
## Module d'Automatisation et de Monitoring SDN

Ce répertoire contient les scripts Python développés pour la partie "Programmabilité et Monitoring SDN" (Site B) du projet d'infrastructure hybride de l'entreprise imaginaire **GLOBAL-CONNECT**.

### 📋 Description des Scripts

Ces scripts utilisent l'API RESTCONF du contrôleur OpenDaylight pour interagir dynamiquement avec l'infrastructure SDN.

1. **`sdn_monitoring.py`** : 
   - Se connecte au contrôleur OpenDaylight.
   - Récupère l'état opérationnel complet des équipements réseau (Open vSwitch).
   - Analyse les interfaces à la recherche de ports stratégiques (Trunks, uplinks vers le cœur MPLS-TE).
   - Détecte toute perte de lien (Down) et déclenche une alerte.
   - Génère automatiquement des rapports de santé au format `JSON` et `CSV`.

2. **`network_automation_odl.py`** :
   - Extrait la topologie globale du réseau reconnue par le contrôleur.
   - Affiche un résumé du nombre de switchs et des liens (utile pour valider le contrôle du plan de données).

3. **`Script_Automatisation.py`** :
   - C'est le script d'orchestration principal. Il importe et exécute séquentiellement les fonctions des deux autres modules.
   - Idéal pour être appelé par une tâche cron ou pour un test rapide global.

### ⚙️ Prérequis

Assurez-vous que Python 3 est installé, ainsi que le module `requests`.
```bash
pip install requests
```

### 🚀 Configuration et Utilisation

L'architecture ayant été définie dans le plan d'adressage (VLSM) :
- L'adresse IP du contrôleur OpenDaylight (Réseau de management SDN) est fixée à `10.10.10.1`.
- Le port RESTCONF par défaut est `8181`.
- L'authentification utilise la méthode `HTTPBasicAuth` avec les identifiants `admin / admin`.

Ces paramètres sont déjà configurés dans l'en-tête de chaque script.

Pour lancer le monitoring complet, exécutez simplement :
```bash
python Script_Automatisation.py
```

### 📁 Fichiers générés en sortie

Lors d'une exécution réussie, le script génère deux fichiers de rapport d'état dans ce même répertoire :
- `network_health_report.json`
- `network_health_report.csv`

Ces fichiers peuvent ensuite être ingérés par d'autres systèmes de dashboarding, ou annexés comme preuve du bon fonctionnement de l'automatisation dans le dossier technique.

---

### 🔐 Sécurisation de l'API REST (Réponse à la problématique)

Une question clé du projet est de savoir : *"Comment sécuriser l'accès à l'API du contrôleur (Gestion des tokens/tickets) ?"*

Pour passer d'un environnement de laboratoire (où les identifiants circulent en clair via `HTTPBasicAuth`) à une infrastructure en production, **trois bonnes pratiques** doivent être combinées :

1. **Chiffrement du transport (HTTPS)** : Le port 8181 utilisé par RESTCONF permet de faire transiter les mots de passe et les données en clair. L'activation du protocole TLS (via des certificats SSL/TLS) est indispensable pour empêcher le *sniffing* réseau.
2. **Authentification par Token (ex: OpenDaylight AAA)** : Au lieu d'utiliser un couple `nom d'utilisateur/mot de passe` à chaque requête GET/POST, le script Python doit s'authentifier une seule fois auprès du service d'authentification (AAA) pour récupérer un **Token d'Accès** (ex: OAuth2). Ce jeton a une durée de vie limitée et est inséré dans le header des requêtes suivantes (`Authorization: Bearer <token>`). *Une méthode `get_auth_token()` a été laissée en commentaire dans le script `sdn_monitoring.py` pour illustrer cette mécanique.*
3. **Gestion des Rôles (RBAC)** : S'assurer que le token fourni aux scripts d'automatisation dispose uniquement des droits de "lecture seule" (Read-Only) pour faire du monitoring, empêchant ainsi une altération malveillante ou accidentelle de la table de routage SDN en cas de compromission du script.
