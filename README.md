# Veille tarifaire des spiritueux chez Whiskies du Monde

Projet final Data Analyst · DataSuits · Collecte, préparation et stockage terminés · API REST testée en local · Analyse et simulation 2027 réalisées dans Power BI

## 1. Contexte et problématique

Whiskies du Monde (WDM) distribue des spiritueux et communique des prix marketing conseillés (PMC). Les revendeurs fixent leurs propres prix publics. Ce projet se concentre sur les whiskies et les rhums du catalogue Off Trade 2026.

**Quels écarts observe-t-on entre les prix TTC relevés chez E.Leclerc et Carrefour et les PMC de WDM ? En tenant compte d’une simulation de l’évolution des droits d’accise et de la cotisation sur les boissons alcooliques, quelles références le category manager devrait-il examiner en priorité pour préparer la revue tarifaire 2027 ?**

## 2. Indicateurs du projet

| Indicateur | Calcul | Usage |
|---|---|---|
| Écart au PMC en euros et en pourcentage | Prix relevé TTC moins PMC TTC pour le même EAN. L’écart en pourcentage rapporte cette différence au PMC TTC. | Repérer les écarts par produit et enseigne. |
| Accise et cotisation par bouteille | Appliquer chaque barème pertinent au volume d’alcool pur de la bouteille, calculé à partir de la contenance et du degré du catalogue. | Suivre les montants calculés selon les barèmes 2024 à 2026. |
| Surcoût fiscal estimé en 2027 | Comparer les montants par bouteille des barèmes 2026 et du scénario 2027, construit à partir d’une hypothèse de revalorisation de +0,9 % (variation de l’IPC hors tabac entre 2024 et 2025). | Estimer l’effet de la revalorisation pour la revue tarifaire. |
| Couverture du catalogue | Nombre de références WDM distinctes ayant au moins un prix apparié, rapporté au nombre de références du périmètre. | Mesurer la couverture de la veille. |
| Prix supérieurs au PMC | Nombre de prix comparables strictement supérieurs au PMC, rapporté au nombre de prix comparables. | Identifier les écarts susceptibles de pénaliser le positionnement tarifaire. |
| Poids des taxes dans le PMC 2026 | Rapport entre les droits d’accise et la cotisation par bouteille et le PMC TTC 2026. | Identifier les références les plus exposées proportionnellement. |
| Impact financier annuel estimé | Surcoût fiscal moyen par bouteille multiplié par le volume annuel simulé, avec répartition uniforme entre les références sélectionnées. | Aider à préparer la revue tarifaire en l’absence de volumes réels. |

## 3. Sources de données

