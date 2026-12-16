#!/usr/bin/env python3
"""Rebuild the two 3-page US Letter prompt printables.

Keeps the prompt wording, titles, disclaimer, and brand chrome, and spaces
the cards so each page fills down to the gold footer rule.

Usage:
  python3 scripts/build-20-prompt-pdfs.py
"""

from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets" / "fonts"
WORDMARK = ROOT / "assets" / "mom-catalog-wordmark.svg"
RANGER = ROOT / "assets" / "mc-ranger-badge.png"
CHROME = "/opt/google/chrome/chrome"
if not Path(CHROME).exists():
    CHROME = shutil.which("google-chrome-stable") or shutil.which("google-chrome")

MOMS_PDF = ROOT / "printables" / "files" / "20-Quick-AI-Prompts-for-Busy-Moms.pdf"
ETSY_PDF = ROOT / "printables" / "files" / "20-Quick-AI-Prompts-for-Etsy-Sellers.pdf"
MOMS_JPG = ROOT / "assets" / "printables" / "20-quick-ai-prompts-for-busy-moms.jpg"
ETSY_JPG = ROOT / "assets" / "printables" / "20-quick-ai-prompts-for-etsy-sellers.jpg"

PREVIEW_SIZE = (700, 906)

MOMS = {
    "title": "20 Quick AI Prompts for Busy Moms",
    "intro_html": (
        "Twenty copy-paste prompts for the free ChatGPT, Gemini, or Claude app. "
        "Change the parts in [brackets].<br>"
        "The helper drafts. You edit and send everything yourself."
    ),
    "disclaimer": (
        "This is drafting help, not medical, legal, or financial advice. Don't paste "
        "account numbers, Social Security numbers, or a child's full medical record into the chat."
    ),
    "pdf": MOMS_PDF,
    "jpg": MOMS_JPG,
    "prompts": [
        ("Mom helper setup", "You're helping a busy mom draft messages. Keep replies short, kind, and clear. Draft only. Don't invent details, and never ask for passwords, account numbers, or medical ID numbers."),
        ("Reply to a teacher", "My child's teacher wrote: \"[paste message].\" Draft a short, friendly reply. What I want to say: [your point]."),
        ("Absence note", "My child, [first name], will miss school on [date] because [reason]. Draft a short note to the teacher."),
        ("Homework or grades", "I have a question about [homework, a grade, or missing work]: [your question]. Draft a polite note to the teacher asking for [what you need]."),
        ("Ask for a meeting", "I'd like to meet with [teacher or counselor] about [topic]. I'm free [days and times]. Draft a short request."),
        ("Reply to a concern", "The teacher wrote this concern: \"[paste message].\" Draft a calm reply. Stay polite, ask what I can do at home, and don't argue."),
        ("Thank a teacher", "Write a short thank-you note to [teacher's name] for [what they did]. Warm, under 60 words."),
        ("Book a doctor's appointment", "I need an appointment for [me or my child] about [reason]. I'm free [days and times]. Draft a short message to the office."),
        ("Reschedule a visit", "I need to move an appointment on [date] because [reason]. I can do [new days and times]. Draft a short, polite message."),
        ("Questions before a visit", "The visit is about [reason]. Turn these notes into a short list of questions to ask: [your notes]. Don't diagnose anything."),
        ("Follow up after a visit", "After the visit I was told: [what you remember]. Draft a short follow-up message asking [question]. Don't add medical advice."),
        ("Refill request", "I need a refill of [medicine name] from [pharmacy or office]. Draft a short request. Leave out account numbers."),
        ("Sick note for school", "My child, [first name], was out on [dates] because [reason]. Draft a short note asking the doctor's office for a school excuse, if they provide one."),
        ("Explain this bill", "Here's a bill I don't understand: [paste the bill, with account numbers removed]. Explain each line in plain words, and list questions I should ask."),
        ("Ask for more time", "A bill from [company] is due [date]. I can pay on [new date]. Draft a short, polite request for more time."),
        ("Ask for a payment plan", "I owe [amount] to [company]. I can pay [amount] each [week or month]. Draft a short request for a payment plan."),
        ("Dispute a charge", "I think this charge is wrong: [what the charge is, amount, date]. Draft a calm message asking them to review it. Don't invent details."),
        ("I already paid", "I paid [company] on [date], but they say it's unpaid. Draft a short message asking them to check, and mention [confirmation or check number, if I have one]."),
        ("Question a subscription", "I was charged for [service] and I want to [cancel, pause, or ask why]. Draft a short, clear message."),
        ("Sunday message pile", "Here's the pile of messages and bills on my plate: [brain dump]. Sort it into today, this week, and can wait. Pick one first reply to draft."),
    ],
}

