import streamlit as st
from i18n_audio import get_lang_ui, render_audio_player


def render(language: str = "English"):
    ui = get_lang_ui(language)
    st.subheader("🏨 Hospital Amenities, Patient Facilities & Visitor Guide")
    st.caption(
        "Designed for seamless patient comfort, accessibility, critical care readiness, and family convenience at "
        "Govardhan Multispecialty Hospital (Simhachalam Hills, Visakhapatnam)."
    )

    render_audio_player(ui["directions_text"], lang_key=language, key_suffix="amenities_dir", height=96)

    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Emergency & Trauma", "24 × 7", "Dedicated Resuscitation Bay")
    h2.metric("Diagnostics & Pharmacy", "24 × 7", "NABL Lab • MRI/CT • Dispensary")
    h3.metric("Inpatient Suites", "120 Beds", "ICU • NICU • Deluxe Suites")
    h4.metric("Digital & Accessibility", "100% Enabled", "Tele-Health • Wheelchair • Wi-Fi")

    st.markdown("---")

    amenities_catalog = [
        {
            "category": "🚑 Emergency, Critical Care & Surgical Infrastructure",
            "items": [
                ("24×7 Emergency & Trauma Bay", "Rapid triage resuscitation bay, ACLS/BLS cardiac ambulances, and on-call trauma surgeons."),
                ("4 Modular Laminar-Flow OTs", "HEPA-filtered operation theatres equipped for Laparoscopic, Cardiac, Neuro, Orthopedic, and ENT procedures."),
                ("Specialized Intensive Care Units", "Dedicated Medical ICU (MICU), Surgical ICU (SICU), Cardiac Care Unit (CCU), and Neonatal ICU (NICU)."),
                ("24×7 Blood Bank & Transfusion", "Component separation unit with round-the-clock cross-matching and emergency blood availability."),
            ],
        },
        {
            "category": "🔬 Diagnostics, Imaging & Pharmacy Services",
            "items": [
                ("Advanced Radiology & Imaging", "1.5T MRI, 128-Slice CT Scan, Digital X-Ray, 4D Ultrasound, Doppler, and 2D Echocardiography."),
                ("NABL-Accredited Pathology Lab", "Automated biochemistry, hematology, microbiology, histopathology, and home sample collection."),
                ("24×7 In-House Dispensary", "Automated inventory-tracked pharmacy stocked across all 30 clinical specialties with generic & branded options."),
                ("Preventive Health Checkup Lounge", "Executive cardiac, diabetic, oncology, and senior wellness screening packages with same-day digital reports."),
            ],
        },
        {
            "category": "🛏️ Inpatient Rooms & Attendant Comfort",
            "items": [
                ("Flexible Accommodation Tiers", "General Wards, Semi-Private Twin Sharing, Private AC Rooms, and Executive Deluxe Suites with attendant sofa-beds."),
                ("Therapeutic Dietary Kitchen", "Customized clinical nutrition (Renal, Diabetic, Post-Op Soft, Pediatric) supervised by hospital dietitians."),
                ("Attendant Waiting & Prayer Lounges", "Air-conditioned family waiting lounges, purified RO drinking water stations, and multi-faith meditation/prayer room."),
                ("Hygienic Cafeteria & 24×7 Pantry", "Nutritious vegetarian & continental meals, fresh juices, and round-the-clock beverage service for visitors."),
            ],
        },
        {
            "category": "♿ Accessibility, Concierge & Digital Amenities",
            "items": [
                ("Barrier-Free Accessibility", "Wheelchair-accessible ramps, wide bed-elevators, tactile signage, and complimentary valet/porter assistance at entry."),
                ("Cashless Insurance & TPA Helpdesk", "Dedicated desk supporting major health insurers, corporate TPAs, and government health schemes."),
                ("Digital Tele-Health & AI Kiosks", "Online video consultations, QR-verified e-prescriptions, AI symptom triage, and AI camera posture assessment."),
                ("Ample Parking & EV Charging", "Multi-level covered visitor parking, dedicated ambulance bay, and complimentary high-speed patient Wi-Fi."),
            ],
        },
    ]

    for row_start in range(0, len(amenities_catalog), 2):
        cols = st.columns(2, gap="large")
        for idx, block in enumerate(amenities_catalog[row_start:row_start + 2]):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"#### {block['category']}")
                    for title, desc in block["items"]:
                        st.markdown(f"- **{title}:** {desc}")

    st.markdown("---")
    with st.container(border=True):
        st.markdown("#### 📞 Quick Concierge & Facility Assistance")
        c1, c2, c3 = st.columns(3)
        c1.info("🚑 **24×7 Ambulance & Trauma:**\n\n`+91 891-255-8888`")
        c2.info("🧪 **Home Lab & Pharmacy Delivery:**\n\n`+91 99999 88888`")
        c3.info("🛡️ **Insurance / TPA Desk:**\n\nGround Floor, Block A (08:00 AM – 08:00 PM)")
