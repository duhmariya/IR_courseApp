# Teaching Match Handoff｜Teaching Match 交接文件

Oct 26, 2026 · @J

## 1. Context and Mariya's role｜專案背景與分工

Mariya owns the **Teaching Match** module: type an English topic, get the university's most relevant courses and their student demand. It runs fully independently of J's analysis, and its output goes into our single competition entry (report, 4-minute demo video, poster) due 11/11.

Mariya 負責 **Teaching Match** 模組：輸入英文主題，找出全校最相關的課程與其修課需求。此模組與 J 的分析完全獨立進行，成果併入我們同一件參賽作品（報告、4 分鐘 Demo 影片、海報），11/11 交件。

|  | J's analysis | Mariya's module｜Mariya 的模組 |
| --- | --- | --- |
| Question｜問題 | Which course concepts do students combine, and where are the gaps?｜學生如何組合各課程概念、缺口在哪 | For topic X, what does the university teach and how much do students want it?｜對主題 X，學校教了什麼、學生需求多高 |
| Input｜輸入 | None (whole university)｜無（全校） | An English topic query｜英文主題查詢 |
| Unit｜分析單位 | Concept cluster｜概念群 | Course｜課程 |
| Owner｜負責 | Teammate J｜隊員 J | Mariya |

This module revives "Stage 1" of our original proposal, minus the research side (faculty publications cannot be linked to course instructors, so we leave research out).

此模組延續原提案的「Stage 1」，但不含研究端（論文的教師代碼無法對到開課教師，因此不做研究端）。

## 2. What to build｜要做什麼

Two parts are required and one is optional; how to implement them is Mariya's call.

兩個必做、一個選做；實作方式由 Mariya 決定。

**The core idea｜核心概念**

Every course (name + objective text) has already been turned into a 1,024-number vector by the multilingual model **BAAI/bge-m3**. Courses with similar meaning have similar vectors, even across Chinese and English. Encode the English query with the same model, compare it with every course vector (cosine similarity), and rank. No model training is needed.

每門課（課名＋課程目標）已用多語言模型 **BAAI/bge-m3** 轉成 1,024 維向量；語意相近的課向量也相近，中英文之間也一樣。英文查詢用同一個模型轉向量，與每門課算餘弦相似度後排序即可，不需訓練模型。

| Part｜部分 | Question it answers｜回答的問題 | Uses｜用到 | Required?｜必做 |
| --- | --- | --- | --- |
| A. Teaching Match | Which courses teach topic X, offered by which departments and degree levels?｜哪些課在教 X、由哪些系所與學制開設 | Course vectors, course table｜課程向量、課程表 | Yes｜是 |
| B. Topic demand｜主題供需 | Do students want X? Enrollment, cross-department share, rejection rate of the matched courses｜學生對 X 的需求：相關課的修課人數、跨系比例、落選率 | Enrollment table｜選課表 | Yes｜是 |
| C. SDG tagging audit｜SDGs 標註稽核 | Suggest SDGs for the untagged courses; flag tags that look wrong｜替未標註的課建議 SDGs、找出可疑標註 | Raw course data (SDG columns)｜原始開課資料的 SDGs 欄 | Only if time allows｜時間夠再做 |

**Example output for A + B｜A＋B 的輸出示意**

Query: *Generative AI in education* → the top 20 courses, each with similarity, department, degree level, teaching language, students enrolled, % from other departments, and rejection rate. Add a topic-level summary row on top: number of courses, number of departments, total students, overall rejection rate. Numbers below are made up. Percentages here are for on-screen display; the CSVs follow the format in section 6.

查詢：*Generative AI in education* → 前 20 門課，每門列出相似度、系所、學制、授課語言、修課人數、外系比例、落選率；最上方加一列主題層級彙總（課程數、系所數、總修課人數、整體落選率）。下表數字為假設；百分比為畫面呈現，CSV 依第 6 節格式。

