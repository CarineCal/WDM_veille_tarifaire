"""Prépare les quatre tables WDM à partir des fichiers bruts."""

import json
import logging
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup


dossier_projet = Path(__file__).resolve().parent.parent
dossier_brut = dossier_projet / "data" / "raw"
dossier_traite = dossier_projet / "data" / "processed"
journal = logging.getLogger("wdm_pipeline")


def preparer_catalogue():
    wdm = pd.read_excel(dossier_brut / "BASE DE DONNEES OFF TRADE PRODUITS 2026.xlsx")
    wdm = wdm.rename(columns={"Marque \nCommerciale": "Marque Commerciale"})
    journal.info("Catalogue brut : %s lignes", len(wdm))
    wdm["EAN"] = wdm["EAN"].astype("string")
    wdm["FAMILLE"] = wdm["FAMILLE"].astype("category")

    # Filtrer le catalogue et retirer les deux lignes ajoutées pour l’exercice.
    wdm_filtre = wdm[wdm["FAMILLE"].isin(["WHISKIES", "RHUMS"])].copy()
    references_a_exclure = ["WHFDD1040", "WHTOG1389"]
    wdm_nettoye = wdm_filtre[~wdm_filtre["Racine Article"].isin(references_a_exclure)].copy()
    journal.info("Catalogue filtré : %s lignes, %s lignes de test retirées",
                 len(wdm_filtre), len(wdm_filtre) - len(wdm_nettoye))

    wdm_nettoye.loc[wdm_nettoye["Racine Article"] == "RHBMA0168", "EAN"] = "0088004022570"
    wdm_nettoye.loc[wdm_nettoye["Racine Article"] == "WHCED0007", "EAN"] = "0859824001010"
    wdm_nettoye.loc[wdm_nettoye["Racine Article"] == "WHCED0012", "EAN"] = "0859824001065"
    wdm_nettoye.loc[wdm_nettoye["Racine Article"] == "RHPIR0955", "EAN"] = "0604565185617"
    wdm_nettoye.loc[wdm_nettoye["Racine Article"] == "RHPIR0360", "EAN"] = "0600209388277"

    # Harmoniser les marques selon les corrections validées.
    marque = "Marque Commerciale"
    wdm_nettoye.loc[wdm_nettoye[marque] == "Fondaudège", marque] = "FONDAUDÈGE"
    wdm_nettoye.loc[wdm_nettoye[marque] == "Akashi", marque] = "AKASHI"
    wdm_nettoye.loc[wdm_nettoye[marque] == "Yushan", marque] = "YUSHAN"
    wdm_nettoye.loc[
        wdm_nettoye[marque].isin(["Présidente", "PRESIDENTE ", "PRESIDENTE"]), marque
    ] = "PRÉSIDENTE"
    wdm_nettoye.loc[wdm_nettoye[marque].isin(["REDLEG ", "REDLEG  "]), marque] = "REDLEG"
    wdm_nettoye.loc[wdm_nettoye[marque] == "MAISON G. LACROIX", marque] = "MAISON G.LACROIX"
    wdm_nettoye.loc[wdm_nettoye[marque] == "QUROHUM", marque] = "QUORHUM"

    wdm_nettoye = nettoyer_designations_wdm(wdm_nettoye)
    journal.info("Catalogue préparé : %s références, %s marques",
                 len(wdm_nettoye), len(wdm_nettoye[marque].unique()))
    return wdm_nettoye


def nettoyer_designations_wdm(wdm_nettoye):
    # Créer la colonne Pays et copier la désignation d’origine.
    designation_origine = wdm_nettoye["Désignation Produit"]
    wdm_nettoye["Pays"] = pd.NA
    wdm_nettoye["Designation nettoyee"] = designation_origine

    # Reprendre les origines avec l’orthographe utilisée dans les libellés.
    pays_a_retirer = [
        "France", "JAPON", "TAIWAN", "INDE", "COREE", "IRLANDE", "ECOSSE",
        "REPUBLIQUE DOMINICAINE", "PANAMA", "PORTO RICO", "CARAIBES",
        "USA", "HONDURAS"
    ]

    for pays in pays_a_retirer:
        texte_a_retirer = "\n" + pays
        sans_pays = designation_origine.str.replace(texte_a_retirer, "", regex=False)

        # Si le libellé change, on a retrouvé l’origine.
        lignes_du_pays = designation_origine != sans_pays
        wdm_nettoye.loc[lignes_du_pays, "Pays"] = pays.upper()
        wdm_nettoye.loc[lignes_du_pays, "Designation nettoyee"] = sans_pays.loc[lignes_du_pays]

    # Renseigner l’origine des Longueteau, vérifiée sur le site de la distillerie.
    longueteau = wdm_nettoye["Marque Commerciale"] == "LONGUETEAU"
    wdm_nettoye.loc[longueteau, "Pays"] = "GUADELOUPE"

    # Retirer les degrés et les contenances déjà renseignés dans le catalogue.
    # Conserver les éléments du nom comme « LE 50 », « 15 ANS » et « N°13 ».
    mentions_a_retirer = [
        " - 40°", " - 50°", " - 55°", " 40D",
        " - 50CL", " - 70CL", " - 100CL", " - 1L", " 70CL"
    ]

    for mention in mentions_a_retirer:
        wdm_nettoye["Designation nettoyee"] = (
            wdm_nettoye["Designation nettoyee"].str.replace(
                mention, "", regex=False
            )
        )

    # Remplacer les sauts de ligne restants et réduire les espaces doubles.
    wdm_nettoye["Designation nettoyee"] = (
        wdm_nettoye["Designation nettoyee"]
        .str.replace("\n", " ", regex=False)
        .str.replace("  ", " ", regex=False)
    )


    return wdm_nettoye


