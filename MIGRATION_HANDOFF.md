# Migration handoff — Aix recycling accessibility

Prepared 2026-11-17 for private GitHub migration to another machine.

## Current state

Real spatial data, routing code, QGIS packages and results are preserved. Field access, collection outcomes and infrastructure histories gate economic analysis. Existing source snapshots and outputs were not regenerated.

## Read first

AI_HANDOFF_CURRENT.md; NEXT_RESEARCH_DECISION.md; qgis/v03/README_V03.md; qgis/v03/FIELD_GUIDE.md

## Restart

Read the field protocol and decision file. Recreate the Python environment from requirements-lock.txt as appropriate. Existing validators can rewrite outputs; use a fresh work directory. Obtain actual field/administrative evidence before econometrics.

Clone this repository, inspect local AGENTS.md files, recreate the documented environment, and use repository-relative working directories. Historical documents may contain old Windows paths; they are preserved as provenance. Some browser/QGIS artifacts may need path repair on the destination.

## Preservation and validation

Source files were copied without edits and SHA-256 checked. MIGRATION_MANIFEST.csv records the copied/extracted bytes. Migration checks establish file integrity, not scientific validity or runtime reproducibility. No research pipeline or historic test suite was rerun. Existing source folders remain untouched. Caches, installed environments, Git metadata and local agent settings are excluded. This is a new snapshot history.

## Data and rights

Private research backup only. Original source licences, citation and access restrictions still apply; no new blanket licence is granted. Consult existing source registers. IPUMS microdata are excluded from CD_EMPIR; see DATA_RESTORE.md there.
