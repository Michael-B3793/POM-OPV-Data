"""Build a six-panel figure on available POM–OPV and POM data."""

from collections import Counter, defaultdict
import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap, LogNorm, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import NullLocator
import numpy as np


WIDTH_MM = 183
HEIGHT_MM = 157
INK = "#192C42"
MUTED = "#536877"
QUIET = "#698090"
GRID = "#D8E3E9"
MISSING = "#EAF0F3"
NAVY = "#274C71"
TEAL = "#167C82"
ACCENT = "#AF5429"
COOL_CMAP = LinearSegmentedColormap.from_list(
    "record density", ["#E5F0F0", "#BED8D8", "#73AFB1", "#348D92", "#165D6E", "#16374F"],
)
OPV_DOI = "https://doi.org/10.5281/zenodo.22177960"
POM_DB_DOI = "https://doi.org/10.5281/zenodo.20370381"
SYN_SOURCE = "https://github.com/digital-chemistry/pomsyn/tree/cb082177f07662d6f23a51e0e215ad5848f9296e/data/v2"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": 6.0,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.edgecolor": MUTED,
    "axes.linewidth": 0.52,
    "axes.labelsize": 6.0,
    "axes.labelpad": 2.7,
    "axes.axisbelow": True,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 5.6,
    "ytick.labelsize": 5.6,
    "xtick.major.width": 0.48,
    "ytick.major.width": 0.48,
    "xtick.major.size": 2.1,
    "ytick.major.size": 2.1,
    "xtick.major.pad": 2.6,
    "ytick.major.pad": 2.6,
    "legend.fontsize": 5.4,
    "legend.frameon": False,
    "mathtext.fontset": "dejavusans",
    "mathtext.default": "regular",
    "savefig.facecolor": "white",
    "figure.facecolor": "white",
})


def paths():
    figures = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=figures / "data")
    parser.add_argument("--output-dir", type=Path, default=figures / "reproduced")
    parser.add_argument("--dpi", type=int, default=600)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / Path(__file__).stem.removeprefix("plot_")
    return args, output.with_suffix(".png")


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_inputs(data_dir):
    archive = read_table(data_dir / "opv_archive.csv")
    labels = read_table(data_dir / "opv_screening.csv")
    by_id = {row["id"]: row for row in archive}
    if len(by_id) != len(archive) or len({row["id"] for row in labels}) != len(labels):
        raise ValueError("Duplicate OPV record identifiers found.")
    screening = []
    for label in labels:
        record = by_id.get(label["id"])
        if record is None or record["doi_norm"] != label["doi_norm"]:
            raise ValueError("OPV archive and screening table are from different releases.")
        screening.append({**record, "selection_class": label["selection_class"]})
    identified = [row for row in screening if row["selection_class"] == "pom"]
    return archive, screening, identified


def finite(value):
    try:
        v = float(value)
    except (ValueError, TypeError):
        return np.nan
    return v if np.isfinite(v) else np.nan


def populated(value):
    return str(value).strip().lower() not in ("", "none", "na", "n/a", "nan", "unknown", "-", "–", "—")


def active_pair(row):
    donor = (row["donor_canonical"] or row["donor"]).strip()
    acceptor = (row["acceptor_canonical"] or row["acceptor"]).strip()
    return (donor, acceptor) if populated(donor) and populated(acceptor) else None


def axes_mm(fig, x, y, w, h):
    return fig.add_axes((x / WIDTH_MM, y / HEIGHT_MM, w / WIDTH_MM, h / HEIGHT_MM))


def text_mm(fig, x, y, text, **style):
    return fig.text(x / WIDTH_MM, y / HEIGHT_MM, text, va="center", **style)


def panel(fig, left, right, y, letter, title):
    text_mm(fig, left, y, letter, size=9.8, weight="bold", color="#121A21")
    text_mm(fig, (left + right) / 2 + 1.7, y, title, ha="center",
            size=8.7, weight="bold", color="#121A21")


def axis_style(ax, grid="both"):
    ax.spines[["top", "right"]].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.42)


def flat_axis(ax):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", which="both", length=0, pad=2.0)
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())


