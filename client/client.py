# Fichier client.py
# Point d'entrée pour le client gRPC (LogService)

import grpc
import ssl
import os
import time

# Import des stubs gRPC
# CORRECTION: Utiliser l'importation complète du package pour les stubs
from client.proto import log_pb2_grpc
from .log_client import LogClient

HOST = 'localhost'
PORT = 50051

def load_credentials():
    """Charge le certificat CA pour sécuriser la connexion TLS."""
    certs_dir = os.path.join(os.path.dirname(__file__), 'certs')
    ca_cert_path = os.path.join(certs_dir, 'ca.pem')

    try:
        with open(ca_cert_path, 'rb') as f:
            ca_cert = f.read()
        return grpc.ssl_channel_credentials(ca_cert)
    except FileNotFoundError:
        print(f"Erreur: Fichier de certificat CA non trouvé à {ca_cert_path}.")
        print("Veuillez générer les certificats TLS comme décrit dans le README.md.")
        return None
    except Exception as e:
        print(f"Erreur lors du chargement des identifiants TLS: {e}")
        return None

def run():
    """
    Fonction principale pour exécuter les démonstrations du client.
    """
    credentials = load_credentials()
    if not credentials:
        return

    # Connexion sécurisée au serveur gRPC
    # Note: 'localhost' dans l'URL doit correspondre au Common Name (CN) du certificat du serveur.
    address = f'{HOST}:{PORT}'
    print(f"Tentative de connexion sécurisée au serveur à {address}...")

    with grpc.secure_channel(address, credentials) as channel:
        # Création du stub pour le LogService
        stub = log_pb2_grpc.LogServiceStub(channel)
        
        # Initialisation du client de logs pour l'utilisateur
        client_user_id = "User_Alpha_42"
        log_client = LogClient(stub, client_user_id)

        # --- Démonstration 1: Envoi d'un Log Simple (Unary RPC) ---
        log_client.send_single_log("CRITICAL", "Défaillance critique du module de paiement.", "PaymentService")
        time.sleep(1) # Attendre la réponse

        # --- Démonstration 2: Envoi d'un Flux de Logs (Client Streaming) ---
        log_client.send_log_stream()
        time.sleep(1) # Attendre la réponse

        # --- Démonstration 3: Récupération des Logs (Unary RPC) ---
        # Récupère tous les logs de gravité "WARN" ou supérieure pour cet utilisateur.
        log_client.get_logs_analysis(
            user_id_filter=client_user_id, 
            min_severity="WARN", 
            limit=10
        )

if __name__ == '__main__':
    run()
