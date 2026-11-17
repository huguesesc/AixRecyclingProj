# Aix-en-Provence Recycling Friction Project
## Initial Research Handoff and Roadmap

**Status:** Early-stage research concept / project design  
**Primary case study:** Commune of Aix-en-Provence, France  
**Broader geography:** Potential extension to Aix-Marseille-Provence Métropole and comparative French cities  
**Core disciplines:** Environmental economics, urban economics, spatial economics, GIS, transport/logistics, public policy, waste economics, agentic data creation  
**Primary methodological interest:** Spatial data, network analysis, behavioural modelling, economic valuation, municipal optimisation  
**Working date:** September 2026

---

# 1. Project idea in one paragraph

The project asks whether the spatial design of municipal recycling infrastructure makes recycling sufficiently inconvenient for some residents that otherwise recyclable waste is instead placed in residual/general waste, and what the resulting social cost is. The core empirical chain is:

**municipal infrastructure → recycling friction → sorting behaviour → mis-sorted recyclable waste → monetary/environmental/resource costs → policy interventions**

Aix-en-Provence is a promising case because recycling infrastructure such as glass and paper/packaging points appears spatially uneven in parts of the commune, while food-waste collection points may be more regularly distributed. The project will first build a detailed spatial model of recycling accessibility, then estimate how much recycling is plausibly lost because of access/inconvenience, translate that lost recycling into economic and environmental costs, and finally explore whether alternative infrastructure or collection systems could reduce those losses efficiently.

The project should not assume ex ante that the solution is “more bins.” The empirical objective is to determine where recycling friction is large, whether it plausibly affects behaviour, what the resulting social cost is, and which interventions — more points, relocation, alternative container types, door-to-door collection, mobile collection, information, route changes, etc. — produce the greatest net benefit.

---

# 2. Motivation

Waste should not be treated as economically valueless simply because it has entered a waste stream.

Residual/general waste may contain:

- recyclable glass;
- paper/cardboard;
- aluminium and other metals;
- recyclable plastics;
- organic matter;
- reusable material;
- embodied energy and resources.

When a recyclable item is discarded into residual waste, society can incur several forms of loss:

1. **Treatment cost**  
   The item must be transported and treated as residual waste.

2. **Lost material value**  
   The recyclable material is no longer available as secondary material.

3. **Lost avoided production**  
   Recycling may have displaced virgin extraction and manufacturing.

4. **Environmental externalities**  
   Additional energy use, emissions, extraction, or treatment impacts.

5. **Capacity costs**  
   Additional weight and volume enter residual-waste collection and treatment systems.

6. **Logistical costs**  
   At scale, additional residual tonnage can affect truck capacity, collection frequency, route requirements, and treatment capacity.

7. **Opportunity cost**  
   Potentially useful resources are destroyed, burned, buried, or otherwise lost.

The project therefore shifts the framing from:

> “Why don’t people recycle?”

toward:

> “How much private inconvenience does the municipality impose on recycling, how does that alter behaviour, and what social cost follows?”

This matters because cities control a substantial share of the “price” households face when sorting waste: distance, location, opening/access conditions, container reliability, collection design, information, and street layout.

---

# 3. Central research question

## Main question

**How much recyclable material is lost because recycling is spatially inconvenient in Aix-en-Provence, what social cost does this create, and what municipal interventions could reduce that cost efficiently?**

---

# 4. Core causal framework

The project should be organized around the following chain:

```text
Municipal waste infrastructure
        ↓
Household recycling friction
        ↓
Probability / intensity of recycling
        ↓
Mis-sorted recyclable material
        ↓
Residual-waste tonnage
        ↓
Monetary + environmental + resource + capacity costs
        ↓
Potential interventions
        ↓
Net social benefit
```

A simplified mathematical structure:

\[
Infrastructure_i
\rightarrow
Friction_i
\rightarrow
P(Recycle_i)
\rightarrow
MisSorting_i
\rightarrow
SocialCost_i
\]

where:

\[
MisSorting_i =
WasteGenerated_i \times [1-P(Recycle_i)]
\]

and:

\[
SocialCost_i =
MisSorting_i \times MSC_m
\]