def count_scale(fig, artist, x, y, w, label, ticks):
    cax = axes_mm(fig, x, y, w, 1.9)
    bar = fig.colorbar(artist, cax=cax, orientation="horizontal")
    bar.outline.set_visible(False)
    bar.set_ticks(ticks)
    bar.set_ticklabels([f"{n:g}" if n < 1000 else f"{int(n):,}" for n in ticks])
    bar.ax.tick_params(axis="x", labelsize=5.0, pad=1.0, length=1.5)
    bar.ax.xaxis.set_minor_locator(NullLocator())
    text_mm(fig, x + w + 1.6, y + 0.92, label, size=5.15, color=MUTED)


def marker_legend(fig, x, y, w, handles, cols):
    ax = axes_mm(fig, x, y, w, 6)
    ax.set_axis_off()
    ax.legend(handles=handles, ncols=cols, loc="center left", borderaxespad=0,
              handlelength=1.2, handletextpad=0.45, columnspacing=1.1, fontsize=5.4)


def save(fig, file, dpi, title, source, description):
    fig.savefig(file, dpi=dpi, metadata={"Title": title, "Source": source, "Description": description})
    plt.close(fig)
    print(file)

GIBBS_DOI = "https://doi.org/10.1002/jcc.70510"

OPERATIONS = (
    ("Add / dissolve", "#287E8C", {"add", "dissolve"}),
    ("Heat / cool", "#CF8D4E", {"heat", "cool"}),
    ("Stir / wait", "#486D9B", {"stir", "wait"}),
    ("Adjust pH", "#A45268", {"adjust ph"}),
    ("Crystallize", "#655581", {"crystallize"}),
    ("Work-up", "#98B585", {"filter", "wash", "dry", "evaporate", "separate", "precipitate",
                           "extract", "decant", "centrifuge"}),
    ("Other", "#AEB9C5", set()),
)


def performance_landscape(fig, archive, identified):
    x, y = np.array([(finite(r["jsc"]), finite(r["voc"])) for r in archive]).T
    px, py = np.array([(finite(r["jsc"]), finite(r["voc"])) for r in identified]).T
    keep = (x >= 0) & (x <= 32) & (y >= 0.25) & (y <= 1.35)
    pkeep = (px >= 0) & (px <= 32) & (py >= 0.25) & (py <= 1.35)
    panel(fig, 4, 59.5, 152.5, "A", "OPV device performance")
    ax = axes_mm(fig, 11.6, 111.0, 48.4, 37.9)
    background = ax.hexbin(x[keep], y[keep], gridsize=(46, 36), extent=(0, 32, 0.25, 1.35),
                          mincnt=1, cmap=COOL_CMAP, norm=LogNorm(), linewidths=0.06,
                          edgecolors="face", zorder=2)
    ax.scatter(px[pkeep], py[pkeep], s=8.7, marker="o", facecolor="#F6CB98", edgecolor=ACCENT,
               linewidth=0.45, alpha=0.95, zorder=5)
    ax.set(xlim=(0, 32), ylim=(0.25, 1.35), xlabel=r"$J_{\mathrm{SC}}$ (mA cm$^{-2}$)",
           ylabel=r"$V_{\mathrm{OC}}$ (V)")
    ax.set_xticks([0, 10, 20, 30])
    ax.set_yticks([0.3, 0.5, 0.7, 0.9, 1.1, 1.3])
    axis_style(ax, None)
    count_scale(fig, background, 11.8, 100.7, 22.5, "Records per hexagon", [1, 10, 100])
    ax.scatter([], [], s=8.7, facecolor="#F6CB98", edgecolor=ACCENT, linewidth=0.45, label="POM")
    ax.legend(loc="upper left", fontsize=5.35, handletextpad=0.2, borderaxespad=0.3,
              frameon=True, facecolor="white", edgecolor="none", framealpha=0.92)


