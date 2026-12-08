import json
import os
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime
import streamlit as st

HOSPITAL_NAME = "Govardhan Multispecialty Hospital"
HOSPITAL_ADDRESS = "Simhachalam Hills, Simhachalam North, Visakhapatnam, Andhra Pradesh 530029"
HOSPITAL_LAT = 17.7668
HOSPITAL_LON = 83.2498


class FacialSymptomObservationAgent:
    """
    Observes facial expression, eye/eyelid strain, brow tension, and apparent fatigue/pallor
    via browser camera landmarks (MediaPipe FaceLandmarker) to draft candidate visual/affective
    observations for a patient's record. Non-diagnostic assistive observation only; requires
    clinician confirmation.
    """

    def __init__(self, rules_df=None):
        self.rules_df = rules_df

    def build_observation_summary(
        self,
        patient_name: str,
        observed_cues: list[str],
        brow_tension_pct: int = 0,
        eye_fatigue_pct: int = 0,
        notes: str = "",
        language: str = "English",
    ) -> dict:
        cues = [c.strip() for c in (observed_cues or []) if c and c.strip()]
        suggested_symptoms = []
        recommended_dept = "General Medicine"

        cue_text = " ".join(cues).lower()
        if any(k in cue_text for k in ("eye", "redness", "strain", "ocular", "watering", "eyelid")):
            suggested_symptoms.append("Eye Irritation & Blurred Vision")
            recommended_dept = "Ophthalmology"
        if any(k in cue_text for k in ("brow", "frown", "headache", "migraine", "pain")):
            suggested_symptoms.append("Severe Headache & Migraine")
            recommended_dept = "Neurology"
        if any(k in cue_text for k in ("stress", "anxious", "sad", "distress", "fatigue", "exhaustion")):
            suggested_symptoms.append("Persistent Anxiety & Low Mood")
            recommended_dept = "Psychology"

        if not suggested_symptoms and cues:
            suggested_symptoms.append("High Fever & Chills")

        record_text = (
            f"[Facial Observation Agent | {language}] Cues: {', '.join(cues) if cues else 'General visual check'}; "
            f"Brow Tension: {brow_tension_pct}%; Eye Fatigue: {eye_fatigue_pct}%; "
            f"Suggested Symptoms: {', '.join(suggested_symptoms) if suggested_symptoms else 'None'}; "
            f"Notes: {notes or 'Awaiting clinician review'}."
        )

        return {
            "patient_name": (patient_name or "").strip(),
            "cues": cues,
            "brow_tension_pct": int(brow_tension_pct),
            "eye_fatigue_pct": int(eye_fatigue_pct),
            "suggested_symptoms": suggested_symptoms,
            "recommended_dept": recommended_dept,
            "record_text": record_text,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }


class LiveLocationOPDNavigationAgent:
    """
    Collects patient live geolocation (via browser Geolocation API or manual city/area fallback)
    and generates step-by-step OPD arrival directions and Google Maps / OSRM links to
    Govardhan Multispecialty Hospital, Simhachalam Hills, Visakhapatnam.
    """

    def __init__(self, dest_lat: float = HOSPITAL_LAT, dest_lon: float = HOSPITAL_LON, dest_address: str = HOSPITAL_ADDRESS):
        self.dest_lat = dest_lat
        self.dest_lon = dest_lon
        self.dest_address = dest_address

    def build_opd_directions(
        self,
        origin_lat: float | None = None,
        origin_lon: float | None = None,
        origin_label: str = "",
        transport_mode: str = "Car / Cab",
        language: str = "English",
    ) -> dict:
        has_coords = origin_lat is not None and origin_lon is not None
        if has_coords:
            maps_url = (
                f"https://www.google.com/maps/dir/?api=1"
                f"&origin={origin_lat:.6f},{origin_lon:.6f}"
                f"&destination={self.dest_lat:.6f},{self.dest_lon:.6f}"
                f"&travelmode=driving"
            )
            loc_desc = origin_label.strip() or f"GPS ({origin_lat:.4f}, {origin_lon:.4f})"
        else:
            q_origin = origin_label.strip() or "Visakhapatnam"
            maps_url = (
                f"https://www.google.com/maps/dir/?api=1"
                f"&origin={urllib.parse.quote(q_origin)}"
                f"&destination={urllib.parse.quote(self.dest_address)}"
                f"&travelmode=driving"
            )
            loc_desc = q_origin

        steps = [
            f"1. Depart from **{loc_desc}** ({transport_mode}) heading toward **Simhachalam / NH-16 corridor** in Visakhapatnam.",
            "2. Follow signage toward **Simhachalam Hills / Simhachalam North** and take the hospital approach road.",
            "3. Enter **Gate 1 (OPD & Emergency Drop-Off)** on the **Ground Floor**—wheelchair ramps and valet assistance are available at the entrance.",
            "4. Proceed to the **OPD Registration & Triage Desk** (Ground Floor) or **Block A** for NABL Lab, Imaging, and 24×7 Pharmacy.",
        ]

        spoken_summary = (
            f"OPD directions from {loc_desc} to {HOSPITAL_NAME} at {self.dest_address}. "
            "Head toward Simhachalam Hills in Visakhapatnam, enter through Ground Floor OPD and Emergency drop-off where wheelchair assistance is available, "
            "and check in at the Ground Floor OPD registration desk."
        )

        return {
            "origin_label": loc_desc,
            "has_coords": has_coords,
            "lat": origin_lat,
            "lon": origin_lon,
            "transport_mode": transport_mode,
            "destination": self.dest_address,
            "maps_url": maps_url,
            "steps": steps,
            "spoken_summary": spoken_summary,
            "language": language,
        }


