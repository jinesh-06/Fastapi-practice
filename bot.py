def get_bot_reply(message: str) -> str:
    message = message.lower().strip()

    if "hello" in message or "hi" in message:
        return "Hello! How can I help you?"

    elif "name" in message:
        return "I am your Python rule-based chatbot."

    elif "python" in message:
        return "Python is a beginner-friendly programming language."

    elif "bye" in message:
        return "Goodbye! Have a nice day."

    elif "help" in message:
        return "I can answer greetings, Python questions, and help requests."

    else:
        return "Sorry, I don't understand that. Can you ask something else?"