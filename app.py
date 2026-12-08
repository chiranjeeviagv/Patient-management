import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
from utils import (
    ALL_TIME_SLOTS, load_clinical_data, apply_custom_ui,
    render_hero, init_db, build_prescription_pdf
)
from ai_care_agent import HospitalCareAIAgent
from tabs import amenities_facilities, posture_ai_coach

HOSPITAL_TITLE = "Govardhan Multispecialty Hospital & E-Health Portal"
HOSPITAL_SUBTITLE = "30 Clinical Specialties • Hospital Amenities • AI Care Counselor • Live Camera Posture Assessment"
DB_PATH = "hospital_v2.db"

st.set_page_config(page_title=HOSPITAL_TITLE, page_icon="🏥", layout="wide")
apply_custom_ui()
init_db(DB_PATH)


@st.cache_data(ttl=3600)
def get_cached_clinical_data():
    d_df, r_df = load_clinical_data()
    d_df["doctor"] = d_df["doctor"].str.strip()
    d_df["dept"] = d_df["dept"].str.strip()
    r_df["doctor"] = r_df["doctor"].str.strip()
    return d_df, r_df


doctors_df, rules_df = get_cached_clinical_data()
specialty_cards = doctors_df.to_dict("records")
specialty_doctors = doctors_df["doctor"].tolist()
fee_map = dict(zip(doctors_df["doctor"], doctors_df["fee"]))
symptom_variants = rules_df["symptom"].unique().tolist()
symptom_to_doc = dict(zip(rules_df["symptom"], rules_df["doctor"]))

render_hero(f"🏥 {HOSPITAL_TITLE}", HOSPITAL_SUBTITLE)

if "selected_specialty_doc" not in st.session_state:
    st.session_state["selected_specialty_doc"] = None

tab_booking, tab_amenities, tab_posture = st.tabs([
    "🩺 Book Care & 30 Clinical Specialties",
    "🏨 Hospital Amenities & Patient Facilities",
    "🎥 AI Camera Posture Recognition & Guidance",
])

with tab_amenities:
    amenities_facilities.render()

with tab_posture:
    posture_ai_coach.render(doctors_df)

