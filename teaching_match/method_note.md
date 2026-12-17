# Teaching Match — Module 2: Method Note

**Owner:** Mariya  
**Data version:** 2026-11-05 (v4)  
**Competition:** NCU 2026 AI Applications for University Governance  
**Date:** 2026-11-05

---

## 1. What Module 2 Does

Given an English topic query (e.g. "digital health"), Module 2 returns the 20 most semantically relevant NCU courses, ranked by cosine similarity, enriched with AY113 student demand metrics (enrollment count, rejection count, rejection rate, cross-department share).

This complements Module 1's cluster-level analysis by enabling on-demand lookup: "for topic X, what does NCU teach and how competitive is it?"

---

## 2. Data Sources

### Course data (Part A — semantic search)
| File | Contents | Source |
|------|----------|--------|
| `courses.parquet` | 4,189 unique courses with name, department, level, language | 開課資料 (AY113) |
| `course_vectors.npy` | 4,189 × 1,024 normalized float32 vectors | Computed with BAAI/bge-m3 |
| `course_vectors_index.csv` | Maps vector row number → 課程鍵 | — |
| `course_offerings.parquet` | Department codes by semester | 開課資料 (1131, 1132) |
| `k5_courses.parquet` | 430 courses flagged as thin_syllabus (< 3 extractable concepts) | From Module 1 K5 step |

### Enrollment data (Part B — demand metrics)
| File | Contents | Semesters |
|------|----------|-----------|
| `enroll.parquet` | Student enrollment and rejection records with outcomes | 1122, 1131, 1132 |

**AY113 scope:** Demand metrics use semesters 1131 and 1132 only. Semester 1122 is excluded from main analysis. Semesters 1111 and 1121 are **absent from the raw 選課分發歷程 data** in both received zip files; this is a data gap, not a filtering choice.

---

## 3. Embedding Model

**Model:** BAAI/bge-m3 (HuggingFace)  
**Dimension:** 1,024  
**Normalization:** L2-normalized → dot product = cosine similarity  
**Input text per course:** Course name (課程名稱) + course objectives (課程目標), concatenated  
**Query language:** English only (bge-m3 is multilingual; it bridges English queries to Chinese course text)

The `thin_syllabus` flag marks courses where fewer than 3 non-generic concepts were extractable (Module 1 K5 step). For these 430 courses, the embedding relies more heavily on the course name alone; similarity scores are less reliable.

**Course objectives text (課程目標) is never shown or exported** — it may contain instructor names (privacy rule 1).

---

## 4. Demand Metrics — Definitions

All metrics are computed at the course level (課程鍵) over AY113 (semesters 1131 + 1132), restricted to records where `對上 == True` (linked to course offerings).

### Enrolled
Distinct students who received a seat in a given semester. Includes all allocation rounds: 中選、中選(初選)、中選(密碼)、人工加選、預選中選. No withdrawal data is available, so "enrolled" means "received a seat", not "completed the course".

### Rejected (v4 definition — per-semester)
A student is counted as rejected for course C in semester S if:
- They have a 落選 record for C in semester S, **and**
- They did **not** receive a seat for C **in that same semester S**

A student rejected in 1131 and later enrolled in 1132 is counted in **both** (rejected in 1131, enrolled in 1132). Prior versions (v1–v3) incorrectly excluded such students from the rejected pool by checking cross-semester enrollment. This was corrected in v4 to match the per-semester definition (D4/D5).

Implementation: vectorized merge-and-indicator on (課程鍵, 學期別, 學號) — no row-by-row apply.

### Rejection rate
`rejected ÷ (rejected + enrolled)`, computed per course. Null if the course has no AY113 enrollment data.

### Cross-department share (other_dept_share)
Proportion of enrolled students whose department code (學生所屬系所代碼) differs from the course's offering department code (開課系所代碼). Strict comparison (string equality). Courses taught by the General Education Center (codes 0009, 0099) will always show other_dept_share = 1.0 by definition and are excluded from the pooled non-GE rejection rate.

### Department code source
Department codes come from `course_offerings.parquet`, joined on `課程代碼 ｜ 課程名稱` (full-width pipe). For the 17 courses that changed department codes between semesters (all 法律與政府學系, recoded 7004→7010 in semester 1142), the AY113 code is used. Match rate: 4,189/4,189 — the enroll.parquet fallback was never needed.

---

## 5. Output Format

Each topic produces one CSV with columns:

| Column | Description |
|--------|-------------|
| query | Topic text |
| rank | 1–20 |
| 課程鍵 | Course key (課程代碼｜課程名稱) |
| similarity | Cosine similarity (0–1) |
| 開課系所代碼 | 4-digit department code |
| offered_ay113 | True if course ran in 1131 or 1132 |
| enrolled | AY113 enrolled count (null if not offered) |
| rejected | AY113 rejected count (null if not offered) |
| rejection_rate | rejected ÷ (rejected + enrolled) |
| other_dept_share | Cross-dept proportion |
| thin_syllabus | True if < 3 extractable concepts |
| 課程名稱 | Course name |
| 開課系所 | Department name |
| 學制 | Level (學士班 / 碩士班 / 博士班 / etc.) |
| 授課語言 | Language of instruction |

