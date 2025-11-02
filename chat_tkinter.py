import tkinter as tk
from tkinter import ttk, scrolledtext
import grpc
import threading
import time
import os
from client.proto import chat_pb2, chat_pb2_grpc

class ChatGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat TLS Sécurisé")
        self.root.geometry("600x500")
        
        # Configuration gRPC
        self.creds = self.load_credentials()
        self.channel = grpc.secure_channel("localhost:50052", self.creds)
        self.stub = chat_pb2_grpc.ChatServiceStub(self.channel)
        
        self.setup_ui()
        self.is_connected = False
        
    def load_credentials(self):
        cert_path = os.path.join(os.path.dirname(__file__), "certs", "ca.pem")
        with open(cert_path, "rb") as f:
            ca_cert = f.read()
        return grpc.ssl_channel_credentials(ca_cert)
    
    def setup_ui(self):
        # Frame de configuration
        config_frame = ttk.Frame(self.root, padding="10")
        config_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Label(config_frame, text="Votre nom:").grid(row=0, column=0, sticky=tk.W)
        self.sender_entry = ttk.Entry(config_frame, width=15)
        self.sender_entry.grid(row=0, column=1, padx=5)
        self.sender_entry.insert(0, "User1")
        
        ttk.Label(config_frame, text="Destinataire:").grid(row=0, column=2, sticky=tk.W, padx=(20,0))
        self.receiver_entry = ttk.Entry(config_frame, width=15)
        self.receiver_entry.grid(row=0, column=3, padx=5)
        self.receiver_entry.insert(0, "User2")
        
        self.connect_btn = ttk.Button(config_frame, text="Se connecter", command=self.connect_chat)
        self.connect_btn.grid(row=0, column=4, padx=20)
        
        # Zone de chat
        self.chat_display = scrolledtext.ScrolledText(self.root, width=70, height=20, state=tk.DISABLED)
        self.chat_display.grid(row=1, column=0, padx=10, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Frame d'envoi
        send_frame = ttk.Frame(self.root, padding="10")
        send_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        self.message_entry = ttk.Entry(send_frame, width=50)
        self.message_entry.grid(row=0, column=0, padx=5)
        self.message_entry.bind('<Return>', lambda e: self.send_message())
        
        self.send_btn = ttk.Button(send_frame, text="Envoyer", command=self.send_message)
        self.send_btn.grid(row=0, column=1, padx=5)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
    
    def connect_chat(self):
        if not self.is_connected:
            self.sender = self.sender_entry.get().strip()
            self.receiver = self.receiver_entry.get().strip()
            
            if not self.sender or not self.receiver:
                self.display_message("Système", "Veuillez saisir un nom et un destinataire")
                return
            
            self.is_connected = True
            self.connect_btn.config(text="Déconnexion")
            self.start_chat_stream()
            self.display_message("Système", f"Connecté en tant que {self.sender}")
        else:
            self.is_connected = False
            self.connect_btn.config(text="Se connecter")
            self.display_message("Système", "Déconnecté")
    
    def start_chat_stream(self):
        def message_generator():
            while self.is_connected:
                if hasattr(self, 'pending_message'):
                    msg = self.pending_message
                    yield chat_pb2.ChatMessage(
                        sender=self.sender,
                        receiver=self.receiver,
                        content=msg,
                        timestamp=int(time.time())
                    )
                    del self.pending_message
                time.sleep(0.1)
        
        # Démarrer le stream
        self.responses = self.stub.Chat(message_generator())
        
        # Thread de réception
        self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
        self.receive_thread.start()
    
    def receive_messages(self):
        try:
            for msg in self.responses:
                if msg.sender != self.sender and self.is_connected:
                    self.display_message(msg.sender, msg.content)
        except Exception as e:
            self.display_message("Erreur", f"Connexion perdue: {e}")
    
    def send_message(self):
        if not self.is_connected:
            self.display_message("Système", "Veuillez d'abord vous connecter")
            return
            
        message = self.message_entry.get().strip()
        if message:
            self.pending_message = message
            self.display_message(f"Vous ({self.sender})", message)
            self.message_entry.delete(0, tk.END)
    
    def display_message(self, sender, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{sender}]: {message}\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

def main():
    root = tk.Tk()
    app = ChatGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()