"""Prompt Manager for E-commerce Chatbot - Advanced Prompt Engineering."""
from typing import Optional, Dict, Any, List
from loguru import logger
from app.config import ECOMMERCE_SYSTEM_PROMPT, MAX_HISTORY_LENGTH


class PromptManager:
    """Manages prompts for the E-commerce Chatbot."""
    
    def __init__(self, system_prompt: Optional[str] = None):
        """Initialize the prompt manager.
        
        Args:
            system_prompt: Custom system prompt. If not provided, uses default.
        """
        self.system_prompt = system_prompt or ECOMMERCE_SYSTEM_PROMPT
        logger.info("PromptManager initialized with default e-commerce system prompt")
    
    def get_system_prompt(self) -> str:
        """Get the current system prompt.
        
        Returns:
            The system prompt string
        """
        return self.system_prompt
    
    def update_system_prompt(self, new_prompt: str) -> None:
        """Update the system prompt.
        
        Args:
            new_prompt: New system prompt to use
        """
        self.system_prompt = new_prompt
        logger.info("System prompt updated")
    
    def get_contextual_prompt(self, user_query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate a contextual prompt based on user query and context.
        
        Args:
            user_query: The user's input query
            context: Optional context information (user preferences, cart, etc.)
            
        Returns:
            Formatted prompt string
        """
        prompt = self.system_prompt
        
        # Add context if provided
        if context:
            if "user_preferences" in context:
                prompt += f"\n\nUser Preferences: {context['user_preferences']}"
            if "cart_items" in context and context["cart_items"]:
                prompt += f"\n\nCurrent Cart: {', '.join(context['cart_items'])}"
            if "browsing_history" in context:
                prompt += f"\n\nRecently Viewed: {', '.join(context['browsing_history'][-5:])}"
        
        prompt += f"\n\nUser Query: {user_query}"
        
        return prompt
    
    def build_conversation_history(
        self,
        messages: List[Dict[str, str]],
        include_system: bool = True
    ) -> List[Dict[str, Any]]:
        """Build conversation history for Gemini API.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            include_system: Whether to include system prompt in history
            
        Returns:
            List of formatted message dictionaries
        """
        history = []
        
        if include_system:
            history.append({
                "role": "user",
                "parts": [{"text": self.system_prompt}]
            })
            history.append({
                "role": "model",
                "parts": [{"text": "Hello! I'm ShopMate, your personal E-commerce Shopping Assistant. How can I help you today?"}]
            })
        
        # Add conversation messages
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            # Skip system messages in history
            if role == "system":
                continue
            
            # Map role to Gemini format
            gemini_role = "user" if role == "user" else "model"
            
            history.append({
                "role": gemini_role,
                "parts": [{"text": content}]
            })
        
        return history
    
    def create_product_query_prompt(self, query_type: str, **kwargs) -> str:
        """Create specialized prompts for different query types.
        
        Args:
            query_type: Type of query (recommendation, comparison, etc.)
            **kwargs: Additional parameters for the prompt
            
        Returns:
            Formatted prompt string
        """
        prompts = {
            "recommendation": f"""Based on the following user preferences:
- Budget: {kwargs.get('budget', 'Not specified')}
- Category: {kwargs.get('category', 'Any')}
- Features: {kwargs.get('features', 'Not specified')}
- Brand: {kwargs.get('brand', 'Any')}

Please recommend suitable products.""",
            
            "comparison": f"""Compare the following products:
{kwargs.get('products', [])}

Provide a detailed comparison including:
- Price
- Features
- Pros and Cons
- Which customer each would suit""",
            
            "troubleshooting": f"""Help troubleshoot the following issue:
{kwargs.get('issue', '')}

Provide step-by-step solutions.""",
            
            "order_status": f"""Help the customer with their order:
Order ID: {kwargs.get('order_id', 'Not provided')}
Customer Query: {kwargs.get('query', '')}"""
        }
        
        return prompts.get(query_type, "")
    
    def get_fallback_message(self, error_type: str) -> str:
        """Get fallback messages for different error types.
        
        Args:
            error_type: Type of error that occurred
            
        Returns:
            Fallback message string
        """
        fallbacks = {
            "api_error": "I apologize, but I'm having trouble connecting to my brain right now. Please try again in a moment, or feel free to rephrase your question.",
            "rate_limit": "I seem to be a bit busy at the moment. Please wait a moment before trying again.",
            "invalid_input": "I'm not quite sure I understood that. Could you please rephrase your question?",
            "timeout": "I'm taking a bit long to think. Let me try again with a simpler approach.",
        }
        
        return fallbacks.get(error_type, "I apologize, but something unexpected happened. Please try again.")
