import subprocess
import json

def ask_llm(prompt: str) -> str:
    """Call OpenAI CLI with a prompt and return the output."""
    try:
        result = subprocess.run(
            [
                "openai", "chat.completions.create",
                "-m", "gpt-4o-mini"
            ],
            input=prompt,
            text=True,
            capture_output=True,
            timeout=90  # safety
        )
        return result.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"
