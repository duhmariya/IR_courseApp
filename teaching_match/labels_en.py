"""English labels for department / level / language values (display only).
Unknown values fall back to the original text, so nothing breaks if a new one appears."""

DEPT = {
 "中國文學系": "Chinese Literature", "亞際文化研究國際碩士學位學程(台灣聯合大學系統)": "Inter-Asia Cultural Studies (UST Intl. Master's)",
 "人力資源管理研究所碩士班": "Human Resource Management (MA)", "人工智慧國際碩士學位學程": "AI Intl. Master's Program",
 "企業管理學系": "Business Administration", "光電科學與工程學系": "Optics & Photonics", "化學學系": "Chemistry",
 "化學工程與材料工程學系": "Chemical & Materials Engineering", "哲學研究所碩士班": "Philosophy (MA)",
 "國際經營管理碩士學位學程": "Intl. Business Management (Master's)", "土木工程學系": "Civil Engineering",
 "土木工程學系營建管理碩士班": "Civil Eng. Construction Mgmt (MA)", "地球科學學系": "Earth Sciences",
 "地球科學學院學士班": "College of Earth Sciences (BA)", "地球系統科學國際研究生博士學位學程": "Earth System Science (Intl. PhD)",
 "大氣科學學系": "Atmospheric Sciences", "天文研究所碩士班": "Astronomy (MA)", "太空科學與工程學系": "Space Science & Engineering",
 "學務處-服務學習發展中心": "Service-Learning Center", "學務處-職涯發展中心": "Career Development Center",
 "學習與教學研究所碩士班": "Learning & Teaching (MA)", "客家語文暨社會科學學系": "Hakka Language & Social Sciences",
 "客家語文暨社會科學學系客家研究博士班": "Hakka Studies (PhD)", "客家語文暨社會科學學系客家研究碩士在職專班": "Hakka Studies (In-service MA)",
 "客家語文暨社會科學學系客家社會及政策碩士班": "Hakka Society & Policy (MA)", "客家語文暨社會科學學系客家語文碩士班": "Hakka Language (MA)",
 "工學院": "College of Engineering", "工學院學士班": "College of Engineering (BA)", "工業管理研究所碩士班": "Industrial Management (MA)",
 "師資培育中心": "Teacher Education Center", "應用地質研究所碩士班": "Applied Geology (MA)", "數學系": "Mathematics",
 "文學院": "College of Liberal Arts", "文學院學士班": "College of Liberal Arts (BA)", "會計研究所碩士班": "Accounting (MA)", "材料科學與工程研究所碩士班": "Materials Science & Eng. (MA)",
 "核心通識課程": "Core General Education", "機械工程學系": "Mechanical Engineering", "歷史研究所碩士班": "History (MA)",
 "水文與海洋科學研究所碩士班": "Hydrology & Ocean Sciences (MA)", "永續去碳科技碩士學位學程": "Sustainable Decarbonization Tech (Master's)",
 "永續綠能科技碩士學位學程": "Sustainable Green Energy Tech (Master's)", "永續與綠能科技研究學院": "Sustainability & Green Energy Institute",
 "永續領導力碩士學位學程": "Sustainable Leadership (Master's)", "法國語文學系": "French Language & Literature",
 "法律與政府學系": "Law & Government", "物理學系": "Physics", "理學院": "College of Science", "理學院學士班": "College of Science (BA)",
 "環境工程研究所碩士班": "Environmental Engineering (MA)", "環境科技博士學位學程(台灣聯合大學系統)": "Environmental Technology (UST PhD)",
 "生命科學系": "Life Sciences", "生醫理工學院": "College of Biomedical Sci. & Eng.", "生醫科學與工程學系": "Biomedical Sci. & Eng.",
 "生醫科學與工程學系生物醫學工程碩士班": "Biomedical Engineering (MA)", "生醫科學與工程學系系統生物與生物資訊碩士班": "Systems Biology & Bioinformatics (MA)",
 "生醫科學與工程學系跨領域轉譯醫學博士班": "Translational Medicine (PhD)", "產業經濟研究所碩士班": "Industrial Economics (MA)",
 "管理學院": "College of Management", "管理學院碩士在職現役軍人營區專班": "Management (Military In-service MA)",
 "管理學院高階主管企管碩士班": "Executive MBA", "統計研究所碩士班": "Statistics (MA)", "經濟學系": "Economics",
 "網路學習科技研究所碩士班": "Network Learning Technology (MA)", "總教學中心": "General Education Center",
 "能源工程研究所碩士班": "Energy Engineering (MA)", "臺灣大專院校人工智慧學程聯盟": "Taiwan University AI Program Alliance",
 "英美語文學系": "English Language & Literature", "藝術學研究所碩士班": "Art Studies (MA)", "認知神經科學研究所碩士班": "Cognitive Neuroscience (MA)",
 "語言中心": "Language Center", "財務金融學系": "Finance", "資訊工程學系": "Computer Science & Info. Eng.",
 "資訊管理學系": "Information Management", "資訊電機學院學士班": "College of EECS (BA)",
 "跨領域神經科學國際研究生博士學位學程": "Interdisciplinary Neuroscience (Intl. PhD)", "軍訓室": "Military Training Office",
 "通訊工程學系": "Communication Engineering", "通識教育中心": "General Education Center (GEC)", "遙測科技碩士學位學程": "Remote Sensing Tech (Master's)",
 "電機工程學系": "Electrical Engineering", "體育室": "Physical Education",
}
LEVEL = {"學士班": "Undergraduate", "碩博同修": "Master's/PhD joint", "碩士班": "Master's", "碩士在職專班": "In-service Master's",
         "博士班": "PhD", "師資培育": "Teacher education"}
LANG = {"國語": "Mandarin", "英語": "English", "部份英語": "Partly English", "客語": "Hakka", "部份客語": "Partly Hakka",
        "法語": "French", "日語": "Japanese"}

def _tr(value, table):
    if value is None or value != value:
        return value
    s = str(value)
    if s in table:
        return table[s]
    parts = [p.strip() for p in s.replace(",", "、").split("、") if p.strip()]
    if len(parts) > 1:
        return " + ".join(table.get(p, p) for p in parts)
    return s

def dept_en(v):  return _tr(v, DEPT)
def level_en(v): return _tr(v, LEVEL)
def lang_en(v):  return _tr(v, LANG)