ETSY = {
    "title": "20 Quick AI Prompts for Etsy Sellers",
    "intro_html": (
        "Twenty copy-paste prompts for the free ChatGPT, Gemini, or Claude app. "
        "Change the parts in [brackets].<br>"
        "The helper drafts. You edit, post, and send everything yourself."
    ),
    "disclaimer": (
        "This is drafting help, not a promise of sales. Don't paste passwords, card numbers, or ID numbers into the chat."
    ),
    "pdf": ETSY_PDF,
    "jpg": ETSY_JPG,
    "prompts": [
        ("Shop helper setup", "You're helping me run my Etsy shop, [shop name]. I sell [what you make]. My voice is [3 words]. Draft only. Don't invent details, and never ask for passwords or card numbers."),
        ("Listing draft", "Draft a listing for [item]. Details: [size, materials, what's included]. Give me 3 titles, a short description, and 13 tags."),
        ("Fix a quiet listing", "This listing gets views but few sales: [paste title and description]. Tell me the 3 likely reasons, then rewrite the title and first paragraph."),
        ("Tags from buyer words", "I sell [item] to [who buys it]. List 13 tag ideas in words a buyer would actually search."),
        ("Where's my order?", "A customer wrote: \"[paste message].\" Draft a kind reply. The order status is [status], and the tracking is [tracking or \"not shipped yet\"]."),
        ("Custom order questions", "A customer asked about a custom [item]: \"[paste message].\" Draft a reply that answers what I know and asks the [2 or 3] details I still need: [list them]."),
        ("Damaged or wrong item", "A customer says [what happened]. Draft a calm reply. Options I'm okay with: [replacement, refund, other]. Don't promise anything else."),
        ("Refund request", "A customer asked for a refund: \"[paste message].\" My shop policy is [policy]. Draft a short, fair reply that follows that policy."),
        ("Late shipment", "An order will be late by [time] because [reason]. Draft a short apology with the new ship date. Apologize once."),
        ("Polite no", "A customer asked for [request I can't do]. Draft a friendly no, and offer [alternative I do offer] if it fits."),
        ("Thank a repeat buyer", "Write a short thank-you note to a customer who has ordered [number] times. Warm, not salesy, under 60 words."),
        ("Reply to a happy review", "A customer left this review: \"[paste review].\" Write 2 short replies that mention one detail they named."),
        ("Reply to a hard review", "A customer left this review: \"[paste review].\" Draft a public reply under 80 words. Stay calm, don't argue, and offer to sort it out in messages."),
        ("What reviews keep saying", "Here are my recent reviews: [paste, names removed]. List what buyers praise most and what they complain about more than once."),
        ("Shop announcement", "Write a shop announcement for [sale, holiday hours, or new item]. Details: [dates, discount, what's new]. Keep it short and clear."),
        ("Social captions", "Write 3 short captions for [listing]. Use these search words: [keywords]. No hype."),
        ("Price check", "My costs for [item] are [materials, time, fees, shipping]. Show the math for a price that covers costs, and flag anything I left out. Don't invent fees."),
        ("Monday shop check", "Here are last week's stats: [views, visits, orders, top listings]. What stood out? Give me 3 small jobs for this week, each under 15 minutes."),
        ("Holiday shipping note", "Write a short note for buyers about my holiday order cutoff: [date] and processing time: [days]. Plain and friendly."),
        ("Sunday reset", "Here's what's on my shop plate this week: [brain dump]. Sort it into today, this week, and can wait. Pick one first step."),
    ],
}


