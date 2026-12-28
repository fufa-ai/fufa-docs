"""Capture screenshots and short clips of the Fufa app for the docs.

Runs against a local app (web on :3000, api on :3005) signed in as the
project's test user. Every image is reproducible: when the UI changes,
run this again and commit the new files.

    python scripts/capture/capture.py                 # every page
    python scripts/capture/capture.py create-an-agent # one page
    python scripts/capture/capture.py --no-clips      # screenshots only, reuse the last agent

Recording a clip creates real records in the local workspace (a new agent for
create-an-agent), so use --no-clips while you iterate on screenshots.

Needs Python Playwright with Chromium (the monorepo's apps/kb-worker venv has
it). Clips are encoded with the ffmpeg build that ships with Playwright.
"""

from __future__ import annotations

import base64
import glob
import os
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import Locator, Page, sync_playwright

# Settings can also live in apps/docs/.env, which git ignores.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        key, sep, value = line.strip().removeprefix("export ").partition("=")
        if sep and key.strip().startswith("FUFA_"):
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

APP = os.environ.get("FUFA_APP_URL", "http://localhost:3000")
TEST_EMAIL = "test@example.com"  # project test user, see apps/api/src/auth/index.ts
# The test user's fixed code, from apps/api/src/auth/index.ts. This repo is public, so it isn't written here.
TEST_OTP = os.environ.get("FUFA_CAPTURE_OTP", "")
# Shoot as another local account with FUFA_CAPTURE_EMAIL. Its code is emailed,
# so the first run opens a visible browser and waits for you to type the code.
EMAIL = os.environ.get("FUFA_CAPTURE_EMAIL", TEST_EMAIL)

DOCS = Path(__file__).resolve().parents[2]
SHOTS = DOCS / "src" / "assets" / "screens"
CLIPS = DOCS / "public" / "clips"
STATE = Path(__file__).with_name(".auth.json")

# Wide enough for the app's desktop layout; narrower windows squeeze cards and wrap labels.
VIEWPORT = {"width": 1440, "height": 900}
SCALE = 2
FPS = 30

# Injected into every page: hide dev-only overlays, draw a cursor and a
# highlight ring that the scripts below move around.
STAGE_CSS = """
.tsqd-parent-container, [class*="TanStackRouterDevtools"], .tsr-devtools,
button[aria-label*="Tanstack" i], button[aria-label*="devtools" i] { display: none !important; }
#fd-cursor { position: fixed; z-index: 2147483647; left: 0; top: 0; width: 22px; height: 22px;
  pointer-events: none; transition: transform .55s cubic-bezier(.3,.7,.2,1); transform: translate(-40px,-40px); }
#fd-cursor svg { filter: drop-shadow(0 2px 3px rgba(0,0,0,.25)); }
#fd-ripple { position: fixed; z-index: 2147483646; width: 34px; height: 34px; margin: -17px 0 0 -17px;
  border-radius: 50%; background: rgba(155, 195, 60, .45); pointer-events: none; opacity: 0; }
#fd-ripple.on { animation: fd-rip .45s ease-out; }
@keyframes fd-rip { from { opacity: 1; transform: scale(.3); } to { opacity: 0; transform: scale(1.4); } }
#fd-ring { position: fixed; z-index: 2147483645; pointer-events: none; border-radius: 12px;
  box-shadow: 0 0 0 2.5px #9BC33C, 0 0 0 7px rgba(155,195,60,.28); display: none; }
"""

STAGE_JS = """
() => {
  if (document.getElementById('fd-cursor')) return;
  const s = document.createElement('style'); s.textContent = %s; document.head.appendChild(s);
  const c = document.createElement('div'); c.id = 'fd-cursor';
  c.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 2l15 8.2-6.6 1.6L8.6 19z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  const r = document.createElement('div'); r.id = 'fd-ripple';
  const g = document.createElement('div'); g.id = 'fd-ring';
  document.body.append(c, r, g);
}
""" % repr(STAGE_CSS)


# The docs are public, so no real person's details go into a screenshot.
# Emails and phone numbers are always swapped for samples. Real names are
# swapped through FUFA_CAPTURE_NAMES, e.g. "Jane Doe=Priya Sharma,Jane=Priya".
# Profile photos are blurred.
NAMES = [tuple(pair.split("=", 1)) for pair in os.environ.get("FUFA_CAPTURE_NAMES", "").split(",") if "=" in pair]

REDACT_JS = """
(names) => {
  const swap = (s) => {
    let out = s.replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g, 'customer@example.com')
               .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\\.?[A-Za-z]*\\u2026/g, 'customer@example.com')
               .replace(/\\+\\d[\\d ()-]{8,}\\d/g, '+1 555 0100');
    for (const [from, to] of names) out = out.split(from).join(to);
    return out;
  };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const v = swap(n.nodeValue); if (v !== n.nodeValue) n.nodeValue = v;
  }
  for (const el of document.querySelectorAll('input, textarea')) {
    const v = swap(el.value); if (v !== el.value) el.value = v;
  }
  for (const img of document.querySelectorAll('[data-slot=avatar-image], [data-slot=avatar] img'))
    img.style.filter = 'blur(6px)';
}
"""


def redact(page: Page):
    page.evaluate(REDACT_JS, [list(p) for p in NAMES])


IDS = Path(__file__).with_name(".ids.json")


def remember(key: str, value: str | None = None):
    """Keep ids made by a clip run, so --no-clips can shoot the same records."""
    import json
    data = json.loads(IDS.read_text()) if IDS.exists() else {}
    if value is not None:
        data[key] = value
        IDS.write_text(json.dumps(data, indent=2))
    return data.get(key)


def agent_id(url: str) -> str | None:
    return url.split("/agents/")[1].split("/")[0] if "/agents/agt_" in url else None


