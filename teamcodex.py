import streamlit as st
from openai import OpenAI

# 1. Configuration & UI Setup
st.set_page_config(page_title="Marketing AI Agent", page_icon="🚀", layout="wide")

# Sidebar for Settings
with st.sidebar:
    st.title("🤖 Agent Settings")
    api_key = st.text_input("OpenAI API Key", type="password")
    client = OpenAI(api_key=api_key) if api_key else None
    
    st.divider()
    platform = st.selectbox("Target Platform", ["Instagram", "Facebook", "LinkedIn", "Twitter/X"])
    tone = st.select_slider("Ad Tone", options=["Professional", "Witty", "Urgent", "Friendly"])
    generate_image = st.checkbox("Generate Matching Visual", value=True)

st.title("🚀 Marketing AI Agent")
st.caption("Generate high-converting ads and visuals in seconds.")

# 2. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "image" in message:
            st.image(message["image"], caption="Generated Ad Visual")

# 3. Chat Input & Agent Logic
if prompt := st.chat_input("e.g., 'A sustainable coffee brand launching a new organic blend'"):
    if not api_key:
        st.error("Please add your OpenAI API Key in the sidebar!")
        st.stop()

    # Display User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Agent Response Logic
    with st.chat_message("assistant"):
        with st.status("🧠 Thinking and Designing...", expanded=True) as status:
            
            # A. Generate Ad Copy
            st.write("✍️ Crafting ad copy...")
            system_prompt = f"You are a world-class marketing expert. Create a {platform} ad in a {tone} tone."
            text_response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Create an ad for: {prompt}"}
                ]
            )
            ad_text = text_response.choices[0].message.content
            
            # B. Generate Image (Optional)
            image_url = None
            if generate_image:
                st.write("🎨 Generating marketing visual...")
                img_prompt_res = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": f"Describe a professional marketing image for: {prompt}. Output only the prompt."}]
                )
                img_gen = client.images.generate(
                    model="dall-e-3",
                    prompt=img_prompt_res.choices[0].message.content,
                    size="1024x1024",
                    quality="standard",
                    n=1
                )
                image_url = img_gen.data[0].url

            status.update(label="✅ Content Ready!", state="complete", expanded=False)

        # Show Output
        st.markdown(ad_text)
        if image_url:
            st.image(image_url)

        # Save to Session State
        history_entry = {"role": "assistant", "content": ad_text}
        if image_url:
            history_entry["image"] = image_url
        st.session_state.messages.append(history_entry)