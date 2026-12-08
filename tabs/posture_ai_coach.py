import streamlit as st
import streamlit.components.v1 as components


def render(doctors_df=None, language: str = "English"):
    from i18n_audio import render_audio_player
    st.subheader("🎥 AI Camera-Based Posture Recognition & Ergonomic Guidance")
    render_audio_player(
        "Posture assessment guide: Sit or stand 1.5 to 2 meters from the camera, keep your ears aligned over your shoulders, level both shoulders, and sit upright against lumbar support.",
        lang_key=language,
        key_suffix="posture_guide",
        height=92,
    )
    st.caption(
        "Real-time browser webcam pose detection powered by **MediaPipe Pose Landmarker (Client-Side Computer Vision)**. "
        "Video frames are processed locally inside your browser for privacy—no video is uploaded or stored on the server."
    )

    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        c1.markdown("**1. Grant Camera Access**\n\nClick **Start Posture Camera** and sit or stand 1.5–2 meters from your webcam.")
        c2.markdown("**2. Real-Time Angle Analysis**\n\nMeasures **Neck/Head Forward Tilt**, **Shoulder Symmetry**, and **Torso Upright Alignment**.")
        c3.markdown("**3. Instant Corrective Guidance**\n\nReceive live ergonomic cues and route directly to **Orthopedics** or **Physiotherapy** if needed.")

    posture_widget_html = """
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 14px; padding: 18px;">
        <div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; margin-bottom: 14px;">
            <div>
                <h3 style="margin: 0; color: #1e3d59; font-size: 18px;">🧍 Live AI Posture Assessment Studio</h3>
                <p style="margin: 4px 0 0 0; color: #475569; font-size: 13px;">Side-profile or front-facing upper-body view works best.</p>
            </div>
            <div style="display: flex; gap: 10px;">
                <button id="startBtn" onclick="startPostureAI()" style="background: #17b978; color: white; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 14px;">
                    📷 Start Posture Camera
                </button>
                <button id="stopBtn" onclick="stopPostureAI()" disabled style="background: #64748b; color: white; border: none; padding: 10px 16px; border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 14px;">
                    ⏹️ Stop Camera
                </button>
            </div>
        </div>

        <div id="statusBanner" style="background: #e0f2fe; color: #0369a1; padding: 10px 14px; border-radius: 8px; font-size: 13px; font-weight: 600; margin-bottom: 14px;">
            Status: Ready. Click "Start Posture Camera" to load AI pose model and begin assessment.
        </div>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; align-items: start;">
            <div style="position: relative; background: #0f172a; border-radius: 12px; overflow: hidden; min-height: 320px; display: flex; align-items: center; justify-content: center;">
                <video id="webcam" autoplay playsinline muted style="width: 100%; height: auto; display: block; transform: scaleX(-1);"></video>
                <canvas id="overlay" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; transform: scaleX(-1);"></canvas>
            </div>

            <div style="background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; margin-bottom: 12px;">
                    <span style="font-weight: 700; color: #1e3d59; font-size: 15px;">📊 Live Ergonomic Telemetry</span>
                    <span id="scoreBadge" style="background: #e2e8f0; color: #334155; padding: 4px 10px; border-radius: 999px; font-weight: 700; font-size: 13px;">Score: -- / 100</span>
                </div>

                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px;">
                    <div style="background: #f1f5f9; padding: 10px; border-radius: 8px;">
                        <div style="font-size: 11px; color: #64748b; font-weight: 600;">NECK / HEAD INCLINATION</div>
                        <div id="neckMetric" style="font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 2px;">--°</div>
                    </div>
                    <div style="background: #f1f5f9; padding: 10px; border-radius: 8px;">
                        <div style="font-size: 11px; color: #64748b; font-weight: 600;">SHOULDER TILT DIFF</div>
                        <div id="shoulderMetric" style="font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 2px;">--°</div>
                    </div>
                    <div style="background: #f1f5f9; padding: 10px; border-radius: 8px;">
                        <div style="font-size: 11px; color: #64748b; font-weight: 600;">TORSO SPINE LEAN</div>
                        <div id="torsoMetric" style="font-size: 18px; font-weight: 700; color: #0f172a; margin-top: 2px;">--°</div>
                    </div>
                    <div style="background: #f1f5f9; padding: 10px; border-radius: 8px;">
                        <div style="font-size: 11px; color: #64748b; font-weight: 600;">POSTURE CLASSIFICATION</div>
                        <div id="classMetric" style="font-size: 14px; font-weight: 700; color: #0284c7; margin-top: 4px;">Awaiting Feed</div>
                    </div>
                </div>

                <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 12px;">
                    <div style="font-weight: 700; color: #166534; font-size: 13px; margin-bottom: 6px;">🩺 Real-Time Corrective Guidance</div>
                    <ul id="guidanceList" style="margin: 0; padding-left: 18px; color: #1e293b; font-size: 13px; line-height: 1.5;">
                        <li>Start the camera and align your head, shoulders, and torso inside the frame.</li>
                        <li>Keep screen at eye level and relax both shoulders evenly.</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>

    <script type="module">
        import { PoseLandmarker, FilesetResolver, DrawingUtils } from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14";

        let poseLandmarker = null;
        let running = false;
        let stream = null;
        let animId = null;

        const video = document.getElementById("webcam");
        const canvas = document.getElementById("overlay");
        const ctx = canvas.getContext("2d");
        const statusBanner = document.getElementById("statusBanner");

        function angleDeg(ax, ay, bx, by) {
            return Math.abs(Math.atan2(ax - bx, by - ay) * (180 / Math.PI));
        }

        async function initModel() {
            if (poseLandmarker) return;
            statusBanner.style.background = "#fef3c7";
            statusBanner.style.color = "#92400e";
            statusBanner.innerText = "Status: Loading AI Pose Landmarker model (first load takes ~3 seconds)...";

            const vision = await FilesetResolver.forVisionTasks(
                "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
            );
            poseLandmarker = await PoseLandmarker.createFromOptions(vision, {
                baseOptions: {
                    modelAssetPath: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task",
                    delegate: "GPU"
                },
                runningMode: "VIDEO",
                numPoses: 1
            });
        }

        window.startPostureAI = async function() {
            try {
                await initModel();
                stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false });
                video.srcObject = stream;
                await video.play();
                running = true;
                document.getElementById("startBtn").disabled = true;
                document.getElementById("stopBtn").disabled = false;
                document.getElementById("stopBtn").style.background = "#dc2626";
                statusBanner.style.background = "#dcfce7";
                statusBanner.style.color = "#166534";
                statusBanner.innerText = "Status: Live AI Posture Tracking Active (100% On-Device Browser Processing)";
                predictLoop();
            } catch (err) {
                statusBanner.style.background = "#fee2e2";
                statusBanner.style.color = "#991b1b";
                statusBanner.innerText = "Camera/Model Error: " + err.message + " — Please allow camera permission in your browser.";
            }
        };

        window.stopPostureAI = function() {
            running = false;
            if (animId) cancelAnimationFrame(animId);
            if (stream) {
                stream.getTracks().forEach(t => t.stop());
                stream = null;
            }
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            document.getElementById("startBtn").disabled = false;
            document.getElementById("stopBtn").disabled = true;
            document.getElementById("stopBtn").style.background = "#64748b";
            statusBanner.style.background = "#e0f2fe";
            statusBanner.style.color = "#0369a1";
            statusBanner.innerText = "Status: Camera stopped.";
        };

        function predictLoop() {
            if (!running) return;
            if (video.videoWidth > 0 && video.videoHeight > 0) {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const results = poseLandmarker.detectForVideo(video, performance.now());
                ctx.clearRect(0, 0, canvas.width, canvas.height);

                if (results.landmarks && results.landmarks.length > 0) {
                    const lm = results.landmarks[0];
                    const drawingUtils = new DrawingUtils(ctx);
                    drawingUtils.drawLandmarks(lm, { radius: 4, color: "#17b978" });
                    drawingUtils.drawConnectors(lm, PoseLandmarker.POSE_CONNECTIONS, { color: "#38bdf8", lineWidth: 2 });

                    const earX = (lm[7].x + lm[8].x) / 2;
                    const earY = (lm[7].y + lm[8].y) / 2;
                    const shX = (lm[11].x + lm[12].x) / 2;
                    const shY = (lm[11].y + lm[12].y) / 2;
                    const hipX = (lm[23].x + lm[24].x) / 2;
                    const hipY = (lm[23].y + lm[24].y) / 2;

                    const neckAngle = Math.round(angleDeg(earX, earY, shX, shY));
                    const torsoAngle = Math.round(angleDeg(shX, shY, hipX, hipY));
                    const shoulderTilt = Math.round(Math.abs(Math.atan2(lm[11].y - lm[12].y, Math.abs(lm[11].x - lm[12].x) + 0.001) * (180 / Math.PI)));

                    let score = 100;
                    const tips = [];

                    if (neckAngle > 18) {
                        score -= Math.min(35, (neckAngle - 18) * 2);
                        tips.push("Forward Head Tilt (" + neckAngle + "°): Gently tuck your chin back and align ears over shoulders.");
                    }
                    if (shoulderTilt > 6) {
                        score -= Math.min(25, (shoulderTilt - 6) * 3);
                        tips.push("Uneven Shoulder Level (" + shoulderTilt + "°): Drop and level both shoulders; avoid leaning on one armrest.");
                    }
                    if (torsoAngle > 14) {
                        score -= Math.min(30, (torsoAngle - 14) * 2);
                        tips.push("Slouched Torso Lean (" + torsoAngle + "°): Engage core, sit upright against lumbar support, and keep feet flat.");
                    }

                    score = Math.max(25, score);
                    let label = "Optimal Alignment";
                    let badgeBg = "#dcfce7";
                    let badgeCol = "#166534";

                    if (score < 65) {
                        label = "Needs Correction";
                        badgeBg = "#fee2e2";
                        badgeCol = "#991b1b";
                    } else if (score < 85) {
                        label = "Mild Strain Risk";
                        badgeBg = "#fef3c7";
                        badgeCol = "#92400e";
                    }

                    if (tips.length === 0) {
                        tips.push("Great posture! Ear, shoulder, and hip axes are well aligned.");
                        tips.push("Take a 2-minute stretch break every 45 minutes to prevent cervical/lumbar fatigue.");
                    }

                    document.getElementById("neckMetric").innerText = neckAngle + "°";
                    document.getElementById("shoulderMetric").innerText = shoulderTilt + "°";
                    document.getElementById("torsoMetric").innerText = torsoAngle + "°";
                    document.getElementById("classMetric").innerText = label;
                    document.getElementById("classMetric").style.color = badgeCol;

                    const badge = document.getElementById("scoreBadge");
                    badge.innerText = "Score: " + score + " / 100";
                    badge.style.background = badgeBg;
                    badge.style.color = badgeCol;

                    document.getElementById("guidanceList").innerHTML = tips.map(t => "<li>" + t + "</li>").join("");
                }
            }
            animId = requestAnimationFrame(predictLoop);
        }
    </script>
    """

    components.html(posture_widget_html, height=520)

    st.markdown("---")
    with st.container(border=True):
        st.markdown("#### 🦴 Need Clinical Physiotherapy or Orthopedic Evaluation?")
        b1, b2, b3 = st.columns([2, 1, 1])
        b1.write(
            "If you experience persistent neck stiffness, lower-back radiculopathy, or postural imbalance during assessment, "
            "route directly to our **Physiotherapy** or **Orthopedics** specialist for clinical evaluation."
        )
        if b2.button("🏃 Select Physiotherapy (Dr. Kavitha)", use_container_width=True):
            st.session_state["selected_specialty_doc"] = "Dr. Kavitha (Physiotherapy)"
            st.success("Selected **Dr. Kavitha (Physiotherapy)**! Switch to the **🩺 Book Care & 30 Specialties** tab to confirm your slot.")
        if b3.button("🦴 Select Orthopedics (Dr. Vikram)", use_container_width=True):
            st.session_state["selected_specialty_doc"] = "Dr. Vikram (Orthopedics)"
            st.success("Selected **Dr. Vikram (Orthopedics)**! Switch to the **🩺 Book Care & 30 Specialties** tab to confirm your slot.")