class Stage:
    """A signed-in page plus helpers for shots and clips."""

    def __init__(self, page: Page, name: str):
        self.page = page
        self.name = name
        self.shot_dir = SHOTS / name
        self.shot_dir.mkdir(parents=True, exist_ok=True)
        self.frames: list[tuple[float, bytes]] | None = None
        self.speed = 1.0
        self._clock = 0.0
        self._last = 0.0
        self.cursor = (VIEWPORT["width"] * 0.6, VIEWPORT["height"] * 0.7)

    # ---- navigation -------------------------------------------------
    def go(self, path: str, settle: int = 1800):
        self.page.goto(APP + path)
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(settle)
        self.stage()

    def stage(self):
        self.page.evaluate(STAGE_JS)
        x, y = self.cursor
        self.page.evaluate(f"document.getElementById('fd-cursor').style.transform='translate({x}px,{y}px)'")

    # ---- pointer ----------------------------------------------------
    def point(self, target: Locator, dx: float = 0.5, dy: float = 0.5):
        target.scroll_into_view_if_needed()
        b = target.bounding_box()
        x, y = b["x"] + b["width"] * dx, b["y"] + b["height"] * dy
        self.page.evaluate(f"document.getElementById('fd-cursor').style.transform='translate({x - 3}px,{y - 2}px)'")
        self.cursor = (x - 3, y - 2)
        self.wait(650)
        return x, y

    def click(self, target: Locator, pause: int = 450):
        x, y = self.point(target)
        self.page.evaluate(
            f"(() => {{ const r = document.getElementById('fd-ripple'); r.style.left='{x}px'; r.style.top='{y}px';"
            " r.classList.remove('on'); void r.offsetWidth; r.classList.add('on'); })()"
        )
        target.click()
        self.wait(pause)
        self.stage()

    def type(self, target: Locator, text: str, delay: int = 32):
        self.click(target, pause=200)
        target.press_sequentially(text, delay=delay)
        self.wait(500)

    def wait(self, ms: int):
        self.page.wait_for_timeout(ms)

    # ---- screenshots ------------------------------------------------
    def ring(self, target: Locator | None, pad: int = 4):
        if target is None:
            self.page.evaluate("document.getElementById('fd-ring').style.display='none'")
            return
        b = target.bounding_box()
        self.page.evaluate(
            "([x,y,w,h]) => Object.assign(document.getElementById('fd-ring').style,"
            " {display:'block', left:x+'px', top:y+'px', width:w+'px', height:h+'px'})",
            [b["x"] - pad, b["y"] - pad, b["width"] + pad * 2, b["height"] + pad * 2],
        )

    def shot(self, file: str, area: Locator | list | dict | None = None, highlight: Locator | None = None, pad: int = 16):
        """Save a crop of the screen. `area` is a locator, several locators (their union) or a clip dict."""
        redact(self.page)
        self.page.evaluate("document.getElementById('fd-cursor').style.display='none'")
        self.ring(highlight)
        clip = None
        if isinstance(area, dict):
            clip = area
        elif area is not None:
            boxes = [a.bounding_box() for a in (area if isinstance(area, list) else [area])]
            x0, y0 = min(b["x"] for b in boxes), min(b["y"] for b in boxes)
            x1 = max(b["x"] + b["width"] for b in boxes)
            y1 = max(b["y"] + b["height"] for b in boxes)
            b = {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}
            x, y = max(b["x"] - pad, 0), max(b["y"] - pad, 0)
            clip = {"x": x, "y": y,
                    "width": min(b["width"] + pad * 2, VIEWPORT["width"] - x),
                    "height": min(b["height"] + pad * 2, VIEWPORT["height"] - y)}
        self.page.screenshot(path=str(self.shot_dir / file), clip=clip)
        self.ring(None)
        self.page.evaluate("document.getElementById('fd-cursor').style.display=''")
        print("  shot", self.shot_dir.relative_to(DOCS) / file)

    # ---- clips ------------------------------------------------------
    def record(self):
        """Start collecting screencast frames (compositor frames, not a video file)."""
        self.cdp = self.page.context.new_cdp_session(self.page)
        self.frames = []
        self._clock, self._last = 0.0, time.monotonic()

        def on_frame(ev):
            now = time.monotonic()
            self._clock += (now - self._last) / self.speed
            self._last = now
            self.frames.append((self._clock, base64.b64decode(ev["data"])))
            self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})

        self.cdp.on("Page.screencastFrame", on_frame)
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92,
                                               "maxWidth": VIEWPORT["width"] * SCALE,
                                               "maxHeight": VIEWPORT["height"] * SCALE})

    def fast(self, factor: float):
        """Play what happens next `factor` times faster in the clip (e.g. waiting on AI)."""
        now = time.monotonic()
        self._clock += (now - self._last) / self.speed
        self._last = now
        self.speed = factor

    def save_clip(self, tail_ms: int = 1200, width: int = 1440):
        self.fast(1)
        self.wait(tail_ms)
        self.cdp.send("Page.stopScreencast")
        frames, self.frames = self.frames or [], None
        if not frames:
            raise RuntimeError("no frames recorded")
        end = self._clock + (time.monotonic() - self._last)
        out = CLIPS / f"{self.name}.webm"
        out.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = sorted(glob.glob(os.path.expanduser("~/Library/Caches/ms-playwright/ffmpeg-*/ffmpeg-mac"))
                        + glob.glob(os.path.expanduser("~/.cache/ms-playwright/ffmpeg-*/ffmpeg-linux")))[-1]
        height = round(width * VIEWPORT["height"] / VIEWPORT["width"] / 2) * 2
        # Resample the variable-rate screencast to a constant frame rate, as one
        # MJPEG stream (this ffmpeg build has no pipe input).
        stream = out.with_suffix(".mjpeg")
        with open(stream, "wb") as f:
            i = 0
            for k in range(int(end * FPS)):
                while i + 1 < len(frames) and frames[i + 1][0] <= k / FPS:
                    i += 1
                f.write(frames[i][1])
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS),
             "-i", str(stream), "-vf", f"scale={width}:{height}", "-c:v", "libvpx", "-b:v", "3M", "-crf", "8",
             "-qmin", "0", "-qmax", "30", "-deadline", "good", "-cpu-used", "1", "-an", str(out)],
            check=True,
        )
        stream.unlink()
        (CLIPS / f"{self.name}.jpg").write_bytes(frames[-1][1])
        print(f"  clip {out.relative_to(DOCS)} ({end:.1f}s, {out.stat().st_size // 1024} KB)")


