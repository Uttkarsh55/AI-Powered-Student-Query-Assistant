import logging
# pyrefly: ignore [missing-import]
import google.generativeai as genai
# pyrefly: ignore [missing-import]
from google.api_core import exceptions
from src.config import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self, api_key: str = ""):
        # Split key by comma to support multi-key rotation
        self.api_keys = [k.strip() for k in api_key.split(",") if k.strip()]
        self.current_key_index = 0
        self.model_name = "gemini-2.5-flash"  # Highly responsive model, optimal for general queries
        
        # Load Ollama configurations from config
        from src.config import OLLAMA_MODEL, OLLAMA_API_BASE
        self.ollama_model = OLLAMA_MODEL
        self.ollama_api_base = OLLAMA_API_BASE.rstrip("/")

    def _configure_client(self, api_key: str):
        """Configure the google-generativeai package with the API key."""
        if not api_key:
            raise ValueError("Gemini API key is not configured. Please set it in your environment or paste it in the sidebar.")
        genai.configure(api_key=api_key)

    def _execute_with_rotation(self, api_key_override: str, api_func, *args, **kwargs):
        """
        Executes a Gemini API function with key rotation.
        If a key fails, it tries the next key in the list.
        """
        if api_key_override:
            keys_to_try = [k.strip() for k in api_key_override.split(",") if k.strip()]
        else:
            keys_to_try = self.api_keys
        
        if not keys_to_try:
            raise ValueError("No Gemini API key is configured. Please check your .env file.")

        last_exception = None
        for attempt in range(len(keys_to_try)):
            # Calculate the current index to try, looping through keys
            idx = (self.current_key_index + attempt) % len(keys_to_try)
            current_key = keys_to_try[idx]
            
            try:
                self._configure_client(current_key)
                logger.info(f"Attempting API call using key index {idx}...")
                
                # Execute the API function
                result = api_func()
                
                # If successful, save this index as our primary key index
                if not api_key_override:
                    self.current_key_index = idx
                return result
                
            except exceptions.InvalidArgument as e:
                logger.warning(f"Key index {idx} failed with invalid argument: {e}. Trying next key...")
                last_exception = e
            except exceptions.ResourceExhausted as e:
                logger.warning(f"Key index {idx} failed with quota exhaustion (429): {e}. Trying next key...")
                last_exception = e
            except exceptions.GoogleAPICallError as e:
                logger.warning(f"Key index {idx} failed with API call error: {e}. Trying next key...")
                last_exception = e
            except Exception as e:
                # Handle connection errors specifically
                if "connection" in str(e).lower() or "offline" in str(e).lower() or "dns" in str(e).lower():
                    raise ConnectionError("Failed to connect to the Gemini API. Please check your internet connection and try again.") from e
                logger.warning(f"Key index {idx} failed with unexpected error: {e}. Trying next key...")
                last_exception = e

        # If all keys failed, raise the corresponding exception formatted cleanly
        if isinstance(last_exception, exceptions.InvalidArgument):
            raise ValueError("The provided Gemini API Key is invalid. Please double-check your key and try again.") from last_exception
        elif isinstance(last_exception, exceptions.ResourceExhausted):
            raise RuntimeError("API quota limits reached. Please wait a moment before trying again or use a different key.") from last_exception
        elif isinstance(last_exception, exceptions.GoogleAPICallError):
            raise RuntimeError(f"An API error occurred: {last_exception.message}") from last_exception
        elif last_exception is not None:
            raise last_exception
        else:
            raise ValueError("No Gemini API key is configured. Please check your .env file.")

    def is_ollama_available(self) -> bool:
        """Check if Ollama is installed and running locally, and the model is configured."""
        if not self.ollama_model:
            return False
        try:
            import requests
            response = requests.get(f"{self.ollama_api_base}/api/tags", timeout=1.0)
            return response.status_code == 200
        except Exception:
            return False

    def generate_ollama_response(self, prompt: str, history: list) -> str:
        """Sends the query to local Ollama service along with conversation history."""
        import requests
        
        # Format conversation history for Ollama's chat API structure
        truncated_history = history[-6:] if len(history) > 6 else history
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
        for msg in truncated_history:
            role = "user" if msg["role"] == "user" else "assistant"
            messages.append({
                "role": role,
                "content": msg["content"]
            })
            
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        payload = {
            "model": self.ollama_model,
            "messages": messages,
            "stream": False
        }
        
        try:
            response = requests.post(
                f"{self.ollama_api_base}/api/chat",
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API request failed: {e}")
            raise RuntimeError(f"Ollama request failed: {e}")

    def generate_response(self, prompt: str, history: list, api_key: str = "") -> str:
        """
        Sends the query to Gemini along with truncated conversation history.
        Falls back to Ollama if no Gemini API key is available and Ollama is present.
        """
        # Determine if we have any Gemini keys to try
        keys_to_try = [k.strip() for k in api_key.split(",") if k.strip()] if api_key else self.api_keys
        
        if not keys_to_try:
            if self.is_ollama_available():
                logger.info(f"No Gemini API keys available. Falling back to local Ollama (Model: {self.ollama_model})...")
                return self.generate_ollama_response(prompt, history)
            else:
                raise ValueError("No Gemini API key configured and local Ollama is not available.")

        # Format the conversation history for Gemini's API structure.
        # Strategy B: Keep only the last 6 messages (3 turns) to conserve tokens (TPM)
        truncated_history = history[-6:] if len(history) > 6 else history
        
        contents = []
        for msg in truncated_history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append({
                "role": role,
                "parts": [msg["content"]]
            })
        
        # Append the current prompt
        contents.append({
            "role": "user",
            "parts": [prompt]
        })

        # Define API function
        def run_generation():
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=SYSTEM_PROMPT
            )
            response = model.generate_content(contents)
            if response and response.text:
                return response.text
            else:
                return "The model did not return any text. Please try rephrasing your question."

        # Execute using our key rotation wrapper
        return self._execute_with_rotation(api_key, run_generation)

    def transcribe_audio(self, audio_bytes: bytes, mime_type: str, api_key: str = "") -> str:
        """Transcribe audio bytes to text using Gemini."""
        clean_mime = mime_type.split(";")[0].strip()
        
        def run_transcription():
            logger.info(f"Transcribing audio: {len(audio_bytes)} bytes, MIME: {clean_mime} (original: {mime_type})")
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content([
                "Transcribe the spoken words in this audio file to clear text. "
                "Output only the transcription. Do not add explanations, comments, or summaries.",
                {
                    "mime_type": clean_mime,
                    "data": audio_bytes
                }
            ])
            transcription = response.text.strip() if response and response.text else ""
            logger.info(f"Gemini API transcription response: '{transcription}'")
            return transcription

        return self._execute_with_rotation(api_key, run_transcription)

    def validate_api_key(self, api_key: str) -> bool:
        """Utility to check if an API key is valid by sending a tiny test request."""
        if not api_key:
            return False
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content("test key validation, reply with 'ok'")
            return response is not None
        except Exception as e:
            logger.debug(f"API key validation failed: {e}")
            return False
