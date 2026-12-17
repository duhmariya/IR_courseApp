# AI-Assisted Course Concept and Teaching Explorer｜AI 輔助課程概念與教學探索

**Implementation Plan v2｜執行計畫 第 2 版** · 2026-10-26

Replaces the earlier two-stage plan (Stage 1 retrieval + Stage 2 interpretation). The project is now two independent modules that share one dataset, one set of definitions and one competition entry (due 11/11).

取代原本的兩階段計畫（Stage 1 檢索＋Stage 2 解讀）。本專案改為兩個獨立模組，共用同一份資料、同一套定義與同一件參賽作品（11/11 交件）。

---

## I. Project Goal｜專案目標

Turn existing course and enrollment records from table look-ups into a concept- and topic-centred view of what the university teaches and what students take.

把既有的開課與選課資料，從「表格查詢」轉為「以概念與主題為中心」的檢視：學校教了什麼、學生修了什麼。

| | Module 1｜模組 1 | Module 2｜模組 2 |
|---|---|---|
| Name｜名稱 | Course Concepts × Student Enrollment｜課程概念 × 學生選課 | Teaching Match |
| Owner｜負責 | J | Mariya |
| Question｜問題 | Which course concepts do students combine, and where are the gaps or unmet demand?｜學生如何組合各課程概念？缺口與未滿足需求在哪？ | For topic X, what does the university teach and how much do students want it?｜對主題 X，學校教了什麼、學生需求多高？ |
| Input｜輸入 | None (whole university)｜無（全校） | An English topic query｜英文主題查詢 |
| Unit｜分析單位 | Concept cluster｜概念群 | Course｜課程 |
| Origin｜來源 | Rebuilt Stage 2｜重新設計的 Stage 2 | Original Stage 1, teaching side only｜原 Stage 1 的教學端 |

---

## II. What Changed from the Original Plan｜與原計畫的差異

| Original plan｜原計畫 | Now｜現在 | Reason｜原因 |
|---|---|---|
| Research Match (faculty publications) | Dropped; future work｜不做，列為未來工作 | Publications use hashed faculty IDs, courses use plain names: no link at person level｜論文端為教師雜湊、開課端為姓名，無法在個人層級串接 |
| iTeacher scraping fallback｜iTeacher 爬蟲 | Dropped｜不做 | Scraped names cannot link to hashes and add privacy risk｜爬回的姓名無法對到雜湊，且增加個資風險 |
| Research–Teaching Gap｜研究–教學缺口 | Dropped｜不做 | Same linkage problem｜同上 |
| Teaching Match (Stage 1) | Kept as Module 2｜保留為模組 2 | Course text + enrollment are sufficient｜課程文字與選課資料足夠 |
| Stage 2 topic landscape via Data Formulator｜以 Data Formulator 做主題全景 | Module 1: concept clusters × enrollment; summary written by Claude from aggregate tables｜模組 1：概念群 × 選課；摘要由 Claude 依彙總表撰寫 | Clustering course vectors directly splits by department; concepts let one course link to several areas｜課程向量直接分群會依系所分開；改用概念後一門課可連到多個領域 |
| Student Demand = enrollment count｜學生需求＝修課人數 | Enrollment, cross-department share, rejection rate｜修課人數、外系比例、落選率 | No seat-capacity column; rejection rate is the demand-pressure proxy｜無人數上限欄位，以落選率代表需求壓力 |

---

## III. Shared Data and Definitions｜共用資料與定義

**Data｜資料**

- Course offerings 1122–1142 → 4,189 unique courses (key: course code｜course name). 3,263 were offered in AY113.｜開課資料 1122–1142 → 4,189 門課（鍵：課程代碼｜課程名稱），其中 113 學年有開 3,263 門。
- Enrollment 1122, 1131, 1132 → 308,742 student × semester × section records. Main period = AY113 (1131 + 1132); 1122 is an optional extension.｜選課資料 1122、1131、1132 → 308,742 筆；主要期間為 113 學年，1122 為選用延伸。
- Course vectors: name + objective encoded with BAAI/bge-m3 (1,024 dims), shared by both modules.｜課程向量：課名＋課程目標以 bge-m3 轉成 1,024 維向量，兩模組共用。
- Faculty publications: not used.｜教師論文：不使用。