def sign_in(p, browser):
    ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE,
                              storage_state=str(STATE) if STATE.exists() else None)
    page = ctx.new_page()
    page.goto(APP + "/inbox")
    page.wait_for_timeout(2000)
    if "/login" not in page.url:
        return ctx, page
    ctx.close()

    # The test user signs in headless with its fixed code. Any other account gets
    # its code by email, so sign in once in a visible window and keep the session.
    manual = EMAIL != TEST_EMAIL
    login_browser = p.chromium.launch(headless=False) if manual else browser
    login_ctx = login_browser.new_context(viewport=VIEWPORT)
    lp = login_ctx.new_page()
    lp.goto(APP + "/login")
    lp.fill("input[type=email]", EMAIL)
    lp.get_by_role("button", name="Send verification code").click()
    lp.wait_for_timeout(1500)
    if manual:
        print(f"Enter the code emailed to {EMAIL} in the browser window (waiting up to 5 minutes)…")
    else:
        lp.locator("input").first.click()
        lp.keyboard.type(TEST_OTP)
        lp.get_by_role("button", name="Verify Code").click()
    lp.wait_for_url(lambda u: "/login" not in u and "/verify" not in u, timeout=300000 if manual else 20000)
    lp.wait_for_timeout(1500)
    login_ctx.storage_state(path=str(STATE))
    login_ctx.close()
    if manual:
        login_browser.close()
    return sign_in(p, browser)


# ---------------------------------------------------------------------------
# Pages. One function per docs page; the name is the folder under screens/.
# ---------------------------------------------------------------------------

def create_an_agent(s: Stage):
    pg = s.page
    s.go("/agents")
    # The agent's menu and the page next to it, without the test chat.
    panels = pg.locator("div.rounded-2xl[class*='bg-sidebar']")
    main = [panels.filter(has_text="Overview").filter(has_text="Deploy").first,
            pg.locator("div.rounded-2xl.overflow-hidden.min-w-0").first]

    if not CLIPS_ON:
        return create_an_agent_pages(s, remember("agent") or agent_id(pg.url), main)

    # Clip: from the agent switcher to a generated agent.
    s.record()
    s.wait(600)
    switcher = pg.get_by_role("button", name="Switch agent")
    s.click(switcher)
    s.click(pg.get_by_role("menuitem", name="New agent"))
    dialog = pg.get_by_role("dialog")
    s.shot("new-agent.png", dialog, highlight=dialog.get_by_role("button", name="From scratch"), pad=2)
    s.click(dialog.get_by_role("button", name="From scratch"))
    s.type(dialog.locator("textarea"), "Support agent for my clothing store that answers order status, returns and sizing questions, in a warm, short style.")
    s.shot("describe.png", dialog, highlight=dialog.get_by_role("button", name="Generate agent"), pad=2)
    before = agent_id(pg.url)
    s.click(dialog.get_by_role("button", name="Generate agent"), pause=100)
    s.fast(5)
    pg.wait_for_url(lambda u: "/agents/agt_" in u and agent_id(u) != before, timeout=120000)
    pg.wait_for_load_state("networkidle")
    s.fast(1)
    s.wait(1500)
    s.stage()
    s.save_clip()

    create_an_agent_pages(s, remember("agent", agent_id(pg.url)), main)


def create_an_agent_pages(s: Stage, agent: str, main: list):
    pg = s.page
    base = f"/agents/{agent}"

    s.go(base + "/identity")
    s.shot("identity.png", main, pad=8, highlight=pg.get_by_role("link", name="Identity"))

    s.go(base + "/data-sources")
    add = pg.get_by_role("button", name="Add content")
    box = add.bounding_box()
    s.click(add)
    menu = pg.get_by_role("menu")
    mb = menu.bounding_box()
    s.shot("add-content.png", {"x": mb["x"] - 420, "y": box["y"] - 16,
                               "width": box["x"] + box["width"] - mb["x"] + 436,
                               "height": mb["y"] + mb["height"] - box["y"] + 32})
    QUESTION = "Can I return a dress if it doesn't fit?"
    if pg.get_by_text(QUESTION).count():
        pg.keyboard.press("Escape")
    else:
        s.click(menu.get_by_role("menuitem", name="Add Q&A"))
        qa = pg.get_by_role("dialog")
        s.type(qa.get_by_label("Question"), QUESTION, delay=12)
        s.type(qa.get_by_label("Answer"), "Yes. Unworn dresses with tags can be returned within 30 days of delivery "
               "for a full refund or a free exchange for another size. Start a return from your order page "
               "or reply here with your order number.", delay=4)
        s.click(qa.get_by_role("button", name="Add pair"))
    for _ in range(90):  # sources are processed in the background
        if pg.get_by_text("Ready", exact=True).count():
            break
        pg.wait_for_timeout(1000)
        if _ % 10 == 9:
            pg.reload(); s.stage()
    # As it looks with the test chat closed: the table gets the full width.
    pg.evaluate("""() => { for (const el of document.querySelectorAll('div.rounded-2xl'))
        if (el.textContent.includes('Test chat')) el.style.display = 'none'; }""")
    s.wait(600)
    b = main[1].bounding_box()
    s.shot("sources-ready.png", {"x": b["x"] - 8, "y": b["y"] - 8, "width": b["width"] + 16, "height": 250})

    # The test chat panel beside the Identity page, after the agent replies.
    s.go(base + "/identity")
    panel = pg.locator("div.rounded-2xl").filter(has_text="Test chat").last
    s.type(panel.locator("textarea, [contenteditable='true']").last, QUESTION)
    pg.keyboard.press("Enter")
    sent = len(panel.inner_text())
    last, still = "", 0
    for _ in range(90):  # until the reply has arrived and stopped streaming
        pg.wait_for_timeout(1000)
        text = panel.inner_text()
        still = still + 1 if text == last else 0
        last = text
        if len(text) > sent + 60 and still >= 3:
            break
    s.shot("test-chat.png", panel, pad=8)

    s.go(base + "/deploy")
    s.shot("deploy.png", main, pad=8, highlight=pg.get_by_text("Where Fufa replies").locator("xpath=../.."))


