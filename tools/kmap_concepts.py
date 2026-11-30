"""보호자 안내서 지도: 주제 안의 '개념' 노드와 개념끼리의 연결을 만든다 (브레인스토밍 지도).

질문 하나가 개념 두세 개를 함께 다루면 그 개념들이 서로 이어진다.
예) "항생제를 먹다가 중간에 끊으면 내성이 생기나요?" → [복용·중단] ─ [내성]
같은 key 의 개념은 다른 주제에 있어도 서로 이어진다 (예: 열성경련).

결과: topic["cn"] = [{"k": key, "t": 이름}],  item["c"] = [개념 번호, ...]
실행: python3 tools/kmap_concepts.py   (kmap_tree.py 다음에)
"""
import json, os, re

LANGS = ["ko", "en", "zh", "zt", "ja", "vi", "th", "id", "es", "mn", "ar"]
KM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kmap")

def row(s):
    a = [x.strip() for x in s.split("|")]
    assert len(a) == 11, s
    return dict(zip(LANGS, a))

C = {}   # key → (labels, regex)
def con(key, label, rx):
    C[key] = (row(label), re.compile(rx))

# ── 항생제 ──
con("abx_basic", "항생제란|What antibiotics are|什么是抗生素|什麼是抗生素|抗生物質とは|Kháng sinh là gì|ยาปฏิชีวนะคืออะไร|Apa itu antibiotik|Qué son los antibióticos|Антибиотик гэж юу вэ|ما المضادات الحيوية", r"항생제란|독한|적게 쓸수록")
con("abx_res", "항생제 내성|Antibiotic resistance|抗生素耐药|抗生素抗藥性|薬剤耐性|Kháng kháng sinh|เชื้อดื้อยา|Resistensi antibiotik|Resistencia a antibióticos|Антибиотикт тэсвэржилт|مقاومة المضادات الحيوية", r"내성")
con("abx_dose", "복용·중단|Taking & stopping|服用与停药|服用與停藥|飲み方・中止|Uống & ngừng thuốc|การกินและหยุดยา|Minum & berhenti|Tomar y suspender|Уух ба зогсоох|التناول والإيقاف", r"중단|끊|며칠|빠뜨|중간에|여러 개|센 약|우유와 함께|같은 약")
con("abx_side", "부작용·알레르기|Side effects & allergy|副作用与过敏|副作用與過敏|副作用・アレルギー|Tác dụng phụ & dị ứng|ผลข้างเคียงและแพ้ยา|Efek samping & alergi|Efectos secundarios y alergia|Гаж нөлөө ба харшил|الآثار الجانبية والحساسية", r"알레르기|아나필락시스|독한|면역력")
con("abx_baby", "아기·모유 수유|Babies & breastfeeding|婴儿与哺乳|嬰兒與哺乳|赤ちゃん・授乳|Trẻ nhỏ & cho bú|ทารกและการให้นม|Bayi & menyusui|Bebés y lactancia|Нялх хүүхэд ба хөхүүл|الرضع والرضاعة", r"아기|모유")
con("abx_when", "언제 필요한가|When they're needed|何时需要|何時需要|必要なとき|Khi nào cần|เมื่อไรจำเป็น|Kapan diperlukan|Cuándo se necesitan|Хэзээ хэрэгтэй|متى نحتاجها", r"언제 항생제|써야|감기|세균감염|다른 병원")
con("abx_ent", "중이염·부비동염|Ear & sinus infections|中耳炎与鼻窦炎|中耳炎與鼻竇炎|中耳炎・副鼻腔炎|Viêm tai & viêm xoang|หูชั้นกลางและไซนัสอักเสบ|Infeksi telinga & sinus|Otitis y sinusitis|Чих ба синусын үрэвсэл|التهاب الأذن والجيوب", r"중이염|부비동염")
con("abx_skin", "연고·상처|Ointments & scrapes|药膏与伤口|藥膏與傷口|軟膏・傷|Thuốc mỡ & vết xước|ยาทาและแผลถลอก|Salep & luka lecet|Pomadas y raspaduras|Тос ба шалбархай|المراهم والخدوش", r"연고|찰과상")
con("abx_home", "병원·가정에서 할 일|At the clinic & at home|就诊与居家|就診與居家|受診後と家庭で|Ở phòng khám & tại nhà|ที่โรงพยาบาลและที่บ้าน|Di klinik & di rumah|En la consulta y en casa|Эмнэлэг ба гэрт|في العيادة وفي المنزل", r"병원에 다녀온|가정에서|줄이려면")