| Course｜課程 | Similarity｜相似度 | Dept｜系所 | Lang｜語言 | Enrolled｜修課 | Other depts｜外系 | Rejection｜落選率 |
| --- | --- | --- | --- | --- | --- | --- |
| AI in Education | 0.71 | Learning & Instruction | English | 58 | 64% | 31% |
| Machine Learning | 0.62 | Computer Science | Mandarin | 120 | 22% | 45% |

The tool should be shown as a simple web interface (e.g., Streamlit) because it goes into the demo video.

成果需以簡單的網頁介面呈現（例如 Streamlit），因為要放進 Demo 影片。

## 3. Data handed over｜交接資料

Mariya receives six cleaned files from J's project, frozen on 2026-10-26; they will not be updated. The scope is academic years 112-2 to 114-2 (semester codes 1122, 1131, 1132, 1141, 1142); enrollment data exists only for 1122–1132.

Mariya 會拿到 J 的專案中 6 個已清理的檔案，版本凍結於 2026-10-26，之後不會更新。範圍為 112-2 至 114-2（學期代碼 1122、1131、1132、1141、1142）；選課資料只有 1122–1132。

| File｜檔案 | One row =｜一列代表 | Rows｜列數 | Use｜用途 | md5 |
| --- | --- | --- | --- | --- |
| `courses.parquet` | One course｜一門課 | 4,189 | Course list for search｜搜尋用課程清單 | a1406d96372e352bb3c86853aa8ab622 |
| `course_vectors.npy` | One course vector (1,024 dims)｜一門課的向量 | 4,189 | Similarity search｜相似度搜尋 | 9b5902120aeb505c1831bc6cb42ff029 |
| `course_vectors_index.csv` | Vector row → course｜向量列號對應課程 | 4,189 | Join vectors to courses｜向量接回課程 | 7bea708f72f42a22785dd887ee3bf9c3 |
| `course_offerings.parquet` | One section in one semester｜某學期的一個開課班 | 10,605 | Semester, dept, level filters; link to enrollment｜學期、系所、學制篩選；串接選課 | 483381186d511cc2beed164bb6094c6d |
| `enroll.parquet` | One student × semester × section｜一位學生 × 學期 × 開課班 | 308,742 | Demand (part B)｜需求指標 | e335c86c47d442f589280dde1a69ef57 |
| `k5_courses.parquet` | One course, text-quality flags｜一門課的文字品質標記 | 4,189 | Flag thin syllabi｜標出課程目標過短的課 | 0734b5727882a9883717e52f9c7eaa90 |

Two optional files explain *why* a course matched (its extracted concepts): `k5_course_concept.parquet` (course × concept, weight) and `k4_concepts.parquet` (concept id → name). Part C needs the raw course file (`115-0004_…_開課資料_1031~1142.csv`), which has the SDG columns.

另有兩個選用檔，用來說明課程「為什麼」被找到（對到的概念）：`k5_course_concept.parquet`（課程 × 概念、權重）與 `k4_concepts.parquet`（概念 id → 名稱）。C 部分需要原始開課檔（含 SDGs 欄位）。

**How the files connect｜檔案怎麼串接**

- **Course key｜課程鍵** = `課程鍵` ("course code｜course name", e.g. `AC6003｜財務會計理論`). It is in `courses`, `course_vectors_index`, `enroll`, `k5_courses` and `k5_course_concept`.
- **Vectors｜向量**: row *i* of `course_vectors.npy` = row with `列號` = *i* in `course_vectors_index.csv`. Vectors are already normalized, so a dot product equals cosine similarity.
- **Sections｜開課班**: `學年學期` + `課程流水號` identifies a section; `enroll` already has the course key attached, so Mariya rarely needs this join.
- **Query model｜查詢模型**: encode queries with `BAAI/bge-m3` (Hugging Face), normalized, max 512 tokens. A different model's vectors cannot be compared with these.

**Key columns｜主要欄位**

