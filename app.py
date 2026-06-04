import os
import time
import logging
import streamlit as st

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set Streamlit Page Configuration (Minimal title, no emoji in title)
st.set_page_config(
    page_title="Student AI Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import modular components
try:
    from src.config import GEMINI_API_KEY, CUSTOM_CSS
    from src.cache_manager import ResponseCache
    from src.history_manager import HistoryManager
    from src.gemini_client import GeminiClient
except ImportError as e:
    st.error(f"Failed to import core modules. Error: {e}")
    st.stop()

# Inject Custom Minimal Styles (Flow Layout & Modern Sans)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------- SESSION STATE INITIALIZATION -----------------

# Initialize SQLite Response Cache
if "cache" not in st.session_state:
    st.session_state.cache = ResponseCache()

# Initialize Session History Manager
if "history_manager" not in st.session_state:
    st.session_state.history_manager = HistoryManager()

# Initialize active messages and session ID
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = st.session_state.history_manager.session_id

# Initialize Gemini Client (Load silently from env)
if "client" not in st.session_state:
    st.session_state.client = GeminiClient(api_key=GEMINI_API_KEY)

# Initialize API Key silently
if "api_key" not in st.session_state:
    st.session_state.api_key = GEMINI_API_KEY

# Initialize query submission placeholder
if "query_to_submit" not in st.session_state:
    st.session_state.query_to_submit = None

# Initialize text box state value
if "text_widget" not in st.session_state:
    st.session_state.text_widget = ""

# Keep track of previous audio hash to prevent loop transcription
if "last_audio_hash" not in st.session_state:
    st.session_state.last_audio_hash = None

# ----------------- HELPER FUNCTIONS -----------------

def handle_start_new_chat():
    """Start a fresh chat session and update session states."""
    new_session_id = st.session_state.history_manager.start_new_session()
    st.session_state.current_session_id = new_session_id
    st.session_state.messages = []
    st.session_state.query_to_submit = None
    st.session_state.text_widget = ""
    st.session_state.last_audio_hash = None
    st.rerun()

def load_past_conversation(session_id):
    """Load a past chat session into active memory."""
    if st.session_state.history_manager.load_session(session_id):
        st.session_state.current_session_id = session_id
        st.session_state.messages = st.session_state.history_manager.messages
        st.session_state.query_to_submit = None
        st.session_state.text_widget = ""
        st.session_state.last_audio_hash = None
        st.rerun()

def delete_past_conversation(session_id):
    """Delete a past session and refresh history list."""
    st.session_state.history_manager.delete_session(session_id)
    if st.session_state.current_session_id == session_id:
        handle_start_new_chat()
    else:
        st.rerun()

def handle_text_submit():
    """Triggered when user hits Enter in the text input box."""
    if "text_widget" in st.session_state:
        entered_text = st.session_state.text_widget.strip()
        if entered_text:
            st.session_state.query_to_submit = entered_text
            st.session_state.text_widget = ""

# ----------------- SIDEBAR PANEL (ChatGPT/Gemini Style) -----------------

with st.sidebar:
    st.markdown("### Chat History")
    if st.button("New Chat", use_container_width=True, on_click=handle_start_new_chat):
        pass

    st.write("")
    
    # Scan logs and show list (no emojis)
    past_sessions = st.session_state.history_manager.list_past_sessions()
    
    if not past_sessions:
        st.caption("No saved conversations.")
    else:
        for sess in past_sessions:
            col_sel, col_del = st.columns([8, 2])
            
            is_active = sess["session_id"] == st.session_state.current_session_id
            btn_label = sess['preview']
            
            with col_sel:
                if st.button(btn_label, key=f"sel_{sess['session_id']}", use_container_width=True):
                    load_past_conversation(sess["session_id"])
                    
            with col_del:
                if st.button("🗑", key=f"del_{sess['session_id']}", help="Delete log"):
                    delete_past_conversation(sess["session_id"])

    st.write("---")

    # Cache Management
    st.markdown("### Response Caching")
    cache_stats = st.session_state.cache.get_stats()
    cached_count = cache_stats.get("cached_queries_count", 0)
    
    st.write(f"Cached responses: {cached_count}")
    
    if st.button("Clear Cache", use_container_width=True):
        if st.session_state.cache.clear():
            st.toast("Cache cleared")
            st.rerun()

# ----------------- MAIN AREA (ChatGPT/Gemini Flow Style) -----------------

st.markdown("<h1>Student AI Assistant</h1>", unsafe_allow_html=True)
st.markdown(
    '<p style="color: #71717a; font-size: 1rem; margin-top: -15px; margin-bottom: 30px;">'
    'Programming, AI/ML, Career Guidance, and Interview Preparation'
    '</p>',
    unsafe_allow_html=True
)

# Check Ollama status
is_ollama = st.session_state.client.is_ollama_available()

if not st.session_state.api_key:
    if is_ollama:
        st.info(f"🤖 **Offline Mode**: Running queries locally via Ollama (Model: `{st.session_state.client.ollama_model}`). Gemini API features like audio transcription are disabled.")
    else:
        st.error("API Key Missing: Please provide GEMINI_API_KEY in your local .env file, or configure OLLAMA_MODEL and start Ollama locally.")

# ----------------- QUICK START PROMPTS (Outlined Cards) -----------------

st.markdown("### Prompts")
col_prog, col_aiml, col_career, col_prep = st.columns(4)

with col_prog:
    st.markdown(
        """
        <div class="suggestion-card">
            <h4>Programming</h4>
            <p>Logic, debugging, and language concepts.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.button("Python Binary Search", use_container_width=True, key="tmpl_prog"):
        st.session_state.query_to_submit = "Write a binary search algorithm in Python. Explain the time complexity and how the logic works with comments."
        st.rerun()

with col_aiml:
    st.markdown(
        """
        <div class="suggestion-card">
            <h4>AI/ML Engineering</h4>
            <p>Algorithms, architectures, and deep learning.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.button("Overfitting vs Underfitting", use_container_width=True, key="tmpl_aiml"):
        st.session_state.query_to_submit = "Explain the concepts of overfitting and underfitting in Machine Learning. How do we detect and fix them?"
        st.rerun()

with col_career:
    st.markdown(
        """
        <div class="suggestion-card">
            <h4>Career Guidance</h4>
            <p>Resumes, job search, and portfolio advice.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.button("Portfolio Roadmap for ML", use_container_width=True, key="tmpl_career"):
        st.session_state.query_to_submit = "What are the most impactful projects to include in a portfolio for a Junior ML Engineer or Data Scientist?"
        st.rerun()

with col_prep:
    st.markdown(
        """
        <div class="suggestion-card">
            <h4>Interview Prep</h4>
            <p>Mock interviews and behavioral tips.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.button("Behavioral STAR Method", use_container_width=True, key="tmpl_prep"):
        st.session_state.query_to_submit = "Explain the STAR method for behavioral interview questions. Provide an example response for: 'Tell me about a time you resolved a conflict in a team project'."
        st.rerun()

st.write("")

# ----------------- CHAT CONVERSATION STREAM -----------------

st.markdown("### Conversation")

if not st.session_state.messages:
    st.markdown(
        """
        <div style="background: #121214; border: 1px solid #1f1f23; padding: 24px; border-radius: 8px; text-align: center; margin-top: 10px;">
            <h3 style="margin-top:0; color:#ffffff; font-family:'Plus Jakarta Sans',sans-serif;">How can I help you learn today?</h3>
            <p style="color:#a1a1aa; max-width:600px; margin: 0 auto; line-height:1.5; font-size:0.9rem;">
                Ask a programming query, AI concept, career roadmap, or mock interview. 
                Type in the input bar or use the microphone on the right.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        timestamp = msg["timestamp"][:16].replace("T", " ")
        
        if role == "user":
            st.markdown(
                f"""
                <div style="font-weight: 600; font-size: 0.9rem; color: #a1a1aa; margin-top: 20px; border-bottom: 1px solid #1c1c1f; padding-bottom: 4px; margin-bottom: 6px;">
                    Student <span style="font-size: 0.75rem; color: #71717a; font-weight: 400; margin-left: 10px;">{timestamp}</span>
                </div>
                """, 
                unsafe_allow_html=True
            )
            st.markdown(content)
        else:
            time_taken = msg.get("response_time_seconds", 0.0)
            is_cache = msg.get("cache_hit", False)
            
            badge_html = ""
            if is_cache:
                badge_html = '<span class="meta-badge">Cached</span>'
            else:
                badge_html = f'<span class="meta-badge">{time_taken}s</span>'
                
            st.markdown(
                f"""
                <div style="font-weight: 600; font-size: 0.9rem; color: #ffffff; margin-top: 20px; border-bottom: 1px solid #1c1c1f; padding-bottom: 4px; margin-bottom: 6px;">
                    Assistant {badge_html} <span style="font-size: 0.75rem; color: #71717a; font-weight: 400; margin-left: 10px;">{timestamp}</span>
                </div>
                """, 
                unsafe_allow_html=True
            )
            st.markdown(content)
            
            # Prepare clean text for Web Speech TTS (removing markdown punctuation and code blocks)
            import re
            import html
            clean_text = re.sub(r'```.*?```', '[code block]', content, flags=re.DOTALL)
            clean_text = re.sub(r'[*_`#\-]', '', clean_text)
            clean_text = " ".join(clean_text.split())
            escaped_text = html.escape(clean_text)
            
            tts_controls = f"""
            <div style="margin-top: 8px; display: flex; gap: 8px;">
                <button data-speech="{escaped_text}" onclick="
                    try {{
                        window.speechSynthesis.cancel();
                        var txt = this.getAttribute('data-speech');
                        var msg = new SpeechSynthesisUtterance(txt);
                        window.speechSynthesis.speak(msg);
                    }} catch(e) {{
                        console.error('TTS Error:', e);
                    }}
                " style="background: #121214; border: 1px solid #1f1f23; color: #a1a1aa; border-radius: 4px; font-size: 0.72rem; padding: 4px 10px; cursor: pointer; transition: all 0.2s ease;"
                onmouseover="this.style.color='#ffffff'; this.style.borderColor='#3f3f46';"
                onmouseout="this.style.color='#a1a1aa'; this.style.borderColor='#1f1f23';">
                    Listen
                </button>
                <button onclick="window.speechSynthesis.cancel();" 
                style="background: #121214; border: 1px solid #1f1f23; color: #a1a1aa; border-radius: 4px; font-size: 0.72rem; padding: 4px 10px; cursor: pointer; transition: all 0.2s ease;"
                onmouseover="this.style.color='#ffffff'; this.style.borderColor='#3f3f46';"
                onmouseout="this.style.color='#a1a1aa'; this.style.borderColor='#1f1f23';">
                    Stop
                </button>
            </div>
            """
            st.markdown(tts_controls, unsafe_allow_html=True)

# ----------------- VOICE TRANSCRIPTION LOGIC -----------------

audio_file = st.session_state.get("voice_widget")
if audio_file is not None:
    # Read raw bytes to calculate hash and avoid double-processing
    audio_bytes = audio_file.read()
    audio_hash = hash(audio_bytes)
    
    if st.session_state.last_audio_hash != audio_hash:
        st.session_state.last_audio_hash = audio_hash
        
        # Check if Gemini key is available for voice transcription
        if not st.session_state.api_key:
            st.warning("Voice transcription requires a Gemini API Key. Please configure a key to use this feature.")
        # Check if the audio file is empty or just header (typically under 1000 bytes)
        elif len(audio_bytes) < 1000:
            logger.warning(f"Audio file is empty or too small: {len(audio_bytes)} bytes.")
            st.warning("The recording was empty. Please ensure your microphone is active and you speak clearly.")
            st.info("Note: Browsers block microphone access on insecure connections. Please ensure you are accessing the app using http://localhost:8501 (not your local IP address).")
        else:
            with st.spinner("🎙️ Converting speech to text..."):
                try:
                    transcription = st.session_state.client.transcribe_audio(
                        audio_bytes=audio_bytes,
                        mime_type=audio_file.type,
                        api_key=st.session_state.api_key
                    )
                    if transcription:
                        # Place transcribed speech directly in the text input box
                        st.session_state.text_widget = transcription
                        st.toast("Speech transcribed!", icon="🎙️")
                        st.rerun()
                    else:
                        logger.warning("Gemini transcription returned empty text.")
                        st.warning("Could not recognize speech. Please try speaking closer to the microphone.")
                except Exception as e:
                    logger.error(f"Speech transcription failed: {e}")
                    st.error(f"Speech transcription failed: {e}")

# ----------------- PROCESS SUBMISSION & EXECUTE QUERY -----------------

# 1. Handle Send Button Click (Must be processed before st.text_input is rendered to allow clearing text_widget)
if st.session_state.get("send_btn", False):
    entered_text = st.session_state.get("text_widget", "").strip()
    if entered_text:
        st.session_state.query_to_submit = entered_text
        st.session_state.text_widget = ""
        st.rerun()

# 2. Execute Query (Appends to history)
if st.session_state.get("query_to_submit"):
    query = st.session_state.query_to_submit
    st.session_state.query_to_submit = None # Reset state
    
    st.session_state.history_manager.add_message(
        role="user",
        content=query
    )
    st.session_state.messages = st.session_state.history_manager.messages
    st.rerun()

# ----------------- UNIFIED BOTTOM CHAT INPUT BAR -----------------

st.write("---")

# Setup input layout: Col 1 (70%): Text box | Col 2 (20%): Mic recorder | Col 3 (10%): Send button
col_text, col_mic, col_send = st.columns([7, 2, 1])

with col_text:
    query_text = st.text_input(
        "Message...",
        key="text_widget",
        label_visibility="collapsed",
        placeholder="Type a question...",
        on_change=handle_text_submit
    )

with col_mic:
    # Render native mic recorder (removes separate tab, integrated next to input)
    audio_file = st.audio_input(
        "Record voice query",
        key="voice_widget",
        label_visibility="collapsed"
    )

with col_send:
    send_clicked = st.button("Send", key="send_btn", use_container_width=True, type="primary")



# Generate Assistant response if last message is from Student
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    last_query = st.session_state.messages[-1]["content"]
    
    cached_response = st.session_state.cache.get(last_query)
    
    if cached_response:
        st.session_state.history_manager.add_message(
            role="assistant",
            content=cached_response,
            cache_hit=True,
            response_time=0.0
        )
        st.session_state.messages = st.session_state.history_manager.messages
        st.rerun()
    else:
        with st.spinner("thinking..."):
            start_time = time.time()
            try:
                response = st.session_state.client.generate_response(
                    prompt=last_query,
                    history=st.session_state.messages[:-1],
                    api_key=st.session_state.api_key
                )
                
                response_time = time.time() - start_time
                st.session_state.cache.set(last_query, response)
                
                st.session_state.history_manager.add_message(
                    role="assistant",
                    content=response,
                    cache_hit=False,
                    response_time=response_time
                )
                st.session_state.messages = st.session_state.history_manager.messages
                st.rerun()
                
            except Exception as e:
                response_time = time.time() - start_time
                error_msg = f"Error generating response: {str(e)}"
                
                st.session_state.history_manager.add_message(
                    role="assistant",
                    content=error_msg,
                    cache_hit=False,
                    response_time=response_time
                )
                st.session_state.messages = st.session_state.history_manager.messages
                st.rerun()
