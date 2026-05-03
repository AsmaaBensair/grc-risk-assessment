# 🛡️ ISO 27001 Risk Assessment Tool

> **Mini-projet GRC** réalisé en une journée · ISO 27001:2022 · ISO 27005:2022

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![ISO 27001](https://img.shields.io/badge/ISO-27001%3A2022-red)](https://www.iso.org/standard/27001)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 📋 Présentation

Outil d'évaluation des risques informatiques conforme aux normes **ISO 27001:2022** et **ISO 27005:2022**.  
Développé dans le cadre d'un projet GRC (Gouvernance, Risques, Conformité) en cybersécurité.

**Périmètre simulé** : SI d'une PME fictive (serveur web, BDD, VPN, messagerie, firewall).

---

## 🎯 Fonctionnalités

| Module | Description |
|--------|-------------|
| `risk_assessment.py` | Calcul des scores de risque (P × I), génération des graphiques |
| `report_generator.py` | Rapport PDF professionnel multi-pages avec ReportLab |
| `data/asset_register.py` | Registre des actifs avec classification CIA |
| `data/risk_register.py` | 10 scénarios de risque avec mapping MITRE ATT&CK |

**Livrables générés automatiquement :**
- 📊 Matrice de risques 5×5 (heatmap PNG)
- 📈 Dashboard analytique (distribution, traitement, scores par actif)
- 📋 Excel : Asset Register + Risk Register + SoA (Statement of Applicability)
- 📄 Rapport PDF complet (couverture, résumé exécutif, tableaux, RTP, SoA)

---

## 🚀 Installation & Lancement

```bash
# 1. Cloner le repo
git clone https://github.com/AsmaaBensair/grc-risk-assessment.git
cd grc-risk-assessment

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer le pipeline complet
python main.py
```

---

## 📁 Structure du projet

```
grc-risk-assessment/
├── main.py                    ← Point d'entrée (lance tout)
├── risk_assessment.py         ← Analyse + graphiques + Excel
├── report_generator.py        ← Génération rapport PDF
├── requirements.txt
├── data/
│   ├── asset_register.py      ← 7 actifs (classification CIA)
│   ├── risk_register.py       ← 10 risques (MITRE ATT&CK)
│   └── risk_register.xlsx     ← Export Excel (généré)
├── assets/
│   ├── risk_matrix.png        ← Matrice 5×5 (générée)
│   └── analytics.png          ← Dashboard (généré)
└── reports/
    └── risk_assessment_report.pdf  ← Rapport final (généré)
```

---

## 📊 Résultats de l'analyse

| Niveau | Nombre | Exemple |
|--------|--------|---------|
| 🔴 Critique | 2 | Ransomware (score 20/25) |
| 🟠 Élevé    | 7 | SQL Injection, MFA absent |
| 🟢 Moyen    | 1 | DDoS |
| 🔵 Faible   | 0 | — |

**Score moyen global : 12.7 / 25**

---

## 🔗 Référentiels utilisés

- **ISO 27001:2022** – Système de Management de la Sécurité de l'Information
- **ISO 27005:2022** – Gestion des risques liés à la sécurité de l'information
- **MITRE ATT&CK** – Mapping des menaces cyber
- **RGPD** – Prise en compte des données personnelles (A02 – BDD clients)

---

## 🛠️ Stack technique

`Python 3.10+` · `pandas` · `matplotlib` · `ReportLab` · `openpyxl`

---

## 👤 Auteur

**Asmaa Bensair** – Ingénieure Cybersécurité  
[LinkedIn](https://linkedin.com/in/asmaa-bensair) · [GitHub](https://github.com/AsmaaBensair)
