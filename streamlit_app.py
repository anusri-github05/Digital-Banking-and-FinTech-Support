import streamlit as st
import time
import os
import re
import html
import urllib.parse
from main import agent_loop

# 1. Page Configuration (Collasped sidebar by default)
st.set_page_config(
    page_title="Digital Banking and FinTech Agent",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Custom CSS to Remove Sidebar and Style Portal
st.markdown("""
<style>
    /* Premium Font Loading */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        background-color: #F8FAFC;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Completely hide Streamlit sidebar container and toggle arrow controllers */
    section[data-testid="stSidebar"] {
        display: none !important;
    }
    div[data-testid="collapsedControl"] {
        display: none !important;
    }
    button[aria-label="Show sidebar"], button[aria-label="Hide sidebar"] {
        display: none !important;
    }
    
    /* Remove default streamlit header decoration */
    div[data-testid="stDecoration"] {
        background-image: none;
        background-color: transparent;
        height: 0px;
    }
            /* Header Card Styling */
    .header-card {
        background: linear-gradient(135deg, #ECFEFF 0%, #CFFAFE 100%);
        border-radius: 12px;
        padding: 2.2rem;
        margin-bottom: 2rem;
        border: 1px solid #A5F3FC;
        box-shadow: 0 10px 25px -5px rgba(6, 182, 212, 0.15),
                    0 8px 10px -6px rgba(6, 182, 212, 0.08);
    }

    .header-card h1 {
        color: #0F172A !important;
        font-weight: 700;
        font-size: 2.3rem !important;
        margin: 0 !important;
        letter-spacing: -0.025em;
    }

    .header-card p {
        color: #155E75 !important;
        font-size: 1rem;
        margin-top: 0.5rem !important;
        margin-bottom: 0;
    }
    
    /* Chat Form block custom overrides */
    div[data-testid="stForm"] {
        border: none;
        padding: 0;
        background-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

# Helper to render assistant responses with an inline browser client-side TTS speaker button
def render_assistant_message(text):
    col_text, col_speaker = st.columns([22, 1.5])
    with col_text:
        st.markdown(text)
    with col_speaker:
        # Clean markdown elements for natural reading
        clean_text = re.sub(r'[*_`#\-]', ' ', text)
        # URL encode text to secure passing quotes/newlines into client-side JS literal
        encoded_speech = urllib.parse.quote(clean_text)
        
        # Render the speaker button inside an iframe to prevent script stripping, 
        # using parent.speechSynthesis for permission-bypass
        speaker_html = f"""
        <style>
            button {{
                background: none;
                border: none;
                cursor: pointer;
                font-size: 1.35rem;
                padding: 4px;
                line-height: 1;
                float: right;
                transition: transform 0.2s;
            }}
            button:hover {{
                transform: scale(1.15);
            }}
        </style>
        <button onclick="speak()" title="Read response aloud">🔊</button>
        <script>
        function speak() {{
            const synth = parent.speechSynthesis || window.speechSynthesis;
            if (synth) {{
                synth.cancel();
                const u = new SpeechSynthesisUtterance(decodeURIComponent('{encoded_speech}'));
                u.rate = 1.0;
                // Add 50ms delay to resolve Chromium speech synthesis freeze bug
                setTimeout(() => {{
                    synth.speak(u);
                }}, 50);
            }} else {{
                alert("Speech synthesis is not supported in this browser.");
            }}
        }}
        </script>
        """
        st.components.v1.html(speaker_html, height=40)

# 3. Session State Management
if "messages" not in st.session_state:
    st.session_state.messages = []


# 4. Main UI Header (Formally structured, with sidebar-less Reset button)
st.markdown("""
<div class="header-card">
    <h1 style="text-align:center;">Digital Banking and FinTech Support</h1>
    <p style="text-align:center;">Secure Customer Assistance</p>
</div>
""", unsafe_allow_html=True)

# 5. Render Chat History
chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_assistant_message(message["content"])
            else:
                st.markdown(message["content"])

# 6. User Interaction Panel
with st.form(key="chat_input_form", clear_on_submit=True):
    col_input, col_mic, col_send = st.columns([10, 1, 1.2])
    
    with col_input:
        user_input = st.text_input("How can we assist you today?", label_visibility="collapsed", placeholder="Type your banking query...")
    
    with col_mic:
        # Render the microphone button inside an iframe to prevent script stripping,
        # using parent.webkitSpeechRecognition and prototype setters to sync React virtual DOM
        mic_html = f"""
        <button id="mic-btn" type="button" onclick="startRecognition()" style="width: 100%; height: 38px; border: 1px solid #CBD5E1; background-color: #FFFFFF; border-radius: 6px; cursor: pointer; font-size: 1.15rem; display: flex; align-items: center; justify-content: center; transition: background-color 0.2s;" onmouseover="this.style.backgroundColor='#F1F5F9'" onmouseout="this.style.backgroundColor='#FFFFFF'" title="Speak your question">
            🎙️
        </button>
        <script>
        function startRecognition() {{
            const SpeechRecognition = parent.SpeechRecognition || parent.webkitSpeechRecognition || window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
                alert("Speech recognition is not supported in this browser. Please open this app in an external browser like Google Chrome or Microsoft Edge.");
                return;
            }}
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';
            
            const btn = document.getElementById('mic-btn');
            
            recognition.onstart = () => {{
                btn.style.backgroundColor = "#EF4444";
                btn.style.color = "#FFFFFF";
                btn.innerText = "🛑";
            }};
            
            recognition.onerror = (e) => {{
                console.error("Dictation error: ", e);
                alert("Microphone Error: " + e.error + ". Please ensure microphone access is allowed in your browser settings.");
                btn.style.backgroundColor = "#FFFFFF";
                btn.style.color = "#0F172A";
                btn.innerText = "🎙️";
            }};
            
            recognition.onend = () => {{
                btn.style.backgroundColor = "#FFFFFF";
                btn.style.color = "#0F172A";
                btn.innerText = "🎙️";
            }};
            
            recognition.onresult = (event) => {{
                const transcript = event.results[0][0].transcript;
                
                // Locate the text input on the parent Streamlit frame
                const inputEl = parent.document.querySelector("input[type='text']");
                if (inputEl) {{
                    // Set value using React's prototype setter to ensure virtual DOM updates
                    const valueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                    const prototype = Object.getPrototypeOf(inputEl);
                    const nativeInputValueSetter = Object.getOwnPropertyDescriptor(prototype, "value").set;
                    
                    if (nativeInputValueSetter && nativeInputValueSetter !== valueSetter) {{
                        nativeInputValueSetter.call(inputEl, transcript);
                    }} else if (valueSetter) {{
                        valueSetter.call(inputEl, transcript);
                    }} else {{
                        inputEl.value = transcript;
                    }}
                    
                    // Dispatch input and change events to sync Streamlit's states
                    inputEl.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    inputEl.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    
                    // Click the Send form submit button automatically
                    setTimeout(() => {{
                        const formEl = inputEl.closest("form");
                        if (formEl) {{
                            const submitBtn = formEl.querySelector("button[type='submit']") || formEl.querySelector("button");
                            if (submitBtn) {{
                                submitBtn.click();
                            }}
                        }}
                    }}, 100);
                }}
            }};
            
            recognition.start();
        }}
        </script>
        """
        st.components.v1.html(mic_html, height=45)
        
    with col_send:
        submit_btn = st.form_submit_button("Send", use_container_width=True)

# Process inputs
if submit_btn and user_input:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    with chat_container:
        with st.chat_message("user"):
            st.markdown(user_input)
            
    # --- Frontline Resolver Agent Logic ---
    with chat_container:
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            with st.spinner("Agent is processing your request..."):
                # Execute agent loop passing full context
                rag_response = agent_loop(user_input, chat_history=st.session_state.messages[:-1])
                time.sleep(0.8)
                message_placeholder.empty()
                render_assistant_message(rag_response)
                
    # Append assistant message
    st.session_state.messages.append({"role": "assistant", "content": rag_response})
    st.rerun()