with \(MSC_m\) the marginal or attributable social cost of mis-sorting material \(m\).

---

# 5. Important conceptual distinction: “access” is not the same as practical accessibility

A household can technically have access to a recycling point while still facing strong recycling friction.

Example:

```text
Residual-waste bin: 20 metres away
Glass recycling point: 550 metres away
```

Institutionally, the resident has access to both.

Economically, however, the private cost of using the recycling stream is much higher.

This motivates a **recycling friction index**.

A simple first version:

\[
F_{ik}
=
T^{recycling}_{ik}
-
T^{residual}_{i}
\]

where:

- \(i\) = household/building/population cell
- \(k\) = material stream
- \(T\) = walking time

Other possible versions:

\[
F_{ik} =
D^{recycling}_{ik} - D^{residual}_{i}
\]

or eventually:

\[
F_{ik} =
f(
walking\ time,
slope,
detour,
storage\ burden,
container\ reliability,
overflow,
opening/access,
street\ geometry
)
\]

The project should initially keep the index simple and transparent, then test more elaborate specifications if useful.

---

# 6. First empirical question: for how many people is recycling “not worth it”?

The phrase “not worth it” must be defined rigorously.

Several versions should be explored.

## 6.1 Absolute accessibility threshold

Examples:

- recycling point more than 5 minutes away;
- more than 10 minutes away;
- more than 250 m;
- more than 500 m.

Useful descriptively, but arbitrary.

## 6.2 Relative inconvenience

Compare recycling access to residual-waste access.

Example:

\[
F_i =
T^{recycle}_i - T^{residual}_i
\]

This may be more behaviourally meaningful than absolute distance.

## 6.3 Behaviourally defined threshold

Preferred long-run approach:

\[
P(Recycle_i) = f(F_i)
\]

Then “not worth it” is not treated as a hard cutoff.

Instead, accessibility is translated into a predicted recycling probability.

Example:

```text
Low friction → predicted recycling probability 85%
Moderate friction → 65%
High friction → 40%
Very high friction → 20%
```

The exact function must be estimated or calibrated, not invented.

---

# 7. Initial scope by waste stream

## Priority streams for the main project

### Glass
Strong candidate because:

- glass is heavy;
- collection points can be relatively sparse;
- wrong disposal adds weight to residual waste;
- recycling has clear material and environmental value;
- transport and container logistics are important.

### Paper / cardboard / packaging
Also important because:

- relatively large volumes;
- accessibility may differ from food-waste infrastructure;
- material recovery value exists;
- space/volume in residual bins matters.

## Potential later streams

- aluminium;
- metals;
- plastic packaging;
- textiles;
- food waste;
- mixed recyclables.

## Food waste

Food waste is highly interesting but should probably remain a **separate project stream** because it introduces different treatment technologies and behavioural issues.

However, the same spatial infrastructure can later support:

- food-waste collection analysis;
- composting;
- anaerobic digestion;
- biogas;
- restaurant food-waste mapping.

---

# 8. Important side hypothesis already observed

An initial qualitative observation is that **food-waste PAVs may be more regularly distributed in central Aix than glass/paper collection points**, potentially because food-waste containers are relatively compact and easier to install.

This should not be assumed.

It should be measured.

Possible comparison metrics by waste stream \(k\):

\[
MedianDistance_k
\]

\[
P(Distance_k < 100m)
\]

\[
P(Distance_k < 250m)
\]

\[
P(Distance_k < 500m)
\]

and:

\[
PopulationWeightedDistance_k =
\frac{\sum_i Pop_i D_{ik}}{\sum_i Pop_i}
\]

This could reveal systematic differences in accessibility across waste streams.

---

# 9. Spatial component

The project should begin by building a detailed spatial representation of the commune.

## 9.1 Spatial units

Possible units:

- individual buildings;
- residential addresses;
- 100 m or 200 m grid cells;
- IRIS zones;
- street segments;
- neighbourhoods.

Preferred approach:

**building-level or high-resolution grid analysis**, then aggregate upward.

## 9.2 Pedestrian network

Recycling accessibility must be calculated over the actual pedestrian network.

