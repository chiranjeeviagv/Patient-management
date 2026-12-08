import streamlit as st
import streamlit.components.v1 as components

SUPPORTED_LANGUAGES = {
    "English": {"code": "en", "bcp47": "en-IN", "native": "English"},
    "Hindi (हिन्दी)": {"code": "hi", "bcp47": "hi-IN", "native": "हिन्दी"},
    "Punjabi (ਪੰਜਾਬੀ)": {"code": "pa", "bcp47": "pa-IN", "native": "ਪੰਜਾਬੀ"},
    "Marathi (मराठी)": {"code": "mr", "bcp47": "mr-IN", "native": "मराठी"},
    "Urdu (اردو)": {"code": "ur", "bcp47": "ur-PK", "native": "اردو"},
    "Telugu (తెలుగు)": {"code": "te", "bcp47": "te-IN", "native": "తెలుగు"},
    "Tamil (தமிழ்)": {"code": "ta", "bcp47": "ta-IN", "native": "தமிழ்"},
}

UI_STRINGS = {
    "English": {
        "title": "Govardhan Multispecialty Hospital & E-Health Portal (v7)",
        "subtitle": "30 Clinical Specialties • 7 Languages + Audio • Facial Symptom Agent • Live OPD Directions & Emergency Tab",
        "lang_label": "🌐 Visitor Language (7 Languages)",
        "tab_booking": "🩺 Book Care & 30 Clinical Specialties",
        "tab_amenities": "🏨 Hospital Amenities & Patient Facilities",
        "tab_posture": "🎥 AI Camera Posture Recognition & Guidance",
        "tab_face_loc": "🧠 Facial Symptom & OPD Directions Agent",
        "specialties_hdr": "Available Clinical Specialties",
        "ai_hdr": "🤖 AI Care & Specialty Counselor",
        "step1_hdr": "🩺 Step 1: Pre-Appointment Symptom Enquiry",
        "step2_hdr": "🗓️ Step 2: Confirm Appointment Details",
        "active_req_tab": "📋 Active Requests",
        "rx_tab": "📄 Download Prescriptions & Notes",
        "audio_btn": "🔊 Play Directions Audio",
        "stop_audio_btn": "🔇 Stop Audio",
        "directions_title": "🧭 Visitor Directions & Audio Guidance (Simhachalam Hills, Visakhapatnam)",
        "directions_text": (
            "Welcome to Govardhan Multispecialty Hospital at Simhachalam Hills, Visakhapatnam. "
            "Main OPD and Emergency Trauma bays are on the Ground Floor with wheelchair ramps and valet assistance. "
            "NABL Pathology Lab, Radiology imaging, and the 24 by 7 Pharmacy are located in Block A."
        ),
    },
    "Hindi (हिन्दी)": {
        "title": "गोवर्धन मल्टीस्पेशलिटी हॉस्पिटल एवं ई-हेल्थ पोर्टल",
        "subtitle": "30 क्लिनिकल विभाग • 7 भाषाएं + ऑडियो • फेशियल लक्षण एजेंट • लाइव ओपीडी दिशा-निर्देश",
        "lang_label": "🌐 भाषा चुनें (7 भाषाएं)",
        "tab_booking": "🩺 अपॉइंटमेंट और 30 विभाग",
        "tab_amenities": "🏨 अस्पताल सुविधाएं एवं सेवाएं",
        "tab_posture": "🎥 एआई कैमरा पोश्चर जांच और मार्गदर्शन",
        "tab_face_loc": "🧠 फेशियल लक्षण एवं ओपीडी दिशा एजेंट",
        "specialties_hdr": "उपलब्ध क्लिनिकल विभाग",
        "ai_hdr": "🤖 एआई केयर एवं स्पेशलिटी काउंसलर",
        "step1_hdr": "🩺 चरण 1: लक्षण जांच विवरण",
        "step2_hdr": "🗓️ चरण 2: अपॉइंटमेंट विवरण की पुष्टि करें",
        "active_req_tab": "📋 सक्रिय अनुरोध",
        "rx_tab": "📄 प्रिस्क्रिप्शन और नोट्स डाउनलोड करें",
        "audio_btn": "🔊 दिशा-निर्देश ऑडियो चलाएं",
        "stop_audio_btn": "🔇 ऑडियो रोकें",
        "directions_title": "🧭 आगंतुक दिशा-निर्देश एवं ऑडियो मार्गदर्शन (सिंहाचलम हिल्स, विशाखापत्तनम)",
        "directions_text": (
            "सिंहाचलम हिल्स, विशाखापत्तनम स्थित गोवर्धन मल्टीस्पेशलिटी हॉस्पिटल में आपका स्वागत है। "
            "मुख्य ओपीडी और 24 घंटे आपातकालीन ट्रॉमा विभाग ग्राउंड फ्लोर पर हैं। "
            "लैब, इमेजिंग और 24 घंटे फार्मेसी ब्लॉक ए में स्थित हैं।"
        ),
    },
    "Punjabi (ਪੰਜਾਬੀ)": {
        "title": "ਗੋਵਰਧਨ ਮਲਟੀਸਪੈਸ਼ਲਿਟੀ ਹਸਪਤਾਲ ਅਤੇ ਈ-ਹੈਲਥ ਪੋਰਟਲ",
        "subtitle": "30 ਕਲੀਨਿਕਲ ਵਿਭਾਗ • 7 ਭਾਸ਼ਾਵਾਂ + ਆਡੀਓ • ਫੇਸ਼ੀਅਲ ਲੱਛਣ ਏਜੰਟ • ਲਾਈਵ ਓਪੀਡੀ ਦਿਸ਼ਾਵਾਂ",
        "lang_label": "🌐 ਭਾਸ਼ਾ ਚੁਣੋ (7 ਭਾਸ਼ਾਵਾਂ)",
        "tab_booking": "🩺 ਅਪੌਇੰਟਮੈਂਟ ਅਤੇ 30 ਵਿਭਾਗ",
        "tab_amenities": "🏨 ਹਸਪਤਾਲ ਸਹੂਲਤਾਂ ਅਤੇ ਸੇਵਾਵਾਂ",
        "tab_posture": "🎥 ਏਆਈ ਕੈਮਰਾ ਪੋਸਚਰ ਜਾਂਚ ਅਤੇ ਮਾਰਗਦਰਸ਼ਨ",
        "tab_face_loc": "🧠 ਫੇਸ਼ੀਅਲ ਲੱਛਣ ਅਤੇ ਓਪੀਡੀ ਦਿਸ਼ਾ ਏਜੰਟ",
        "specialties_hdr": "ਉਪਲਬਧ ਕਲੀਨਿਕਲ ਵਿਭਾਗ",
        "ai_hdr": "🤖 ਏਆਈ ਕੇਅਰ ਅਤੇ ਸਪੈਸ਼ਲਿਟੀ ਕਾਊਂਸਲਰ",
        "step1_hdr": "🩺 ਪੜਾਅ 1: ਲੱਛਣਾਂ ਦੀ ਮੁੱਢਲੀ ਜਾਂਚ",
        "step2_hdr": "🗓️ ਪੜਾਅ 2: ਅਪੌਇੰਟਮੈਂਟ ਦੇ ਵੇਰਵੇ ਪੱਕੇ ਕਰੋ",
        "active_req_tab": "📋 ਸਰਗਰਮ ਬੇਨਤੀਆਂ",
        "rx_tab": "📄 ਨੁਸਖ਼ੇ ਅਤੇ ਨੋਟਸ ਡਾਊਨਲੋਡ ਕਰੋ",
        "audio_btn": "🔊 ਦਿਸ਼ਾ-ਨਿਰਦੇਸ਼ ਆਡੀਓ ਚਲਾਓ",
        "stop_audio_btn": "🔇 ਆਡੀਓ ਰੋਕੋ",
        "directions_title": "🧭 ਦਰਸ਼ਕ ਦਿਸ਼ਾ-ਨਿਰਦੇਸ਼ ਅਤੇ ਆਡੀਓ ਮਾਰਗਦਰਸ਼ਨ (ਸਿੰਹਾਚਲਮ ਹਿਲਸ, ਵਿਸ਼ਾਖਾਪਟਨਮ)",
        "directions_text": (
            "ਸਿੰਹਾਚਲਮ ਹਿਲਸ, ਵਿਸ਼ਾਖਾਪਟਨਮ ਵਿਖੇ ਗੋਵਰਧਨ ਮਲਟੀਸਪੈਸ਼ਲਿਟੀ ਹਸਪਤਾਲ ਵਿੱਚ ਤੁਹਾਡਾ ਸੁਆਗਤ ਹੈ। "
            "ਮੁੱਖ ਓਪੀਡੀ ਅਤੇ 24 ਘੰਟੇ ਐਮਰਜੈਂਸੀ ਟਰੌਮਾ ਵਿਭਾਗ ਗਰਾਊਂਡ ਫਲੋਰ ਉੱਤੇ ਹਨ। "
            "ਲੈਬ, ਇਮੇਜਿੰਗ ਅਤੇ 24 ਘੰਟੇ ਫਾਰਮੇਸੀ ਬਲਾਕ ਏ ਵਿੱਚ ਹਨ।"
        ),
    },
    "Marathi (मराठी)": {
        "title": "गोवर्धन मल्टीस्पेशालिटी हॉस्पिटल आणि ई-हेल्थ पोर्टल",
        "subtitle": "30 क्लिनिकल विभाग • 7 भाषा + ऑडिओ • फेशियल लक्षणे एजंट • लाईव्ह ओपीडी दिशा",
        "lang_label": "🌐 भाषा निवडा (7 भाषा)",
        "tab_booking": "🩺 अपॉइंटमेंट आणि 30 विभाग",
        "tab_amenities": "🏨 रुग्णालय सुविधा आणि सेवा",
        "tab_posture": "🎥 एआय कॅमेरा पॉश्चर तपासणी आणि मार्गदर्शन",
        "tab_face_loc": "🧠 फेशियल लक्षणे आणि ओपीडी दिशा एजंट",
        "specialties_hdr": "उपलब्ध क्लिनिकल विभाग",
        "ai_hdr": "🤖 एआय केअर आणि स्पेशालिटी कौन्सिलर",
        "step1_hdr": "🩺 टप्पा 1: लक्षणांची प्राथमिक माहिती",
        "step2_hdr": "🗓️ टप्पा 2: अपॉइंटमेंट तपशील निश्चित करा",
        "active_req_tab": "📋 सक्रिय विनंत्या",
        "rx_tab": "📄 प्रिस्क्रिप्शन आणि नोट्स डाउनलोड करा",
        "audio_btn": "🔊 दिशा-निर्देश ऑडिओ चालवा",
        "stop_audio_btn": "🔇 ऑडिओ थांबवा",
        "directions_title": "🧭 अभ्यागत दिशा-निर्देश आणि ऑडिओ मार्गदर्शन (सिंहाचलम हिल्स, विशाखापट्टणम)",
        "directions_text": (
            "सिंहाचलम हिल्स, विशाखापट्टणम येथील गोवर्धन मल्टीस्पेशालिटी हॉस्पिटलमध्ये आपले स्वागत आहे. "
            "मुख्य ओपीडी आणि 24 तास आपत्कालीन ट्रॉमा विभाग तळमजल्यावर आहेत. "
            "लॅब, इमेजिंग आणि 24 तास फार्मसी ब्लॉक ए मध्ये आहेत."
        ),
    },
    "Urdu (اردو)": {
        "title": "گوردھن ملٹی اسپیشلٹی ہسپتال اور ای ہیلتھ پورٹل",
        "subtitle": "30 کلینیکل شعبہ جات • 7 زبانیں + آڈیو • فیشل علامات ایجنٹ • لائیو او پی ڈی ہدایات",
        "lang_label": "🌐 زبان منتخب کریں (7 زبانیں)",
        "tab_booking": "🩺 اپوائنٹمنٹ اور 30 شعبہ جات",
        "tab_amenities": "🏨 ہسپتال کی سہولیات",
        "tab_posture": "🎥 اے آئی کیمرہ پوسچر رہنمائی",
        "tab_face_loc": "🧠 فیشل علامات اور او پی ڈی ہدایات ایجنٹ",
        "specialties_hdr": "دستیاب کلینیکل شعبہ جات",
        "ai_hdr": "🤖 اے آئی کیئر اور اسپیشلٹی کونسلر",
        "step1_hdr": "🩺 مرحلہ 1: علامات کی ابتدائی جانچ",
        "step2_hdr": "🗓️ مرحلہ 2: اپوائنٹمنٹ کی تفصیلات کی تصدیق کریں",
        "active_req_tab": "📋 فعال درخواستیں",
        "rx_tab": "📄 نسخے اور نوٹس ڈاؤن لوڈ کریں",
        "audio_btn": "🔊 ہدایات آڈیو چلائیں",
        "stop_audio_btn": "🔇 آڈیو روکیں",
        "directions_title": "🧭 زائرین کی ہدایات اور آڈیو رہنمائی (سمہاچلم ہلز، وشاکھاپٹنم)",
        "directions_text": (
            "سمہاچلم ہلز، وشاکھاپٹنم میں گوردھن ملٹی اسپیشلٹی ہسپتال میں خوش آمدید۔ "
            "مرکزی او پی ڈی اور 24 گھنٹے ایمرجنسی ٹراما شعبہ گراؤنڈ فلور پر ہیں۔ "
            "لیب، امیجنگ اور 24 گھنٹے فارمیسی بلاک اے میں واقع ہیں۔"
        ),
    },
    "Telugu (తెలుగు)": {
        "title": "గోవర్ధన్ మల్టీస్పెషాలిటీ హాస్పిటల్ & ఈ-హెల్త్ పోర్టల్",
        "subtitle": "30 వైద్య విభాగాలు • 7 భాషలు + ఆడియో • ఫేషియల్ లక్షణాల ఏజెంట్ • లైవ్ ఓపీడీ దిశలు",
        "lang_label": "🌐 భాష ఎంచుకోండి (7 భాషలు)",
        "tab_booking": "🩺 అపాయింట్‌మెంట్ & 30 విభాగాలు",
        "tab_amenities": "🏨 ఆసుపత్రి సౌకర్యాలు & వసతులు",
        "tab_posture": "🎥 ఏఐ కెమెరా భంగిమ తనిఖీ & మార్గదర్శకం",
        "tab_face_loc": "🧠 ఫేషియల్ లక్షణాలు & ఓపీడీ దిశల ఏజెంట్",
        "specialties_hdr": "అందుబాటులో ఉన్న వైద్య విభాగాలు",
        "ai_hdr": "🤖 ఏఐ కేర్ & స్పెషాలిటీ కౌన్సెలర్",
        "step1_hdr": "🩺 దశ 1: లక్షణాల ప్రాథమిక వివరాలు",
        "step2_hdr": "🗓️ దశ 2: అపాయింట్‌మెంట్ సమయం నిర్ధారించండి",
        "active_req_tab": "📋 క్రియాశీల అభ్యర్థనలు",
        "rx_tab": "📄 ప్రిస్క్రిప్షన్లు & నోట్స్ డౌన్‌లోడ్",
        "audio_btn": "🔊 దిశల ఆడియో వినండి",
        "stop_audio_btn": "🔇 ఆడియో నిలిపివేయండి",
        "directions_title": "🧭 సందర్శకుల దిశలు & ఆడియో మార్గదర్శకం (సింహాచలం కొండలు, విశాఖపట్నం)",
        "directions_text": (
            "సింహాచలం కొండలు, విశాఖపట్నంలోని గోవర్ధన్ మల్టీస్పెషాలిటీ హాస్పిటల్‌కు స్వాగతం. "
            "మెయిన్ ఓపీడీ మరియు 24 గంటల ఎమర్జెన్సీ ట్రామా విభాగం గ్రౌండ్ ఫ్లోర్‌లో ఉన్నాయి. "
            "ల్యాబ్, రేడియాలజీ మరియు 24 గంటల ఫార్మసీ బ్లాక్ ఏ లో ఉన్నాయి."
        ),
    },
    "Tamil (தமிழ்)": {
        "title": "கோவர்தன் மல்டிஸ்பெஷாலிட்டி மருத்துவமனை & இ-ஹெல்த் போர்டல்",
        "subtitle": "30 மருத்துவப் பிரிவுகள் • 7 மொழிகள் + ஆடியோ • முக அறிகுறி முகவர் • ஓபிடி வழிகாட்டுதல்",
        "lang_label": "🌐 மொழியைத் தேர்ந்தெடுக்கவும் (7 மொழிகள்)",
        "tab_booking": "🩺 முன்பதிவு & 30 மருத்துவப் பிரிவுகள்",
        "tab_amenities": "🏨 மருத்துவமனை வசதிகள்",
        "tab_posture": "🎥 ஏஐ கேமரா தோரணை வழிகாட்டி",
        "tab_face_loc": "🧠 முக அறிகுறி & ஓபிடி வழிகாட்டி",
        "specialties_hdr": "கிடைக்கக்கூடிய மருத்துவப் பிரிவுகள்",
        "ai_hdr": "🤖 ஏஐ பராமரிப்பு & சிறப்பு ஆலோசகர்",
        "step1_hdr": "🩺 படி 1: அறிகுறி விசாரணை விவரங்கள்",
        "step2_hdr": "🗓️ படி 2: முன்பதிவு நேரத்தை உறுதிப்படுத்தவும்",
        "active_req_tab": "📋 செயலில் உள்ள கோரிக்கைகள்",
        "rx_tab": "📄 மருந்துச் சீட்டுகளைப் பதிவிறக்கவும்",
        "audio_btn": "🔊 வழிகாட்டுதல் ஆடியோவை இயக்கவும்",
        "stop_audio_btn": "🔇 ஆடியோவை நிறுத்து",
        "directions_title": "🧭 வருகையாளர் திசைகள் & ஆடியோ வழிகாட்டுதல் (சிம்மாசலம் மலை, விசாகப்பட்டினம்)",
        "directions_text": (
            "விசாகப்பட்டினம் சிம்மாசலம் மலையில் அமைந்துள்ள கோவர்தன் மல்டிஸ்பெஷாலிட்டி மருத்துவமனைக்கு உங்களை வரவேற்கிறோம். "
            "முதன்மை ஓபிடி மற்றும் 24 மணி நேர அவசர சிகிச்சை தரைத் தளத்தில் உள்ளன. "
            "பரிசோதனைக் கூடம், ஸ்கேன் மற்றும் 24 மணி நேர மருந்தகம் பிளாக் ஏ-வில் உள்ளன."
        ),
    },
}


