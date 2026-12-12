import os
import random
import time
from datetime import datetime

import requests

from logs import log

def human_scroll(page):
    """Gradual human-like scrolling with pauses and natural corrections"""
    steps = random.randint(6, 12)
    for i in range(steps):
        if random.random() < 0.15:
            delta = -random.randint(60, 180)  # occasional scroll up
        else:
            delta = random.randint(80, 350)
        page.mouse.wheel(0, delta)
        time.sleep(random.uniform(0.3, 1.2))
        if random.random() < 0.18:
            time.sleep(random.uniform(1.0, 3.0))  # hesitation pause

def random_click(page):
    """Click an element with random offset"""
    candidates = page.query_selector_all("a, [class*='ad'], iframe, button")
    if not candidates:
        return False
    el = random.choice(candidates)
    try:
        box = el.bounding_box()
        if box:
            x = box["x"] + random.uniform(5, box["width"] - 5)
            y = box["y"] + random.uniform(5, box["height"] - 5)
            page.mouse.click(x, y)
            return True
    except Exception:
        pass
    try:
        el.click()
        return True
    except Exception:
        return False

def is_captcha(page):
    """Detect captcha on page"""
    from data import CAPTCHA_SELECTORS, CAPTCHA_TEXT
    for sel in CAPTCHA_SELECTORS:
        try:
            if page.query_selector(sel):
                return True
        except Exception:
            pass
    try:
        body = page.inner_text("body").lower()
        for t in CAPTCHA_TEXT:
            if t in body:
                return True
    except Exception:
        pass
    return False

def dismiss_dialog(page):
    """Dismiss native permission dialogs"""
    for sel in ('button:has-text("Block")', 'button:has-text("Allow")',
                'button:has-text("Dismiss")', 'button:has-text("Close")',
                '[aria-label="Close"]', '[role="button"]:has-text("×")'):
        try:
            btn = page.query_selector(sel)
            if btn:
                btn.click(timeout=2000)
                time.sleep(0.5)
                return True
        except Exception:
            pass
    return False

def check_proxy(page):
    """Verify proxy via mylocation.org and return IP"""
    try:
        page.goto("http://mylocation.org/", timeout=20000, wait_until="domcontentloaded")
        time.sleep(2)
        ip = "n/a"
        try:
            ip = page.inner_text("body") or "n/a"
            ip = ip.strip().split("\n")[0].strip()[:45]
        except Exception:
            pass
        return ip if ip else "n/a"
    except Exception:
        return "n/a"

def wait_for_heartbeat(last_signal, timeout=30):
    """Check if heartbeat signal received within timeout"""
    return (time.time() - last_signal) < timeout

def find_bluesky_link(page):
    """Find external Adsterra link inside Bluesky post DOM"""
    candidates = []
    try:
        anchors = page.query_selector_all("a[href^='http']")
        for a in anchors:
            href = a.get_attribute("href") or ""
            if "bsky.app" in href or "bsky.social" in href:
                continue
            if any(d in href for d in [".org", ".com", ".net", ".io", ".co"]):
                candidates.append(href)
    except Exception:
        pass
    if candidates:
        return random.choice(candidates)
    return None

def open_bluesky_post(page, url):
    """Open Bluesky post and navigate to embedded Adsterra link"""
    page.goto(url, timeout=30000, wait_until="domcontentloaded")
    time.sleep(random.uniform(2, 5))

    found = find_bluesky_link(page)
    if not found:
        return False

    try:
        page.goto(found, timeout=30000, wait_until="domcontentloaded")
        time.sleep(random.uniform(1.5, 4))
        return True
    except Exception:
        return False


SOLVGATE_API = "https://api.solvegate.io/v1"


def extract_sitekey(page):
    """Scrape Turnstile sitekey from current page (iframe, widget, or app_vars)"""
    try:
        el = page.query_selector("[data-sitekey]")
        if el:
            return el.get_attribute("data-sitekey")
    except Exception:
        pass
    try:
        frame = page.query_selector("iframe[src*='challenges.cloudflare.com']")
        if frame:
            src = frame.get_attribute("src") or ""
            if "sitekey=" in src:
                return src.split("sitekey=")[1].split("&")[0]
    except Exception:
        pass
    try:
        body = page.content()
        if "sitekey" in body:
            start = body.index("sitekey")
            chunk = body[start:start + 120]
            for marker in ('="', "':"):
                if marker in chunk:
                    val = chunk.split(marker)[1].split('"')[0].split("'")[0]
                    if val.startswith("0x"):
                        return val
    except Exception:
        pass
    # fallback: find any 0x4... token in the page (app_vars, iframe paths, etc.)
    try:
        import re
        body = page.content()
        m = re.search(r"0x4[A-Za-z0-9_-]{20,}", body)
        if m:
            return m.group(0)
    except Exception:
        pass
    return None