# ---- helpers for read-only pages --------------------------------------------
# These pages only open screens and dialogs, then press Escape, so nothing is
# created in the workspace.

def content_area(s: Stage) -> dict:
    """The app to the right of the primary nav, as a clip."""
    nav = s.page.locator("aside").first
    x = 0
    if nav.count() and nav.is_visible():
        b = nav.bounding_box()
        x = b["x"] + b["width"]
    return {"x": x, "y": 0, "width": VIEWPORT["width"] - x, "height": VIEWPORT["height"]}


def page_shot(s: Stage, path: str, file: str, settle: int = 2200):
    s.go(path, settle=settle)
    s.shot(file, content_area(s))


def dialog_shot(s: Stage, file: str, opener: Locator, pad: int = 2):
    s.click(opener, pause=900)
    dialog = s.page.get_by_role("dialog").last
    dialog.wait_for(state="visible", timeout=8000)
    s.wait(1500)  # let the open animation finish, or the crop catches it mid-zoom
    s.shot(file, dialog, pad=pad)
    s.page.keyboard.press("Escape")
    s.wait(400)


def button(s: Stage, name: str) -> Locator:
    return s.page.get_by_role("button", name=name, exact=True).first


def safely(fn):
    """Run one shot; report and carry on if the UI has moved."""
    def run(s: Stage):
        try:
            fn(s)
        except Exception as e:  # noqa: BLE001
            print(f"  FAILED {fn.__name__}: {str(e).splitlines()[0]}")
    run.__name__ = fn.__name__
    return run


def shots(*fns):
    def run(s: Stage):
        for fn in fns:
            safely(fn)(s)
    return run



# ---- inbox -------------------------------------------------------------------

def notif_settings(s): page_shot(s, "/settings/profile/notifications", "settings.png")
def inbox_views(s):
    s.go("/inbox", settle=2500)
    s.shot("views.png", s.page.get_by_text("Assigned to me", exact=True).first.locator("xpath=ancestor::div[contains(@class,'rounded-2xl')][1]"), pad=4)
def compose(s): page_shot(s, "/inbox/compose", "new-message.png")
def canned_new(s):
    s.go("/settings/templates/canned-responses")
    dialog_shot(s, "new-response.png", button(s, "New response"))


# ---- contacts ----------------------------------------------------------------

def contacts_list(s): page_shot(s, "/contacts", "all-contacts.png")
def contacts_add(s):
    s.go("/contacts")
    dialog_shot(s, "create-contact.png", button(s, "Add Contact"))
def contacts_import(s):
    s.go("/contacts")
    dialog_shot(s, "import.png", button(s, "Import"))
def tags_new(s):
    s.go("/settings/tags")
    dialog_shot(s, "new-tag.png", button(s, "New tag"))
def attrs_new(s):
    s.go("/settings/attributes")
    dialog_shot(s, "new-attribute.png", button(s, "New attribute"))
def segments_new(s):
    s.go("/contacts")
    dialog_shot(s, "create-segment.png", s.page.get_by_text("Create Segment", exact=True).first)
def subscribers(s): page_shot(s, "/contacts/subscribers", "subscribers.png")
def reviews(s): page_shot(s, "/settings/reviews", "reviews.png")
def reviews_import(s):
    s.go("/settings/reviews")
    dialog_shot(s, "import-reviews.png", button(s, "Import reviews"))


# ---- campaigns ---------------------------------------------------------------

CAMPAIGN_NUMBER = os.environ.get("FUFA_CAPTURE_WA_NUMBER", "Test Number - +1 555-186-4969")
CAMPAIGN_TEMPLATE = os.environ.get("FUFA_CAPTURE_WA_TEMPLATE", "LTO Expiry")
CAMPAIGN_SEGMENT = os.environ.get("FUFA_CAPTURE_SEGMENT", "New customers")


def send_a_campaign(s):
    """Walks the WhatsApp campaign wizard on one draft and leaves with Save and exit.
    Never activates. The first run creates the draft; later runs reuse it."""
    pg = s.page
    draft = remember("campaign")
    if draft:
        s.go(f"/campaigns/{draft}", settle=2500)
    if not draft or "Campaign not found" in pg.content() or "/campaigns/cmp_" not in pg.url:
        s.go("/campaigns")
        s.click(pg.get_by_role("button", name="New campaign").first, pause=4000)
        pg.wait_for_url(lambda u: "/campaigns/cmp_" in u, timeout=20000)
        remember("campaign", pg.url.split("/campaigns/")[1].split("/")[0].split("?")[0])
        s.wait(1500)
    nxt = lambda: s.click(pg.get_by_role("button", name="Next").first, pause=2500)

    # 1. Details
    pg.get_by_placeholder("e.g. Summer newsletter").fill("Diwali sale: 20% off sitewide")
    pg.get_by_placeholder("e.g. Drive sign-ups for the August launch event").fill("Tell new customers about the Diwali sale.")
    s.shot("details.png", content_area(s))
    nxt()

    # 2. Message: number and an approved template
    combos = pg.get_by_role("combobox")
    if CAMPAIGN_NUMBER not in combos.nth(0).inner_text():
        s.click(combos.nth(0), pause=800)
        s.click(pg.get_by_role("option", name=CAMPAIGN_NUMBER), pause=1500)
    s.click(combos.nth(1), pause=1500)
    s.click(pg.get_by_role("option").filter(has_text=CAMPAIGN_TEMPLATE).first, pause=2500)
    s.shot("message.png", content_area(s))
    nxt()

    # 3. Audience: a saved segment
    s.click(pg.get_by_text("Dynamic", exact=True).first, pause=800)
    seg = pg.get_by_role("combobox").last
    if CAMPAIGN_SEGMENT.lower() not in seg.inner_text().lower():
        s.click(seg, pause=1000)
        s.click(pg.get_by_role("option", name=CAMPAIGN_SEGMENT).first, pause=2500)
    s.shot("audience.png", content_area(s))
    nxt()

    # 4. Schedule
    s.click(pg.get_by_text("Send immediately", exact=True).first, pause=800)
    s.shot("schedule.png", content_area(s))
    nxt()

    # 5. Review, then tick the opt-in statement and leave without activating
    s.shot("review.png", content_area(s))
    consent = pg.get_by_text("Compliance & consent", exact=True).first
    consent.scroll_into_view_if_needed()
    box = pg.get_by_role("checkbox").last
    if box.get_attribute("data-state") != "checked":
        s.click(box, pause=600)
    s.shot("consent.png", consent.locator("xpath=ancestor::*[@data-slot='card'][1]"), pad=8)
    s.click(pg.get_by_role("button", name="Save and exit").first, pause=2500)