**課程目標 is never included in any output.**

The `topic_summaries.csv` additionally reports per-topic: `pooled_rejection_rate` (all matched AY113 courses) and `pooled_rejection_rate_excl_ge` (excluding GE department codes 0009/0099).

---

## 6. Validation — Precision@10

Manual relevance labels were assigned for the top-10 results of all 10 test topics by the module owner. Labels: **relevant** / **partly relevant** / **not relevant**. Full labels are in `results/validation_all10.csv`.

**P@10 strict** = relevant only ÷ 10. **P@10 lenient** = (relevant + 0.5 × partly relevant) ÷ 10.

| Topic | R | PR | NR | P@10 strict | P@10 lenient |
|-------|---|----|----|-------------|--------------|
| sustainable energy | 10 | 0 | 0 | **1.00** | **1.00** |
| climate change | 7 | 3 | 0 | 0.70 | 0.85 |
| digital health | 6 | 2 | 2 | 0.60 | 0.70 |
| semiconductors | 8 | 1 | 1 | 0.80 | 0.85 |
| space science | 8 | 0 | 2 | 0.80 | 0.80 |
| competitive swimming | 8 | 2 | 0 | 0.80 | 0.90 |
| Generative AI in education | 3 | 6 | 1 | 0.30 | 0.60 |
| quantum computing | 4 | 1 | 5 | 0.40 | 0.45 |
| medieval European history | 3 | 7 | 0 | 0.30 | 0.65 |
| learning analytics | 0 | 10 | 0 | **0.00** | **0.50** |
| **Mean (10 topics)** | — | — | — | **0.57** | **0.73** |

**Observations:**
- **High precision topics** (strict ≥ 0.70): sustainable energy, climate change, semiconductors, space science, competitive swimming. Queries with specific compound nouns in Chinese course titles perform best; bge-m3 retrieves the right courses reliably.
- **Medium precision** (strict 0.30–0.60): digital health, Generative AI in education, quantum computing. These have genuine NCU courses but also false positives — either GE courses with broad health vocabulary, or physics courses that mention "quantum" without being quantum *computing* courses.
- **Learning analytics (strict 0.00)**: Systematic limitation. NCU has no courses named "learning analytics" (教育資料探勘). The query pulls business analytics and AI/ML finance courses. This is a known field-name semantic mismatch, not a retrieval failure. Lenient P@10 = 0.50 reflects that all results are analytics courses — just not the educational variety.
- **Thin-syllabus false positives**: 4 of the 9 not-relevant results across all topics are thin_syllabus courses with no meaningful embedding signal (CE seminar, statistics, lab projects). The `thin_syllabus` flag allows users to filter these.
- **Duplicate courses across departments** inflate results for topics like sustainable energy (再生能源與永續發展 appears 3×). Top-20 output includes all instances; for analysis, deduplicate on 課程代碼 before counting unique courses.

---

## 7. Known Limitations

1. **Missing semesters:** 1111 and 1121 are absent from the raw 選課分發歷程 data. AY111 demand figures cannot be computed.
2. **No withdrawal data:** "Enrolled" means received a seat; students who later dropped are still counted.
3. **No seat-cap data:** High rejection rates may partly reflect fixed class-size caps or lottery procedures, not unmet demand. The report describes observed rates only.
4. **Thin-syllabus courses (430):** Embedding quality is lower. These are flagged but not excluded.
5. **English-only queries:** The system works best with English input. Chinese queries may produce lower similarity scores (not tested).
6. **Duplicate courses across departments:** The same course offered by multiple departments appears as separate rows (e.g. 再生能源與永續發展 appears 3 times in sustainable energy top-10). This inflates the apparent breadth of results.
7. **GE courses dominate pooled rates:** The two large GE courses in digital health (656 and 557 rejections) account for the majority of the 0.655 pooled rejection rate. The excl-GE rate (0.176) better represents specialist course competition.

---

## 8. Privacy Rules Applied

1. **No instructor names:** 課程目標 text (which may contain names) is never displayed or exported.
2. **No individual student records:** All outputs are course-level aggregates; no student IDs appear anywhere.
3. **Local computation only:** Raw data never leaves the local machine. External AI tools (including this session) only see aggregated tables.

---

## 9. How to Reproduce

```bash
# Install dependencies (once)
pip install pyarrow numpy pandas sentence-transformers streamlit

# Place data files in stage1_handoff/ next to the teaching_match/ folder
# Run all 10 test topics
cd teaching_match/
python run_search.py --batch

# Results saved to results/
# Interactive demo
streamlit run app.py
```

Data version printed in every run: `Data version: 2026-11-05 | Model: BAAI/bge-m3 | AY113 = semesters 1131+1132`