def active_layer_matrix(fig, archive, identified):
    base = Counter(pair for r in archive if (pair := active_pair(r)))
    pom = Counter(pair for r in identified if (pair := active_pair(r)))
    donor_counts = Counter()
    acceptor_counts = Counter()
    for (donor, acceptor), n in pom.items():
        donor_counts[donor] += n
        acceptor_counts[acceptor] += n
    donors = [name for name, _ in sorted(donor_counts.items(), key=lambda kv: (-kv[1], kv[0]))][:10]
    acceptors = [name for name, _ in sorted(acceptor_counts.items(), key=lambda kv: (-kv[1], kv[0]))][:12]
    matrix = np.array([[base[(d, a)] for a in acceptors] for d in donors])
    dots = [(j, i, pom[(d, a)]) for i, d in enumerate(donors) for j, a in enumerate(acceptors)
            if pom[(d, a)]]
    panel(fig, 63.5, 120, 152.5, "B", "POM active-layer pairs")
    ax = axes_mm(fig, 75.6, 114.7, 43.8, 34.2)
    palette = COOL_CMAP.copy()
    palette.set_bad(MISSING)
    norm = LogNorm(vmin=1, vmax=matrix.max())
    view = ax.imshow(np.ma.masked_less_equal(matrix, 0), norm=norm, cmap=palette,
                     aspect="auto", interpolation="none")
    for j, i, n in dots:
        ax.scatter(j, i, s=3.0 * n, color="#F4D1A7", edgecolor=ACCENT,
                   linewidth=0.56, zorder=5)
    abbr = {"FTCC-Br:BTP-CY": "FTCC-Br mix"}
    ax.set_yticks(range(len(donors)), donors, fontsize=5.25)
    ax.set_xticks(range(len(acceptors)), [abbr.get(a, a) for a in acceptors],
                  rotation=67, ha="right", rotation_mode="anchor", fontsize=5.1)
    flat_axis(ax)
    for j in np.arange(-0.5, len(acceptors), 1):
        ax.axvline(j, color="white", linewidth=0.45)
    for i in np.arange(-0.5, len(donors), 1):
        ax.axhline(i, color="white", linewidth=0.45)
    count_scale(fig, view, 75.6, 100.7, 15.8, "Archive", [1, 10, 100, 1000])
    key = axes_mm(fig, 106.8, 99.8, 12.5, 4)
    key.set_axis_off()
    key.set(xlim=(0, 12.5), ylim=(0, 4))
    key.scatter(1.7, 2, s=9, facecolor="#F4D1A7", edgecolor=ACCENT, linewidth=0.55)
    key.text(3.0, 2, "POM", va="center", fontsize=5.1, color=MUTED)


def same_article_series(fig, screening, identified):
    poms_by_doi = defaultdict(list)
    for row in identified:
        poms_by_doi[row["doi_norm"]].append(row)
    ranked = sorted(poms_by_doi, key=lambda doi: (-max(finite(r["pce"]) for r in poms_by_doi[doi]), doi))
    selected = defaultdict(list)
    for row in screening:
        if row["doi_norm"] in poms_by_doi and row["selection_class"] in ("pom", "same_study_comparison"):
            selected[row["doi_norm"]].append(row)
    panel(fig, 123, 178, 152.5, "C", "Within-study PCE")
    ax = axes_mm(fig, 130.1, 111.0, 48.0, 37.9)
    for rank, doi in enumerate(ranked, 1):
        if rank % 2 == 0:
            ax.axhspan(rank - 0.5, rank + 0.5, color="#F2F6F8", zorder=0, linewidth=0)
        rows = selected[doi]
        for name, marker, face, edge, offset in [
            ("same_study_comparison", "s", "white", NAVY, 0.17),
            ("pom", "o", "#F6CB98", ACCENT, -0.16),
        ]:
            pce = [finite(r["pce"]) for r in rows if r["selection_class"] == name]
            ax.scatter(pce, [rank + offset] * len(pce), s=7.3, marker=marker,
                       facecolors=face, edgecolors=edge, linewidths=0.47, zorder=4)
    ax.set(xlim=(-0.25, 22), ylim=(len(ranked) + 0.5, 0.5), xlabel="Reported PCE (%)",
           ylabel="Article rank")
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_yticks([1, 5, 10, 15, len(ranked)])
    axis_style(ax, "x")
    marker_legend(fig, 126.2, 98.5, 49, [
        Line2D([], [], ls="none", marker="o", ms=3, mfc="#F6CB98", mec=ACCENT, mew=0.55, label="POM"),
        Line2D([], [], ls="none", marker="s", ms=2.9, mfc="white", mec=NAVY, mew=0.55, label="Same-study comparison"),
    ], 2)