Not:

```text
straight-line distance
```

but:

```text
building → actual walkable streets → recycling point
```

This is especially important in Aix because:

- narrow historic streets;
- pedestrianized areas;
- non-grid street patterns;
- barriers;
- limited crossings;
- slopes;
- urban morphology.

## 9.3 Vehicle network

A second network should eventually model waste collection trucks.

Relevant restrictions include:

- one-way streets;
- pedestrian areas;
- width restrictions;
- time restrictions;
- turning constraints;
- road closures;
- traffic;
- access to containers;
- truck size;
- vehicle capacity;
- collection time per stop.

This vehicle network becomes especially important in later optimisation work.

---

# 10. Traffic and street-network changes

A major side insight is that small changes in road design can have large effects on waste logistics.

Examples:

- a road becomes one-way;
- a street is pedestrianized;
- construction closes a link;
- a turning restriction is introduced;
- a collection point moves across an intersection;
- access-hour restrictions change.

A useful future metric:

\[
Criticality_e =
C(G-e)-C(G)
\]

where:

- \(G\) = existing road network;
- \(e\) = a road segment;
- \(C(G)\) = collection cost under the original network.

This would identify road segments whose closure or directional change has a disproportionate impact on waste-collection cost.

This is potentially its own later project:

**“Street Network Criticality and Municipal Waste Collection Costs.”**

---

# 11. Phase-by-phase roadmap

---

## Phase 0 — Formal research framing

### Objectives

- define the central question;
- select initial waste streams;
- define study boundary;
- specify terminology;
- create research log;
- create data dictionary;
- define reproducibility rules.

### Deliverables

- project brief;
- preliminary literature map;
- data inventory;
- assumptions register;
- open-questions register.

---

## Phase 1 — Build the Aix Waste Spatial Database

### Objective

Create a reproducible spatial database of the recycling system.

### Core layers

#### Waste infrastructure

- glass PAVs;
- paper/cardboard PAVs;
- packaging/multimaterial PAVs;
- food-waste PAVs;
- composting sites;
- residual-waste bins if obtainable;
- déchèteries;
- transfer stations;
- treatment facilities.

#### Population and buildings

- building footprints;
- residential addresses;
- population grids;
- IRIS demographic data;
- potentially household structure.

#### Networks

- pedestrian network;
- street/road network;
- elevation/slope;
- pedestrian zones;
- one-way streets;
- vehicle restrictions.

#### Administrative geography

- commune boundary;
- IRIS;
- neighbourhoods;
- collection sectors if obtainable.

### Suggested file structure

```text
aix_waste_project/
│
├── 00_admin/
├── 01_sources/
│   ├── raw/
│   ├── metadata/
│   └── archive/
├── 02_data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── spatial/
├── 03_scripts/
│   ├── ingestion/
│   ├── cleaning/
│   ├── gis/
│   ├── network/
│   ├── modelling/
│   └── validation/
├── 04_outputs/
│   ├── maps/
│   ├── tables/
│   ├── figures/
│   └── dashboard/
├── 05_research/
│   ├── literature/
│   ├── notes/
│   ├── assumptions/
│   └── methodology/
├── 06_policy/
│   ├── municipality_requests/
│   ├── brief/
│   └── presentation/
└── README.md
```

### Recommended formats

- GeoPackage for easy GIS use;
- GeoParquet for scalable computation;
- CSV only for simple non-spatial tables;
- DuckDB/PostGIS later if scale requires it.

### Tools

- QGIS;
- Python;
- GeoPandas;
- Shapely;
- OSMnx;
- NetworkX;
- Rasterio;
- DuckDB;
- possibly PostGIS later.

---

# 12. Phase 1 outputs

The first useful outputs should exist before any behavioural/economic modelling.

## Maps

1. All recycling points by stream.
2. Nearest glass recycling point by residential location.
3. Nearest paper/packaging point.
4. Walking time to recycling.
5. Population within:
   - 100 m;
   - 250 m;
   - 500 m;
   - 750 m.
6. Recycling friction:
   - recycling time minus residual-waste time.