**Definitions｜定義**

| Term｜名詞 | Definition｜定義 |
|---|---|
| Enrolled｜修到 | Got a seat in any allocation round (incl. pre-registration). No drop data, so "selected", not "completed".｜任一輪分發選上（含預選中選）；資料不含退選，實為「選上」 |
| Rejected｜落選 | Rejected and never got a seat in that course that semester｜落選且同學期始終未選上該課 |
| Rejection rate｜落選率 | Rejected ÷ (rejected + enrolled) students｜落選人數 ÷（落選＋修到人數） |
| Cross-department share｜外系比例 | Student department code ≠ offering department code (strict)｜學生系所代碼 ≠ 開課系所代碼（嚴格比對） |

**Privacy｜隱私**: all computation runs locally; outputs carry aggregates only, never student hashes or instructor names (course-objective text can contain names, so it is never shown). External cloud AI sees aggregate tables only.｜所有計算在本機執行；輸出只含彙總數字，不含學號或教師姓名（課程目標原文可能含姓名，一律不顯示）；外部雲端 AI 只看彙總表。

---

## IV. Module 1 — Course Concepts × Student Enrollment (J)｜模組 1：課程概念 × 學生選課

**Flow｜流程**: course text → concepts → concept clusters → students' enrollment per cluster → compare semantic distance with co-enrollment → discussion list.

課程文字 → 概念 → 概念群 → 學生在各群的修課 → 比較語意距離與共修強度 → 討論清單。

| Step｜步驟 | Content｜內容 | Status (10/26)｜狀態 |
|---|---|---|
| P1–P4 Data prep｜資料準備 | Clean courses, one row per course, course vectors｜清理開課資料、一課一列、課程向量 | Done｜完成 |
| D1–D3 Enrollment｜選課 | Read, link, enrolled / rejected｜讀取、串接、修到／落選判定 | Done｜完成 |
| K1–K5 Concepts｜概念 | Extract terms, merge synonyms (incl. Chinese–English), clean, manual review, map to courses → 5,743 multi-course concepts｜抽詞、合併同義詞（含中英）、清理、人工審查、對應課程 → 多課概念 5,743 個 | Done｜完成 |
| G1–G3 Clusters｜概念群 | Cluster concepts by meaning; assign courses to clusters; name clusters｜依語意分群、課程歸群、群命名 | Next｜下一步 |
| D4–D5 Student × cluster｜學生 × 概念群 | Per-student cluster table (electives, AY113); department × cluster distribution with rejection rate｜學生 × 群表（選修、113 學年）；系所 × 群修課分佈與落選率 | After G2｜G2 後 |
| M1–M2 Types｜類型 | Semantic distance vs co-enrollment (PMI) → pathway gap, student-made combination, existing path, unmet demand｜語意距離 vs 共修強度 → 路徑缺口、學生自組跨域、既有路徑、需求未滿足 | After D4｜D4 後 |
| E1–E3 Summary｜全景摘要 | Claude writes a fixed-format summary from aggregate tables only｜Claude 只依彙總表撰寫固定格式摘要 | Last｜最後 |

**Outputs｜產出**: department × cluster heatmap, per-department profile, cluster network map (demo), cluster summary table, 3–5 cluster profile cards, landscape summary.｜系所 × 概念群熱圖、各系修課概況、概念群網絡圖（Demo）、概念群總表、3–5 張重點群檔案卡、全景摘要。

Full detail: project doc *Stage 2 新版：課程概念 × 學生選課分析*.｜細節見專案文件。

---

## V. Module 2 — Teaching Match (Mariya)｜模組 2：Teaching Match

**Flow｜流程**: English query → bge-m3 query vector → cosine similarity with 4,189 course vectors → top 20 courses → add demand → simple web interface.

英文查詢 → bge-m3 查詢向量 → 與 4,189 門課算餘弦相似度 → 前 20 門課 → 加上需求指標 → 簡易網頁介面。

