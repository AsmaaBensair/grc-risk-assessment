"""
risk_assessment.py
──────────────────
Phase 1 : Chargement et scoring des actifs et risques
Phase 2 : Génération de la matrice de risques (heatmap)
Phase 3 : Graphiques analytiques (distribution, traitement)
Phase 4 : Export Excel (Asset Register + Risk Register)

ISO 27001:2022 / ISO 27005:2022
"""

import sys
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as mcolors
import numpy as np

# ── Ajout du répertoire courant au path ─────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from data.asset_register import ASSETS
from data.risk_register import RISKS

# ════════════════════════════════════════════════════════════
#  CONSTANTES
# ════════════════════════════════════════════════════════════
LEVEL_COLOR = {
    "Critique": "#E24B4A",
    "Élevé":    "#EF9F27",
    "Moyen":    "#639922",
    "Faible":   "#378ADD",
}

def get_level(score: int) -> str:
    if score >= 16: return "Critique"
    if score >= 9:  return "Élevé"
    if score >= 4:  return "Moyen"
    return "Faible"


# ════════════════════════════════════════════════════════════
#  PHASE 1 – DATAFRAMES
# ════════════════════════════════════════════════════════════
def build_dataframes():
    df_assets = pd.DataFrame(ASSETS)
    df_assets["cia_score"] = (
        df_assets["confidentiality"] +
        df_assets["integrity"] +
        df_assets["availability"]
    )

    df_risks = pd.DataFrame(RISKS)
    df_risks["score"] = df_risks["probability"] * df_risks["impact"]
    df_risks["level"] = df_risks["score"].apply(get_level)
    df_risks = df_risks.sort_values("score", ascending=False).reset_index(drop=True)

    return df_assets, df_risks


# ════════════════════════════════════════════════════════════
#  PHASE 2 – MATRICE DE RISQUES (heatmap 5×5)
# ════════════════════════════════════════════════════════════
def plot_risk_matrix(df_risks: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 7))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#F4F6F8")

    # ── Zones colorées de la matrice ─────────────────────────
    zone_colors = {
        (p, i): (
            "#FCEBEB" if p*i >= 16 else
            "#FAEEDA" if p*i >= 9 else
            "#EAF3DE" if p*i >= 4 else
            "#E6F1FB"
        )
        for p in range(1, 6)
        for i in range(1, 6)
    }
    for (p, i), c in zone_colors.items():
        ax.add_patch(plt.Rectangle(
            (p - 0.5, i - 0.5), 1, 1,
            facecolor=c, edgecolor="#CCCCCC", linewidth=0.5, zorder=0
        ))

    # ── Points des risques (avec jitter si superposition) ────
    plotted = {}
    for _, row in df_risks.iterrows():
        key = (row["probability"], row["impact"])
        offset = plotted.get(key, 0)
        plotted[key] = offset + 1
        jitter_x = offset * 0.18
        ax.scatter(
            row["probability"] + jitter_x, row["impact"],
            s=220,
            color=LEVEL_COLOR[row["level"]],
            edgecolors="white", linewidths=1.5,
            zorder=3
        )
        ax.annotate(
            row["id"],
            (row["probability"] + jitter_x, row["impact"]),
            textcoords="offset points", xytext=(0, -5),
            ha="center", va="top",
            fontsize=7, fontweight="bold", color="white", zorder=4
        )

    # ── Axes & labels ─────────────────────────────────────────
    ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5)
    ax.set_xticks(range(1, 6))
    ax.set_yticks(range(1, 6))
    ax.set_xticklabels(["1\nTrès faible", "2\nFaible", "3\nMoyenne",
                         "4\nÉlevée", "5\nTrès élevée"], fontsize=8)
    ax.set_yticklabels(["1\nNégligeable", "2\nMineur", "3\nModéré",
                         "4\nMajeur", "5\nCatastrophique"], fontsize=8)
    ax.set_xlabel("Probabilité →", fontsize=11, labelpad=8)
    ax.set_ylabel("Impact →", fontsize=11, labelpad=8)
    ax.set_title("Matrice des Risques – ISO 27005:2022\nPME fictive – Périmètre SI",
                 fontsize=13, fontweight="bold", pad=12)

    # ── Légende ───────────────────────────────────────────────
    patches = [mpatches.Patch(color=v, label=k) for k, v in LEVEL_COLOR.items()]
    ax.legend(handles=patches, loc="lower right", fontsize=9,
              framealpha=0.9, edgecolor="#CCCCCC")

    # ── Grille ────────────────────────────────────────────────
    ax.grid(True, which="major", linestyle="--", linewidth=0.4,
            color="#AAAAAA", zorder=1)

    plt.tight_layout()
    path = "assets/risk_matrix.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ Matrice sauvegardée → {path}")
    return path


