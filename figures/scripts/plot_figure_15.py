"""Build a six-panel figure on POM interface data gaps and collection targets."""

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
HEIGHT_MM = 128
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

CURATED_DOI = "https://doi.org/10.3390/data9110124"
FULL_FIELDS = (
    (r"$V_{\mathrm{OC}}$", ("voc",)), (r"$J_{\mathrm{SC}}$", ("jsc",)), ("Fill factor", ("ff",)), ("PCE", ("pce",)),
    ("Mean PCE", ("pce_avg",)), ("D/A SMILES", ("donor_smiles", "acceptor_smiles")),
    ("Layer stack string", ("device_structure",)), ("HTL", ("htl",)), ("ETL", ("etl",)),
    ("Solvent", ("solvent",)), ("Anneal temperature", ("annealing_temp",)),
    ("Active-layer thickness", ("active_layer_thickness",)), ("Donor:acceptor ratio", ("d_a_ratio",)),
    ("Additive identity", ("additive",)), ("Additive amount", ("additive_ratio",)),
)
INTERFACE_FIELDS = ("Contact XPS / UPS", "Vertical transport", "Film coverage", "Device batch IDs")
JOINT_FIELDS = (
    ("Mean PCE", ("pce_avg",)), ("D/A SMILES", ("donor_smiles", "acceptor_smiles")),
    ("Stack", ("device_structure",)), ("HTL", ("htl",)), ("ETL", ("etl",)),
    ("Solvent", ("solvent",)), ("Anneal T", ("annealing_temp",)),
    ("Thickness", ("active_layer_thickness",)), ("D:A ratio", ("d_a_ratio",)),
)
GAP_CMAP = LinearSegmentedColormap.from_list(
    "completeness", ["#F0F4F6", "#CADFE0", "#7EBBBC", "#248690", "#15485D"],
)


def presence(rows, fields):
    return np.array([[all(populated(row[key]) for key in keys) for _, keys in fields] for row in rows],
                    dtype=np.int32)


def record_reporting(fig, identified):
    by_paper = Counter(r["doi_norm"] for r in identified)
    rows = sorted(identified, key=lambda r: (-by_paper[r["doi_norm"]], r["doi_norm"], int(r["id"])))
    matrix = presence(rows, FULL_FIELDS).T
    missing_schema = np.full((len(INTERFACE_FIELDS), len(rows)), 2)
    displayed = np.vstack([matrix, missing_schema])
    labels = [label for label, _ in FULL_FIELDS] + list(INTERFACE_FIELDS)
    panel(fig, 4, 59.5, 123, "A", "Device data coverage")
    ax = axes_mm(fig, 22.0, 78.1, 33.5, 41.5)
    view = ListedColormap([MISSING, TEAL, "#F1DACC"])
    ax.imshow(displayed, norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5], view.N), cmap=view,
              interpolation="none", aspect="auto", origin="upper")
    ax.set_xticks([])
    ax.set_yticks(range(len(labels)), labels, fontsize=5.0)
    ax.set_xlabel("Records within papers")
    flat_axis(ax)
    for col in range(1, len(rows)):
        if rows[col]["doi_norm"] != rows[col - 1]["doi_norm"]:
            ax.vlines(col - 0.5, -0.5, len(FULL_FIELDS) - 0.5, color="white", linewidth=0.49)
    for pos in (3.5, 8.5, len(FULL_FIELDS) - 0.5):
        ax.axhline(pos, color="white", linewidth=0.8)
    for i, value in enumerate(matrix.sum(axis=1)):
        ax.text(len(rows) + 1.4, i, str(value), color=INK,
                ha="left", va="center", fontsize=5.05, clip_on=False)
    for i in range(len(FULL_FIELDS), len(labels)):
        ax.text(len(rows) + 1.4, i, "—", color=ACCENT, ha="left", va="center", fontsize=5.05, clip_on=False)
    marker_legend(fig, 8.0, 68.4, 48, [
        Patch(facecolor=TEAL, label="Populated"), Patch(facecolor=MISSING, label="Blank"),
        Patch(facecolor="#F1DACC", label="No dedicated field"),
    ], 3)


