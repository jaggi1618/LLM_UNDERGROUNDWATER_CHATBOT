import streamlit as st
from main import classify_and_respond, search_web
import time

# Page Configuration
st.set_page_config(page_title="GroundwaterBot 🌊", layout="wide")

# Apply custom CSS for chat styling
st.markdown("""
    <style>
    .chat-container { max-width: 700px; margin: auto; }
    .user-msg { background-color: #DCF8C6; padding: 10px; border-radius: 10px; text-align: left; }
    .bot-msg { background-color: #E0E0E0; padding: 10px; border-radius: 10px; text-align: left; }
    .message-container { display: flex; margin-bottom: 10px; }
    .user-container { justify-content: flex-end; }
    .bot-container { justify-content: flex-start; }
    .message img { max-width: 60%; border-radius: 10px; }
    </style>
""", unsafe_allow_html=True)

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Title
st.title("💧 GroundwaterBot 🌍")
st.write("Ask me anything about groundwater, aquifers, or water conservation!")

# Chat Container
chat_container = st.container()
with chat_container:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for message in st.session_state.messages:
        role, content = message["role"], message["content"]

        if role == "user":
            st.markdown(f'<div class="message-container user-container"><div class="user-msg">{content}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="message-container bot-container"><div class="bot-msg">{content}</div></div>', unsafe_allow_html=True)

        # Display images if available
        if "images" in message:
            for img_url in message["images"]:
                st.markdown(f'<div class="message-container bot-container"><img src="{img_url}" class="message" /></div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)  # Close chat container

# Input Box at Bottom
with st.container():
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input("Type your message:", key="input", placeholder="Ask about groundwater...", label_visibility="collapsed")
    with col2:
        send_button = st.button("Send")

# Process User Input
if send_button and user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("Thinking..."):
        time.sleep(1)  # Simulate processing time
        response = classify_and_respond(user_input)

    # Check if response contains web results
    if "**Additional info from web:**" in response:
        response_parts = response.split("**Additional info from web:**")
        chatbot_response = response_parts[0]
        web_results = search_web(user_input)

        # Extract images and links
        web_data = web_results.split("\n")
        images = [line.split("(")[-1][:-1] for line in web_data if line.startswith("![")]
        
        # Extract properly formatted links
        web_links = []
        for line in web_data:
            if "Read more" in line:
                parts = line.split("Read more")
                if len(parts) > 1:
                    link_text = parts[0].strip()
                    link_url = parts[1].strip().replace("(", "").replace(")", "")
                    formatted_link = f"[{link_text}]({link_url})"
                    web_links.append(formatted_link)

        # Append chatbot response
        st.session_state.messages.append({"role": "bot", "content": chatbot_response, "images": images})

        # Append formatted web search results
        if web_links:
            st.session_state.messages.append({"role": "bot", "content": "**Here are some related links:**\n\n" + "\n".join(web_links)})

    else:
        st.session_state.messages.append({"role": "bot", "content": response})

    st.rerun()

