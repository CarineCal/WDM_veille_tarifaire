-- 1. Afficher les prix TTC relevés chez Carrefour.
SELECT
    date_releve,
    enseigne,
    ean_releve,
    prix_ttc
FROM releves_prix
WHERE enseigne = 'Carrefour'
ORDER BY prix_ttc DESC;

-- 2. Afficher le catalogue WDM avec les prix relevés et les écarts au PMC.
SELECT
    p.ean,
    p.designation,
    p.famille,
    p.pays,
    p.pmc_ttc as pmc_wdm,
    r.enseigne,
    r.prix_ttc,
    r.prix_ttc - p.pmc_ttc AS ecart_euros,
    ROUND((r.prix_ttc - p.pmc_ttc) / p.pmc_ttc * 100, 2) AS ecart_pct
FROM produits_wdm AS p
LEFT JOIN releves_prix AS r
    ON p.ean = r.ean_wdm
ORDER BY p.famille, p.designation, r.enseigne;

-- 3. Mesurer la couverture du catalogue et les écarts au PMC par famille.
SELECT
    p.famille,
    COUNT(DISTINCT p.ean) AS references_wdm,
    COUNT(DISTINCT r.ean_wdm) AS references_avec_prix,
    COUNT(r.id_releve) AS prix_compares_sur_deux_enseignes,
    ROUND(
        100.0 * COUNT(DISTINCT r.ean_wdm) / COUNT(DISTINCT p.ean),
        2
    ) AS couverture_pct,
    ROUND(AVG(r.prix_ttc - p.pmc_ttc), 2) AS ecart_moyen_euros
FROM produits_wdm AS p
LEFT JOIN releves_prix AS r
    ON p.ean = r.ean_wdm
GROUP BY p.famille
ORDER BY p.famille;