# ── 경련과 뇌전증 ──
con("febsz", "열성경련|Febrile seizures|热性惊厥|熱性痙攣|熱性けいれん|Co giật do sốt|ชักจากไข้|Kejang demam|Convulsiones febriles|Халууралтын таталт|التشنج الحموي", r"열성")
con("epi", "뇌전증|Epilepsy|癫痫|癲癇|てんかん|Động kinh|โรคลมชัก|Epilepsi|Epilepsia|Эпилепси|الصرع", r"뇌전증|경련파")
con("sz_type", "발작의 종류|Types of seizures|发作类型|發作類型|発作の種類|Các loại cơn co giật|ชนิดของอาการชัก|Jenis kejang|Tipos de crisis|Таталтын төрөл|أنواع النوبات", r"종류|유형|국소|멍|뻣뻣|움찔|영아연축|발작 때|발작에는|이것도|단순열성경련과 복합|증상")
con("sz_er", "응급 대처|First aid|急救处理|急救處理|応急手当|Sơ cứu|การปฐมพยาบาล|Pertolongan pertama|Primeros auxilios|Анхны тусламж|الإسعاف الأولي", r"대처|119|응급|입에|파래|끝난 후|해서는 안|일으켰을 때|일으키면")
con("sz_dx", "검사·진단|Tests & diagnosis|检查与诊断|檢查與診斷|検査・診断|Xét nghiệm & chẩn đoán|การตรวจและวินิจฉัย|Tes & diagnosis|Pruebas y diagnóstico|Шинжилгээ ба онош|الفحوص والتشخيص", r"검사|진단|동영상|일지|뇌파")
con("sz_tx", "약·치료|Medicine & treatment|药物与治疗|藥物與治療|薬・治療|Thuốc & điều trị|ยาและการรักษา|Obat & pengobatan|Medicación y tratamiento|Эм ба эмчилгээ|الدواء والعلاج", r"치료|약|케톤|수술|신경자극|뇌량|난치")
con("sz_life", "학교·마음·생활|School, feelings & daily life|学校、心理与生活|學校、心理與生活|学校・心・生活|Trường học, cảm xúc & sinh hoạt|โรงเรียน จิตใจ และชีวิตประจำวัน|Sekolah, perasaan & keseharian|Escuela, emociones y vida diaria|Сургууль, сэтгэл ба өдөр тутам|المدرسة والمشاعر والحياة اليومية", r"학교|친구|마음|형제|운동|일상|생활|ADHD|집중력|기억력|상황")
con("sz_course", "재발·예후·유전|Recurrence, outlook & genes|复发、预后与遗传|復發、預後與遺傳|再発・経過・遺伝|Tái phát, tiên lượng & di truyền|การกลับเป็นซ้ำ การพยากรณ์ และพันธุกรรม|Kambuh, prognosis & genetik|Recaídas, pronóstico y genes|Дахилт, тавилан ба удамшил|الانتكاس والمآل والوراثة", r"재발|완치|발전|유전|위험 요인|예방")
con("sz_basic", "경련이란|What a seizure is|什么是惊厥|什麼是痙攣|けいれんとは|Co giật là gì|อาการชักคืออะไร|Apa itu kejang|Qué es una convulsión|Таталт гэж юу вэ|ما النوبة", r"경련이란 무엇|경련과 뇌전증의 차이|열 없이|노로|^뇌전증이란|^소아 뇌전증이 무엇")

TOPICS = {
 "항생제 바로 알기": ["abx_basic", "abx_res", "abx_dose", "abx_side", "abx_baby", "abx_when", "abx_ent", "abx_skin", "abx_home"],
 "경련과 뇌전증": ["febsz", "epi", "sz_type", "sz_er", "sz_dx", "sz_tx", "sz_life", "sz_course", "sz_basic"],
}
MAXC = 3

def plan(t):
    keys = TOPICS.get(t["title"])
    if not keys: return None
    cs = []
    for it in t["items"]:
        q = it["q"]
        hit = [i for i, k in enumerate(keys) if C[k][1].search(q)]
        if not hit:
            sec = it.get("sec") or ""
            hit = [i for i, k in enumerate(keys) if C[k][1].search(sec)][:1]
        cs.append(hit[:MAXC])
    used = sorted({i for h in cs for i in h})
    remap = {o: n for n, o in enumerate(used)}
    return [keys[i] for i in used], [[remap[i] for i in h] for h in cs]

def main():
    ko = json.load(open(os.path.join(KM, "ko.json")))
    plans = [[plan(t) for t in c["topics"]] for c in ko["chapters"]]
    for lang in LANGS:
        p = os.path.join(KM, lang + ".json"); d = json.load(open(p))
        for ci, c in enumerate(d["chapters"]):
            for ti, t in enumerate(c["topics"]):
                pl = plans[ci][ti]
                t.pop("cn", None)
                for it in t["items"]: it.pop("c", None)
                if not pl: continue
                keys, cs = pl
                t["cn"] = [{"k": k, "t": C[k][0][lang]} for k in keys]
                for it, h in zip(t["items"], cs):
                    if h: it["c"] = h
        json.dump(d, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    for ci, c in enumerate(ko["chapters"]):
        for ti, t in enumerate(c["topics"]):
            pl = plans[ci][ti]
            if not pl: continue
            keys, cs = pl
            print("==", t["title"])
            for it, h in zip(t["items"], cs):
                print("  ", " + ".join(C[keys[i]][0]["ko"] for i in h) or "(없음)", "|", it["q"][:50])

if __name__ == "__main__":
    main()
