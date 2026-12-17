# NCU Teaching Match

Semantic course search for NCU (BAAI/bge-m3 embeddings over 4,189 courses), with an
intermediate-results view: topic vector, similarity histogram, score chart and a 2D UMAP course map.
Built for the NCU 2026 AI Applications for University Governance Competition.

**This repository contains code only. It contains no data.** The NCU course and enrollment data
are not included and must not be added. Results shown by the app are course-level aggregates only
(no instructor names, no student-level rows).

## Folder layout expected on your computer

```
some_folder/
    teaching_match/      <- this repo's code
    stage1_handoff/      <- the NCU data folder (obtained separately, never committed)
```

Required data files in `stage1_handoff/`: `courses.parquet`, `course_vectors.npy`,
`course_vectors_index.csv`, `course_offerings.parquet`, `k5_courses.parquet`, `enroll.parquet`.
To use another location: set the environment variable `DATA_DIR`.

## Run

```
pip install -r teaching_match/requirements.txt
streamlit run teaching_match/app.py
```
Open http://localhost:8501. The first run downloads the BAAI/bge-m3 model (about 2 GB).

## Optional files (not in this repo; the app works without them)
- `teaching_match/umap_coords.csv`: the 2D map. Create it once from the data with
  `python teaching_match/make_umap.py` (needs `pip install umap-learn`; about 1-2 minutes).
- `teaching_match/translations.json`: English course names. Without it the app shows Chinese names.

## Files
- `app.py`: Streamlit app
- `teaching_match_core.py`: search and demand statistics
- `viz.py`: charts (UMAP map, histogram, score chart)
- `labels_en.py`: English labels for departments, levels, languages
- `make_umap.py`: builds the map coordinates from the course vectors
