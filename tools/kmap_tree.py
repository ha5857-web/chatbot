"""보호자 안내서 지도(kmap/*.json)에 가지(branch) 정보를 붙인다.

주제(topic) 아래를  [질환/대상] → [측면(기본·원인·증상·진단·치료·응급·생활·경과)] → 질문
처럼 가지치기한다. 분류는 한국어 질문(ko.json)으로 하고, 같은 순서의 다른 언어 파일에
같은 가지 번호를 붙인다. 가지 이름은 아래 번역표에서 가져온다.

결과: topic["br"] = [{"t": 이름, "p": 부모 가지 번호(-1=주제), "k": "s"|"a"}]
      item["b"]  = 이 질문이 달린 가지 번호(-1=주제에 바로)
다시 실행해도 같은 결과가 나온다:  python3 tools/kmap_tree.py
"""
import json, re, os, sys

LANGS = ["ko", "en", "zh", "zt", "ja", "vi", "th", "id", "es", "mn", "ar"]
HERE = os.path.dirname(os.path.abspath(__file__))
KM = os.path.join(HERE, "..", "kmap")

def row(s):
    a = [x.strip() for x in s.split("|")]
    assert len(a) == 11, s
    return dict(zip(LANGS, a))

# ── 측면(aspect) ──
ASPECTS = [
 ("basic", row("기본 이해|Basics|基本认识|基本認識|基本を知る|Hiểu cơ bản|ความรู้พื้นฐาน|Pemahaman dasar|Conceptos básicos|Үндсэн ойлголт|أساسيات")),
 ("cause", row("원인·위험|Causes & risks|原因与风险|原因與風險|原因・リスク|Nguyên nhân & nguy cơ|สาเหตุและความเสี่ยง|Penyebab & risiko|Causas y riesgos|Шалтгаан ба эрсдэл|الأسباب والمخاطر")),
 ("sym", row("증상·구분|Symptoms & telling apart|症状与区分|症狀與區分|症状・見分け方|Triệu chứng & phân biệt|อาการและการแยกแยะ|Gejala & membedakan|Síntomas y diferencias|Шинж тэмдэг ба ялгах|الأعراض والتمييز")),
 ("dx", row("진단·검사|Diagnosis & tests|诊断与检查|診斷與檢查|診断・検査|Chẩn đoán & xét nghiệm|การวินิจฉัยและการตรวจ|Diagnosis & pemeriksaan|Diagnóstico y pruebas|Онош ба шинжилгээ|التشخيص والفحوص")),
 ("tx", row("치료·약|Treatment & medicine|治疗与用药|治療與用藥|治療・薬|Điều trị & thuốc|การรักษาและยา|Pengobatan & obat|Tratamiento y medicamentos|Эмчилгээ ба эм|العلاج والأدوية")),
 ("er", row("응급·대처|Emergencies & what to do|急救与应对|急救與應對|救急・対処|Cấp cứu & xử trí|ภาวะฉุกเฉินและการรับมือ|Darurat & penanganan|Urgencias y qué hacer|Яаралтай үед ба арга хэмжээ|الطوارئ وما يجب فعله")),
 ("life", row("생활·예방|Daily care & prevention|生活与预防|生活與預防|生活・予防|Sinh hoạt & phòng ngừa|การดูแลประจำวันและการป้องกัน|Perawatan harian & pencegahan|Cuidados diarios y prevención|Өдөр тутмын арчилгаа ба урьдчилан сэргийлэх|الرعاية اليومية والوقاية")),
 ("prog", row("경과·재발|Outlook & recurrence|病程与复发|病程與復發|経過・再発|Diễn tiến & tái phát|การดำเนินโรคและการกลับเป็นซ้ำ|Perjalanan & kekambuhan|Evolución y recaídas|Явц ба дахилт|المآل والانتكاس")),
]
MORE = row("더 알아보기|More questions|更多问题|更多問題|その他の質問|Câu hỏi khác|คำถามอื่น ๆ|Pertanyaan lain|Más preguntas|Бусад асуулт|أسئلة أخرى")

