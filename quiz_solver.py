import pandas as pd
from bs4 import BeautifulSoup
import httpx
import base64
from utils import ask_llm
import json
from urllib.parse import unquote
import os

def create_prompt_and_call_llm(scrapped_dict: dict, logger):
    logger.info("Creating prompt for LLM...")
    # Extract question block (you must adjust based on real quiz HTML)
    question_text = scrapped_dict["display_text"]
    logger.debug(f"Input question text: {question_text}...")
    if question_text.lower().startswith("q"):
        question_text = question_text.split("?")[2].strip()

    logger.debug(f"Quiz question extracted: {question_text[:200]}...")

    # If there’s file links, load them
    context_parts = []
    file_name = scrapped_dict["file_name"]
    logger.debug(f"Found local file: {file_name}")

    if file_name != "":
        if file_name.endswith(".csv"):
            df = pd.read_csv(file_name)
            context_parts.append(f"CSV FILE ({file_name}):\n{df.to_csv(index=False)}")
        elif file_name.endswith(".txt"):
            with open(file_name, "r") as f:
                context_parts.append(f"TEXT FILE ({file_name}):\n{f.read()}")
    context = "\n\n".join(context_parts)

    # Build LLM prompt
    prompt = f"""
You are solving an automated quiz. Read the question and give ONLY the answer.

Question:
{question_text}

Context:
{context}

Your answer MUST be a pure JSON:
{{
  "answer": <value>
}}
Do NOT add extra text.
"""

    logger.info("Calling LLM via CLI...")
    logger.debug(f"LLM Prompt:\n{prompt}")

    llm_output = ask_llm(prompt, logger)
    logger.info(f"LLM output: {llm_output}")

    # Parse JSON returned by LLM
    answer = ""
    try:
        parsed = json.loads(llm_output)
        answer = parsed["answer"]
    except:
        logger.error("Failed to parse JSON from LLM. Raw output:")
        logger.error(llm_output)
        raise

    return answer

    # Submit back to quiz
 #   payload = {
 #       "email": email,
 #       "secret": secret,
 #       "answer": answer
 #   }

 #   async with httpx.AsyncClient() as client:
 #       resp = await client.post(submit_url, json=payload, timeout=20)

 #   logger.info(f"Server response: {resp.json()}")

    # If new quiz URL is provided → recursively solve it
 #   data = resp.json()
 #   if data.get("correct") and data.get("url"):
 #       logger.info("Next quiz detected → solving...")
 #      return await solve_quiz(data["url"], email, secret, logger)

 #   return data
 

