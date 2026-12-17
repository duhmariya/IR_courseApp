pip install deep-translator
python -c "
from deep_translator import GoogleTranslator
import pandas as pd, json, time
df = pd.read_csv('course_names.csv')
names = df['課程名稱'].dropna().unique().tolist()
t = GoogleTranslator(source='zh-TW', target='en')
result = {}
for i, name in enumerate(names):
    try:
        result[name] = t.translate(name)
    except:
        result[name] = name
    if i % 50 == 0:
        print(f'{i}/{len(names)}')
    time.sleep(0.05)
with open('translations.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print('Done! Saved translations.json')
"