| Column｜欄位 | File｜檔案 | Meaning | Values / note |
| --- | --- | --- | --- |
| 課程鍵 | most | Course key | `code｜name` |
| 課程代碼 / 課程名稱 | most | Course code / course name | Names are mostly Chinese |
| 開課系所 / 開課系所名稱 | courses / offerings, enroll | Offering department | Code: `開課系所代碼` (4 digits) |
| 學制 / 所屬學制名稱 | courses / offerings, enroll | Degree level | 學士班 bachelor, 碩士班 master, 博士班 PhD, 碩博同修 master+PhD, 碩士在職專班 executive master |
| 授課語言 | courses, offerings | Teaching language | 國語 Mandarin, 英語 English, 部份英語 partly English; multiple values joined by 「、」 |
| 課程屬性 | courses | Required / elective at course level | 必修 required, 選修 elective |
| 課程群組 / 課程群組名稱 | courses / enroll | Course group | 體育課程 PE, 服務學習 service learning, language groups, 不設群組 none |
| 113學年有開 | courses, k5\_courses | Offered in AY113 (1131/1132) | True/False |
| 開課學期 / 開課班數 | courses | Semesters offered / number of sections | e.g. `1131、1141` |
| 判定 | enroll | Outcome for this student | 修到 enrolled, 落選 rejected (see section 4) |
| 學號 | enroll | Student ID, hashed | 64-char hash |
| 學生所屬系所 / 代碼 | enroll | Student's department | Same 4-digit codes as offering dept |
| 課程屬性名稱 | enroll | Required / elective *for this student* | Use this one for student-level analysis |
| 學期別 | enroll | Semester | 1122, 1131, 1132 |
| 對上 | enroll | Matched to a course record | Use only `True` |
| 文字不足 | k5\_courses | Syllabus text too thin | True for 387 courses |

`courses` and `course_offerings` also contain `課程目標` (course objective text); see the privacy rule in section 5.

`courses` 與 `course_offerings` 還有 `課程目標`（課程目標原文），見第 5 節的隱私規則。

## 4. Key definitions｜重要定義

Use the same definitions as J's analysis so both parts of the report agree. They are already applied in `enroll.parquet`.

請沿用 J 的分析的定義，報告前後才會一致；這些定義已套用在 `enroll.parquet`。

| Term｜名詞 | Definition | 定義 |
| --- | --- | --- |
| Enrolled｜修到 | `判定` = 修到: the student got a seat in any allocation round (中選(初選), 中選, 中選(密碼), 人工加選, 預選中選). The data has no drop records, so this means "got a seat", not "completed". | 任一輪分發選上即算；資料不含退選，所以實為「選上」，不是「修完」 |
| Rejected｜落選 | `判定` = 落選: applied, was rejected, and never got a seat in that course that semester. | 申請後落選，且同學期始終未選上該課 |
| Enrollment count｜修課人數 | Distinct hashed student IDs that enrolled. | 修到的不重複學號數 |
| Rejection rate｜落選率 | Rejected students ÷ (rejected + enrolled students). A proxy for unmet demand, since the data has no seat-capacity column. | 落選人數 ÷（落選＋修到人數）；資料沒有人數上限，以此代替供需比 |
| Cross-department share｜外系比例 | Share of enrolled students whose department code ≠ the offering department code. | 學生系所代碼 ≠ 開課系所代碼的修課學生比例 |
| Main period｜主要期間 | Academic year 113 = semesters 1131 + 1132. 1122 may be added as an extension; say which Mariya used. | 113 學年（1131＋1132）；可加 1122 作延伸，需註明 |
| Thin syllabus｜文字不足 | `文字不足` = True: too little objective text to extract 3 concepts. Search scores for these courses are less reliable. | 課程目標太短、抽不到 3 個概念；這些課的搜尋分數較不可靠 |
| Required vs elective｜必選修 | For student-level counts use `課程屬性名稱` in `enroll` (judged per student); the same course can be required for one department and elective for another. | 學生層級用 `enroll` 的 `課程屬性名稱`（依學生判定）；同一門課可能對某系必修、對別系選修 |

