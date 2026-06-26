"""
AI Chatbot Stub
Provides basic heuristic responses until integrated with a full LLM (e.g. OpenAI).
"""

def generate_chatbot_response(user_message, member):
    """
    Generate a smart response based on user input.
    Fallback to LLM in full implementation.
    """
    user_message = user_message.lower()
    
    if "due" in user_message or "return" in user_message:
        return f"Hello {member.full_name}, your currently borrowed books can be found in your dashboard. Books are usually due within 14 days."
    
    if "fine" in user_message:
        return "Fines are calculated at ₹5 per overdue day. Please check the Fines section to pay any outstanding balances."
        
    if "recommend" in user_message or "book" in user_message:
        return "I can recommend books based on your reading history! Please visit the dashboard's recommendation section."

    return "I am the SmartLib AI assistant. How can I help you with your library needs today?"
