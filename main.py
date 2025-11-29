from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from playwright.async_api import async_playwright
import re
from bs4 import BeautifulSoup
# import httpx
import os
from urllib.parse import urlparse
from urllib.parse import unquote
import pandas as pd
import pdfplumber
import logging
from quiz_solver import create_prompt_and_call_llm
import requests
# ============================

# Logger Setup
logger = logging.getLogger("project2_logger")
logger.setLevel(logging.DEBUG)

# Create file handler
fh = logging.FileHandler("project2.log")
fh.setLevel(logging.DEBUG)

# Create formatter
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)

# Add handler to logger
logger.addHandler(fh)

# Example log messages
logger.info("This will be written to project2.log")
logger.error("Errors also go to the log file")

# ============================
# FastAPI App
# ============================
app = FastAPI()

# The secret you submitted in the Google Form
VALID_SECRET = os.getenv("STUDENT_SECRET", "Vg@iit_2025")

# ============================
# API Endpoint
# ============================
@app.post("/solve")
async def solve(request: Request):
    # --- Validate JSON ---
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # --- Validate required fields ---
    required = ["email", "secret", "url"]
    if any(field not in payload for field in required):
        raise HTTPException(status_code=400, detail="Missing fields")

    email = payload["email"]
    secret = payload["secret"]
    url = payload["url"]

    # --- Validate secret ---
    if secret != VALID_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret")

    # -------- Render with headless browser --------
    rendered_html = await fetch_rendered_dom(url)
    logger.debug(f"Rendered HTML [{rendered_html}]")

    # -------- Solve quiz from rendered DOM --------
    scrapped_data = solve_quiz(rendered_html)
    scrapped_data["email"] = email
    scrapped_data["secret"] = secret
    scrapped_data["url"] = url
    logger.debug(f"Scrapped Data \n [{scrapped_data}]")

    # -------- Create prompt and call LLM --------
    logger.debug("Before calling create_prompt_and_call_llm")
    answer = create_prompt_and_call_llm(scrapped_data, logger)

    logger.debug(f"Final Answer: {answer}")

    # POST to submit URL
    nextquiz = submit_answer(
    submit_url=scrapped_data["submit_link"],
    email=scrapped_data["email"],
    quiz_url=scrapped_data["url"],
    secret="my-secret",
    answer=answer
    )

    logger.debug(f"Next Quiz Response: {nextquiz}")

    # return JSONResponse(
    #    status_code=200,
    #    content={
    #        "correct": True if answer!="" else False,
    #        "reason": "",
    #        "url": url,
    #        "email": email,
    #        "answer": answer
    #    }
    #)


# ============================
# Headless Browser Rendering
# ============================
async def fetch_rendered_dom(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        logger.debug(f"Navigating to URL: {url}")
        try:
            await page.goto(url, wait_until="networkidle")
            # Extract the full rendered HTML after JS executes
            content = await page.content()
        finally:
            await browser.close()

        logger.debug("Fetched rendered DOM successfully")
        return content

# ============================
# Quiz Solver
# ============================
def solve_quiz(html: str):
    """
    Extracts the question from the rendered DOM and solves it.

    For your sample quiz page, the decoded DOM contains something like:

      Q834. Download file. 
      What is the sum of the "value" column in the table on page 2?

    In the real challenge, you will parse whatever appears in #result.
    """

    soup = BeautifulSoup(html, "html.parser")
    logger.debug(f"HTML Parsed in Soup [{soup.prettify()}]")

    # Find all links that start with file://
    file_name = ""
    display_text = ""
    submit_link = ""

    body_text = soup.body.get_text("", strip=True)
    logger.debug(f"Found body text: {body_text}")

    for link in soup.find_all("a", href=True):
        href = link["href"]
        logger.debug(f"Found link [{href}]")
        if href.startswith("file://"):
#            file_name = unquote(file_url_to_path(href))
            file_name = unquote(href)
            logger.debug(f"Found file name: {file_name}")
        if href.endswith("submit"):
            submit_link = unquote(href)
            logger.debug(f"Found submit link [{href}]")

    parsed_dict = {}

    # if not os.path.exists(file_name):
        # raise Exception(f"File not found locally: {file_name}")
    #    parsed_dict("file_name") = "None"
    #else:
    #    parsed_dict("file_name") = file_name
    
    # df = load_file_to_dataframe(file_name)
    # parsed_dict("file_as_df") = df
    parsed_dict["file_name"] = file_name
    parsed_dict["display_text"] = body_text
    parsed_dict["submit_link"] = submit_link
    logger.debug(f"Parsed Dictionary \n [{parsed_dict}]")

    return parsed_dict

    # df["value"] = pd.to_numeric(df["value"], errors="coerce")  # Non-numeric values become NaN
    # total = df["value"].sum()
    # logger.debug(f"Total Amount [{total}]")
    # return str(total)

# ----------------------------------------------------
# Download file and return path:// URL → local path
# ----------------------------------------------------
def file_url_to_path(file_url):
    parsed = urlparse(file_url)
    path = parsed.path

    return path

# ----------------------------------------------------
# READ FILE INTO PANDAS
# ----------------------------------------------------
def load_file_to_dataframe(path):
    ext = os.path.splitext(path)[1].lower()

    if ext == ".csv":
        return pd.read_csv(path)

    elif ext in [".xls", ".xlsx"]:
        return pd.read_excel(path)

    elif ext == ".json":
        return pd.read_json(path)

    elif ext == ".txt":
        return pd.read_csv(path, delimiter="\t")

    elif ext == ".pdf":
        text = ""
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        # You decide how to parse text → structured data
        return pd.DataFrame({"text": [text]})

    else:
        raise Exception(f"Unsupported file type: {ext}")

import httpx
import asyncio

# ============================
# Submit Answer
# ============================

def submit_answer(submit_url, email, secret, answer, quiz_url):
    logger.debug(f"Submitting answer to {submit_url} with email {email} and answer {answer} for quiz URL {quiz_url}")
    payload = {
        "email": email,
        "secret": secret,
        "url": quiz_url,
        "answer": answer
    }
    response = requests.post(submit_url, json=payload)
    #async with httpx.AsyncClient() as client:
    #    response = await client.post(submit_url, json=payload, timeout=30)

    logger.debug(f"Status: {response.status_code}")
    logger.debug(f"Response JSON: {response.json()}")
    return response.json()


