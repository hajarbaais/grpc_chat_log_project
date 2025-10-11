# server/chat_service.py
import grpc
import time
from concurrent import futures
from server.proto import chat_pb2, chat_pb2_grpc
from server.server import load_credentials  # Charge le certificat TLS du serveur
import threading

class ChatServiceServicer(chat_pb2_grpc.ChatServiceServicer):
    """
    Chat bidirectionnel TLS : gère plusieurs clients en parallèle.
    Chaque message reçu est diffusé à tous les clients connectés.
    """

    def __init__(self):
        self.clients = []  # Liste des queues de messages des clients
        self.lock = threading.Lock()

    def Chat(self, request_iterator, context):
        """
        Stream bidirectionnel : reçoit et envoie en continu.
        """
        client_id = f"client_{len(self.clients) + 1}"
        print(f"[+] Nouveau client connecté ({client_id})")

        # Queue locale pour ce client
        responses = []

        def listen_for_messages():
            try:
                for msg in request_iterator:
                    with self.lock:
                        # ⚠️ Affichage du message CHIFFRÉ tel quel
                        print(f"[{msg.sender} → {msg.receiver}] {msg.content}")
                        # Diffusion à tous les clients
                        for response_queue in self.clients:
                            response_queue.append(msg)
            except Exception as e:
                print(f"[-] Erreur flux {client_id}: {e}")
            finally:
                with self.lock:
                    self.clients.remove(responses)
                    print(f"[-] Client déconnecté ({client_id})")

        # Ajout du client à la liste active
        with self.lock:
            self.clients.append(responses)

        # Lancer le thread d’écoute des messages entrants
        threading.Thread(target=listen_for_messages, daemon=True).start()

        # Boucle d’envoi des messages à ce client
        while True:
            if responses:
                msg = responses.pop(0)
                yield msg
            time.sleep(0.1)


def serve_chat_secure():
    """Démarre le serveur chat gRPC avec TLS."""
    creds = load_credentials()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    chat_pb2_grpc.add_ChatServiceServicer_to_server(ChatServiceServicer(), server)
    
    # Port sécurisé
    server.add_secure_port("0.0.0.0:50052", creds)

    print("Serveur Chat TLS lancé sur le port 50052")
    server.start()

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\nServeur Chat arrêté.")
        server.stop(0)


if __name__ == "__main__":
    serve_chat_secure()
