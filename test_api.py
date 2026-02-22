import time
import sys
sys.path.insert(0, 'd:/Chatbot using Gemini')

# Wait for quota reset as suggested in the error
print("Waiting 21 seconds for quota reset...")
time.sleep(21)

from src.chat_service import ChatService
chat_service = ChatService()
result = chat_service.send_message('Hello, what products do you have?')
print('Success:', result['success'])
print('Response:', result['response'][:300] if result['response'] else 'None')
if result['error']:
    print('Error:', result['error'])