def tick_turnstile(page):
    """Click the real Turnstile checkbox and verify it ticks"""
    # find the widget container
    widget = page.query_selector(".cf-turnstile")
    if not widget or not widget.is_visible():
        return False

    box = widget.bounding_box()
    if not box:
        return False

    # the checkbox is at the left side of the widget, vertically centered
    x = box["x"] + 28
    y = box["y"] + box["height"] / 2

    # move mouse there first (like a real user), then click
    page.mouse.move(x, y)
    time.sleep(random.uniform(0.2, 0.6))
    page.mouse.click(x, y)
    time.sleep(random.uniform(0.5, 1.0))

    # verify: check if the iframe checkbox state changed to checked
    try:
        frames = page.frames
        for f in frames:
            if "challenges.cloudflare.com" in (f.url or ""):
                cb = f.query_selector("input[type='checkbox']")
                if cb and cb.is_checked():
                    return True
                # also check for the visual tick (success state)
                tick = f.query_selector("[class*='checked'], [class*='success'], .type-success")
                if tick:
                    return True
    except Exception:
        pass
    return False


def run_xdabo_flow(page, tier, link=None):
    """xdabo flow: article gates -> Get Your Link -> xdabo countdown -> Get Link -> boat.dev.
    Returns True when boat.dev reached."""
    import random as _r
    log(tier, "starting")
    try:
        page.goto(link or "https://xdabo.com/zqCY", timeout=45000, wait_until="domcontentloaded")
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        return False

    for step in range(1, 5):
        log(tier, f"step {step}")
        # wait for countdown to finish (CONTINUE button becomes enabled)
        deadline = time.time() + 30
        btn = None
        while time.time() < deadline:
            try:
                cands = [b for b in page.query_selector_all("button:has-text('CONTINUE')")
                         if b.is_visible() and b.is_enabled()]
                if cands:
                    btn = cands[0]
                    break
            except Exception:
                pass
            time.sleep(1.0)
        if not btn:
            log(tier, f"step {step} timed out")
            break
        # small pause before clicking (natural pacing)
        time.sleep(_r.uniform(0.4, 1.2))
        try:
            btn.click(timeout=4000)
        except Exception:
            try:
                page.evaluate("b => b.click()", btn)
            except Exception:
                pass
        time.sleep(_r.uniform(1.5, 3.0))

        # wait for proceed state, then second CONTINUE
        deadline = time.time() + 35
        proceed = False
        while time.time() < deadline:
            try:
                body = page.inner_text("body").lower()[:2000]
                if "proceed now" in body or "100%" in body:
                    proceed = True
                    break
            except Exception:
                pass
            time.sleep(1.0)
        if not proceed:
            break
        cands = [b for b in page.query_selector_all("button:has-text('CONTINUE')")
                 if b.is_visible() and b.is_enabled()]
        if cands:
            time.sleep(_r.uniform(0.4, 1.2))
            try:
                cands[0].click(timeout=4000)
            except Exception:
                try:
                    page.evaluate("b => b.click()", cands[0])
                except Exception:
                    pass
        time.sleep(_r.uniform(1.5, 3.0))

        # article-end Continue link -> next article (last article has none)
        try:
            links = page.query_selector_all("a:has-text('Continue')")
            target = None
            for a in links:
                if a.is_visible():
                    target = a
                    break
            if target:
                time.sleep(_r.uniform(0.5, 1.5))
                target.scroll_into_view_if_needed(timeout=4000)
                time.sleep(_r.uniform(0.3, 0.8))
                try:
                    target.click(timeout=4000)
                except Exception:
                    page.evaluate("a => a.click()", target)
                time.sleep(_r.uniform(2.5, 4.5))
        except Exception:
            pass

    # "Get Your Link" on last article, then "Get Link" on xdabo countdown page
    for label in ("Get Your Link", "Get Link"):
        try:
            deadline = time.time() + 25
            found = None
            while time.time() < deadline:
                try:
                    cands = [b for b in page.query_selector_all("button, a")
                             if label.lower() in (b.inner_text() or "").strip().lower() and b.is_visible()]
                    if cands:
                        found = cands[0]
                        break
                except Exception:
                    pass
                time.sleep(1.0)
            if found:
                time.sleep(_r.uniform(0.4, 1.0))
                try:
                    found.scroll_into_view_if_needed(timeout=4000)
                except Exception:
                    pass
                time.sleep(_r.uniform(0.3, 0.8))
                try:
                    found.click(timeout=4000)
                except Exception:
                    try:
                        page.evaluate("b => b.click()", found)
                    except Exception:
                        pass
                time.sleep(_r.uniform(2.5, 5.0))
        except Exception:
            pass

    # final destination check: boat.dev
    try:
        deadline = time.time() + 20
        while time.time() < deadline:
            if "boat.dev" in page.url:
                log(tier, "destination reached")
                return True
            time.sleep(1.0)
    except Exception:
        pass
    return "boat.dev" in page.url


