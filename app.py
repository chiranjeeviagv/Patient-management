import io
import json
import re
from datetime import datetime
import streamlit as st

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

LANGUAGES = {
    "English": "en",
    "हिंदी (Hindi)": "hi",
    "తెలుగు (Telugu)": "te",
    "मराठी (Marathi)": "mr",
    "ਪੰਜਾਬੀ (Punjabi)": "pa",
    "اردو (Urdu)": "ur",
}

AGE_GROUPS = [
    "Pediatric (<18 yrs)",
    "18 – 30 yrs",
    "31 – 45 yrs",
    "46 – 60 yrs",
    "60+ (Senior / Geriatric)",
]

CARE_CONTEXTS = [
    "Standard OPD",
    "Senior / Assisted Care",
    "Aarogyasri / Govt Scheme",
    "Corporate / Insurance",
    "Accessibility (Large Text / Audio)",
]

QUICK_TRIAGE_CARDS = [
    {
        "title": "❤️ Cardiology & Chest Care",
        "subtitle": "ECG • Echo • Hypertension • Palpitations",
        "prompt": "I want to consult a Cardiologist for blood pressure and chest discomfort. Which doctors and tests are available?",
    },
    {
        "title": "🦴 Orthopedics & Joint Pain",
        "subtitle": "Fractures • Spine • Arthritis • Physiotherapy",
        "prompt": "I need an Orthopedic specialist for knee/back pain. What OPD slots and diagnostic scans do you offer?",
    },
    {
        "title": "👶 Pediatrics & Child Health",
        "subtitle": "Vaccinations • Fever • Growth Checkup",
        "prompt": "I am booking a Pediatric consultation for a child. What care packages and specialists are available?",
    },
    {
        "title": "🏥 Surgical IPD & OT Packages",
        "subtitle": "Day-Care Surgery • Pre-Op Evaluation • Insurance",
        "prompt": "Explain your Surgical IPD & OT care process, pre-op tests, and insurance/scheme support.",
    },
]


