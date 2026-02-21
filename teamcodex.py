import streamlit as st
import requests
import time
import json

# --- CONFIGURATION ---
# The API key is provided by the environment at runtime
apiKey = ""

def call_gemini_api(prompt, system_prompt="You are a professional marketing expert."):
    """Utility to call Gemini for text generation with exponential backoff."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={apiKey}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]}
    }
    
    for delay in [1, 2, 4, 8, 16]:
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                result = response.json()
                return result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', "")
        except Exception:
            pass
        time.sleep(delay)
    return None

def generate_marketing_image(prompt):
    """Utility to generate images using Imagen 4.0."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-4.0-generate-001:predict?key={apiKey}"
    payload = {
        "instances": {"prompt": prompt},
        "parameters": {"sampleCount": 1}
    }
    
    for delay in [1, 2, 4, 8, 16]:
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                result = response.json()
                b64_data = result.get('predictions', [{}])[0].get('bytesBase64Encoded', "")
                return f"data:image/png;base64,{b64_data}"
        except Exception:
            pass
        time.sleep(delay)
    return None

# --- UI DESIGN ---
st.set_page_config(page_title="AdVantage AI", page_icon="🚀", layout="wide")

# Custom CSS for a premium look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { width: 100%; border-radius: 8px; height: 3em; background-color: #4F46E5; color: white; }
    .ad-box { padding: 20px; border-radius: 10px; border: 1px solid #e0e0e0; background-color: white; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 AdVantage AI: Marketing Suite")
st.markdown("Generate professional ad copy and visuals in seconds using Google's latest AI models.")

tabs = st.tabs(["📝 Ad Copy Generator", "🎨 Visual Designer"])

# --- TAB 1: AD COPY GENERATOR ---
with tabs[0]:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Campaign Details")
        product_name = st.text_input("Product/Service Name", placeholder="e.g. Eco-Friendly Water Bottle")
        target_audience = st.text_input("Target Audience", placeholder="e.g. Outdoor enthusiasts, Gen Z")
        platform = st.selectbox("Platform", ["Instagram", "Facebook", "LinkedIn", "Google Search", "Email Campaign"])
        tone = st.select_slider("Tone of Voice", options=["Professional", "Casual", "Hype", "Empathetic"])
        
        if st.button("Generate Ad Copy"):
            if product_name:
                with st.spinner("Writing compelling copy..."):
                    prompt = f"Create a high-converting {platform} ad for '{product_name}'. Target: {target_audience}. Tone: {tone}. Include a hook, body, and CTA."
                    copy = call_gemini_api(prompt)
                    if copy:
                        st.session_state['ad_copy'] = copy
            else:
                st.warning("Please enter a product name.")

    with col2:
        st.subheader("Your Generated Ad")
        if 'ad_copy' in st.session_state:
            st.markdown(f'<div class="ad-box">{st.session_state["ad_copy"]}</div>', unsafe_allow_html=True)
            st.button("📋 Copy to Clipboard", on_click=lambda: st.write("Copying functionality requires specific browser permissions in some environments."))
        else:
            st.info("Fill in the details on the left and click 'Generate' to see the magic.")

# --- TAB 2: VISUAL DESIGNER ---
with tabs[1]:
    st.subheader("AI Visual Creator")
    img_col1, img_col2 = st.columns([1, 1])
    
    with img_col1:
        img_desc = st.text_area("Describe the visual you want", placeholder="e.g. A high-end minimalist water bottle on a marble table with soft sunlight hitting it.")
        style_preset = st.selectbox("Style Preset", ["Photorealistic", "Studio Lighting", "3D Render", "Vector Art", "Cinematic"])
        
        if st.button("Generate Image"):
            if img_desc:
                with st.spinner("Generating premium visual..."):
                    # Enhance the prompt automatically for better results
                    enhanced_prompt = f"Professional commercial photography of {img_desc}, {style_preset} style, high resolution, 8k, marketing quality."
                    img_url = generate_marketing_image(enhanced_prompt)
                    if img_url:
                        st.session_state['gen_image'] = img_url
                    else:
                        st.error("Failed to generate image. Please try again.")
            else:
                st.warning("Please describe your visual.")

    with img_col2:
        if 'gen_image' in st.session_state:
            st.image(st.session_state['gen_image'], use_container_width=True, caption="Generated Ad Visual")
            st.download_button("Download Image", data=st.session_state['gen_image'], file_name="ad_visual.png", mime="image/png")
        else:
            st.info("Your AI-generated image will appear here.")

# --- FOOTER ---
st.sidebar.title("AdVantage AI Settings")
st.sidebar.info("This tool uses Gemini 2.5 Flash for text and Imagen 4.0 for visuals.")
if st.sidebar.button("Clear History"):
    for key in ['ad_copy', 'gen_image']:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()