def templates_list(s): page_shot(s, "/settings/templates/whatsapp", "templates.png")
def templates_new(s):
    s.go("/settings/templates/whatsapp")
    dialog_shot(s, "create-template.png", button(s, "Create template"))
def popups_list(s): page_shot(s, "/campaigns/opt-in/popups", "popups.png")
def popups_new(s):
    s.go("/campaigns/opt-in/popups")
    dialog_shot(s, "new-popup.png", button(s, "New Popup"))
def web_list(s): page_shot(s, "/campaigns/web", "web-campaigns.png")
def email_list(s): page_shot(s, "/settings/templates/email", "email-templates.png")
def email_new(s): page_shot(s, "/settings/templates/email/new", "start-from.png", settle=3000)


def existing(name: str) -> str:
    """The id of a record made by hand, from FUFA_CAPTURE_<NAME>. These shots only look at it."""
    value = os.environ.get(f"FUFA_CAPTURE_{name}")
    if not value:
        raise RuntimeError(f"set FUFA_CAPTURE_{name} to the id of the one to shoot")
    return value

def draft_campaign(s, key: str, name: str, about: str):
    """Open the draft kept under `key`, making it on the first run. Leaves the wizard on step 2.
    Never activates a campaign or places a call."""
    pg = s.page
    draft = remember(key)
    if draft:
        s.go(f"/campaigns/{draft}?step=1", settle=2500)
    if not draft or "Campaign not found" in pg.content() or "/campaigns/cmp_" not in pg.url:
        s.go("/campaigns")
        s.click(pg.get_by_role("button", name="New campaign").first, pause=4000)
        pg.wait_for_url(lambda u: "/campaigns/cmp_" in u, timeout=20000)
        remember(key, pg.url.split("/campaigns/")[1].split("/")[0].split("?")[0])
        s.wait(1500)
    pg.get_by_placeholder("e.g. Summer newsletter").fill(name)
    pg.get_by_placeholder("e.g. Drive sign-ups for the August launch event").fill(about)
    next_step(s)


def next_step(s): s.click(s.page.get_by_role("button", name="Next").first, pause=2500)


def pick_segment(s, name: str):
    pg = s.page
    combo = pg.get_by_role("combobox").last
    if name not in combo.inner_text():
        s.click(combo, pause=1200)
        s.click(pg.get_by_role("option", name=name).first, pause=3500)


def call_steps(s):
    pg = s.page
    draft_campaign(s, "call_campaign", "Festive gifting calls", "Find customers who want to order gifts in bulk.")
    s.click(pg.get_by_role("radio").nth(2), pause=2000)  # WhatsApp, Email, Calls
    pg.get_by_placeholder("e.g. Tell them the summer collection").fill(
        "Tell them the festive gift boxes are out, and offer to send the catalog.")
    pg.get_by_placeholder("e.g. Hi {{contact.firstName").fill(
        "Hi, this is the AI assistant from Oak & Ivy. Is now a good time?")
    s.wait(1500)
    s.shot("call.png", content_area(s))
    next_step(s)
    qualify = pg.get_by_role("switch", name="Qualify leads")
    if qualify.get_attribute("aria-checked") != "true":
        s.click(qualify, pause=1200)
    for i, question in enumerate(["Do you buy gifts for a business?", "Do you plan to order this month?"], 1):
        field = pg.get_by_label(f"Question {i}", exact=True)
        if not field.count():
            s.click(pg.get_by_role("button", name="question").last, pause=700)
        field.fill(question)
    s.wait(1500)
    s.shot("qualify.png", content_area(s))
    next_step(s)
    pick_segment(s, os.environ.get("FUFA_CAPTURE_CALL_SEGMENT", CAMPAIGN_SEGMENT))
    s.shot("audience.png", content_area(s))
    next_step(s)
    limit = pg.locator("#call-spend-limit")
    if not limit.input_value():
        limit.fill("25")
    s.wait(1200)
    s.shot("hours.png", content_area(s))
    next_step(s)
    s.shot("review.png", content_area(s))


def call_results(s): page_shot(s, f"/campaigns/{existing('CALL_DONE')}", "results.png", settle=3500)


def show_sender_as_verified(route):
    """A local email channel has no verified domain, and the wizard stops without one.
    Changes only what this browser shows; nothing is saved."""
    import json
    response = route.fetch()

    def walk(node):
        if isinstance(node, dict):
            if "ownDomain" in node and node.get("active"):
                node["ownDomain"] = True
            if "hasOwnDomain" in node:
                node["hasOwnDomain"] = True
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    body = response.json()
    walk(body)
    route.fulfill(response=response, body=json.dumps(body))


def email_steps(s):
    pg = s.page
    pg.route("**/*emailTemplate.sendingDomain*", show_sender_as_verified)
    draft_campaign(s, "email_campaign", "New collection launch", "Tell customers the new collection is out.")
    s.click(pg.get_by_role("radio").nth(1), pause=2000)
    sender = pg.get_by_role("combobox", name="Sender")
    if "@" not in sender.inner_text():
        s.click(sender, pause=900)
        s.click(pg.get_by_role("option").first, pause=1200)
    s.click(pg.get_by_role("radiogroup", name="Email template").get_by_role("radio").filter(has_text="New collection").first, pause=3000)
    area = content_area(s)  # only the form: the preview shows whatever pictures the local template has
    s.shot("message.png", {**area, "x": area["x"] + area["width"] / 2, "width": area["width"] / 2})
    next_step(s)
    pick_segment(s, os.environ.get("FUFA_CAPTURE_EMAIL_SEGMENT", CAMPAIGN_SEGMENT))
    s.shot("audience.png", content_area(s))


