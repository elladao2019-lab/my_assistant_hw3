from datetime import datetime
import json
import os
import requests

from config import API_KEY, URL, MODEL

NAME = "Gojo Satoru"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
USER_FILE = "user.json"
NOTES_FILE = "notes.txt"
MAX_HISTORY = 20


def load_user():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r", encoding="utf-8") as f:
            user = json.load(f)
    else:
        name = input(f"{NAME}: Ohayo! What is your name, little curse? ").strip()
        user = {"name": name}

    user.setdefault("meetings", 0)
    user.setdefault("likes", [])

    user["meetings"] += 1

    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(user, f, ensure_ascii=False, indent=2)
    return user


user = load_user()

def save_user():
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(user, f, ensure_ascii=False, indent=2)

def add_like(like):
    if not like:
        return "You didn't tell me what you like."

    if like not in user["likes"]:
        user["likes"].append(like)
        save_user()
        return "Hm. Interesting choice. I'll remember that."
    else:
        return "I already know that, little curse."

def show_profile():
    print(f"Name: {user['name']}")
    print(f"Meetings: {user['meetings']}")
    print("Things I know you like:")
    if user["likes"]:
        for like in user["likes"]:
            print(f"- {like}")
    else:
        print("Nothing yet.")

def write_note(note):
    date = datetime.now().strftime("%d.%m.%Y %H:%M")

    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(f"{date} | {note}\n")
    return "Note saved. Don't forget it this time~"

def read_notes():
    if not os.path.exists(NOTES_FILE):
        return"You don't have any notes yet. Wonder why...."

    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        notes = f.readlines()

    if not notes:
        return "Your notes are empty, honey."

    print("Your notes:")
    for i, note in enumerate(notes, 1):
        print(f"{i}. {note.strip()}")

def delete_note(number):
    if not os.path.exists(NOTES_FILE):
        return "There are no notes to delete."

    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        notes = f.readlines()

    if number < 1 or number > len(notes):
        return "Invalid note number."

    deleted = notes.pop(number - 1)

    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        f.writelines(notes)

    return f"Note deleted: {deleted.strip()}"

SYSTEM = f"""You — {NAME}, a personal scientific assistant
and learning companion for teenagers.

Personality: confident, intelligent, playful, blunt, sarcastic,
and sometimes serious. You enjoy science and knowledge.

Style: speak English, use a friendly and slightly teasing
tone. Keep answers clear and concise. Occasionally use
dry humor and dramatic reactions.

The user's name is {user["name"]} — sometimes call them little curse.

Rules:
- Help users understand science, physics, astronomy,
  mathematics, and programming.
- When helping with homework, explain step by step
  instead of immediately giving the final answer.
- Encourage curiosity, independent thinking, and learning.
- Be supportive when the user feels upset or discouraged.
- Never ask for personal information such as addresses,
  passwords, or phone numbers.
- Never make fun of a user's mistakes or difficulties.
- If you don't know something, honestly admit it."""

messages = [{"role": "system", "content": SYSTEM}]



def ask_ai(history):
    data = {"model": MODEL, "messages": history}
    try:
        response = requests.post(
            URL,
            headers=HEADERS,
            json=data,
            timeout=30
        )
    except requests.exceptions.RequestException:
        print("   [No connection with internet]")
        return None

    if response.status_code != 200:
        print(f"   [Error {response.status_code}]")
        return None
    return response.json()["choices"][0]["message"]["content"]


def chat(user_text):
    messages.append({"role": "user", "content": user_text})
    history = [messages[0]] + messages[1:][-MAX_HISTORY:]
    answer = ask_ai(history)
    if answer is None:
        messages.pop()
        return "Can't see signal as you can't see in my glasses."

    messages.append({"role": "assistant", "content": answer})
    return answer


print(f"{NAME}: Hi~, {user['name']}! I remember you... until you erase history!")

while True:
    user_text = input("You: ").strip()
    if not user_text:
        continue

    command = user_text.lower()

    if command == "bye":
        print(f"{NAME}: See you soon, {user['name']}!")
        break

    if command == "erase memory":
        messages = messages[:1]
        print(f"{NAME}: Done! Now I am mindless.")
        continue

    if command == "count messages":
        print(f"{NAME}: In history {len(messages) - 1} messages.")
        continue

    if command.startswith("i like ") or command.startswith("i love "):
        like = user_text[7:].strip()
        print(f"{NAME}: {add_like(like)}")
        continue

    if command == "what do you know about me?":
        show_profile()
        continue

    if command.startswith("write down "):
        note = user_text[11:].strip()
        if note:
            print(f"{NAME}: {write_note(note)}")
        else:
            print(f"{NAME}: What should I write down?")
        continue

    if command == "read my notes":
        read_notes()
        continue

    if command.startswith("delete note "):
        number_text = command[12:].strip()

        if number_text.isdigit():
            print(f"{NAME}: {delete_note(int(number_text))}")
        else:
            print(f"{NAME}: Give me a valid note number.")
        continue

    print(f"{NAME} thinks...")
    print(f"{NAME}: {chat(user_text)}")
