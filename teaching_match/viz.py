"""
viz.py — intermediate-results charts for Teaching Match (Module 2).

Pure functions: DataFrames in, Altair charts out. No Streamlit, no model, no student data.
Altair ships with Streamlit, so nothing extra needs to be installed.

Privacy: only course names, department names and similarity scores are drawn.
No instructor names, no 課程目標 text, no student-level rows.
"""

import numpy as np
import pandas as pd
import altair as alt

try:                                    # 4,189 points > Altair's default 5,000-row guard is fine,
    alt.data_transformers.disable_max_rows()   # but lift it anyway so a larger corpus still works
except Exception:
    pass

ACCENT = "#d62728"      # highlighted results
MUTED = "#c9ced6"       # background courses
TOP_DEPTS = 12          # departments coloured individually when "Department" colouring is on


def _short(s: str, n: int = 46) -> str:
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"


# ── Step 1-2: where do the results sit among all courses? ─────────────────────
def build_map_frame(meta: pd.DataFrame, coords: pd.DataFrame) -> pd.DataFrame:
    """
    meta   : one row per course with 課程鍵, name_zh, name_en, dept, level, lang
    coords : 課程鍵, x, y   (umap_coords.csv)
    """
    m = meta.merge(coords, on="課程鍵", how="inner")
    return m


def umap_chart(
    base: pd.DataFrame,
    results: pd.DataFrame,
    color_by: str = "none",
    height: int = 520,
) -> alt.Chart:
    """
    base    : build_map_frame() output (all 4,189 courses)
    results : top-N rows with 課程鍵, rank, sim (similarity)
    color_by: "none" | "dept" | "level" | "lang"
    """
    b = base.copy()
    b["name_en_s"] = b["name_en"].map(_short)

    # background colouring
    if color_by in ("dept", "level", "lang"):
        col = {"dept": "dept", "level": "level", "lang": "lang"}[color_by]
        b["group"] = b[col].fillna("(unknown)").astype(str)
        if color_by == "dept":
            top = b["group"].value_counts().head(TOP_DEPTS).index
            b["group"] = np.where(b["group"].isin(top), b["group"], "Other departments")
        legend_title = {"dept": "Department", "level": "Level", "lang": "Language"}[color_by]
        names = sorted(g for g in b["group"].unique() if g not in ("Other departments", "(unknown)"))
        grey = [g for g in ("Other departments", "(unknown)") if g in set(b["group"])]
        palette = (["#4c78a8", "#f58518", "#e45756", "#72b7b2", "#54a24b", "#eeca3b",
                    "#b279a2", "#ff9da6", "#9d755d", "#79706e", "#bab0ac", "#86bcb6",
                    "#d67195", "#8cd17d", "#499894"] * 3)[: len(names)]
        color = alt.Color("group:N", title=legend_title,
                          scale=alt.Scale(domain=names + grey, range=palette + ["#d9dce1"] * len(grey)),
                          legend=alt.Legend(orient="bottom", columns=3, labelLimit=260))
        opacity = alt.value(0.55)
        size = alt.value(18)
    else:
        color = alt.value(MUTED)
        opacity = alt.value(0.7)
        size = alt.value(14)

    tip = [
        alt.Tooltip("name_en:N", title="Course (EN)"),
        alt.Tooltip("name_zh:N", title="Course (中文)"),
        alt.Tooltip("dept:N", title="Department"),
    ]
    xs = alt.X("x:Q", axis=None, scale=alt.Scale(zero=False))
    ys = alt.Y("y:Q", axis=None, scale=alt.Scale(zero=False))

    cols = ["x", "y", "name_en", "name_zh", "dept"] + (["group"] if "group" in b else [])
    bg = (
        alt.Chart(b[cols])
        .mark_circle()
        .encode(x=xs, y=ys, color=color, opacity=opacity, size=size, tooltip=tip)
    )

    # results already carry name_en / name_zh / dept; take only the map position from base
    r = results.merge(base[["課程鍵", "x", "y"]], on="課程鍵", how="left")
    r = r.dropna(subset=["x", "y"])
    r["rank_s"] = r["rank"].astype(int).astype(str)
    r["sim_r"] = r["sim"].round(3)

    hi = (
        alt.Chart(r[["x", "y", "rank", "rank_s", "sim_r", "name_en", "name_zh", "dept"]])
        .mark_circle(stroke="black", strokeWidth=1.2, color=ACCENT, opacity=0.95)
        .encode(
            x=xs, y=ys,
            size=alt.Size("sim_r:Q", legend=None,
                          scale=alt.Scale(range=[90, 300], zero=False)),
            tooltip=[alt.Tooltip("rank:Q", title="Rank"),
                     alt.Tooltip("name_en:N", title="Course (EN)"),
                     alt.Tooltip("name_zh:N", title="Course (中文)"),
                     alt.Tooltip("dept:N", title="Department"),
                     alt.Tooltip("sim_r:Q", title="Similarity", format=".3f")],
        )
    )
    lab = (
        alt.Chart(r[["x", "y", "rank_s"]])
        .mark_text(color="white", fontSize=9, fontWeight="bold")
        .encode(x=xs, y=ys, text="rank_s:N")
    )

    return (
        alt.layer(bg, hi, lab)
        .properties(height=height)
        .configure_view(strokeWidth=0)
        .interactive()
    )