R = lambda s: re.compile(s)
ASPECT_RULES = [  # 위에서부터 먼저 맞는 것
 ("er",   R(r"응급|119|(즉시|바로|당장).{0,6}병원|병원에 (바로 )?가야|언제 병원|병원에 가나요|병원 가도|신고|하임리히|대처|막혔을 때|의식이 없|토하게|파래지|해서는 안|하지 말아야|끝난 후|발작 중|발작이 일어나|먼저 해야|먼저 할")),
 ("er",   R(r"(어요|었는데|았는데|했는데|는데)[.,]?\s.*어떻게 (해야 )?하나요")),
 ("dx",   R(r"진단|검사|평가|선별|알아챌|어떻게 알|확진|M-CHAT|사진")),
 ("tx",   R(r"치료|약(?!시|하)|연고|수술|주사|흡입|스테로이드|요법|처방|드레싱|안경|렌즈|교정|장치|내시경|제거|레이저|복용|백신|접종|타미플루|페라미플루|기피제를|보조기|냉각|물집|소독|발라도|바르나요|사용해도|써도 되|먹여도|먹어도 되|끊어도")),
 ("life", R(r"예방|막으려면|막을 수")),
 ("cause",R(r"원인|왜 |왜\?|유전|위험 요인|요인|위험군|일으키|생기나요|생길 수|생기면|옮|악화|감염되")),
 ("prog", R(r"재발|완치|좋아지|평생|예후|발전|크면|후유증|합병증|흉터|장기적|오래|저절로|낫나요|나아지|회복|지켜봐|기다려|더 지켜|영향|경과|관찰")),
 ("life", R(r"관리|생활|운동|학교|유치원|음식|식이|식사|먹여|목욕|보습|환경|여행|캠핑|습관|교육|부모|형제|마음|심리|스트레스|계절|일상|위생|손 씻|기침 예절|친구|준비|수면|옷|세제|보관|장난감|적응")),
 ("sym",  R(r"증상|특징|나타나|신호|모습|심각")),
 ("basic",R(r"무엇인가요|이란|란 무엇|어떤 병|정의|종류|유형|뜻|무슨 |얼마나 자주|몇 살|핵심|정리|메시지|읽어야")),
 ("sym",  R(r"차이|구분|구별|다른가|다른 점|다른가요|어떤가요|인가요\?|일까요|수 있나요|괜찮|정상")),
]
def aspect_of(q):
    for k, rx in ASPECT_RULES:
        if rx.search(q):
            return k
    return "basic"

# ── 질환/대상(subject): 여러 질환이 섞인 주제만 ──
S = {}
def subj(key, label, rx):
    S[key] = (row(label), re.compile(rx) if rx else None)

