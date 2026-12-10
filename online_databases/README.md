# Online databases

These releases supply the data plotted in Figures 14 and 15. The manifest identifies the original creators, source links, release identifiers and SHA-256 checksums of the included archives or primary data files. Reference numbers match Section 5.1 of the review. [Source manifest](sources.csv) · [Data citations](../references/README.md)

| Dataset | Original creators | Source release | Included file | Upstream licence |
|---|---|---|---|---|
| [3] OPV-DB | Jiangjie Qiu and Xuan Yang | [Zenodo 1.1.0](https://zenodo.org/records/22177960) | [Release archive](opv_db/opvdb_2026_q3.zip) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [4] POM-DB | Aleksandar Kondinski | [Zenodo 1.0.1](https://zenodo.org/records/20370381) | [Release archive](pom_db/pom-db-v1.0.0.zip) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for data and documentation. MIT for code |
| [5] Curated-POMs | Aleksandar Kondinski, Nadiia Gumerova and Annette Rompel | [Pinned repository snapshot](https://github.com/digital-chemistry/Curated_POMs/tree/0e150cce734df5d89154f4b06f51a78813e3175b) | [Source archive](curated_poms/Curated_POMs.zip) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [6] POMs-GibbsNet | Jordi Buils, Carles Bo and David Balcells | [Graphs at the pinned revision](https://gitlab.com/JBuils/poms-gibbsnet/-/tree/7aa3813d134fe87c24ff0ac50ab80ece021982b3/graphs) | [GML graph archive](poms_gibbsnet/POMs-GibbsNet_graphs.zip) | [AGPL-3.0 notice from the upstream repository](poms_gibbsnet/LICENSE.txt) |
| [7] POMSyn v2 | Jan Leodolter, E. Duvanova, Annette Rompel, Nadiia I. Gumerova and Aleksandar Kondinski | [Version 2 at the pinned revision](https://github.com/digital-chemistry/pomsyn/tree/cb082177f07662d6f23a51e0e215ad5848f9296e/data/v2) | [Procedure corpus and file index](pomsyn_v2/README.md) | [CC BY 4.0 for the version 2 data](pomsyn_v2/LICENSE) |

The Zenodo 1.0.1 release of POM-DB retains the archive filename `pom-db-v1.0.0.zip`. The two Zenodo archives match their release checksums. The plotting extracts retain the attribution and applicable terms of their upstream data.

OPV-DB attributes material-reference curation to Yuan-Fang Li's data deposit. This credit applies at the OPV-DB release level. Individual device measurements are attributed through the article DOIs. [Li data deposit](https://doi.org/10.5281/zenodo.16784519) · [OPV-DB release and third-party attribution](https://zenodo.org/records/22177960) · [Original device studies](../references/pom_opv_studies.csv)

## Record counts

The five primary tables comprise 45,948 records across the releases. They include 39,998 OPV device records, 1,936 experimental POM cluster records, 1,984 curated formula records, 1,625 computed graphs and 405 synthesis procedures. POM-DB also links 6,329 material records. The POMSyn procedures contain 3,743 ordered operations. The GibbsNet article reports an analysis subset of 1,419 structures from 19 chemical systems. [GibbsNet article](https://doi.org/10.1002/jcc.70510)
