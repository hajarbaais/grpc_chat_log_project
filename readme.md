#  gRPC Chat & Log System (TLS Secured)

Un projet démonstratif combinant **journalisation distante (Log Service)** et **messagerie bidirectionnelle (Chat Service)**, tous deux construits avec **gRPC** et **sécurisés par TLS**.  
Il montre comment deux services gRPC peuvent coexister dans une architecture distribuée tout en respectant les bonnes pratiques de sécurité et de modularité.

---

##  Sommaire
- [Présentation](#présentation)
- [Architecture](#architecture)
- [Structure du projet](#structure-du-projet)


---

##  Présentation

Ce projet illustre deux usages typiques de **gRPC en environnement sécurisé** :

1. **LogService** : un service d’ingestion et d’analyse de logs (unary & streaming).  
2. **ChatService** : un chat bidirectionnel temps réel entre plusieurs utilisateurs.

Les deux utilisent :
- **Protobuf** pour la sérialisation.  
- **TLS** pour la sécurisation du canal.  
- **Python 3 + grpcio + protobuf**.

---

##  Architecture

```bash
+------------------+ TLS +------------------+
| Client Log | <--------------> | Server Log |
| send logs | | store & analyze |
+------------------+ +------------------+
|
| TLS
v
+------------------+ <-------------> +------------------+
| Client Chat | | Server Chat |
| bidirectional gRPC| | broadcast messages|
+------------------+ +------------------+
```

Chaque service possède son propre `.proto` et tourne sur un **port distinct** :
- `LogService` → **50051**
- `ChatService` → **50052**

---

##  Structure du projet

```bash
grpc_chat_log_project/
│
├── client/
│ ├── proto/
│ │ ├── log.proto / chat.proto
│ │ ├── log_pb2.py / log_pb2_grpc.py
│ │ └── chat_pb2.py / chat_pb2_grpc.py
│ ├── certs/
│ │ └── ca.pem
│ ├── log_client.py
│ ├── chat_client.py
│ └── init.py
│
├── server/
│ ├── proto/
│ │ ├── log.proto / chat.proto
│ │ ├── log_pb2.py / log_pb2_grpc.py
│ │ └── chat_pb2.py / chat_pb2_grpc.py
│ ├── certs/
│ │ ├── server.pem
│ │ ├── server.key
│ │ └── ca.pem
│ ├── db.py
│ ├── log_service.py
│ ├── chat_service.py
│ ├── server.py
│ └── init.py
│
└── README.md
```




