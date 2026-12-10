# Figure source map

Reference numbers match the dataset citations in Section 5.1. All files named in the plotting input column are in `figures/data/`. For the POM–OPV device records, the article list identifies the original studies associated with the selected OPV-DB entries. [Data citations](README.md#data-releases) · [Plotting tables](../figures/data/) · [Original device studies](pom_opv_studies.csv)

## Figure 14. POM–OPV and POM data

| Panel | Data source | Plotting input | Construction |
|---|---|---|---|
| 14A | OPV-DB v1.1.0 [3] with POM record labels | `opv_archive.csv`, `opv_screening.csv` | Hexagonal bins use 38,478 records with 0 ≤ J<sub>SC</sub> ≤ 32 mA cm⁻² and 0.25 ≤ V<sub>OC</sub> ≤ 1.35 V. The 91 POM records are overlaid |
| 14B | OPV-DB v1.1.0 [3] with POM record labels | `opv_archive.csv`, `opv_screening.csv` | Background cells count devices per donor–acceptor pair. Circle area is proportional to the number of POM records for that pair. The POM subset has 20 pairs |
| 14C | OPV-DB v1.1.0 [3] and the [21 original POM–OPV studies](pom_opv_studies.csv) | `opv_archive.csv`, `opv_screening.csv` | PCE values are displayed within each DOI group. The panel includes 91 POM devices and 50 comparator records |
| 14D | POM-DB [4] | `pom_db_structures.json` | For each element, count the number of clusters containing it. The 1,936 clusters cover 62 elements |
| 14E | POMs-GibbsNet [6] | `gibbsnet_thermochemistry.csv` | The horizontal axis is atom count and the vertical axis is `G - E`. Colour encodes net charge. The plot uses 1,625 graph records |
| 14F | POMSyn v2 [7] | `pomsyn_v2_steps.json` | Sort 405 procedures by sequence length and show the operation category at each step. The corpus contains 3,743 operations |

## Figure 15. Data coverage gaps

| Panel | Data source | Plotting input | Construction |
|---|---|---|---|
| 15A | OPV-DB v1.1.0 [3] with POM record labels | `opv_archive.csv`, `opv_screening.csv` | Plot field presence for 91 POM devices. Colours distinguish populated fields, blank fields and interface quantities without dedicated fields in the source schema |
| 15B | OPV-DB v1.1.0 [3] with POM record labels | `opv_archive.csv`, `opv_screening.csv` | Calculate the percentage of rows with both fields present. The upper triangle is the full archive. The lower triangle and diagonal are the POM subset |
| 15C | OPV-DB v1.1.0 [3] with POM record labels | `opv_archive.csv`, `opv_screening.csv` | Count devices and distinct DOIs for each donor–acceptor pair. Seven of the 20 POM pairs occur in at least two studies |
| 15D | POM-DB [4] | `pom_db_structures.json` | Count records per topology cluster. Of 892 topology clusters, 617 contain one record |
| 15E | POM-DB [4] and Curated-POMs [5] | `pom_db_structures.json`, `curated_pom_formulas.json` | Deduplicate using element counts and net charge. The union has 3,602 keys, of which 57 occur in both databases |
| 15F | POMSyn v2 [7] | `pomsyn_v2_steps.json` | Calculate reporting rates within each operation type. A structured pH value occurs in 45 of the 134 pH-adjustment steps |
