"""Gemini API Client with error handling and logging - Using REST API."""
import requests
import json
import time
import threading
from typing import Optional, List, Dict, Any
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)

from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    TOP_P,
    TOP_K,
    MAX_RETRIES,
    INITIAL_BACKOFF_SECONDS,
    MAX_BACKOFF_SECONDS,
    BACKOFF_MULTIPLIER,
)


class GeminiAPIError(Exception):
    """Custom exception for Gemini API errors."""
    pass


class GeminiClient:
    """Client for interacting with Google Gemini GenAI API using REST."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the Gemini client.
        
        Args:
            api_key: Google Gemini API key. If not provided, uses from config.
            model: Model name to use. If not provided, uses from config.
        """
        self.api_key = api_key or GEMINI_API_KEY
        self.model_name = model or GEMINI_MODEL
        
        if not self.api_key:
            raise ValueError("API key is required. Set GEMINI_API_KEY in environment variables.")
        
        # Base URL for Gemini API (using v1beta to support systemInstruction)
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
        
        # Generation configuration
        self.generation_config = {
            "temperature": TEMPERATURE,
            "topP": TOP_P,
            "topK": TOP_K,
            "maxOutputTokens": MAX_TOKENS,
        }
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
        
        # Lock to prevent concurrent API calls
        self._api_lock = threading.Lock()
        
        logger.info(f"GeminiClient initialized with model: {self.model_name}")
    
    def _parse_retry_after(self, response: requests.Response) -> Optional[float]:
        """Parse Retry-After header from response.
        
        Args:
            response: The HTTP response object
            
        Returns:
            Retry-After value in seconds if present, None otherwise
        """
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                # Retry-After can be seconds or HTTP-date
                return float(retry_after)
            except ValueError:
                # If it's not a number, try to parse as HTTP date
                # For now, just return None and use exponential backoff
                pass
        return None
    
    def _countdown_sleep(self, seconds: float, message: str = "Retrying") -> None:
        """Sleep with countdown progress message.
        
        Args:
            seconds: Number of seconds to sleep
            message: Message to display before countdown
        """
        logger.info(f"{message} in {int(seconds)} seconds...")
        for remaining in range(int(seconds), 0, -1):
            logger.info(f"Retrying in {remaining} seconds...")
            time.sleep(1)
        # Sleep any remaining fractional seconds
        remaining_fraction = seconds - int(seconds)
        if remaining_fraction > 0:
            time.sleep(remaining_fraction)
    
    def _make_request(self, contents: List[Dict[str, Any]], system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """Make a request to the Gemini API with retry logic for rate limiting.
        
        Args:
            contents: List of content parts
            system_instruction: Optional system instruction
            
        Returns:
            API response as dictionary
            
        Raises:
            GeminiAPIError: If API call fails after all retries
        """
        # Build the request payload
        payload = {
            "contents": contents,
            "generationConfig": self.generation_config
        }
        
        # Add system instruction if provided
        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }
        
        # Log the request payload for debugging
        logger.info(f"Request payload: {json.dumps(payload, indent=2)}")
        
        # Make the API request with retry logic
        url = f"{self.base_url}?key={self.api_key}"
        
        # Exponential backoff variables
        backoff_time = INITIAL_BACKOFF_SECONDS
        last_exception = None
        
        for attempt in range(MAX_RETRIES + 1):
            try:
                logger.info(f"Making request to Gemini API with model: {self.model_name} (attempt {attempt + 1}/{MAX_RETRIES + 1})")
                
                response = self.session.post(
                    url,
                    json=payload,
                    timeout=60
                )
                
                # Log response status and details for debugging
                logger.info(f"Response status: {response.status_code}")
                
                # Check for rate limiting (429 Too Many Requests)
                if response.status_code == 429:
                    # Try to get Retry-After header first
                    retry_after = self._parse_retry_after(response)
                    if retry_after is None:
                        retry_after = backoff_time
                    
                    if attempt < MAX_RETRIES:
                        wait_time = int(min(retry_after, MAX_BACKOFF_SECONDS))
                        logger.warning(f"Rate limit exceeded (429). Server suggests waiting {retry_after} seconds. Retrying in {wait_time} seconds...")
                        self._countdown_sleep(wait_time, "Rate limited - waiting before retry")
                        # Exponential backoff for next attempt (use larger of retry-after or calculated backoff)
                        backoff_time = min(max(retry_after, backoff_time) * BACKOFF_MULTIPLIER, MAX_BACKOFF_SECONDS)
                        continue
                    else:
                        wait_time = int(min(retry_after, MAX_BACKOFF_SECONDS))
                        logger.error(f"Rate limit exceeded after {MAX_RETRIES + 1} attempts. Suggested wait time: {wait_time} seconds")
                        raise GeminiAPIError(f"Rate limit exceeded after {MAX_RETRIES + 1} attempts. Please wait {wait_time} seconds before trying again. You can also try reducing request frequency.")
                
                if response.status_code != 200:
                    logger.error(f"Response body: {response.text}")
                
                # Check for HTTP errors
                response.raise_for_status()
                
                # Parse response
                result = response.json()
                
                # Check for API errors in response
                if "error" in result:
                    error_msg = result["error"].get("message", "Unknown API error")
                    # Check if it's a rate limit error in the response body
                    if "rate limit" in error_msg.lower():
                        if attempt < MAX_RETRIES:
                            logger.warning(f"Rate limit in response: {error_msg}. Retrying in {int(backoff_time)} seconds...")
                            self._countdown_sleep(backoff_time, "Rate limited - waiting before retry")
                            backoff_time = min(backoff_time * BACKOFF_MULTIPLIER, MAX_BACKOFF_SECONDS)
                            continue
                        else:
                            raise GeminiAPIError(f"Rate limit exceeded after {MAX_RETRIES + 1} attempts: {error_msg}. Please wait before making more requests.")
                    raise GeminiAPIError(f"API Error: {error_msg}")
                
                return result
                
            except requests.exceptions.Timeout:
                logger.error("Request timed out")
                if attempt < MAX_RETRIES:
                    logger.warning(f"Request timed out. Retrying in {int(backoff_time)} seconds...")
                    self._countdown_sleep(backoff_time, "Timeout - waiting before retry")
                    backoff_time = min(backoff_time * BACKOFF_MULTIPLIER, MAX_BACKOFF_SECONDS)
                    continue
                raise GeminiAPIError("Request timed out. Please try again.")
            except requests.exceptions.HTTPError as e:
                # Handle HTTP errors with retry for 429
                if e.response.status_code == 429 and attempt < MAX_RETRIES:
                    retry_after = self._parse_retry_after(e.response)
                    if retry_after is None:
                        retry_after = backoff_time
                    wait_time = int(min(retry_after, MAX_BACKOFF_SECONDS))
                    logger.warning(f"HTTP 429 error. Server suggests waiting {retry_after} seconds. Retrying in {wait_time} seconds...")
                    self._countdown_sleep(wait_time, "Rate limited - waiting before retry")
                    backoff_time = min(max(retry_after, backoff_time) * BACKOFF_MULTIPLIER, MAX_BACKOFF_SECONDS)
                    continue
                logger.error(f"Request failed: {str(e)}")
                last_exception = GeminiAPIError(f"Request failed: {str(e)}")
                break
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed: {str(e)}")
                last_exception = GeminiAPIError(f"Request failed: {str(e)}")
                break
            except GeminiAPIError:
                raise
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                last_exception = GeminiAPIError(f"Unexpected error: {str(e)}")
                break
        
        # If we exited the loop with an exception, raise it
        if last_exception:
            raise last_exception
        
        # Fallback - should not reach here but just in case
        raise GeminiAPIError("Failed to make request after all retries")
    
    def generate_content(
        self,
        contents: List[Dict[str, Any]],
        system_instruction: Optional[str] = None
    ) -> str:
        """Generate content using Gemini API.
        
        Args:
            contents: List of content parts (user messages, images, etc.)
            system_instruction: Optional system instruction to guide the model
            
        Returns:
            Generated text response
            
        Raises:
            GeminiAPIError: If API call fails
        """
        try:
            logger.info(f"Generating content with model: {self.model_name}")
            
            result = self._make_request(contents, system_instruction)
            
            # Extract the generated text
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    parts = candidate["content"]["parts"]
                    if len(parts) > 0:
                        text = parts[0].get("text", "")
                        logger.info(f"Content generated successfully")
                        return text
            
            return "No response generated"
            
        except GeminiAPIError:
            raise
        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            raise GeminiAPIError(f"Failed to generate content: {str(e)}")
    
    def generate_chat_response(
        self,
        history: List[Dict[str, Any]],
        user_message: str,
        system_instruction: Optional[str] = None
    ) -> str:
        """Generate a response for a chat conversation.
        
        Args:
            history: List of previous conversation messages
            user_message: Current user message
            system_instruction: Optional system instruction
            
        Returns:
            Generated response text
        """
        try:
            # Build the conversation context with history
            contents = history.copy() if history else []
            
            # Add the current user message
            contents.append({
                "role": "user",
                "parts": [{"text": user_message}]
            })
            
            # Make the API request
            result = self._make_request(contents, system_instruction)
            
            # Extract the generated text
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    parts = candidate["content"]["parts"]
                    if len(parts) > 0:
                        text = parts[0].get("text", "")
                        logger.info(f"Chat response generated successfully")
                        return text
            
            return "No response generated"
            
        except Exception as e:
            logger.error(f"Error generating chat response: {str(e)}")
            raise GeminiAPIError(f"Failed to generate chat response: {str(e)}")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in the given text.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Number of tokens (estimated)
        """
        # Simple token estimation (average ~4 characters per token)
        return len(text) // 4