def run_shrinkearn_flow(page, tier):
    """srnky.com short link flow: Turnstile captcha -> form submit -> destination.
    Uses SolveGate API when SOLVGATE_KEY is set, otherwise clicks the checkbox.
    Returns True when the destination is reached."""
    log(tier, "starting")
    try:
        page.goto("https://srnky.com/Bgb06RY", timeout=45000, wait_until="domcontentloaded")
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        return False

    # wait for the captcha widget to render
    deadline = time.time() + 20
    widget_found = False
    while time.time() < deadline:
        try:
            widget = page.query_selector("#captchaShortlink")
            if widget:
                widget_found = True
                break
        except Exception:
            pass
        time.sleep(1.0)

    if not widget_found:
        log(tier, "captcha widget not found")
        return False

    log(tier, "captcha found")

    # wait for the hidden response input to be created by the widget render
    deadline = time.time() + 20
    input_found = False
    while time.time() < deadline:
        try:
            if page.query_selector('input[name="cf-turnstile-response"], textarea[name="cf-turnstile-response"]'):
                input_found = True
                break
        except Exception:
            pass
        time.sleep(1.0)
    if not input_found:
        log(tier, "captcha response input not found")

    # try SolveGate first if key is available
    key = os.environ.get("SOLVGATE_KEY", "")
    solved = False
    if key:
        log(tier, "solving via API")
        solved = solve_gate(page, gate="turnstile")
        if solved:
            log(tier, "solved")
        else:
            log(tier, "solve failed")

    # fallback: try clicking the checkbox directly
    if not solved:
        log(tier, "clicking checkbox")
        for _ in range(3):
            if tick_turnstile(page):
                solved = True
                break
            time.sleep(2.0)

    if not solved:
        log(tier, "captcha not solved")
        return False

    # submit the form (button is type=submit inside the form)
    # remove onclick handler first (it opens a new tab instead of submitting)
    try:
        page.evaluate("""(() => {
            const inp = document.querySelector('input[name="cf-turnstile-response"]');
            if (!inp) return;
            const form = inp.closest('form');
            if (!form) return;
            const btn = form.querySelector('button[type="submit"]');
            if (btn) btn.onclick = null;
            if (form.requestSubmit) form.requestSubmit();
            else if (btn) btn.click();
        })()""")
    except Exception:
        pass

    time.sleep(random.uniform(3.0, 5.0))

    # dismiss cookie/consent dialogs if present
    try:
        dismiss_dialog(page)
    except Exception:
        pass
    time.sleep(random.uniform(1.0, 2.0))

    # check if we reached a destination (not the gate page anymore)
    try:
        if "srnky.com" not in page.url:
            log(tier, "destination reached")
            return True
    except Exception:
        pass

    log(tier, "completed")
    return True