# 경련과 뇌전증
subj("febsz", "열성경련|Febrile seizures|热性惊厥|熱性痙攣|熱性けいれん|Co giật do sốt|ชักจากไข้|Kejang demam|Convulsiones febriles|Халууралтын таталт|التشنج الحموي", r"열성")
subj("epi", "뇌전증|Epilepsy|癫痫|癲癇|てんかん|Động kinh|โรคลมชัก|Epilepsi|Epilepsia|Эпилепси|الصرع", r"뇌전증|발작|난치|케톤|영아연축|경련파|신경자극|뇌량")
subj("sz", "경련 기본·응급|Seizure basics & first aid|惊厥基础与急救|痙攣基礎與急救|けいれんの基本と応急手当|Co giật: cơ bản & sơ cứu|พื้นฐานอาการชักและการปฐมพยาบาล|Dasar kejang & pertolongan pertama|Convulsiones: básicos y primeros auxilios|Таталтын үндэс ба анхны тусламж|أساسيات النوبات والإسعاف", None)
# 어지럼증
subj("anemia", "빈혈|Anemia|贫血|貧血|貧血|Thiếu máu|โลหิตจาง|Anemia|Anemia|Цус багадалт|فقر الدم", r"빈혈")
subj("hypo", "저혈당|Low blood sugar|低血糖|低血糖|低血糖|Hạ đường huyết|น้ำตาลในเลือดต่ำ|Gula darah rendah|Hipoglucemia|Цусан дахь сахар багадалт|انخفاض سكر الدم", r"저혈당")
subj("dehyd", "탈수|Dehydration|脱水|脫水|脱水|Mất nước|ภาวะขาดน้ำ|Dehidrasi|Deshidratación|Шингэн алдалт|الجفاف", r"탈수|물을|수분")
subj("vaso", "미주신경성 실신|Vasovagal fainting|血管迷走性晕厥|血管迷走性暈厥|迷走神経反射性失神|Ngất do phản xạ phế vị|เป็นลมจากเส้นประสาทเวกัส|Pingsan vasovagal|Síncope vasovagal|Вагусын ухаан алдалт|الإغماء الوعائي المبهمي", r"미주신경")
subj("ortho", "기립성 저혈압|Orthostatic hypotension|体位性低血压|姿勢性低血壓|起立性低血圧|Hạ huyết áp tư thế|ความดันต่ำเมื่อลุกยืน|Hipotensi ortostatik|Hipotensión ortostática|Босоход даралт буурах|انخفاض الضغط الانتصابي", r"기립")
subj("migr", "편두통성 어지럼|Vestibular migraine|前庭性偏头痛|前庭性偏頭痛|片頭痛性めまい|Chóng mặt do đau nửa đầu|เวียนศีรษะจากไมเกรน|Vertigo migren|Migraña vestibular|Мигрений толгой эргэлт|الدوار الشقيقي", r"편두통")
subj("bppv", "이석증·귀|Inner ear (BPPV)|耳石症与耳部|耳石症與耳部|耳石・耳|Sỏi tai & tai|นิ่วในหูชั้นใน|Batu telinga & telinga|Oído interno (VPPB)|Чихний чулуу ба чих|حصى الأذن والأذن", r"이석|중이염|현훈")
subj("dizzy", "어지럼증 전반|Dizziness in general|头晕总论|頭暈總論|めまい全般|Chóng mặt nói chung|อาการเวียนศีรษะทั่วไป|Pusing secara umum|Mareo en general|Толгой эргэлт ерөнхий|الدوار بشكل عام", None)
# 이물질
subj("airway", "기도 막힘·질식|Choking & blocked airway|气道异物与窒息|氣道異物與窒息|窒息・気道異物|Hóc dị vật & nghẹt thở|สำลักและทางเดินหายใจอุดกั้น|Tersedak & saluran napas tersumbat|Atragantamiento y vía aérea|Амьсгалын зам бөглөрөх|الاختناق وانسداد مجرى الهواء", r"기도|하임리히|질식|기침을 하고|의식이 없")
subj("noseear", "코·귀 이물질|Objects in nose or ear|鼻耳异物|鼻耳異物|鼻・耳の異物|Dị vật mũi, tai|สิ่งแปลกปลอมในจมูกและหู|Benda di hidung atau telinga|Objetos en nariz u oído|Хамар, чихэнд орсон юм|أجسام في الأنف أو الأذن", r"코에|코와|귀에|귀의")
subj("swal", "삼킨 물건|Swallowed objects|误吞异物|誤吞異物|誤飲|Nuốt dị vật|กลืนสิ่งแปลกปลอม|Benda tertelan|Objetos tragados|Залгисан юм|الأجسام المبتلعة", r"삼키|삼킨|삼켰|전지|자석|폴리머|식도|위나 장|내시경|대변으로|배출|날카로운|입에 넣|열매|패혈증|천공|음식물")
subj("fb", "이물질 사고 전반|Foreign body accidents in general|异物事故总论|異物事故總論|異物事故全般|Tai nạn dị vật nói chung|อุบัติเหตุสิ่งแปลกปลอมทั่วไป|Kecelakaan benda asing umum|Accidentes por cuerpo extraño|Гадны биет осол ерөнхий|حوادث الأجسام الغريبة عامة", None)
# 독감
subj("covid", "코로나19|COVID-19|新冠肺炎|新冠肺炎|新型コロナ|COVID-19|โควิด-19|COVID-19|COVID-19|Ковид-19|كوفيد-19", r"코로나")
subj("rsv", "다른 호흡기 바이러스|Other respiratory viruses|其他呼吸道病毒|其他呼吸道病毒|その他の呼吸器ウイルス|Virus hô hấp khác|ไวรัสทางเดินหายใจอื่น ๆ|Virus pernapasan lain|Otros virus respiratorios|Бусад амьсгалын вирус|فيروسات تنفسية أخرى", r"RS|메타뉴모|호흡기바이러스|호흡기 병|겨울철")
subj("flu", "독감·백신|Flu & vaccine|流感与疫苗|流感與疫苗|インフルエンザ・ワクチン|Cúm & vắc xin|ไข้หวัดใหญ่และวัคซีน|Flu & vaksin|Gripe y vacuna|Томуу ба вакцин|الإنفلونزا واللقاح", r"독감|백신|접종|타미플루|페라미플루|치료제|고위험군")
subj("resp", "감염 예방·응급|Prevention & urgent care|预防与急诊|預防與急診|予防・救急|Phòng bệnh & cấp cứu|การป้องกันและเหตุฉุกเฉิน|Pencegahan & darurat|Prevención y urgencias|Урьдчилан сэргийлэх ба яаралтай|الوقاية والرعاية العاجلة", None)
# 비염·축농증
subj("sinus", "축농증|Sinusitis|鼻窦炎|鼻竇炎|副鼻腔炎|Viêm xoang|ไซนัสอักเสบ|Sinusitis|Sinusitis|Синусит|التهاب الجيوب الأنفية", r"^(?!.*비염).*(축농증|부비동)")
subj("rhin", "비염|Rhinitis|鼻炎|鼻炎|鼻炎|Viêm mũi|จมูกอักเสบ|Rinitis|Rinitis|Хамрын үрэвсэл|التهاب الأنف", r"^(?!.*(축농증|부비동)).*비염")
subj("rs", "비염·축농증 함께|Rhinitis & sinusitis together|鼻炎与鼻窦炎|鼻炎與鼻竇炎|鼻炎と副鼻腔炎|Viêm mũi & viêm xoang|จมูกอักเสบและไซนัสอักเสบ|Rinitis & sinusitis|Rinitis y sinusitis|Хамар ба синусын үрэвсэл|التهاب الأنف والجيوب", None)
# 열 동반 발진
subj("vari", "수두|Chickenpox|水痘|水痘|水ぼうそう|Thủy đậu|อีสุกอีใส|Cacar air|Varicela|Салхин цэцэг|جدري الماء", r"수두(?!와 홍역)")
subj("meas", "홍역|Measles|麻疹|麻疹|はしか|Sởi|หัด|Campak|Sarampión|Улаанбурхан|الحصبة", r"홍역")
subj("scar", "성홍열|Scarlet fever|猩红热|猩紅熱|猩紅熱|Sốt tinh hồng nhiệt|ไข้อีดำอีแดง|Demam skarlet|Escarlatina|Час улаан тууралт|الحمى القرمزية", r"성홍열")
subj("rub", "풍진|Rubella|风疹|德國麻疹|風しん|Rubella|หัดเยอรมัน|Rubella|Rubéola|Улаануурхай|الحصبة الألمانية", r"풍진")
subj("hhv", "돌발진·수족구|Roseola & HFMD|幼儿急疹与手足口病|幼兒急疹與手足口病|突発性発疹・手足口病|Sốt phát ban & tay chân miệng|ส่าไข้และมือเท้าปาก|Roseola & flu Singapura|Roséola y boca-mano-pie|Гэнэтийн тууралт ба гар-хөл-ам|الوردية ومرض اليد والقدم والفم", r"돌발진|수족구")
subj("rash", "발진 구분 전반|Telling rashes apart|皮疹区分总论|皮疹區分總論|発疹の見分け方全般|Phân biệt phát ban|การแยกผื่นทั่วไป|Membedakan ruam|Distinguir erupciones|Тууралтыг ялгах|التمييز بين الطفح", None)
# 감염성 피부질환
subj("imp", "농가진|Impetigo|脓疱疮|膿痂疹|とびひ|Chốc lở|พุพอง|Impetigo|Impétigo|Идээт тууралт|القوباء", r"농가진")
subj("mc", "물사마귀|Molluscum|传染性软疣|傳染性軟疣|水いぼ|U mềm lây|หูดข้าวสุก|Moluskum|Molusco contagioso|Усан үү|المليساء المعدية", r"물사마귀")
subj("wart", "사마귀|Warts|疣|疣|いぼ|Mụn cóc|หูด|Kutil|Verrugas|Үү|الثآليل", r"(?<!물)사마귀")
subj("tinea", "백선|Ringworm|体癣|體癬|たむし|Nấm da|กลาก|Kurap|Tiña|Мөөгөнцөр|السعفة", r"백선")
subj("tv", "어루러기|Tinea versicolor|花斑癣|汗斑|癜風|Lang ben|เกลื้อน|Panu|Pitiriasis versicolor|Алаг мөөгөнцөр|النخالية المبرقشة", r"어루러기")
subj("scab", "옴|Scabies|疥疮|疥瘡|疥癬|Ghẻ|หิด|Kudis|Sarna|Хамуу|الجرب", r"옴")
subj("skin", "피부 증상 구분|Telling skin spots apart|皮肤症状区分|皮膚症狀區分|皮膚症状の見分け方|Phân biệt dấu hiệu da|การแยกอาการทางผิวหนัง|Membedakan gejala kulit|Distinguir lesiones de piel|Арьсны шинжийг ялгах|التمييز بين أعراض الجلد", None)
# 사시
subj("eso", "내사시|Inward turning eye (esotropia)|内斜视|內斜視|内斜視|Lác trong|ตาเหล่เข้าใน|Juling ke dalam|Endotropía|Дотогшоо хялар|الحول الإنسي", r"내사시")
subj("exo", "외사시|Outward turning eye (exotropia)|外斜视|外斜視|外斜視|Lác ngoài|ตาเหล่ออกนอก|Juling ke luar|Exotropía|Гадагшаа хялар|الحول الوحشي", r"외사시")
subj("amb", "약시|Lazy eye (amblyopia)|弱视|弱視|弱視|Nhược thị|ตาขี้เกียจ|Mata malas|Ojo vago (ambliopía)|Сул хараа|كسل العين", r"약시")
subj("strab", "사시 전반|Strabismus in general|斜视总论|斜視總論|斜視全般|Lác mắt nói chung|ตาเหล่ทั่วไป|Juling secara umum|Estrabismo en general|Хялар ерөнхий|الحول بشكل عام", None)
subj("hyper", "원시|Farsightedness|远视|遠視|遠視|Viễn thị|สายตายาว|Rabun dekat|Hipermetropía|Алсын хараа|طول النظر", r"원시")
subj("refr", "굴절 이상·눈 관리|Refractive errors & eye care|屈光不正与护眼|屈光不正與護眼|屈折異常・目のケア|Tật khúc xạ & chăm sóc mắt|สายตาผิดปกติและการดูแลดวงตา|Kelainan refraksi & perawatan mata|Errores refractivos y cuidado ocular|Хугарлын гажиг ба нүдний арчилгаа|أخطاء الانكسار والعناية بالعين", None)
# 탈장·음낭수종
subj("hern", "서혜부탈장|Inguinal hernia|腹股沟疝|腹股溝疝氣|鼠径ヘルニア|Thoát vị bẹn|ไส้เลื่อนขาหนีบ|Hernia inguinalis|Hernia inguinal|Цавины ивэрхий|الفتق الإربي", r"^(?!.*음낭수종).*탈장")
subj("hydro", "음낭수종|Hydrocele|鞘膜积液|鞘膜積液|陰嚢水腫|Tràn dịch màng tinh hoàn|ถุงน้ำอัณฑะ|Hidrokel|Hidrocele|Төмсөгний усан хаван|القيلة المائية", r"^(?!.*탈장).*음낭수종")
subj("hh", "탈장·음낭수종 함께|Hernia & hydrocele together|疝与鞘膜积液|疝氣與鞘膜積液|ヘルニアと陰嚢水腫|Thoát vị & tràn dịch|ไส้เลื่อนและถุงน้ำ|Hernia & hidrokel|Hernia e hidrocele|Ивэрхий ба усан хаван|الفتق والقيلة", None)
# 발달 체크리스트 (영역별)
subj("gross", "대근육·운동|Gross motor|大运动|大動作|粗大運動|Vận động thô|กล้ามเนื้อมัดใหญ่|Motorik kasar|Motricidad gruesa|Том булчин|الحركة الكبرى", r"가누기|뒤집기|앉|기기는|서기|걷|걸어|배밀이|대근육|발을 못")
subj("fine", "소근육|Fine motor|精细动作|精細動作|微細運動|Vận động tinh|กล้ามเนื้อมัดเล็ก|Motorik halus|Motricidad fina|Жижиг булчин|الحركة الدقيقة", r"잡기|소근육")
subj("lang", "언어|Language|语言|語言|ことば|Ngôn ngữ|ภาษา|Bahasa|Lenguaje|Хэл яриа|اللغة", r"옹알이|말을|말이|말을 더듬|단어|발음|언어|한글|소리 반응")
subj("social", "사회성·정서|Social & emotional|社交与情绪|社交與情緒|社会性・情緒|Xã hội & cảm xúc|สังคมและอารมณ์|Sosial & emosi|Social y emocional|Нийгэм ба сэтгэл хөдлөл|الاجتماعي والعاطفي", r"미소|낯가림|이름을 불러|가리키기|모방|놀이|감정|사회성|자폐|M-CHAT|ADHD|배변")
subj("devb", "읽는 법·위험 신호|How to read & red flags|阅读方法与警示信号|閱讀方法與警示訊號|見方と注意サイン|Cách đọc & dấu hiệu cảnh báo|วิธีอ่านและสัญญาณเตือน|Cara membaca & tanda bahaya|Cómo leerlo y señales de alerta|Унших арга ба анхааруулах дохио|طريقة القراءة وعلامات الخطر", None)