7. Population-weighted accessibility.
8. Spatial inequality in recycling access.

## Descriptive statistics

For each waste stream:

```text
Number of PAVs
Population per PAV
Median distance
Mean population-weighted distance
90th percentile distance
Share of population within 100 m
Share within 250 m
Share within 500 m
Maximum observed network distance
```

---

# 13. Phase 2 — Behavioural relationship

## Core question

Does recycling accessibility affect actual recycling behaviour?

The target quantity is:

\[
\frac{\partial Recycling}{\partial Accessibility}
\]

### Possible evidence hierarchy

#### Level 1 — Literature calibration

Use credible estimates from prior empirical studies.

Advantages:

- immediately feasible;
- creates a first model.

Disadvantages:

- external validity concerns.

#### Level 2 — Cross-sectional Aix data

If recycling tonnage exists at sufficiently granular scale:

\[
RecyclingRate_j =
\alpha +
\beta Accessibility_j +
X_j \gamma +
\epsilon_j
\]

Potential controls:

- income;
- housing type;
- density;
- age;
- tourism;
- car ownership;
- household structure;
- commercial activity;
- neighbourhood fixed effects where appropriate.

#### Level 3 — Historical infrastructure variation

Exploit:

- new PAV installation;
- removal;
- relocation;
- service expansion.

Possible designs:

- before/after;
- difference-in-differences;
- event study;
- matched comparison areas.

#### Level 4 — Operational data

Potentially request from the Métropole:

- weight per PAV;
- weight per route;
- fill sensor data;
- collection frequency;
- historical infrastructure;
- route-level residual waste;
- waste characterisation audits.

This would greatly strengthen the project.

---

# 14. Phase 3 — Estimate mis-sorted recyclable waste

For location \(i\), material \(m\):

\[
MisSorted_{im}
=
GeneratedWaste_{im}
\times
[1-P(Recycle_{im})]
\]

The specific object of interest is the amount of **avoidable mis-sorting attributable to recycling friction**.

A possible counterfactual:

\[
AvoidableMisSorting_{im}
=
WasteGenerated_{im}
\times
\left[
P(Recycle|low\ friction)
-
P(Recycle|observed\ friction)
\right]
\]

This separates:

- total non-recycling;
- the component plausibly associated with spatial inconvenience.

### Main output

A map of:

> **Estimated kilograms or tonnes of recyclable material entering residual waste because of recycling friction.**

---

# 15. Phase 4 — Social cost accounting

The project should avoid collapsing everything immediately into one number.

The cost should be decomposed.

## 15.1 Monetary cost

Possible components:

- residual-waste treatment cost;
- recycling treatment cost;
- collection cost;
- sorting cost;
- resale/recovery value;
- taxes/fees;
- avoided treatment cost.

## 15.2 Environmental cost

Possible components:

- greenhouse-gas emissions;
- energy use;
- virgin-material extraction;
- manufacturing impacts;
- air pollution;
- incineration impacts;
- landfill impacts.

## 15.3 Physical system cost

Possible components:

- tonnes added to residual waste;
- volume occupied;
- collection capacity;
- treatment capacity;
- incinerator capacity;
- landfill space.

## 15.4 Opportunity cost

This is central.

Mis-sorted recyclable material means:

\[
RecoveredResource = 0
\]

instead of:

\[
RecoveredResource > 0
\]

The project should explicitly value the foregone recycling pathway.

---

# 16. Important cost distinction: marginal vs attributable vs system cost

Do not claim that one bottle directly causes an entire extra truck journey.

Three cost concepts should be kept separate.

## 16.1 Marginal cost

What changes when one additional object is mis-sorted?

Likely dominated by:

- lost recycling/material value;
- environmental opportunity cost;
- very small marginal treatment effects.

## 16.2 Attributable average cost

At larger scale:

```text
10,000 households
× repeated mis-sorting
= significant tonnage
```

A share of collection/treatment expenditure can be allocated to this tonnage.

## 16.3 System cost

At thresholds, extra waste causes discrete changes:

- extra route;
- extra truck;
- extra worker-hours;
- extra unloading;
- treatment capacity expansion.

This non-linearity could become important later.