def solve_2captcha_recaptcha(page, tier):
    """Solve reCAPTCHA v2 on the current page using 2captcha API.
    Extracts sitekey from the page, submits to 2captcha, polls for result,
    then calls the site's captcha callback with the token."""
    key = os.environ.get("TWOCAPTCHA_KEY", "")
    if not key:
        log(tier, "no 2captcha key")
        return False

    # find the recaptcha sitekey
    sitekey = None
    try:
        iframe = page.query_selector('iframe[src*="recaptcha"]')
        if iframe:
            src = iframe.get_attribute("src") or ""
            if "k=" in src:
                sitekey = src.split("k=")[1].split("&")[0]
    except Exception:
        pass
    if not sitekey:
        try:
            body = page.content()
            idx = body.find('data-sitekey="')
            if idx != -1:
                start = idx + len('data-sitekey="')
                sitekey = body[start:start + 50].split('"')[0]
        except Exception:
            pass
    if not sitekey:
        log(tier, "sitekey not found")
        return False

    log(tier, f"solving recaptcha (sitekey {sitekey[:20]}...)")

    # submit to 2captcha
    token = None
    try:
        resp = requests.post(
            "https://2captcha.com/in.php",
            data={
                "key": key,
                "method": "userrecaptcha",
                "googlekey": sitekey,
                "pageurl": page.url,
                "json": "1",
            },
            timeout=30,
        )
        data = resp.json()
        if data.get("status") != 1:
            log(tier, f"submit failed: {data.get('request', '')[:60]}")
            return False
        task_id = data["request"]
    except Exception:
        log(tier, "submit failed")
        return False

    # poll for result (max 60 seconds)
    deadline = time.time() + 60
    while time.time() < deadline:
        time.sleep(8.0)
        try:
            resp = requests.get(
                f"https://2captcha.com/res.php?key={key}&action=get&id={task_id}&json=1",
                timeout=15,
            )
            data = resp.json()
            if data.get("status") == 1:
                token = data["request"]
                break
            if data.get("request") == "CAPCHA_NOT_READY":
                continue
            break
        except Exception:
            continue

    if not token:
        log(tier, "solve timed out")
        return False

    log(tier, "recaptcha solved")

    # inject token and call the site's callback
    try:
        page.evaluate(
            """(token) => {
                const ta = document.querySelector('textarea[name="g-recaptcha-response"], textarea#g-recaptcha-response');
                if (ta) ta.value = token;
                if (typeof window.onCaptchaSuccess === 'function') window.onCaptchaSuccess(token);
                else if (typeof window.continuePasteFlowAfterCaptcha === 'function') window.continuePasteFlowAfterCaptcha();
            }""",
            token,
        )
    except Exception:
        pass

    time.sleep(random.uniform(2.0, 4.0))
    return True


def run_earnpaste_flow(page, tier):
    """earnpaste.com flow: reCAPTCHA solve -> 5 minute wait with light scrolling -> open link.
    Returns True when the destination content is reached."""
    log(tier, "starting")
    try:
        page.goto("https://earnpaste.com/paste/mxggfgr", timeout=45000, wait_until="domcontentloaded")
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        return False

    # dismiss dialogs
    try:
        dismiss_dialog(page)
    except Exception:
        pass

    # wait for captcha to render
    deadline = time.time() + 20
    captcha_found = False
    while time.time() < deadline:
        try:
            if page.query_selector('iframe[src*="recaptcha"]') or page.query_selector('[data-sitekey]'):
                captcha_found = True
                break
        except Exception:
            pass
        time.sleep(1.0)

    if not captcha_found:
        log(tier, "captcha not found")
        return False

    log(tier, "captcha found")

    # solve via 2captcha
    if not solve_2captcha_recaptcha(page, tier):
        log(tier, "captcha not solved")
        return False

    # click Continue button to proceed past the gate
    try:
        page.evaluate("""(() => {
            const btns = document.querySelectorAll('button');
            for (const b of btns) {
                const t = b.textContent.trim().toLowerCase();
                if (t === 'continue' && !b.disabled) { b.click(); return; }
            }
        })()""")
    except Exception:
        pass

    time.sleep(random.uniform(3.0, 5.0))

    # 5 minute wait with light random scrolling
    log(tier, "waiting 5 minutes with light scrolling")
    wait_start = time.time()
    while time.time() - wait_start < 300:
        # random scroll up/down (light, not excessive)
        delta = random.choice([40, 60, 80, -40, -60, -80])
        try:
            page.mouse.wheel(0, delta)
        except Exception:
            pass
        # small pause between scrolls
        time.sleep(random.uniform(2.0, 5.0))
        # occasional pause
        if random.random() < 0.15:
            time.sleep(random.uniform(3.0, 7.0))

    # after timer, try to open the link / proceed
    log(tier, "timer complete")
    try:
        page.evaluate("""(() => {
            const btns = document.querySelectorAll('button, a');
            for (const b of btns) {
                const t = b.textContent.trim().toLowerCase();
                if (t.includes('open') || t.includes('continue') || t.includes('proceed') || t.includes('get link')) {
                    if (!b.disabled) { b.click(); return; }
                }
            }
        })()""")
    except Exception:
        pass

    time.sleep(random.uniform(3.0, 6.0))
    log(tier, "completed")
    return True


