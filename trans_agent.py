import os
from dotenv import load_dotenv
import chainlit as cl
from litellm import completion
import json

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key: 
    raise ValueError("GEMINI_API_KEY is missing in .env")

@cl.on_chat_start
async def on_chat_start():
    cl.user_session.set("chat_history", [])
    await cl.Message(
        content="Welcome to the *Translator Agent By Sobia Naeem 😎!*\n\nPlease tell me *what you want to translate* and *into which language?*"
    ).send()

@cl.on_message
async def on_message(message: cl.Message):
    msg = cl.Message(content="Translating.....!")   
    await msg.send()

    history = cl.user_session.get("chat_history") or []

    try:
        # Add user input to the history
        history.append({"role": "user", "content": message.content})

        # Call Gemini with the conversation history
        response = completion(
            model="gemini/gemini-1.5-flash",
            api_key=gemini_api_key,
            messages=history   # ✅ correct parameter name & includes user input
        )

        # Extract Gemini response
        response_content = response["choices"][0]["message"]["content"]

        # Send it to the user
        msg.content = response_content
        await msg.update()

        # Save assistant response in history
        history.append({"role": "assistant", "content": response_content})
        cl.user_session.set("chat_history", history)

    except Exception as e:
        msg.content = f"Error: {str(e)}"
        await msg.update()

@cl.on_chat_end
async def on_chat_end():
    history = cl.user_session.get("chat_history") or []
    with open("translation_chat_history.json", "w") as f:
        json.dump(history, f, indent=2)
    print("Chat history saved 🎆")