---

# 17. Phase 5 — Map the cost of recycling friction

Combine:

\[
Population
\times
WasteGeneration
\times
BehaviouralResponse
\times
SocialCost
\]

to estimate:

\[
SocialCost_i
\]

for every spatial unit.

Potential map:

> **Estimated annual social cost of recycling friction by hectare / grid cell / neighbourhood.**

This is likely one of the strongest policy-facing outputs.

It allows prioritisation.

A poorly served area with 50 residents may matter less than a moderately poorly served area with 2,000 residents.

---

# 18. Phase 6 — Policy scenarios

Only after the problem has been measured should the project investigate solutions.

Potential scenarios:

## Infrastructure expansion

- +5 recycling points;
- +10;
- +25;
- +50.

## Relocation

Move existing low-value points to higher-impact locations.

## Smaller urban containers

Especially in dense/pedestrian areas.

## Multi-stream points

Combine several streams where feasible.

## Door-to-door collection

Target high-density zones where PAV access is poor.

## Mobile collection

Scheduled temporary points.

## Collection frequency changes

Alter servicing rather than infrastructure count.

## Information / behavioural interventions

If geography is not the primary barrier.

## Hybrid interventions

Different solutions by neighbourhood type.

---

# 19. Phase 7 — Optimisation

The long-run municipal planning problem can be written as:

\[
\min_x
\{
HouseholdFrictionCost
+
MisSortingCost
+
CollectionCost
+
InfrastructureCost
\}
\]

subject to:

- road access;
- public-space constraints;
- collection capacity;
- container capacity;
- truck capacity;
- service frequency;
- budget;
- noise;
- heritage constraints;
- pedestrian access.

This becomes a **location-allocation / facility-location / vehicle-routing** problem.

Potential outputs:

- optimal new PAV locations;
- optimal relocations;
- cost per additional tonne recycled;
- cost per tonne CO₂e avoided;
- social benefit per euro spent.

---

# 20. Phase 8 — Waste collection logistics

The optimisation should ultimately consider the collection operator.

A new recycling point may:

```text
reduce household walking distance
but
increase truck kilometres
```

or vice versa.

The project should therefore eventually model:

\[
NetBenefit_j
=
AvoidedMisSorting_j
-
CollectionCost_j
-
InfrastructureCost_j
\]

Truck routing should account for:

- one-way roads;
- traffic;
- pedestrian zones;
- width;
- turning restrictions;
- collection windows;
- capacity.

---

# 21. Phase 9 — Uncertainty and robustness

This project will rely on behavioural and cost assumptions.

Avoid false precision.

Sensitivity analysis should vary:

- behavioural response to distance;
- waste generation;
- material composition;
- cost per tonne;
- carbon value;
- material prices;
- collection cost;
- infrastructure cost;
- treatment pathway;
- container utilisation.

Possible methods:

- scenario analysis;
- confidence intervals;
- Monte Carlo simulation;
- low / central / high assumptions.

Final estimates should ideally be expressed as ranges.

---

# 22. AI agent role

AI agents should be used where they add genuine value.

The objective is not “use agents everywhere.”

## Strong agent use cases

### Literature extraction

Agents can collect and structure:

- behavioural elasticities;
- recycling-distance studies;
- cost estimates;
- lifecycle coefficients;
- waste-generation coefficients.

### Municipal document mining

Search:

- RPQS reports;
- council deliberations;
- procurement documents;
- waste strategies;
- annual reports;
- budget documents;
- technical appendices.

### Historical reconstruction

Agents can identify:

- installation dates;
- infrastructure expansions;
- removed/replaced points;
- policy changes.

### Data enrichment

Agents can structure fragmented information about:

- treatment facilities;
- container types;
- service providers;
- route restrictions;
- collection schedules.

### Evidence register

Every extracted parameter should be stored with provenance.

Example schema:

```text
parameter_id
variable
value
unit
material
geography
year
source_url
source_title
page
quote_or_evidence
extraction_method
confidence
review_status
```

## What agents should NOT do

Do not allow the model to directly invent:

- waste tonnage;
- behaviour;
- restaurant output;
- recycling rates;
- costs;
- routes.