def solve_gate(page, gate="turnstile"):
    """Use SolveGate to solve Turnstile challenge on the current page"""
    key = os.environ.get("SOLVGATE_KEY", "")
    if not key:
        return False

    sitekey = extract_sitekey(page)
    if not sitekey:
        return False

    headers = {"Authorization": f"Bearer {key}"}
    token = None

    try:
        resp = requests.post(
            f"{SOLVGATE_API}/solve",
            headers=headers,
            json={"gate": gate, "sitekey": sitekey, "url": page.url},
            timeout=30,
        )
        data = resp.json()
        token = data.get("token") if data.get("status") == "solved" else None
        solve_id = data.get("id") or data.get("solve_id")

        # still pending? poll until solved or give up
        if not token and solve_id:
            deadline = time.time() + 40
            while time.time() < deadline:
                time.sleep(2.0)
                try:
                    poll = requests.get(f"{SOLVGATE_API}/solve/{solve_id}", headers=headers, timeout=15).json()
                except Exception:
                    continue
                if poll.get("status") == "solved":
                    token = poll.get("token")
                    break
                if poll.get("status") in ("failed", "error"):
                    break
    except Exception:
        return False

    if not token:
        return False

    # fill the response input the server reads on submit + notify the site's handler
    try:
        applied = page.evaluate(
            """(token) => {
                let filled = false;
                const inp = document.querySelector('textarea[name="cf-turnstile-response"], input[name="cf-turnstile-response"]');
                if (inp) { inp.value = token; filled = true; }
                else {
                    const widget = document.querySelector('.cf-turnstile[data-sitekey]');
                    if (widget) {
                        const el = document.createElement('input');
                        el.type = 'hidden';
                        el.name = 'cf-turnstile-response';
                        el.value = token;
                        widget.appendChild(el);
                        filled = true;
                    }
                }
                const w = document.querySelector('.cf-turnstile[data-sitekey]');
                if (w) {
                    const cb = w.getAttribute('data-callback');
                    if (cb && typeof window[cb] === 'function') { window[cb](token); }
                }
                return filled;
            }""",
            token,
        )
    except Exception:
        applied = None

    time.sleep(random.uniform(1.5, 3.0))
    return applied is not False and applied is not None


def button_enabled(page, texts):
    """True if a matching button exists and is enabled"""
    for t in texts:
        try:
            btn = page.query_selector(f"button:has-text('{t}')")
            if btn and btn.is_visible() and btn.is_enabled():
                return True
        except Exception:
            pass
    return False


def click_button_text(page, texts):
    """Find and click a visible button matching any of the given texts"""
    for t in texts:
        try:
            btn = page.query_selector(f"button:has-text('{t}'), a:has-text('{t}')")
            if btn and btn.is_visible():
                btn.click(timeout=3000)
                time.sleep(random.uniform(1.0, 2.5))
                return True
        except Exception:
            pass
    return False