def joint_reporting(fig, archive, identified):
    base = presence(archive, JOINT_FIELDS)
    poms = presence(identified, JOINT_FIELDS)
    base_pct = 100.0 * (base.T @ base) / len(base)
    pom_pct = 100.0 * (poms.T @ poms) / len(poms)
    paired = np.tril(pom_pct) + np.triu(base_pct, 1)
    panel(fig, 63.5, 120, 123, "B", "Joint field coverage")
    ax = axes_mm(fig, 72.4, 82.8, 44.2, 36.8)
    view = ax.imshow(paired, vmin=0, vmax=100, cmap=GAP_CMAP, interpolation="none",
                     aspect="auto", origin="upper")
    labels = [t[0] for t in JOINT_FIELDS]
    pos = range(len(labels))
    ax.set_yticks(pos, labels, fontsize=5.15)
    ax.set_xticks(pos, labels, fontsize=5.1, rotation=62, ha="right", rotation_mode="anchor")
    flat_axis(ax)
    edges = np.arange(-0.5, len(labels), 1)
    ax.vlines(edges, -0.5, len(labels) - 0.5, color="white", linewidth=0.4)
    ax.hlines(edges, -0.5, len(labels) - 0.5, color="white", linewidth=0.4)
    for i, j in np.ndindex(paired.shape):
        val = paired[i, j]
        ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=5.0,
                color="white" if val > 66 else INK)
    # The diagonal is the prevalence of one field in the POM subset.
    for i in pos:
        ax.add_patch(Rectangle((i - 0.48, i - 0.48), 0.96, 0.96, fill=False,
                               edgecolor="#688292", linewidth=0.55))
    key_ax = axes_mm(fig, 72.4, 69.6, 17, 1.8)
    colourbar = fig.colorbar(view, cax=key_ax, orientation="horizontal")
    colourbar.set_ticks([0, 50, 100], labels=["0", "50", "100%"])
    colourbar.ax.tick_params(labelsize=5.0, length=1.5, pad=1)
    colourbar.outline.set_visible(False)
    text_mm(fig, 90.9, 70.3, r"OPV-DB $\nearrow$  POM $\swarrow$", size=5.15, color=MUTED)


def pair_counts(rows):
    counts = Counter()
    references = defaultdict(set)
    for row in rows:
        pair = active_pair(row)
        doi = row["doi_norm"].strip()
        if pair is not None and populated(doi):
            counts[pair] += 1
            references[pair].add(doi)
    return np.array([(n, len(references[p])) for p, n in counts.items()], dtype=int)