# ════════════════════════════════════════════════════════════
#  PHASE 3 – GRAPHIQUES ANALYTIQUES
# ════════════════════════════════════════════════════════════
def plot_analytics(df_risks: pd.DataFrame):
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.patch.set_facecolor("#FAFAFA")
    fig.suptitle("Analyse des Risques – Tableaux de bord GRC",
                 fontsize=14, fontweight="bold", y=1.02)

    # ── 1. Distribution par niveau ────────────────────────────
    ax = axes[0]
    counts = df_risks["level"].value_counts()
    ordered = ["Critique","Élevé","Moyen","Faible"]
    vals  = [counts.get(l, 0) for l in ordered]
    colors_list = [LEVEL_COLOR[l] for l in ordered]
    bars = ax.bar(ordered, vals, color=colors_list, edgecolor="white",
                  linewidth=1.5, width=0.55)
    for bar, v in zip(bars, vals):
        if v:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                    str(v), ha="center", va="bottom", fontweight="bold", fontsize=12)
    ax.set_title("Distribution par niveau", fontsize=11, fontweight="bold")
    ax.set_ylabel("Nombre de risques")
    ax.set_facecolor("#F4F6F8")
    ax.spines[["top","right"]].set_visible(False)
    ax.set_ylim(0, max(vals) + 1.5)

    # ── 2. Traitement des risques (camembert) ─────────────────
    ax = axes[1]
    treatment_colors = {
        "Réduire":    "#378ADD",
        "Transférer": "#EF9F27",
        "Accepter":   "#639922",
        "Éviter":     "#E24B4A",
    }
    tc = df_risks["treatment"].value_counts()
    wedge_colors = [treatment_colors.get(t, "#AAAAAA") for t in tc.index]
    wedges, texts, autotexts = ax.pie(
        tc.values,
        labels=tc.index,
        colors=wedge_colors,
        autopct="%1.0f%%",
        startangle=90,
        pctdistance=0.75,
        wedgeprops=dict(edgecolor="white", linewidth=2)
    )
    for t in texts:    t.set_fontsize(10)
    for t in autotexts: t.set_fontsize(9); t.set_fontweight("bold")
    ax.set_title("Options de traitement", fontsize=11, fontweight="bold")

    # ── 3. Score par actif (horizontal bar) ───────────────────
    ax = axes[2]
    asset_risk = (
        df_risks.groupby("asset")["score"]
        .max()
        .sort_values()
    )
    bar_colors = [LEVEL_COLOR[get_level(s)] for s in asset_risk.values]
    hbars = ax.barh(asset_risk.index, asset_risk.values,
                    color=bar_colors, edgecolor="white", linewidth=1.2, height=0.55)
    for bar, v in zip(hbars, asset_risk.values):
        ax.text(v + 0.1, bar.get_y() + bar.get_height()/2,
                str(v), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Score max par actif", fontsize=11, fontweight="bold")
    ax.set_xlabel("Score de risque (P × I)")
    ax.set_facecolor("#F4F6F8")
    ax.spines[["top","right"]].set_visible(False)
    ax.set_xlim(0, 27)

    plt.tight_layout()
    path = "assets/analytics.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ Analytics sauvegardés → {path}")
    return path