Agents should primarily:

```text
discover → extract → structure → cite
```

Then deterministic code should:

```text
calculate → model → validate → map
```

---

# 23. Data-quality principles

The project should maintain an explicit distinction between:

```text
OBSERVED
ESTIMATED
IMPUTED
SIMULATED
ASSUMED
```

Every variable should ideally have:

```text
value
source
date
method
confidence
```

Potential confidence categories:

```text
A = direct administrative measurement
B = high-quality official estimate
C = modelled from observed local inputs
D = external literature calibration
E = exploratory assumption
```

---

# 24. Important municipal data requests

Potential future request to Aix / Métropole:

## Infrastructure

- complete geocoded PAV inventory;
- creation date;
- removal date;
- capacity;
- waste stream;
- service frequency;
- access characteristics.

## Collection

- collection sectors;
- routes;
- route frequency;
- route distance;
- vehicle type;
- vehicle capacity;
- staff time;
- fuel/energy consumption;
- collection cost.

## Tonnage

- weight per PAV if available;
- weight per route;
- monthly tonnage;
- residual-waste tonnage by sector;
- glass tonnage by sector;
- packaging/paper tonnage.

## Quality

- contamination rates;
- waste composition studies;
- OMR characterisation;
- recyclables found in residual waste.

## Operations

- overflow incidents;
- complaints;
- maintenance;
- sensor data;
- access failures.

These data may determine how causal the final project can become.

---

# 25. Candidate academic questions

The project can generate multiple papers.

## Paper 1 — Main project

**The Geography and Social Cost of Recycling Friction: Evidence from Aix-en-Provence**

Core question:

How does spatial access to recycling infrastructure affect expected recycling behaviour and the resulting social cost of mis-sorted waste?

---

## Paper 2 — Infrastructure inequality

**Unequal Access to Recycling Infrastructure in a Pedestrian City**

Focus:

- spatial distribution;
- population-weighted access;
- neighbourhood inequality;
- comparison of waste streams.

---

## Paper 3 — Behaviour

**Does Distance to Recycling Infrastructure Reduce Recycling Participation?**

Requires better tonnage/behaviour data.

---

## Paper 4 — Optimisation

**Optimal Siting of Municipal Recycling Infrastructure under Household and Collection Costs**

Focus:

- facility location;
- pedestrian access;
- truck routing;
- cost minimisation.

---

## Paper 5 — Street network

**Street Network Criticality and Municipal Waste Collection Costs**

Focus:

- one-way streets;
- pedestrianisation;
- closures;
- route disruption;
- logistics resilience.

---

# 26. Separate but related project: restaurant food waste

This should remain a distinct project.

Potential objective:

> Build a geospatial estimate of restaurant food-waste generation in Aix and assess collection, composting, or anaerobic-digestion options.

Possible data:

- SIRENE restaurants;
- restaurant type;
- seating capacity;
- opening hours;
- services;
- cuisine;
- buffet/takeaway;
- waste coefficients.

Agentic component:

Agents gather observable establishment characteristics.

Then deterministic models estimate:

\[
Meals_r
\]

and:

\[
FoodWaste_r
\]

Potential output:

> **Estimated kg restaurant food waste per hectare/day.**

This can later connect to:

- dedicated commercial collection;
- compost;
- biogas;
- treatment-location optimisation.

---

# 27. Separate but related concept: waste as underexploited resource

A broader motivation is that some waste streams contain recoverable material or energy.

Food waste, for example, can potentially produce:

- compost;
- biogas;
- biomethane;
- electricity;
- heat;
- digestate.

Important principle:

```text
avoid waste first
then recover unavoidable waste
then allocate recovered resources efficiently
```

This should remain background motivation for the main recycling-friction project rather than dominate it.

---

# 28. Possible municipal relevance

The project should ultimately be able to answer questions a mayor or waste-service director can use.

Examples:

