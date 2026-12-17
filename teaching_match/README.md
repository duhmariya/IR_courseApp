# Teaching Match — Module 2

**Owner: Mariya** · NCU IR Competition 2026 · Due 11/4 handoff to J

## What this does

Type an English topic → get the 20 most relevant NCU courses ranked by semantic similarity, enriched with AY113 student demand (enrollment, cross-dept share, rejection rate).

## Setup (one time)

```bash
pip install pyarrow numpy pandas sentence-transformers streamlit
```

Put the 6 handoff files in a folder called `stage1_handoff/` next to this folder:
```
stage1_handoff/
    courses.parquet
    course_vectors.npy
    course_vectors_index.csv
    course_offerings.parquet
    enroll.parquet
    k5_courses.parquet
teaching_match/          ← this folder
    teaching_match_core.py
    run_search.py
    app.py
    README.md
```

Or set the `DATA_DIR` environment variable to point at any other location.

## Usage

### CLI — 3 test topics (for J's format check by 10/30)
```bash
cd teaching_match/
python run_search.py
```
Results saved to `results/` as individual CSVs + `topic_summaries.csv`.

### CLI — all 10 test topics
```bash
python run_search.py --batch
```

### CLI — single query
```bash
python run_search.py "climate change policy"
```

### Streamlit web interface (for demo video)
```bash
streamlit run app.py
```
Opens at http://localhost:8501

## Output format

Every result CSV has the required columns from the handoff §6:

| Column | Content |
|--------|---------|
| `query` | topic text |
| `rank` | 1–20 |
| `課程鍵` | course key (copied unchanged) |
| `similarity` | cosine similarity 0–1 |
| `開課系所代碼` | 4-digit dept code |
| `offered_ay113` | True/False |
| `enrolled` | AY113 enrolled students (blank if <5 or not AY113) |
| `rejection_rate` | proportion 0–1 (blank if <5) |
| `other_dept_share` | proportion 0–1 (blank if <5) |
| `thin_syllabus` | True/False |

Plus display columns: `課程名稱`, `開課系所`, `學制`, `授課語言`.

## Privacy rules applied

1. No instructor names — `課程目標` text is never shown or exported.
2. Cells with < 5 students are left blank (not 0).
3. Data stays local; external AI only sees aggregate tables.

## Key definitions (matching J's analysis)

- **Enrolled**: got a seat in any allocation round (1131 + 1132); no drop data → means "selected", not "completed"
- **Rejected**: applied and never got a seat that semester
- **Rejection rate**: rejected ÷ (rejected + enrolled)
- **Cross-dept share**: student dept code ≠ offering dept code (strict)
- **AY113**: semesters 1131 + 1132 only; 1122 is excluded from main demand
- **Thin syllabus**: < 3 concepts extractable; similarity less reliable

## Timeline

| Date | Task |
|------|------|
| **10/30** | Send 2–3 topic CSVs to J to confirm format (run `python run_search.py`) |
| **11/2** | Part B demand metrics done (already included in the search output) |
| **11/4** | Full handoff: all CSVs + validation table + Streamlit recording + method note |
| **11/6** | SDG audit (optional, if time) |
