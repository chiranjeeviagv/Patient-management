import json
import os
import sqlite3
import urllib.error
import urllib.request
import pandas as pd
import streamlit as st


class HospitalCareAIAgent:
    """
    AI Care & Supply-Chain Assistant for Govardhan Multispecialty Hospital.
    Supports Gemini API (when GEMINI_API_KEY is configured) with multi-lingual output
    and falls back cleanly to deterministic clinical + supply-chain reasoning when offline.
    """

    EMERGENCY_KEYWORDS = (
        "chest pain", "heart attack", "stroke", "unconscious", "fainting",
        "severe bleeding", "bleeding", "can't breathe", "cannot breathe",
        "shortness of breath", "seizure", "fits", "choking", "severe trauma",
        "suicidal", "poisoning"
    )

    def __init__(self, db_path: str = "hospital_v2.db", doctors_df: pd.DataFrame | None = None, rules_df: pd.DataFrame | None = None):
        self.db_path = db_path
        self.doctors_df = doctors_df if doctors_df is not None else pd.DataFrame()
        self.rules_df = rules_df if rules_df is not None else pd.DataFrame()

    @staticmethod
    def _get_gemini_api_key() -> str:
        try:
            if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"]:
                return str(st.secrets["GEMINI_API_KEY"]).strip()
        except Exception:
            pass
        return os.environ.get("GEMINI_API_KEY", "").strip()

    def detect_emergency(self, text: str) -> bool:
        low = (text or "").lower()
        return any(kw in low for kw in self.EMERGENCY_KEYWORDS)

    def get_live_db_context(self) -> dict:
        context = {
            "total_appointments": 0,
            "active_appointments": 0,
            "completed_appointments": 0,
            "low_stock_medicines": [],
            "total_inventory_items": 0,
        }
        try:
            with sqlite3.connect(self.db_path) as conn:
                appts = pd.read_sql_query("SELECT status, doctor, appt_date, appt_time FROM appointments", conn)
                inv = pd.read_sql_query("SELECT medicine_name, category, stock_qty, min_required, unit_price FROM inventory", conn)
            if not appts.empty:
                context["total_appointments"] = int(len(appts))
                context["active_appointments"] = int(len(appts[appts["status"] != "Completed"]))
                context["completed_appointments"] = int(len(appts[appts["status"] == "Completed"]))
            if not inv.empty:
                context["total_inventory_items"] = int(len(inv))
                low = inv[inv["stock_qty"] <= inv["min_required"]]
                context["low_stock_medicines"] = [
                    f"{r['medicine_name']} ({r['category']}: {int(r['stock_qty'])}/{int(r['min_required'])})"
                    for _, r in low.iterrows()
                ]
        except Exception:
            pass
        return context

    def _rule_based_triage(self, query: str, age: int = 25, care_goal: str = "OPD Consultation") -> dict:
        q_low = (query or "").lower()
        emergency = self.detect_emergency(q_low)

        matched_doctor = None
        matched_dept = None
        matched_disease = None
        matched_rx = None
        matched_med = None

        if not self.rules_df.empty:
            best_score = 0
            for _, row in self.rules_df.iterrows():
                sym = str(row.get("symptom", "")).lower()
                dis = str(row.get("disease", "")).lower()
                tokens = [t for t in q_low.replace(",", " ").split() if len(t) > 3]
                score = sum(1 for t in tokens if t in sym or t in dis)
                if score > best_score:
                    best_score = score
                    matched_doctor = str(row.get("doctor", "")).strip()
                    matched_disease = str(row.get("disease", "")).strip()
                    matched_rx = str(row.get("prescription", "")).strip()
                    matched_med = str(row.get("medicine", "")).strip()

        if age < 16 and not self.doctors_df.empty:
            ped_rows = self.doctors_df[self.doctors_df["dept"].str.contains("Pediatrics", case=False, na=False)]
            if not ped_rows.empty:
                matched_doctor = str(ped_rows.iloc[0]["doctor"]).strip()
                matched_dept = str(ped_rows.iloc[0]["dept"]).strip()

        if emergency and not self.doctors_df.empty:
            em_rows = self.doctors_df[self.doctors_df["dept"].str.contains("Emergency", case=False, na=False)]
            if not em_rows.empty:
                matched_doctor = str(em_rows.iloc[0]["doctor"]).strip()
                matched_dept = str(em_rows.iloc[0]["dept"]).strip()

        if not matched_dept and matched_doctor and not self.doctors_df.empty:
            doc_rows = self.doctors_df[self.doctors_df["doctor"].str.strip() == matched_doctor]
            if not doc_rows.empty:
                matched_dept = str(doc_rows.iloc[0]["dept"]).strip()

        if not matched_doctor and not self.doctors_df.empty:
            matched_doctor = str(self.doctors_df.iloc[0]["doctor"]).strip()
            matched_dept = str(self.doctors_df.iloc[0]["dept"]).strip()

        fee = 500.0
        if matched_doctor and not self.doctors_df.empty:
            doc_rows = self.doctors_df[self.doctors_df["doctor"].str.strip() == matched_doctor]
            if not doc_rows.empty and "fee" in doc_rows.columns:
                try:
                    fee = float(doc_rows.iloc[0]["fee"])
                except Exception:
                    fee = 500.0

        urgency = "CRITICAL / EMERGENCY" if emergency else ("HIGH" if any(w in q_low for w in ("severe", "high fever", "acute", "pain")) else "ROUTINE / OPD")

        return {
            "emergency": emergency,
            "urgency": urgency,
            "recommended_dept": matched_dept or "General Medicine",
            "recommended_doctor": matched_doctor or "Dr. Sharma (General Medicine)",
            "fee": fee,
            "possible_condition": matched_disease or "Requires Clinical Evaluation",
            "care_pathway": care_goal,
            "suggested_med": matched_med or "None",
            "guidance_note": matched_rx or "Please consult the recommended specialist for physical examination and diagnostic workup.",
        }

    def _call_gemini(self, prompt: str) -> str | None:
        api_key = self._get_gemini_api_key()
        if not api_key:
            return None
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 600},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                texts = [p.get("text", "") for p in parts if p.get("text")]
                if texts:
                    return "\n".join(texts).strip()
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, Exception):
            return None
        return None

    def advise_patient_pathway(self, symptoms_text: str, age: int, care_goal: str, language: str = "English") -> dict:
        base = self._rule_based_triage(symptoms_text, age=age, care_goal=care_goal)
        live_ctx = self.get_live_db_context()
        prompt = (
            "You are a structured clinical navigation & care-pathway assistant for Govardhan Multispecialty Hospital "
            "(30 specialties, Visakhapatnam). Provide concise, non-diagnostic care-pathway guidance and next-step questions. "
            "Never claim to diagnose or replace a licensed physician. If emergency symptoms exist, urge immediate emergency care.\n"
            f"Respond in {language}.\n"
            f"Patient Age: {age} | Goal: {care_goal} | Symptoms/Query: {symptoms_text}\n"
            f"Rule-Engine Match: Dept={base['recommended_dept']}, Specialist={base['recommended_doctor']}, Urgency={base['urgency']}\n"
            f"Live Clinic Context: Active bookings={live_ctx['active_appointments']}, Low-stock alerts={len(live_ctx['low_stock_medicines'])}\n"
            "Respond in 3 short bullet points: 1) Recommended Care Pathway & Specialist, 2) Key Clarification Questions Before Booking, "
            "3) Preparation / Safety Note."
        )
        ai_text = self._call_gemini(prompt)
        base["ai_narrative"] = ai_text
        base["powered_by"] = f"Gemini 2.5 Flash ({language})" if ai_text else "Clinical Rule & Triage Engine (Offline/Fallback Mode)"
        return base

    def chat_assistant(self, user_message: str, mode: str = "Patient Care & Triage Counselor", language: str = "English") -> str:
        triage = self._rule_based_triage(user_message)
        live_ctx = self.get_live_db_context()
        low_list = ", ".join(live_ctx["low_stock_medicines"][:8]) if live_ctx["low_stock_medicines"] else "None"

        prompt = (
            f"You are the {mode} for Govardhan Multispecialty Hospital (30 clinical specialties). "
            "Be clear, structured, practical, and concise. Do not give definitive medical diagnoses; "
            "always advise physician evaluation and highlight emergency care when red flags appear.\n"
            f"Respond clearly in {language}.\n"
            f"Hospital Live Telemetry: Total Bookings={live_ctx['total_appointments']}, Active={live_ctx['active_appointments']}, "
            f"Completed={live_ctx['completed_appointments']}, Low-Stock Medicines=[{low_list}].\n"
            f"Matched Specialty Hint: {triage['recommended_dept']} ({triage['recommended_doctor']}, Fee ₹{triage['fee']:.0f}, Urgency={triage['urgency']}).\n"
            f"User Message: {user_message}"
        )
        ai_text = self._call_gemini(prompt)
        if ai_text:
            return ai_text

        if triage["emergency"]:
            return (
                "🚨 **Emergency Triage Alert:** Symptoms like chest pain, breathing difficulty, stroke signs, or severe bleeding "
                "require immediate in-person emergency/trauma care rather than waiting for a routine slot.\n"
                f"- **Recommended Department:** {triage['recommended_dept']} ({triage['recommended_doctor']})\n"
                "- **Next Step:** Proceed to Emergency & Trauma Care immediately or call emergency services."
            )

        if "supply" in mode.lower() or "stock" in user_message.lower() or "pharmacy" in user_message.lower():
            return (
                "📦 **Pharmacy & Supply-Chain Copilot Summary:**\n"
                f"- **Tracked Inventory Formulas:** {live_ctx['total_inventory_items']}\n"
                f"- **Items at/below Minimum Threshold:** {len(live_ctx['low_stock_medicines'])} ({low_list})\n"
                "- **Recommended Action:** Review the *Predictive Demand & Auto-Reorder PO* tab in **Pharmacy Inventory** to generate a 14-day buffer CSV for items below safety stock."
            )

        return (
            f"🩺 **AI Care & Triage Guidance ({triage['urgency']}):**\n"
            f"- **Suggested Specialist & Department:** {triage['recommended_doctor']} — **{triage['recommended_dept']}** (Base OPD Fee: ₹{triage['fee']:,.0f})\n"
            f"- **Clinical Protocol Reference:** {triage['guidance_note']}\n"
            "- **Clarifying Check:** How many days have symptoms persisted, and are there any allergies, fever, or current medications to note in Step 1?"
        )
