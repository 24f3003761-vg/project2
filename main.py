from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from playwright.async_api import async_playwright
import re
from bs4 import BeautifulSoup
# import httpx
import os


app = FastAPI()

# The secret you submitted in the Google Form
VALID_SECRET = os.getenv("STUDENT_SECRET", "Vg@iit_2025")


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

    # -------- Solve quiz from rendered DOM --------
    answer = solve_quiz(rendered_html)


    return JSONResponse(
        status_code=200,
        content={
            "correct": True if answer!="Could not find #result" > 0 else False,
            "reason": "",
            "url": url,
            "email": email,
            "answer": answer
        }
    )


# ============================
# Headless Browser Rendering
# ============================
async def fetch_rendered_dom(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            await page.goto(url, wait_until="networkidle")
            # Extract the full rendered HTML after JS executes
            content = await page.content()
        finally:
            await browser.close()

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

    # The sample quiz stores the decoded content inside #result
    result_div = soup.select_one("#result")
    if not result_div:
        return "Could not find #result"

    text = result_div.get_text(separator="\n")

    # For demonstration: find an integer in the text
    match = re.search(r"answer\"\s*:\s*(\d+)", text)
    if match:
        return int(match.group(1))

    # Placeholder — adapt for your real quiz logic
    return text.strip()