def article_replication(fig, archive, identified):
    full = pair_counts(archive)
    direct = pair_counts(identified)
    panel(fig, 123, 178, 123, "C", "Cross-study support")
    x_max = max(full[:, 0]) * 1.25
    y_max = max(full[:, 1]) * 1.28
    xedges = np.geomspace(0.78, x_max, 29)
    yedges = np.geomspace(0.78, y_max, 25)
    matrix = np.histogram2d(full[:, 0], full[:, 1], bins=(xedges, yedges))[0].T
    dots = Counter(map(tuple, direct))
    dx, dy = np.array(list(dots)).T
    sizes = [7.5 + 4.0 * (n - 1) for n in dots.values()]
    ax = axes_mm(fig, 129.9, 79.8, 48.5, 39.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    image = ax.pcolormesh(xedges, yedges, np.ma.masked_less_equal(matrix, 0), shading="flat",
                          cmap=COOL_CMAP, norm=LogNorm(vmin=1, vmax=matrix.max()), zorder=1)
    ax.plot([1, y_max], [1, y_max], color="#ACBDCA", lw=0.52, ls="--", zorder=0)
    ax.scatter(dx, dy, s=sizes, marker="D", facecolor="#F6CB98", edgecolor=ACCENT,
               linewidth=0.5, zorder=4, label="POM pairs")
    ax.set(xlim=(xedges[0], xedges[-1]), ylim=(yedges[0], yedges[-1]), xlabel="Device records per pair",
           ylabel="Distinct sources per pair")
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    ticks = [1, 10, 100, 1000]
    ticks = [v for v in ticks if v < y_max]
    ax.set_yticks(ticks, [f"{v:,}" for v in ticks])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.legend(loc="upper left", borderaxespad=0.3, handletextpad=0.3,
              frameon=True, facecolor="white", edgecolor="none", framealpha=0.90)
    axis_style(ax, None)
    count_scale(fig, image, 129.9, 69.6, 18.1, "Pairs per bin", [1, 10, 100, 1000])


def topology_support(fig, db):
    counts = sorted(Counter(x["topology_clustering"]["cluster_label"] for x in db.values()).values(), reverse=True)
    panel(fig, 4, 59.5, 59.9, "D", "Records per topology")
    cols = 32
    rows = int(np.ceil(len(counts) / cols))
    values = np.zeros(rows * cols, dtype=int)
    values[: len(counts)] = np.digitize(counts, [1, 2, 4, 10])
    matrix = values.reshape(rows, cols)
    ax = axes_mm(fig, 7.5, 14.9, 48.7, 39.4)
    palette = ListedColormap(["white", "#D18659", "#ABD3CD", "#4A9C9B", "#234D70"])
    norm = BoundaryNorm(np.arange(-0.5, 5.5), palette.N)
    ax.pcolormesh(np.arange(cols + 1), np.arange(rows + 1), matrix,
                  cmap=palette, norm=norm, edgecolors="white", linewidth=0.22, shading="flat")
    ax.set(xlim=(0, cols), ylim=(rows, 0))
    ax.set_axis_off()
    keys = [Patch(facecolor=palette(code), label=name) for code, name in
            [(4, "≥10"), (3, "4–9"), (2, "2–3"), (1, "1")]]
    marker_legend(fig, 8.1, 5.0, 47, keys, 4)


def signature(composition, charge):
    if not composition or not np.isfinite(finite(charge)):
        return None
    return tuple(sorted((k, float(v)) for k, v in composition.items() if float(v) > 0)), float(charge)


def signature_group(key):
    subset = {elem for elem, _ in key[0]} & {"Mo", "W", "V"}
    if len(subset) > 1:
        return 3
    if not subset:
        return 4
    return {"Mo": 0, "W": 1, "V": 2}[next(iter(subset))]


def overlap_matrix(fig, db, curated):
    a = {signature(r["contains_elements"], r["charge"]) for r in db.values()} - {None}
    b = {signature(r["Contains Elements"], r["Charge"]) for r in curated.values()} - {None}
    only_a, shared, only_b = a - b, a & b, b - a
    groups = ((only_a, "POM-DB only"), (shared, "Both"), (only_b, "Curated only"))
    panel(fig, 63.5, 120, 59.9, "E", "Composition–charge overlap")
    boundaries = [-16, -12, -9, -6, -4, -2, 0]
    labels = ["<−16", "−16 to <−12", "−12 to <−9", "−9 to <−6",
              "−6 to <−4", "−4 to <−2", "−2 to <0", "≥0"]
    mat = np.zeros((len(labels), 15), dtype=int)
    for i, (records, _) in enumerate(groups):
        for r in records:
            z = np.searchsorted(boundaries, r[1], side="right")
            mat[z, i * 5 + signature_group(r)] += 1
    ax = axes_mm(fig, 82.8, 17.0, 35.4, 35.5)
    palette = COOL_CMAP.copy()
    palette.set_bad(MISSING)
    image = ax.imshow(np.ma.masked_less_equal(mat, 0), origin="upper", aspect="auto",
                      norm=LogNorm(vmin=1, vmax=mat.max()), cmap=palette, interpolation="none")
    ax.set_yticks(range(len(labels)), labels, fontsize=5.05)
    ax.set_xticks(range(15), ["Mo", "W", "V", "Mix", "Other"] * 3, fontsize=5.0, rotation=90)
    flat_axis(ax)
    ax.vlines(np.arange(-0.5, 15, 1), -0.5, len(labels) - 0.5, color="white", linewidth=0.35)
    ax.hlines(np.arange(-0.5, len(labels), 1), -0.5, 14.5, color="white", linewidth=0.35)
    for edge in (4.5, 9.5):
        ax.axvline(edge, color="#6C899A", linewidth=0.58)
    for j, (_, label) in enumerate(groups):
        ax.text(j * 5 + 2, -0.87, label, ha="center", va="bottom", fontsize=5.1,
                color=ACCENT if j == 1 else INK)
    text_mm(fig, 66.9, 52.8, "Charge (e)", size=5.15, color=MUTED)
    count_scale(fig, image, 83, 3.7, 17.5, "Unique keys", [1, 10, 100])


def nonempty(item):
    if item is None or item == [] or item == {}:
        return False
    return populated(item)


def step_present(step, keys):
    return any(nonempty(step.get(key)) for key in keys)


def reagent_amount(step):
    uses = step.get("reagent_usage")
    return isinstance(uses, list) and any(isinstance(r, dict) and nonempty(r.get("amount")) for r in uses)


def synthesis_fields(fig, procedures):
    operations = ("Add", "Dissolve", "Heat", "Stir", "Cool", "Adjust pH", "Wait", "Evaporate",
                  "Filter", "Wash", "Dry", "Crystallize", "Other")
    dat = defaultdict(list)
    for p in procedures:
        for step in p["procedure_steps"]:
            label = step["unit_operation"]
            if label.casefold().startswith("adjust ph"):
                name = "Adjust pH"
            else:
                words = label.split(maxsplit=1)
                name = words[0].capitalize() if words else "Other"
            dat[name if name in operations else "Other"].append(step)
    fields = [
        ("Reagent qty", reagent_amount),
        ("Time", lambda st: step_present(st, ("time", "duration"))),
        ("Temp.", lambda st: step_present(st, ("temperature", "cooling_temperature"))),
        ("pH", lambda st: step_present(st, ("ph", "pH", "target_ph"))),
        ("Atm./press.", lambda st: step_present(st, ("atmosphere", "pressure"))),
        ("Rate", lambda st: step_present(st, ("rate", "addition_rate", "cooling_rate"))),
    ]
    counts = [len(dat[op]) for op in operations]
    slots = [[100 * sum(fn(s) for s in dat[op]) / len(dat[op]) if dat[op] else 0 for _, fn in fields]
             for op in operations]
    panel(fig, 123, 178, 59.9, "F", "Synthesis condition coverage")
    ax = axes_mm(fig, 143, 17.0, 32.0, 37.1)
    view = ax.imshow(slots, vmin=0, vmax=100, cmap=GAP_CMAP, interpolation="none",
                     aspect="auto", origin="upper")
    ax.set_yticks(range(len(operations)), [f"{name}   {n:,}" for name, n in zip(operations, counts)], fontsize=5.1)
    ax.set_xticks(range(len(fields)), [label for label, _ in fields], fontsize=5.0, rotation=55,
                  ha="right", rotation_mode="anchor")
    flat_axis(ax)
    ax.vlines(np.arange(-0.5, len(fields), 1), -0.5, len(operations) - 0.5, color="white", linewidth=0.43)
    ax.hlines(np.arange(-0.5, len(operations), 1), -0.5, len(fields) - 0.5, color="white", linewidth=0.43)
    for i, j in np.ndindex(np.shape(slots)):
        val = slots[i][j]
        msg = "·" if val == 0 else "<1" if val < 1 else f"{val:.0f}"
        ax.text(j, i, msg, ha="center", va="center", fontsize=5.0,
                color="white" if val > 66 else QUIET if val == 0 else INK)
    count_scale(fig, view, 143, 3.7, 16.0, "% of steps", [0, 50, 100])


def main():
    args, output = paths()
    archive, _, direct = read_inputs(args.data_dir)
    db = read_json(args.data_dir / "pom_db_structures.json")
    curated = read_json(args.data_dir / "curated_pom_formulas.json")
    procedures = read_json(args.data_dir / "pomsyn_v2_steps.json")["procedures"]
    fig = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
    record_reporting(fig, direct)
    joint_reporting(fig, archive, direct)
    article_replication(fig, archive, direct)
    topology_support(fig, db)
    overlap_matrix(fig, db, curated)
    synthesis_fields(fig, procedures)
    save(fig, output, args.dpi, "Coverage gaps and collection targets for POM interface research",
         f"{OPV_DOI} {POM_DB_DOI} {CURATED_DOI} {SYN_SOURCE}",
         "Observed field missingness, reporting intersections, cross-DOI pair support, topology sparsity, composition–charge matches and structured synthesis fields.")


if __name__ == "__main__":
    main()
