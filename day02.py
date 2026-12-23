"""Day 2 experiment. Run from the project folder with python day02.py."""
import os
import sys
from getpass import getpass
from pathlib import Path

from groq import APIConnectionError, APIStatusError

from studybuddy.llm import MODEL, get_llm

QUESTION = "Explain what an LLM is in 3 short lines."
CRICKET = "You are a friend who explains everything using cricket examples."
RUNS = [
    ("Patient teacher", "You are a patient teacher for absolute beginners.", 0.3),
    ("Strict examiner", "You are a strict examiner. Use precise, formal language.", 0.3),
    ("Cricket friend", CRICKET, 0.3),
    ("Cricket friend", CRICKET, 0.0),
    ("Cricket friend", CRICKET, 1.0),
]
OUTPUT = Path(__file__).with_name("day02-replies.txt")


def read_key():
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        if not sys.stdin.isatty():
            sys.exit("Add GROQ_API_KEY to .env or run in an interactive terminal.")
        key = getpass("Paste only the Groq key (hidden, no stars), then press Enter: ").strip()
    # Handle a copied .env line or a quoted value without logging any part of it.
    key = key.removeprefix("GROQ_API_KEY=").strip().strip("\"'").strip()
    if not key:
        sys.exit("No key entered. Get one at https://console.groq.com/keys")
    if not key.isascii() or not key.isprintable() or " " in key or "*" in key or "..." in key:
        sys.exit("The key looks masked or contains extra characters. Copy the full key from Groq.")
    return key


def main():
    os.environ["GROQ_API_KEY"] = read_key()
    print("Key received. Checking with Groq...")

    header = f"StudyBuddy AI | Day 02 | {MODEL}\n{QUESTION}"
    print(header)
    results = [header]
    for number, (role, prompt, temperature) in enumerate(RUNS, start=1):
        title = f"{number}. {role} | Temperature {temperature:g}"
        print(f"\n{title}", flush=True)
        model = get_llm(temperature, provider="groq")
        reply = model.invoke([("system", prompt), ("human", QUESTION)])
        answer = reply.content.strip()
        if not answer:
            sys.exit("No answer returned. Check the model and token limit before retrying.")
        print(answer)
        results.append(f"{title}\n{answer}")

    OUTPUT.write_text("\n\n".join(results) + "\n", encoding="utf-8")
    print(f"\nSaved all five replies locally in {OUTPUT.name}.")
    print("Compare replies 4 and 5. Note what changed in wording or examples.")


if __name__ == "__main__":
    try:
        main()
    except APIConnectionError:
        sys.exit("Could not reach Groq. Check your connection and try again.")
    except APIStatusError as error:
        advice = {
            401: ("Authentication failed. Copy the full active key from https://console.groq.com/keys "
                  "into the local .env file after GROQ_API_KEY=, save and run again. "
                  "If only a masked key is visible, create a new one."),
            403: "Check model access for your Groq account.",
            429: "Wait for your Groq rate limit to reset.",
        }
        sys.exit(f"Groq returned {error.status_code}. " + advice.get(
            error.status_code, "Check the model in the Groq console."
        ))
