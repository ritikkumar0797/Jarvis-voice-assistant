import streamlit as st
import datetime
import wikipedia
import webbrowser as wb
import os
import random
import pyautogui
import pyjokes
from gtts import gTTS
import speech_recognition as sr
import subprocess
import platform
import time

# ------------------ Helper Functions ------------------
def speak(audio):
    """Generate speech using gTTS and play immediately"""
    tts = gTTS(text=audio, lang='en')
    tts.save("temp.mp3")
    try:
        if platform.system() == "Windows":
            os.startfile("temp.mp3")
        else:
            subprocess.call(["afplay" if platform.system() == "Darwin" else "mpg123", "temp.mp3"])
    except Exception as e:
        st.warning(f"Could not play audio: {e}")

def time_now():
    current_time = datetime.datetime.now().strftime("%I:%M:%S %p")
    speak(f"The current time is {current_time}")
    return current_time

def date_now():
    now = datetime.datetime.now()
    speak(f"The current date is {now.day} {now.strftime('%B')} {now.year}")
    return f"{now.day}/{now.month}/{now.year}"

def load_name():
    try:
        with open("assistant_name.txt", "r") as file:
            return file.read().strip()
    except FileNotFoundError:
        return "Jarvis"

def set_name(name):
    with open("assistant_name.txt", "w") as file:
        file.write(name)
    speak(f"Alright, I will be called {name} from now on.")

def screenshot():
    img = pyautogui.screenshot()
    pictures_dir = os.path.join(os.path.expanduser("~"), "Pictures")
    os.makedirs(pictures_dir, exist_ok=True)
    img_path = os.path.join(pictures_dir, "screenshot.png")
    img.save(img_path)
    speak(f"Screenshot saved as {img_path}")
    return img_path

def search_wikipedia(query):
    try:
        speak("Searching Wikipedia...")
        if not query:
            return "No query provided."
        result = wikipedia.summary(query, sentences=2)
        st.write(result)
        speak(result)
        return result
    except wikipedia.exceptions.DisambiguationError as e:
        speak("Multiple results found. Please be more specific.")
        return "Multiple results found. Options: " + ", ".join(e.options[:5])
    except wikipedia.exceptions.PageError:
        speak("Page not found.")
        return "Wikipedia page not found."
    except Exception as e:
        speak("I couldn't fetch data from Wikipedia.")
        return f"Error: {e}"

def play_music(song_name=None):
    song_dir = os.path.expanduser("~\\Music")
    if not os.path.exists(song_dir):
        os.makedirs(song_dir)
    songs = os.listdir(song_dir)
    if song_name:
        songs = [song for song in songs if song_name.lower() in song.lower()]
    if songs:
        song = random.choice(songs)
        os.startfile(os.path.join(song_dir, song))
        speak(f"Playing {song}")
        return f"Playing {song}"
    else:
        speak("No song found.")
        return "No song found."

def search_google(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    wb.open(url)
    speak(f"Searching Google for {query}")
    return f"Searching Google for: {query}"

def control_volume(action):
    """Increase or decrease system volume (Windows only)"""
    try:
        if platform.system() != "Windows":
            return "Volume control is supported only on Windows."
        if action == "increase":
            pyautogui.press("volumeup")
            return "Volume increased"
        elif action == "decrease":
            pyautogui.press("volumedown")
            return "Volume decreased"
        elif action == "mute":
            pyautogui.press("volumemute")
            return "Volume muted/unmuted"
    except Exception as e:
        return f"Volume control error: {e}"

def launch_application(app_name):
    """Launch common applications"""
    try:
        if platform.system() == "Windows":
            apps = {
                "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                "notepad": "notepad.exe",
                "calculator": "calc.exe",
                "cmd": "cmd.exe",
                "paint": "mspaint.exe"
            }
            path = apps.get(app_name.lower())
            if path:
                os.startfile(path)
                speak(f"{app_name} launched")
                return f"{app_name} launched"
            else:
                return "Application not found"
        else:
            return "Launching apps is supported only on Windows"
    except Exception as e:
        return f"Error: {e}"

def execute_command(query):
    query = query.lower()
    if "time" in query:
        return time_now()
    elif "date" in query:
        return date_now()
    elif "wikipedia" in query:
        query = query.replace("wikipedia", "").strip()
        return search_wikipedia(query)
    elif "play music" in query:
        song_name = query.replace("play music", "").strip()
        return play_music(song_name)
    elif "open youtube" in query:
        wb.open("https://youtube.com")
        speak("Opened YouTube")
        return "Opened YouTube."
    elif "open google" in query:
        wb.open("https://google.com")
        speak("Opened Google")
        return "Opened Google."
    elif "search google" in query:
        search_query = query.replace("search google", "").strip()
        return search_google(search_query)
    elif "change your name" in query:
        new_name = query.replace("change your name", "").strip()
        if new_name:
            set_name(new_name)
            return f"Assistant name changed to {new_name}"
        else:
            return "Please provide a name."
    elif "screenshot" in query:
        return f"Screenshot saved at {screenshot()}"
    elif "tell me a joke" in query:
        joke = pyjokes.get_joke()
        speak(joke)
        return joke
    elif "volume" in query and "increase" in query:
        return control_volume("increase")
    elif "volume" in query and "decrease" in query:
        return control_volume("decrease")
    elif "mute" in query:
        return control_volume("mute")
    elif "launch" in query:
        app_name = query.replace("launch", "").strip()
        return launch_application(app_name)
    elif "offline" in query or "exit" in query:
        speak("Going offline. Have a good day!")
        return "Assistant going offline..."
    else:
        speak("Command not recognized.")
        return "Command not recognized."

# ------------------ Streamlit GUI ------------------
st.title("Jarvis Voice Assistant")
assistant_name = load_name()
st.subheader(f"{assistant_name} at your service!")

# ------------------ Text input ------------------
query = st.text_input("Type your command here:")
if st.button("Submit Command") and query:
    output = execute_command(query)
    st.write(f"**Output:** {output}")

# ------------------ Voice input ------------------
if st.button("Speak Command"):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("Listening...")
        try:
            audio = r.listen(source, timeout=5)
            spoken_query = r.recognize_google(audio, language="en-in")
            st.success(f"You said: {spoken_query}")
            output = execute_command(spoken_query)
            st.write(f"**Output:** {output}")
        except Exception as e:
            st.error(f"Error: {e}")