# ---- agents ------------------------------------------------------------------

def first_agent(s) -> str | None:
    s.go("/agents", settle=2500)
    return agent_id(s.page.url) or remember("agent")

def connectors_new(s):
    s.go("/settings/connectors")
    dialog_shot(s, "new-connector.png", button(s, "New connector"))
def agent_connectors(s):
    a = first_agent(s)
    if a: page_shot(s, f"/agents/{a}/connectors", "agent-connectors.png")
def agent_voice(s):
    a = first_agent(s)
    if a: page_shot(s, f"/agents/{a}/voice", "voice.png", settle=3000)


# ---- workflows ---------------------------------------------------------------

def wf_runs(s): page_shot(s, "/workflows/executions", "all-runs.png")
def wf_prebuilt(s): page_shot(s, "/workflows/automations", "pre-built.png")
def wf_new(s):
    s.go("/workflows")
    dialog_shot(s, "create-workflow.png", s.page.get_by_role("button", name="New workflow").first)


def ai_message(s):
    s.go(f"/workflows/ai-message/{existing('AI_MESSAGE')}", settle=3500)
    # A local WhatsApp login expires, which leaves an error that readers won't see.
    s.page.get_by_text("Meta didn't accept it").evaluate_all("els => els.forEach(e => e.closest('[role=alert], p, div').remove())")
    s.shot("messages.png", content_area(s))


# ---- commerce ----------------------------------------------------------------

def connect_store(s, platform: str, file: str):
    s.go("/settings/ecommerce")
    s.click(s.page.get_by_role("button", name="Add store").first, pause=900)
    dialog = s.page.get_by_role("dialog").last
    s.click(dialog.get_by_text(platform, exact=True).first, pause=1500)
    s.shot(file, s.page.get_by_role("dialog").last, pad=2)
    s.page.keyboard.press("Escape")

def woo_connect(s): connect_store(s, "WooCommerce", "connect.png")
def magento_connect(s): connect_store(s, "Magento", "connect.png")
def catalog(s): page_shot(s, "/commerce/catalog", "catalog.png")
def orders(s): page_shot(s, "/commerce/orders", "orders.png")
def carts(s): page_shot(s, "/commerce/abandoned-carts", "abandoned-carts.png")
def product_feeds(s):
    s.go("/commerce/product-feeds")
    dialog_shot(s, "new-feed.png", button(s, "New feed"))
def instagram_media(s): page_shot(s, "/settings/instagram-media", "instagram-media.png", settle=3500)


# ---- reports -----------------------------------------------------------------

def reports_home(s): page_shot(s, "/reports", "dashboards.png", settle=3500)
def reports_new(s): page_shot(s, "/reports/new", "new-report.png", settle=3000)


# ---- workspace ---------------------------------------------------------------

def billing(s): page_shot(s, "/settings/billing", "billing.png", settle=3000)
def profile(s): page_shot(s, "/settings/profile/general", "profile.png")
def workspace_general(s): page_shot(s, "/settings/workspace/general", "workspace.png")
def meta_ads(s): page_shot(s, "/settings/integrations/ads", "meta-ads.png", settle=3500)
def conversations(s): page_shot(s, "/settings/workspace/conversations", "conversations.png")
def brand_kit(s): page_shot(s, "/settings/workspace/brand-kit", "brand-kit.png", settle=3000)
def integrations(s): page_shot(s, "/settings/integrations", "integrations.png")


# ---- deeper flows: template, popup, web campaign, email editor, workflow -------

def first_record_id(s, prefix: str) -> str | None:
    import re as _re
    m = _re.search(rf"({prefix}_[a-z0-9]+)", s.page.url)
    return m.group(1) if m else None


def wa_template_steps(s):
    """Create your template, then the design step, on one remembered draft. Never submits."""
    pg = s.page
    s.go("/settings/templates/whatsapp")
    s.click(button(s, "Create template"), pause=1200)
    s.click(pg.get_by_text("From scratch", exact=True).first, pause=2500)
    pg.get_by_placeholder("Order Confirmation").first.fill("Diwali sale offer")
    s.shot("create-your-template.png", content_area(s))
    draft = remember("wa_template")
    if draft:
        s.go(f"/settings/templates/whatsapp/{draft}", settle=3000)
    else:
        s.click(pg.get_by_role("button", name="Continue").first, pause=4000)
        pg.wait_for_url(lambda u: "/whatsapp/" in u and "/new" not in u, timeout=20000)
        remember("wa_template", pg.url.rstrip("/").split("/")[-1].split("?")[0])
        s.wait(1500)
    body = pg.locator("[contenteditable='true'], textarea").first
    body.click()
    pg.keyboard.press("Meta+A")
    pg.keyboard.type("Our Diwali sale is here: 20% off everything until Sunday. Tap below to shop the collection.", delay=4)
    s.wait(1200)
    s.shot("design-your-template.png", content_area(s))


def popup_sections(s):
    """The later sections of the New Popup dialog. Closes without creating anything."""
    pg = s.page
    s.go("/campaigns/opt-in/popups")
    s.click(button(s, "New Popup"), pause=1800)
    dialog = pg.get_by_role("dialog").last
    for text, file in [("Offer & Publish", "offer-and-publish.png")]:
        dialog.get_by_text(text, exact=True).first.scroll_into_view_if_needed()
        s.wait(700)
        s.shot(file, dialog, pad=2)
    pg.keyboard.press("Escape")