- How many residents have poor recycling access?
- Which neighbourhoods face the highest recycling friction?
- How many tonnes are plausibly lost because of that friction?
- What does this cost?
- Which materials matter most?
- Where would an extra PAV have the greatest impact?
- Is adding a bin actually better than relocating one?
- Where would door-to-door collection be more efficient?
- How do pedestrianisation and one-way streets affect collection cost?
- What is the marginal social benefit of reducing recycling distance?
- Which interventions have the lowest cost per extra tonne recycled?

The policy brief should avoid:

```text
“the city needs more bins”
```

unless the analysis supports that conclusion.

---

# 29. Target final deliverables

## 1. Research-grade spatial database

Working title:

```text
AIX_WASTE_SPATIAL_DB
```

Should be:

- reproducible;
- documented;
- source-traceable;
- versioned.

## 2. Spatial atlas / interactive map

Possible layers:

- PAVs;
- buildings;
- population;
- walking distance;
- friction;
- estimated mis-sorting;
- social cost;
- proposed intervention sites.

## 3. Academic research paper

Working title:

**The Geography and Social Cost of Recycling Friction: Evidence from Aix-en-Provence**

## 4. Municipal policy brief

Target:

8–12 pages.

Structure:

1. problem;
2. maps;
3. estimated scale;
4. costs;
5. intervention scenarios;
6. recommendations;
7. data improvements.

## 5. Reproducible code repository

Contains:

- ingestion;
- cleaning;
- network analysis;
- modelling;
- validation;
- figures.

---

# 30. What would make the project strong academically

The project becomes substantially stronger if it moves beyond:

```text
distance to bin
```

and establishes:

```text
distance / friction
→ behaviour
→ material loss
→ social cost
```

The strongest empirical improvement would be obtaining:

- PAV-level tonnage;
- route-level tonnage;
- historical infrastructure changes;
- OMR composition data.

These could support causal or quasi-causal analysis.

---

# 31. What would make the project useful politically

A policy-facing version should communicate:

```text
WHERE?
HOW MANY PEOPLE?
HOW MUCH WASTE?
HOW MUCH DOES IT COST?
WHAT CAN BE DONE?
WHAT DOES EACH OPTION COST?
```

Maps should do most of the communication.

A strong final result might look like:

> “X% of Aix residents live in areas where the walking cost of recycling glass exceeds [defined threshold]. Under the estimated behavioural response, this corresponds to approximately Y–Z tonnes/year of avoidable glass mis-sorting, with estimated annual social costs of A–B. Ten targeted infrastructure changes could reduce this by C% at an estimated cost of D.”

Numbers above are placeholders only.

---

# 32. Immediate next step

## First concrete objective

**Produce a population-weighted map of walking accessibility to glass and paper/packaging recycling across the commune of Aix-en-Provence.**

This should be the first milestone.

### Tasks

1. Acquire PAV dataset.
2. Acquire commune boundary.
3. Acquire building footprints.
4. Acquire population grid.
5. Download pedestrian network.
6. Clean and classify PAVs by waste stream.
7. Snap PAVs and buildings/grid centroids to network.
8. Calculate shortest walking path.
9. Generate accessibility metrics.
10. Produce first maps.
11. Identify data gaps.
12. Compare glass, paper/packaging, and food-waste accessibility descriptively.

### Initial outputs

```text
MAP_01_All_PAVs
MAP_02_Glass_Access
MAP_03_Paper_Access
MAP_04_FoodWaste_Access
MAP_05_Recycling_Friction
TABLE_01_Accessibility_By_Stream
DATA_GAP_REGISTER.md
```

---

# 33. Immediate literature work

Literature search should focus on:

## Behaviour

- distance to recycling points;
- convenience and recycling;
- drop-off vs kerbside collection;
- recycling participation;
- transaction costs of sorting;
- household waste behaviour.

## Spatial

- facility location for recycling;
- accessibility models;
- network-distance recycling;
- pedestrian accessibility;
- recycling infrastructure inequality.

## Economics

- marginal cost of waste collection;
- cost of municipal recycling;
- recycling externalities;
- landfill/incineration externalities;
- value of recovered materials.

## Logistics

- waste vehicle routing;
- one-way streets;
- pedestrian zones;
- urban collection;
- routing under capacity constraints.

## Lifecycle

