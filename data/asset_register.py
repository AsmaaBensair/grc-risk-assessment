# data/asset_register.py
# Registre des actifs informationnels – Phase 1 (ISO 27001 §8.1)
# Classification CIA : Confidentialité / Intégrité / Disponibilité (1=Faible, 3=Critique)

ASSETS = [
    {
        "id": "A01",
        "name": "Serveur Web (Apache)",
        "type": "Système",
        "owner": "DSI",
        "confidentiality": 2,   # données clients partiellement exposées
        "integrity": 3,         # toute altération = site défacé
        "availability": 3,      # indispo = perte de revenus directe
        "description": "Héberge le site e-commerce de la PME"
    },
    {
        "id": "A02",
        "name": "Base de données clients",
        "type": "Données",
        "owner": "DPO",
        "confidentiality": 3,   # données personnelles RGPD
        "integrity": 3,
        "availability": 2,
        "description": "PostgreSQL – nom, email, CB tokenisée, historique achats"
    },
    {
        "id": "A03",
        "name": "VPN d'accès distant",
        "type": "Réseau",
        "owner": "DSI",
        "confidentiality": 3,
        "integrity": 2,
        "availability": 3,
        "description": "OpenVPN – accès télétravailleurs au SI interne"
    },
    {
        "id": "A04",
        "name": "Messagerie professionnelle",
        "type": "Service",
        "owner": "RH",
        "confidentiality": 2,
        "integrity": 2,
        "availability": 2,
        "description": "Microsoft 365 – communications internes et externes"
    },
    {
        "id": "A05",
        "name": "Firewall périmétrique",
        "type": "Réseau",
        "owner": "DSI",
        "confidentiality": 1,
        "integrity": 3,
        "availability": 3,
        "description": "FortiGate – première ligne de défense réseau"
    },
    {
        "id": "A06",
        "name": "Serveur de sauvegarde",
        "type": "Système",
        "owner": "DSI",
        "confidentiality": 3,
        "integrity": 3,
        "availability": 2,
        "description": "Backups nightly – données critiques et configs"
    },
    {
        "id": "A07",
        "name": "Poste administrateur",
        "type": "Matériel",
        "owner": "DSI",
        "confidentiality": 3,
        "integrity": 3,
        "availability": 2,
        "description": "Workstation admin système avec accès privilégiés"
    },
]
