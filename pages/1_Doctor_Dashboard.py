import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
from utils import load_clinical_data, apply_custom_ui, render_hero, require_login

st.set_page_config(page_title="Doctor Dashboard", page_icon="🩺", layout="wide")
apply_custom_ui()

if require_login("Doctor Dashboard", "doctor123"):
    render_hero("🩺 Medical Practitioner Workspace", "Manage daily patient schedules, review E-health logs, and issue digital prescriptions across 30 specialties.")
    doctors_df, rules_df = load_clinical_data()
    specialty_doctors = doctors_df["doctor"].tolist()
    symptom_variants = rules_df["symptom"].unique().tolist()

    selected_dept = st.selectbox("Filter Schedule by Specialist:", ["All Departments"] + specialty_doctors)
    with sqlite3.connect("hospital_v2.db") as conn:
        df = pd.read_sql_query(
            "SELECT id AS ID, patient_name AS [Patient Name], patient_age AS [Age], doctor AS Doctor, "
            "patient_problem AS [Triage Report], appt_date AS [Date], appt_time AS [Slot], status AS Status "
            "FROM appointments ORDER BY id DESC",
            conn
        )

    if selected_dept != "All Departments":
        df = df[df["Doctor"] == selected_dept]

    if not df.empty:
        tab1, tab2 = st.tabs(["📅 Operational Schedule", "🩺 Patient Diagnostics & Rx"])
        with tab1:
            edited_df = st.data_editor(
                df,
                column_config={
                    "Status": st.column_config.SelectboxColumn(
                        "Status",
                        options=["Pending", "Awaiting Payment", "Confirmed (Paid)", "Tele-Consult Confirmed", "Completed", "Cancelled"],
                        required=True
                    )
                },
                disabled=["ID", "Patient Name", "Age", "Doctor", "Triage Report", "Date", "Slot"],
                use_container_width=True,
                hide_index=True
            )
            if st.button("💾 Save Status Updates", type="primary"):
                with sqlite3.connect("hospital_v2.db") as conn:
                    for _, row in edited_df.iterrows():
                        conn.execute("UPDATE appointments SET status = ? WHERE id = ?", (row["Status"], int(row["ID"])))
                    conn.commit()
                st.success("Schedules updated!")
                st.rerun()

        with tab2:
            selected_patient = st.selectbox("Select Patient:", df["Patient Name"].unique().tolist())
            with sqlite3.connect("hospital_v2.db") as conn:
                p_info = conn.execute(
                    "SELECT patient_age, doctor, patient_problem FROM appointments WHERE patient_name = ? ORDER BY id DESC LIMIT 1",
                    (selected_patient,)
                ).fetchone()
                p_age_val, assigned_doc, triage_note = p_info if p_info else (25, selected_dept, "None")
                history_df = pd.read_sql_query(
                    "SELECT id AS ID, consultation_date AS [Date], doctor AS [Doctor], symptoms AS [Symptoms], "
                    "diagnosed_disease AS [Diagnosis], prescription AS [Rx], notes AS [Notes] "
                    "FROM consultations WHERE patient_name = ? ORDER BY id DESC",
                    conn,
                    params=(selected_patient,)
                )

            st.info(f"📋 **Triage Report (Age {p_age_val}):** {triage_note}")
            if not history_df.empty:
                st.dataframe(history_df.drop(columns=["ID"]), use_container_width=True, hide_index=True)

            col_d, col_p = st.columns(2)
            with col_d:
                dept_syms = rules_df[rules_df["doctor"] == assigned_doc]["symptom"].unique().tolist()
                ordered_syms = dept_syms + [s for s in symptom_variants if s not in dept_syms]
                chosen_symptom = st.selectbox("Presenting Symptom:", ordered_syms)
                matched_rules = rules_df[rules_df["symptom"] == chosen_symptom]
                chosen_disease = st.selectbox("Diagnosed Condition:", matched_rules["disease"].tolist())
            with col_p:
                rule_records = matched_rules[matched_rules["disease"] == chosen_disease].to_dict("records")
                rule_row = rule_records[0] if rule_records else {"prescription": "", "medicine": "None"}
                suggested_rx = rule_row["prescription"]
                target_med = rule_row["medicine"]
                st.info(suggested_rx)
                final_rx = st.text_area("Finalized Prescription:", value=suggested_rx, height=70)
                notes = st.text_input("Clinical Notes:")

            if st.button("🚀 Log & Finalize Case", type="primary"):
                with sqlite3.connect("hospital_v2.db") as conn:
                    cursor = conn.cursor()
                    med_price = 0.0
                    if target_med != "None":
                        price_row = cursor.execute("SELECT unit_price FROM inventory WHERE medicine_name = ?", (target_med,)).fetchone()
                        if price_row:
                            med_price = float(price_row[0])
                        cursor.execute("UPDATE inventory SET stock_qty = MAX(0, stock_qty - 1) WHERE medicine_name = ?", (target_med,))
                    cursor.execute(
                        "INSERT INTO consultations (patient_name, patient_age, doctor, symptoms, diagnosed_disease, prescription, medicine_dispensed, medicine_cost, notes, consultation_date) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (selected_patient, p_age_val, assigned_doc, chosen_symptom, chosen_disease, final_rx, target_med, med_price, notes, datetime.now().strftime("%Y-%m-%d %H:%M"))
                    )
                    cursor.execute("UPDATE appointments SET status = 'Completed' WHERE patient_name = ?", (selected_patient,))
                    conn.commit()
                st.success("✅ Case finalized and pharmacy inventory updated!")
                st.rerun()
    else:
        st.info("No patient bookings found for the selected filter.")
