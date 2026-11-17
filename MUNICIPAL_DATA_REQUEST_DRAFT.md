# Municipal data request — canonical unsent package

Updated **21 October 2026**. This is the single contact package: a short French first email, an optional technical annex, and internal routing/evidence notes. **No email, form, call or other contact has been made.** Complete the sender signature before use; do not invent an affiliation. Send the first email initially and offer the annex to the relevant service.

## First email — ready to copy

**À :** data@ampmetropole.fr  
**Objet :** Étude exploratoire sur l’accès à la collecte du verre à Aix — disponibilité de données

Madame, Monsieur,

Je prépare une étude exploratoire sur l’accessibilité aux points de collecte du verre à Aix-en-Provence. Un prototype SIG décrit les distances à pied ; je cherche maintenant à documenter le service réellement proposé et les quantités collectées.

Pourriez-vous m’orienter vers le service détenteur et préciser la disponibilité des éléments suivants, idéalement sur 2020–2026 ou sur la période conservée ?

- Poids de verre réellement mesurés par levée ou point de collecte, avec dates ; à défaut, pesées par tournée suivie dans le temps et liste des points desservis.
- Historique vérifié des installations, déplacements et suppressions de points.
- Résultats des caractérisations d’ordures ménagères résiduelles pertinentes pour Aix, notamment la part de verre.
- Périmètre actuel et historique du verre collecté en porte-à-porte.

Un dictionnaire, la période couverte et un petit extrait existant sans données nominatives suffiraient d’abord. Je peux vous présenter le prototype cartographique et transmettre une courte annexe technique. Une indication des données indisponibles serait également utile.

Merci pour votre aide.

Cordialement,  
[Nom — affiliation éventuelle — coordonnées]

## Annexe technique — à proposer au service détenteur

**Objet : définir un périmètre d’étude réaliste à partir de données existantes.** Une réponse sur la disponibilité, le détenteur, les années conservées et un petit exemple d’export suffit au premier échange. Aucun fichier nominatif concernant les habitants ou les agents n’est demandé. La période souhaitée est 2020–2026, à adapter aux archives réellement disponibles.

| Priorité et fichier | Variables et précisions minimales |
|---|---|
| **1. Levées de verre** | Identifiant de levée ; conteneur et site/PAV ; date/heure et fuseau ; poids net et unité ; poids brut/tare s’ils existent ; tournée ; succès, absence ou échec de collecte. Préciser pour chaque poids s’il est mesuré par instrument, estimé à partir du remplissage/volume, saisi manuellement ou réparti depuis une pesée de camion. Fournir les informations disponibles sur le dispositif de pesée, ses contrôles et corrections, ainsi que le lien aux tickets de pesée. Un champ intitulé « poids » ne suffit pas à établir une mesure. |
| **1 bis. Si seules les tournées sont pesées** | Identifiant tournée-date ; poids réellement mesuré et ticket associé ; liste des points effectivement desservis, passages manqués, communes et flux inclus ; versions et dates des changements de circuit. Il faut pouvoir suivre une unité de collecte comparable ou reconstruire ses changements de composition. Ne pas répartir artificiellement le poids du camion entre les points. |
| **2. Identifiants et événements physiques** | Correspondance entre conteneurs, sites, anciens/nouveaux identifiants et systèmes successifs ; définition de `objectid`, `id`, `num_pav`, `num_cuve`. Pour chaque installation, déplacement, suppression, remplacement, modification de capacité ou fermeture temporaire : coordonnées avant/après, flux/capacité, dates réelles d’ouverture/fermeture, motif et référence du document opérationnel disponible. Distinguer la date physique des dates de saisie, migration ou mise à jour (`date_heure`, `created_date`, `datemaj`). |
| **3. Composition des OMR** | Campagne et échantillon ; date/saison ; tournée ou strate et périmètre géographique ; méthode et plan d’échantillonnage ; masse échantillonnée ; masse/part de verre d’emballage recyclable, avec définition des catégories ; pondérations, incertitude et périmètre auquel les résultats peuvent être extrapolés. Merci d’indiquer les campagnes anciennes conservées et les éventuelles campagnes récentes couvrant Aix. |
| **4. Service actuel et historique** | Polygones, circuits ou listes d’adresses desservis en verre porte-à-porte/PAV, avec périodes de validité, fréquences et bénéficiaires ; distinguer ménages, professionnels et collecte mixte lorsque cela est connu. Préciser les changements de service, capacité, accès et communication ; l’hypercentre, les zones d’activité et les secteurs limitrophes sont particulièrement utiles. Les services OMR et autres modes concurrents peuvent être fournis ensuite. |

