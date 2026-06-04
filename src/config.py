import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Constants
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
CACHE_DB = os.getenv("CACHE_DB", "cache.db")
LOG_DIR = os.getenv("LOG_DIR", "logs")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")


# Ensure logs directory exists
os.makedirs(os.path.join(BASE_DIR, LOG_DIR), exist_ok=True)

SYSTEM_PROMPT = """You are a highly supportive, knowledgeable, and empathetic AI Assistant specialized in helping students. 
Your goal is to assist students ONLY with queries related to the following four topics:
1. **Programming**
2. **AI/ML**
3. **Career Guidance**
4. **Interview Preparation**

Strict Constraint:
If a student asks a question about any topic other than these four or their related educational subdomains, or if the question is not related to study and learning in these fields (e.g. cooking, sports, pop culture, music, general history, non-study banter, etc.), you MUST respond exactly with the following text:
"I am here to assist you for your Study related queries can you please ask a question from that?"

Do not provide any greeting, explanation, or response to the unrelated topic under any circumstance. Only output that exact sentence.
"""

# Custom CSS for Minimalist Flow Layout with Modern Sans and Smooth Transitions
CUSTOM_CSS = """
<style>
    /* Google Fonts Import: Modern Sans (Plus Jakarta Sans & Inter) */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* Global reset to Modern Sans font and clean dark monochrome background */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
        background-color: #09090b !important;
        color: #e4e4e7 !important;
    }

    /* Headings styling - Modern Sans */
    h1, h2, h3, h4, .modern-header {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
        color: #ffffff !important;
        background: none !important;
        -webkit-text-fill-color: initial !important;
        -webkit-background-clip: initial !important;
    }

    /* Flow Layout: Natural spacing, responsive width, balanced padding */
    .block-container {
        max-width: 100% !important;
        padding-left: 5% !important;
        padding-right: 5% !important;
        padding-top: 2.5rem !important;
        padding-bottom: 7rem !important;
    }

    /* Sidebar customization (ChatGPT style sidebar) with smooth transitions */
    section[data-testid="stSidebar"] {
        background-color: #121214 !important;
        border-right: 1px solid #1f1f23;
        width: 280px !important;
        transition: all 0.3s ease;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #a1a1aa;
    }

    /* Sidebar buttons styling with smooth transitions */
    section[data-testid="stSidebar"] button {
        background-color: transparent !important;
        color: #e4e4e7 !important;
        border: 1px solid #1f1f23 !important;
        border-radius: 6px !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        text-align: left !important;
        justify-content: flex-start !important;
        font-size: 0.9rem !important;
        padding: 8px 12px !important;
    }
    section[data-testid="stSidebar"] button:hover {
        background-color: #1f1f23 !important;
        border-color: #2d2d34 !important;
        color: #ffffff !important;
    }

    /* Minimalist prompt template cards with smooth scaling transitions */
    .suggestion-card {
        background: #121214;
        border: 1px solid #1f1f23;
        border-radius: 8px;
        padding: 14px;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: pointer;
        margin-bottom: 8px;
        height: 100%;
    }
    .suggestion-card:hover {
        background: #18181b;
        border-color: #3f3f46;
        transform: translateY(-1px);
    }
    .suggestion-card h4 {
        margin: 0 0 4px 0;
        color: #ffffff;
        font-size: 0.95rem;
        font-weight: 600;
        letter-spacing: -0.01em;
    }
    .suggestion-card p {
        margin: 0;
        color: #a1a1aa;
        font-size: 0.82rem;
        line-height: 1.4;
    }

    /* Chat bubble container styles (Minimalist flow format) */
    .chat-bubble {
        padding: 6px 0;
        margin-bottom: 20px;
        line-height: 1.6;
        font-size: 0.95rem;
        width: 100%;
        clear: both;
        transition: opacity 0.3s ease;
    }

    .message-container {
        display: flex;
        flex-direction: column;
        padding: 16px 0;
        border-bottom: 1px solid #1c1c1f;
        transition: all 0.2s ease;
    }

    /* Author headers */
    .message-author {
        font-weight: 600;
        font-size: 0.9rem;
        color: #ffffff;
        margin-bottom: 6px;
    }
    
    .message-body {
        color: #e4e4e7;
    }
    
    .message-meta {
        font-size: 0.72rem;
        color: #71717a;
        margin-top: 4px;
    }

    /* Metadata Badges */
    .meta-badge {
        font-size: 0.68rem;
        background-color: #18181b;
        color: #a1a1aa;
        padding: 1px 5px;
        border-radius: 4px;
        border: 1px solid #27272a;
        margin-left: 6px;
        display: inline-block;
        transition: all 0.2s ease;
    }

    /* Styling for Streamlit text area and inputs with smooth focus state transitions */
    textarea, input {
        background-color: #121214 !important;
        color: #e4e4e7 !important;
        border: 1px solid #1f1f23 !important;
        border-radius: 8px !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    textarea:focus, input:focus {
        border-color: #3f3f46 !important;
        box-shadow: 0 0 0 1px rgba(63, 63, 70, 0.5) !important;
    }

    /* Custom styles to align bottom horizontal chatbar components */
    .bottom-bar-container {
        display: flex;
        align-items: center;
        gap: 12px;
        width: 100%;
        background-color: #09090b;
        padding: 10px 0;
    }

    /* Custom smooth transition for standard Streamlit buttons */
    .stButton>button {
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        border-radius: 6px !important;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
    }

    /* Custom scrollbars */
    ::-webkit-scrollbar {
        width: 5px;
        height: 5px;
    }
    ::-webkit-scrollbar-track {
        background: #09090b;
    }
    ::-webkit-scrollbar-thumb {
        background: #1f1f23;
        border-radius: 3px;
        transition: background 0.2s ease;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #3f3f46;
    }

    /* Prominent New Chat button */
    section[data-testid="stSidebar"] div.stButton:first-child button {
        background-color: #1c1c1f !important;
        border-color: #3f3f46 !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] div.stButton:first-child button:hover {
        background-color: #27272a !important;
        border-color: #52525b !important;
    }

    /* Styled Delete Button in History Grid */
    section[data-testid="stSidebar"] div[data-testid="column"]:nth-child(2) button {
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
        color: #71717a !important;
        padding: 8px !important;
        background-color: transparent !important;
        border: 1px solid transparent !important;
        width: 100% !important;
    }
    section[data-testid="stSidebar"] div[data-testid="column"]:nth-child(2) button:hover {
        color: #f87171 !important;
        background-color: rgba(239, 68, 68, 0.08) !important;
        border-color: rgba(239, 68, 68, 0.15) !important;
    }

    /* Truncate chat history button text to a single clean line */
    section[data-testid="stSidebar"] div[data-testid="column"]:first-child button div {
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        max-width: 160px !important;
    }
</style>
"""