# 포경수술
subj("cafter", "수술 후 관리|After surgery|术后护理|術後照護|手術後のケア|Chăm sóc sau mổ|การดูแลหลังผ่าตัด|Perawatan setelah operasi|Después de la cirugía|Хагалгааны дараах арчилгаа|بعد الجراحة", r"수술 후|관리와|흉터|소대|감각|합병증")
subj("cphim", "포경 상태 이해|Understanding phimosis|了解包茎|了解包莖|包茎を知る|Hiểu về hẹp bao quy đầu|ทำความเข้าใจภาวะหนังหุ้มปลายตีบ|Memahami fimosis|Entender la fimosis|Фимозыг ойлгох|فهم تضيق القلفة", r"포경이란|포경 상태|생리적|병적|포피|벗기|부풀|자연포경")
subj("ctime", "수술 필요·시기|Whether & when to operate|是否手术与时机|是否手術與時機|手術の必要性と時期|Có cần mổ & khi nào|ความจำเป็นและช่วงเวลาผ่าตัด|Perlu operasi & kapan|Si operar y cuándo|Хагалгаа хэрэгтэй эсэх ба хугацаа|هل تلزم الجراحة ومتى", r"필요|언제|시기|어릴 때|고학년|꼭 (해야|시켜)")
subj("cbasic", "수술 기본·장단점|Surgery basics, pros & cons|手术基础与利弊|手術基礎與利弊|手術の基本と長所・短所|Cơ bản & ưu nhược điểm|พื้นฐานและข้อดีข้อเสีย|Dasar & untung-rugi operasi|Básicos, pros y contras|Үндэс, давуу ба сул тал|أساسيات الجراحة وإيجابياتها وسلبياتها", None)
# 웩슬러
subj("wres", "결과 보기·활용|Reading & using results|结果解读与运用|結果解讀與運用|結果の見方と活用|Đọc & dùng kết quả|การอ่านและใช้ผลตรวจ|Membaca & memakai hasil|Interpretar y usar resultados|Дүнг унших ба ашиглах|قراءة النتائج واستخدامها", r"결과|IQ|점수|약한 영역|강한데|부족|경계선|학습 계획|높은 아이|언어이해|약이")
subj("wwhen", "검사가 필요한 때|When to test|何时需要检查|何時需要檢查|検査が必要なとき|Khi nào cần kiểm tra|เมื่อไรควรตรวจ|Kapan perlu tes|Cuándo hacer la prueba|Хэзээ шинжлүүлэх|متى يلزم الاختبار", r"왜 받|받아야|언제|이르지|도움이 되나요|어떤 검사를 받|개월인데")
subj("wproc", "검사 내용·과정|What the test involves|检查内容与过程|檢查內容與過程|検査の内容と流れ|Nội dung & quy trình|เนื้อหาและขั้นตอนการตรวจ|Isi & proses tes|Contenido y proceso|Шинжилгээний агуулга ба явц|محتوى الاختبار وخطواته", r"얼마나 걸|준비|비용|거부|달래|과제|영역들|연령별|특징이 있나요|다른가요|다른 심리검사|지문검사")
subj("wbasic", "웩슬러 검사란|About the test|关于韦氏测验|關於魏氏測驗|ウェクスラー検査とは|Về bài kiểm tra|เกี่ยวกับแบบทดสอบ|Tentang tes ini|Sobre la prueba|Шинжилгээний тухай|عن الاختبار", None)
# 성장 교정
subj("gafter", "교정 후·협력|After treatment & teamwork|矫正后与配合|矯正後與配合|矯正後と協力|Sau điều trị & phối hợp|หลังการรักษาและความร่วมมือ|Setelah perawatan & kerja sama|Después y colaboración|Эмчилгээний дараа ба хамтын ажиллагаа|بعد العلاج والتعاون", r"끝난|끝나|관리|틀어|협력|설득|잃어버|비용|아파")
subj("gdev", "장치·치료 과정|Appliances & process|矫治器与疗程|矯正器與療程|装置と治療の流れ|Khí cụ & quy trình|อุปกรณ์และขั้นตอน|Alat & proses|Aparatos y proceso|Хэрэгсэл ба явц|الأجهزة وخطوات العلاج", r"장치|순서|얼마나 걸|투명|인비절라인|수술|방법")
subj("gtime", "시작 시기|When to start|开始时机|開始時機|始める時期|Khi nào bắt đầu|เริ่มเมื่อไร|Kapan mulai|Cuándo empezar|Хэзээ эхлэх|متى نبدأ", r"일찍|필요|언제|미뤄|조기|늦은|만 8세")
subj("gbasic", "성장 교정이란|About growth orthodontics|关于成长期矫正|關於成長期矯正|成長期矯正とは|Về chỉnh nha tăng trưởng|เกี่ยวกับการจัดฟันช่วงเติบโต|Tentang ortodonti tumbuh kembang|Sobre la ortodoncia de crecimiento|Өсөлтийн гажиг заслын тухай|عن تقويم النمو", None)
# 아토피 약물치료
subj("asys", "먹는 약·주사·광선|Oral meds, injections & light|口服药、注射与光疗|口服藥、注射與光療|飲み薬・注射・光線|Thuốc uống, tiêm & ánh sáng|ยากิน ยาฉีด และแสงบำบัด|Obat minum, suntik & sinar|Orales, inyecciones y luz|Уух эм, тариа ба гэрэл|الأدوية الفموية والحقن والضوء", r"먹는|주사|광선|항히스타민|면역억제|생물학적|JAK")
subj("ainf", "감염·병원 갈 신호|Infection & when to see a doctor|感染与就医信号|感染與就醫訊號|感染と受診の目安|Nhiễm trùng & khi đi khám|การติดเชื้อและเมื่อควรพบแพทย์|Infeksi & kapan ke dokter|Infección y cuándo consultar|Халдвар ба эмчид үзүүлэх үе|العدوى ومتى تراجع الطبيب", r"이차감염|물집|항생제|병원에 바로|다른 병")
subj("aother", "다른 바르는 치료|Other skin treatments|其他外用治疗|其他外用治療|ほかの塗り薬|Thuốc bôi khác|การรักษาแบบทาอื่น ๆ|Obat oles lain|Otros tratamientos tópicos|Бусад түрхлэг эмчилгээ|علاجات موضعية أخرى", r"칼시뉴린|프로액티브|웻드레싱|스테로이드도|얼굴, 눈")
subj("aster", "스테로이드 연고|Steroid creams|激素药膏|類固醇藥膏|ステロイド外用薬|Kem steroid|ครีมสเตียรอยด์|Krim steroid|Cremas de corticoide|Стероид тос|كريمات الستيرويد", r"스테로이드|연고를|연고는")
subj("acare", "목욕·보습·생활|Bathing, moisturizing & daily life|洗澡、保湿与生活|洗澡、保濕與生活|入浴・保湿・生活|Tắm, dưỡng ẩm & sinh hoạt|การอาบน้ำ ให้ความชุ่มชื้น และชีวิตประจำวัน|Mandi, pelembap & keseharian|Baño, hidratación y vida diaria|Усанд орох, чийгшүүлэх ба өдөр тутам|الاستحمام والترطيب والحياة اليومية", r"목욕|보습|표백제|옷|세제|기저귀|환경|땀|음식|수면|실수|순서")
subj("abasic", "아토피 기본|Eczema basics|特应性皮炎基础|異位性皮膚炎基礎|アトピーの基本|Cơ bản về chàm|พื้นฐานผื่นภูมิแพ้|Dasar eksim|Dermatitis atópica: básicos|Атопийн үндэс|أساسيات الإكزيما", None)

