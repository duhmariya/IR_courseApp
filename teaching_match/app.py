"""
Teaching Match — Streamlit web interface
Run: streamlit run app.py

Set DATA_DIR env var if the stage1_handoff folder is not at ../stage1_handoff
"""

import os, pathlib
import numpy as np
import pandas as pd
import streamlit as st
from teaching_match_core import TeachingMatch, DATA_VERSION
import viz
import labels_en

# ── translations: load from cache, or build via Google Translate ──────────────
_TRANSLATIONS_PATH = pathlib.Path(__file__).parent / "translations.json"

def _is_bad_translation(zh: str, en) -> bool:
    """True for entries that are not a real translation (service error text, HTML, unchanged CJK)."""
    if not isinstance(en, str) or not en.strip():
        return True
    up = en.upper()
    if "MYMEMORY" in up or "WARNING" in up or "<G " in up or "&#" in en:
        return True
    return en == zh and any("\u4e00" <= ch <= "\u9fff" for ch in zh)

def _load_translations() -> dict:
    """Load translations.json, dropping bad entries so they show the Chinese name instead
    of an error message (and get re-translated if the Google fallback is available)."""
    import json
    if _TRANSLATIONS_PATH.exists():
        with open(_TRANSLATIONS_PATH, encoding="utf-8") as f:
            raw = json.load(f)
        return {zh: en for zh, en in raw.items() if not _is_bad_translation(zh, en)}
    return {}

def _build_translations(all_names: list) -> dict:
    """Translate all course names with deep_translator and save to translations.json."""
    import json, time
    try:
        from deep_translator import GoogleTranslator
    except ImportError:
        return {n: n for n in all_names}

    existing = _load_translations()
    missing = [n for n in all_names if n not in existing]
    if not missing:
        return existing

    result = dict(existing)
    batch_size = 20
    progress = st.progress(0, text="Building translation cache…")
    for i in range(0, len(missing), batch_size):
        batch = missing[i:i+batch_size]
        try:
            translated = GoogleTranslator(source='zh-TW', target='en').translate_batch(batch)
            for orig, tr in zip(batch, translated):
                result[orig] = tr or orig
        except Exception:
            for n in batch:
                result[n] = n
        pct = min((i + batch_size) / len(missing), 1.0)
        progress.progress(pct, text=f"Translating… {min(i+batch_size, len(missing))}/{len(missing)}")
        time.sleep(1)
    progress.empty()

    with open(_TRANSLATIONS_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result

_TRANSLATIONS = _load_translations()

@st.cache_data(show_spinner=False)
def translate_names(names: tuple) -> dict:
    """Return English translations; build & cache via Google Translate if needed."""
    missing = [n for n in names if n not in _TRANSLATIONS]
    if missing:
        updated = _build_translations(list(names))
        return {name: updated.get(name, name) for name in names}
    return {name: _TRANSLATIONS.get(name, name) for name in names}

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NCU Teaching Match",
    page_icon="🎓",
    layout="wide",
)

# ── load model (cached) ───────────────────────────────────────────────────────
DEFAULT_DATA = pathlib.Path(__file__).parent.parent / "stage1_handoff"
DATA_DIR = pathlib.Path(os.environ.get("DATA_DIR", DEFAULT_DATA))

@st.cache_resource(show_spinner="Loading data and model (first run only)…")
def load_model():
    return TeachingMatch(DATA_DIR)

tm = load_model()

# ── course map (UMAP) — precomputed by make_umap.py ───────────────────────────
UMAP_PATH = pathlib.Path(__file__).parent / "umap_coords.csv"

@st.cache_data(show_spinner=False)
def load_map_base() -> pd.DataFrame | None:
    """One row per course: names (EN/中文), department, level, language, UMAP x/y."""
    if not UMAP_PATH.exists():
        return None
    coords = pd.read_csv(UMAP_PATH)
    meta = (
        tm.courses[["課程鍵", "課程名稱", "開課系所", "學制", "授課語言"]]
        .drop_duplicates("課程鍵")
        .rename(columns={"課程名稱": "name_zh", "開課系所": "dept",
                         "學制": "level", "授課語言": "lang"})
    )
    # tooltips use the cached translations only (no network call)
    meta["name_en"] = meta["name_zh"].map(_TRANSLATIONS).fillna(meta["name_zh"])
    # English labels for the legend / tooltips (Chinese originals stay in the data files)
    meta["dept"] = meta["dept"].map(labels_en.dept_en)
    meta["level"] = meta["level"].map(labels_en.level_en)
    meta["lang"] = meta["lang"].map(labels_en.lang_en)
    return viz.build_map_frame(meta, coords)

# ── UI ────────────────────────────────────────────────────────────────────────
st.title("🎓 NCU Teaching Match")
st.caption(
    f"Find NCU courses by topic · data {DATA_VERSION} · model BAAI/bge-m3 · "
    f"demand = AY113 (semesters 1131 + 1132)"
)

