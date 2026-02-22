"""Chat Service - Orchestration layer for the E-commerce Chatbot."""
from typing import Optional, Dict, Any, List
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)

from src.gemini_client import GeminiClient, GeminiAPIError
from src.prompt_manager import PromptManager
from src.conversation_memory import ConversationMemory
from app.config import validate_config


class ChatService:
    """Main service for handling chat interactions."""
    
    def __init__(self):
        """Initialize the chat service with all required components."""
        # Validate configuration
        try:
            validate_config()
        except ValueError as e:
            logger.error(f"Configuration validation failed: {e}")
            raise
        
        # Initialize components
        self.gemini_client = GeminiClient()
        self.prompt_manager = PromptManager()
        self.conversation_memory = ConversationMemory()
        
        logger.info("ChatService initialized successfully")
    
    def send_message(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]] = None,
        auto_retry: bool = True
    ) -> Dict[str, Any]:
        """Send a message and get a response.
        
        Args:
            user_message: The user's input message
            context: Optional context information
            auto_retry: Whether to automatically retry on rate limit (default: True)
            
        Returns:
            Dictionary containing response and metadata
        """
        try:
            logger.info(f"Processing user message: {user_message[:50]}...")
            
            # Get conversation history for context (BEFORE adding the new message)
            history = self.conversation_memory.get_gemini_history()
            
            # Get system prompt
            system_prompt = self.prompt_manager.get_system_prompt()
            
            # Generate response using Gemini (this adds the user message internally)
            response = self.gemini_client.generate_chat_response(
                history=history,
                user_message=user_message,
                system_instruction=system_prompt
            )
            
            # Add user message to memory after generating response
            self.conversation_memory.add_user_message(user_message)
            
            # Add assistant response to memory
            self.conversation_memory.add_assistant_message(
                response,
                metadata={"user_message_length": len(user_message)}
            )
            
            logger.info("Response generated successfully")
            
            return {
                "success": True,
                "response": response,
                "error": None,
                "rate_limited": False
            }
            
        except GeminiAPIError as e:
            error_str = str(e)
            is_rate_limit = "rate limit" in error_str.lower() or "429" in error_str
            
            logger.error(f"Gemini API error: {e}")
            
            if is_rate_limit:
                # Extract wait time from error message if available
                wait_time = self._extract_wait_time(error_str)
                error_message = (
                    f"Rate limit exceeded. {wait_time}"
                    if wait_time else 
                    "Rate limit exceeded. Please wait a moment before trying again, or use the retry button."
                )
            else:
                error_message = self.prompt_manager.get_fallback_message("api_error")
            
            return {
                "success": False,
                "response": error_message,
                "error": error_str,
                "rate_limited": is_rate_limit,
                "suggested_wait_time": self._extract_wait_time(error_str)
            }
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            error_message = self.prompt_manager.get_fallback_message("api_error")
            
            return {
                "success": False,
                "response": error_message,
                "error": str(e),
                "rate_limited": False
            }
    
    def _extract_wait_time(self, error_message: str) -> str:
        """Extract wait time suggestion from error message.
        
        Args:
            error_message: The error message string
            
        Returns:
            Formatted wait time string or empty string
        """
        import re
        # Look for patterns like "wait X seconds" or "X seconds"
        match = re.search(r'wait (\d+) seconds', error_message, re.IGNORECASE)
        if match:
            seconds = int(match.group(1))
            if seconds >= 60:
                minutes = seconds // 60
                remaining_secs = seconds % 60
                if remaining_secs > 0:
                    return f"Please wait about {minutes} minute(s) and {remaining_secs} seconds before trying again."
                return f"Please wait about {minutes} minute(s) before trying again."
            return f"Please wait {seconds} seconds before trying again."
        return ""
    
    def retry_message(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Manually retry sending a message after rate limit.
        
        Args:
            user_message: The user's input message to retry
            context: Optional context information
            
        Returns:
            Dictionary containing response and metadata
        """
        logger.info(f"Retrying message: {user_message[:50]}...")
        return self.send_message(user_message, context, auto_retry=True)
    
    def reset_conversation(self) -> None:
        """Reset the conversation history."""
        self.conversation_memory.clear()
        logger.info("Conversation reset")
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the full conversation history.
        
        Returns:
            List of messages in the conversation
        """
        return self.conversation_memory.get_history(include_metadata=True)
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation.
        
        Returns:
            Conversation summary string
        """
        return self.conversation_memory.get_context_summary()
    
    def set_session_context(self, context: Dict[str, Any]) -> None:
        """Set context information for the session.
        
        Args:
            context: Context information to store
        """
        for key, value in context.items():
            self.conversation_memory.set_metadata(key, value)
        
        logger.info(f"Session context updated: {list(context.keys())}")
    
    def get_session_context(self) -> Dict[str, Any]:
        """Get the current session context.
        
        Returns:
            Dictionary of session context
        """
        return self.conversation_memory.metadata.copy()
    
    def update_system_prompt(self, new_prompt: str) -> None:
        """Update the system prompt.
        
        Args:
            new_prompt: New system prompt to use
        """
        self.prompt_manager.update_system_prompt(new_prompt)
        logger.info("System prompt updated via chat service")
    
    def create_specialized_query(
        self,
        query_type: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Create a specialized query (recommendation, comparison, etc.).
        
        Args:
            query_type: Type of specialized query
            **kwargs: Parameters for the query
            
        Returns:
            Response dictionary
        """
        specialized_prompt = self.prompt_manager.create_product_query_prompt(
            query_type, **kwargs
        )
        
        return self.send_message(specialized_prompt)
