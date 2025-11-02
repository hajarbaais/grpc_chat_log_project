# Fichier: chat_client_gui.py
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox, ttk
import grpc
import threading
import queue
import time

# --- AMÉLIORATION DESIGN ---
from ttkthemes import ThemedTk
# --- FIN AMÉLIORATION ---

# Importer les stubs et fonctions
from client.proto import chat_pb2, chat_pb2_grpc
from client.chat_client import load_credentials


# --- AMÉLIORATION DESIGN ---
# Remplacer tk.Tk par ThemedTk
class ChatClientGUI(ThemedTk):
    def __init__(self):
        # Appliquer le thème ici
        super().__init__(theme="arc")
        # --- FIN AMÉLIORATION ---
        
        self.title("Chat gRPC TLS")
        self.geometry("500x600")

        self.sender = simpledialog.askstring("Nom d'utilisateur", "Entrez votre nom :", parent=self)
        if not self.sender:
            self.destroy()
            return
            
        self.receiver = "broadcast"
        self.setTitle()

        self.message_queue = queue.Queue()
        self._create_widgets()
        self._connect_and_start_chat()
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    def setTitle(self):
        self.title(f"Chat gRPC - {self.sender}")

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Utiliser un widget Text de base car ScrolledText est plus simple à gérer
        # On le place dans un Frame pour le style
        text_frame = ttk.Frame(main_frame, relief="sunken", borderwidth=1)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.chat_display = tk.Text(text_frame, state='disabled', wrap=tk.WORD, 
                                    padx=5, pady=5, font=("Segoe UI", 10))
        
        # Ajouter une barre de défilement ttk
        scrollbar = ttk.Scrollbar(text_frame, command=self.chat_display.yview)
        self.chat_display['yscrollcommand'] = scrollbar.set
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X)

        self.msg_entry = ttk.Entry(input_frame, font=("Segoe UI", 11))
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.msg_entry.bind("<Return>", self.send_message)

        send_button = ttk.Button(input_frame, text="Envoyer", command=self.send_message)
        send_button.pack(side=tk.RIGHT, padx=(10, 0))
    
    def _connect_and_start_chat(self):
        try:
            creds = load_credentials()
            channel = grpc.secure_channel("localhost:50052", creds)
            self.stub = chat_pb2_grpc.ChatServiceStub(channel)

            self.listen_thread = threading.Thread(target=self._listen_for_messages, daemon=True)
            self.listen_thread.start()

        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de se connecter au serveur de chat: {e}")
            self.destroy()

    def _generate_messages(self):
        while True:
            msg_content = self.message_queue.get()
            if msg_content is None:
                break
            
            yield chat_pb2.ChatMessage(
                sender=self.sender,
                receiver=self.receiver,
                content=msg_content,
                timestamp=int(time.time())
            )

    def _listen_for_messages(self):
        try:
            responses = self.stub.Chat(self._generate_messages())
            for msg in responses:
                if msg.sender != self.sender:
                    # Utiliser self.after pour appeler display_message depuis le thread principal
                    self.after(0, self.display_message, f"[{msg.sender}] {msg.content}")
        except grpc.RpcError:
            self.after(0, self.display_message, "--- Connexion perdue avec le serveur. ---")

    def send_message(self, event=None):
        content = self.msg_entry.get()
        if content:
            self.display_message(f"[Vous] {content}")
            self.message_queue.put(content)
            self.msg_entry.delete(0, tk.END)
    
    def display_message(self, message):
        """Affiche un message dans la zone de chat (thread-safe)."""
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, message + "\n")
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def _on_closing(self):
        self.message_queue.put(None)
        self.destroy()

if __name__ == "__main__":
    app = ChatClientGUI()
    app.mainloop()