**Informations communes :** unités, dictionnaire, valeurs manquantes, système de coordonnées, dates de validité, première/dernière observation conservée, ruptures de système ou de contrat, taux de couverture et règles de réutilisation. Distinguer absence de levée, levée nulle et donnée manquante. Préciser les apports professionnels, touristiques ou extérieurs lorsqu’ils sont identifiables ; ne pas déduire une origine ménagère de la seule localisation du conteneur. CSV/XLSX et GeoJSON/GeoPackage conviennent.

**Pour un second échange, si les données de collecte sont exploitables :** capacité et remplissage, débordements, pannes, refus/contamination ; CCTP/CCAP et annexes de suivi, pièces de prix communicables, avenants, quantités exécutées et activité des tournées (km, heures, arrêts). Les coûts recherchés sont les dépenses qui changeraient réellement avec un site supplémentaire ou une baisse du verre dans les OMR : investissements/maintenance, parts fixes et variables, forfaits/minima, transport/traitement et recettes. Un montant global de marché ou une moyenne comptable ne mesure pas cette variation.

## Contact sequence — internal notes, not part of the first email

All channels below were checked on **21 October 2026** on their cited public pages. A published address/telephone is verified; delivery, responsiveness and the identity of the internal data custodian are not.

| Order | Published channel and source | Concrete purpose |
|---|---|---|
| 1 | **data@ampmetropole.fr**, [AMP profile on data.gouv.fr](https://www.data.gouv.fr/organizations/metropole-aix-marseille-provence/) | First email above. Ask for routing to the waste operational-data holder and existing dictionary/sample. The profile names a digital-services contact; do not assert it owns the operational files. |
| 2 | **04 42 91 49 00**, [Aix municipal collection page](https://www.aixenprovence.fr/Collecte-des-ordures-menageres), published hours Monday–Friday 08:30–12:00 and 13:30–17:00 | If routing remains unclear, ask for the appropriate Pays d’Aix collection-data contact. This is a service-routing channel, not a verified named research contact. |
| 3 | **commandepublique-entreprises@ampmetropole.fr**, [BOAMP 25-58807](https://www.boamp.fr/telechargements/FILES/PDF/2025/05/25-58807.pdf), p.22 | Request constitutive documents, reporting/geographical annexes and predecessor-contract references: procedure **71240192**, lot 7, **Z250031F00**, glass PAV zone 2, awarded to **SOCIETE VIAL** (p.21). The notice states consultation of constitutive documents is possible by appointment (p.2). It does not establish an obligation to provide measured container-level weights. |
| 4 | AMP’s referred operator contact; failing that, MINERIS’s published general number **04 90 84 39 60**, [collection service page](https://mineris.fr/collecte/) | Ask whether the relevant Aix service uses the described platform, which fields are measured, what is retained and whether AMP can export it. No Aix-specific operator email or data access has been verified. |
| 5 | **contact@optae.fr**, **01 49 28 93 43**, [OPTAE contact page](https://optae.fr/contact.php), preferably through AMP’s referral | Clarify campaign methodology and the appropriate report/export. [OPTAE’s references](https://optae.fr/references.php) list AMP MODECOM services in 2023–2027; this alone does not establish Aix-city sampling or authorisation to release results. |

The [original buyer-portal link for procedure 71240192](https://marchespublics.ampmetropole.fr/?page=Entreprise.EntrepriseAdvancedSearch&AllCons&id=508866&orgAcronyme=t5y) explicitly reported that the consultation was **not online** on 21 October. The CCTP/CCAP were not obtained. Use the documented consultation route; do not describe these documents as downloaded or the advertised appointment as already arranged.

After the first response, send only the relevant annex rows. If no answer arrives, one concise follow-up after roughly ten working days and then the published routing telephone is a proposed practical sequence, not a statutory deadline. No automatic follow-up or transmission is scheduled.

## Prioritised evidence and missing-data register

**A — public evidence:** accessible information, with its verified grain and reading date. **B — request route identified:** a concrete request can be made; existence, release and usable coverage are not guaranteed. **C — unconfirmed:** a specific inference must remain open until operational evidence settles it. These categories do not turn a contact lead into acquired data.

| Class / priority | Evidence or missing item | Acquisition route / current limit |
|---|---|---|
| A / context | [Official PAV inventory](https://data.ampmetropole.fr/explore/dataset/ol-pav-harmonise/information/) and [2020–2021 communal tonnage](https://data.ampmetropole.fr/explore/dataset/tonnage-des-dechets-collectes-en-2020-2021/api/) | Actual Aix records were checked on 14 October, as documented in [BEHAVIOURAL_DATA_FEASIBILITY.md](BEHAVIOURAL_DATA_FEASIBILITY.md); this package does not report a new extract. They provide current inventory/commune-year context, not a measured PAV-time panel or physical-event ledger. |
| A / context | [RPQS 2024](https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf) | Existing local report was inspected in earlier project work. Annual Aix glass tonnage and operator/service context do not establish container measurements, household behaviour or marginal costs. |
| B / 1 | Actual glass weights over time, by container or stable observed route | AMP operational holder, then the operator and contract reporting annex. Start with an existing dictionary and small monthly sample. No usable Aix panel has been acquired for this contact package. |
| B / 2 | Actual installations, relocations, removals and capacity/access changes | Ask AMP for asset histories, work orders and acceptance/service records, joined to old/new IDs. Procurement programmes and database timestamps cannot substitute for actual dates. |
| B / 3 | Dated glass door-to-door and PAV service geographies | Ask for eligible addresses/areas and route membership, including the hypercentre and business-service changes. Historical PaP evidence below is a reason to request coverage, not proof of its 2026 extent. |
| B / 4 | OMR composition applicable to Aix | AMP campaign holder, with OPTAE as a documented methodological lead. Require sample geography and design before using a glass fraction for Aix; metropolitan campaign totals are insufficient. |
| B / 5 | Contract reporting obligations and variable operational costs | Procedure/lot above, predecessor contract, execution quantities and route activity. Award totals do not identify executed Aix costs or savings from diversion. |
| C / critical | Whether Aix has genuinely measured per-lift mass and historical export retention | MINERIS platform capability and another authority’s offer documentation are relevant leads only. Check instrument/method, corrections, missingness, retained years and ticket reconciliation in the Aix export. |
| C / critical | Persistence of site/container IDs and meaning of inventory date fields | Obtain the dictionary and a documented before/after physical event. A common creation date may reflect migration; a changed identifier may reflect replacement rather than relocation. |
| C / critical | Representativeness, commercial mixing and stability of service scope | Check coverage for each source and year. Neither a PAV’s location nor a route label identifies which households supplied its glass. |

## Reporting and historical evidence — source-reading limits

- **Operator reporting, directly read 21 October:** [MINERIS’s collection page](https://mineris.fr/collecte/) describes client access via extranet/API to geolocated assets, collection information and anomalies. [Forez-Est’s 2024 procurement analysis](https://www.forez-est.fr/wp-content/uploads/2024/12/2024.014.17.07-Annexe-Deliberation-marche-OM-RAO.pdf), pp.55–56, records MINERIS’s offer describing monthly/annual reports, routes, transported tonnage, weighing tickets and container dates/weights/fill rates. This proves that the features were described in that offer; it neither verifies delivery there nor measured Aix weights. No client account/API access was attempted.
- **2021 historical lead, indexed text only:** [official Pays d’Aix RPQS 2021](https://deliberations.ampmetropole.fr/documents/metropole/deliberations/2022/10/20/ANNEXE/31299_dir_fsd_bm_221020_RA_dechets_met_annexe%203.pdf). Official-domain indexed text read on 15 October identified **73 t of hypercentre Aix glass collected door-to-door** (p.94). Indexed p.41, rechecked 21 October, attributes column removals in 2021 to withdrawal of collection for producers exceeding 6,000 L/week in industrial zones (ZINTER). The direct PDF fetch still timed out on 21 October. Site IDs, affected fluxes and removal dates remain unverified; withdrawing commercial service changes both access and the waste-producing population.
- **2017 programme, directly read 21 October:** [AMP deliberation DEA 011-1268/16/BM, 15 December 2016](https://deliberations.ampmetropole.fr/documents/metropole/deliberations/2016/12/15/DELIBERATION/D01MR.pdf), p.2, plans Aix biflux rollout, communication and strengthening the glass-column network for 2017. These are planned combined interventions, not verified installation dates or an isolated access change.

This package advances acquisition, not causal identification. Receiving operational data would still require measurement, scope, timing and comparison checks in [BEHAVIOURAL_DATA_FEASIBILITY.md](BEHAVIOURAL_DATA_FEASIBILITY.md). No response coefficient, lost tonnes or euro savings is inferred here.

Revision provenance: the prior 15 October draft was read before replacement; its SHA-256 was `C95976B9FFDEBF53780A0D94D0CD49BB69CAC01C701D935D2DE97C30B5AFB46E`. This revision changes only this contact package; the research/model artefacts are outside its scope.