def preparer_releves():
    leclerc = pd.read_excel(dossier_brut / "Collecte_manuel_Leclerc.xlsx", dtype={"ean": "string"})
    carrefour = pd.read_excel(dossier_brut / "Collecte_manuel_Carrefour.xlsx", dtype={"ean": "string"})

    # Retirer seulement les lignes entièrement identiques.
    leclerc = leclerc.drop_duplicates().rename(columns={"ean": "EAN"})
    carrefour = carrefour.drop_duplicates().rename(columns={"ean": "EAN", "Pays": "pays"})

    releves_prix = pd.concat([leclerc, carrefour], ignore_index=True)
    journal.info("Relevés regroupés : %s E.Leclerc et %s Carrefour", len(leclerc), len(carrefour))
    return releves_prix


def preparer_ipc():
    # Ignorer les deux lignes d’en-tête et lire les décimales avec leur virgule.
    ipc = pd.read_csv(
        dossier_brut / "ipc_insee_tableau_brut.csv",
        header=None,
        skiprows=2,
        decimal=","
    )

    # Repérer la section « Ensemble des ménages » et le début de la suivante.
    debut = ipc.index[ipc[0] == "a) Ensemble des ménages"][0]
    fin = ipc.index[ipc[0] == "b) Ménages urbains dont le chef est ouvrier ou employé"][0]
    ensemble_menages = ipc.loc[debut + 1:fin - 1]

    # Garder le libellé, les indices 2024 et 2025 et la variation publiée.
    ipc_nettoye = ensemble_menages.loc[
        ensemble_menages[0] == "Ensemble hors tabac", [0, 3, 4, 6]
    ].copy()

    ipc_nettoye.columns = [
        "serie", "ipc_2024", "ipc_2025", "variation_2025_pct"
    ]


    return ipc_nettoye


def preparer_baremes():
    # Indiquer les lignes à lire dans les tableaux des articles 4 et 7.
    lignes_recherchees = {
        "accises": "Alcools",
        "vignettes": "1° de l'article L. 245-9",
    }

    baremes = []

    for annee in [2024, 2025, 2026]:
        bareme_annuel = {"annee": annee}

        # Lire l'accise normale et la cotisation dans les tableaux HTML.
        for type_bareme, libelle in lignes_recherchees.items():
            chemin = dossier_brut / f"{type_bareme}_legifrance_{annee}.json"

            with open(chemin, encoding="utf-8") as fichier:
                donnees = json.load(fichier)

            soup = BeautifulSoup(donnees["article"]["texteHtml"], "html.parser")
            montants = []

            for ligne in soup.find_all("tr"):
                cellules = [
                    cellule.get_text(" ", strip=True)
                    for cellule in ligne.find_all(["th", "td"])
                ]

                if cellules and cellules[0].startswith(libelle):
                    # Retirer la mention de l'unité lorsqu'elle suit le montant.
                    montant = cellules[-1].split("euros")[0]
                    montant = "".join(montant.split()).replace(",", ".")
                    montants.append(float(montant))

            # Chaque fichier doit fournir exactement un montant.
            if len(montants) != 1:
                raise ValueError(f"{chemin} : {len(montants)} montants trouvés, 1 attendu.")

            bareme_annuel[f"{type_bareme}_eur_hl_ap"] = montants[0]

        # Lire le tarif particulier des rhums DOM dans le texte de l'article 6.
        chemin = dossier_brut / f"accises_rhum_dom_legifrance_{annee}.json"

        with open(chemin, encoding="utf-8") as fichier:
            donnees = json.load(fichier)

        soup = BeautifulSoup(donnees["article"]["texteHtml"], "html.parser")
        texte = " ".join(soup.get_text(" ", strip=True).split())

        # Repérer la phrase qui contient le tarif de l'année.
        repere = f"en {annee}, égal à "
        if texte.count(repere) != 1:
            raise ValueError(f"{chemin} : une seule mention du tarif annuel est attendue.")

        montant = texte.split(repere, 1)[1].split("€", 1)[0]
        montant = "".join(montant.split()).replace(",", ".")
        tarif_rhum_dom = float(montant)
        bareme_annuel["accises_rhum_dom_eur_hl_ap"] = tarif_rhum_dom

        journal.info("Barème rhum DOM %s : %.2f EUR/hlap", annee, tarif_rhum_dom)

        # Ajouter une ligne après avoir lu les trois tarifs de l'année.
        baremes.append(bareme_annuel)

    baremes_legifrance = pd.DataFrame(baremes)
    return baremes_legifrance


