"""
CLI runner for Teaching Match.

Usage:
  python run_search.py                         # first 3 test topics
  python run_search.py "Generative AI"         # single query
  python run_search.py --batch                 # all 10 test topics
  python run_search.py --batch --out results/  # custom output folder

Set DATA_DIR env var to point at the handoff folder if it is not next to this script.
"""

import os, sys, argparse, pathlib
import pandas as pd
from teaching_match_core import TeachingMatch, DATA_VERSION

# ── where is the data? ────────────────────────────────────────────────────────
DEFAULT_DATA = pathlib.Path(__file__).parent.parent / "stage1_handoff"
DATA_DIR = pathlib.Path(os.environ.get("DATA_DIR", DEFAULT_DATA))

TEST_TOPICS = [
    "Generative AI in education",
    "sustainable energy",
    "digital health",
    "learning analytics",
    "climate change",
    "semiconductors",
    "space science",
    "quantum computing",
    "medieval European history",   # edge: expect few matches
    "competitive swimming",        # edge: expect few matches
]


def main():
    parser = argparse.ArgumentParser(description="Teaching Match — semantic course search")
    parser.add_argument("query",    nargs="?",      help="Single topic query")
    parser.add_argument("--batch",  action="store_true", help="Run all 10 test topics")
    parser.add_argument("--out",    default="results",   help="Output folder (default: results/)")
    args = parser.parse_args()

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    topics = ([args.query] if args.query
              else TEST_TOPICS if args.batch
              else TEST_TOPICS[:3])

    tm = TeachingMatch(DATA_DIR)

    all_summaries = []
    for topic in topics:
        print(f"\n{'='*60}")
        print(f"TOPIC: {topic}")
        df, summary = tm.search(topic)
        all_summaries.append(summary)

        # save CSV
        safe = topic.lower().replace(" ", "_").replace("/", "-")[:50]
        csv_path = out_dir / f"results_{safe}.csv"
        tm.to_csv(df, csv_path)

        # print table
        disp = ["rank","課程名稱","similarity","開課系所代碼","學制","授課語言","enrolled","rejected","other_dept_share","rejection_rate","thin_syllabus"]
        disp = [c for c in disp if c in df.columns]
        pd.set_option("display.max_colwidth", 40)
        pd.set_option("display.width", 160)
        pd.set_option("display.float_format", lambda x: f"{x:.3f}")
        print(df[disp].to_string(index=False))
        print(f"\nSummary: {summary}")
        print(f"→ {csv_path}")

    # save all summaries
    sdf = pd.DataFrame(all_summaries)
    sdf.to_csv(out_dir / "topic_summaries.csv", index=False, encoding="utf-8")
    print(f"\n✓ Summaries → {out_dir/'topic_summaries.csv'}")
    print(f"  Data version: {DATA_VERSION}  |  Model: BAAI/bge-m3  |  AY113 = semesters 1131+1132")


if __name__ == "__main__":
    main()