def css() -> str:
    fonts = FONTS.resolve().as_uri()
    return f"""
@font-face {{
  font-family: "Fraunces";
  src: url("{fonts}/Fraunces-Display.ttf") format("truetype");
  font-weight: 900;
  font-style: normal;
}}
@font-face {{
  font-family: "Nunito";
  src: url("{fonts}/Nunito-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
}}
@font-face {{
  font-family: "Nunito";
  src: url("{fonts}/Nunito-Semibold.ttf") format("truetype");
  font-weight: 600;
  font-style: normal;
}}
@font-face {{
  font-family: "Nunito";
  src: url("{fonts}/Nunito-ExtraBold.ttf") format("truetype");
  font-weight: 800;
  font-style: normal;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: letter; margin: 0; }}
html, body {{
  margin: 0;
  padding: 0;
  background: #FBF6EC;
  color: #1F2E4A;
  font-family: "Nunito", "Segoe UI", sans-serif;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.page {{
  width: 8.5in;
  height: 11in;
  position: relative;
  background: #FBF6EC;
  overflow: hidden;
  break-after: page;
  page-break-after: always;
}}
.page:last-child {{
  break-after: auto;
  page-break-after: auto;
}}
.frame {{
  position: absolute;
  left: 11.25pt;
  top: 11.25pt;
  right: 11.25pt;
  bottom: 11.25pt;
  border: 2.25pt solid #1F2E4A;
  border-radius: 11pt;
  pointer-events: none;
  z-index: 3;
}}
.content {{
  position: absolute;
  left: 28.5pt;
  right: 28.5pt;
  top: 20pt;
  bottom: 16pt;
  display: flex;
  flex-direction: column;
  z-index: 1;
}}
.mast {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 62pt;
}}
.brand {{
  display: flex;
  align-items: center;
  gap: 10pt;
}}
.ranger {{
  width: 36pt;
  height: 36pt;
  display: block;
}}
.wordmark {{
  width: 90pt;
  height: auto;
  display: block;
}}
.pill {{
  background: #D9A033;
  color: #1F2E4A;
  font-weight: 800;
  font-size: 9pt;
  letter-spacing: 0.055em;
  padding: 6pt 13pt 5.5pt;
  border-radius: 999pt;
  line-height: 1;
}}
h1 {{
  font-family: "Fraunces", Georgia, serif;
  font-weight: 900;
  font-size: 22pt;
  line-height: 1.08;
  letter-spacing: -0.012em;
  color: #1F2E4A;
  margin-top: 6pt;
}}
.byline {{
  margin-top: 3pt;
  font-weight: 600;
  font-size: 10pt;
  color: #55607A;
}}
.tick {{
  width: 36pt;
  height: 3pt;
  background: #D9A033;
  border-radius: 1pt;
  margin-top: 7pt;
}}
.intro {{
  margin-top: 8pt;
  font-size: 11pt;
  line-height: 1.38;
  font-weight: 400;
  color: #1F2E4A;
}}
.note {{
  margin-top: 10pt;
  background: #F3E7CF;
  border-radius: 8pt;
  box-shadow: inset 4.5pt 0 0 #B83A2E;
  padding: 9pt 12pt 9pt 14pt;
  font-size: 10.75pt;
  line-height: 1.38;
  color: #1F2E4A;
}}
.run {{
  display: flex;
  align-items: center;
  gap: 11pt;
  min-height: 48pt;
}}
.run .wordmark {{ width: 68pt; }}
.run-title {{
  font-family: "Fraunces", Georgia, serif;
  font-weight: 900;
  font-size: 13pt;
  line-height: 1.05;
  color: #1F2E4A;
}}
.run-sub {{
  margin-top: 1pt;
  font-size: 9.5pt;
  font-weight: 400;
  color: #55607A;
}}
.run-rule {{
  height: 1.35pt;
  background: #E6D6B4;
  margin-top: 7pt;
}}
.cards {{
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 0;
  margin-bottom: 26pt;
}}
.cover .cards {{ margin-top: 11pt; }}
.follow .cards {{ margin-top: 12pt; }}
.card {{
  background: #F3E7CF;
  border-radius: 8pt;
  padding: 9.5pt 12pt 10pt 10pt;
  display: flex;
  align-items: flex-start;
  gap: 9pt;
}}
.num {{
  flex: 0 0 19pt;
  width: 19pt;
  height: 19pt;
  margin-top: 0.5pt;
  border-radius: 50%;
  background: #D9A033;
  color: #1F2E4A;
  font-family: "Fraunces", Georgia, serif;
  font-weight: 900;
  font-size: 9.25pt;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.card h2 {{
  font-family: "Nunito", sans-serif;
  font-weight: 800;
  font-size: 12.5pt;
  line-height: 1.15;
  color: #1F2E4A;
}}
.card p {{
  margin-top: 2.5pt;
  font-weight: 400;
  font-size: 11.75pt;
  line-height: 1.36;
  color: #1F2E4A;
}}
footer {{ flex: 0 0 auto; }}
.gold {{
  height: 1.6pt;
  background: #D9A033;
  margin: 0 1.5pt 7pt;
}}
.footrow {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 0 1.5pt 1pt;
  font-weight: 800;
  font-size: 9pt;
  color: #1F2E4A;
}}
"""


