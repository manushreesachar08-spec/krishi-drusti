"""KrishiDrishti Lite — Streamlit application entry point.

Launch with:
    streamlit run app.py
"""

import streamlit as st
from PIL import Image

# ── Page config (must be first Streamlit call) ──────────────────────────
st.set_page_config(
    page_title="KrishiDrishti Lite | AI Crop Health",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

from src.services.vision_service import predict, load_model
from src.services.guidance_service import get_guidance
from src.services.assistant_service import answer
from src.services.voice_service import transcribe, synthesize
from src.services.storage_service import save_scan, list_scans, compare_scans

# Custom CSS for styling
st.markdown("""
<style>
    /* Styling to make things look more premium and readable in dark mode */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 500;
    }
    .feature-card {
        background-color: #1e2923;
        color: #d1e0d5;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #4caf50;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .feature-card strong {
        color: #ffffff;
        font-size: 1.1em;
        display: block;
        margin-bottom: 0.4rem;
    }
    .guidance-card {
        background-color: #1e2923;
        color: #d1e0d5;
        padding: 1.2rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        border: 1px solid #2e7d32;
        margin-bottom: 1rem;
    }
    h1, h2, h3 {
        color: #81c784;
    }
</style>
""", unsafe_allow_html=True)

def _show_prediction(result, image):
    """Render prediction details in the UI."""
    st.markdown("### 📊 AI Analysis Results")
    
    # Format label for display
    display_label = result.label.replace("___", " — ").replace("_", " ")

    # Left: Image, Right: Results
    res_col1, res_col2 = st.columns([1, 1.5])
    
    with res_col1:
        st.image(image, caption="Analyzed Leaf", use_container_width=True, clamp=True)
        
    with res_col2:
        if result.status == "uncertain":
            st.warning("⚠️ **Low Confidence Prediction**\nThe model is not confident enough to provide a reliable diagnosis. Please consult an agricultural expert.")
        elif result.status == "ok":
            st.success("✅ **Analysis Complete**\nHigh confidence diagnosis achieved.")
            
        st.markdown(f"#### 🧬 **Prediction:** {display_label}")
        
        c_col1, c_col2 = st.columns(2)
        with c_col1:
            st.metric("Confidence", f"{result.confidence:.1%}")
        with c_col2:
            st.metric("Detected Crop", result.crop or "Unknown")
            
        st.progress(result.confidence, text="AI Confidence Level")

        # Top-K predictions & Tech Info
        if result.top_k:
            with st.expander("🔎 View alternative predictions"):
                for entry in result.top_k:
                    label = entry["label"].replace("___", " — ").replace("_", " ")
                    conf = entry["confidence"]
                    st.progress(conf, text=f"{label}: {conf:.1%}")
                
                st.divider()
                st.caption(f"**Engine:** {result.model_version} | **Timestamp:** {result.timestamp}")
                
    st.caption("_Note: This is a probabilistic AI estimate, not a confirmed diagnosis._")
    st.divider()

    # ── Guidance / Explanation Panel ─────────────────────────────────────
    st.markdown("### 📋 Action Plan & Guidance")
    
    guidance = get_guidance(result.label)
    
    if not guidance.found:
        st.info("Verified agricultural guidance is not currently available for this specific condition in our knowledge base.")
    else:
        st.markdown(f"**🌱 What we detected:** {display_label}")
        
        g_col1, g_col2 = st.columns(2)
        with g_col1:
            st.markdown("""<div class="guidance-card">
                <h4 style="color: #ff8a65;">🔎 Symptoms to Look For</h4>
            """, unsafe_allow_html=True)
            for sym in guidance.symptoms:
                st.markdown(f"- {sym}")
            st.markdown("</div>", unsafe_allow_html=True)
                
            st.markdown("""<div class="guidance-card">
                <h4 style="color: #64b5f6;">🛡️ Prevention</h4>
            """, unsafe_allow_html=True)
            for prev in guidance.prevention:
                st.markdown(f"- {prev}")
            st.markdown("</div>", unsafe_allow_html=True)

        with g_col2:
            st.markdown("""<div class="guidance-card">
                <h4 style="color: #81c784;">🛠️ Recommended Actions</h4>
            """, unsafe_allow_html=True)
            for act in guidance.actions:
                st.markdown(f"- {act}")
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("""<div class="guidance-card">
                <h4 style="color: #b0bec5;">📚 Verified Sources</h4>
            """, unsafe_allow_html=True)
            for source in guidance.sources:
                st.markdown(f"- [{source.title}]({source.url})")
            st.markdown("</div>", unsafe_allow_html=True)


# ── Sidebar navigation ─────────────────────────────────────────────────
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1892/1892747.png", width=60)
    st.title("KrishiDrishti Lite")
    st.caption("AI Crop Health Assistant")
    st.divider()
    page = st.radio("Navigation", ["🏠 Home", "📷 Scan", "🕰️ History"], label_visibility="collapsed")
    st.divider()
    st.caption("© 2026 KrishiDrishti")

# ── Home page ───────────────────────────────────────────────────────────
if page == "🏠 Home":
    # Hero Section
    st.markdown("<h1 style='text-align: center; color: #4caf50;'>AI-Powered Crop Health Intelligence</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center; color: #b0bec5; font-weight: 400;'>Detect crop diseases, understand risk, and get actionable guidance in seconds.</h4>", unsafe_allow_html=True)
    st.write("")
    
    col_cta1, col_cta2, col_cta3 = st.columns([1, 1, 1])
    with col_cta2:
        st.info("👈 Select **Scan** in the sidebar to begin analysis.")
    
    st.divider()
    
    # Feature cards
    st.markdown("### 🌟 Key Features")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""<div class="feature-card">
        <strong>🔬 Disease Detection</strong><br>
        Identifies 38 different crop diseases with high accuracy using deep learning.
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""<div class="feature-card">
        <strong>📊 Confidence-Aware AI</strong><br>
        Alerts you if the image is unclear or the prediction is uncertain.
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""<div class="feature-card">
        <strong>🎙️ Voice Assistant</strong><br>
        Ask follow-up questions in English or Kannada using speech-to-text.
        </div>""", unsafe_allow_html=True)

    st.divider()
    
    # How it works
    st.markdown("### 🔄 How it works")
    hw1, hw2, hw3, hw4 = st.columns(4)
    hw1.success("1️⃣ **Upload Leaf**\nTake a clear photo of the affected plant.")
    hw2.success("2️⃣ **AI Analysis**\nOur model extracts features instantly.")
    hw3.success("3️⃣ **Diagnosis**\nGet a probabilistic disease estimate.")
    hw4.success("4️⃣ **Action Plan**\nReceive verified treatment guidance.")
    
    st.divider()
    
    # Trust/safety
    st.warning("🛡️ **Trust & Safety:** AI predictions are probabilistic estimates, not confirmed diagnoses. Always consult a local agricultural expert before applying chemical treatments.")

# ── Scan page ───────────────────────────────────────────────────────────
elif page == "📷 Scan":
    st.markdown("## 📷 Crop Disease Scan")
    st.markdown("Upload a leaf image and let AI analyze its health.")

    # Image input area
    st.markdown("### 1. Provide an Image")
    
    tab1, tab2 = st.tabs(["📁 Upload File", "📸 Take Photo"])
    with tab1:
        uploaded_file = st.file_uploader("Drag and drop a clear image of a single leaf", type=["jpg", "jpeg", "png"])
    with tab2:
        camera_file = st.camera_input("Capture leaf from your device")

    file_to_process = camera_file if camera_file else uploaded_file

    with st.expander("⚙️ Advanced Options", expanded=False):
        crop_options = [
            "Auto-detect", "Apple", "Blueberry", "Cherry", "Corn", "Grape",
            "Orange", "Peach", "Pepper", "Potato", "Raspberry",
            "Soybean", "Squash", "Strawberry", "Tomato",
        ]
        selected_crop = st.selectbox("Select crop manually", crop_options)
        crop_arg = selected_crop if selected_crop != "Auto-detect" else None

    if file_to_process is not None:
        image = Image.open(file_to_process)
        
        st.markdown("### 2. Run Diagnostics")
        if st.button("🔍 Analyze Image", type="primary", use_container_width=True):
            with st.spinner("Analyzing structural health..."):
                result = predict(image, crop=crop_arg)
                
            # Preserve current scan context in session
            st.session_state["current_result"] = result
            st.session_state["current_image"] = image
            st.session_state["current_guidance"] = get_guidance(result.label) if result.status in ["ok", "uncertain"] else None
            # Clear previous chat history for a new scan
            st.session_state["chat_history"] = []
            
            # Phase 6: Save scan automatically
            if result.status in ["ok", "uncertain", "unsupported", "demo"]:
                save_scan(image, result)

        # If we have a result in session state, display it
        if "current_result" in st.session_state and st.session_state["current_result"] is not None:
            result = st.session_state["current_result"]
            image = st.session_state["current_image"]
            
            st.divider()

            # ── Error state ──────────────────────────────────────────
            if result.status == "error":
                st.error(
                    "**Model not available.** The prediction model could not be loaded. "
                    "Please ensure a trained model exists at the configured path."
                )
            # ── Unsupported state ────────────────────────────────────
            elif result.status == "unsupported":
                st.warning(
                    "This image does not appear to be a supported crop or leaf. "
                    "Please try with a different image."
                )
            # ── OK / Uncertain state ─────────────────────────────────
            elif result.status in ["ok", "uncertain"]:
                _show_prediction(result, image)
                
                # ── Assistant UI ─────────────────────────────────────────
                st.markdown("---")
                st.markdown("## 🤖 Ask KrishiDrishti")
                st.markdown("Ask questions about this scan and get contextual AI advice.")
                
                # Layout for chat and voice
                chat_col1, chat_col2 = st.columns([2, 1])
                
                with chat_col2:
                    st.markdown("""<div class="guidance-card" style="text-align: center;">
                        <h4>🎙️ Voice Assistant</h4>
                        <p style="font-size: 0.9em; color: #b0bec5;">Ask your question using your voice.</p>
                    """, unsafe_allow_html=True)
                    current_lang = st.radio("Language", ["English (en)", "Kannada (kn)"], horizontal=True, label_visibility="collapsed")
                    lang_code = "kn" if "Kannada" in current_lang else "en"
                    
                    audio_val = st.audio_input("Record your question")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    st.markdown("**Suggested Questions:**")
                    st.caption("• What should I do next?")
                    st.caption("• How can I prevent this?")
                    st.caption("• What symptoms should I watch?")

                with chat_col1:
                    # Render chat history
                    for msg in st.session_state.get("chat_history", []):
                        with st.chat_message(msg["role"]):
                            st.markdown(msg["content"])
                            if msg.get("audio_bytes"):
                                st.audio(msg["audio_bytes"], format="audio/mp3")
                                
                    text_val = st.chat_input("Or type your question here...")
                    
                prompt = None
                if audio_val:
                    with st.spinner("Transcribing voice..."):
                        transcript_result = transcribe(audio_val.getvalue(), language_code=lang_code)
                        if transcript_result.status == "ok":
                            prompt = transcript_result.text
                        else:
                            st.error(f"Speech Recognition Failed: {transcript_result.text}")
                elif text_val:
                    prompt = text_val
                
                if prompt:
                    # Add user message to UI
                    st.session_state["chat_history"].append({"role": "user", "content": prompt})
                    with chat_col1:
                        with st.chat_message("user"):
                            st.markdown(prompt)
                            
                        # Generate and display assistant response
                        with st.spinner("Thinking..."):
                            guidance = st.session_state["current_guidance"]
                            ans = answer(prompt, result, guidance, language=lang_code)
                            
                            # Attempt TTS
                            tts_audio = synthesize(ans.text, language_code=lang_code)
                            
                            st.session_state["chat_history"].append({
                                "role": "assistant", 
                                "content": ans.text,
                                "audio_bytes": tts_audio
                            })
                            
                            with st.chat_message("assistant"):
                                st.markdown(ans.text)
                                if tts_audio:
                                    st.audio(tts_audio, format="audio/mp3")
                                else:
                                    st.caption("(TTS unavailable)")
                                    
                        st.rerun()

# ── History page (Phase 6) ──────────────────────────────────────────────
elif page == "🕰️ History":
    st.markdown("## 🕰️ Scan History")
    st.markdown("Review and compare your previous crop health scans.")
    
    scans = list_scans()
    
    if not scans:
        st.info("No past scans found. Go to the **Scan** page to analyze an image.")
    else:
        # Overview Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Scans", len(scans))
        m2.metric("Most Recent", scans[-1].timestamp[:10])
        m3.metric("Latest Crop", scans[-1].crop or "Unknown")
        
        st.divider()
        
        # Comparison Section
        st.markdown("### 🔄 Compare Scans")
        st.markdown("Select two past scans to view model prediction changes over time.")
        
        scan_options = {f"{s.timestamp[:16]} — {s.label.replace('___',' - ')}": s for s in scans}
        
        col_old, col_new = st.columns(2)
        with col_old:
            old_sel = st.selectbox("Previous Scan", list(scan_options.keys()), index=max(0, len(scans)-2))
        with col_new:
            new_sel = st.selectbox("Recent Scan", list(scan_options.keys()), index=len(scans)-1)
            
        if st.button("📊 Run Comparison", type="primary"):
            old_scan = scan_options[old_sel]
            new_scan = scan_options[new_sel]
            
            comp_result = compare_scans(old_scan, new_scan)
            
            st.info(f"**Analysis:** {comp_result['summary']}")
            st.caption("Note: We only report differences in model prediction values, not confirmed agronomic progression.")
            
            c1, c2, c3 = st.columns([2, 0.5, 2])
            with c1:
                st.markdown(f"**Previous Scan** ({old_scan.timestamp[:16]})")
                st.image(old_scan.image_path, use_container_width=True)
                st.metric("Prediction", old_scan.label.replace("___", " - "), f"{old_scan.confidence:.1%}")
            with c2:
                st.markdown("<h2 style='text-align:center; margin-top:50%;'>→</h2>", unsafe_allow_html=True)
            with c3:
                st.markdown(f"**Recent Scan** ({new_scan.timestamp[:16]})")
                st.image(new_scan.image_path, use_container_width=True)
                
                # Calculate delta for the metric if same label
                if old_scan.label == new_scan.label:
                    delta = new_scan.confidence - old_scan.confidence
                    st.metric("Prediction", new_scan.label.replace("___", " - "), f"{new_scan.confidence:.1%}", delta=f"{delta:+.1%}")
                else:
                    st.metric("Prediction", new_scan.label.replace("___", " - "), f"{new_scan.confidence:.1%}")
                
        st.divider()
        st.markdown("### 📅 Scan Timeline")
        
        for scan in reversed(scans):
            with st.expander(f"🕒 {scan.timestamp[:16]} | {scan.label.replace('___', ' - ')} ({scan.confidence:.1%})"):
                col_img, col_data = st.columns([1, 3])
                with col_img:
                    st.image(scan.image_path, use_container_width=True)
                with col_data:
                    st.markdown(f"**Detected Crop:** {scan.crop or 'Unknown'}")
                    st.markdown(f"**Confidence:** {scan.confidence:.1%}")
                    if st.button("View Full Details", key=f"btn_{scan.timestamp}"):
                        st.info("Full historical guidance not yet implemented.")
