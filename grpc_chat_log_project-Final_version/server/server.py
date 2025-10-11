# Fichier server.py
# Serveur gRPC principal qui expose le LogService via TLS.

import grpc
import os
import time
from concurrent import futures

# Import des stubs gRPC générés et du servicer
from server.proto import log_pb2_grpc
from .log_service import LogServiceServicer

HOST = '0.0.0.0'
PORT = 50051

def load_credentials():
    """Charge la clé privée et le certificat du serveur pour TLS."""
    certs_dir = os.path.join(os.path.dirname(__file__), 'certs')
    key_path = os.path.join(certs_dir, 'server.key')
    cert_path = os.path.join(certs_dir, 'server.pem')

    try:
        with open(key_path, 'rb') as f:
            private_key = f.read()
        with open(cert_path, 'rb') as f:
            certificate_chain = f.read()
        
        # CORRECTION TLS : Utiliser la méthode qui accepte une liste de paires clé/certificat.
        # Cette méthode est compatible avec les anciennes et nouvelles versions de grpcio.
        return grpc.ssl_server_credentials(
            [(private_key, certificate_chain)]
        )
    except FileNotFoundError:
        print(f"Erreur: Fichiers de clés/certificats TLS non trouvés dans {certs_dir}.")
        print("Veuillez générer les certificats TLS comme décrit dans le README.md avant de lancer le serveur.")
        return None
    except Exception as e:
        # Affiche l'erreur si elle n'est pas liée au FileNotFoundError (comme l'erreur keyword argument)
        print(f"Erreur lors du chargement des identifiants TLS: {e}")
        return None

def serve():
    """
    Démarre le serveur gRPC avec l'authentification TLS.
    """
    server_credentials = load_credentials()
    if not server_credentials:
        return

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Enregistrement du LogService
    log_pb2_grpc.add_LogServiceServicer_to_server(
        LogServiceServicer(), server
    )

    # Lancement du serveur sécurisé
    address = f'{HOST}:{PORT}'
    server.add_secure_port(address, server_credentials)
    print(f"Serveur gRPC démarré en écoute sécurisée sur {address}")
    server.start()

    try:
        while True:
            time.sleep(86400) # Dormir pour une journée
    except KeyboardInterrupt:
        print("\nServeur gRPC arrêté manuellement.")
        server.stop(0)

if __name__ == '__main__':
    serve()