- glass recycling;
- paper/cardboard;
- aluminium;
- plastics;
- environmental impacts by treatment pathway.

---

# 34. Open questions register

The following questions are unresolved and should remain explicit.

## Behaviour

- What is the best functional form for \(P(Recycle|Friction)\)?
- Is distance or relative inconvenience more important?
- How much does storage burden matter?
- Does household type affect response?

## Data

- Are residual-waste bin locations publicly available?
- Are PAV-level weights available?
- Are historical PAV changes available?
- Are collection sectors available?
- Does the Métropole have contamination data?
- Are OMR composition audits spatially disaggregated?

## Economics

- Which cost concept is appropriate: marginal, average, or long-run?
- How should infrastructure capital cost be annualised?
- How should environmental costs be monetised?
- Should lost material value use market price or avoided-production value?

## Geography

- Should the initial unit be building, grid, or IRIS?
- How should tourist populations be treated?
- How should student populations be treated?
- How should second homes be handled?

## Policy

- What constraints limit PAV siting?
- Are noise concerns important for glass?
- Are heritage rules important in central Aix?
- What road-access restrictions affect collection?

---

# 35. Guiding research principles

1. **Do not assume the answer.**
2. **Do not equate nominal access with practical access.**
3. **Use actual network distance where possible.**
4. **Separate observed data from estimated data.**
5. **Separate behavioural assumptions from measured relationships.**
6. **Do not treat one bottle as causing an entire truck trip.**
7. **Distinguish marginal, average, and system costs.**
8. **Keep material-specific costs separate.**
9. **Use agents for extraction, not invention.**
10. **Make every important coefficient traceable.**
11. **Prefer ranges over false precision.**
12. **Build a dataset reusable for later projects.**
13. **Design outputs that are academically credible and municipally legible.**

---

# 36. Working project summary for an AI/local agent

You are assisting with a research project on the spatial economics of municipal recycling in Aix-en-Provence.

The core objective is to determine whether recycling infrastructure is sufficiently inconvenient for some residents that otherwise recyclable waste is placed in residual waste, estimate how much recyclable material is lost because of this friction, value the resulting monetary/environmental/resource costs, and eventually evaluate alternative municipal interventions.

The project should initially focus on glass and paper/packaging.

The first major task is to build a high-quality spatial dataset containing recycling infrastructure, population, buildings, and pedestrian networks, then calculate actual walking accessibility to recycling points.

Do not assume that more recycling bins are necessarily optimal. Later stages should compare household accessibility benefits against infrastructure and collection costs.

Keep the following causal chain central:

```text
Infrastructure
→ Recycling friction
→ Behaviour
→ Mis-sorted material
→ Social cost
→ Policy intervention
```

The project should remain highly reproducible.

When gathering data:

- preserve original sources;
- record provenance;
- distinguish observed vs estimated values;
- avoid hallucinated data;
- use deterministic scripts for calculations;
- create confidence fields for extracted parameters.

The immediate milestone is:

> **A population-weighted spatial map of walking access to glass and paper/packaging recycling across Aix-en-Provence, with comparison to food-waste PAV accessibility where useful.**

From there, build toward:

1. behavioural calibration;
2. mis-sorting estimation;
3. social-cost accounting;
4. intervention scenarios;
5. location optimisation;
6. truck-routing analysis.

The project may later generate several distinct research papers, but the shared spatial database should be designed from the beginning to support them.

---

# 37. Short version

```text
QUESTION:
How much does poor spatial access to recycling cause avoidable mis-sorting in Aix, what does that cost society, and what should the city do about it?

FIRST STEP:
Map actual walking access to recycling infrastructure for the Aix population.

SECOND:
Estimate how accessibility affects recycling behaviour.

THIRD:
Estimate tonnes of recyclable material lost because of accessibility.

FOURTH:
Value the monetary, environmental, material, transport and capacity costs.

FIFTH:
Test alternative municipal systems.

LONG RUN:
Optimise bin placement and collection routes jointly.
```

---

# 38. Project status

**Current stage:** concept → data feasibility / spatial database design

**Next operational task:** build the Aix PAV + population + pedestrian-network baseline.