TOPIC_CFG = {   # 주제 제목(ko) → (방식, 대상 순서)
 "경련과 뇌전증": ("both", ["febsz", "epi", "sz"]),
 "어지럼증": ("both", ["anemia", "hypo", "dehyd", "vaso", "ortho", "migr", "bppv", "dizzy"]),
 "이물질 사고": ("both", ["airway", "noseear", "swal", "fb"]),
 "독감과 호흡기 질환": ("both", ["covid", "rsv", "flu", "resp"]),
 "비염과 축농증": ("both", ["sinus", "rhin", "rs"]),
 "열 동반 발진 구분": ("both", ["vari", "meas", "scar", "rub", "hhv", "rash"]),
 "감염성 피부질환": ("both", ["imp", "mc", "wart", "tinea", "tv", "scab", "skin"]),
 "사시": ("both", ["eso", "exo", "amb", "strab"]),
 "원시·굴절 이상과 약시": ("both", ["amb", "hyper", "refr"]),
 "서혜부탈장과 음낭수종": ("both", ["hern", "hydro", "hh"]),
 "발달 체크리스트 0~12개월": ("subj", ["gross", "fine", "lang", "social", "devb"]),
 "발달 체크리스트 18~71개월": ("subj", ["gross", "fine", "lang", "social", "devb"]),
 # 원래 책의 소제목이 그대로 좋은 가지인 주제
 "신생아 수유": ("sec", None), "아기 변 색깔": ("sec", None), "수면 교육": ("sec", None),
 "배변훈련": ("sec", None), "모기기피제": ("sec", None), "구강 관리": ("sec", None),
 "집에 꼭 있어야 할 상비약": ("sec", None), "장중첩증": ("sec", None), "과잉치": ("sec", None),
 "포경수술": ("subj", ["cafter", "cphim", "ctime", "cbasic"]),
 "웩슬러 지능검사": ("subj", ["wres", "wwhen", "wproc", "wbasic"]),
 "성장 교정": ("subj", ["gafter", "gdev", "gtime", "gbasic"]),
 "아토피 피부염 약물치료": ("subj", ["asys", "ainf", "aother", "aster", "acare", "abasic"]),
}
SPLIT_MIN = 7   # 이보다 적은 묶음은 측면으로 더 나누지 않는다

