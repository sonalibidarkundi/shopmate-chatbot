# 🛒 ShopMate - Production-Ready E-commerce Chatbot

A production-ready domain-specific chatbot powered by Google Gemini GenAI API, built with clean architecture principles and Streamlit.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Setup Instructions](#setup-instructions)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [Configuration](#configuration)
- [API Reference](#api-reference)

## 🌟 Project Overview

ShopMate is an E-commerce Shopping Assistant chatbot designed to help customers with:
- Product recommendations
- Product comparisons
- Order inquiries
- General shopping assistance

Built following production-grade AI engineering standards with proper separation of concerns, error handling, and logging.

## ✨ Features

### 1. Gemini API Integration
- ✅ Secure API key management via environment variables
- ✅ Modular and separated API logic from UI
- ✅ Comprehensive error handling with fallback mechanisms
- ✅ API call logging
- ✅ Token usage optimization

### 2. Multi-Turn Conversation Memory
- ✅ Contextual conversation support
- ✅ Structured chat history
- ✅ Session-based memory management
- ✅ Configurable history length

### 3. Advanced Prompt Engineering
- ✅ Structured system prompts
- ✅ Role-based instructions
- ✅ Domain-specific constraints
- ✅ Configurable and reusable prompts
- ✅ Specialized query templates

### 4. Clean Architecture
- ✅ Separation of concerns
- ✅ Modular code structure
- ✅ Dedicated modules for API, prompts, memory, and UI
- ✅ No hardcoded credentials
- ✅ Configuration-driven design

### 5. User Interface
- ✅ Streamlit-based interactive UI
- ✅ Chat-style interface
- ✅ Real-time response rendering
- ✅ Conversation history display
- ✅ Loading indicators
- ✅ Custom styling

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      UI Layer (Streamlit)                   │
│                     app/main.py, app/styles.py              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  Service Layer (ChatService)                │
│                     src/chat_service.py                     │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────────┐
│  Gemini Client  │ │ Prompt Manager  │ │ Conversation Memory │
│ src/gemini_     │ │ src/prompt_     │ │ src/conversation_   │
│ client.py       │ │ manager.py      │ │ memory.py           │
└─────────────────┘ └─────────────────┘ └─────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                 Google Gemini GenAI API                     │
└─────────────────────────────────────────────────────────────┘
```

## 💻 Tech Stack

- **Language**: Python 3.8+
- **AI Model**: Google Gemini 1.5 Flash
- **UI Framework**: Streamlit
- **Architecture**: Clean Architecture
- **Logging**: Loguru
- **Configuration**: python-dotenv

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Google Gemini API Key

### Step 1: Clone and Navigate

```
bash
cd "Chatbot using Gemini"
```

### Step 2: Create Virtual Environment

```
bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```
bash
pip install -r requirements.txt
```

### Step 4: Configure API Key

1. Copy the example environment file:
```
bash
copy .env.example .env
```

2. Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_google_gemini_api_key_here
```

3. Get your API key from: [Google AI Studio](https://aistudio.google.com/app/apikey)

### Step 5: Run the Application

```
bash
streamlit run app/main.py
```

The chatbot will open in your browser at `http://localhost:8501`

## 📂 Project Structure

```
Chatbot using Gemini/
├── app/
│   ├── __init__.py          # App package initialization
│   ├── main.py              # Streamlit main application
│   ├── config.py            # Configuration management
│   └── styles.py            # Custom CSS styles
├── src/
│   ├── __init__.py          # Source package initialization
│   ├── gemini_client.py     # Gemini API client
│   ├── prompt_manager.py    # Prompt engineering
│   ├── conversation_memory.py # Conversation memory management
│   └── chat_service.py      # Chat orchestration service
├── .env                     # Environment variables (DO NOT COMMIT)
├── .env.example             # Environment variables template
├── requirements.txt         # Python dependencies
├── TODO.md                  # Project task tracker
└── README.md                # This file
```

## 🎯 Usage

### Interacting with the Chatbot

Once the application is running:

1. **Product Recommendations**: "Can you recommend a good laptop for programming?"
2. **Product Comparisons**: "Compare iPhone 15 vs Samsung S24"
3. **General Inquiries**: "What's your return policy?"
4. **Shopping Help**: "I'm looking for wireless earbuds under $100"

### Sidebar Features

- **Clear Chat History**: Reset the conversation
- **Conversation Info**: View conversation statistics
- **Quick Help**: Sample questions to get started

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API Key | Required |
| `GEMINI_MODEL` | Model to use | `gemini-2.0-flash` |
| `MAX_HISTORY_LENGTH` | Max conversation turns | `10` |

### Retry Settings for Rate Limiting

The chatbot automatically handles API rate limits (HTTP 429 errors) using exponential backoff. When the Gemini API returns a rate limit error, the client will:

1. Parse the `Retry-After` header from the response (if available)
2. Use exponential backoff if no header is provided
3. Wait and retry automatically up to `MAX_RETRIES` times
4. Show countdown progress in logs

| Variable | Description | Default |
|----------|-------------|---------|
| `MAX_RETRIES` | Number of retry attempts after rate limit | `3` |
| `INITIAL_BACKOFF_SECONDS` | Initial wait time before first retry (seconds) | `1.0` |
| `MAX_BACKOFF_SECONDS` | Maximum wait time between retries (seconds) | `60.0` |
| `BACKOFF_MULTIPLIER` | Exponential backoff multiplier | `2.0` |

#### Example Retry Timeline

With default values (`INITIAL_BACKOFF=1`, `MULTIPLIER=2`, `MAX=60`):
- Attempt 1: wait 1s
- Attempt 2: wait 2s  
- Attempt 3: wait 4s
- Attempt 4+: wait 60s (capped at MAX_BACKOFF_SECONDS)

#### Customizing Retry Behavior

To adjust retry settings, add these variables to your `.env` file:

```
bash
# For more aggressive retrying
MAX_RETRIES=5
INITIAL_BACKOFF_SECONDS=2.0
MAX_BACKOFF_SECONDS=120.0
BACKOFF_MULTIPLIER=1.5

# For faster failure (testing/development)
MAX_RETRIES=1
INITIAL_BACKOFF_SECONDS=0.5
```

#### Programmatic Access

You can also access retry settings programmatically:

```
python
from app.config import get_retry_settings, validate_retry_settings

# Get all retry settings as a dictionary
settings = get_retry_settings()
print(settings)
# Output: {'max_retries': 3, 'initial_backoff_seconds': 1.0, ...}

# Validate current settings
validate_retry_settings()  # Raises ValueError if invalid
```

### Configurable Options

Edit `app/config.py` to customize:

- System prompts
- Generation parameters (temperature, max tokens, etc.)
- UI settings

## 🔧 API Reference

### GeminiClient

```
python
from src.gemini_client import GeminiClient

client = GeminiClient(api_key="your_key", model="gemini-1.5-flash")
response = client.generate_chat_response(history, user_message, system_prompt)
```

### PromptManager

```
python
from src.prompt_manager import PromptManager

manager = PromptManager()
system_prompt = manager.get_system_prompt()
```

### ConversationMemory

```python
from src.conversation_memory import ConversationMemory

memory = ConversationMemory(max_length=10)
memory.add_user_message("Hello")
memory.add_assistant_message("Hi there!")
history = memory.get_gemini_history()
```

### ChatService

```
python
from src.chat_service import ChatService

service = ChatService()
response = service.send_message("Hello!")
```

## 📝 License

This project is for educational purposes.

## 🙏 Acknowledgments

- [Google Gemini API](https://gemini.google.com/)
- [Streamlit](https://streamlit.io/)
- [Loguru](https://loguru.readthedocs.io/)

---

Built with ❤️ using Google Gemini GenAI