with tab_booking:
    st.subheader(f"🏥 Available Clinical Specialties ({len(specialty_cards)} Departments)")
    for row_start in range(0, len(specialty_cards), 4):
        cols = st.columns(4, gap="medium")
        for col_idx, spec in enumerate(specialty_cards[row_start:row_start + 4]):
            global_idx = row_start + col_idx
            with cols[col_idx]:
                with st.container(border=True):
                    st.markdown(f"#### {spec['icon']} {spec['dept']}")
                    st.caption(f"**{spec['doctor']}** • OPD: ₹{spec.get('fee', 500)}")
                    st.write(f"<small>{spec['desc']}</small>", unsafe_allow_html=True)
                    if st.button(f"Select {spec['dept']}", key=f"btn_spec_{global_idx}", use_container_width=True):
                        st.session_state["selected_specialty_doc"] = spec["doctor"]

    st.markdown("---")
    st.subheader("🤖 AI Care & Specialty Counselor")
    with st.container(border=True):
        st.caption(
            "Interactive care-pathway guidance across all 30 specialties with emergency red-flag checks and live clinic/pharmacy context. "
            "Add `GEMINI_API_KEY` in Streamlit Secrets for LLM responses, or use built-in clinical triage fallback anytime."
        )
        ai_agent = HospitalCareAIAgent(db_path=DB_PATH, doctors_df=doctors_df, rules_df=rules_df)

        if "ai_counselor_history" not in st.session_state:
            st.session_state["ai_counselor_history"] = [
                {
                    "role": "assistant",
                    "content": (
                        "Hello! I can help you identify the right clinical department among our **30 specialties**, "
                        "explore **hospital amenities**, or check **current clinic bookings and pharmacy stock alerts**."
                    ),
                }
            ]

        ai_col1, ai_col2, ai_col3 = st.columns([1.4, 1, 1])
        counselor_mode = ai_col1.selectbox(
            "Assistant Mode:",
            ["Patient Care & Triage Counselor", "Surgical & OPD Pathway Advisor", "Pharmacy & Ops Copilot"],
            key="ai_counselor_mode",
        )
        counselor_age = ai_col2.number_input("Patient Age (for guidance):", min_value=0, max_value=120, value=25, key="ai_counselor_age")
        counselor_goal = ai_col3.selectbox(
            "Care Goal:",
            ["OPD Consultation", "Second Opinion / Diagnostics", "Surgical / IPD Evaluation"],
            key="ai_counselor_goal",
        )

        q_c1, q_c2, q_c3 = st.columns(3)
        quick_prompt = None
        if q_c1.button("🩺 Match Specialty for Symptoms", use_container_width=True, key="btn_ai_match"):
            quick_prompt = "Help me choose the right specialty and doctor for persistent fever, cough, or joint/stomach discomfort."
        if q_c2.button("📋 Check Active Clinic Status", use_container_width=True, key="btn_ai_ops"):
            quick_prompt = "Summarize current active appointments and any low-stock pharmacy alerts."
        if q_c3.button("🧭 Apply Suggested Specialist", use_container_width=True, key="btn_ai_apply"):
            last_user = next((m["content"] for m in reversed(st.session_state["ai_counselor_history"]) if m["role"] == "user"), "")
            adv = ai_agent.advise_patient_pathway(last_user or "general consultation", age=int(counselor_age), care_goal=counselor_goal)
            st.session_state["selected_specialty_doc"] = adv["recommended_doctor"]
            st.success(f"Applied **{adv['recommended_doctor']}** ({adv['recommended_dept']}) to your booking selection below.")

        for msg in st.session_state["ai_counselor_history"][-6:]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_ai_input = st.chat_input("Ask the AI Care Counselor about symptoms, specialties, or clinic status...", key="ai_chat_input")
        prompt_to_run = user_ai_input or quick_prompt
        if prompt_to_run:
            st.session_state["ai_counselor_history"].append({"role": "user", "content": prompt_to_run})
            with st.chat_message("user"):
                st.markdown(prompt_to_run)
            reply = ai_agent.chat_assistant(prompt_to_run, mode=counselor_mode)
            st.session_state["ai_counselor_history"].append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.markdown(reply)

    st.markdown("---")
    col_left, col_right = st.columns((1.15, 1), gap="large")

    with col_left:
        st.subheader("🩺 Step 1: Pre-Appointment Symptom Enquiry")
        with st.container(border=True):
            col_age, col_sym = st.columns((1, 2))
            with col_age:
                p_age = st.number_input("Patient Age", min_value=0, max_value=120, value=25)
            with col_sym:
                if st.session_state["selected_specialty_doc"]:
                    dept_syms = rules_df[rules_df["doctor"] == st.session_state["selected_specialty_doc"]]["symptom"].unique().tolist()
                    sym_options = dept_syms + [s for s in symptom_variants if s not in dept_syms]
                else:
                    sym_options = symptom_variants
                selected_symptoms = st.multiselect("Current Symptoms", options=sym_options, placeholder="Select symptoms...")

            col_s1, col_s2 = st.columns(2)
            with col_s1:
                duration = st.selectbox("Symptom Duration", ["Less than 24 hours", "1 - 3 days", "4 - 7 days", "More than a week"])
            with col_s2:
                severity = st.select_slider("Pain / Discomfort Severity", options=["Mild", "Moderate", "Severe"])

            additional_details = st.text_input("Additional Notes or Allergies (Optional)", placeholder="e.g., Allergic to penicillin...")

            default_doc = next(iter(specialty_doctors))
            if p_age < 16:
                recommended_doc = "Dr. Pradip (Pediatrics)"
                st.info(f"🧸 **Pediatric Routing:** Patients under 16 are automatically routed to **{recommended_doc}**.")
            elif st.session_state["selected_specialty_doc"]:
                recommended_doc = st.session_state["selected_specialty_doc"]
                r1, r2 = st.columns([3, 1])
                r1.success(f"✅ **Selected Department:** You chose **{recommended_doc}**.")
                if r2.button("Reset", use_container_width=True):
                    st.session_state["selected_specialty_doc"] = None
                    st.rerun()
            elif selected_symptoms:
                recommended_doc = symptom_to_doc.get(next(iter(selected_symptoms)), default_doc)
                st.info(f"💡 **Recommended Specialist:** Based on your symptoms, we suggest **{recommended_doc}**.")
            else:
                recommended_doc = default_doc

        st.markdown("---")
        st.subheader("🗓️ Step 2: Confirm Appointment Details")
        default_idx = specialty_doctors.index(recommended_doc) if recommended_doc in specialty_doctors else 0
        doctor_choice = st.selectbox("Assigned Department Specialist", specialty_doctors, index=default_idx)
        st.caption(f"💳 **Standard Consultation Fee:** ₹{float(fee_map.get(doctor_choice, 500.0)):,.2f}")

        col_date, col_time = st.columns(2)
        with col_date:
            appointment_date = st.date_input("Select Appointment Date", min_value=datetime.today().date())

        with sqlite3.connect(DB_PATH) as conn:
            booked_df = pd.read_sql_query(
                "SELECT appt_time FROM appointments WHERE doctor = ? AND appt_date = ? AND status != 'Cancelled'",
                conn, params=(doctor_choice, str(appointment_date))
            )
        available_slots = [s for s in ALL_TIME_SLOTS if s not in set(booked_df["appt_time"].tolist())]

        with col_time:
            appointment_time = st.selectbox("Available Time Slot", available_slots) if available_slots else None
            if not available_slots:
                st.warning("No slots left on this date.")

        with st.form("appointment_form", clear_on_submit=True):
            col_n1, col_n2 = st.columns(2)
            with col_n1:
                patient_name = st.text_input("Full Patient Name", placeholder="e.g. Rahul Sharma")
            with col_n2:
                p_gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            p_contact = st.text_input("Registered Contact Number", placeholder="e.g. 9876543210")

            if st.form_submit_button("Confirm Appointment Slot", type="primary"):
                if not patient_name.strip() or not p_contact.strip():
                    st.error("Please enter both patient name and contact number.")
                elif not selected_symptoms:
                    st.warning("Please select at least one symptom in Step 1.")
                elif not appointment_time:
                    st.error("Please pick a date with open time slots.")
                else:
                    triage = f"[Severity: {severity} | Duration: {duration} | Age: {p_age}] Symptoms: {', '.join(selected_symptoms)}. Notes: {additional_details or 'None'}"
                    with sqlite3.connect(DB_PATH) as conn:
                        conn.execute(
                            "INSERT INTO appointments (patient_name, patient_age, patient_gender, patient_contact, patient_problem, doctor, appt_date, appt_time, status) "
                            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (patient_name.strip(), p_age, p_gender, p_contact.strip(), triage, doctor_choice, str(appointment_date), appointment_time, "Pending")
                        )
                        conn.commit()
                    st.session_state["selected_specialty_doc"] = None
                    st.success(f"🎉 Appointment booked with **{doctor_choice}** on {appointment_date} at {appointment_time}!")
                    st.rerun()

    with col_right:
        tab_req, tab_rx = st.tabs(["📋 Active Requests", "📄 Download Prescriptions & Notes"])
        with tab_req:
            with sqlite3.connect(DB_PATH) as conn:
                df = pd.read_sql_query(
                    "SELECT id AS ID, patient_name AS [Patient Name], doctor AS Doctor, appt_date AS [Date], appt_time AS [Slot], status AS Status "
                    "FROM appointments ORDER BY id DESC",
                    conn
                )
            st.dataframe(df, use_container_width=True, hide_index=True)

        with tab_rx:
            st.caption("Enter your full name and registered phone number to download your prescription PDF.")
            v_name = st.text_input("Patient Full Name:", key="v_name")
            v_phone = st.text_input("Registered Contact Number:", key="v_phone")
            if v_name.strip() and v_phone.strip():
                with sqlite3.connect(DB_PATH) as conn:
                    appt_check = pd.read_sql_query(
                        "SELECT patient_contact FROM appointments WHERE LOWER(TRIM(patient_name)) = LOWER(TRIM(?))",
                        conn, params=(v_name,)
                    )
                    digits_in = "".join(c for c in v_phone if c.isdigit())
                    digits_db = {"".join(c for c in str(x) if c.isdigit()) for x in appt_check["patient_contact"].dropna()}
                    if (digits_in in digits_db and digits_in != "") or (not appt_check.empty and digits_db == {""} and v_phone.strip() == "0000"):
                        rx_df = pd.read_sql_query(
                            "SELECT * FROM consultations WHERE LOWER(TRIM(patient_name)) = LOWER(TRIM(?)) ORDER BY id DESC",
                            conn, params=(v_name,)
                        )
                        if rx_df.empty:
                            st.info("No finalized prescriptions found for this patient yet.")
                        for rec in rx_df.to_dict("records"):
                            with st.container(border=True):
                                st.markdown(f"**Date:** {rec['consultation_date']} | **Doctor:** {rec['doctor']}")
                                st.markdown(f"**Diagnosis:** {rec['diagnosed_disease']}")
                                st.info(f"💊 **Rx:** {rec['prescription']}")
                                st.caption(f"📝 **Notes:** {rec['notes'] or 'None'}")
                                pdf_bytes = build_prescription_pdf(
                                    rec["patient_name"], rec["doctor"], rec["diagnosed_disease"],
                                    rec["symptoms"], rec["prescription"], rec["notes"]
                                )
                                st.download_button("📥 Download PDF", data=pdf_bytes, file_name=f"Rx_{rec['id']}.pdf", mime="application/pdf", key=f"dl_{rec['id']}")
                    else:
                        st.error("❌ Verification failed. Check your name and phone number.")
