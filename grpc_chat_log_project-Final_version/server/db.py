# Fichier db.py
# Simule une base de données en mémoire pour le stockage et l'analyse des logs.

import time
from typing import List, Dict

# Structure de stockage des logs en mémoire.
# Dans un environnement réel, cela serait une connexion à MongoDB, PostgreSQL, etc.
LOG_STORE: List[Dict] = []

def store_log_entry(log_data: Dict):
    """
    Stocke une entrée de log dans la liste en mémoire.
    Ajoute un horodatage de réception pour l'analyse.
    """
    log_data['horodatage_reception'] = int(time.time())
    LOG_STORE.append(log_data)
    # Dans un vrai système, on pourrait ajouter ici une analyse simple
    # ou une notification d'événement critique.
    
    # Simuler une analyse/gestion d'accusé de réception simple
    print(f"[DB] Log stocké: ID={log_data['id_utilisateur']}, Niveau={log_data['niveau_gravite']}")
    return True

def get_filtered_logs(user_id: str = None, min_severity: str = None, limit: int = 10) -> List[Dict]:
    """
    Filtre et retourne les logs stockés.
    """
    # Définition des niveaux de gravité pour le tri (du moins au plus grave)
    SEVERITY_ORDER = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3, "CRITICAL": 4}
    
    filtered_logs = []
    min_level = SEVERITY_ORDER.get(min_severity, 0) # 0 si non spécifié ou invalide

    for log in LOG_STORE:
        # Filtrer par ID utilisateur
        if user_id and log.get('id_utilisateur') != user_id:
            continue
            
        # Filtrer par niveau de gravité minimum
        log_level = SEVERITY_ORDER.get(log.get('niveau_gravite'), 0)
        if log_level < min_level:
            continue
            
        filtered_logs.append(log)

    # Trier par horodatage_unix descendant (les plus récents en premier)
    filtered_logs.sort(key=lambda x: x.get('horodatage_unix', 0), reverse=True)
    
    return filtered_logs[:limit]

def get_total_log_count():
    """Retourne le nombre total de logs stockés."""
    return len(LOG_STORE)
