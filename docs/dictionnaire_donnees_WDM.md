# Dictionnaire de données WDM

Base MySQL `wdm_veille_tarifaire`. Les volumes indiqués correspondent au premier import contrôlé.

La base MySQL wdm_veille_tarifaire contient des données sur les produits, les prix, les enseignes, les barèmes fiscaux et les indices INSEE. Les quatre tables d’analyse ne contiennent aucune donnée à caractère personnel.

## Table `produits_wdm` — Une ligne par référence (42 lignes)

| Colonne | Type | Règles | Signification | Source |
| --- | --- | --- | --- | --- |
| `ean` | `CHAR(13)` | Clé primaire | Code produit sur 13 caractères. Le format texte préserve les zéros en tête. | Catalogue WDM, `EAN` nettoyé |
| `racine_article` | `VARCHAR(30)` | Obligatoire, unique | Référence interne WDM. | Catalogue WDM, `Racine Article` |
| `famille` | `VARCHAR(50)` | Obligatoire | Famille du produit dans le périmètre retenu, whisky ou rhum. | Catalogue WDM, `FAMILLE` |
| `marque` | `VARCHAR(100)` | Obligatoire | Nom de marque harmonisé. | Catalogue WDM, `Marque Commerciale` nettoyée |
| `designation` | `VARCHAR(255)` | Obligatoire | Libellé produit nettoyé. | Catalogue WDM, `Designation nettoyee` |
| `pays` | `VARCHAR(100)` | Obligatoire | Origine géographique du produit. Peut désigner une région, comme `CARAIBES`. | Désignation WDM et site de la distillerie pour Longueteau |
| `degre` | `DECIMAL(5,2)` | Obligatoire, supérieur à 0 et inférieur ou égal à 100 | Titre alcoométrique en pourcentage. | Catalogue WDM, `Degrés` |
| `contenance_cl` | `DECIMAL(7,2)` | Obligatoire, strictement positive | Volume de la bouteille en centilitres. | Catalogue WDM, `CL` |
| `pmc_ttc` | `DECIMAL(10,2)` | Obligatoire, strictement positif | Prix marketing conseillé 2026 TTC en euros. | Catalogue WDM, `PMC 2026 TTC` |
| `arret_exclu` | `VARCHAR(100)` | Facultatif | Statut repris du catalogue. Les valeurs vides sont conservées. | Catalogue WDM, `ARRET / EXCLU` |

**Règles de la table** — L’EAN et la racine article sont uniques. Le degré, la contenance et le PMC font l’objet de contrôles de validité.

## Table `releves_prix` — Une ligne par prix observé (37 lignes)

| Colonne | Type | Règles | Signification | Source |
| --- | --- | --- | --- | --- |
| `id_releve` | `INT` | Clé primaire, `AUTO_INCREMENT` | Identifiant attribué à chaque observation. | Généré par MySQL |
| `ean_releve` | `CHAR(13)` | Obligatoire | EAN observé chez le revendeur. | Relevés manuels, `EAN` |
| `ean_wdm` | `CHAR(13)` | Facultatif, clé étrangère vers `produits_wdm.ean` | EAN du produit WDM lorsqu’une correspondance exacte a été trouvée. | Comparaison avec le catalogue lors de l’import |
| `enseigne` | `VARCHAR(50)` | Obligatoire | Enseigne où le prix a été observé. | Relevés manuels, `enseigne` |
| `date_releve` | `DATE` | Obligatoire | Date de l’observation du prix. | Relevés manuels, `date de relevé` |
| `prix_ttc` | `DECIMAL(10,2)` | Obligatoire, strictement positif | Prix public TTC observé, en euros. | Relevés manuels, `prix_ttc` |

**Règles de la table** — La combinaison `date_releve`, `enseigne` et `ean_releve` est unique. Sur les **37 observations**, **29** sont rattachées au catalogue WDM et **8** ont une valeur `NULL` dans `ean_wdm`.

## Table `baremes_fiscaux` — Une ligne par année de barème (3 lignes)

| Colonne | Type | Règles | Signification | Source |
| --- | --- | --- | --- | --- |
| `annee` | `INT` | Clé primaire | Année d’application du barème. | Année du barème extrait de Légifrance |
| `accises_eur_hl_ap` | `DECIMAL(10,2)` | Obligatoire, supérieur ou égal à 0 | Tarif d’accise de la catégorie « Alcools », en euros par hectolitre d’alcool pur. | API Légifrance, article 4 |
| `vignettes_eur_hl_ap` | `DECIMAL(10,2)` | Obligatoire, supérieur ou égal à 0 | Tarif du 1° de la cotisation, en euros par hectolitre d’alcool pur. | API Légifrance, article 7 |
| `accises_rhum_dom_eur_hl_ap` | `DECIMAL(10,2)` | Facultatif dans le schéma, renseigné pour les trois années importées | Tarif particulier d’accise des rhums traditionnels d’outre-mer mis à la consommation en métropole, en euros par hectolitre d’alcool pur. | API Légifrance, article 6 |

