# 🎓 AI-Powered Student Query Assistant

[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B.svg)](https://streamlit.io/)
[![Google Gemini API](https://img.shields.io/badge/Gemini%20API-Enabled-orange.svg)](https://aistudio.google.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A state-of-the-art, modular Python application designed to act as an on-demand, 24/7 expert academic mentor for students. Utilizing Google's advanced Gemini API, this assistant specializes in guiding students through **Programming, Artificial Intelligence & Machine Learning (AI/ML), Career Guidance, and Technical Interview Preparation**. If the Gemini API key is missing or not provided, the application seamlessly falls back to local execution using **Ollama**.

The app features a custom glassmorphism user interface, SQLite-powered caching, persistent JSON-based session logging, and Speech-to-Text transcription.

---

## 🌟 Key Features

*   **🎓 AI Mentorship across Core Domains**:
    *   **Programming**: In-depth code debugging, refactoring recommendations, syntax explanations, and algorithmic analysis.
    *   **AI/ML**: Visualizing complex concepts, mathematical intuition behind machine learning models, deep learning architecture paths, and curated learning roadmaps.
    *   **Career Guidance**: Tailored tech resume recommendations, portfolio architecture, and strategies for landing internships and full-time roles.
    *   **Interview Prep**: Structured Data Structures & Algorithms (DSA) solving strategies and mock behavioral interviews using the **STAR method** (Situation, Task, Action, Result).
*   **🎨 Premium Glassmorphism UI/UX**: Fully custom Streamlit layout implementing custom fonts (Outfit), modern dark mode aesthetics, smooth hover-card animations, customized chat bubbles, and a persistent navigation sidebar.
*   **⚡ Intelligent Response Caching**: Uses a local SQLite cache database (`cache.db`) to record API prompts and responses. Reduces redundant API consumption, avoids quota limit blocks, and delivers near-zero latency for recurrent queries.
*   **📝 Session Memory & History Logs**: Automatically logs conversation sessions in JSON format under the `logs/` directory. Allows seamless loading, renaming, reviewing, and cleaning up of past discussion logs from the interactive sidebar.
*   **🎙️ Speech-to-Text Voice Inputs**: Direct audio capture using the browser's microphone (via Streamlit's native audio input) or custom voice file uploads. Instantly transcribes voice inputs through the Gemini API for hands-free query generation.

---

## 🏗️ Project Architecture & Components

The codebase utilizes a highly modular architectural pattern to isolate concerns and ensure extensibility:

```text
AI-Powered Student Query Assistant/
├── .venv/                      # Python 3.11 Virtual Environment
├── requirements.txt            # Package dependencies
├── .env.example                # Template for environment configuration
├── .env                        # Local active environment variables (API Keys)
├── run.bat                     # Windows automatic launch script
├── app.py                      # Application entrypoint & Streamlit coordinator
└── src/                        # Modular source components
    ├── __init__.py             # Package initializer
    ├── config.py               # Custom CSS styles, theme variables, & system prompts
    ├── gemini_client.py        # Gemini API client wrapper & transcription module
    ├── history_manager.py      # Conversation log manager & persistence layer
    └── cache_manager.py        # SQLite-backed query caching layer
```

### Module Descriptions
*   **`app.py`**: Orchestrates UI presentation, session states, and handles asynchronous events (voice recording, prompt submission, prompt cache lookups).
*   **`src/config.py`**: Houses core aesthetics, including custom Google Fonts styling, glassmorphism card templates, custom chat container structures, and the system prompt instructing the Gemini model on its mentor role.
*   **`src/gemini_client.py`**: Manages communication with the Gemini API (specifically `gemini-1.5-flash` or custom configured model), structuring messages with contextual history, and handling voice audio file transcribing.
*   **`src/history_manager.py`**: Manages filesystem operations under `logs/`, serializing conversation arrays to JSON files, generating automatic session names, and reloading previous state sessions.
*   **`src/cache_manager.py`**: Manages the SQLite database, handling connection lifetimes, indexing prompt queries, and saving API results to minimize external network operations.

---

## ⚙️ Quick Start & Setup Instructions

### Prerequisites
*   **Python 3.11**
*   **Google Gemini API Key** (Get one at [Google AI Studio](https://aistudio.google.com/)) OR a local installation of [Ollama](https://ollama.com/) with a downloaded model (e.g. `llama3`, `mistral`, `phi3`).

### 1. Set Up the Directory
Clone or download the project files into your local directory. Open your terminal of choice inside the folder root:
```bash
cd "AI-Powered Student Query Assistant"
```

### 2. Configure Your Environment Variables
Duplicate the provided template to create your active configuration file:
*   **Windows (Command Prompt / PowerShell):**
    ```cmd
    copy .env.example .env
    ```
*   **macOS / Linux:**
    ```bash
    cp .env.example .env
    ```
Open the `.env` file and configure either the Gemini API key or the Ollama local fallback:
```env
# Google Gemini setup
GEMINI_API_KEY=your_gemini_api_key_here

# Ollama local fallback (Used automatically if GEMINI_API_KEY is empty)
OLLAMA_MODEL=llama3
OLLAMA_API_BASE=http://localhost:11434
```
> [!NOTE]
> * If you choose to leave the Gemini API Key blank, the application will prompt you to enter the API Key dynamically within the Streamlit sidebar during application startup.
> * If the Gemini key is blank and Ollama is configured and running, the assistant automatically switches to **Local Offline Mode** utilizing the model specified under `OLLAMA_MODEL`.

### 3. Launching the Application

#### Option A: Windows Automated Launch (Recommended)
Simply double-click the **`run.bat`** batch script. This script automatically checks for the `.venv` virtual environment, activates it, and fires up the Streamlit server.

#### Option B: Manual Setup (Multi-Platform)
1. **Create a Python 3.11 Virtual Environment:**
   ```bash
   python -m venv .venv
   ```
2. **Activate the Environment:**
   *   **Windows CMD:**
       ```cmd
       .venv\Scripts\activate.bat
       ```
   *   **PowerShell:**
       ```powershell
       .venv\Scripts\Activate.ps1
       ```
   *   **macOS / Linux Terminal:**
       ```bash
       source .venv/bin/activate
       ```
3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Streamlit Dashboard:**
   ```bash
   streamlit run app.py
   ```

---

## 💡 How to Interact with the Assistant

1.  **API Key Validation**:
    Upon launching, confirm key integration under **API Status** in the sidebar. Click **Validate Key Connection** to test the handshake with Google's endpoints.
2.  **Submitting Text Queries**:
    Use the text box at the bottom of the screen. Alternatively, select any **Quick Start Prompts** displayed on the home page (e.g. *"Write binary search in Python"*) to instantly populate the text box and submit.
3.  **Voice Interaction**:
    *   Click **Record** on the audio input component.
    *   Speak clearly, then click **Stop**.
    *   The app will automatically transcribe your speech using the Gemini API.
    *   Edit the transcribed text if necessary and click **Submit Voice Query**.
    *   > [!WARNING]
        > Voice transcription features require a configured Gemini API Key and are disabled in Ollama local offline mode.
4.  **Managing History**:
    *   Conversations are stored locally.
    *   To load a previous session, click on its name in the sidebar history viewer.
    *   Use the trash icon (**🗑️**) next to any conversation log to permanently delete it.
5.  **Caching Utilities**:
    *   The cache statistics are visible in the sidebar.
    *   To clear all cached responses and force API calls, click the **Clear Response Cache** button.