def card(n: int, title: str, body: str) -> str:
    return (
        f'<article class="card"><div class="num">{n}</div><div>'
        f"<h2>{html.escape(title)}</h2><p>{html.escape(body)}</p></div></article>"
    )


def footer(page: int) -> str:
    return (
        f'<footer><div class="gold"></div><div class="footrow">'
        f"<span>momcatalog.com</span><span>{page} of 3</span></div></footer>"
    )


def wordmark_tag(src: str) -> str:
    return f'<img class="wordmark" src="{src}" alt="The Mom Catalog">'


def page_cover(doc: dict, wordmark: str, ranger: str) -> str:
    cards = "\n".join(card(i, t, b) for i, (t, b) in enumerate(doc["prompts"][:6], start=1))
    return f"""
<section class="page cover">
  <div class="frame"></div>
  <div class="content">
    <header class="mast">
      <div class="brand">
        <img class="ranger" src="{ranger}" alt="">
        {wordmark_tag(wordmark)}
      </div>
      <div class="pill">FREE PRINTABLE</div>
    </header>
    <h1>{html.escape(doc["title"])}</h1>
    <p class="byline">by Traci Anderson · Happy Place Ink</p>
    <div class="tick"></div>
    <p class="intro">{doc["intro_html"]}</p>
    <p class="note">{html.escape(doc["disclaimer"])}</p>
    <div class="cards">
      {cards}
    </div>
    {footer(1)}
  </div>
</section>
"""


def page_follow(doc: dict, wordmark: str, start: int, end: int, page: int) -> str:
    cards = "\n".join(
        card(i, t, b) for i, (t, b) in enumerate(doc["prompts"][start - 1 : end], start=start)
    )
    return f"""
<section class="page follow">
  <div class="frame"></div>
  <div class="content">
    <header class="run">
      {wordmark_tag(wordmark)}
      <div>
        <div class="run-title">{html.escape(doc["title"])}</div>
        <div class="run-sub">continued</div>
      </div>
    </header>
    <div class="run-rule"></div>
    <div class="cards">
      {cards}
    </div>
    {footer(page)}
  </div>
</section>
"""


def build_html(doc: dict, wordmark: str, ranger: str) -> str:
    pages = (
        page_cover(doc, wordmark, ranger)
        + page_follow(doc, wordmark, 7, 13, 2)
        + page_follow(doc, wordmark, 14, 20, 3)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(doc["title"])}</title>
