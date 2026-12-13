
import tkinter as tk
import pyttsx3
import speech_recognition as sr
import datetime
import webbrowser
import requests
import threading
import os

# Voice setup
engine = pyttsx3.init()

voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.setProperty('rate', 175)

recognizer = sr.Recognizer()
# Liza's AI conversation memory
chat_history = [
    {
        "role": "system",
        "content": (
            "You are Liza, a friendly and helpful personal AI assistant. "
            "You speak naturally and politely. "
            "Keep your answers conversational and easy to understand. "
            "You are especially good at explaining programming "
            "and helping with everyday questions."
        )
    }
]

NOTES_FILE = "notes.txt"


# Speak function
def speak(message):
    root.after(0, lambda: status_label.config(text="Liza: " + message))
    engine.say(message)
    engine.runAndWait()


# Save notes
def save_note(note):
    with open(NOTES_FILE, "a") as file:
        file.write(note + "\n")

    speak("I have saved that in your notes.")


# Read notes
def read_notes():
    if not os.path.exists(NOTES_FILE):
        speak("You don't have any saved notes.")
        return

    with open(NOTES_FILE, "r") as file:
        notes = file.read().strip()

    if notes:
        speak("Here are your saved notes. " + notes)
    else:
        speak("Your notes are empty.")


# Clear notes
def clear_notes():
    with open(NOTES_FILE, "w") as file:
        file.write("")

    speak("Your notes have been cleared.")

def ask_ai(question):

    chat_history.append({
        "role": "user",
        "content": question
    })

    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3.2:1b",
                "messages": chat_history,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        answer = response.json()["message"]["content"]

        chat_history.append({
            "role": "assistant",
            "content": answer
        })

        speak(answer)

    except requests.exceptions.ConnectionError:
        speak("I cannot connect to my AI brain. Please check Ollama.")

    except requests.exceptions.Timeout:
        speak("That took too long. Please try again.")

    except Exception as error:
        print("AI Error:", error)
        speak("Something went wrong while generating my response.")

# Process commands
def process_command(command):

    if "hello" in command:
        speak("Hello! It's good to hear from you. How can I help?")

    elif command.startswith("remember that"):
        note = command.replace("remember that", "", 1).strip()

        if note:
            save_note(note)
        else:
            speak("What would you like me to remember?")

    elif "read my notes" in command:
        read_notes()

    elif "clear my notes" in command:
        clear_notes()

    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak("The time is " + current_time)

    elif "date" in command:
        today = datetime.datetime.now().strftime("%d %B %Y")
        speak("Today's date is " + today)

    elif "open google" in command:
        speak("Opening Google.")
        webbrowser.open("https://www.google.com")

    elif "goodbye" in command:
        speak("Goodbye! Have a great day.")
        root.after(0, root.destroy)

    else:
        ask_ai(command)


# Listen to microphone
def listen():

    try:
        root.after(0, lambda: status_label.config(
            text="Liza is listening..."
        ))

        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(
                source, duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=7
            )

        root.after(0, lambda: status_label.config(
            text="Processing your voice..."
        ))

        command = recognizer.recognize_google(audio).lower()

        root.after(0, lambda: status_label.config(
            text="You: " + command
        ))

        process_command(command)

    except sr.WaitTimeoutError:
        speak("I didn't hear anything.")

    except sr.UnknownValueError:
        speak("Sorry, I couldn't understand.")

    except sr.RequestError:
        speak("Please check your internet connection.")

    except OSError:
        speak("I cannot access your microphone.")

    finally:
        root.after(0, lambda: mic_button.config(state="normal"))


# Start listening without freezing GUI
def start_listening():
    mic_button.config(state="disabled")

    threading.Thread(
        target=listen,
        daemon=True
    ).start()


# GUI
root = tk.Tk()

root.title("Liza - Personal AI Assistant")
root.geometry("600x450")
root.configure(bg="#101426")

title = tk.Label(
    root,
    text="L I Z A",
    font=("Arial", 30, "bold"),
    fg="#A78BFA",
    bg="#101426"
)
title.pack(pady=35)

subtitle = tk.Label(
    root,
    text="YOUR PERSONAL VOICE ASSISTANT",
    font=("Arial", 11),
    fg="white",
    bg="#101426"
)
subtitle.pack(pady=5)

mic_button = tk.Button(
    root,
    text="TALK TO LIZA",
    font=("Arial", 15, "bold"),
    bg="#7C3AED",
    fg="white",
    command=start_listening,
    padx=25,
    pady=15
)
mic_button.pack(pady=45)

status_label = tk.Label(
    root,
    text="Hello! I am ready to assist you.",
    font=("Arial", 12),
    fg="#C4B5FD",
    bg="#101426"
)
status_label.pack(pady=20)

root.mainloop()

