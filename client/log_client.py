# Fichier log_client.py
# Implémentation du client gRPC pour envoyer des logs.

import grpc
import time
from typing import Iterator

# Import des stubs gRPC générés (doit être exécuté après la compilation .proto)
# MODIFICATION: Utilisation de l'import absolu dans le contexte du module 'client'
from client.proto import log_pb2
from client.proto import log_pb2_grpc

class LogClient:
    """
    Client gRPC pour interagir avec le LogService.
    """
    def __init__(self, stub: log_pb2_grpc.LogServiceStub, user_id: str):
        self.stub = stub
        self.user_id = user_id

    def _create_log_entry(self, level: str, component: str, message: str) -> log_pb2.LogEntry:
        """Crée un message LogEntry Protobuf."""
        return log_pb2.LogEntry(
            id_utilisateur=self.user_id,
            niveau_gravite=level,
            message=message,
            composant=component,
            horodatage_unix=int(time.time()),
        )

    def send_single_log(self, level: str, message: str, component: str = "Client_App"):
        """
        Envoie un log via l'appel RPC simple (IngestLog).
        """
        print(f"\n--- Envoi d'un log simple: {level} ---")
        try:
            log_entry = self._create_log_entry(level, component, message)
            
            # Appel de la méthode RPC
            response = self.stub.IngestLog(log_entry)
            
            print(f"Réponse du Serveur (Single Log): Succès={response.succes}, Message='{response.message_retour}'")

        except grpc.RpcError as e:
            print(f"Erreur RPC lors de l'envoi du log simple: {e.code()} - {e.details()}")

    def _generate_log_stream(self) -> Iterator[log_pb2.LogEntry]:
        """
        Générateur pour les messages LogEntry (Streaming Client).
        """
        print("\n--- Génération d'un flux de logs (5 entrées) ---")
        logs_to_send = [
            ("DEBUG", "Interface utilisateur rafraîchie avec les derniers thèmes.", "UI"),
            ("INFO", "Nouvelle connexion établie avec le serveur de notifications.", "Network"),
            ("WARN", "Latence élevée détectée sur le réseau (250ms).", "Network"),
            ("ERROR", "Échec de l'écriture dans le cache local (Problème de permission).", "Cache"),
            ("INFO", "Fin du batch de logs.", "Batch")
        ]
        
        for level, msg, comp in logs_to_send:
            log_entry = self._create_log_entry(level, comp, f"STREAM - {msg}")
            print(f"  [Stream] Envoi: {level}/{comp}...")
            yield log_entry
            time.sleep(0.1) # Petite pause pour simuler un flux dans le temps
            
    def send_log_stream(self):
        """
        Envoie un flux de logs via l'appel RPC streaming (IngestLogStream).
        """
        try:
            # Appel de la méthode RPC avec un générateur
            response = self.stub.IngestLogStream(self._generate_log_stream())
            
            print(f"Réponse du Serveur (Log Stream): Succès={response.succes}, Message='{response.message_retour}'")

        except grpc.RpcError as e:
            print(f"Erreur RPC lors de l'envoi du flux: {e.code()} - {e.details()}")

    def get_logs_analysis(self, user_id_filter: str = "", min_severity: str = "WARN", limit: int = 5):
        """
        Récupère et affiche les logs analysés du serveur.
        """
        print(f"\n--- Demande d'Analyse de Logs (Min Gravité: {min_severity}) ---")
        try:
            request = log_pb2.LogAnalysisRequest(
                id_utilisateur=user_id_filter,
                niveau_gravite_min=min_severity,
                limite_resultats=limit
            )
            
            response = self.stub.GetAnalyzedLogs(request)
            
            print(f"Analyse Reçue: Nombre total correspondant: {response.nombre_total}, Affichage de {len(response.logs)} logs.")
            print("-" * 50)
            
            for log in response.logs:
                # Convertir l'horodatage UNIX en format lisible
                date_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(log.horodatage_unix))
                print(f"[{log.niveau_gravite:<5}] [{log.composant:<10}] {date_time} | User: {log.id_utilisateur} | Msg: {log.message[:80]}...")
            print("-" * 50)

        except grpc.RpcError as e:
            print(f"Erreur RPC lors de l'analyse des logs: {e.code()} - {e.details()}")
