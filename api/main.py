import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from sqlalchemy import URL, create_engine, text

# Charger le .env situé à la racine du projet.
dossier_projet = Path(__file__).resolve().parent.parent
load_dotenv(dossier_projet / ".env")

# Se connecter à MySQL avec le compte en lecture seule de l’API.
url = URL.create(
    "mysql+pymysql",
    username=os.getenv("WDM_MYSQL_UTILISATEUR"),
    password=os.getenv("WDM_MYSQL_MOT_DE_PASSE"),
    host="localhost",
    port=3306,
    database="wdm_veille_tarifaire",
)
moteur = create_engine(url)

app = FastAPI(title="API de veille tarifaire WDM")

def verifier_cle(x_api_key: str | None = Header(None, alias="X-API-Key")):
    cle_attendue = os.getenv("API_CLE")

    if not cle_attendue or x_api_key != cle_attendue:
        raise HTTPException(status_code=401, detail="Clé API absente ou incorrecte.")

@app.get("/produits", tags=["Catalogue"], dependencies=[Depends(verifier_cle)])
def produits():
    """Renvoie une ligne par référence du catalogue WDM."""
    requete = text("""
        SELECT ean, designation, famille, marque, pays, pmc_ttc, degre, contenance_cl
        FROM produits_wdm
        ORDER BY designation, ean
    """)

    with moteur.connect() as connexion:
        resultat = connexion.execute(requete)
        return [dict(ligne) for ligne in resultat.mappings()]

@app.get("/releves", tags=["Prix"], dependencies=[Depends(verifier_cle)])
def releves():
    """Renvoie les prix observés chez E.Leclerc et Carrefour."""
    requete = text("""
        SELECT id_releve, ean_releve, ean_wdm, enseigne, date_releve, prix_ttc
        FROM releves_prix
        ORDER BY date_releve, enseigne, id_releve
    """)

    with moteur.connect() as connexion:
        resultat = connexion.execute(requete)
        return [dict(ligne) for ligne in resultat.mappings()]

@app.get("/baremes", tags=["Fiscalité"], dependencies=[Depends(verifier_cle)])
def baremes():
    """Renvoie les tarifs annuels en euros par hectolitre d’alcool pur."""
    requete = text("""
        SELECT annee, accises_eur_hl_ap, vignettes_eur_hl_ap, accises_rhum_dom_eur_hl_ap
        FROM baremes_fiscaux
        ORDER BY annee
    """)

    with moteur.connect() as connexion:
        resultat = connexion.execute(requete)
        return [dict(ligne) for ligne in resultat.mappings()]

@app.get("/ipc", tags=["Fiscalité"], dependencies=[Depends(verifier_cle)])
def ipc():
    """Renvoie les indices hors tabac et la variation publiée par l’INSEE."""
    requete = text("""
        SELECT serie, annee_debut, annee_fin, ipc_debut, ipc_fin, variation_pct
        FROM ipc_hors_tabac
        ORDER BY serie, annee_debut, annee_fin
    """)

    with moteur.connect() as connexion:
        resultat = connexion.execute(requete)
        return [dict(ligne) for ligne in resultat.mappings()]