PERIODS = [
    "H . . . . . . . . . . . . . . . . He",
    "Li Be . . . . . . . . . . B C N O F Ne",
    "Na Mg . . . . . . . . . . Al Si P S Cl Ar",
    "K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr",
    "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe",
    "Cs Ba Ln Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn",
    "Fr Ra An Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og",
    ". . La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu .",
    ". . Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr .",
]


def tile_foreground(rgb):
    def luminance(colour):
        return sum(w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
                   for v, w in zip(colour, (0.2126, 0.7152, 0.0722)))

    level = luminance(rgb[:3])
    dark = luminance((25 / 255, 44 / 255, 66 / 255))
    return "white" if 1.05 / (level + 0.05) > (level + 0.05) / (dark + 0.05) else INK


def periodic_table(fig, records):
    panel(fig, 4, 178, 94.6, "D", "Elemental coverage in POM-DB")
    counts = Counter(element for r in records for element, n in r["contains_elements"].items() if n > 0)
    cmap = LinearSegmentedColormap.from_list("periods", ["#E6EFF2", "#AFCDD2", "#4DA0A2", "#0E606A"])
    norm = LogNorm(vmin=1, vmax=max(counts.values()))
    ax = axes_mm(fig, 6.2, 43.1, 170.4, 48.7)
    ax.set(xlim=(0, 18), ylim=(-0.05, 9.41))
    ax.set_axis_off()
    for i, period in enumerate(PERIODS):
        for j, symbol in enumerate(period.split()):
            if symbol == ".":
                continue
            y = 8.48 - i - (0.22 if i > 6 else 0)
            n = counts[symbol]
            fill = cmap(norm(n)) if n else "#EDF1F3"
            ink = tile_foreground(fill) if n else "#657987"
            is_series = symbol in {"Ln", "An"}
            ax.add_patch(Rectangle((j + 0.054, y), 0.892, 0.902,
                                   facecolor="none" if is_series else fill,
                                   edgecolor=GRID if is_series else "none", linewidth=0.5))
            ax.text(j + 0.5, y + (0.64 if n else 0.46), symbol,
                    ha="center", va="center", color=ink, fontsize=6.15,
                    weight="bold" if n or is_series else "normal")
            if n:
                ax.text(j + 0.5, y + 0.224, f"{n:,}", ha="center", va="center",
                        color=ink, fontsize=5.05)
    count_scale(fig, plt.cm.ScalarMappable(norm=norm, cmap=cmap),
                40.6, 82.4, 31.5, "Cluster records", [1, 10, 100, 1000])
    key = axes_mm(fig, 93.0, 80.99, 13.0, 4.7)
    key.set(xlim=(0, 13), ylim=(0, 4.7))
    key.set_axis_off()
    key.add_patch(Rectangle((0.5, 1.19), 2.85, 2.15, facecolor="#EDF1F3",
                            edgecolor=GRID, linewidth=0.45))
    key.text(4.1, 2.27, "0", va="center", fontsize=5.3, color=MUTED)


