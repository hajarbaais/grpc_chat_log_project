# Fichier: log_client_gui.py
import tkinter as tk
from tkinter import ttk, messagebox
import grpc
import threading
import time

# --- AMÉLIORATION DESIGN ---
from ttkthemes import ThemedTk
# --- FIN AMÉLIORATION ---

# Importer les classes et fonctions nécessaires
from client.client import load_credentials
from client.log_client import LogClient
from client.proto import log_pb2, log_pb2_grpc

# --- Configuration gRPC ---
HOST = 'localhost'
PORT = 50051
USER_ID = "User_GUI_007"

# --- AMÉLIORATION DESIGN ---
# Remplacer tk.Tk par ThemedTk
class LogClientGUI(ThemedTk):
    def __init__(self):
        # Appliquer le thème ici
        super().__init__(theme="arc")
        # --- FIN AMÉLIORATION ---
        
        self.title(f"Client de Logs gRPC - {USER_ID}")
        self.geometry("800x600")

        # Barre de statut (créée avant _connect pour afficher les erreurs)
        self.status_label = ttk.Label(self, text="Déconnecté", relief=tk.SUNKEN, anchor='w', padding=(5, 2))
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

        self.log_client = None
        self._connect_to_server()

        self._create_widgets()

    def _connect_to_server(self):
        credentials = load_credentials()
        if not credentials:
            messagebox.showerror("Erreur de Connexion", "Impossible de charger les certificats TLS.")
            self.destroy()
            return
        
        try:
            channel = grpc.secure_channel(f'{HOST}:{PORT}', credentials)
            stub = log_pb2_grpc.LogServiceStub(channel)
            self.log_client = LogClient(stub, USER_ID)
            # Correction de l'erreur (pas de fg) et ajout d'un style ttk
            style = ttk.Style()
            style.configure("Green.TLabel", foreground="green")
            self.status_label.config(text=f"Connecté à {HOST}:{PORT}", style="Green.TLabel")
        except Exception as e:
            messagebox.showerror("Erreur de Connexion", f"Impossible de se connecter au serveur gRPC : {e}")
            self.destroy()

    def _run_in_thread(self, func, *args):
        threading.Thread(target=func, args=args, daemon=True).start()

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Section 1: Envoi de log unique ---
        unary_frame = ttk.LabelFrame(main_frame, text="1. Envoyer un Log Unique", padding="10")
        unary_frame.pack(fill=tk.X, pady=10)

        ttk.Label(unary_frame, text="Niveau:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.level_var = tk.StringVar(value="INFO")
        level_menu = ttk.Combobox(unary_frame, textvariable=self.level_var, values=["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"])
        level_menu.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(unary_frame, text="Composant:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.component_var = tk.StringVar(value="GUI_App")
        ttk.Entry(unary_frame, textvariable=self.component_var).grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(unary_frame, text="Message:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.message_var = tk.StringVar(value="Message de test depuis l'interface.")
        ttk.Entry(unary_frame, textvariable=self.message_var).grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        unary_frame.grid_columnconfigure(1, weight=1)
        ttk.Button(unary_frame, text="Envoyer", command=self.send_single_log).grid(row=3, column=1, padx=5, pady=5, sticky="e")

        # --- Section 2: Envoi de stream ---
        stream_frame = ttk.LabelFrame(main_frame, text="2. Envoyer un Flux de Logs", padding="10")
        stream_frame.pack(fill=tk.X, pady=10)
        ttk.Button(stream_frame, text="Lancer le flux de démo", command=self.send_log_stream).pack(pady=10)
        
        # --- Section 3: Analyse de logs ---
        analysis_frame = ttk.LabelFrame(main_frame, text="3. Récupérer les Logs Analysés", padding="10")
        analysis_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Filtres
        filter_frame = ttk.Frame(analysis_frame)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(filter_frame, text="Gravité Min:").pack(side=tk.LEFT)
        self.min_severity_var = tk.StringVar(value="WARN")
        ttk.Entry(filter_frame, textvariable=self.min_severity_var, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(filter_frame, text="Récupérer les Logs", command=self.get_logs).pack(side=tk.RIGHT)

        # Tableau de résultats
        cols = ("Niveau", "Composant", "Date/Heure", "Utilisateur", "Message")
        self.tree = ttk.Treeview(analysis_frame, columns=cols, show='headings')
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100) # Donner une largeur de base
        
        self.tree.column("Message", width=300) # Plus de place pour le message
        self.tree.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

    def send_single_log(self):
        self._run_in_thread(
            self.log_client.send_single_log,
            self.level_var.get(),
            self.message_var.get(),
            self.component_var.get()
        )
        messagebox.showinfo("Action", "Log unique envoyé ! Vérifiez les logs du serveur.")

    def send_log_stream(self):
        self._run_in_thread(self.log_client.send_log_stream)
        messagebox.showinfo("Action", "Flux de logs envoyé ! Vérifiez les logs du serveur.")

    def get_logs(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        try:
            request = log_pb2.LogAnalysisRequest(
                id_utilisateur="",
                niveau_gravite_min=self.min_severity_var.get(),
                limite_resultats=20
            )
            response = self.log_client.stub.GetAnalyzedLogs(request)

            for log in response.logs:
                date_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(log.horodatage_unix))
                self.tree.insert("", "end", values=(
                    log.niveau_gravite,
                    log.composant,
                    date_time,
                    log.id_utilisateur,
                    log.message
                ))
        except grpc.RpcError as e:
            messagebox.showerror("Erreur RPC", f"Erreur lors de la récupération des logs: {e.details()}")

if __name__ == "__main__":
    app = LogClientGUI()
    app.mainloop()