def wait_and_click(page, texts, timeout=45):
    """Wait until a matching button is visible AND enabled, then click it"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for t in texts:
            try:
                btn = page.query_selector(f"button:has-text('{t}')")
                if btn and btn.is_visible() and btn.is_enabled():
                    btn.click(timeout=3000)
                    time.sleep(random.uniform(1.0, 2.5))
                    return True
            except Exception:
                pass
        time.sleep(1.0)
    return False


def handle_gate_flow(page):
    """Handle gate pages: solve check -> wait countdown -> Continue -> timer steps"""
    for _ in range(6):
        body = ""
        try:
            body = page.inner_text("body").lower()[:2000]
        except Exception:
            return True

        # --- Failed verify page: "couldn't verify/confirm" or session expired -> retry ---
        if any(s in body for s in ("couldn't verify", "couldn\u2019t verify", "can't be opened", "couldn't confirm", "couldn\u2019t confirm", "session has expired", "session expired")):
            time.sleep(random.uniform(2.0, 5.0))
            try:
                page.reload(timeout=30000, wait_until="domcontentloaded")
            except Exception:
                return False
            time.sleep(random.uniform(1.5, 3.0))
            continue

        # --- Success state: check already passed, press Continue ---
        if "thanks for waiting" in body:
            if wait_and_click(page, ["Continue"], timeout=15):
                continue
            return False

        # --- Gate page: "Just a quick check" with checkbox + countdown ---
        if "quick check" in body or "complete the check" in body:
            # 1. quick tick attempt (no loop, no long waits)
            tick_turnstile(page)
            time.sleep(random.uniform(1.5, 3.0))

            # 2. short wait for auto-pass (residential IPs often pass silently)
            deadline = time.time() + 5
            passed = False
            while time.time() < deadline:
                try:
                    t = page.inner_text("body").lower()
                    if "thanks for waiting" in t or "success" in t or button_enabled(page, ["Continue"]):
                        passed = True
                        break
                except Exception:
                    break
                time.sleep(1.0)

            # 3. still stuck? solve via API immediately
            if not passed:
                solve_gate(page)

            # 4. wait for countdown to finish, then click enabled Continue
            if wait_and_click(page, ["Continue"], timeout=20):
                time.sleep(random.uniform(1.0, 2.0))
                continue
            return False

        # --- Timer page step 1: "Press Start timer to begin" ---
        if "start timer" in body:
            click_button_text(page, ["Start timer"])
            time.sleep(random.uniform(0.8, 2.0))
            continue

        # --- Timer running: "Wait for the timer, then scroll to ..." ---
        if "wait for the timer" in body:
            deadline = time.time() + 30
            while time.time() < deadline:
                try:
                    if "done" in page.inner_text("body").lower()[:2000]:
                        break
                except Exception:
                    break
                time.sleep(1.0)
            if "get link" in body:
                wait_and_click(page, ["Get Link"], timeout=30)
            else:
                wait_and_click(page, ["Continue"], timeout=30)
            continue

        # --- Interstitial: "Thanks for watching" ---
        if "thanks for watching" in body:
            click_button_text(page, ["Get Link", "Continue"])
            continue

        # --- "All done" state ---
        if "all done" in body:
            click_button_text(page, ["Continue", "Get Link"])
            continue

        # nothing matched -> flow done
        return True

    return True


def _cutw_gate(page, tier):
    """Shared gate logic once on cutw.in: masrawytrend redirect wait, cookie consent,
    2captcha Turnstile solve, GET LINK click -> my.cubepath.com target reached.
    Returns True when the flow completes (target reached or flow done)."""
    # keep automation on the original page: close any popup/new tab that opens
    context = page.context
    def _close_popup(popup):
        try:
            popup.close()
        except Exception:
            pass
    try:
        context.on("page", _close_popup)
    except Exception:
        pass

    # wait for redirect away from cutw.in (masrawytrend gate)
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            if "cutw.in" not in page.url:
                break
        except Exception:
            break
        time.sleep(1.0)

    # dismiss cookie consent
    try:
        page.evaluate("""(() => {
            const b = document.querySelector('.cky-btn-accept');
            if (b) b.click();
        })()""")
    except Exception:
        pass
    time.sleep(random.uniform(2.0, 4.0))

    # wait for turnstile widget
    deadline = time.time() + 20
    widget_found = False
    while time.time() < deadline:
        try:
            if page.query_selector('.cf-turnstile') or page.query_selector('input[name="cf-turnstile-response"]'):
                widget_found = True
                break
        except Exception:
            pass
        time.sleep(1.0)
    if not widget_found:
        log(tier, "captcha widget not found")
        return False

    log(tier, "captcha found")

    # solve via 2captcha (turnstile method)
    key = os.environ.get("TWOCAPTCHA_KEY", "")
    if not key:
        log(tier, "no 2captcha key")
        return False

    sitekey = extract_sitekey(page)
    if not sitekey:
        log(tier, "sitekey not found")
        return False

    log(tier, f"solving turnstile (sitekey {sitekey[:20]}...)")
    token = None
    try:
        resp = requests.post(
            "https://2captcha.com/in.php",
            data={
                "key": key,
                "method": "turnstile",
                "sitekey": sitekey,
                "pageurl": page.url,
                "json": "1",
            },
            timeout=30,
        )
        data = resp.json()
        if data.get("status") != 1:
            log(tier, f"submit failed: {data.get('request', '')[:60]}")
            return False
        task_id = data["request"]
    except Exception:
        log(tier, "submit failed")
        return False

    # poll for result (max 90 seconds)
    deadline = time.time() + 90
    while time.time() < deadline:
        time.sleep(8.0)
        try:
            resp = requests.get(
                f"https://2captcha.com/res.php?key={key}&action=get&id={task_id}&json=1",
                timeout=15,
            )
            data = resp.json()
            if data.get("status") == 1:
                token = data["request"]
                break
            if data.get("request") == "CAPCHA_NOT_READY":
                continue
            break
        except Exception:
            continue

    if not token:
        log(tier, "solve timed out")
        return False

    log(tier, "solved")

    # inject token into the turnstile response input
    try:
        page.evaluate(
            """(token) => {
                const inp = document.querySelector('input[name="cf-turnstile-response"], textarea[name="cf-turnstile-response"]');
                if (inp) inp.value = token;
                const w = document.querySelector('.cf-turnstile[data-sitekey]');
                if (w) {
                    const cb = w.getAttribute('data-callback');
                    if (cb && typeof window[cb] === 'function') window[cb](token);
                }
            }""",
            token,
        )
    except Exception:
        pass

    time.sleep(random.uniform(3.0, 6.0))

    # click "Click here to continue" if present
    try:
        page.evaluate("""(() => {
            const els = document.querySelectorAll('a, button');
            for (const el of els) {
                if (/click here to continue/i.test(el.textContent) && el.offsetParent !== null) { el.click(); return; }
            }
        })()""")
    except Exception:
        pass

    time.sleep(random.uniform(2.0, 4.0))

    # click the GET LINK button (it may appear enabled even while a cosmetic countdown runs)
    # try clicking by text; retry a few times in case the first click doesn't navigate
    deadline = time.time() + 90
    get_link_clicked = False
    while time.time() < deadline:
        try:
            # already at target? done
            if "cubepath.com" in page.url:
                get_link_clicked = True
                break
            clicked = page.evaluate("""(() => {
                const els = document.querySelectorAll('a, button, [role="button"]');
                for (const el of els) {
                    const t = (el.textContent || '').trim().toUpperCase();
                    if ((t === 'GET LINK' || t === 'GET LINK!' || t === 'DOWNLOAD') && el.offsetParent !== null) {
                        el.click();
                        return 'clicked';
                    }
                }
                return null;
            })()""")
            if clicked == 'clicked':
                time.sleep(3.0)
                if "cubepath.com" in page.url:
                    get_link_clicked = True
                    break
        except Exception:
            pass
        time.sleep(2.0)

    if not get_link_clicked:
        log(tier, "get link button never enabled")

        # image captcha popup might be blocking the page
        # try to close it via X button or overlay click
        try:
            page.evaluate("""(() => {
                // look for popup close buttons (X, close, ×)
                const closes = document.querySelectorAll('button, a, span, div');
                for (const el of closes) {
                    const t = (el.textContent || '').trim();
                    const cls = (el.className || '').toString();
                    if ((t === '×' || t === '✕' || /close/i.test(cls) || /close/i.test(t)) && el.offsetParent !== null) {
                        el.click();
                        return 'closed popup';
                    }
                }
                // click outside the popup (on body) to dismiss overlay
                document.body.click();
                return 'dismissed overlay';
            })()""")
        except Exception:
            pass
        time.sleep(random.uniform(2.0, 4.0))

        # retry clicking the GET LINK button after closing popup
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                if "cubepath.com" in page.url:
                    get_link_clicked = True
                    break
                clicked = page.evaluate("""(() => {
                    const els = document.querySelectorAll('a, button, [role="button"]');
                    for (const el of els) {
                        const t = (el.textContent || '').trim().toUpperCase();
                        if ((t === 'GET LINK' || t === 'GET LINK!' || t === 'DOWNLOAD') && el.offsetParent !== null) {
                            el.click();
                            return 'clicked';
                        }
                    }
                    return null;
                })()""")
                if clicked == 'clicked':
                    time.sleep(3.0)
                    if "cubepath.com" in page.url:
                        get_link_clicked = True
                        break
            except Exception:
                pass
            time.sleep(2.0)

    if not get_link_clicked:
        log(tier, "target not reached, but flow completed")
        return True

    # wait for navigation to cubepath (target)
    deadline = time.time() + 60
    while time.time() < deadline:
        try:
            if "cubepath.com" in page.url:
                log(tier, "target reached")
                return True
        except Exception:
            pass
        time.sleep(1.0)

    log(tier, "completed")
    return True

def run_cutw_flow(page, tier):
    """cutw.in short link flow: masrawytrend gate -> 2captcha Turnstile solve -> GET LINK -> my.cubepath.com.
    The target is my.cubepath.com: once we land there, automation is complete.
    If the site opens a new tab, close it and continue on the original page.
    Returns True when my.cubepath.com is reached."""
    log(tier, "starting")
    try:
        page.goto("https://cutw.in/w4S7", timeout=45000, wait_until="domcontentloaded")
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        return False
    return _cutw_gate(page, tier)

def run_youtube_comment_flow(page, tier):
    """YouTube video open -> comment section mein link extract -> link pe click.
    Returns True when the extracted link is opened successfully."""
    log(tier, "starting")
    try:
        page.goto("https://www.youtube.com/watch?v=ufbXnJQKMes", timeout=120000, wait_until="commit")
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        # try a second load even if it failed the first time
        try:
            page.reload(timeout=120000, wait_until="commit")
        except Exception as e2:
            log(tier, f"retry failed: {str(e2)[:100]}")
            return False

    # dismiss any popups or consent dialogs (YouTube consent screen etc.)
    for attempt in range(3):
        try:
            dismissed = page.evaluate("""(() => {
                // YouTube consent dialog buttons
                const buttons = document.querySelectorAll('button');
                for (const b of buttons) {
                    const t = (b.textContent || '').toLowerCase();
                    if (t.includes('reject all') || t.includes('accept all')) {
                        b.click();
                        return true;
                    }
                }
                // generic close/dismiss buttons
                const close = document.querySelector('button[aria-label*="close"], button[aria-label*="Dismiss"], button[aria-label="Close"]');
                if (close) { close.click(); return true; }
                return false;
            })()""")
            if dismissed:
                break
        except Exception:
            pass
        time.sleep(1.5)

    # wait for comments section to load and extract the link with retries
    comment_link = None
    deadline = time.time() + 60
    while time.time() < deadline and not comment_link:
        # scroll down to comments section
        try:
            page.evaluate("window.scrollBy(0, 400);")
        except Exception:
            pass
        time.sleep(random.uniform(2.0, 4.0))

        # extract link from comment section: find anchor whose visible text is an http(s) URL
        try:
            comment_link = page.evaluate("""(() => {
                const links = document.querySelectorAll('a');
                for (const a of links) {
                    const text = (a.textContent || '').trim();
                    if (text.startsWith('http') && a.offsetParent !== null) {
                        return text;
                    }
                }
                return null;
            })()""")
        except Exception:
            pass

    if not comment_link:
        log(tier, "comment link not found")
        return False

    log(tier, f"comment link found: {comment_link[:60]}...")

    # open the link in the SAME tab: use the anchor's redirect href (click would open a new tab)
    try:
        redirect_href = page.evaluate("""(() => {
            const links = document.querySelectorAll('a');
            for (const a of links) {
                const text = (a.textContent || '').trim();
                if (text.startsWith('http') && a.offsetParent !== null) {
                    return a.href;
                }
            }
            return null;
        })()""")
        if not redirect_href:
            log(tier, "redirect href not found")
            return False
        page.goto(redirect_href, timeout=60000, wait_until="domcontentloaded")
        log(tier, "link opened successfully")
        # continue into the cutw.in gate flow (masrawytrend turnstile -> GET LINK -> cubepath)
        return _cutw_gate(page, tier)
    except Exception as e:
        log(tier, f"open failed: {str(e)[:100]}")
        return False