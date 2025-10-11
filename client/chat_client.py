import grpc
import os
import time
import threading
from client.proto import chat_pb2, chat_pb2_grpc


def load_credentials():
    cert_path = os.path.join(os.path.dirname(__file__), "certs", "ca.pem")
    with open(cert_path, "rb") as f:
        ca_cert = f.read()
    return grpc.ssl_channel_credentials(ca_cert)


def run_chat_client():
    creds = load_credentials()
    with grpc.secure_channel("localhost:50052", creds) as channel:
        stub = chat_pb2_grpc.ChatServiceStub(channel)

        print("\n=== Chat TLS Bidirectionnel ===")
        sender = input("→ Votre nom : ").strip()
        receiver = input("→ Destinataire : ").strip()

        # Générateur de messages envoyés au serveur
        def generate_messages():
            while True:
                content = input("> ")
                if content.strip().lower() == "/exit":
                    print("Déconnexion...")
                    break
                yield chat_pb2.ChatMessage(
                    sender=sender,
                    receiver=receiver,
                    content=content,
                    timestamp=int(time.time())
                )

        # Fonction d'écoute des messages reçus
        def listen_for_messages(responses):
            try:
                for msg in responses:
                    if msg.sender != sender:  # ne pas afficher ses propres messages
                        print(f"\n[{msg.sender} → {msg.receiver}] {msg.content}\n> ", end="")
            except grpc.RpcError as e:
                print(f"Flux terminé: {e}")

        # Démarrer le flux bidirectionnel
        responses = stub.Chat(generate_messages())

        # Thread d’écoute parallèle
        threading.Thread(target=listen_for_messages, args=(responses,), daemon=True).start()

        # Maintenir le client actif
        while True:
            time.sleep(0.1)


if __name__ == "__main__":
    run_chat_client()
