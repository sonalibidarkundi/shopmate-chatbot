"""Conversation Memory - Multi-turn conversation management."""
from typing import List, Dict, Any, Optional
from loguru import logger
from app.config import MAX_HISTORY_LENGTH
import json
from datetime import datetime


class ConversationMemory:
    """Manages conversation history and context for multi-turn conversations."""
    
    def __init__(self, max_length: Optional[int] = None):
        """Initialize conversation memory.
        
        Args:
            max_length: Maximum number of message pairs to keep in history
        """
        self.max_length = max_length or MAX_HISTORY_LENGTH
        self.messages: List[Dict[str, Any]] = []
        self.session_id: Optional[str] = None
        self.created_at = datetime.now()
        self.metadata: Dict[str, Any] = {}
        
        logger.info(f"ConversationMemory initialized with max_length: {self.max_length}")
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Add a message to the conversation history.
        
        Args:
            role: Role of the message sender ('user' or 'assistant')
            content: The message content
            metadata: Optional metadata for the message
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.messages.append(message)
        
        # Trim history if it exceeds max length
        if len(self.messages) > self.max_length * 2:  # *2 because each turn has user + assistant
            self.messages = self.messages[-(self.max_length * 2):]
        
        logger.debug(f"Added {role} message. Total messages: {len(self.messages)}")
    
    def add_user_message(self, content: str) -> None:
        """Add a user message to the conversation.
        
        Args:
            content: The user's message content
        """
        self.add_message("user", content)
    
    def add_assistant_message(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Add an assistant message to the conversation.
        
        Args:
            content: The assistant's message content
            metadata: Optional metadata (like token usage)
        """
        self.add_message("assistant", content, metadata)
    
    def get_history(self, include_metadata: bool = False) -> List[Dict[str, Any]]:
        """Get the conversation history.
        
        Args:
            include_metadata: Whether to include message metadata
            
        Returns:
            List of message dictionaries
        """
        if include_metadata:
            return self.messages.copy()
        
        # Return simplified history without metadata
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.messages
        ]
    
    def get_recent_messages(self, num_turns: int = 5) -> List[Dict[str, Any]]:
        """Get the most recent messages.
        
        Args:
            num_turns: Number of conversation turns to retrieve
            
        Returns:
            List of recent messages
        """
        num_messages = num_turns * 2
        return self.get_history()[-num_messages:]
    
    def get_gemini_history(self) -> List[Dict[str, Any]]:
        """Get history formatted for Gemini API.
        
        Returns:
            List of messages in Gemini format
        """
        gemini_history = []
        
        for msg in self.messages:
            role = "user" if msg["role"] == "user" else "model"
            gemini_history.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })
        
        return gemini_history
    
    def clear(self) -> None:
        """Clear the conversation history."""
        self.messages = []
        logger.info("Conversation history cleared")
    
    def set_session_id(self, session_id: str) -> None:
        """Set the session ID.
        
        Args:
            session_id: The session identifier
        """
        self.session_id = session_id
        logger.info(f"Session ID set: {session_id}")
    
    def get_session_id(self) -> Optional[str]:
        """Get the current session ID.
        
        Returns:
            The session ID or None
        """
        return self.session_id
    
    def set_metadata(self, key: str, value: Any) -> None:
        """Set session metadata.
        
        Args:
            key: Metadata key
            value: Metadata value
        """
        self.metadata[key] = value
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get session metadata.
        
        Args:
            key: Metadata key
            default: Default value if key not found
            
        Returns:
            The metadata value or default
        """
        return self.metadata.get(key, default)
    
    def save_to_file(self, filepath: str) -> None:
        """Save conversation history to a file.
        
        Args:
            filepath: Path to save the file
        """
        data = {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "messages": self.messages,
            "metadata": self.metadata
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Conversation saved to {filepath}")
    
    def load_from_file(self, filepath: str) -> None:
        """Load conversation history from a file.
        
        Args:
            filepath: Path to the file to load
        """
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        self.session_id = data.get("session_id")
        self.created_at = datetime.fromisoformat(data["created_at"])
        self.messages = data["messages"]
        self.metadata = data["metadata"]
        
        logger.info(f"Conversation loaded from {filepath}")
    
    def get_context_summary(self) -> str:
        """Get a summary of the conversation context.
        
        Returns:
            String summary of the conversation
        """
        if not self.messages:
            return "No conversation history"
        
        user_messages = [m["content"] for m in self.messages if m["role"] == "user"]
        assistant_messages = [m["content"] for m in self.messages if m["role"] == "assistant"]
        
        summary = f"Conversation with {len(user_messages)} user messages and {len(assistant_messages)} assistant messages"
        
        if user_messages:
            summary += f"\nLast user query: {user_messages[-1][:100]}..."
        
        return summary
    
    def __len__(self) -> int:
        """Get the number of messages in history.
        
        Returns:
            Number of messages
        """
        return len(self.messages)
