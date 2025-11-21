import subprocess
import json
import os
from fastapi import HTTPException
import httpx

#def ask_llm(prompt: str, logger) -> str:
#    """Call OpenAI CLI with a prompt and return the output."""
#    try:
#        result = subprocess.run(
#            [
#                "openai", "chat.completions.create",
#                "-m", "gpt-4o-mini"
#            ],
#            input=prompt,
#            text=True,
#            capture_output=True,
#            timeout=90  # safety
#        )
#        logger.debug(f"LLM STDERR: {result.stderr}")
#        logger.debug(f"LLM STDOUT: {result.stdout}")
#        return result.stdout.strip()
#    except Exception as e:
#        return f"ERROR: {e}"
# ============================

def ask_llm(prompt: str, logger) -> str:
    """Call OpenAI CLI with a prompt and return the output."""
    # --- Step 1: Prepare API request ---
    try:
        api_key = os.getenv("AIPIPE_TOKEN")
        url = "https://aipipe.org/openrouter/v1/chat/completions"
        headers = {"Authorization" : f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                { "role": "system", "content": "You are a smart quiz contestant. Only return the answer to the question and nothing else. Use given input data to answer the question" },
                { "role": "user", "content": prompt}
            ],
            "response_format": { "type": "json_object" }
        }
        logger.debug(f"Sending request to OpenAI API at {url} with payload: {payload}")
        # --- Step 2: Make the API request ---
        response = httpx.post(url, headers=headers, json=payload)
        response.raise_for_status()
        # --- Step 3: Parse the model response ---
        data = response.json()
        logger.debug(f"Received response from OpenAI API: {data}")

        try:
            message_content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            raise HTTPException(status_code=500, detail="Malformed response from OpenAI API")

        logger.debug(f"Extracted message content: {message_content}")
        return message_content
        # --- Step 4: Extract answer + sources ---
        # try:
            # Try to parse JSON inside message
        #    logger.debug(f"Parsing LLM message content as JSON: {message_content}")
        #    parsed = json.loads(message_content)
        #    answer = parsed.get("answer", "") # .strip()
            # sources = parsed.get("sources", "").strip()
        #except json.JSONDecodeError:
            # Fallback: return raw text
        #    answer = message_content.strip()
            # sources = None

        # --- Step 5: Return clean JSON ---
        #return answer
    except Exception as e:
        return (f"ERROR: {e}")