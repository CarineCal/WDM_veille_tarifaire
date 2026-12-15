from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup


# Télécharger la page INSEE et vérifier la réponse.
url = "https://www.insee.fr/fr/statistiques/8726461?lang=fr"
entetes = {"User-Agent": "FormationDataSuits/1.0 (projet de formation)"}

page = requests.get(url, headers=entetes, timeout=20)
print("Statut HTTP INSEE :", page.status_code)
page.raise_for_status()

soup = BeautifulSoup(page.content, "html.parser")

# Repérer le tableau grâce au titre d’une de ses sections.
repere = soup.find("th", string="a) Ensemble des ménages")
if repere is None:
    raise ValueError("Tableau de l’IPC introuvable.")

tableau = repere.find_parent("table")

# Récupérer toutes les lignes du tableau.
lignes = []
for ligne in tableau.find_all("tr"):
    cases = ligne.find_all(["th", "td"])
    lignes.append([case.get_text(" ", strip=True) for case in cases])

ipc_brut = pd.DataFrame(lignes)

# Partir du dossier scripts/ et remonter à la racine du projet.
dossier_projet = Path(__file__).resolve().parent.parent
dossier_brut = dossier_projet / "data" / "raw"
dossier_brut.mkdir(parents=True, exist_ok=True)

# Enregistrer le tableau brut avec le format attendu par le notebook de nettoyage.
fichier_csv = dossier_brut / "ipc_insee_tableau_brut.csv"
ipc_brut.to_csv(fichier_csv, index=False, header=False, encoding="utf-8")

# Vérifier le volume et afficher les premières lignes.
print("Dimensions du tableau :", ipc_brut.shape)
print("Fichier enregistré :", fichier_csv)
print(ipc_brut.head(10))