<style>{css()}</style>
</head>
<body>
{pages}
</body>
</html>
"""


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    if not CHROME:
        raise SystemExit("google-chrome is not installed")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--no-first-run",
            "--no-default-browser-check",
            "--hide-scrollbars",
            "--no-pdf-header-footer",
            "--font-render-hinting=none",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=60)


def write_preview(pdf_path: Path, jpg_path: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "page"
        subprocess.run(
            ["pdftoppm", "-png", "-r", "200", "-f", "1", "-l", "1", str(pdf_path), str(prefix)],
            check=True,
        )
        pngs = sorted(Path(tmp).glob("page*.png"))
        im = Image.open(pngs[0]).convert("RGB")
        im = im.resize(PREVIEW_SIZE, Image.Resampling.LANCZOS)
        jpg_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(jpg_path, "JPEG", quality=90, optimize=True, subsampling=1)


def normalize(text: str) -> str:
    return " ".join(text.replace("\u00a0", " ").split())


def prompt_blob(doc: dict) -> str:
    parts = [doc["title"], doc["disclaimer"]]
    parts.append(doc["intro_html"].replace("<br>", " "))
    for title, body in doc["prompts"]:
        parts.append(title)
        parts.append(body)
    return normalize(" ".join(parts))


def verify(doc: dict) -> None:
    pdf = pymupdf.open(doc["pdf"])
    if pdf.page_count != 3:
        raise SystemExit(f"{doc['pdf'].name} has {pdf.page_count} pages")
    got = normalize("".join(page.get_text() for page in pdf))
    expected = prompt_blob(doc)
    # Footer and chrome words are extra in the PDF. Every expected phrase must appear.
    missing = []
    for title, body in doc["prompts"]:
        if normalize(title) not in got:
            missing.append(title)
        if normalize(body) not in got:
            missing.append(body)
    for phrase in (doc["title"], doc["disclaimer"], "by Traci Anderson · Happy Place Ink", "FREE PRINTABLE", "momcatalog.com"):
        if phrase not in got and normalize(phrase) not in got:
            missing.append(phrase)
    intro = normalize(doc["intro_html"].replace("<br>", " "))
    if intro not in got:
        missing.append(intro)
    if missing:
        raise SystemExit(f"Text mismatch in {doc['pdf'].name}:\n" + "\n".join(missing))
    for i, page in enumerate(pdf):
        rect = page.rect
        if abs(rect.width - 612) > 1 or abs(rect.height - 792) > 1:
            raise SystemExit(f"{doc['pdf'].name} page {i+1} is {rect}, expected US Letter")
        report_layout(doc["pdf"].name, i + 1, page)
    pdf.close()


def report_layout(name: str, number: int, page: pymupdf.Page) -> None:
    panels = []
    gold_lines = []
    for d in page.get_drawings():
        r = d.get("rect")
        if r is None:
            continue
        fill = d.get("fill")
        if not fill:
            continue
        # Panel cards are the warm tan fills wider than a badge.
        if abs(fill[0] - 0.953) < 0.02 and abs(fill[1] - 0.906) < 0.02 and r.width > 200:
            panels.append(r)
        if abs(fill[0] - 0.851) < 0.03 and abs(fill[1] - 0.627) < 0.04 and r.width > 400 and r.height < 4:
            gold_lines.append(r)
    if not panels or not gold_lines:
        print(f"  {name} p{number}: could not measure panels ({len(panels)}) or footer ({len(gold_lines)})")
        return
    last = max(panels, key=lambda r: r.y1)
    footer = min(gold_lines, key=lambda r: r.y0)
    gap = footer.y0 - last.y1
    print(
        f"  {name} p{number}: last card ends {last.y1:.1f}pt, footer rule {footer.y0:.1f}pt, "
        f"gap {gap:.1f}pt ({gap/72:.2f}in)"
    )
    if gap < 22 or gap > 40:
        print("    WARNING: gap above footer is outside 0.31–0.55in")
    # Text must stay inside the navy frame.
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            x0, y0, x1, y1 = line["bbox"]
            if x0 < 16 or x1 > 596 or y0 < 16 or y1 > 776:
                text = "".join(s["text"] for s in line["spans"])[:80]
                print(f"    WARNING: text near edge ({x0:.1f},{y0:.1f})-({x1:.1f},{y1:.1f}): {text}")


def build(doc: dict) -> None:
    wordmark = WORDMARK.resolve().as_uri()
    ranger = RANGER.resolve().as_uri()
    html_text = build_html(doc, wordmark, ranger)
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "printable.html"
        html_path.write_text(html_text, encoding="utf-8")
        print_pdf(html_path, doc["pdf"])
    # Stamp a stable title. Chrome sets the HTML title already.
    pdf = pymupdf.open(doc["pdf"])
    pdf.set_metadata({"title": doc["title"], "author": "Traci Anderson"})
    pdf.saveIncr()
    pdf.close()
    write_preview(doc["pdf"], doc["jpg"])
    verify(doc)


def main() -> None:
    for doc in (MOMS, ETSY):
        print(f"Building {doc['pdf'].name}")
        build(doc)
        print(f"  wrote {doc['pdf'].relative_to(ROOT)}")
        print(f"  wrote {doc['jpg'].relative_to(ROOT)}")


if __name__ == "__main__":
    main()
