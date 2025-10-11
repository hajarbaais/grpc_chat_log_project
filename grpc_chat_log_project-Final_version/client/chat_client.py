import grpc
import os
import time
import threading
from client.proto import chat_pb2, chat_pb2_grpc
from cryptography.fernet import Fernet  # 🔐 ajout

# =========================
# 🔒 Initialisation du chiffrement
# =========================
def load_cipher():
    certs_dir = os.path.join(os.path.dirname(__file__), "certs")
    key_path = os.path.join(certs_dir, "fernet.key")

    # Générer une clé si elle n'existe pas déjà
    if not os.path.exists(key_path):
        key = Fernet.generate_key()
        with open(key_path, "wb") as f:
            f.write(key)
        print(f"Nouvelle clé générée dans : {key_path}")
    else:
        with open(key_path, "rb") as f:
            key = f.read()

    return Fernet(key)


def load_credentials():
    cert_path = os.path.join(os.path.dirname(__file__), "certs", "ca.pem")
    with open(cert_path, "rb") as f:
        ca_cert = f.read()
    return grpc.ssl_channel_credentials(ca_cert)


def run_chat_client():
    creds = load_credentials()
    cipher = load_cipher()  # 🔐 charger l'outil de chiffrement

    with grpc.secure_channel("localhost:50052", creds) as channel:
        stub = chat_pb2_grpc.ChatServiceStub(channel)

        print("\n=== Chat TLS + Chiffrement Applicatif (Fernet AES) ===")
        sender = input("→ Votre nom : ").strip()
        receiver = input("→ Destinataire : ").strip()

        # Générateur de messages envoyés au serveur
        def generate_messages():
            while True:
                content = input("> ")
                if content.strip().lower() == "/exit":
                    print("Déconnexion...")
                    break

                # 🔐 Chiffrer le message avant l'envoi
                encrypted_content = cipher.encrypt(content.encode()).decode()

                yield chat_pb2.ChatMessage(
                    sender=sender,
                    receiver=receiver,
                    content=encrypted_content,  # envoyer la version chiffrée
                    timestamp=int(time.time())
                )

        # Fonction d'écoute des messages reçus
        def listen_for_messages(responses):
            try:
                for msg in responses:
                    if msg.sender != sender:
                        try:
                            # 🔓 Tenter de déchiffrer le message reçu
                            decrypted = cipher.decrypt(msg.content.encode()).decode()
                            print(f"\n[{msg.sender} → {msg.receiver}] {decrypted}\n> ", end="")
                        except Exception:
                            # si le message n’est pas chiffré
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
