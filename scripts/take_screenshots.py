"""Take the README screenshots of DocuMind with Playwright.

Setup (once):
    pip install -r requirements-dev.txt
    python -m playwright install chromium

Start the app in another terminal first:
    streamlit run app.py --server.headless=true

Then, from the project root:
    # upload.png only (no Gemini calls if the PDF is already indexed)
    python scripts/take_screenshots.py http://localhost:8501 data/test.pdf docs/screenshots

    # one question -> one screenshot (1 embedding + 1 chat call, no retries)
    python scripts/take_screenshots.py http://localhost:8501 data/test.pdf docs/screenshots \
        answer-english.png "What are the two tracks in this program?"

The PDF should already be indexed: the script uploads it, but does not click "Index PDF".
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

if len(sys.argv) not in (4, 6):
    sys.exit(__doc__)

URL, PDF, OUT = sys.argv[1:4]
QUESTION = sys.argv[4:6] if len(sys.argv) == 6 else None
PDF_NAME = Path(PDF).name

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
    page.goto(URL)
    page.get_by_test_id("stFileUploader").wait_for()

    # Uploading an already-indexed PDF selects it in the "PDF to search" dropdown
    page.locator('input[type="file"]').set_input_files(PDF)
    page.get_by_text(f"{PDF_NAME} is indexed").wait_for(timeout=30000)
    page.wait_for_timeout(1500)
    page.mouse.click(1000, 600)            # move focus away so no focus ring shows
    page.wait_for_timeout(500)

    if QUESTION is None:
        fname = "upload.png"
    else:
        fname, q = QUESTION
        box = page.get_by_test_id("stChatInputTextArea")
        box.fill(q)
        box.press("Enter")
        # Done when the spinner is gone and a sources line or an error is shown
        page.wait_for_function(
            """() => !document.body.innerText.includes('Searching the PDF...')
                 && (document.body.innerText.includes('Sources:')
                     || document.querySelectorAll('[data-testid="stChatMessage"] [data-testid="stAlert"]').length)""",
            timeout=180000)
        page.wait_for_timeout(2000)
        alerts = page.locator('[data-testid="stChatMessage"] [data-testid="stAlert"]').all_inner_texts()
        if alerts:
            browser.close()
            sys.exit(f"Gemini error shown, no screenshot saved (no retries): {alerts}")
        print(page.get_by_test_id("stChatMessage").last.inner_text())

    # Crop to the top 950 px (of 1800) so all README images share one height
    page.screenshot(path=f"{OUT}/{fname}", clip={"x": 0, "y": 0, "width": 1280, "height": 475})
    print(f"saved {OUT}/{fname}")
    browser.close()
