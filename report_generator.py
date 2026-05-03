"""
report_generator.py
────────────────────
Génère un rapport PDF professionnel ISO 27001 Risk Assessment
avec couverture, résumé exécutif, tableaux et graphiques.

Dépendances : reportlab, pillow
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, HRFlowable, KeepTogether
)
from reportlab.platypus import ListItem, ListFlowable
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics import renderPDF

from data.asset_register import ASSETS
from data.risk_register import RISKS

# ════════════════════════════════════════════════════════════
#  PALETTE COULEURS
# ════════════════════════════════════════════════════════════
DARK    = colors.HexColor("#1A1A2E")
ACCENT  = colors.HexColor("#00B4D8")
WHITE   = colors.white
GRAY    = colors.HexColor("#F4F6F8")
GRAY2   = colors.HexColor("#E0E4E8")
TEXT    = colors.HexColor("#2C2C2C")
MUTED   = colors.HexColor("#666666")

LEVEL_COLORS = {
    "Critique": colors.HexColor("#E24B4A"),
    "Élevé":    colors.HexColor("#EF9F27"),
    "Moyen":    colors.HexColor("#639922"),
    "Faible":   colors.HexColor("#378ADD"),
}

W, H = A4  # 595 × 842 pts


# ════════════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════════════
def get_level(score):
    if score >= 16: return "Critique"
    if score >= 9:  return "Élevé"
    if score >= 4:  return "Moyen"
    return "Faible"

def build_dfs():
    df_a = pd.DataFrame(ASSETS)
    df_a["cia_score"] = df_a[["confidentiality","integrity","availability"]].sum(axis=1)
    df_r = pd.DataFrame(RISKS)
    df_r["score"] = df_r["probability"] * df_r["impact"]
    df_r["level"] = df_r["score"].apply(get_level)
    df_r = df_r.sort_values("score", ascending=False).reset_index(drop=True)
    return df_a, df_r


# ════════════════════════════════════════════════════════════
#  STYLES
# ════════════════════════════════════════════════════════════
def make_styles():
    base = getSampleStyleSheet()
    styles = {}

    styles["cover_title"] = ParagraphStyle(
        "cover_title", fontName="Helvetica-Bold",
        fontSize=28, textColor=WHITE, alignment=TA_CENTER, leading=36
    )
    styles["cover_sub"] = ParagraphStyle(
        "cover_sub", fontName="Helvetica",
        fontSize=13, textColor=ACCENT, alignment=TA_CENTER, leading=20
    )
    styles["cover_meta"] = ParagraphStyle(
        "cover_meta", fontName="Helvetica",
        fontSize=10, textColor=GRAY2, alignment=TA_CENTER, leading=16
    )
    styles["h1"] = ParagraphStyle(
        "h1", fontName="Helvetica-Bold",
        fontSize=16, textColor=DARK, spaceBefore=14, spaceAfter=4
    )
    styles["h2"] = ParagraphStyle(
        "h2", fontName="Helvetica-Bold",
        fontSize=12, textColor=ACCENT, spaceBefore=10, spaceAfter=3
    )
    styles["body"] = ParagraphStyle(
        "body", fontName="Helvetica",
        fontSize=9, textColor=TEXT, leading=13, spaceAfter=4
    )
    styles["small"] = ParagraphStyle(
        "small", fontName="Helvetica",
        fontSize=8, textColor=MUTED, leading=11
    )
    styles["bold_body"] = ParagraphStyle(
        "bold_body", fontName="Helvetica-Bold",
        fontSize=9, textColor=TEXT
    )
    styles["caption"] = ParagraphStyle(
        "caption", fontName="Helvetica-Oblique",
        fontSize=8, textColor=MUTED, alignment=TA_CENTER, spaceBefore=2
    )
    return styles


# ════════════════════════════════════════════════════════════
#  PAGE HEADER / FOOTER
# ════════════════════════════════════════════════════════════
def header_footer(canvas, doc):
    canvas.saveState()

    # ── Header (sauf page 1) ──────────────────────────────────
    if doc.page > 1:
        canvas.setFillColor(DARK)
        canvas.rect(0, H - 1.2*cm, W, 1.2*cm, fill=1, stroke=0)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(ACCENT)
        canvas.drawString(1.5*cm, H - 0.85*cm, "ISO 27001 Risk Assessment Report")
        canvas.setFillColor(GRAY2)
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(W - 1.5*cm, H - 0.85*cm, "CONFIDENTIEL – Usage interne")

    # ── Footer ────────────────────────────────────────────────
    canvas.setFillColor(DARK)
    canvas.rect(0, 0, W, 0.9*cm, fill=1, stroke=0)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.5*cm, 0.32*cm,
        f"Généré le {date.today().strftime('%d/%m/%Y')} · GRC Risk Assessment Tool v1.0")
    canvas.setFillColor(ACCENT)
    canvas.drawRightString(W - 1.5*cm, 0.32*cm, f"Page {doc.page}")

    canvas.restoreState()


# ════════════════════════════════════════════════════════════
#  CONSTRUIRE LE CONTENU
# ════════════════════════════════════════════════════════════
def build_story(styles, df_assets, df_risks):
    story = []
    S = styles
    P = Paragraph
    SP = Spacer

    # ── PAGE DE COUVERTURE ────────────────────────────────────
    story.append(SP(1, 3.5*cm))

    # Bloc titre fond sombre (simulé avec table)
    title_data = [[
        P("RAPPORT D'ÉVALUATION DES RISQUES", S["cover_title"])
    ]]
    title_table = Table(title_data, colWidths=[W - 4*cm])
    title_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), DARK),
        ("TOPPADDING",    (0,0), (-1,-1), 24),
        ("BOTTOMPADDING", (0,0), (-1,-1), 24),
        ("LEFTPADDING",   (0,0), (-1,-1), 20),
        ("RIGHTPADDING",  (0,0), (-1,-1), 20),
    ]))
    story.append(title_table)
    story.append(SP(1, 0.5*cm))

    story.append(P("ISO 27001:2022 / ISO 27005:2022", S["cover_sub"]))
    story.append(SP(1, 1*cm))
    story.append(P("PME fictive – Périmètre Système d'Information complet", S["cover_meta"]))
    story.append(P(f"Date : {date.today().strftime('%B %Y')}", S["cover_meta"]))
    story.append(P("Version : 1.0 · Classification : CONFIDENTIEL", S["cover_meta"]))
    story.append(SP(1, 2*cm))

    # Métriques clés sur la couverture
    n_critique = (df_risks["level"] == "Critique").sum()
    n_eleve    = (df_risks["level"] == "Élevé").sum()
    n_total    = len(df_risks)
    score_moy  = df_risks["score"].mean()

    kpi_data = [
        [
            P(f"<b>{n_total}</b><br/><font size=8>Risques identifiés</font>", S["cover_sub"]),
            P(f"<b>{n_critique}</b><br/><font size=8>Critiques</font>", S["cover_sub"]),
            P(f"<b>{n_eleve}</b><br/><font size=8>Élevés</font>", S["cover_sub"]),
            P(f"<b>{score_moy:.1f}/25</b><br/><font size=8>Score moyen</font>", S["cover_sub"]),
        ]
    ]
    kpi_table = Table(kpi_data, colWidths=[(W-4*cm)/4]*4)
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), DARK),
        ("TOPPADDING",    (0,0), (-1,-1), 14),
        ("BOTTOMPADDING", (0,0), (-1,-1), 14),
        ("LINEAFTER",     (0,0), (2,0),   0.5, ACCENT),
    ]))
    story.append(kpi_table)
    story.append(PageBreak())

    # ── RÉSUMÉ EXÉCUTIF ───────────────────────────────────────
    story.append(P("1. Résumé Exécutif", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))

    story.append(P(
        "Cette évaluation des risques a été réalisée conformément aux exigences de la norme "
        "<b>ISO 27001:2022 (§6.1.2)</b> et à la méthodologie <b>ISO 27005:2022</b>. "
        "Elle couvre l'ensemble du périmètre du Système d'Information d'une PME fictive, "
        "comprenant 7 actifs critiques et 10 scénarios de risque identifiés.",
        S["body"]
    ))
    story.append(SP(1, 0.3*cm))
    story.append(P(
        "L'analyse révèle un niveau de risque global <b>élevé</b>, avec "
        f"{n_critique} risque(s) critique(s) et {n_eleve} risque(s) élevé(s) nécessitant "
        "un traitement prioritaire. Le risque principal identifié est une attaque par "
        "<b>ransomware</b> sur le serveur web (score 20/25), en raison de l'absence "
        "de sauvegarde hors-site.",
        S["body"]
    ))

    story.append(SP(1, 0.5*cm))
    story.append(P("Risques prioritaires (score ≥ 16)", S["h2"]))

    top = df_risks[df_risks["score"] >= 16][["id","asset","threat","score","treatment","deadline"]]
    top_data = [["ID","Actif","Menace","Score","Traitement","Échéance"]]
    for _, r in top.iterrows():
        top_data.append([r["id"], r["asset"], r["threat"],
                          str(r["score"]), r["treatment"], r["deadline"]])

    top_table = Table(top_data, colWidths=[1*cm, 3.5*cm, 4.5*cm, 1.5*cm, 2.5*cm, 2.5*cm])
    top_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), DARK),
        ("TEXTCOLOR",    (0,0), (-1,0), ACCENT),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 8),
        ("ALIGN",        (0,0), (-1,-1), "CENTER"),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [WHITE, GRAY]),
        ("BACKGROUND",   (3,1), (3,-1), LEVEL_COLORS["Critique"]),
        ("TEXTCOLOR",    (3,1), (3,-1), WHITE),
        ("FONTNAME",     (3,1), (3,-1), "Helvetica-Bold"),
        ("BOX",          (0,0), (-1,-1), 0.5, GRAY2),
        ("INNERGRID",    (0,0), (-1,-1), 0.3, GRAY2),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(top_table)
    story.append(PageBreak())

    # ── REGISTRE DES ACTIFS ───────────────────────────────────
    story.append(P("2. Registre des Actifs (Asset Register)", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))
    story.append(P(
        "Identification et classification des actifs informationnels selon les critères "
        "de Confidentialité (C), Intégrité (I) et Disponibilité (D) — échelle 1 à 3.",
        S["body"]
    ))
    story.append(SP(1, 0.3*cm))

    asset_data = [["ID","Actif","Type","Propriétaire","C","I","D","Score CIA"]]
    for a in ASSETS:
        cia = a["confidentiality"] + a["integrity"] + a["availability"]
        asset_data.append([
            a["id"], a["name"], a["type"], a["owner"],
            str(a["confidentiality"]), str(a["integrity"]),
            str(a["availability"]), str(cia)
        ])

    cia_max = max(
        a["confidentiality"]+a["integrity"]+a["availability"]
        for a in ASSETS
    )

    asset_table = Table(
        asset_data,
        colWidths=[1*cm, 5*cm, 2.2*cm, 2.2*cm, 0.8*cm, 0.8*cm, 0.8*cm, 2*cm]
    )

    # Colorier colonne CIA score
    ts = [
        ("BACKGROUND",    (0,0), (-1,0), DARK),
        ("TEXTCOLOR",     (0,0), (-1,0), ACCENT),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 8),
        ("ALIGN",         (2,0), (-1,-1), "CENTER"),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, GRAY]),
        ("BOX",           (0,0), (-1,-1), 0.5, GRAY2),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, GRAY2),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    for i, a in enumerate(ASSETS, start=1):
        cia = a["confidentiality"] + a["integrity"] + a["availability"]
        if cia == cia_max:
            ts.append(("BACKGROUND", (7,i), (7,i), LEVEL_COLORS["Critique"]))
            ts.append(("TEXTCOLOR",  (7,i), (7,i), WHITE))
            ts.append(("FONTNAME",   (7,i), (7,i), "Helvetica-Bold"))
        elif cia >= 7:
            ts.append(("BACKGROUND", (7,i), (7,i), LEVEL_COLORS["Élevé"]))
            ts.append(("TEXTCOLOR",  (7,i), (7,i), WHITE))

    asset_table.setStyle(TableStyle(ts))
    story.append(asset_table)
    story.append(PageBreak())

    # ── REGISTRE DES RISQUES ──────────────────────────────────
    story.append(P("3. Registre des Risques (Risk Register)", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))
    story.append(P(
        "Analyse des risques par scénario : probabilité, impact, score et niveau "
        "selon la formule <b>Score = Probabilité × Impact</b> (ISO 27005).",
        S["body"]
    ))
    story.append(SP(1, 0.3*cm))

    risk_data = [["ID","Actif","Menace","P","I","Score","Niveau","Contrôle ISO"]]
    for _, r in df_risks.iterrows():
        risk_data.append([
            r["id"], r["asset"],
            Paragraph(r["threat"], S["small"]),
            str(r["probability"]), str(r["impact"]), str(r["score"]),
            r["level"], r["control_id"]
        ])

    risk_table = Table(
        risk_data,
        colWidths=[0.9*cm, 3.2*cm, 4.2*cm, 0.7*cm, 0.7*cm, 1.3*cm, 1.8*cm, 2.2*cm]
    )

    rts = [
        ("BACKGROUND",    (0,0), (-1,0), DARK),
        ("TEXTCOLOR",     (0,0), (-1,0), ACCENT),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 8),
        ("ALIGN",         (3,0), (6,-1), "CENTER"),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, GRAY]),
        ("BOX",           (0,0), (-1,-1), 0.5, GRAY2),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, GRAY2),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    for i, (_, r) in enumerate(df_risks.iterrows(), start=1):
        c = LEVEL_COLORS.get(r["level"], GRAY)
        rts += [
            ("BACKGROUND", (5,i), (6,i), c),
            ("TEXTCOLOR",  (5,i), (6,i), WHITE),
            ("FONTNAME",   (5,i), (6,i), "Helvetica-Bold"),
        ]

    risk_table.setStyle(TableStyle(rts))
    story.append(risk_table)
    story.append(PageBreak())

    # ── MATRICE VISUELLE ──────────────────────────────────────
    story.append(P("4. Matrice des Risques", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))

    if os.path.exists("assets/risk_matrix.png"):
        story.append(Image("assets/risk_matrix.png", width=13*cm, height=11*cm))
        story.append(P("Figure 1 – Matrice de risques ISO 27005 (Probabilité × Impact)", S["caption"]))
    story.append(SP(1, 0.5*cm))
    if os.path.exists("assets/analytics.png"):
        story.append(Image("assets/analytics.png", width=16*cm, height=5.5*cm))
        story.append(P("Figure 2 – Tableaux de bord : distribution, traitement et scores par actif", S["caption"]))
    story.append(PageBreak())

    # ── PLAN DE TRAITEMENT ────────────────────────────────────
    story.append(P("5. Plan de Traitement des Risques (RTP)", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))
    story.append(P(
        "Pour chaque risque identifié, une option de traitement est choisie "
        "(Réduire / Accepter / Transférer / Éviter) et mappée sur un contrôle "
        "de l'<b>Annexe A ISO 27001:2022</b>.",
        S["body"]
    ))
    story.append(SP(1, 0.3*cm))

    for _, r in df_risks.iterrows():
        color = LEVEL_COLORS.get(r["level"], GRAY)
        block_data = [[
            P(f"<b>{r['id']}</b> – {r['asset']}", S["bold_body"]),
            P(f"<b>{r['level']}</b>  ·  Score {r['score']}/25", S["bold_body"]),
        ]]
        block_table = Table(block_data, colWidths=[9*cm, 6*cm])
        block_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), color),
            ("TEXTCOLOR",     (0,0), (-1,-1), WHITE),
            ("TOPPADDING",    (0,0), (-1,-1), 6),
            ("BOTTOMPADDING", (0,0), (-1,-1), 6),
            ("LEFTPADDING",   (0,0), (0,-1),  8),
            ("ALIGN",         (1,0), (1,-1),  "RIGHT"),
            ("RIGHTPADDING",  (1,0), (1,-1),  8),
        ]))

        detail_data = [
            [P("<b>Menace :</b>",        S["small"]), P(r["threat"],        S["small"])],
            [P("<b>Vulnérabilité :</b>",  S["small"]), P(r["vulnerability"],  S["small"])],
            [P("<b>Traitement :</b>",     S["small"]), P(r["treatment"],      S["small"])],
            [P("<b>Contrôle ISO :</b>",   S["small"]), P(f"{r['control_id']} – {r['control_name']}", S["small"])],
            [P("<b>Action :</b>",         S["small"]), P(r["control_desc"],   S["small"])],
            [P("<b>MITRE ATT&amp;CK :</b>", S["small"]), P(r["mitre"],       S["small"])],
            [P("<b>Responsable :</b>",    S["small"]), P(r["owner"],          S["small"])],
            [P("<b>Échéance :</b>",       S["small"]), P(str(r["deadline"]), S["small"])],
        ]
        detail_table = Table(detail_data, colWidths=[2.8*cm, 12.2*cm])
        detail_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), GRAY),
            ("TOPPADDING",    (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ("LEFTPADDING",   (0,0), (0,-1),  8),
            ("LEFTPADDING",   (1,0), (1,-1),  4),
            ("ALIGN",         (0,0), (0,-1),  "RIGHT"),
            ("BOX",           (0,0), (-1,-1), 0.3, GRAY2),
            ("INNERGRID",     (0,0), (-1,-1), 0.2, GRAY2),
        ]))

        story.append(KeepTogether([block_table, detail_table, SP(1, 0.35*cm)]))

    story.append(PageBreak())

    # ── SoA SIMPLIFIÉ ─────────────────────────────────────────
    story.append(P("6. Statement of Applicability (SoA) – Simplifié", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))
    story.append(P(
        "Tableau des contrôles sélectionnés de l'Annexe A ISO 27001:2022 "
        "applicables au périmètre de cette évaluation.",
        S["body"]
    ))
    story.append(SP(1, 0.3*cm))

    soa_seen = set()
    soa_rows = [["Contrôle","Intitulé","Applicable","Statut","Responsable"]]
    for _, r in df_risks.iterrows():
        if r["control_id"] not in soa_seen:
            soa_seen.add(r["control_id"])
            soa_rows.append([
                r["control_id"],
                Paragraph(r["control_name"], S["small"]),
                "Oui",
                "Planifié",
                r["owner"]
            ])

    soa_table = Table(
        soa_rows,
        colWidths=[1.5*cm, 5*cm, 1.8*cm, 2*cm, 4.7*cm]
    )
    soa_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), DARK),
        ("TEXTCOLOR",     (0,0), (-1,0), ACCENT),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 8),
        ("ALIGN",         (2,0), (3,-1), "CENTER"),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, GRAY]),
        ("BACKGROUND",    (2,1), (2,-1), colors.HexColor("#EAF3DE")),
        ("TEXTCOLOR",     (2,1), (2,-1), colors.HexColor("#27500A")),
        ("FONTNAME",      (2,1), (2,-1), "Helvetica-Bold"),
        ("BOX",           (0,0), (-1,-1), 0.5, GRAY2),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, GRAY2),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(soa_table)
    story.append(SP(1, 0.6*cm))

    # ── CONCLUSION ────────────────────────────────────────────
    story.append(P("7. Conclusion et Recommandations", S["h1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))

    reco_items = [
        ("<b>Priorité immédiate :</b> Déployer MFA sur le VPN et mettre en place "
         "une sauvegarde hors-site chiffrée (règle 3-2-1) — risques critiques R01, R03."),
        ("<b>Court terme (< 30 jours) :</b> Auditer et corriger les inputs de l'application web "
         "(SQL injection), implémenter une politique de mots de passe forts."),
        ("<b>Moyen terme (< 90 jours) :</b> Lancer une campagne de sensibilisation phishing, "
         "déployer SIEM (Wazuh) pour la journalisation centralisée."),
        ("<b>Continu :</b> Revue trimestrielle des règles firewall, revue annuelle du Risk Register."),
    ]
    for item in reco_items:
        story.append(P(f"• {item}", S["body"]))
        story.append(SP(1, 0.15*cm))

    story.append(SP(1, 0.8*cm))
    sign_data = [[
        P("Rédigé par", S["small"]),
        P("Approuvé par", S["small"]),
        P("Date", S["small"]),
    ],[
        P("<b>Asmaa Bensair</b><br/>Ingénieure Cybersécurité", S["body"]),
        P("<b>RSSI / Direction</b>", S["body"]),
        P(f"<b>{date.today().strftime('%d/%m/%Y')}</b>", S["body"]),
    ]]
    sign_table = Table(sign_data, colWidths=[W/3 - 2*cm]*3)
    sign_table.setStyle(TableStyle([
        ("BOX",           (0,0), (-1,-1), 0.5, GRAY2),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, GRAY2),
        ("BACKGROUND",    (0,0), (-1,0), GRAY),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
    ]))
    story.append(sign_table)

    return story


# ════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════
def generate_pdf(output_path="reports/risk_assessment_report.pdf"):
    print("\n[PDF] Génération du rapport en cours...")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df_assets, df_risks = build_dfs()
    styles = make_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=1.5*cm,
        rightMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.2*cm,
        title="ISO 27001 Risk Assessment Report",
        author="Asmaa Bensair",
        subject="GRC – Évaluation des risques",
    )

    story = build_story(styles, df_assets, df_risks)
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

    print(f"  ✓ Rapport PDF généré → {output_path}")
    return output_path


if __name__ == "__main__":
    generate_pdf()
