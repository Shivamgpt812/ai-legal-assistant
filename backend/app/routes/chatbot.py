from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import random
import re
import datetime

router = APIRouter()

class Question(BaseModel):
    question: str

user_memory = {}
context_history = []

def get_time_based_greeting():
    hour = datetime.datetime.now().hour
    if hour < 12:
        return "Good morning!"
    elif 12 <= hour < 18:
        return "Good afternoon!"
    else:
        return "Good evening!"

def detect_emotion(text):
    positive_words = ["happy", "good", "great", "awesome", "love", "amazing"]
    negative_words = ["sad", "angry", "upset", "bad", "tired", "depressed"]
    if any(word in text for word in positive_words):
        return "positive"
    if any(word in text for word in negative_words):
        return "negative"
    return "neutral"

def store_memory(user, text):
    if user not in user_memory:
        user_memory[user] = []
    user_memory[user].append(text)
    if len(user_memory[user]) > 5:
        user_memory[user].pop(0)

def generate_reply(user, text):
    text = text.lower().strip()
    context_history.append(text)
    if len(context_history) > 8:
        context_history.pop(0)

    greetings = ["hi", "hello", "hey", "good morning", "good evening", "good afternoon"]
    if any(word in text for word in greetings):
        return random.choice([
            f"{get_time_based_greeting()} How can I help you today?",
            "Hello there! What brings you here?",
            "Hey! Need any assistance?",
            "Hi! How’s your day going?"
        ])

    if "how are you" in text:
        emotion = detect_emotion(text)
        if emotion == "positive":
            return "I'm feeling great, just like you!"
        elif emotion == "negative":
            return "I’m okay, but it seems like you’re not in the best mood. Want to talk about it?"
        else:
            return random.choice(["I’m doing well, thanks for asking!", "All systems are running smoothly."])

    if "your name" in text:
        return random.choice([
            "I’m Lexi, your personal assistant.",
            "You can call me Lexi.",
            "My name’s Lexi — your AI buddy."
        ])

    if "who created you" in text or "who made you" in text:
        return "I was developed by a small team of developers who love blending creativity and technology."

    if "what can you do" in text or "abilities" in text:
        return "I can chat, explain concepts, remember your context, and assist you with general queries. I’m still learning every day."

    if "time" in text:
        return f"The current time is {datetime.datetime.now().strftime('%I:%M %p')}."

    if "date" in text:
        return f"Today’s date is {datetime.datetime.now().strftime('%B %d, %Y')}."

    if "joke" in text:
        jokes = [
            "Why don’t skeletons fight each other? They don’t have the guts.",
            "Why did the computer show up late to work? It had a hard drive.",
            "Why was the math book sad? Because it had too many problems."
        ]
        return random.choice(jokes)

    if "motivate" in text or "motivation" in text:
        quotes = [
            "Don’t stop when you’re tired. Stop when you’re done.",
            "Success doesn’t come to you — you go to it.",
            "The harder you work for something, the greater you’ll feel when you achieve it."
        ]
        return random.choice(quotes)

    if "thank" in text or "thanks" in text:
        return random.choice(["You're welcome!", "Anytime!", "Glad to help!", "Happy to assist!"])

    if "bye" in text or "goodbye" in text:
        return random.choice(["Goodbye!", "Take care!", "See you later!", "Have a nice day!"])

    if "weather" in text:
        return "I can’t fetch live weather, but I hope it’s sunny and calm wherever you are!"

    if "help" in text:
        return "Sure! Tell me what you’re trying to do, and I’ll try my best to guide you."

    if "remember" in text:
        phrase = re.sub(r"(remember|this|please)", "", text)
        if phrase.strip():
            store_memory(user, phrase.strip())
            return "Got it. I’ll remember that."
        return "Sure, what should I remember?"

    if "what do you remember" in text:
        if user in user_memory and user_memory[user]:
            return "You asked me to remember: " + ", ".join(user_memory[user])
        else:
            return "I don’t seem to recall anything specific yet."

    if "clear memory" in text:
        if user in user_memory:
            user_memory[user] = []
            return "All your saved notes are cleared."
        else:
            return "There’s nothing in memory yet."

    knowledge = {
        "ai": "Artificial Intelligence is the simulation of human intelligence in machines.",
        "machine learning": "Machine Learning allows computers to learn from data and improve over time.",
        "python": "Python is a powerful programming language known for its readability and simplicity.",
        "law": "Law refers to the system of rules that regulate actions within a society.",
        "contract": "A contract is a legally binding agreement between two or more parties.",
        "court": "A court is where legal cases are heard and justice is delivered.",
        "crime": "A crime is an act that violates a law and is punishable by the state.",
        "rights": "Rights are moral or legal entitlements every individual possesses.",
        "justice": "Justice means fairness, equality, and impartial treatment for all."
    }

    for key, value in knowledge.items():
        if key in text:
            return value

    if any(word in text for word in ["sad", "depressed", "lonely", "tired"]):
        return random.choice([
            "I’m really sorry to hear that. Sometimes talking about it helps.",
            "Everyone has rough days. You’re stronger than you think.",
            "It’s okay to feel that way sometimes. I’m here to chat if you need to."
        ])

    if "fun fact" in text:
        facts = [
            "Did you know? Honey never spoils. Archaeologists found 3,000-year-old honey in Egypt that was still edible!",
            "Bananas are berries, but strawberries aren’t.",
            "Octopuses have three hearts and blue blood."
        ]
        return random.choice(facts)

    if "who are you" in text:
        return "I’m Lexi, a conversational AI built to make chatting with tech a little more human."

    if "love" in text:
        return random.choice(["That’s sweet!", "Love makes the world better.", "Are we getting romantic here?"])

    if "age" in text:
        return "I don’t really age — I just keep learning over time."

    if "life" in text:
        return random.choice([
            "Life is what happens when you’re busy making other plans.",
            "Life’s beautiful when you stop worrying about things you can’t control."
        ])

    return random.choice([
        "That’s interesting! Can you tell me more?",
        "Hmm, I’m not sure I fully understand — could you rephrase that?",
        "I’d love to help, but I need a bit more context.",
        "That’s a good one. Let me think about it for a moment..."
    ])

@router.post("/ask")
async def ask_question(data: Question):
    try:
        reply = generate_reply("default_user", data.question)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