Note: department codes encode degree level (2nd digit: 0 bachelor, 2 master, 4 PhD), so a CS master's student in a CS bachelor course counts as "other department" under the strict rule. Use the strict rule by default, matching J's analysis; Mariya may add a same-department-any-level version as a comparison.

注意：系所代碼含學制（第 2 碼：0 學士、2 碩士、4 博士），嚴格比對時，資工碩士生修資工學士班的課會算「外系」。預設採嚴格比對，與 J 的分析一致；Mariya 可另加「同系不分學制」版本作為對照。

## 5. Rules｜規則

Mariya has data-use rights under applications 115-0004 and 115-0005. Rules 1–3 are non-negotiable because they protect individuals.

Mariya 具有資料使用權限（申請編號 115-0004、115-0005）。第 1–3 條保護個人資料，沒有例外。

1. **No instructor names anywhere in outputs.** `課程目標` text sometimes contains instructor names, so never show or export it; display course names and numbers only. The raw course file's `授課教師` column is plain-text names: do not use it.
   - **任何輸出都不得出現教師姓名。** `課程目標`原文有時含教師姓名，不可顯示或匯出，只顯示課名與數字；原始開課檔的 `授課教師` 欄是明碼姓名，不要使用。
2. **Aggregates only.** Never output hashed student IDs or individual enrollment rows. Hide any cell with fewer than 5 students.
   - **只輸出彙總數字。** 不輸出學號雜湊或個別選課紀錄；少於 5 人的格子不顯示。
3. **Keep data off public places.** No public cloud links, no GitHub; put the data folder in `.gitignore`. External cloud AI chats may see aggregated tables only; AI tools running on Mariya's own computer may process the raw data.
   - **資料不放公開空間。** 不用公開雲端連結、不上 GitHub，資料夾列入 `.gitignore`；外部雲端 AI 對話只能看彙總表；在 Mariya 自己電腦上執行的 AI 工具可處理原始資料。
4. **Work independently.** Do not wait for or depend on J's analysis; the handed-over files are complete for parts A–B. If Mariya finds a data problem, note it and tell J rather than editing the files.
   - **獨立進行。** 不等待、不依賴 J 的分析；交接檔已足夠完成 A–B。發現資料問題時記下來告訴 J，不要直接修改檔案。
5. **Keep originals untouched and record versions.** Check the md5 values in section 3 on receipt, and write the data version and every threshold Mariya chooses into the outputs.
   - **不改原檔、記錄版本。** 收到檔案後核對第 3 節的 md5，並在成果中寫明資料版本與 Mariya 選的每個門檻。

## 6. Deliverables and timeline｜交付內容與時程

Hand everything to J by **11/4** so J can merge them into the report; the report entry is due 11/11.

所有成果請於 **11/4** 前交給 J，以便併入報告；作品 11/11 交件。

| Deliverable｜交付項目 | Content｜內容 | Target date｜目標日 |
| --- | --- | --- |
| Working search (A)｜可運作的搜尋 | English query → top 20 courses with department, level, language; send results for 2–3 topics to J to check the format｜交 2–3 個主題的結果給 J 確認格式 | 10/30 |
| Demand (B)｜需求 | Demand columns and topic summary row | 11/2 |
| Validation｜驗證 | 5–10 test topics; label each top-10 course relevant / partly / not; report Precision@10 per topic | 11/4 |
| Interface｜介面 | Streamlit (or similar) app plus a 60–90-second screen recording for the demo video | 11/4 |
| Result tables｜結果表 | One CSV per test topic (aggregates only) | 11/4 |
| Method note｜方法說明 | 1–2 pages, data version, model, definitions, thresholds, validation results, limitations | 11/4 |
| SDG audit (C, optional)｜SDGs 稽核（選做） | Suggested SDGs for untagged courses + a check of how well suggestions match existing tags | 11/6 |
| Code｜程式 | Scripts or notebook that rerun everything from the handed-over files | 11/4 |