def init_companion_state():
    defaults = {
        "ui_lang": "English",
        "age_group": "31 – 45 yrs",
        "care_context": "Standard OPD",
        "voice_enabled": True,
        "companion_prompt": "",
        "uploaded_report_text": "",
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


def _clean_for_speech(text: str) -> str:
    """Removes Markdown formatting and emojis so gTTS reads cleanly."""
    clean = re.sub(r"[*_#`>|•]", " ", text)
    clean = re.sub(r"[^\w\s.,?!:;()\-/]", "", clean)
    return " ".join(clean.split())


def text_to_speech_bytes(text: str, lang_label: str) -> bytes | None:
    if gTTS is None or not text.strip():
        return None
    spoken_text = _clean_for_speech(text)[:600]
    if not spoken_text:
        return None
    lang_code = LANGUAGES.get(lang_label, "en")
    try:
        buf = io.BytesIO()
        tts = gTTS(text=spoken_text, lang=lang_code)
        tts.write_to_fp(buf)
        buf.seek(0)
        return buf.read()
    except Exception:
        return None


def _render_selector(label: str, options: list[str], current_value: str) -> str:
    """Uses st.pills if available (Streamlit >= 1.40), otherwise falls back to horizontal st.radio."""
    idx = options.index(current_value) if current_value in options else 0
    if hasattr(st, "pills"):
        selected = st.pills(label, options, default=options[idx])
        return selected if selected else options[idx]
    return st.radio(label, options, index=idx, horizontal=True)


def render_companion_workspace(ai_engine):
    init_companion_state()

    # Top Status + Language + Voice Controls
    c1, c2, c3, c4 = st.columns([2.2, 1.5, 1.5, 1.8])
    with c1:
        lang_keys = list(LANGUAGES.keys())
        current_lang = st.session_state["ui_lang"]
        lang_idx = lang_keys.index(current_lang) if current_lang in lang_keys else 0
        st.session_state["ui_lang"] = st.selectbox("🌐 Language", lang_keys, index=lang_idx)
    with c2:
        st.session_state["voice_enabled"] = st.toggle(
            "🔊 Voice Assist", value=st.session_state["voice_enabled"]
        )
    with c3:
        st.caption("🟢 Portal Status")
        st.markdown("**Online • 24/7 Triage**")
    with c4:
        st.caption("🕒 Local Hospital Time")
        st.markdown(f"**{datetime.now().strftime('%d %b %Y, %I:%M %p')}**")

    # Age-Adaptive & Care Context Pills
    st.session_state["age_group"] = _render_selector(
        "Patient Age Group",
        AGE_GROUPS,
        st.session_state["age_group"],
    )

    with st.expander("⚙️ Personalization, Report Upload & Save/Retrieve Vault", expanded=False):
        p_col1, p_col2 = st.columns([1.4, 1])
        with p_col1:
            st.session_state["care_context"] = _render_selector(
                "Care & Accessibility Context",
                CARE_CONTEXTS,
                st.session_state["care_context"],
            )

            uploaded_doc = st.file_uploader(
                "📄 Upload Lab Report / Previous Prescription (.pdf / .docx / .txt)",
                type=["pdf", "docx", "txt"],
                key="patient_doc_upload",
            )
            if uploaded_doc is not None:
                if hasattr(ai_engine, "extract_document_text"):
                    extracted = ai_engine.extract_document_text(uploaded_doc)
                    st.session_state["uploaded_report_text"] = extracted
                else:
                    st.session_state["uploaded_report_text"] = f"[Attached file: {uploaded_doc.name}]"
                st.success(f"Attached `{uploaded_doc.name}` for AI Triage context.")
            else:
                st.session_state["uploaded_report_text"] = ""

        with p_col2:
            st.markdown("**🗄️ Save / Retrieve Care Preferences**")
            vault_payload = json.dumps(
                {
                    "ui_lang": st.session_state["ui_lang"],
                    "age_group": st.session_state["age_group"],
                    "care_context": st.session_state["care_context"],
                },
                indent=2,
            )
            st.download_button(
                "⬇️ Save Preferences Vault (.json)",
                data=vault_payload,
                file_name="gmh_care_preferences.json",
                mime="application/json",
                use_container_width=True,
            )
            vault_file = st.file_uploader(
                "⬆️ Restore Vault (.json)", type=["json"], key="vault_restore"
            )
            if vault_file is not None:
                try:
                    restored = json.loads(vault_file.read().decode("utf-8"))
                    for key in ("ui_lang", "age_group", "care_context"):
                        if key in restored:
                            st.session_state[key] = restored[key]
                    st.toast("Preferences restored from vault!")
                except (json.JSONDecodeError, UnicodeDecodeError):
                    st.error("Invalid vault JSON file. Please upload a valid preferences file.")

    # Interactive Topic Explorer ("Tap to ask")
    st.markdown("#### 🩺 Interactive Care Explorer *(Tap to ask AI Triage)*")
    card_cols = st.columns(len(QUICK_TRIAGE_CARDS))
    for idx, card in enumerate(QUICK_TRIAGE_CARDS):
        with card_cols[idx]:
            if st.button(
                f"{card['title']}\n\n{card['subtitle']}",
                key=f"triage_card_{idx}",
                use_container_width=True,
            ):
                st.session_state["companion_prompt"] = card["prompt"]
                st.rerun()

    # AI Companion Prompt + Audio Readout
    user_q = st.text_input(
        "Ask Govardhan Clinical Companion (symptoms, department, pre-op prep, or uploaded report):",
        key="companion_prompt",
        placeholder="Describe symptoms or ask which specialist to book...",
    )
    if user_q and user_q.strip():
        if hasattr(ai_engine, "triage"):
            response_text = ai_engine.triage(
                symptom_text=user_q,
                age_group=st.session_state["age_group"],
                care_context=st.session_state["care_context"],
                language=st.session_state["ui_lang"],
                report_excerpt=st.session_state["uploaded_report_text"],
            )
        else:
            response_text = (
                f"Recommended Care Path ({st.session_state['age_group']} • {st.session_state['care_context']}): "
                f"Please proceed to the booking form below to select your specialist."
            )

        st.info(response_text)
        if st.session_state["voice_enabled"]:
            audio_data = text_to_speech_bytes(response_text, st.session_state["ui_lang"])
            if audio_data:
                st.audio(audio_data, format="audio/mp3")
