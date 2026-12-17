# How to run Teaching Match on your own computer

Teaching Match is a course search for NCU. You type a topic, and it finds the most similar courses and shows each step of the search.

## Before you start
- A Windows, Mac or Linux computer with **Python 3.10 or newer** (check with `python --version`).
- About **5 GB of free disk space** and an internet connection for the first run only.
- The two folders you received, **side by side** in one folder:

```
IR Course\
    teaching_match\      (app.py, viz.py, labels_en.py, teaching_match_core.py,
                          translations.json, umap_coords.csv, requirements.txt)
    stage1_handoff\      (the data files)
```

**Data rules:** the folders contain NCU course data. Keep them on your own computer. Do not upload them to GitHub, a cloud drive or any public link.

## Steps (Windows PowerShell; on Mac/Linux use `source .venv/bin/activate` and `/` in paths)

1. Open PowerShell and go to the folder that contains `teaching_match`:
   ```
   cd "C:\path\to\IR Course"
   ```
2. Create a clean environment (once):
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install the packages (once, about 5-10 minutes):
   ```
   pip install -r teaching_match\requirements.txt
   ```
4. Start the app:
   ```
   streamlit run teaching_match\app.py
   ```
   Run this as its own command, not on the same line as the `cd`.
5. Your browser opens at **http://localhost:8501**. If it does not, open that address yourself.

The first start downloads the BAAI/bge-m3 model (about 2 GB) and takes a few minutes. Later starts take under a minute and work offline.

## Using the app
1. Type a topic (English or Chinese), for example `sustainable energy`, set how many courses to show, and click **Search**.
2. Read the **Topic Summary** and the **Matched Courses** table.
3. Scroll to **Intermediate Results** to see each step: the topic as a vector, the similarity of the topic to all 4,189 courses, the score chart, and the 2D course map. Red numbered points on the map are your results. Use "Colour the background courses by" to colour by department, level or language. Hover for names; scroll to zoom and drag to pan.

## To stop and restart
- Stop: press **Ctrl+C** in the PowerShell window.
- Restart later: open PowerShell, `cd` to the `IR Course` folder, run `.venv\Scripts\activate`, then `streamlit run teaching_match\app.py`.

## If something goes wrong
- **"streamlit is not recognized":** run `.venv\Scripts\activate` first.
- **"No module named ...":** run step 3 again.
- **Data folder not found:** the `stage1_handoff` folder must sit next to `teaching_match`. Or set its location: `$env:DATA_DIR="C:\path\to\stage1_handoff"`, then run step 4.
- **Map does not show:** `umap_coords.csv` must be in the `teaching_match` folder.
- **Slow first search:** the model is loading; later searches take a second or two.