Suggested test topics: *Generative AI in education*, *sustainable energy*, *digital health*, *learning analytics*, *climate change*, *semiconductors*, *space science*. Add a few that Mariya expects to have few matches, to see how the tool behaves at the edges.

建議測試主題如上；另加幾個預期相關課程很少的主題，觀察工具在邊界情況的表現。

**Required columns in result CSVs｜結果 CSV 的必要欄位**

Every result CSV must contain these columns with exactly these names, so J can join them to the concept clusters later. Mariya may add any other columns.

每份結果 CSV 都必須包含下列欄位，欄名完全相同，以便 J 之後接回概念群；Mariya 可自行加入其他欄位。

| Column｜欄名 | Content | 內容 |
| --- | --- | --- |
| `query` | Topic text as typed | 查詢主題原文 |
| `rank` | 1–20 | 排名 1–20 |
| `課程鍵` | Course key copied unchanged, e.g. `AC6003｜財務會計理論` | 課程鍵，原樣保留 |
| `similarity` | Cosine similarity, decimal | 相似度，小數 |
| `開課系所代碼` | 4-digit offering department code | 4 碼開課系所代碼 |
| `offered_ay113` | True/False, from `113學年有開` | 是否在 113 學年開課 |
| `enrolled` | AY113 enrolled students; blank if not offered | 113 學年修課人數；未開則留空 |
| `rejection_rate` | Proportion 0–1, not percent | 落選率，比例 0–1，不用百分比 |
| `other_dept_share` | Proportion 0–1 | 外系比例，比例 0–1 |
| `thin_syllabus` | True/False, from `文字不足` | 是否文字不足 |

Files are UTF-8; small cells hidden under rule 2 are left blank, not 0.

檔案用 UTF-8；依第 2 條隱藏的小格子留空，不填 0。

## 7. Known limitations｜已知限制

State these in the method note; they are properties of the data, not bugs to fix.

請寫進方法說明；這些是資料本身的性質，不是需要修正的錯誤。

| Limitation | 限制 | What to do｜因應 |
| --- | --- | --- |
| 926 of the 4,189 courses were not offered in AY113 (561 only in AY114, 365 in 1122 but not AY113), so they have no main-period demand data | 4,189 門課中有 926 門不在 113 學年開（561 門只在 114 學年開、365 門在 1122 開但 113 學年未開），沒有主要期間的需求資料 | Show them in A, leave demand blank; identify them with \`113學年有開\` = False｜A 照常列出、需求欄留空；以 \`113學年有開\` = False 判斷 |
| No drop or grade data: "enrolled" means got a seat | 不含退選與成績：「修到」實為「選上」 | Word results as "selected"｜結果用「選上」措辭 |
| About 0.4% of enrollments show a non-enrolled result in a later round but still count as enrolled | 約 0.4% 的修到紀錄在之後輪次出現非修到結果，仍算修到 | Accept; same as J's analysis｜接受，與 J 的分析一致 |
| No seat-capacity column | 沒有課程人數上限 | Use rejection rate as the demand-pressure proxy｜以落選率代表需求壓力 |
| 387 courses have thin syllabi | 387 門課文字不足 | Flag them in results｜在結果中標記 |
| Course text is mostly Chinese; queries are English | 課程文字多為中文，查詢為英文 | bge-m3 is multilingual; check a few results with J｜bge-m3 為多語言模型；抽幾筆結果與 J 確認 |
| No instructor link: research and teaching cannot be compared per person | 無法連到教師：研究與教學不能以個人對照 | Out of scope; report course- and department-level only｜不在範圍內，只報課程與系所層級 |
| Demand reflects timetable clashes and credit limits, not only interest | 需求也受衝堂與學分上限影響，不只是興趣 | Describe, don't infer cause｜只描述，不推論因果 |