SEC_NUM = re.compile(r"^\s*((\d+|[일이삼사오육칠팔구십]+|첫\s*번째|두\s*번째|세\s*번째|네\s*번째|다섯\s*번째|여섯\s*번째|일곱\s*번째|여덟\s*번째|첫번째|두번째|세번째)\s*(일)?\s*[.、,)]|장\.)\s*")
def clean_sec(s):
    return SEC_NUM.sub("", s or "").strip()

def plan_topic(t_ko):
    """ko 주제 하나의 가지 계획: nodes=[(kind,key,parent)], leaf=[node index per item]"""
    title = t_ko["title"]; items = t_ko["items"]
    mode, subs = TOPIC_CFG.get(title, ("aspect", None))
    nodes = []; leaf = [-1] * len(items)
    def node(kind, key, parent):
        for i, n in enumerate(nodes):
            if n == (kind, key, parent):
                return i
        nodes.append((kind, key, parent)); return len(nodes) - 1
    def by_aspect(idxs, parent):
        groups = {}
        for i in idxs:
            groups.setdefault(aspect_of(items[i]["q"]), []).append(i)
        order = [k for k, _ in ASPECTS]
        for k in order:
            if k not in groups: continue
            if len(groups[k]) == 1 and len(groups) >= 3:
                leaf[groups[k][0]] = parent      # 하나뿐인 가지는 만들지 않고 위 가지에 바로
                continue
            n = node("a", k, parent)
            for i in groups[k]: leaf[i] = n
    if mode == "sec":
        for i, it in enumerate(items):
            key = clean_sec(it.get("sec")) or "__more"
            leaf[i] = node("c", key, -1)
        return nodes, leaf
    if mode == "aspect":
        if len(items) >= SPLIT_MIN:
            by_aspect(range(len(items)), -1)
        return nodes, leaf
    # 대상(subject)부터
    groups = {}
    for i, it in enumerate(items):
        k = None
        for text in (it["q"], it.get("sec") or ""):
            for key in subs[:-1]:
                if S[key][1].search(text):
                    k = key; break
            if k: break
        groups.setdefault(k or subs[-1], []).append(i)
    for key in subs:
        if key not in groups: continue
        sn = node("s", key, -1)
        idxs = groups[key]
        if mode == "both" and len(idxs) >= SPLIT_MIN:
            by_aspect(idxs, sn)
        else:
            for i in idxs: leaf[i] = sn
    return nodes, leaf

