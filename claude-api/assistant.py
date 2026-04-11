import os
import glob
from pathlib import Path
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

RUNBOOKS_DIR = Path(__file__).parent / "runbooks"


def load_runbooks() -> str:
    runbook_text = ""
    for path in RUNBOOKS_DIR.glob("*.md"):
        runbook_text += f"\n\n## {path.stem}\n"
        runbook_text += path.read_text()
    return runbook_text


SYSTEM_PROMPT = f"""You are an SRE runbook assistant. When given an incident alert:
1. Ask clarifying questions to understand the scope and impact.
2. Provide a step-by-step response plan based on the runbooks below.
3. Keep responses concise and actionable.

<runbooks>
{load_runbooks()}
</runbooks>
"""


def run_assistant() -> None:
    messages = []
    print("SRE Runbook Assistant — describe your incident or paste an alert.")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages,
        )

        reply = response.content[0].text
        messages.append({"role": "assistant", "content": reply})

        print(f"\nAssistant: {reply}\n")


if __name__ == "__main__":
    run_assistant()
