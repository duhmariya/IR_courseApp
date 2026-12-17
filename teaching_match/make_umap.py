"""
make_umap.py — precompute the 2D map of the 4,189 NCU course embeddings.

Run once (about 30-60 seconds on a laptop):
    pip install umap-learn
    python make_umap.py                      # reads ../stage1_handoff, writes umap_coords.csv here
    python make_umap.py path\to\stage1_handoff

Reads ONLY course_vectors.npy and course_vectors_index.csv (course-level data).
It does not open enroll.parquet or any student-level file.

Output: umap_coords.csv with columns 課程鍵, x, y   (one row per course)

Settings are fixed so the map is reproducible:
    metric = cosine, n_neighbors = 15, min_dist = 0.1, random_state = 42
"""

import sys, pathlib
import numpy as np
import pandas as pd

here = pathlib.Path(__file__).resolve().parent
data_dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "stage1_handoff"

import umap  # pip install umap-learn

vecs = np.load(data_dir / "course_vectors.npy").astype("float32")
idx = (
    pd.read_csv(data_dir / "course_vectors_index.csv")
    .sort_values("列號")
    .reset_index(drop=True)
)
assert vecs.shape[0] == len(idx) == 4189, (vecs.shape, len(idx))

reducer = umap.UMAP(
    n_components=2,
    n_neighbors=15,
    min_dist=0.1,
    metric="cosine",
    random_state=42,
)
xy = reducer.fit_transform(vecs)

out = pd.DataFrame({"課程鍵": idx["課程鍵"], "x": xy[:, 0].round(4), "y": xy[:, 1].round(4)})
out_path = here / "umap_coords.csv"
out.to_csv(out_path, index=False, encoding="utf-8")
print(f"Saved {len(out)} points to {out_path}")
