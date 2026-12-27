"""Chat with the Stripe docs answer bot.

python chat.py                                      start a conversation
python chat.py "how do I take payments online?"     start with a question
Add --verbose to see how each question and source was judged.
"""

import argparse
import sys

import tracing
from bot import MODEL, BotError, Chat

parser = argparse.ArgumentParser(description="Chat with the Stripe docs answer bot.")
parser.add_argument("question", nargs="?")
parser.add_argument("--verbose", action="store_true", help="show the bot's checks")
args = parser.parse_args()


def log(text):
    if args.verbose:
        print(f"  [{text}]", file=sys.stderr)


try:
    chat = Chat(log)
    print(f"Stripe docs bot ({MODEL}). Type exit to leave.")
    message = args.question
    while True:
        if message is None:
            message = input("\nYou: ").strip()
        if message.lower() in ("exit", "quit"):
            break
        if message:
            print(f"\nBot: {chat.reply(message)}")
            if chat.trace_url:
                print(f"\nTrace: {chat.trace_url}")
        message = None
except (EOFError, KeyboardInterrupt):
    print()
except BotError as error:
    sys.exit(f"\n{error}")
finally:
    tracing.flush()