def web_campaign_steps(s):
    """Walks the web campaign wizard on one remembered draft and leaves with Save and exit."""
    pg = s.page
    draft = remember("web_campaign")
    if draft:
        s.go(f"/campaigns/web/{draft}", settle=3000)
    else:
        s.go("/campaigns/web")
        s.click(pg.get_by_role("button", name="New campaign").first, pause=4000)
        pg.wait_for_url(lambda u: "/campaigns/web/wcm_" in u, timeout=20000)
        remember("web_campaign", first_record_id(s, "wcm"))
        s.wait(1500)
    name = pg.get_by_label("Campaign name").first
    if name.count():
        name.fill("Board + bindings 10% off")
    for i, file in enumerate(["details.png", "offer.png", "trigger.png", "products.png", "discount.png", "display.png"]):
        if file == "products.png":
            # Smart picks needs no product list, so the wizard can move on.
            s.click(pg.get_by_text("Smart picks", exact=True).first, pause=1500)
            # Smart picks still needs one backup product before Next works.
            if pg.get_by_text("Add at least one fallback product").count() or "0 of 10" in pg.content():
                s.click(pg.get_by_role("button", name="Add product").first, pause=1800)
                s.click(pg.get_by_role("option", name="Anchor Bracelet Mens").first, pause=1500)
                pg.keyboard.press("Escape")
                s.wait(800)
        s.shot(file, content_area(s))
        if i < 5:
            s.click(pg.get_by_role("button", name="Next").first, pause=2500)
    s.click(pg.get_by_role("button", name="Save and exit").first, pause=2500)


def email_editor(s):
    pg = s.page
    s.go("/settings/templates/email")
    s.click(pg.get_by_text("Seasonal sale", exact=True).first, pause=3500)
    s.shot("editor.png", content_area(s))
    s.click(pg.get_by_text("Mobile", exact=True).first, pause=1500)
    s.shot("editor-mobile.png", content_area(s))


def open_workflow(s, name: str):
    s.go("/workflows")
    s.click(s.page.get_by_text(name, exact=True).first, pause=2500)
    wid = first_record_id(s, "wfl")
    s.go(f"/workflows/{wid}", settle=4000)


def wf_canvas(s):
    """A published workflow on the canvas, a step's settings, and the node palette.
    Nothing is saved: the settings close with Done unchanged and the palette with Escape."""
    pg = s.page
    open_workflow(s, "Order Created")
    s.shot("canvas.png", content_area(s))
    s.click(pg.get_by_text("Send email", exact=True).first, pause=2000)
    s.shot("step-settings.png", content_area(s))
    s.click(pg.get_by_role("button", name="Done").first, pause=1200)
    handle = pg.locator(".react-flow__node").filter(has_text="Send email").locator(".react-flow__handle.source").first
    b = handle.bounding_box()
    pg.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    pg.mouse.down()
    pg.mouse.move(b["x"] - 200, b["y"] + 170, steps=12)
    pg.mouse.up()
    s.wait(1500)
    s.shot("add-node.png", content_area(s))
    pg.keyboard.press("Escape")


def ch_telegram_page(s): channel_page(s, "Telegram", "telegram-channel.png")


# ---- start -----------------------------------------------------------------------

def signup_page(s):
    """The sign-up screen, as a signed-out visitor sees it."""
    ctx = s.page.context.browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
    out = Stage(ctx.new_page(), s.name)
    out.go("/signup", settle=2500)
    out.shot("sign-in.png")
    ctx.close()


def tour_app(s):
    s.go("/inbox", settle=2500)
    s.shot("app.png")


def phone_app(s):
    """Fufa at phone size, as it looks installed from the home screen."""
    browser = s.page.context.browser
    ctx = browser.new_context(viewport={"width": 390, "height": 760}, device_scale_factor=SCALE,
                              is_mobile=True, has_touch=True, storage_state=str(STATE))
    out = Stage(ctx.new_page(), s.name)
    out.go("/inbox", settle=3000)
    out.shot("phone-inbox.png")
    out.go("/more", settle=2500)
    out.shot("phone-more.png")
    ctx.close()


# ---- channels ----------------------------------------------------------------

def inbox_with_channels(s) -> str:
    """The settings path of the first inbox, which holds the connected channels."""
    s.go("/settings/inboxes", settle=2000)
    link = s.page.locator("a[href*='/settings/inboxes/ibx_']").first
    return link.get_attribute("href").split("/chn_")[0]


def channel_page(s, label: str, file: str):
    s.go("/settings/inboxes", settle=2000)
    href = s.page.locator("a[href*='/chn_']").filter(has_text=label).first.get_attribute("href")
    page_shot(s, href, file, settle=3000)


def inboxes(s) -> list[str]:
    s.go("/settings/inboxes", settle=2000)
    hrefs = s.page.locator("a[href*='/settings/inboxes/ibx_']").evaluate_all("els => els.map(e => e.getAttribute('href'))")
    return list(dict.fromkeys(h.split("/chn_")[0] for h in hrefs))


def open_add_channel(s, label: str = "Telegram"):
    """Opens Add channel on the first inbox whose list still offers `label`
    (an inbox drops a channel type from the list once it has one)."""
    for href in inboxes(s):
        s.go(href, settle=2000)
        s.click(s.page.get_by_role("button", name="Add channel").first, pause=1200)
        picker = s.page.get_by_role("dialog").last
        if picker.get_by_text(label, exact=True).count():
            return picker
        s.page.keyboard.press("Escape")
    raise RuntimeError(f"no inbox offers {label}")


def add_channel(s, label: str, file: str):
    picker = open_add_channel(s, label)
    s.click(picker.get_by_text(label, exact=True).first, pause=1800)
    s.shot(file, s.page.get_by_role("dialog").last, pad=2)
    s.page.keyboard.press("Escape")


def ch_picker(s):
    picker = open_add_channel(s, "Telegram")
    s.wait(800)
    s.shot("add-channel.png", picker, pad=2)
    s.page.keyboard.press("Escape")