def label(kind, key, lang, items_l, items_ko):
    if kind == "a":
        return dict(ASPECTS)[key][lang]
    if kind == "s":
        return S[key][0][lang]
    if key == "__more":
        return MORE[lang]
    for il, ik in zip(items_l, items_ko):   # 그 언어의 소제목을 그대로
        if clean_sec(ik.get("sec")) == key:
            return clean_sec(il.get("sec")) or MORE[lang]
    return key

def main():
    ko = json.load(open(os.path.join(KM, "ko.json")))
    plans = [[plan_topic(t) for t in c["topics"]] for c in ko["chapters"]]
    for lang in LANGS:
        p = os.path.join(KM, lang + ".json")
        d = json.load(open(p))
        for ci, c in enumerate(d["chapters"]):
            for ti, t in enumerate(c["topics"]):
                nodes, leaf = plans[ci][ti]
                tk = ko["chapters"][ci]["topics"][ti]
                assert len(t["items"]) == len(tk["items"])
                t["br"] = [{"t": label(k, key, lang, t["items"], tk["items"]), "p": par, "k": k}
                           for (k, key, par) in nodes]
                for it, b in zip(t["items"], leaf):
                    it["b"] = b
        with open(p, "w") as f:
            json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    if "-v" in sys.argv:
        for ci, c in enumerate(ko["chapters"]):
            for ti, t in enumerate(c["topics"]):
                nodes, leaf = plans[ci][ti]
                print("==", t["title"], len(t["items"]))
                for ni, (k, key, par) in enumerate(nodes):
                    ind = "    " if par >= 0 else "  "
                    qs = [t["items"][i]["q"][:44] for i, b in enumerate(leaf) if b == ni]
                    print(ind + "[%s] %s (%d)" % (k, label(k, key, "ko", t["items"], t["items"]), len(qs)), " / ".join(qs[:3]) if "-vv" in sys.argv else "")

if __name__ == "__main__":
    main()
