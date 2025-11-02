# Fichier: server_gui.py
import tkinter as tk
from tkinter import scrolledtext, ttk # Importer ttk pour les widgets
import threading
import sys
import io

# --- AMÉLIORATION DESIGN ---
# Importer la fenêtre thématique
from ttkthemes import ThemedTk
# --- FIN AMÉLIORATION ---

# Importer les fonctions de démarrage des serveurs
from server.server import serve as serve_log
from server.chat_service import serve_chat_secure

class TextRedirector(io.StringIO):
    """Redirige la sortie console (stdout) vers un widget Tkinter Text."""
    def __init__(self, widget):
        self.widget = widget

    def write(self, s):
        self.widget.configure(state='normal')
        self.widget.insert(tk.END, s)
        self.widget.see(tk.END) # Auto-scroll
        self.widget.configure(state='disabled')

    def flush(self):
        pass

def run_server_in_thread(target_server):
    """Lance une fonction serveur dans un thread dédié."""
    thread = threading.Thread(target=target_server, daemon=True)
    thread.start()
    return thread

# --- Interface Graphique ---

# --- AMÉLIORATION DESIGN ---
# Remplacer tk.Tk() par ThemedTk(theme="...")
root = ThemedTk(theme="arc")
# --- FIN AMÉLIORATION ---

root.title("Panneau de Contrôle Serveur gRPC")
root.geometry("700x500")

# Appliquer un style pour une police plus moderne
style = ttk.Style()
style.configure(".", font=("Segoe UI", 10))

main_frame = ttk.Frame(root, padding="10 10 10 10")
main_frame.pack(fill=tk.BOTH, expand=True)

# Cadre pour les boutons
button_frame = ttk.Frame(main_frame)
button_frame.pack(fill=tk.X, pady=(0, 10)) # Espace sous les boutons

# Zone de texte pour les logs
log_label = ttk.Label(main_frame, text="Logs des Serveurs :")
log_label.pack(anchor='w')

# Utiliser scrolledtext.ScrolledText car il n'y a pas d'équivalent ttk
log_widget = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, height=25, width=80, font=("Consolas", 9))
log_widget.pack(fill=tk.BOTH, expand=True)
log_widget.configure(state='disabled') # Commencer en désactivé

# Redirection de la sortie standard vers le widget de log
sys.stdout = TextRedirector(log_widget)
sys.stderr = TextRedirector(log_widget)

# Boutons pour lancer les serveurs
# Utiliser ttk.Button au lieu de tk.Button
log_server_button = ttk.Button(
    button_frame,
    text="Démarrer Serveur de Logs (Port 50051)",
    command=lambda: run_server_in_thread(serve_log)
)
log_server_button.pack(side=tk.LEFT, padx=(0, 5))

chat_server_button = ttk.Button(
    button_frame,
    text="Démarrer Serveur de Chat (Port 50052)",
    command=lambda: run_server_in_thread(serve_chat_secure)
)
chat_server_button.pack(side=tk.LEFT, padx=5)


print("Bienvenue dans le panneau de contrôle.")
print("Cliquez sur un bouton pour démarrer le serveur correspondant.\n")

root.mainloop()