# Data and code for Figures 14 and 15

This repository accompanies Section 5.1 of a review on polyoxometalates (POMs) in organic photovoltaics (OPV). Figure 14 summarizes available device, cluster, thermochemistry and synthesis data. Figure 15 examines their coverage across records, fields and studies.

The figures use five third-party datasets. The release manifest credits each dataset to its original creators and records its version and terms of reuse. The device-source table links the plotted POM–OPV records to their original articles by DOI. [Data releases](online_databases/README.md) · [Original device studies](references/pom_opv_studies.csv)

| Directory | Contents |
|---|---|
| [online_databases](online_databases/) | Source files, release identifiers, licence terms and checksums |
| [figures](figures/) | Plotting tables, Python scripts and manuscript PNGs |
| [references](references/) | Data citations, panel-level provenance and original device studies |
| [supplementary_data](supplementary_data/) | Additional data tables and source literature for Section 5.1 |

## Reproduce the figures

Use Python 3.12 and run the following commands from the repository root.

~~~bash
python -m pip install -r figures/requirements.txt
python figures/scripts/plot_figure_14.py
python figures/scripts/plot_figure_15.py
~~~

The scripts read the included plotting tables and write PNGs to `figures/reproduced/`. [Figure 14](figures/images/figure_14.png) · [Figure 15](figures/images/figure_15.png) · [Panel source map](references/figure_sources.md)
