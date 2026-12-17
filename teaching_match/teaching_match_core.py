"""
Teaching Match — Module 2  (core logic)
Part A: semantic search over NCU course vectors
Part B: student demand metrics (AY113 = semesters 1131 + 1132)

Depends on: pyarrow, numpy, pandas, sentence-transformers
  pip install pyarrow numpy pandas sentence-transformers

Data version: 2026-11-05 (v4 — per-semester rejection definition, vectorized rej filter)
Model: BAAI/bge-m3

Changes in v3 (2026-10-29):
  - 開課系所代碼 now from course_offerings.parquet (key = 課程代碼｜課程名稱, full-width pipe)
    * For the 17 courses that changed codes between semesters, AY113 code is used
      (all 17 are 法律與政府學系, recoded 7004→7010 in 1142; no conflict within AY113)
    * Fallback: enroll.parquet if course_offerings has no match (unused: 4189/4189 matched)
  - thin_syllabus flag updated: k5_courses.parquet now covers 430 courses (was 387)
  - Per-course CSV: added 'rejected' count column
  - Topic summary: added pooled_rejection_rate_excl_ge (excludes 開課系所代碼 0009/0099)
  - DATA_VERSION bumped to 2026-10-29

Changes in v4 (2026-11-05):
  - Rejection definition corrected to match D4/D5 (J's definition):
    * rejected = did not get a seat IN THE SAME SEMESTER as the rejection record
    * a student rejected in 1131 and enrolled in 1132 counts in BOTH — not excluded
    * previously, cross-semester enrollment incorrectly removed students from rejected pool
  - Vectorized rejection filter (merge+indicator) replaces slow row-by-row apply
  - Affected pooled rates: climate change 0.294→0.309, competitive swimming 0.286→0.312,
    digital health 0.651→0.655, medieval European history 0.460→0.466
  - DATA_VERSION bumped to 2026-11-05
"""

import os, pathlib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

# ── configuration ─────────────────────────────────────────────────────────────
DATA_VERSION   = "2026-11-05"
MODEL_NAME     = "BAAI/bge-m3"
TOP_N          = 20
MAIN_SEMS      = {"1131", "1132"}   # AY113  (學期別 is str)

# General education department codes — excluded from non-GE rejection rate
GE_DEPT_CODES  = {"0009", "0099"}

REQUIRED_CSV_COLS = [
    "query", "rank", "課程鍵", "similarity",
    "開課系所代碼", "offered_ay113",
    "enrolled", "rejected", "rejection_rate", "other_dept_share", "thin_syllabus",
]
EXTRA_DISPLAY_COLS = ["課程名稱", "開課系所", "學制", "授課語言"]