# ── Step 3: how far do the top results stand out from all 4,189 courses? ──────
def distribution_chart(all_sims: np.ndarray, cutoff: float, height: int = 260) -> alt.Chart:
    d = pd.DataFrame({"sim": all_sims.astype(float)})
    med = float(np.median(all_sims))

    hist = (
        alt.Chart(d)
        .mark_bar(color=MUTED)
        .encode(
            x=alt.X("sim:Q", bin=alt.Bin(maxbins=45), title="Cosine similarity to the query",
                    axis=alt.Axis(format=".2f", tickCount=10)),
            y=alt.Y("count():Q", title="Number of courses"),
            tooltip=[alt.Tooltip("count():Q", title="Courses")],
        )
    )
    rules = pd.DataFrame({
        "v": [med, cutoff],
        "label": [f"median of all courses ({med:.3f})", f"top-N cutoff ({cutoff:.3f})"],
    })
    rl = (
        alt.Chart(rules)
        .mark_rule(strokeWidth=2.5, strokeDash=[6, 4])
        .encode(x="v:Q",
                color=alt.Color("label:N", title=None,
                                scale=alt.Scale(range=["#4c78a8", ACCENT]),
                                legend=alt.Legend(orient="top")))
    )
    return alt.layer(hist, rl).properties(height=height)


# ── Per-topic score chart: the ranked results against the corpus median ───────
def score_chart(results: pd.DataFrame, corpus_median: float) -> alt.Chart:
    r = results.copy().sort_values("rank")
    r["label"] = r["rank"].astype(int).astype(str).str.rjust(2) + ".  " + r["name_en"].map(_short)
    r["sim_r"] = r["sim"].round(3)
    order = r["label"].tolist()
    r["status"] = np.where(r["thin_syllabus"], "Thin syllabus (score less reliable)",
                           np.where(r["offered_ay113"], "Offered in AY113", "Not offered in AY113"))

    lo = float(min(r["sim"].min(), corpus_median)) - 0.03
    hi = float(r["sim"].max()) + 0.03
    xs = alt.X("sim_r:Q", title="Cosine similarity", scale=alt.Scale(domain=[lo, hi], zero=False),
                axis=alt.Axis(format=".2f", tickCount=8))
    ys = alt.Y("label:N", sort=order, title=None, axis=alt.Axis(labelLimit=380))

    r["m"] = corpus_median   # stems run from the corpus median to each course's score
    stem = (
        alt.Chart(r[["label", "sim_r", "m"]])
        .mark_rule(color="#9aa0a6", strokeWidth=1.5)
        .encode(y=ys, x=alt.X("m:Q", scale=alt.Scale(domain=[lo, hi], zero=False), title="Cosine similarity"),
                x2="sim_r:Q")
    )
    dots = (
        alt.Chart(r[["label", "sim_r", "status", "name_zh"]])
        .mark_circle(size=130, opacity=1)
        .encode(
            y=ys, x=xs,
            color=alt.Color("status:N", title=None,
                            scale=alt.Scale(
                                domain=["Offered in AY113", "Not offered in AY113",
                                        "Thin syllabus (score less reliable)"],
                                range=["#2a9d8f", "#9aa0a6", "#e9a23b"]),
                            legend=alt.Legend(orient="top")),
            tooltip=[alt.Tooltip("label:N", title="Course"),
                     alt.Tooltip("name_zh:N", title="Course (中文)"),
                     alt.Tooltip("sim_r:Q", title="Similarity", format=".3f"),
                     alt.Tooltip("status:N", title="Status")],
        )
    )
    med = (
        alt.Chart(pd.DataFrame({"m": [corpus_median]}))
        .mark_rule(color="#4c78a8", strokeDash=[6, 4], strokeWidth=2)
        .encode(x=alt.X("m:Q", scale=alt.Scale(domain=[lo, hi], zero=False)))
    )
    n = len(r)
    return alt.layer(stem, dots, med).properties(height=max(220, 26 * n))


# ── Step summary numbers shown in the "what the engine did" panel ─────────────
def step_stats(all_sims: np.ndarray, top_sims: np.ndarray, q_norm: float, dim: int) -> dict:
    s = np.sort(all_sims)[::-1]
    return {
        "dim": int(dim),
        "q_norm": float(q_norm),
        "n_courses": int(len(all_sims)),
        "sim_min": float(all_sims.min()),
        "sim_median": float(np.median(all_sims)),
        "sim_max": float(all_sims.max()),
        "cutoff": float(top_sims.min()),
        "top1": float(s[0]),
        "gap_vs_median": float(s[0] - np.median(all_sims)),
        "n_above_median_plus_2sd": int((all_sims > all_sims.mean() + 2 * all_sims.std()).sum()),
    }
