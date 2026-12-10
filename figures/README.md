# Figure data and scripts

The [Figure 14](images/figure_14.png) and [Figure 15](images/figure_15.png) PNGs are the reference figures from the manuscript. Run [plot_figure_14.py](scripts/plot_figure_14.py) and [plot_figure_15.py](scripts/plot_figure_15.py) as shown in the [root README](../README.md). Both scripts read the tables below. The default export is a 600 dpi PNG. Arial is the first-choice font, with Liberation Sans and DejaVu Sans as fallbacks.

## Plotting inputs

| File | Rows or records | Source | Fields used in the figures |
|---|---:|---|---|
| [opv_archive.csv](data/opv_archive.csv) | 39,998 | OPV-DB v1.1.0 [3] | OPV-DB identifiers, DOIs, original and canonical donor and acceptor labels, photovoltaic metrics and selected reporting fields |
| [opv_screening.csv](data/opv_screening.csv) | 160 | Selection labels keyed to OPV-DB v1.1.0 [3] | OPV-DB record ID and normalized DOI with a screening label from the review's literature curation |
| [pom_db_structures.json](data/pom_db_structures.json) | 1,936 | POM-DB v1.0.1 [4] | POM-DB structure IDs, element counts, net charge and topology cluster labels |
| [curated_pom_formulas.json](data/curated_pom_formulas.json) | 1,984 | Curated-POMs [5] | Curated-POMs formula IDs, element counts and net charge |
| [gibbsnet_thermochemistry.csv](data/gibbsnet_thermochemistry.csv) | 1,625 | POMs-GibbsNet graph files [6] | Graph identifiers, atom count, net charge, Gibbs energy and electronic energy in the source representation |
| [pomsyn_v2_steps.json](data/pomsyn_v2_steps.json) | 405 | POMSyn v2 [7] | POMSyn procedure IDs and 3,743 ordered operations, with the structured fields used to calculate reporting coverage |

The screening table contains 91 `pom` records, 51 `same_study_comparison` candidates and 18 `unverified` candidates. The scripts join it to the source table on record ID and check that the normalized DOI also matches. The same-study panel selects comparator records whose DOI occurs in the confirmed POM subset, yielding 50 comparator records.

Device metrics follow OPV-DB conventions. `V_OC` is in V, `J_SC` is in mA cm⁻², and FF and PCE are percentages. Figure 14E uses `G - E` from the GibbsNet source energy fields. The composition–charge key for Figure 15E is the sorted element-count vector paired with net charge.

The five data extracts select the fields required by the plotting scripts. Release versions, original creators and reuse terms are recorded in the source manifest. [Source manifest](../online_databases/README.md) · [Panel source map](../references/figure_sources.md)
