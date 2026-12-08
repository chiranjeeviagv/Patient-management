import streamlit as st
import streamlit.components.v1 as components
from i18n_audio import render_audio_player
from multi_agents import HospitalMultiAgentOrchestrator


def render(doctors_df=None, rules_df=None, db_path: str = "hospital_v2.db", language: str = "English"):
    orch = HospitalMultiAgentOrchestrator(db_path=db_path, doctors_df=doctors_df, rules_df=rules_df)

    st.subheader("🧠 Facial Symptom Observation & Live OPD Navigation Agents")
    st.caption(
        "1) **Facial Observation Agent** observes facial expressions, brow tension, and eye strain in your browser camera to draft visual cues for a patient's record. "
        "2) **Live Location & OPD Navigation Agent** captures your live location and provides step-by-step directions to **Govardhan Multispecialty Hospital (Simhachalam Hills, Visakhapatnam)**."
    )

    if "sensed_gps" not in st.session_state:
        st.session_state["sensed_gps"] = {"lat": None, "lon": None, "label": ""}

    col_face, col_loc = st.columns([1.2, 1], gap="large")

    with col_face:
        st.markdown("### 👁️ Facial Observation & Symptom Record Agent")
        face_html = """
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 12px; padding: 14px;">
            <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px;">
                <span style="font-weight: 700; color: #1e3d59; font-size: 14px;">📸 Live Face Landmark & Expression Scanner (On-Device)</span>
                <div style="display: flex; gap: 6px;">
                    <button id="fStartBtn" onclick="startFaceAgent()" style="background: #0284c7; color: #fff; border: none; padding: 7px 12px; border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 12px;">Start Face Camera</button>
                    <button id="fStopBtn" onclick="stopFaceAgent()" disabled style="background: #64748b; color: #fff; border: none; padding: 7px 10px; border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 12px;">Stop</button>
                </div>
            </div>
            <div id="fStatus" style="background: #e0f2fe; color: #0369a1; padding: 8px 10px; border-radius: 7px; font-size: 12px; margin-bottom: 10px;">
                Click "Start Face Camera" to observe facial landmarks, brow tension, and eye fatigue locally in your browser.
            </div>
            <div style="position: relative; background: #0f172a; border-radius: 10px; overflow: hidden; min-height: 240px;">
                <video id="fVideo" autoplay playsinline muted style="width: 100%; height: auto; display: block; transform: scaleX(-1);"></video>
                <canvas id="fCanvas" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; transform: scaleX(-1);"></canvas>
            </div>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px;">
                <div style="background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px;">
                    <div style="font-size: 10px; color: #64748b; font-weight: 700;">BROW TENSION</div>
                    <div id="browVal" style="font-size: 15px; font-weight: 700; color: #1e3d59;">--%</div>
                </div>
                <div style="background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px;">
                    <div style="font-size: 10px; color: #64748b; font-weight: 700;">EYE FATIGUE</div>
                    <div id="eyeVal" style="font-size: 15px; font-weight: 700; color: #1e3d59;">--%</div>
                </div>
                <div style="background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px;">
                    <div style="font-size: 10px; color: #64748b; font-weight: 700;">OBSERVED CUE</div>
                    <div id="cueVal" style="font-size: 12px; font-weight: 700; color: #0f766e; margin-top: 2px;">Awaiting</div>
                </div>
            </div>
        </div>

        <script type="module">
            import { FaceLandmarker, FilesetResolver } from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14";

            let faceLandmarker = null;
            let fRunning = false;
            let fStream = null;
            let fAnim = null;

            const video = document.getElementById("fVideo");
            const canvas = document.getElementById("fCanvas");
            const ctx = canvas.getContext("2d");
            const statusEl = document.getElementById("fStatus");

            async function initFaceModel() {
                if (faceLandmarker) return;
                statusEl.innerText = "Loading Face Landmarker model...";
                const vision = await FilesetResolver.forVisionTasks(
                    "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
                );
                faceLandmarker = await FaceLandmarker.createFromOptions(vision, {
                    baseOptions: {
                        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
                        delegate: "GPU"
                    },
                    outputFaceBlendshapes: true,
                    runningMode: "VIDEO",
                    numFaces: 1
                });
            }

            window.startFaceAgent = async function() {
                try {
                    await initFaceModel();
                    fStream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false });
                    video.srcObject = fStream;
                    await video.play();
                    fRunning = true;
                    document.getElementById("fStartBtn").disabled = true;
                    document.getElementById("fStopBtn").disabled = false;
                    statusEl.style.background = "#dcfce7";
                    statusEl.style.color = "#166534";
                    statusEl.innerText = "Live facial observation active (processed locally in browser).";
                    faceLoop();
                } catch (err) {
                    statusEl.style.background = "#fee2e2";
                    statusEl.style.color = "#991b1b";
                    statusEl.innerText = "Camera Error: " + err.message;
                }
            };

            window.stopFaceAgent = function() {
                fRunning = false;
                if (fAnim) cancelAnimationFrame(fAnim);
                if (fStream) {
                    fStream.getTracks().forEach(t => t.stop());
                    fStream = null;
                }
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                document.getElementById("fStartBtn").disabled = false;
                document.getElementById("fStopBtn").disabled = true;
                statusEl.style.background = "#e0f2fe";
                statusEl.style.color = "#0369a1";
                statusEl.innerText = "Face camera stopped.";
            };

            function faceLoop() {
                if (!fRunning) return;
                if (video.videoWidth > 0 && video.videoHeight > 0) {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    const res = faceLandmarker.detectForVideo(video, performance.now());
                    ctx.clearRect(0, 0, canvas.width, canvas.height);

                    if (res.faceLandmarks && res.faceLandmarks.length > 0) {
                        const pts = res.faceLandmarks[0];
                        ctx.fillStyle = "#17b978";
                        for (let i = 0; i < pts.length; i += 6) {
                            ctx.beginPath();
                            ctx.arc(pts[i].x * canvas.width, pts[i].y * canvas.height, 1.8, 0, Math.PI * 2);
                            ctx.fill();
                        }

                        let browScore = 15;
                        let eyeScore = 15;
                        if (res.faceBlendshapes && res.faceBlendshapes.length > 0) {
                            const map = {};
                            for (const s of res.faceBlendshapes[0].categories) {
                                map[s.categoryName] = s.score;
                            }
                            const frown = ((map["browDownLeft"] || 0) + (map["browDownRight"] || 0)) / 2;
                            const squint = ((map["eyeSquintLeft"] || 0) + (map["eyeSquintRight"] || 0)) / 2;
                            const blink = ((map["eyeBlinkLeft"] || 0) + (map["eyeBlinkRight"] || 0)) / 2;
                            browScore = Math.min(100, Math.round(frown * 140));
                            eyeScore = Math.min(100, Math.round((squint * 100 + blink * 60)));
                        }

                        let cueText = "Relaxed / Normal";
                        if (browScore >= 45 && eyeScore >= 40) {
                            cueText = "Brow Strain & Eye Fatigue";
                        } else if (browScore >= 45) {
                            cueText = "Brow Furrow / Discomfort";
                        } else if (eyeScore >= 40) {
                            cueText = "Eye Strain / Squint";
                        }

                        document.getElementById("browVal").innerText = browScore + "%";
                        document.getElementById("eyeVal").innerText = eyeScore + "%";
                        document.getElementById("cueVal").innerText = cueText;
                    }
                }
                fAnim = requestAnimationFrame(faceLoop);
            }
        </script>
        """
        components.html(face_html, height=410)

        with st.container(border=True):
            st.markdown("#### 📝 Feed Observed Symptoms & Facial Cues to Patient Record")
            target_patient = st.text_input("Patient Full Name (matches booking record):", placeholder="e.g. Rahul Sharma", key="face_patient_name")
            observed_cues = st.multiselect(
                "Confirmed Visual / Facial Observations:",
                [
                    "Brow Furrow / Headache Strain",
                    "Eye Redness / Eye Strain",
                    "Fatigue / Exhaustion Expression",
                    "Facial Distress / Anxiety Cue",
                    "Normal / Alert Appearance",
                ],
                default=["Brow Furrow / Headache Strain"],
                key="face_obs_cues",
            )
            c_b1, c_b2 = st.columns(2)
            brow_pct = c_b1.slider("Brow Tension (%)", 0, 100, 25, key="face_brow_pct")
            eye_pct = c_b2.slider("Eye Fatigue (%)", 0, 100, 25, key="face_eye_pct")
            obs_notes = st.text_input("Additional Observation Note:", placeholder="e.g. Mild squinting noted during intake", key="face_obs_notes")

            if st.button("💾 Feed Observation to Patient Record", type="primary", use_container_width=True, key="btn_feed_face"):
                payload = orch.facial_agent.build_observation_summary(
                    patient_name=target_patient,
                    observed_cues=observed_cues,
                    brow_tension_pct=brow_pct,
                    eye_fatigue_pct=eye_pct,
                    notes=obs_notes,
                    language=language,
                )
                ok, msg = orch.attach_facial_observation_to_patient(
                    patient_name=target_patient,
                    obs_summary=payload["record_text"],
                    suggested_symptoms=payload["suggested_symptoms"],
                )
                if ok:
                    st.success(msg)
                    st.caption(f"Suggested Specialty: **{payload['recommended_dept']}** • Suggested Triage Tags: `{', '.join(payload['suggested_symptoms']) or 'None'}`")
                else:
                    st.warning(msg)

    with col_loc:
        st.markdown("### 📍 Live Location & OPD Hospital Directions Agent")
        geo_html = """
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 12px; padding: 14px; margin-bottom: 12px;">
            <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px;">
                <div>
                    <div style="font-weight: 700; color: #1e3d59; font-size: 14px;">🌐 Browser Live Geolocation Sensor</div>
                    <div id="geoStatus" style="font-size: 12px; color: #475569; margin-top: 2px;">Click "Detect Live Location" to request GPS coordinates.</div>
                </div>
                <button onclick="detectUserLocation()" style="background: #15803d; color: #fff; border: none; padding: 8px 14px; border-radius: 7px; font-weight: 600; cursor: pointer; font-size: 12px;">
                    📍 Detect Live Location
                </button>
            </div>
            <div id="geoCoords" style="margin-top: 8px; font-size: 12px; font-weight: 600; color: #0f766e;"></div>
        </div>

        <script>
            window.detectUserLocation = function() {
                const statusEl = document.getElementById("geoStatus");
                const coordEl = document.getElementById("geoCoords");
                if (!navigator.geolocation) {
                    statusEl.innerText = "Geolocation is not supported by this browser. Enter your area manually below.";
                    return;
                }
                statusEl.innerText = "Requesting live GPS location...";
                navigator.geolocation.getCurrentPosition(
                    (pos) => {
                        const lat = pos.coords.latitude.toFixed(6);
                        const lon = pos.coords.longitude.toFixed(6);
                        statusEl.innerText = "Live coordinates detected! Copy/use below or enter your landmark:";
                        coordEl.innerText = "Detected GPS: " + lat + ", " + lon + " (±" + Math.round(pos.coords.accuracy) + "m)";
                    },
                    (err) => {
                        statusEl.innerText = "Location permission denied or unavailable (" + err.message + "). Enter your starting area below.";
                    },
                    { enableHighAccuracy: true, timeout: 10000 }
                );
            };
        </script>
        """
        components.html(geo_html, height=130)

        with st.container(border=True):
            loc_patient_name = st.text_input("Patient Name (optional, to save location to record):", placeholder="e.g. Rahul Sharma", key="loc_patient_name")
            origin_area = st.text_input(
                "Current Location / Landmark or GPS (Lat, Lon):",
                value="Maharanipeta, Visakhapatnam",
                key="loc_origin_input",
            )
            transport_mode = st.selectbox("Mode of Arrival:", ["Car / Cab", "Auto / Two-Wheeler", "Bus / Public Transit", "Ambulance"], key="loc_transport_mode")

            parsed_lat, parsed_lon = None, None
            if "," in origin_area:
                parts = [p.strip() for p in origin_area.split(",", 1)]
                try:
                    parsed_lat = float(parts[0])
                    parsed_lon = float(parts[1])
                except ValueError:
                    parsed_lat, parsed_lon = None, None

            nav_info = orch.nav_agent.build_opd_directions(
                origin_lat=parsed_lat,
                origin_lon=parsed_lon,
                origin_label=origin_area,
                transport_mode=transport_mode,
                language=language,
            )

            st.markdown(f"**Destination:** {nav_info['destination']}")
            for step in nav_info["steps"]:
                st.markdown(step)

            st.link_button("🗺️ Open Turn-by-Turn Route in Google Maps", url=nav_info["maps_url"], use_container_width=True)
            render_audio_player(nav_info["spoken_summary"], lang_key=language, key_suffix="opd_route_audio", height=92)

            if loc_patient_name.strip():
                if st.button("📌 Save Location to Patient Record", use_container_width=True, key="btn_save_loc"):
                    ok, msg = orch.save_live_location_to_patient(loc_patient_name, origin_area)
                    if ok:
                        st.success(msg)
                    else:
                        st.warning(msg)