# ════════════════════════════════════════════════════════════
#  PHASE 4 – EXPORT EXCEL
# ════════════════════════════════════════════════════════════
def export_excel(df_assets: pd.DataFrame, df_risks: pd.DataFrame):
    path = "data/risk_register.xlsx"

    LEVEL_HEX = {
        "Critique": "E24B4A",
        "Élevé":    "EF9F27",
        "Moyen":    "639922",
        "Faible":   "378ADD",
    }

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # ── Feuille 1 : Asset Register ─────────────────────────
        cols_assets = ["id","name","type","owner",
                        "confidentiality","integrity","availability","cia_score","description"]
        df_assets[cols_assets].to_excel(writer, sheet_name="Asset Register", index=False)

        ws = writer.sheets["Asset Register"]
        from openpyxl.styles import PatternFill, Font, Alignment
        header_fill = PatternFill("solid", fgColor="1A1A2E")
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = Font(bold=True, color="00B4D8")
            cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions["B"].width = 28
        ws.column_dimensions["H"].width = 14

        # ── Feuille 2 : Risk Register ──────────────────────────
        cols_risks = ["id","asset","threat","vulnerability",
                       "probability","impact","score","level",
                       "treatment","control_id","control_name","owner","deadline"]
        df_risks[cols_risks].to_excel(writer, sheet_name="Risk Register", index=False)

        ws2 = writer.sheets["Risk Register"]
        for cell in ws2[1]:
            cell.fill = header_fill
            cell.font = Font(bold=True, color="00B4D8")
            cell.alignment = Alignment(horizontal="center")

        from openpyxl.styles import PatternFill
        for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
            level_cell = row[7]   # colonne "level"
            score_cell = row[6]   # colonne "score"
            level = level_cell.value
            if level in LEVEL_HEX:
                fill = PatternFill("solid", fgColor=LEVEL_HEX[level])
                level_cell.fill = fill
                score_cell.fill = fill
                level_cell.font = Font(bold=True, color="FFFFFF")
                score_cell.font = Font(bold=True, color="FFFFFF")

        for col in ws2.columns:
            ws2.column_dimensions[col[0].column_letter].width = 18
        ws2.column_dimensions["C"].width = 26
        ws2.column_dimensions["D"].width = 32

        # ── Feuille 3 : SoA simplifié ──────────────────────────
        soa_data = df_risks[["control_id","control_name","control_desc",
                               "treatment","owner","deadline"]].drop_duplicates("control_id")
        soa_data = soa_data.copy()
        soa_data["applicable"] = "Oui"
        soa_data["statut"] = "Planifié"
        soa_data.to_excel(writer, sheet_name="SoA", index=False)

        ws3 = writer.sheets["SoA"]
        for cell in ws3[1]:
            cell.fill = header_fill
            cell.font = Font(bold=True, color="00B4D8")
        ws3.column_dimensions["B"].width = 30
        ws3.column_dimensions["C"].width = 50

    print(f"  ✓ Excel exporté → {path}")
    return path


# ════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════
def main():
    print("\n" + "="*55)
    print("  ISO 27001 Risk Assessment Tool – v1.0")
    print("  PME fictive – Périmètre SI complet")
    print("="*55)

    print("\n[1/4] Chargement des données...")
    df_assets, df_risks = build_dataframes()
    print(f"  ✓ {len(df_assets)} actifs chargés")
    print(f"  ✓ {len(df_risks)} risques identifiés")

    print("\n[2/4] Génération de la matrice de risques...")
    plot_risk_matrix(df_risks)

    print("\n[3/4] Génération des graphiques analytiques...")
    plot_analytics(df_risks)

    print("\n[4/4] Export Excel (Asset Register + Risk Register + SoA)...")
    export_excel(df_assets, df_risks)

    # ── Résumé console ────────────────────────────────────────
    print("\n" + "─"*55)
    print("  RÉSUMÉ DES RISQUES")
    print("─"*55)
    summary = df_risks.groupby("level")["id"].count().reindex(
        ["Critique","Élevé","Moyen","Faible"], fill_value=0
    )
    icons = {"Critique":"🔴","Élevé":"🟠","Moyen":"🟢","Faible":"🔵"}
    for level, count in summary.items():
        print(f"  {icons[level]} {level:10s} : {count} risque(s)")

    print(f"\n  Score moyen    : {df_risks['score'].mean():.1f} / 25")
    print(f"  Score max      : {df_risks['score'].max()} ({df_risks.loc[df_risks['score'].idxmax(),'threat']})")
    print(f"  Risques > 9    : {(df_risks['score'] >= 9).sum()} (nécessitent traitement prioritaire)")

    print("\n✅ Analyse terminée. Fichiers générés :")
    print("   assets/risk_matrix.png")
    print("   assets/analytics.png")
    print("   data/risk_register.xlsx")
    print("─"*55 + "\n")


if __name__ == "__main__":
    main()