query = st.text_input(
    "Enter a topic in English",
    placeholder="e.g.  Generative AI in education",
)

col1, col2 = st.columns([1, 4])
search_btn = col1.button("Search", type="primary", use_container_width=True)
top_n      = col2.slider("Results to show", min_value=5, max_value=20, value=20, step=5)

# Remember the last search in the session. Streamlit re-runs this whole script on every
# click (e.g. the map colour buttons), and `search_btn` is False on those re-runs, so
# without this the results would vanish.
if search_btn:
    if query.strip():
        st.session_state["active_search"] = (query.strip(), top_n)
    else:
        st.session_state.pop("active_search", None)
        st.warning("Please enter a topic first.")

@st.cache_data(show_spinner=False)
def run_search(_tm, q: str, n: int):
    return _tm.search(q, top_n=n)

@st.cache_data(show_spinner=False)
def score_all(_tm, q: str):
    """Query vector -> similarity to all courses (for the intermediate-results charts)."""
    q_vec = _tm.model.encode(q, normalize_embeddings=True).astype("float32")
    return (_tm.vecs @ q_vec), float(np.linalg.norm(q_vec))

active = st.session_state.get("active_search")
if active:
    query, top_n = active          # the search that is currently shown
    with st.spinner("Searching…"):
        df, summary = run_search(tm, query, top_n)
    df = df.copy()

    # ── topic summary card ────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Topic Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Courses found", summary["n_courses_total"],
              help="Top-N results from semantic search")
    c2.metric("Offered AY113", summary["n_courses_ay113"],
              help="Courses that ran in semester 1131 or 1132")
    c3.metric("Departments", summary["n_departments"])
    if summary["total_enrolled"] is not None:
        c4.metric("Total enrolled (AY113)", f"{summary['total_enrolled']:,}")
    if summary["pooled_rejection_rate"] is not None:
        c5, c6 = st.columns(2)
        c5.metric("Pooled rejection rate (AY113)",
                  f"{summary['pooled_rejection_rate']:.1%}",
                  help="Rejected ÷ (rejected + enrolled), pooled across all matched AY113 courses")
        if summary.get("pooled_rejection_rate_excl_ge") is not None:
            c6.metric("Rejection rate excl. 通識 (0009/0099)",
                      f"{summary['pooled_rejection_rate_excl_ge']:.1%}",
                      help="Same pooled rate but excluding General Education dept codes 0009 and 0099")

    # ── results table ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Matched Courses")

    # ── translate course names ────────────────────────────────────────────────
    with st.spinner("Translating course names…"):
        translations = translate_names(tuple(df["課程名稱"].tolist()))
    df["課程名稱_EN"] = df["課程名稱"].map(translations)

    display = df[[
        "rank", "課程名稱_EN", "課程名稱", "similarity", "開課系所代碼", "開課系所", "學制", "授課語言",
        "offered_ay113", "enrolled", "rejected", "other_dept_share", "rejection_rate", "thin_syllabus"
    ]].copy()

    # format percentages for display
    display["other_dept_share"] = display["other_dept_share"].apply(
        lambda x: f"{x:.1%}" if pd.notna(x) else ""
    )
    display["rejection_rate"] = display["rejection_rate"].apply(
        lambda x: f"{x:.1%}" if pd.notna(x) else ""
    )
    # English labels for display (the CSV download keeps the original values)
    display["開課系所"] = display["開課系所"].map(labels_en.dept_en)
    display["學制"] = display["學制"].map(labels_en.level_en)
    display["授課語言"] = display["授課語言"].map(labels_en.lang_en)
    display["similarity"] = display["similarity"].round(3)
    display["enrolled"] = display["enrolled"].apply(
        lambda x: int(x) if pd.notna(x) else ""
    )
    display["rejected"] = display["rejected"].apply(
        lambda x: int(x) if pd.notna(x) else ""
    )
    display.columns = [
        "#", "Course name (EN)", "Course name (中文)", "Similarity", "Dept code", "Department", "Level", "Language",
        "AY113?", "Enrolled", "Rejected", "Other dept %", "Rejection rate", "Thin syllabus"
    ]

    st.dataframe(display, use_container_width=True, hide_index=True)

    # ── notes ─────────────────────────────────────────────────────────────────
    thin_count = df["thin_syllabus"].sum()
    no_ay113   = (~df["offered_ay113"]).sum()
    notes = []
    if thin_count > 0:
        notes.append(f"⚠️ **{thin_count} courses** have thin syllabus text — similarity scores are less reliable.")
    if no_ay113 > 0:
        notes.append(f"ℹ️ **{no_ay113} courses** were not offered in AY113; demand data is blank for those.")
    notes.append("📌 'Enrolled' = students who secured a seat (AY113). "
                 "'Rejected' = applied but never enrolled that semester (net count).")
    for note in notes:
        st.markdown(note)

    # ── intermediate results: what the engine did, step by step ──────────────
    st.markdown("---")
    st.subheader("Intermediate Results: what the engine did")
    st.caption(
        "The same search, opened up. Every number and chart below is computed from this query "
        "and the 4,189 pre-computed course vectors. Course names only: no instructor names, "
        "no syllabus text, no student-level data."
    )

    all_sims, q_norm = score_all(tm, query)
    top_sims = np.sort(all_sims)[::-1][:top_n]
    stats = viz.step_stats(all_sims, top_sims, q_norm, tm.vecs.shape[1])

    # chart frame: results with English names
    res = pd.DataFrame({
        "課程鍵": df["課程鍵"],
        "rank": df["rank"],
        "sim": df["similarity"],
        "name_en": df["課程名稱_EN"],
        "name_zh": df["課程名稱"],
        "dept": df["開課系所"].map(labels_en.dept_en),
        "thin_syllabus": df["thin_syllabus"],
        "offered_ay113": df["offered_ay113"],
    })

    st.markdown("**Step 1 · Query → vector.** Your text is turned into one point in a "
                f"{stats['dim']:,}-dimensional space by BAAI/bge-m3 (vector length "
                f"{stats['q_norm']:.2f}, so a dot product equals cosine similarity).")

    st.markdown(f"**Step 2 · Compare with every course.** The query vector is compared with "
                f"all {stats['n_courses']:,} course vectors. Similarity runs from "
                f"{stats['sim_min']:.3f} (least related) to {stats['sim_max']:.3f} (most related); "
                f"the median course scores {stats['sim_median']:.3f}.")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Lowest score", f"{stats['sim_min']:.3f}")
    s2.metric("Median of all courses", f"{stats['sim_median']:.3f}")
    s3.metric(f"Top-{top_n} cutoff", f"{stats['cutoff']:.3f}")
    s4.metric("Best match", f"{stats['top1']:.3f}")

    st.altair_chart(viz.distribution_chart(all_sims, stats["cutoff"]),
                    use_container_width=True)
    st.caption(
        "Grey bars: how all 4,189 courses score against this query. "
        "The red line marks the score of the last course that made the top list; "
        f"{stats['n_above_median_plus_2sd']} courses score more than 2 standard deviations "
        "above the average."
    )

    st.markdown(f"**Step 3 · Rank and keep the top {top_n}.** Scores of the selected courses "
                "against the median course (dashed blue line):")
    st.altair_chart(viz.score_chart(res, stats["sim_median"]), use_container_width=True)
    st.caption(
        "Each dot is one result; the grey stem starts at the median score of all courses. "
        "Amber dots have thin syllabus text, so their score is less reliable. "
        "Differences of a few hundredths between neighbouring ranks are small."
    )

    st.markdown("**Step 4 · Where the results sit among all courses.** Every NCU course is one "
                "point on a 2D map (UMAP) of the course vectors: courses with similar meaning "
                "land close together. Red numbered points are your results, matching the table "
                "above. Hover for names; scroll to zoom, drag to pan.")
    base = load_map_base()
    if base is None:
        st.info("The course map needs `umap_coords.csv` next to `app.py`. "
                "Create it once with `python make_umap.py` (needs `pip install umap-learn`).")
    else:
        color_label = st.radio(
            "Colour the background courses by",
            ["None", "Department", "Level", "Language"],
            horizontal=True,
        )
        color_by = {"None": "none", "Department": "dept",
                    "Level": "level", "Language": "lang"}[color_label]
        st.altair_chart(viz.umap_chart(base, res, color_by=color_by),
                        use_container_width=True)
        st.caption(
            "UMAP squeezes 1,024 dimensions into 2, so distances on the map are approximate: "
            "trust which courses are neighbours, not exact distances or the axis values. "
            "Results that are spread over several clusters mean the topic touches several fields."
        )

    # ── CSV download ──────────────────────────────────────────────────────────
    st.markdown("---")
    csv_bytes = df.to_csv(index=False, encoding="utf-8").encode("utf-8")
    safe = query.strip().lower().replace(" ", "_")[:40]
    st.download_button(
        "⬇️ Download results CSV",
        data=csv_bytes,
        file_name=f"results_{safe}.csv",
        mime="text/csv",
    )


# ── sidebar info ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### How it works")
    st.markdown(
        "1. Your query is encoded with **BAAI/bge-m3** (multilingual).\n"
        "2. Cosine similarity is computed against 4,189 NCU course vectors "
        "(course name + objective, pre-encoded with the same model).\n"
        "3. Top courses are ranked and enriched with AY113 enrollment data."
    )
    st.markdown("### Suggested topics")
    suggestions = [
        "Generative AI in education",
        "sustainable energy",
        "digital health",
        "learning analytics",
        "climate change",
        "semiconductors",
    ]
    for s in suggestions:
        st.markdown(f"- {s}")
    st.markdown("---")
    st.caption(
        "Module 2 — Teaching Match · NCU IR Competition 2026\n"
        f"Data: {DATA_VERSION} · AY113 (1131+1132) only\n"
        "Privacy: de-identified course-level aggregates"
    )
