"""Custom CSS styles for the Streamlit E-commerce Chatbot UI."""
import streamlit as st


def get_custom_css() -> str:
    """Get custom CSS for the chatbot UI.
    
    Returns:
        CSS string
    """
    return """
    /* Main container styling */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Chat container */
    .chat-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 20px;
    }
    
    /* Chat message bubbles */
    .chat-message {
        padding: 15px 20px;
        border-radius: 15px;
        margin-bottom: 15px;
        max-width: 80%;
        word-wrap: break-word;
    }
    
    .chat-message.user {
        background-color: #0084ff;
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 5px;
    }
    
    .chat-message.assistant {
        background-color: #e9ecef;
        color: #1a1a1a;
        margin-right: auto;
        border-bottom-left-radius: 5px;
    }
    
    /* Message content */
    .message-content {
        font-size: 15px;
        line-height: 1.5;
    }
    
    /* Sidebar styling */
    .sidebar-content {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    
    /* Header styling */
    .app-header {
        text-align: center;
        padding: 20px 0;
        margin-bottom: 20px;
    }
    
    .app-title {
        font-size: 32px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 5px;
    }
    
    .app-subtitle {
        font-size: 14px;
        color: #666;
    }
    
    /* Input area */
    .input-container {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        padding: 20px;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.1);
        z-index: 100;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 20px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    /* Loading spinner */
    .loading-spinner {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 20px;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #a1a1a1;
    }
    
    /* Message timestamps */
    .timestamp {
        font-size: 11px;
        color: #999;
        margin-top: 5px;
    }
    
    /* Status indicators */
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 5px;
    }
    
    .status-indicator.online {
        background-color: #28a745;
    }
    
    .status-indicator.offline {
        background-color: #dc3545;
    }
    
    /* Card styling */
    .info-card {
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 15px;
    }
    
    /* Divider */
    .custom-divider {
        margin: 20px 0;
        border-top: 1px solid #e0e0e0;
    }
    """


def apply_styles():
    """Apply custom styles to the Streamlit app."""
    st.markdown(get_custom_css(), unsafe_allow_html=True)


def get_chat_message_css(role: str) -> str:
    """Get CSS for a chat message based on role.
    
    Args:
        role: 'user' or 'assistant'
        
    Returns:
        CSS string
    """
    if role == "user":
        return """
        <div style="display: flex; justify-content: flex-end; margin-bottom: 15px;">
            <div style="background-color: #0084ff; color: white; padding: 12px 18px; 
                        border-radius: 18px 18px 4px 18px; max-width: 75%; word-wrap: break-word;">
                {content}
            </div>
        </div>
        """
    else:
        return """
        <div style="display: flex; justify-content: flex-start; margin-bottom: 15px;">
            <div style="background-color: #e9ecef; color: #1a1a1a; padding: 12px 18px; 
                        border-radius: 18px 18px 18px 4px; max-width: 75%; word-wrap: break-word;">
                {content}
            </div>
        </div>
        """


def render_message(content: str, role: str) -> None:
    """Render a chat message with custom styling.
    
    Args:
        content: Message content
        role: 'user' or 'assistant'
    """
    css = get_chat_message_css(role)
    st.markdown(css.format(content=content), unsafe_allow_html=True)