| Part｜部分 | Content｜內容 | Required?｜必做 |
|---|---|---|
| A. Teaching Match | Top courses for a topic, with department, degree level, language｜主題相關課程與系所、學制、授課語言 | Yes｜是 |
| B. Topic demand｜主題供需 | Enrollment, cross-department share, rejection rate of matched courses + topic summary｜相關課程的修課人數、外系比例、落選率＋主題彙總 | Yes｜是 |
| C. SDG tagging audit｜SDGs 標註稽核 | Suggest SDGs for untagged courses; flag doubtful tags｜替未標註課程建議 SDGs、找出可疑標註 | If time allows｜時間夠再做 |

**Validation｜驗證**: 5–10 test topics; top-10 courses labelled relevant / partly / not; Precision@10.｜5–10 個測試主題，前 10 門課標記相關程度，計算 Precision@10。

Full detail: *Teaching Match Handoff｜Teaching Match 交接文件*.｜細節見交接文件。

---

## VI. Integration｜對接

- **Interface｜介面**: result CSVs keep the course key (`課程鍵`) and fixed column names, so Module 2 results can later be joined to Module 1 clusters.｜結果 CSV 保留課程鍵與固定欄名，日後可接回模組 1 的概念群。
- **Optional bridge｜選用串接**: topic → matched courses → their concept clusters → cluster rejection rates. Done only if time allows after G2.｜主題 → 相關課程 → 所屬概念群 → 群落選率；G2 完成後時間允許才做。
- **Checkpoints｜對接點**: 10/30 Mariya sends 2–3 topic results to check format; 11/4 full handoff.｜10/30 交 2–3 個主題結果確認格式；11/4 完整交件。
- **Credit｜署名**: report, slides and poster name Mariya as owner of Module 2.｜報告、簡報與海報標明模組 2 由 Mariya 負責。
- **Report｜報告**: J compiles the report, merging Mariya's method note and results.｜報告由 J 統整，併入 Mariya 的方法說明與結果。
- **Open items｜待定**: report language and translation; demo-video time split (4 min total).｜報告語言與翻譯、Demo 影片時間分配（共 4 分鐘）。

---

## VII. Timeline｜時程

| Dates｜日期 | Module 1 (J) | Module 2 (Mariya) |
|---|---|---|
| 10/23–10/30 | Data + concepts (done) → G1–G3｜資料與概念（完成）→ 分群 | Working search (A) by 10/30｜10/30 前完成搜尋 |
| 10/27–11/2 | D4–D5, M1–M2｜學生 × 群、比對與類型 | Demand (B) by 11/2｜11/2 前完成需求指標 |
| 11/2–11/6 | Validation, outputs｜驗證與產出 | Validation, interface, method note, handoff 11/4; SDG audit (C) by 11/6 if time｜驗證、介面、方法說明，11/4 交件；SDGs 稽核 11/6（選做） |
| 11/6–11/11 | Report, video, slides, poster; submit 11/11｜報告、影片、簡報、海報；11/11 交件 | Review own sections｜確認自己負責的段落 |

---

## VIII. Minimum Successful Prototype｜最低成功版本

If time runs short, the entry still stands with:

時間不足時，以下即可成立：

1. **Module 1**: concept clusters + department × cluster distribution with rejection rate + at least one pathway-gap or cross-domain finding.｜概念群＋系所 × 群修課分佈與落選率＋至少一項路徑缺口或跨域組合發現。
2. **Module 2**: English query → top 20 courses with demand columns, shown in a simple interface.｜英文查詢 → 前 20 門課與需求欄位，以簡易介面呈現。

Not needed for the minimum: the Module 1–2 bridge, the SDG audit, the 1122 extension, automated summary integration.

最低版本不需要：模組串接、SDGs 稽核、1122 延伸版、自動化摘要串接。

---

## IX. Known Limitations｜已知限制

- Enrollment covers 1122–1132 only; no trends, no drop or grade data.｜選課只到 1132，看不出趨勢，不含退選與成績。
- Co-enrollment is shaped by timetable clashes and credit limits, not only interest; results are a discussion list, not an evaluation of departments.｜共修受衝堂與學分上限影響；結果是討論清單，不是對系所的評價。
- About 10% of AY113 courses have thin syllabus text; flagged, not removed.｜113 學年約 10% 的課課程目標過短，標記但不刪除。
- No research side; listed as future work.｜不含研究端，列為未來工作。
- Descriptive only: conclusions state what is observed, not causes.｜只描述現況，不推論因果。