def thermochemistry(fig, graph_rows):
    array = np.array([[finite(row[k]) for k in
                       ("atom_count", "net_charge", "gibbs_energy", "electronic_energy")] for row in graph_rows])
    keep = np.all(np.isfinite(array), axis=1) & (array[:, 0] > 0)
    n_atoms, charge, g, e = array[keep].T
    delta = g - e
    panel(fig, 4, 88, 40.6, "E", "Calculated thermochemistry")
    ax = axes_mm(fig, 13.4, 9.4, 65.2, 28.0)
    colour = LinearSegmentedColormap.from_list("charge", ["#233D66", "#4488A2", "#69B5A1", "#DCAA61"])
    view = ax.scatter(n_atoms, delta, c=charge, cmap=colour, norm=Normalize(-16, 2),
                      s=6.7, edgecolors="none", alpha=0.73, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("symlog", linthresh=30)
    ax.set(xlim=(4.5, 225), ylim=(-20, 380),
           xlabel="Atoms per graph", ylabel=r"$G-E$ (kcal mol$^{-1}$)")
    ax.set_xticks([5, 10, 20, 50, 100, 200], ["5", "10", "20", "50", "100", "200"])
    ax.set_yticks([-15, 0, 15, 30, 100, 300], ["−15", "0", "15", "30", "100", "300"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.axhline(0, color="#AABCC8", linewidth=0.63)
    axis_style(ax)
    charge_bar = plt.cm.ScalarMappable(norm=view.norm, cmap=colour)
    charge_ax = axes_mm(fig, 81.8, 13.1, 1.75, 22.8)
    colourbar = fig.colorbar(charge_bar, cax=charge_ax)
    colourbar.set_ticks([-16, -10, -4, 2])
    colourbar.ax.tick_params(labelsize=5.0, length=1.25, pad=1.2)
    colourbar.outline.set_visible(False)
    colourbar.ax.yaxis.set_minor_locator(NullLocator())
    colourbar.set_label("Charge (e)", fontsize=5.1, labelpad=1.8)


def operation_group(value):
    first_word = value.strip().casefold().split(maxsplit=1)
    if not first_word:
        return len(OPERATIONS)
    name = "adjust ph" if value.strip().casefold().startswith("adjust ph") else first_word[0]
    return next((i + 1 for i, (_, _, tokens) in enumerate(OPERATIONS) if name in tokens), len(OPERATIONS))


def sequence_landscape(fig, procedures):
    sequences = sorted(((row["procedure_information"]["id"], row["procedure_steps"])
                        for row in procedures), key=lambda item: (len(item[1]), item[0]))
    max_steps = max(len(steps) for _, steps in sequences)
    image = np.zeros((len(sequences), max_steps), dtype=int)
    for i, (_, steps) in enumerate(sequences):
        for j, step in enumerate(steps):
            image[i, j] = operation_group(step["unit_operation"])
    panel(fig, 94, 178, 40.6, "F", "Literature synthesis sequences")
    ax = axes_mm(fig, 104.0, 9.4, 72.3, 28.0)
    cmap = ListedColormap(["#F1F5F6", *(colour for _, colour, _ in OPERATIONS)])
    norm = BoundaryNorm(np.arange(-0.5, len(OPERATIONS) + 1.5), cmap.N)
    ax.imshow(image, interpolation="none", cmap=cmap, norm=norm, origin="upper",
              aspect="auto", extent=(0.5, max_steps + 0.5, len(sequences), 0))
    ax.set(xlabel="Step order", ylabel="Procedures by length")
    ax.set_xticks([1, 10, 20, 30, max_steps])
    ax.set_yticks([0, 100, 200, 300, len(sequences)])
    axis_style(ax, None)
    ax.legend(handles=[Patch(facecolor=c, label=name) for name, c, _ in OPERATIONS],
              ncols=2, loc="upper right", bbox_to_anchor=(0.995, 0.983),
              borderaxespad=0, columnspacing=0.85, handlelength=0.95, handletextpad=0.45,
              fontsize=5.25)


def main():
    args, output = paths()
    archive, screened, direct = read_inputs(args.data_dir)
    records = list(read_json(args.data_dir / "pom_db_structures.json").values())
    graph = read_table(args.data_dir / "gibbsnet_thermochemistry.csv")
    procedures = read_json(args.data_dir / "pomsyn_v2_steps.json")["procedures"]
    fig = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
    performance_landscape(fig, archive, direct)
    active_layer_matrix(fig, archive, direct)
    same_article_series(fig, screened, direct)
    periodic_table(fig, records)
    thermochemistry(fig, graph)
    sequence_landscape(fig, procedures)
    save(fig, output, args.dpi, "Existing data for POM interface research",
         f"{OPV_DOI} {POM_DB_DOI} {GIBBS_DOI} {SYN_SOURCE}",
         "Six panels quantify published OPV devices, POM-OPV records, elemental coverage, DFT and synthesis data.")


if __name__ == "__main__":
    main()