class TeachingMatch:
    def __init__(self, data_dir: str | pathlib.Path):
        data_dir = pathlib.Path(data_dir)
        print(f"[TeachingMatch] Loading data from {data_dir} …")

        # load files
        self.courses = pd.read_parquet(data_dir / "courses.parquet")
        self.idx_df  = (
            pd.read_csv(data_dir / "course_vectors_index.csv")
            .sort_values("列號")
            .reset_index(drop=True)
        )
        self.vecs    = np.load(data_dir / "course_vectors.npy").astype("float32")
        enroll       = pd.read_parquet(data_dir / "enroll.parquet")
        k5           = pd.read_parquet(data_dir / "k5_courses.parquet")

        # course_offerings.parquet — has 開課系所代碼 but no 課程鍵
        # join key: 課程代碼｜課程名稱 (full-width pipe ｜)
        offerings_path = data_dir / "course_offerings.parquet"
        if offerings_path.exists():
            self._offerings = pd.read_parquet(offerings_path)
            print(f"[TeachingMatch] course_offerings.parquet loaded: {len(self._offerings)} rows, "
                  f"cols: {self._offerings.columns.tolist()}")
        else:
            self._offerings = None
            print("[TeachingMatch] WARNING: course_offerings.parquet not found; "
                  "will fall back to enroll for dept codes")

        # sanity checks
        assert self.vecs.shape == (4189, 1024), f"Unexpected vector shape: {self.vecs.shape}"
        assert len(self.idx_df) == 4189
        assert abs(np.linalg.norm(self.vecs[0]) - 1.0) < 1e-4, "Vectors are not normalised"

        # build lookups
        self._course_meta = (
            self.courses[["課程鍵","課程名稱","開課系所","學制","授課語言","課程屬性","113學年有開"]]
            .drop_duplicates("課程鍵")
            .set_index("課程鍵")
        )
        self._thin_flag  = k5.set_index("課程鍵")["文字不足"]
        self._ay113_flag = self._course_meta["113學年有開"]

        # build offering dept code lookup
        self._course_dept_code = self._build_dept_code_lookup(enroll)

        # demand
        self._demand = self._compute_demand(enroll)

        # load embedding model
        print(f"[TeachingMatch] Loading model {MODEL_NAME} …")
        self.model = SentenceTransformer(MODEL_NAME)
        print(f"[TeachingMatch] Ready. "
              f"Thin-syllabus courses: {self._thin_flag.sum()} / {len(self.vecs)}")

    def _build_dept_code_lookup(self, enroll: pd.DataFrame) -> pd.Series:
        """
        Build 課程鍵 → 開課系所代碼 mapping.

        Primary source: course_offerings.parquet
          - join key: 課程代碼｜課程名稱 (full-width pipe)
          - for courses with multiple codes across semesters, use AY113 code
            (matches scope of other_dept_share computation)
        Fallback: enroll.parquet
        """
        # --- primary: course_offerings.parquet ---
        from_offerings = pd.Series(dtype=str, name="開課系所代碼")

        if self._offerings is not None:
            off = self._offerings.copy()
            # semester column is 學年學期 (e.g. "1131", "1132", "1141")
            off["學年學期"] = off["學年學期"].astype(str)

            # For courses that changed codes, prefer AY113 semester codes.
            # Strategy: among rows for a given join key, pick AY113 rows first;
            # if none exist for that key, take whatever is there.
            off["is_ay113"] = off["學年學期"].isin(MAIN_SEMS)

            # build join key on offerings side
            # (courses have 課程代碼 and 課程名稱 columns)
            if "課程代碼" in off.columns and "課程名稱" in off.columns:
                off["_join_key"] = off["課程代碼"].astype(str) + "｜" + off["課程名稱"].astype(str)
            else:
                print("[TeachingMatch] WARNING: course_offerings missing 課程代碼 or 課程名稱 columns")
                off = pd.DataFrame()   # treat as empty

            if len(off) > 0:
                # sort so AY113 rows sort first (True > False), then take first per key
                off_sorted = off.sort_values("is_ay113", ascending=False)
                off_dedup = (
                    off_sorted
                    .drop_duplicates(subset="_join_key", keep="first")
                    [["_join_key", "開課系所代碼"]]
                    .set_index("_join_key")["開課系所代碼"]
                    .astype(str)
                )

                # build the same join key from courses.parquet
                if "課程代碼" in self.courses.columns and "課程名稱" in self.courses.columns:
                    courses_key = (
                        self.courses[["課程鍵","課程代碼","課程名稱"]]
                        .drop_duplicates("課程鍵")
                        .copy()
                    )
                    courses_key["_join_key"] = (
                        courses_key["課程代碼"].astype(str) + "｜" +
                        courses_key["課程名稱"].astype(str)
                    )
                    from_offerings = (
                        courses_key
                        .set_index("課程鍵")["_join_key"]
                        .map(off_dedup)
                        .dropna()
                        .rename("開課系所代碼")
                    )
                    matched = from_offerings.notna().sum()
                    total   = len(courses_key)
                    print(f"[TeachingMatch] Dept codes from course_offerings: "
                          f"{matched}/{total} courses matched")
                else:
                    print("[TeachingMatch] WARNING: courses.parquet missing 課程代碼 or "
                          "課程名稱 — cannot join with course_offerings; using enroll fallback")

        # --- fallback: enroll.parquet ---
        from_enroll = (
            enroll[["課程鍵","開課系所代碼"]]
            .drop_duplicates("課程鍵")
            .set_index("課程鍵")["開課系所代碼"]
            .astype(str)
        )

        # combine: course_offerings primary, enroll fills gaps
        result = from_offerings.combine_first(from_enroll)
        return result

    def _compute_demand(self, enroll: pd.DataFrame) -> pd.DataFrame:
        """Return per-course demand table for AY113."""
        main = enroll[
            (enroll["學期別"].isin(MAIN_SEMS)) &
            (enroll["對上"] == True)
        ]

        # enrolled: distinct students who got a seat (per course per semester)
        enr = main[main["判定"] == "修到"].drop_duplicates(subset=["課程鍵","學號","學期別"])

        # rejected: did not get a seat IN THAT SAME SEMESTER
        # Definition (D4/D5, matches J): rejected in sem A and enrolled in sem B
        # counts in both — only exclude if enrolled in the SAME semester.
        rej_raw = main[main["判定"] == "落選"].drop_duplicates(subset=["課程鍵","學號","學期別"])

        # Vectorized filter: merge on (課程鍵, 學期別, 學號), keep only left-only
        enr_keys = enr[["課程鍵","學期別","學號"]].drop_duplicates()
        rej = (
            rej_raw
            .merge(enr_keys, on=["課程鍵","學期別","學號"], how="left", indicator=True)
            .pipe(lambda df: df[df["_merge"] == "left_only"])
            .drop(columns="_merge")
        )

        enrolled_cnt = enr.groupby("課程鍵")["學號"].nunique().rename("enrolled")
        rejected_cnt = rej.groupby("課程鍵")["學號"].nunique().rename("rejected")

        # cross-dept share (strict: student dept code ≠ offering dept code)
        enr_dept = enr.copy()
        enr_dept["is_other"] = (
            enr_dept["學生所屬系所代碼"].astype(str) !=
            enr_dept["開課系所代碼"].astype(str)
        )
        other_share = (
            enr_dept.groupby("課程鍵")["is_other"]
            .mean()
            .rename("other_dept_share")
        )

        demand = (
            enrolled_cnt.to_frame()
            .join(rejected_cnt, how="left")
            .join(other_share, how="left")
            .fillna({"rejected": 0})
        )
        demand["rejected"] = demand["rejected"].astype(int)
        total = demand["enrolled"] + demand["rejected"]
        demand["rejection_rate"] = (demand["rejected"] / total).where(total > 0)
        # no MIN_CELL suppression — de-identified course-level aggregates

        print(f"[TeachingMatch] Demand table: {len(demand)} courses with AY113 data")
        return demand

    def search(self, query: str, top_n: int = TOP_N) -> tuple[pd.DataFrame, dict]:
        """
        Search for courses matching the English query.
        Returns (results_df, summary_dict).
        results_df has all required CSV columns + display columns.
        """
        q_vec = self.model.encode(query, normalize_embeddings=True).astype("float32")
        sims  = self.vecs @ q_vec                        # dot = cosine (normalised)
        top_i = np.argsort(sims)[::-1][:top_n]

        rows = []
        for rank, i in enumerate(top_i, start=1):
            key = self.idx_df.at[i, "課程鍵"]
            sim = float(sims[i])
            meta = self._course_meta.loc[key] if key in self._course_meta.index else None

            row = {
                "query":        query,
                "rank":         rank,
                "課程鍵":       key,
                "similarity":   round(sim, 4),
                # metadata (no 課程目標 — privacy rule 1)
                "課程名稱":     meta["課程名稱"]   if meta is not None else "",
                "開課系所":     meta["開課系所"]   if meta is not None else "",
                "學制":         meta["學制"]       if meta is not None else "",
                "授課語言":     meta["授課語言"]   if meta is not None else "",
                "開課系所代碼": str(self._course_dept_code.get(key, "")),
                "offered_ay113":bool(self._ay113_flag.get(key, False)),
                "thin_syllabus":bool(self._thin_flag.get(key, False)),
            }

            # demand
            if row["offered_ay113"] and key in self._demand.index:
                d = self._demand.loc[key]
                row["enrolled"]         = None if pd.isna(d["enrolled"])         else int(d["enrolled"])
                row["rejected"]         = None if pd.isna(d["rejected"])         else int(d["rejected"])
                row["rejection_rate"]   = None if pd.isna(d["rejection_rate"])   else round(float(d["rejection_rate"]), 4)
                row["other_dept_share"] = None if pd.isna(d["other_dept_share"]) else round(float(d["other_dept_share"]), 4)
            else:
                row["enrolled"] = row["rejected"] = row["rejection_rate"] = row["other_dept_share"] = None

            rows.append(row)

        df = pd.DataFrame(rows)

        # ── topic-level summary ───────────────────────────────────────────────
        offered = df[df["offered_ay113"]]

        keys_offered = offered["課程鍵"].values
        dem_sub = self._demand.loc[self._demand.index.isin(keys_offered)]

        total_enrolled = int(dem_sub["enrolled"].sum()) if len(dem_sub) else None

        def _pooled_rr(dem: pd.DataFrame) -> float | None:
            """Compute pooled rejection rate from a demand sub-table."""
            denom = (dem["enrolled"] + dem["rejected"]).sum()
            if denom == 0 or len(dem) == 0:
                return None
            return round(dem["rejected"].sum() / denom, 4)

        # all courses
        pooled_rr = _pooled_rr(dem_sub)

        # non-GE courses (exclude dept codes 0009 / 0099)
        # we use the dept codes we resolved for the result rows
        ge_keys = set(
            offered.loc[offered["開課系所代碼"].isin(GE_DEPT_CODES), "課程鍵"].values
        )
        dem_excl_ge = dem_sub.loc[~dem_sub.index.isin(ge_keys)]
        pooled_rr_excl_ge = _pooled_rr(dem_excl_ge)

        summary = {
            "query":                       query,
            "n_courses_total":             len(df),
            "n_courses_ay113":             len(offered),
            "n_departments":               offered["開課系所"].nunique(),
            "total_enrolled":              total_enrolled,
            "pooled_rejection_rate":       pooled_rr,        # all matched AY113 courses
            "pooled_rejection_rate_excl_ge": pooled_rr_excl_ge,  # excluding 通識 (0009/0099)
        }
        return df, summary

    def to_csv(self, df: pd.DataFrame, path: str | pathlib.Path):
        """Save result in the format required by the handoff (§6)."""
        out = df[REQUIRED_CSV_COLS + [c for c in EXTRA_DISPLAY_COLS if c in df.columns]]
        out.to_csv(path, index=False, encoding="utf-8")
