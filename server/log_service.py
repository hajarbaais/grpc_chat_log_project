# Fichier log_service.py
# Implémentation du service gRPC LogService.

import time
import grpc
from typing import Iterator

# Import des stubs gRPC générés (doit être exécuté après la compilation .proto)
# MODIFICATION: Utilisation de l'import absolu dans le contexte du module 'server'
from server.proto import log_pb2
from server.proto import log_pb2_grpc

# Import du module de stockage
from . import db

class LogServiceServicer(log_pb2_grpc.LogServiceServicer):
    """
    Implémentation des méthodes du service gRPC LogService.
    Gère l'ingestion et la récupération des logs.
    """

    def _process_log_entry(self, request: log_pb2.LogEntry) -> bool:
        """Méthode interne pour convertir et stocker une LogEntry."""
        log_data = {
            'id_utilisateur': request.id_utilisateur,
            'niveau_gravite': request.niveau_gravite,
            'message': request.message,
            'composant': request.composant,
            'horodatage_unix': request.horodatage_unix,
        }
        return db.store_log_entry(log_data)

    def IngestLog(self, request: log_pb2.LogEntry, context: grpc.ServicerContext) -> log_pb2.LogResponse:
        """
        Implémente l'appel RPC IngestLog (requête simple, réponse simple).
        """
        print(f"[Server] Log reçu de {request.id_utilisateur} ({request.niveau_gravite}): {request.message[:50]}...")
        
        if self._process_log_entry(request):
            return log_pb2.LogResponse(
                succes=True,
                message_retour=f"Log {request.niveau_gravite} reçu et stocké. Accusé de réception OK."
            )
        else:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details("Échec du stockage du log.")
            return log_pb2.LogResponse(
                succes=False,
                message_retour="Échec de l'ingestion du log dans la base de données."
            )

    def IngestLogStream(self, request_iterator: Iterator[log_pb2.LogEntry], context: grpc.ServicerContext) -> log_pb2.LogResponse:
        """
        Implémente l'appel RPC IngestLogStream (streaming client).
        Permet au client d'envoyer plusieurs logs dans un seul appel.
        """
        log_count = 0
        success_count = 0
        
        for request in request_iterator:
            log_count += 1
            if self._process_log_entry(request):
                success_count += 1
                
        print(f"[Server] Fin du flux de logs. Total reçus: {log_count}, Stockés avec succès: {success_count}")

        if log_count > 0 and success_count == log_count:
            return log_pb2.LogResponse(
                succes=True,
                message_retour=f"Flux de {log_count} logs reçu et traité avec succès."
            )
        else:
            context.set_code(grpc.StatusCode.PARTIAL_FAILURE)
            context.set_details(f"Seulement {success_count}/{log_count} logs ont été stockés avec succès.")
            return log_pb2.LogResponse(
                succes=False,
                message_retour=f"Erreur: {log_count - success_count} logs n'ont pas pu être stockés."
            )

    def GetAnalyzedLogs(self, request: log_pb2.LogAnalysisRequest, context: grpc.ServicerContext) -> log_pb2.LogAnalysisResponse:
        """
        Implémente l'appel RPC GetAnalyzedLogs.
        Permet de récupérer les logs filtrés et triés.
        """
        print(f"[Server] Demande d'analyse reçue: UserID='{request.id_utilisateur}', MinGravité='{request.niveau_gravite_min}', Limite={request.limite_resultats}")

        # Récupérer les logs filtrés
        filtered_data = db.get_filtered_logs(
            user_id=request.id_utilisateur if request.id_utilisateur else None,
            min_severity=request.niveau_gravite_min if request.niveau_gravite_min else None,
            limit=request.limite_resultats
        )
        
        # Le nombre total n'est pas l'ensemble des logs, mais le total correspondant au filtre (pour un vrai DB)
        # Ici, nous retournons simplement la taille de la liste pour la démo
        total_count = len(db.get_filtered_logs(
            user_id=request.id_utilisateur if request.id_utilisateur else None,
            min_severity=request.niveau_gravite_min if request.niveau_gravite_min else None,
            limit=99999999 # Grande limite pour obtenir le total filtré
        ))

        log_entries = []
        for log in filtered_data:
            # Conversion du dictionnaire en objet Protobuf LogEntry
            entry = log_pb2.LogEntry(
                id_utilisateur=log.get('id_utilisateur', ''),
                niveau_gravite=log.get('niveau_gravite', ''),
                message=log.get('message', ''),
                composant=log.get('composant', ''),
                horodatage_unix=log.get('horodatage_unix', 0)
            )
            log_entries.append(entry)

        return log_pb2.LogAnalysisResponse(
            logs=log_entries,
            nombre_total=total_count
        )
