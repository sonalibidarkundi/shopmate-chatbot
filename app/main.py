"""Main Streamlit Application for E-commerce Chatbot."""
import streamlit as st
import sys
from datetime import datetime
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, "..")

from app.config import APP_TITLE, APP_ICON, validate_config, GEMINI_API_KEY
from app.styles import apply_styles, render_message
from src.chat_service import ChatService
from src.gemini_client import GeminiAPIError
import loguru

# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styles
apply_styles()


class ChatbotApp:
    """Main application class for the E-commerce Chatbot."""
    
    def __init__(self):
        """Initialize the chatbot application."""
        self.chat_service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize the chat service with proper error handling."""
        if not GEMINI_API_KEY:
            st.error("⚠️ GEMINI_API_KEY is not set. Please configure your API key in the .env file.")
            st.info("""
            To get started:
            1. Create a .env file in the project root
            2. Add your API key: GEMINI_API_KEY=your_api_key_here
            3. Get your API key from: https://aistudio.google.com/app/apikey
            """)
            return
        
        try:
            validate_config()
            self.chat_service = ChatService()
        except Exception as e:
            st.error(f"Failed to initialize chat service: {e}")
    
    def render_header(self):
        """Render the application header."""
        st.markdown("""
        <div class="app-header">
            <h1 class="app-title">🛒 ShopMate</h1>
            <p class="app-subtitle">Your Personal E-commerce Shopping Assistant</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the sidebar with controls."""
        with st.sidebar:
            st.header("⚙️ Settings")
            
            # Clear conversation button
            if st.button("🗑️ Clear Chat History", use_container_width=True):
                if self.chat_service:
                    self.chat_service.reset_conversation()
                    st.session_state.messages = []
                    st.rerun()
            
            st.markdown("---")
            
            # Conversation info
            st.subheader("📊 Conversation Info")
            if self.chat_service:
                summary = self.chat_service.get_conversation_summary()
                st.info(summary)
            
            st.markdown("---")
            
            # Quick actions
            st.subheader("💡 Quick Help")
            st.markdown("""
            **Sample Questions:**
            - "Can you recommend a laptop for programming?"
            - "What's the best wireless headphone under $100?"
            - "Compare these two phones: iPhone 15 vs Samsung S24"
            - "Tell me about your return policy"
            """)
            
            st.markdown("---")
            
            # About section
            st.markdown("""
            **About ShopMate**
            
            A production-ready E-commerce Chatbot powered by Google Gemini GenAI API.
            
            Built with:
            - 🧠 Google Gemini 1.5 Flash
            - 📱 Streamlit
            - 🏗️ Clean Architecture
            """)
    
    def render_chat(self):
        """Render the chat interface."""
        # Initialize session state for messages
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Chat container
        chat_container = st.container()
        
        with chat_container:
            # Display existing messages
            for message in st.session_state.messages:
                role = message["role"]
                content = message["content"]
                render_message(content, role)
        
        # Chat input
        if prompt := st.chat_input("💬 Type your message here...", key="chat_input"):
            # Add user message to display
            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })
            
            # Render user message immediately
            render_message(prompt, "user")
            
            # Get response from chat service
            if self.chat_service:
                with st.spinner("🤔 Thinking..."):
                    response = self.chat_service.send_message(prompt)
                
                if response["success"]:
                    assistant_response = response["response"]
                else:
                    assistant_response = response["response"]
                    st.error(f"Error: {response.get('error', 'Unknown error')}")
            else:
                assistant_response = "Chat service is not initialized. Please check your API key."
            
            # Add assistant response to display
            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_response
            })
            
            # Render assistant response
            render_message(assistant_response, "assistant")
    
    def run(self):
        """Run the application."""
        self.render_header()
        self.render_sidebar()
        self.render_chat()


def main():
    """Main entry point for the application."""
    # Hide Streamlit default menu
    st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)
    
    # Run the app
    app = ChatbotApp()
    app.run()


if __name__ == "__main__":
    main()