def get_lang_ui(lang_key: str) -> dict:
    base = UI_STRINGS["English"]
    chosen = UI_STRINGS.get(lang_key, base)
    merged = dict(base)
    merged.update(chosen)
    return merged


def render_audio_player(spoken_text: str, lang_key: str = "English", key_suffix: str = "main", height: int = 92):
    meta = SUPPORTED_LANGUAGES.get(lang_key, SUPPORTED_LANGUAGES["English"])
    bcp47 = meta["bcp47"]
    is_rtl = meta["code"] == "ur"
    dir_attr = 'dir="rtl"' if is_rtl else 'dir="ltr"'
    ui = get_lang_ui(lang_key)
    safe_text = (spoken_text or "").replace("\\", " ").replace("\n", " ").replace('"', "&quot;").replace("'", "&#39;")

    html = f"""
    <div id="audioBox_{key_suffix}" {dir_attr} style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f0fdf4; border: 1px solid #86efac; border-radius: 10px; padding: 10px 14px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;">
        <div style="font-size: 13px; color: #14532d; font-weight: 600;">
            🎧 {ui["directions_title"]} <span style="font-weight: 400; color: #166534;">({bcp47})</span>
        </div>
        <div style="display: flex; gap: 8px; align-items: center;">
            <button id="playBtn_{key_suffix}" onclick="playAudio_{key_suffix}()" style="background: #15803d; color: #fff; border: none; padding: 7px 14px; border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 13px;">
                {ui["audio_btn"]}
            </button>
            <button id="stopBtn_{key_suffix}" onclick="stopAudio_{key_suffix}()" style="background: #475569; color: #fff; border: none; padding: 7px 12px; border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 13px;">
                {ui["stop_audio_btn"]}
            </button>
        </div>
        <div id="audioStatus_{key_suffix}" style="width: 100%; font-size: 12px; color: #166534;"></div>
    </div>

    <script>
        const rawEncoded_{key_suffix} = "{safe_text}";
        function decodeText_{key_suffix}() {{
            const txt = document.createElement("textarea");
            txt.innerHTML = rawEncoded_{key_suffix};
            return txt.value;
        }}

        window.playAudio_{key_suffix} = function() {{
            const statusEl = document.getElementById("audioStatus_{key_suffix}");
            if (!("speechSynthesis" in window)) {{
                statusEl.innerText = "Browser speech synthesis is not supported on this device.";
                return;
            }}
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance(decodeText_{key_suffix}());
            utter.lang = "{bcp47}";
            utter.rate = 0.96;
            const voices = window.speechSynthesis.getVoices();
            const matched = voices.find(v => v.lang && v.lang.toLowerCase().startsWith("{meta['code']}"))
                         || voices.find(v => v.lang && v.lang.toLowerCase().includes("in"));
            if (matched) {{
                utter.voice = matched;
            }}
            utter.onstart = () => {{ statusEl.innerText = "Playing audio directions ({bcp47})..."; }};
            utter.onend = () => {{ statusEl.innerText = "Audio playback completed."; }};
            utter.onerror = () => {{
                statusEl.innerText = "Audio note: If a {lang_key} TTS voice isn't installed on this OS, your device's default voice will be used.";
            }};
            window.speechSynthesis.speak(utter);
        }};

        window.stopAudio_{key_suffix} = function() {{
            if ("speechSynthesis" in window) {{
                window.speechSynthesis.cancel();
            }}
            document.getElementById("audioStatus_{key_suffix}").innerText = "Audio stopped.";
        }};
    </script>
    """
    components.html(html, height=height)