| Source | Données utilisées | Collecte |
|---|---|---|
| Catalogue Off Trade 2026 de WDM | Famille, marque, code article, EAN, désignation, contenance, degré d’alcool et PMC TTC. | Classeur Excel interne reçu de WDM. |
| E.Leclerc et Carrefour | Prix TTC, EAN, enseigne et date du relevé. | Deux relevés manuels ponctuels du 30 novembre 2026. |
| Légifrance | Accise normale, tarif particulier des rhums traditionnels d’outre-mer et cotisation au taux plein pour 2024 à 2026. | API officielle via PISTE. Neuf réponses JSON enregistrées pour les articles 4, 6 et 7 de l’arrêté du 13 décembre 2022. [Documentation de l’API](https://www.data.gouv.fr/dataservices/legifrance) |
| INSEE | Indices moyens annuels hors tabac 2024 et 2025 pour l’ensemble des ménages et variation publiée. | Collecte du tableau HTML avec `requests` et `BeautifulSoup`. Le script enregistre le tableau brut en CSV. [Tableau source](https://www.insee.fr/fr/statistiques/8726461) |

## 4. Préparation et résultats des contrôles

Le notebook documente le diagnostic et les transformations. `scripts/pipeline.py` reprend ces traitements dans des fonctions, contrôle les données, puis exporte les tables. Le journal `pipeline.log` consigne les volumes, les contrôles et les avertissements.

| Fichier préparé dans `data/processed/` | Contenu |
|---|---|
| `catalogue_wdm_nettoye.csv` | 42 références, dont 28 whiskies et 14 rhums, et 20 marques. |
| `releves_prix_nettoyes.csv` | 37 observations, dont 15 chez E.Leclerc et 22 chez Carrefour. |
| `ipc_insee_hors_tabac.csv` | Une ligne avec les indices 2024 et 2025 et la variation publiée. |
| `baremes_legifrance_2024_2026.csv` | Trois lignes, une par année, avec l’accise normale, l’accise rhum DOM et la cotisation au taux plein en euros par hectolitre d’alcool pur. |

Pour les barèmes, le pipeline lit les tableaux HTML des articles 4 et 7 et extrait le tarif de la phrase de l’article 6. Il vérifie la présence des trois années et l’absence de valeurs manquantes. Le journal indique le tarif rhum DOM extrait pour chaque année.

La jointure de contrôle par EAN conserve les **37 relevés**. **29 observations** correspondent à une référence du catalogue WDM filtré. Les **8 sans correspondance**, toutes chez Carrefour, sont conservées dans le fichier des relevés. La comparaison au PMC porte uniquement sur les observations appariées.

Deux exécutions du pipeline ont donné les mêmes résultats de contrôle et les mêmes volumes d’export.

## 5. Stockage MySQL et requêtes SQL

La base `wdm_veille_tarifaire` a été créée dans MySQL Workbench. L’import programmé depuis JupyterLab a chargé **42 produits**, **37 relevés de prix**, **3 années de barèmes** et **1 ligne d’IPC**.

La table `baremes_fiscaux` contient une ligne par année. Le notebook d’import lit le CSV préparé et renseigne `accises_rhum_dom_eur_hl_ap` par année lorsque la table est déjà chargée.

Dans `releves_prix`, `ean_releve` conserve le code observé. La clé étrangère facultative `ean_wdm` relie les **29 relevés appariés** à `produits_wdm.ean`. Les **8 relevés sans correspondance** restent en base avec `ean_wdm` à `NULL`.

Les requêtes WDM couvrent le filtre par enseigne, la jointure gauche à partir du catalogue pour comparer les prix aux PMC, puis la synthèse par famille. Le filtre Carrefour a renvoyé **22 relevés**. La synthèse vérifiée dans Workbench montre **19 références couvertes sur 42 (45,24 %)** et **29 prix comparés**. Pour le Fondaudège Héritage, le contrôle manuel retrouve +4,29 € chez Carrefour (34,19 € − 29,90 €) et −0,98 € chez E.Leclerc (28,92 € − 29,90 €). La couverture se mesure en références WDM distinctes, tandis que le calcul de l’écart moyen porte sur les prix appariés.

Le dictionnaire de données, le MCD et le MPD documentent les quatre tables et leurs clés. Le statut du catalogue est importé dans le champ facultatif `arret_exclu`.

## 6. Structure du projet

- `data/raw/` contient les fichiers bruts. `data/processed/` contient les quatre tables préparées.
- `notebooks/` contient les notebooks de collecte, `Nettoyage_donnees.ipynb` pour les transformations, `Execution_pipeline.ipynb` pour lancer le script et `Import_SQL_WDM.ipynb` pour charger les tables.
- `scripts/` contient `collecte_insee.py` et `pipeline.py`.
- `pipeline.log` est généré à la racine du projet.
- `sql/` regroupe le script de création MySQL et les requêtes WDM. [Le dictionnaire de données](docs/dictionnaire_donnees_WDM.md) contient le MCD et le MPD. [Le modèle Workbench](docs/Modele.mwb) est éditable dans MySQL Workbench.
- `api/main.py` contient les routes de l’API. `api/serveur.py` permet de démarrer et d’arrêter le serveur depuis JupyterLab.
- `notebooks/Connexion_API_WDM.ipynb` documente le démarrage et les tests de l’API.
- `powerbi/` contient le rapport Power BI Desktop conservé en local. [Le dossier dashboard](dashboard/) contient une capture PNG de chacune des trois pages du rapport.

## 7. Exécuter la collecte, la préparation et l’import

Ouvrir JupyterLab depuis le projet. Depuis un notebook dans `notebooks/`, lancer la collecte du tableau INSEE si le CSV brut doit être régénéré.

```python
%run ../scripts/collecte_insee.py
```

Si les réponses JSON doivent être régénérées, utiliser le notebook de collecte Légifrance avec une application PISTE de production abonnée à l’API. Saisir les identifiants OAuth à l’exécution et garder le secret et le jeton hors du dépôt.

Avec les fichiers bruts en place dans `data/raw/`, lancer la préparation.

```python
%run ../scripts/pipeline.py
```

Les quatre CSV sont enregistrés dans `data/processed/`. Consulter `pipeline.log` pour vérifier la fin de l’exécution et les contrôles.

Le projet utilise Python 3.10 ou plus. La collecte et la préparation utilisent `pandas`, `requests`, `beautifulsoup4` et `openpyxl`. L’import et l’API utilisent aussi `sqlalchemy`, `pymysql` et `python-dotenv`. Le serveur utilise `fastapi` et `uvicorn`.

Pour initialiser une base neuve, exécuter le script de création des tables dans MySQL Workbench, puis ouvrir `Import_SQL_WDM.ipynb` dans JupyterLab et lancer les cellules dans l’ordre. Le catalogue est chargé avant les relevés pour respecter la clé étrangère. Les requêtes d’analyse se lancent dans Workbench après l’import.

## 8. API REST locale

L’API FastAPI lit MySQL avec `lecteur_wdm`, un compte en lecture seule. Les quatre routes renvoient du JSON.

| Route | Données renvoyées | Volume vérifié |
|---|---|---:|
| `GET /produits` | Catalogue WDM filtré | 42 |
| `GET /releves` | Prix relevés chez E.Leclerc et Carrefour, dont 8 sans correspondance WDM | 37 |
| `GET /baremes` | Accise normale, accise rhum DOM et cotisation au taux plein de 2024 à 2026 | 3 |
| `GET /ipc` | Indices hors tabac 2024–2025 et variation publiée | 1 |

Pour démarrer l’API depuis JupyterLab, ouvrir `notebooks/Connexion_API_WDM.ipynb` et exécuter `demarrer()`. La documentation interactive est accessible sur [`/docs`](http://127.0.0.1:8000/docs).

Envoyer la clé dans l’en-tête HTTP `X-API-Key`. Les variables `API_CLE`, `WDM_MYSQL_UTILISATEUR` et `WDM_MYSQL_MOT_DE_PASSE` sont lues dans le fichier `.env` à la racine du projet. Ce fichier reste hors du dépôt. Les quatre routes ont été testées avec la clé (**HTTP 200**) et sans clé (**HTTP 401**). Le test de `/baremes` vérifie également les trois valeurs de `accises_rhum_dom_eur_hl_ap`. Les cellules de démarrage et de vérification figurent dans [le notebook de connexion à l’API](notebooks/Connexion_API_WDM.ipynb).

## 9. Rapport Power BI

Power Query charge les quatre jeux de données JSON depuis l’API locale avec l’en-tête `X-API-Key`. Démarrer l’API depuis JupyterLab avant d’actualiser le rapport.

| Route | Table Power BI | Lignes |
|---|---|---:|
| `/produits` | `Produits_WDM` | 42 |
| `/releves` | `Releves_Prix` | 37 |
| `/baremes` | `Baremes_Fiscaux` | 3 |
| `/ipc` | `IPC_Hors_Tabac` | 1 |

Le modèle contient une relation active **un à plusieurs**, avec filtre simple de `Produits_WDM[ean]` vers `Releves_Prix[ean_wdm]`. Les barèmes, l’IPC et la table `Mesures_WDM` sont sans relation. Les huit relevés sans rattachement restent dans `Releves_Prix`.

La matrice de contrôle affiche les désignations et les pays du catalogue, puis les prix TTC par enseigne. Les références WDM sans prix restent visibles. Le rapport est conservé en local car il contient le catalogue et les PMC. Si la clé API est saisie dans la requête Power Query, elle peut également figurer dans le fichier.

La table `Mesures_WDM` regroupe les mesures DAX. Le contrôle de couverture sans filtre donne **19 références avec un prix relevé sur 42**, soit **45,24 %**.

Le rapport Power BI est organisé en trois pages :

- **Veille tarifaire** : couverture du catalogue, écart moyen au PMC, proportion de prix supérieurs au PMC, répartition des prix et écarts par référence. Les filtres permettent d’affiner l’analyse par enseigne, famille, marque et pays. Un paramètre de champs permet de changer l’axe d’analyse d’un même graphique.
- **Impact fiscal 2027** : hausse fiscale simulée, surcoût moyen et maximal par bouteille, poids des droits d’accise et de la cotisation dans le PMC TTC 2026. Des filtres Famille, Marque et Pays, un nuage de points avec info-bulles et un simulateur de 1 000 à 100 000 bouteilles permettent d’explorer différents scénarios.
- **Analyse détaillée par référence** : accès au détail d’un produit depuis les deux autres pages, grâce à l’extraction (drill-through). La page regroupe les caractéristiques du produit, les prix par enseigne, les écarts au PMC, la fiscalité estimée pour 2027 et l’origine géographique. Les données tarifaires non relevées restent vides.

### Hypothèses de la simulation fiscale 2027

L’IPC hors tabac publié par l’INSEE est passé de **118,76 en 2024 à 119,82 en 2025**, soit une variation publiée de **+0,9 %**. Cette variation est appliquée aux barèmes fiscaux de 2026 pour construire le scénario 2027 ; il ne s’agit pas de barèmes définitifs.

Le volume d’alcool pur est calculé à partir de la contenance et du degré d’alcool. Les droits d’accise et la cotisation sont ensuite calculés à partir des barèmes correspondants. Le modèle retient le tarif particulier pour les références Longueteau identifiées comme concernées, sous réserve de confirmation de leur éligibilité au régime applicable. Les droits et cotisations sont comparés entre 2026 et le scénario 2027, hors TVA.

Le simulateur annuel suppose, faute de volumes de ventes réels, une répartition uniforme des bouteilles vendues entre les références sélectionnées. Il ne constitue pas une prévision des ventes.

## 10. Résultats, recommandations et vérifications

### Veille tarifaire

Sur les 37 relevés conservés, 29 prix peuvent être comparés au PMC de 19 références distinctes. Cela représente **45,24 %** des 42 références du catalogue étudié. Sur les prix appariés, l’écart moyen au PMC est de **+2,91 %** et **44,83 %** des prix (13 sur 29) sont supérieurs aux PMC. L’écart moyen en euros est de +0,68 € pour les whiskies et de +0,09 € pour les rhums.

- **Carrefour** : écart moyen de +5,07 % au PMC ; +7,75 % pour les whiskies et −4,76 % pour les rhums.
- **E.Leclerc** : écart moyen de +0,89 % au PMC. Pour les rhums, l’écart moyen est de +11,69 % avec Longueteau et de −12,57 % sans Longueteau. Les références Le 55 (+55,13 %) et Le 40 (+41,00 %) expliquent une partie importante de cet écart.
- **Fondaudège Héritage** : +14,35 % chez Carrefour et −3,28 % chez E.Leclerc par rapport au même PMC.

### Simulation fiscale 2027

| Indicateur | Résultat |
|---|---:|
| Revalorisation fiscale simulée | +0,9 % |
| Surcoût fiscal moyen par bouteille | +0,06 € |
| Surcoût fiscal maximal par bouteille (arrondi) | +0,07 € |
| Poids maximal des droits d’accise et de la cotisation dans le PMC TTC 2026 | 34,52 % |
| Impact annuel simulé pour 50 000 bouteilles, toutes références du périmètre | 3 060,58 € |

L’impact annuel est calculé à partir du surcoût moyen non arrondi. Il repose sur un volume fictif réparti uniformément entre les références.

### Recommandations pour la revue tarifaire 2027

1. **Investiguer les écarts Longueteau chez E.Leclerc** : échanger avec le revendeur pour comprendre l’origine des écarts. WDM tient déjà compte du tarif d’accise réduit dans ses PMC ; sa prise en compte chez le revendeur constitue une piste à vérifier, et non une cause démontrée.
2. **Adapter les actions commerciales** selon les enseignes, les familles et les références, en tenant compte des différences de positionnement tarifaire. Le PMC reste un prix conseillé, non imposé aux revendeurs.
3. **Examiner en priorité les références à faible PMC**, pour lesquelles une hausse fiscale comparable pèse proportionnellement davantage. Croiser les surcoûts estimés avec les volumes de ventes et les marges réelles avant de décider d’absorber ou de répercuter la hausse.

### Vérification des compétences

| Compétence | Éléments à consulter |
| --- | --- |
| C1 · Collecte automatisée | Script INSEE, notebook de collecte Légifrance et fichiers bruts autorisés |
| C2 · Extraction SQL | Requêtes de filtre par enseigne, de rapprochement par EAN et de synthèse par famille |
| C3 · Préparation des données | Notebook de nettoyage, script `scripts/pipeline.py` et journal d’exécution |
| C4 · Stockage MySQL | Script de création des tables, dictionnaire de données, MCD, MPD et notebook d’import |
| C5 · Mise à disposition | Code FastAPI, documentation de l’API et notebook de tests |

## 11. Périmètre, limites et diffusion

- Les prix relevés décrivent les offres observées sur les sites des deux enseignes le 30 novembre 2026. Il s’agit d’une observation ponctuelle, qui couvre 19 références sur 42 ; les 8 observations non appariées restent exclues de la comparaison au PMC. Les résultats ne sont pas représentatifs de l’ensemble du marché.
- Les trois tarifs d’accise rhum DOM sont **933,78 €/hlap en 2024**, **950,12 €/hlap en 2025** et **966,75 €/hlap en 2026**. Les trois références Longueteau identifiées par la nomenclature `22084031` restent à vérifier au regard des conditions du régime métropolitain.
- Les calculs utilisent les barèmes officiels et le volume d’alcool pur calculé à partir du degré et de la contenance. Les montants des droits et des vignettes du fichier source WDM servent uniquement au contrôle de cohérence.
- L’étude porte uniquement sur les produits WDM. Une extension à des produits concurrents, à de nouvelles enseignes et à plusieurs dates de relevé permettrait de mieux évaluer le positionnement des PMC.
- La fiscalité 2027 est simulée sur la base de l’hypothèse de +0,9 %. Les volumes de ventes et les marges réelles ne sont pas disponibles ; leur intégration permettrait de fiabiliser la simulation et les recommandations.
- L’utilisation et la diffusion du catalogue et des PMC suivent le périmètre de l’accord donné par WDM pour ce projet. Les relevés ponctuels des enseignes sont utilisés pour l’étude et sa présentation au jury, sans reproduire leurs photographies ni leurs descriptions commerciales. Ils ne sont pas destinés à une diffusion publique ; les fichiers, captures et rapports contenant ces données respectent le même périmètre de partage.

### Fichiers et accès au dépôt

Les scripts et notebooks documentent la chaîne de traitement. La reproduction intégrale nécessite les fichiers d’entrée WDM et les relevés utilisés pour l’étude. Leur partage dépend du périmètre autorisé. Les CSV préparés qui reprennent ces données et le rapport Power BI suivent le même périmètre.

Les identifiants MySQL, la clé API, les identifiants PISTE et leurs jetons se configurent localement. Le fichier `.env` et les sorties qui exposent des valeurs réelles sont exclus du dépôt GitHub et de l’archive de soutenance. Pour configurer une nouvelle installation, créer un fichier `.env` local avec les variables nécessaires ; un fichier `.env.example` peut servir de modèle à condition de ne contenir aucun secret. Vérifier également l’absence de clés enregistrées dans les notebooks, les journaux et les requêtes Power Query avant tout partage.

## 12. Utilisation de l’IA

L’IA a aidé à adapter le code des notebooks en scripts et à organiser la documentation. Les résultats d’exécution et les contrôles sont consignés dans les notebooks et le journal.

## Autrice

Carine