def ch_email(s): add_channel(s, "Email", "connect-email.png")
def ch_telegram(s): add_channel(s, "Telegram", "connect-telegram.png")
def ch_phone(s): add_channel(s, "Phone / Voice", "add-voice-number.png")
def ch_phone_page(s): channel_page(s, os.environ.get("FUFA_CAPTURE_PHONE", "Fufa AI Demo"), "phone-channel.png")
def ch_whatsapp(s): channel_page(s, "WhatsApp", "whatsapp-channel.png")
def ch_instagram(s): channel_page(s, "Instagram", "instagram-channel.png")
def ch_live_chat(s): channel_page(s, "Live Chat", "live-chat-channel.png")
def ch_email_page(s):
    import re as _re
    s.go("/settings/inboxes", settle=2000)
    link = s.page.locator("a[href*='/chn_']").filter(has_text=_re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")).first
    page_shot(s, link.get_attribute("href"), "email-channel.png", settle=3000)


# ---- inbox, commerce, team ---------------------------------------------------

def reply_view(s):
    s.go("/inbox", settle=2500)
    s.click(s.page.get_by_text("I'm your shopping assistant", exact=False).first, pause=2500)
    s.shot("conversation.png", content_area(s))


def shopify_connect(s):
    s.go("/settings/ecommerce")
    s.click(s.page.get_by_role("button", name="Add store").first, pause=900)
    # Shopify opens the Shopify App Store in a new tab, so shoot the platform picker.
    s.wait(900)
    s.shot("connect.png", s.page.get_by_role("dialog").last, pad=2)
    s.page.keyboard.press("Escape")


def team_page(s): page_shot(s, "/settings/team", "team.png")
def team_invite(s):
    s.go("/settings/team")
    dialog_shot(s, "invite-member.png", button(s, "Invite member"))
def roles_select(s):
    s.go("/settings/team")
    s.click(button(s, "Invite member"), pause=1500)
    dialog = s.page.get_by_role("dialog").last
    b = dialog.bounding_box()  # measure first: the open list hides the dialog from role queries
    s.click(dialog.get_by_role("combobox").first, pause=900)
    s.shot("choose-role.png", {"x": b["x"] - 2, "y": b["y"] - 2, "width": b["width"] + 4, "height": b["height"] + 4})
    s.page.keyboard.press("Escape"); s.page.keyboard.press("Escape")


PAGES = {
    "create-a-workspace": ("start/create-a-workspace", shots(signup_page)),
    "tour": ("start/tour", shots(tour_app)),
    "install-on-your-phone": ("start/install-on-your-phone", shots(phone_app)),
    "email": ("channels/email", shots(ch_email, ch_email_page)),
    "telegram": ("channels/telegram", shots(ch_telegram, ch_telegram_page)),
    "phone": ("channels/phone", shots(ch_picker, ch_phone, ch_phone_page)),
    "whatsapp": ("channels/whatsapp", shots(ch_whatsapp)),
    "instagram": ("channels/instagram", shots(ch_instagram)),
    "live-chat": ("channels/live-chat", shots(ch_live_chat)),
    "reply": ("inbox/reply", shots(reply_view)),
    "shopify": ("commerce/shopify", shots(shopify_connect)),
    "team": ("workspace/team", shots(team_page, team_invite)),
    "roles": ("workspace/roles", shots(roles_select)),
    "create-an-agent": ("agents/create-an-agent", create_an_agent),
    "notifications": ("inbox/notifications", shots(notif_settings)),
    "views-and-assignment": ("inbox/views-and-assignment", shots(inbox_views)),
    "new-message": ("inbox/new-message", shots(compose)),
    "canned-responses": ("inbox/canned-responses", shots(canned_new)),
    "contacts": ("contacts/contacts", shots(contacts_list, contacts_add, contacts_import)),
    "tags": ("contacts/tags", shots(tags_new)),
    "attributes": ("contacts/attributes", shots(attrs_new)),
    "segments": ("contacts/segments", shots(segments_new)),
    "subscribers": ("contacts/subscribers", shots(subscribers)),
    "reviews": ("contacts/reviews", shots(reviews, reviews_import)),
    "send-a-campaign": ("campaigns/send-a-campaign", shots(send_a_campaign)),
    "call-campaigns": ("campaigns/call-campaigns", shots(call_steps, call_results)),
    "email-campaigns": ("campaigns/email-campaigns", shots(email_steps)),
    "whatsapp-templates":("campaigns/whatsapp-templates", shots(templates_list, templates_new, wa_template_steps)),
    "opt-in-popup": ("campaigns/opt-in-popup", shots(popups_list, popups_new, popup_sections)),
    "web-campaigns": ("campaigns/web-campaigns", shots(web_list, web_campaign_steps)),
    "email-templates": ("campaigns/email-templates", shots(email_list, email_new, email_editor)),
    "connectors": ("agents/connectors", shots(connectors_new, agent_connectors)),
    "voice": ("agents/voice", shots(agent_voice)),
    "how-workflows-run": ("workflows/how-workflows-run", shots(wf_runs)),
    "automations": ("workflows/automations", shots(wf_prebuilt)),
    "create-a-workflow": ("workflows/create-a-workflow", shots(wf_new, wf_canvas)),
    "ai-messages": ("workflows/ai-messages", shots(ai_message)),
    "product-feeds": ("commerce/product-feeds", shots(product_feeds)),
    "instagram-media": ("commerce/instagram-media", shots(instagram_media)),
    "meta-ads": ("workspace/meta-ads", shots(meta_ads)),
    "woocommerce": ("commerce/woocommerce", shots(woo_connect)),
    "magento": ("commerce/magento", shots(magento_connect)),
    "catalog": ("commerce/catalog", shots(catalog, orders, carts)),
    "reports-and-dashboards": ("reports/reports-and-dashboards", shots(reports_home, reports_new)),
    "billing": ("workspace/billing", shots(billing)),
    "settings": ("workspace/settings", shots(profile, workspace_general, conversations, brand_kit)),
    "integrations": ("workspace/integrations", shots(integrations)),
}


CLIPS_ON = "--no-clips" not in sys.argv


def main():
    wanted = [a for a in sys.argv[1:] if not a.startswith("--")] or list(PAGES)
    if EMAIL == TEST_EMAIL and not TEST_OTP and not STATE.exists():
        sys.exit("Set FUFA_CAPTURE_OTP to the test user's code, or FUFA_CAPTURE_EMAIL to your own local account.")
    if EMAIL != TEST_EMAIL and not NAMES:
        sys.exit("Set FUFA_CAPTURE_NAMES to the real names to swap, so none end up in a public screenshot.")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx, page = sign_in(p, browser)
        for key in wanted:
            folder, run = PAGES[key]
            print(key)
            run(Stage(page, folder))
        ctx.storage_state(path=str(STATE))
        browser.close()


if __name__ == "__main__":
    main()
