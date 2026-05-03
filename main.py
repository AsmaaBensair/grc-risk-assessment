"""
main.py – Point d'entrée unique
Lance tout le pipeline GRC en une seule commande :
  python main.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from risk_assessment import main as run_assessment
from report_generator import generate_pdf

if __name__ == "__main__":
    print("\n" + "█"*55)
    print("  GRC RISK ASSESSMENT TOOL – ISO 27001:2022")
    print("█"*55)

    # Étape 1 : analyse + graphiques + Excel
    run_assessment()

    # Étape 2 : rapport PDF
    generate_pdf()

    print("\n" + "="*55)
    print("  PIPELINE TERMINÉ – TOUS LES FICHIERS GÉNÉRÉS")
    print("="*55)
    print("  📊  assets/risk_matrix.png")
    print("  📈  assets/analytics.png")
    print("  📋  data/risk_register.xlsx")
    print("  📄  reports/risk_assessment_report.pdf")
    print("="*55 + "\n")