def controler_ean(tableau, nom):
    longueur_correcte = (tableau["EAN"].str.len() == 13).fillna(False)
    chiffres_uniquement = tableau["EAN"].str.isdigit().fillna(False)
    a_verifier = (longueur_correcte == False) | (chiffres_uniquement == False)

    if a_verifier.sum() > 0:
        raise ValueError(f"{nom} : {a_verifier.sum()} EAN au format incorrect.")


def controler_donnees(wdm, releves, ipc, baremes):
    colonnes_wdm = [
        "EAN", "Racine Article", "FAMILLE", "Marque Commerciale", "Pays",
        "Designation nettoyee", "Degrés", "CL", "PMC 2026 TTC"
    ]
    colonnes_releves = ["EAN", "prix_ttc", "enseigne", "date de relevé"]

    if wdm.empty or wdm[colonnes_wdm].isna().sum().sum() > 0:
        raise ValueError("Catalogue vide ou champs utiles manquants.")
    if releves.empty or releves[colonnes_releves].isna().sum().sum() > 0:
        raise ValueError("Relevés vides ou champs utiles manquants.")

    controler_ean(wdm, "Catalogue WDM")
    controler_ean(releves, "Relevés")

    if wdm["EAN"].duplicated().sum() > 0 or wdm["Racine Article"].duplicated().sum() > 0:
        raise ValueError("Identifiants WDM répétés.")

    cle_releve = ["EAN", "enseigne", "date de relevé"]
    if releves.duplicated(subset=cle_releve).sum() > 0:
        raise ValueError("Plusieurs relevés pour un même EAN, une même enseigne et une même date.")
    if (releves["prix_ttc"] <= 0).sum() > 0:
        raise ValueError("Prix relevés à zéro ou négatifs.")
    if (wdm["PMC 2026 TTC"] <= 0).sum() > 0 or (wdm["CL"] <= 0).sum() > 0:
        raise ValueError("PMC ou contenances à zéro ou négatifs.")
    if ((wdm["Degrés"] <= 0) | (wdm["Degrés"] > 100)).sum() > 0:
        raise ValueError("Degrés d’alcool hors limites.")

    if len(ipc) != 1 or ipc.isna().sum().sum() > 0:
        raise ValueError("Une ligne IPC complète est attendue.")
    if baremes["annee"].tolist() != [2024, 2025, 2026] or baremes.isna().sum().sum() > 0:
        raise ValueError("Les trois années de barèmes doivent être renseignées.")

    journal.info("Contrôles des données OK. Statuts WDM vides : %s",
                 wdm["ARRET / EXCLU"].isna().sum())


def controler_jointure(wdm, releves):
    catalogue_ean = wdm[["EAN", "Racine Article"]]
    controle_jointure = releves.merge(catalogue_ean, on="EAN", how="left")

    if len(controle_jointure) != len(releves):
        raise ValueError("La jointure a modifié le nombre de relevés.")

    sans_correspondance = controle_jointure["Racine Article"].isna()
    journal.info("Jointure EAN : %s relevés avant, %s après, %s appariés",
                 len(releves), len(controle_jointure), len(controle_jointure) - sans_correspondance.sum())
    if sans_correspondance.sum() > 0:
        journal.warning("%s relevés sans correspondance WDM, conservés dans les relevés.",
                        sans_correspondance.sum())


def exporter_tables(wdm, releves, ipc, baremes):
    dossier_traite.mkdir(parents=True, exist_ok=True)
    tables = {
        "catalogue_wdm_nettoye.csv": wdm,
        "releves_prix_nettoyes.csv": releves,
        "ipc_insee_hors_tabac.csv": ipc,
        "baremes_legifrance_2024_2026.csv": baremes
    }

    for nom, tableau in tables.items():
        tableau.to_csv(dossier_traite / nom, index=False, encoding="utf-8")
        journal.info("Export : %s (%s lignes)", nom, len(tableau))


def lancer():
    # Écrire dans le journal et afficher les mêmes messages dans JupyterLab.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(dossier_projet / "pipeline.log", encoding="utf-8"),
            logging.StreamHandler()
        ],
        force=True
    )

    journal.info("Début de la préparation WDM")

    try:
        wdm = preparer_catalogue()
        releves = preparer_releves()
        ipc = preparer_ipc()
        baremes = preparer_baremes()

        controler_donnees(wdm, releves, ipc, baremes)
        controler_jointure(wdm, releves)
        exporter_tables(wdm, releves, ipc, baremes)
    except Exception:
        journal.exception("Échec du pipeline WDM")
        raise

    journal.info("Fin de la préparation WDM")


if __name__ == "__main__":
    lancer()
