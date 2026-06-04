import os
import json
import uuid
import logging
from datetime import datetime
from src.config import BASE_DIR, LOG_DIR

logger = logging.getLogger(__name__)

class HistoryManager:
    def __init__(self, log_dir=None):
        if log_dir is None:
            self.log_dir = os.path.join(BASE_DIR, LOG_DIR)
        else:
            self.log_dir = log_dir
            
        os.makedirs(self.log_dir, exist_ok=True)
        self.session_id = str(uuid.uuid4())
        self.start_time = datetime.now().isoformat()
        self.messages = []
        self.metadata = {
            "session_id": self.session_id,
            "start_time": self.start_time,
            "last_updated": self.start_time,
            "messages": []
        }

    def start_new_session(self):
        """Reset internal memory and create a new session ID."""
        self.session_id = str(uuid.uuid4())
        self.start_time = datetime.now().isoformat()
        self.messages = []
        self.metadata = {
            "session_id": self.session_id,
            "start_time": self.start_time,
            "last_updated": self.start_time,
            "messages": []
        }
        logger.info(f"Started new chat session: {self.session_id}")
        return self.session_id

    def add_message(self, role: str, content: str, content_type: str = "text", cache_hit: bool = False, response_time: float = 0.0):
        """Append a message to the active session list and immediately update log files."""
        timestamp = datetime.now().isoformat()
        
        msg_obj = {
            "role": role,
            "content": content,
            "content_type": content_type,
            "timestamp": timestamp
        }
        
        # Add metadata fields only applicable to assistant responses
        if role == "assistant":
            msg_obj["cache_hit"] = cache_hit
            msg_obj["response_time_seconds"] = round(response_time, 2)
            
        self.messages.append(msg_obj)
        self.metadata["messages"] = self.messages
        self.metadata["last_updated"] = timestamp
        
        self.save_session()

    def save_session(self):
        """Write the active session's conversation log to a JSON file."""
        filename = f"chat_session_{self.session_id}.json"
        filepath = os.path.join(self.log_dir, filename)
        
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.metadata, f, indent=4, ensure_ascii=False)
        except IOError as e:
            logger.error(f"Failed to write log file {filepath}: {e}")

    def list_past_sessions(self) -> list:
        """Scan logs directory and list metadata of all previous sessions ordered by last_updated desc."""
        sessions = []
        if not os.path.exists(self.log_dir):
            return sessions

        for filename in os.listdir(self.log_dir):
            if filename.startswith("chat_session_") and filename.endswith(".json"):
                filepath = os.path.join(self.log_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        # We extract summary info
                        messages = data.get("messages", [])
                        preview = "Empty Conversation"
                        if messages:
                            # Use the first user message as a title preview
                            user_msgs = [m for m in messages if m.get("role") == "user"]
                            if user_msgs:
                                preview = user_msgs[0].get("content", "")
                                # Truncate if long
                                if len(preview) > 40:
                                    preview = preview[:40] + "..."
                        
                        sessions.append({
                            "session_id": data.get("session_id"),
                            "filepath": filepath,
                            "start_time": data.get("start_time"),
                            "last_updated": data.get("last_updated"),
                            "preview": preview,
                            "message_count": len(messages)
                        })
                except (json.JSONDecodeError, IOError) as e:
                    logger.warning(f"Error parsing log file {filename}: {e}")
                    
        # Sort by last updated timestamp descending
        sessions.sort(key=lambda s: s["last_updated"], reverse=True)
        return sessions

    def load_session(self, session_id: str) -> bool:
        """Load an existing session file into the active instance. Returns True if successful."""
        filename = f"chat_session_{session_id}.json"
        filepath = os.path.join(self.log_dir, filename)
        
        if not os.path.exists(filepath):
            logger.warning(f"Attempted to load nonexistent session file: {filepath}")
            return False
            
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.session_id = data.get("session_id", session_id)
                self.start_time = data.get("start_time", datetime.now().isoformat())
                self.messages = data.get("messages", [])
                self.metadata = data
                logger.info(f"Loaded past chat session: {self.session_id}")
                return True
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading log file {filepath}: {e}")
            return False
            
    def delete_session(self, session_id: str) -> bool:
        """Delete a saved session log file. Returns True if successful."""
        filename = f"chat_session_{session_id}.json"
        filepath = os.path.join(self.log_dir, filename)
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                logger.info(f"Deleted chat session: {session_id}")
                return True
            except OSError as e:
                logger.error(f"Failed to delete session file {filepath}: {e}")
                return False
        return False