class RegionalEmergencyServicesAgent:
    """
    Provides localized emergency contacts (Fire, Police, Ambulance, Medical Helpline,
    Women/Child/Disaster helplines) tailored to the patient's sensed or selected location.
    """

    def get_emergency_contacts(self, location_text: str = "", lat: float | None = None, lon: float | None = None) -> dict:
        loc_display = (location_text or "").strip()
        if not loc_display and lat is not None and lon is not None:
            loc_display = f"Sensed GPS ({lat:.4f}, {lon:.4f})"
        if not loc_display:
            loc_display = "Visakhapatnam, Andhra Pradesh"

        is_ap_or_vizag = any(
            k in loc_display.lower()
            for k in ("visakhapatnam", "vizag", "maharanipeta", "simhachalam", "andhra", "ap", "gps")
        )

        contacts = [
            {"service": "🚑 National Ambulance & Medical Emergency", "number": "108", "coverage": f"24×7 Emergency Dispatch ({loc_display})"},
            {"service": "🏥 Govardhan Hospital 24×7 Trauma & Ambulance", "number": "+91 891-255-8888", "coverage": "Simhachalam Hills, Visakhapatnam"},
            {"service": "🚒 Fire & Rescue Services", "number": "101", "coverage": f"24×7 Fire Control ({loc_display})"},
            {"service": "🚓 Police Emergency & PCR", "number": "112 / 100", "coverage": f"Immediate Police Response ({loc_display})"},
            {"service": "👩 Women Helpline", "number": "181 / 1091", "coverage": "24×7 Support & Safety"},
            {"service": "🧒 Child Helpline", "number": "1098", "coverage": "24×7 Child Protection & Care"},
            {"service": "🌪️ Disaster Management Control Room", "number": "1077", "coverage": "State / District Emergency Operations" if is_ap_or_vizag else "Regional Emergency Control"},
        ]

        spoken_emergency = (
            f"Emergency services for {loc_display}: Call 108 for ambulance, "
            f"101 for fire brigade, 112 or 100 for police, or call Govardhan Hospital 24 hour trauma desk at 891-255-8888."
        )

        return {
            "location": loc_display,
            "contacts": contacts,
            "spoken_emergency": spoken_emergency,
        }


class HospitalMultiAgentOrchestrator:
    """
    Coordinates specialized hospital agents and persists facial observation notes or
    location/triage updates into SQLite (hospital_v2.db) safely.
    """

    def __init__(self, db_path: str = "hospital_v2.db", doctors_df=None, rules_df=None):
        self.db_path = db_path
        self.facial_agent = FacialSymptomObservationAgent(rules_df=rules_df)
        self.nav_agent = LiveLocationOPDNavigationAgent()
        self.emergency_agent = RegionalEmergencyServicesAgent()

    def ensure_patient_observation_columns(self):
        with sqlite3.connect(self.db_path) as conn:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(appointments)").fetchall()}
            if "facial_observations" not in cols:
                conn.execute("ALTER TABLE appointments ADD COLUMN facial_observations TEXT DEFAULT ''")
            if "patient_location" not in cols:
                conn.execute("ALTER TABLE appointments ADD COLUMN patient_location TEXT DEFAULT ''")
            conn.commit()

    def attach_facial_observation_to_patient(self, patient_name: str, obs_summary: str, suggested_symptoms: list[str] | None = None) -> tuple[bool, str]:
        clean_name = (patient_name or "").strip()
        if not clean_name:
            return False, "Please enter a patient name to attach facial observation notes."
        self.ensure_patient_observation_columns()
        sym_suffix = f" [Facial Cues: {', '.join(suggested_symptoms)}]" if suggested_symptoms else ""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT id, patient_problem, facial_observations FROM appointments "
                "WHERE LOWER(TRIM(patient_name)) = LOWER(TRIM(?)) ORDER BY id DESC LIMIT 1",
                (clean_name,),
            ).fetchone()
            if not row:
                return False, f"No appointment record found for '{clean_name}'. Book an appointment first or match the exact patient name."
            appt_id, cur_prob, cur_face = row
            new_face = f"{cur_face}\n{obs_summary}".strip() if cur_face else obs_summary
            new_prob = f"{cur_prob or ''}{sym_suffix}".strip()
            conn.execute(
                "UPDATE appointments SET facial_observations = ?, patient_problem = ? WHERE id = ?",
                (new_face, new_prob, appt_id),
            )
            conn.commit()
        return True, f"Attached facial observation to **{clean_name}** (Appointment #{appt_id})."

    def save_live_location_to_patient(self, patient_name: str, location_label: str) -> tuple[bool, str]:
        clean_name = (patient_name or "").strip()
        if not clean_name or not (location_label or "").strip():
            return False, "Provide both patient name and location to save to patient record."
        self.ensure_patient_observation_columns()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT id FROM appointments WHERE LOWER(TRIM(patient_name)) = LOWER(TRIM(?)) ORDER BY id DESC LIMIT 1",
                (clean_name,),
            ).fetchone()
            if not row:
                return False, f"No appointment record found for '{clean_name}'."
            conn.execute(
                "UPDATE appointments SET patient_location = ? WHERE id = ?",
                (location_label.strip(), row[0]),
            )
            conn.commit()
        return True, f"Saved live location (**{location_label.strip()}**) to **{clean_name}** (Appointment #{row[0]})."