**Règles de la table** — Une seule ligne par année. L’import couvre **2024, 2025 et 2026**.

## Table `ipc_hors_tabac` — Une ligne par série et période de comparaison (1 ligne)

| Colonne | Type | Règles | Signification | Source |
| --- | --- | --- | --- | --- |
| `serie` | `VARCHAR(100)` | Obligatoire, élément de la clé primaire | Libellé « Ensemble hors tabac », dans la section « Ensemble des ménages ». | Tableau INSEE, `serie` |
| `annee_debut` | `INT` | Obligatoire, élément de la clé primaire | Première année de la comparaison. | En-tête INSEE, renseigné à l’import |
| `annee_fin` | `INT` | Obligatoire, élément de la clé primaire | Dernière année de la comparaison. | En-tête INSEE, renseigné à l’import |
| `ipc_debut` | `DECIMAL(8,2)` | Obligatoire | Indice moyen annuel de la première année. | Tableau INSEE, `ipc_2024` |
| `ipc_fin` | `DECIMAL(8,2)` | Obligatoire | Indice moyen annuel de la dernière année. | Tableau INSEE, `ipc_2025` |
| `variation_pct` | `DECIMAL(6,2)` | Obligatoire | Variation entre les deux années publiée par l’INSEE, en pourcentage. | Tableau INSEE, `variation_2025_pct` |

**Règles de la table** — La clé composée `serie`, `annee_debut`, `annee_fin` identifie une comparaison. La ligne importée couvre **2024–2025**.

## Les décisions prises

- **Pourquoi quatre tables ?** Chaque table décrit un élément différent. Le catalogue décrit une référence, les relevés décrivent une observation, les barèmes décrivent une année et l’IPC décrit une comparaison entre deux années. Cette structure évite de répéter les caractéristiques d’un produit à chaque relevé et les barèmes pour chaque bouteille.
- **Quelles colonnes restent dans les CSV ?** La désignation brute, le `PCB`,le statut `ARRET / EXCLU` et la nomenclature douanière restent dans le CSV du catalogue. Dans MySQL, je conserve la désignation nettoyée et les champs nécessaires à la comparaison au PMC et aux calculs fiscaux par bouteille.
  Le libellé, le pays, le degré et la contenance relevés chez les enseignes restent dans le CSV des observations. La comparaison des prix s’appuie sur l’EAN, et les calculs par bouteille utilisent les caractéristiques du catalogue WDM.
- **Pourquoi ces clés primaires ?** L’EAN est unique dans le catalogue. `id_releve` identifie chaque observation, car un même EAN peut apparaître chez plusieurs enseignes ou à plusieurs dates. L’année identifie le barème. La série et les deux années identifient la période IPC.
- **Pourquoi deux colonnes EAN dans les relevés ?** `ean_releve` conserve le code observé chez le revendeur pour les 37 relevés. `ean_wdm` est une clé étrangère facultative vers `produits_wdm.ean`. Pour les 29 relevés appariés, les deux colonnes contiennent le même code. Pour les 8 relevés sans correspondance, `ean_wdm` reste à `NULL`. Ce choix permet de conserver tous les relevés tout en laissant MySQL vérifier que chaque rattachement renseigné pointe vers une référence existante du catalogue WDM.
- **Données personnelles et diffusion.** Les quatre tables décrivent des produits, des prix, des enseignes, des barèmes et des indices. Elles ne contiennent pas de données clients. Les identifiants MySQL et PISTE sont conservés hors du dépôt. La diffusion du catalogue et des PMC suit le périmètre autorisé par WDM. Les conditions de publication des relevés des enseignes restent à clarifier.

## Modèle conceptuel des données (MCD)

Un produit WDM peut être associé à zéro, un ou plusieurs relevés. Un relevé peut être associé à zéro ou un produit WDM. Les barèmes et l’IPC sont des données de référence utilisées lors des calculs.

```mermaid
erDiagram
    PRODUIT_WDM o|--o{ RELEVE_PRIX : "correspond à"
    BAREME_FISCAL
    COMPARAISON_IPC
```

## Modèle physique des données (MPD)

Le schéma représente les clés et leur relation. Les autres colonnes, leurs types et leurs contraintes sont détaillés dans le dictionnaire ci-dessus.

```mermaid
erDiagram
    produits_wdm o|--o{ releves_prix : "ean = ean_wdm"

    produits_wdm {
        CHAR ean PK
        VARCHAR racine_article UK
    }

    releves_prix {
        INT id_releve PK
        CHAR ean_releve
        CHAR ean_wdm FK "facultatif"
        VARCHAR enseigne
        DATE date_releve
    }

    baremes_fiscaux {
        INT annee PK
    }

    ipc_hors_tabac {
        VARCHAR serie PK
        INT annee_debut PK
        INT annee_fin PK
    }
```
