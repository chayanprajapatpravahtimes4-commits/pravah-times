"""Har post ke liye HTML/CSS se Pravah Times news card banata hai, phir bot.py chalata hai."""
import base64
import math
import datetime as dt
import html
import os
import re
import sys
import time

import requests

import bot

LOGO = "https://pravahtimes.com/wp-content/uploads/2026/07/cropped-WhatsApp-Image-2026-07-02-at-4.54.55-PM.jpeg"
STYLES = [  # (link ka hissa, label, rang)
    ("cricket", "क्रिकेट", "#00C27A"),
    ("sports", "खेल", "#00C27A"),
    ("indore", "इंदौर", "#A855F7"),
    ("madhya-pradesh", "मध्य प्रदेश", "#FF8A00"),
    ("world", "दुनिया", "#2F9BFF"),
    ("india-news", "देश", "#FF3B4E"),
    ("business", "कारोबार", "#14B8A6"),
    ("entertainment", "मनोरंजन", "#EC4899"),
    ("technology", "टेक", "#6366F1"),
]

FONTS = [  # (naam, url, family, weight)
    ("Mukta-ExtraBold", "https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/Mukta-ExtraBold.ttf", "MuktaCard", 800),
    ("Poppins-Bold", "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Bold.ttf", "PoppinsCard", 700),
    ("Anton-Regular", "https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf", "AntonCard", 400),
]
_fonts = {}


def font_css():
    """Mukta (Hindi) aur Anton (BREAKING) fonts ek baar download karke page mein jod dete hain."""
    css = ""
    for name, url, fam, weight in FONTS:
        if name not in _fonts:
            try:
                r = requests.get(url, timeout=40)
                r.raise_for_status()
                _fonts[name] = base64.b64encode(r.content).decode()
            except Exception as e:
                print(f"Font nahi mila ({name}): {e}")
                _fonts[name] = ""
        if _fonts[name]:
            css += ("@font-face{font-family:'%s';font-weight:%d;"
                    "src:url(data:font/ttf;base64,%s) format('truetype')}" % (fam, weight, _fonts[name]))
    return css


PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
__FONTS__
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;
 background:linear-gradient(155deg,#2b0a8f 0%,#7b12b8 45%,#ff2e63 80%,#ff8a00 100%);
 font-family:'MuktaCard','Mukta','Noto Sans Devanagari','Noto Sans',sans-serif}
body>*{position:absolute}
.logo{top:44px;left:50%;transform:translateX(-50%);height:170px;min-width:170px;background:#fff;border-radius:28px;padding:16px;
 display:flex;justify-content:center;box-shadow:0 14px 40px rgba(0,0,0,.35)}
.logo img{display:block;height:100%;max-width:520px;object-fit:contain}
.breaking{top:256px;width:100%;text-align:center;color:#fff;font:400 190px/1 'AntonCard',Impact,sans-serif;
 text-shadow:0 10px 0 rgba(20,0,60,.55)}
.breaking span{display:block;width:max-content;margin:14px auto 0;background:#ffe100;color:#1a0750;font-size:100px;
 line-height:144px;padding:0 70px;transform:rotate(-2deg);text-shadow:none}
.words{left:56px;right:56px;top:640px;height:560px;background:#fffaf0;color:#1a0750;border-radius:44px;padding:40px 46px;
 display:flex;flex-direction:column;justify-content:center;text-align:center;overflow:hidden;
 box-shadow:0 24px 60px rgba(20,0,60,.45)}
#text{font-weight:800;line-height:1.35;overflow-wrap:anywhere}
#text b{color:#e0113f;font-weight:800}
.foot{left:50%;bottom:40px;transform:translateX(-50%);background:#1a0750;color:#fff;border-radius:99px;padding:0 50px;
 font-weight:800;font-size:40px;line-height:76px;white-space:nowrap}
</style></head><body>
<div class="logo">__LOGO__</div>
<div class="breaking">BREAKING<span>NEWS</span></div>
<div class="words" id="box"><div id="text">__HEAD__</div></div>
<div class="foot">pravahtimes.com</div>
<script>
function fit(){const t=document.getElementById('text'),b=document.getElementById('box');
 let s=108;while(s>34){t.style.fontSize=s+'px';if(b.scrollHeight<=b.clientHeight+1)break;s-=2}}
fit();
</script></body></html>"""


def _wave(y, ph, up):
    pts = [f"{x},{y + (-1 if up else 1) * (18 + 14 * math.sin(x / 70 + ph)):.1f}" for x in range(0, 1101, 20)]
    return "M0,%d L%s L1080,%d Z" % (y, " L".join(pts), y)


PAGE_AI = """<!doctype html><html><head><meta charset="utf-8"><style>
__FONTS__
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#eefaf7;
 font-family:'MuktaCard','Noto Sans Devanagari','Noto Sans',sans-serif}
body>*{position:absolute}
.hd{left:0;top:0;width:1080px;height:150px;background:linear-gradient(90deg,#00695c,#00a99d)}
.hl{left:0;top:150px;width:1080px;height:8px;background:#ff9f1c}
svg.w{left:0;top:0;width:1080px;height:1350px}
.logo{left:32px;top:15px;height:120px;min-width:120px;background:#fff;border-radius:24px;padding:8px 20px;display:flex;align-items:center}
.logo img{display:block;height:104px;max-width:520px;object-fit:contain}
.play{right:44px;top:37px;width:270px;height:76px;background:#000;border:2.5px solid #fff;border-radius:16px;color:#fff}
.play svg{position:absolute;left:16px;top:12px;width:52px;height:52px}
.play .a{position:absolute;left:80px;top:15px;font:500 20px/22px 'MuktaCard',sans-serif}
.play .b{position:absolute;left:80px;top:38px;font:700 29px/34px 'PoppinsCard',sans-serif}
.photo{left:44px;top:190px;width:992px;height:552px;border:8px solid #ff9f1c;border-radius:26px;
 background-size:cover;background-position:center;box-shadow:0 8px 22px rgba(0,0,0,.28)}
.fol{right:68px;top:214px;height:58px;padding:0 24px;border:3px solid #fff;border-radius:29px;background:#1877f2;color:#fff;
 font:700 30px/52px 'PoppinsCard',sans-serif;box-shadow:0 3px 12px rgba(0,0,0,.35)}
.box{left:44px;top:768px;width:992px;height:400px;background:#fff;border:4px solid #00796b;border-radius:40px;padding:20px 40px;
 display:flex;flex-direction:column;justify-content:center;overflow:hidden}
#text{font-weight:800;line-height:1.35;color:#0b2e2b;overflow-wrap:anywhere}
#text b{color:#e2231a;font-weight:800}
.pill{left:44px;top:1200px;width:330px;height:68px;background:#00796b;border-radius:34px;color:#fff}
.pill svg{position:absolute;left:24px;top:18px;width:32px;height:32px}
.pill span{position:absolute;left:74px;top:0;font:700 26px/68px 'PoppinsCard',sans-serif}
.dl{right:44px;top:1200px;height:68px;font:800 38px/68px 'MuktaCard',sans-serif;color:#00695c;text-align:right}
</style></head><body>
<div class="hd"></div><div class="hl"></div>
<svg class="w" viewBox="0 0 1080 1350"><path d="__W1__" fill="#00a99d"/><path d="__W2__" fill="#00796b"/></svg>
<div class="logo">__LOGO__</div>
<div class="play"><svg viewBox="0 0 24 24"><polygon points="3.6,2.4 3.1,3.8 3.1,20.2 3.6,21.6 12.8,12" fill="#00d1ff"/><polygon points="3.6,2.4 12.8,12 16,8.8 5.2,2.6" fill="#00e676"/><polygon points="3.6,21.6 12.8,12 16,15.2 5.2,21.4" fill="#ff3d57"/><polygon points="16,8.8 12.8,12 16,15.2 20.4,13.1 20.4,10.9" fill="#ffc400"/></svg><div class="a">डाउनलोड ऐप</div><div class="b">Google Play</div></div>
<div class="photo" style="background-image:url(__IMG__)"></div>
<div class="fol">+ Follow</div>
<div class="box" id="box"><div id="text">__HEAD__</div></div>
<div class="dl">प्ले स्टोर से हमारा ऐप डाउनलोड करें</div>
<div class="pill"><svg viewBox="0 0 32 32" fill="none" stroke="#fff" stroke-width="2.5"><circle cx="16" cy="16" r="14"/><line x1="2" y1="16" x2="30" y2="16"/><ellipse cx="16" cy="16" rx="7" ry="14"/></svg><span>PravahTimes.com</span></div>
<script>
function fit(){const t=document.getElementById('text'),b=document.getElementById('box');
 let s=96;while(s>34){t.style.fontSize=s+'px';if(b.scrollHeight<=b.clientHeight+1)break;s-=2}}
fit();
</script></body></html>"""


TEAMS = [  # (shabd, c1, c2, highlight) - headline mein jo team aaye uska rang
    ("पाकिस्तान", "#0b7d3b", "#032a14", "#ffd166"),
    ("ऑस्ट्रेलिया", "#d9a800", "#3a2f00", "#00a859"),
    ("इंग्लैंड", "#c8102e", "#3a0610", "#ffd166"),
    ("दक्षिण अफ्रीका", "#0a8f4e", "#04281a", "#ffc400"),
    ("न्यूजीलैंड", "#222222", "#000000", "#ffffff"),
    ("चेन्नई", "#f2a900", "#3a2a00", "#0b4ea2"),
    ("मुंबई इंडियंस", "#0b63c5", "#06204a", "#d4af37"),
    ("बेंगलुरु", "#d4202c", "#2a0509", "#ffc400"),
    ("कोलकाता", "#4b2a8a", "#1a0d33", "#f2c200"),
]
DEFAULT_TEAM = ("#1259c3", "#061a4a", "#ff9f1c")  # bharat / baaki


def team_colors(text):
    for w, c1, c2, hi in TEAMS:
        if w in text:
            return c1, c2, hi
    return DEFAULT_TEAM


PAGE_CRICKET = """<!doctype html><html><head><meta charset="utf-8"><style>
__FONTS__
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;--c1:__C1__;--c2:__C2__;--hi:__HI__;
 background:linear-gradient(180deg,var(--c1) 0%,var(--c2) 55%,#05070d 100%);
 font-family:'MuktaCard','Noto Sans Devanagari','Noto Sans',sans-serif}
body>*{position:absolute}
svg.s{left:0;top:0;width:1080px;height:1350px}
.logo{left:32px;top:30px;width:388px;height:120px;background:#fff;border-radius:24px;display:flex;align-items:center;justify-content:center;padding:8px 20px}
.logo img{display:block;height:104px;max-width:348px;object-fit:contain}
.play{left:766px;top:52px;width:270px;height:76px;color:#fff}
.play .a{position:absolute;left:80px;top:14px;font:500 20px/22px 'MuktaCard',sans-serif}
.play .b{position:absolute;left:80px;top:38px;font:700 29px/34px 'PoppinsCard',sans-serif}
.photo{left:44px;top:190px;width:992px;height:700px;border-radius:26px;border:8px solid var(--hi);background-size:cover;background-position:center;background-color:#101a30}
.fol{left:836px;top:214px;width:176px;height:58px;border:3px solid #fff;border-radius:29px;background:#1877f2;color:#fff;text-align:center;font:700 30px/52px 'PoppinsCard',sans-serif}
.rib{left:146px;top:857px;height:58px;font:800 36px/58px 'MuktaCard',sans-serif;color:#111;white-space:nowrap}
.box{left:44px;top:938px;width:992px;height:258px;background:#fff;border-radius:30px;padding:30px 36px 30px 40px;display:flex;flex-direction:column;justify-content:center;overflow:hidden}
.bar{left:44px;top:968px;width:14px;height:198px;border-radius:7px;background:var(--c1)}
#text{font-weight:800;line-height:1.3;color:#0b1430;overflow-wrap:anywhere;padding-left:0}
#text b{color:#b3121f;font-weight:800}
.pill{left:44px;top:1236px;width:330px;height:68px;border-radius:34px;background:var(--hi);color:#111;text-align:center;font:700 28px/68px 'PoppinsCard',sans-serif}
.app{left:404px;top:1236px;width:632px;height:68px;border-radius:34px;background:#000;border:2px solid #fff;color:#fff;text-align:center;font:800 31px/64px 'MuktaCard',sans-serif;padding-left:40px}
</style></head><body>
<svg class="s" viewBox="0 0 1080 1350">
 <rect x="766" y="52" width="270" height="76" rx="16" fill="#000" stroke="#fff" stroke-width="3"/>
 <path d="M790 68L828 90L790 112Z" fill="#00e676"/>
</svg>
<div class="logo">__LOGO__</div>
<div class="play"><div class="a" style="left:80px">डाउनलोड ऐप</div><div class="b">Google Play</div></div>
<div class="photo" style="background-image:url(__IMG__)"></div>
<div class="fol">+ Follow</div>
<svg class="s" viewBox="0 0 1080 1350">
 <path d="M74 852H560L530 920H44Z" style="fill:var(--hi)"/>
 <circle cx="102" cy="886" r="24" fill="#b3121f"/>
 <path d="M92 866V906M112 866V906" stroke="#fff" stroke-width="2" stroke-dasharray="4 3"/>
</svg>
<div class="rib">क्रिकेट अपडेट</div>
<div class="box" id="box"><div id="text">__HEAD__</div></div>
<div class="bar"></div>
<div class="pill">PravahTimes.com</div>
<div class="app"><svg viewBox="0 0 32 36" style="position:absolute;left:34px;top:14px;width:32px;height:36px"><path d="M0 0L32 18L0 36Z" fill="#00e676"/></svg>Play Store से ऐप डाउनलोड करें</div>
<script>
function fit(){const t=document.getElementById('text'),b=document.getElementById('box');
 let s=68;while(s>34){t.style.fontSize=s+'px';if(b.scrollHeight<=b.clientHeight+1)break;s-=2}}
fit();
</script></body></html>"""


def split_emoji(line):
    """Line ke shuru ka emoji alag, baaki text alag."""
    i = 0
    while i < len(line):
        c = line[i]
        if c.isalnum() or "ऀ" <= c <= "ॿ":
            break
        i += 1
    return line[:i].strip(), line[i:].strip()


def parse(post):
    lines = [l.strip() for l in post.strip().splitlines() if l.strip()]
    icon, head = split_emoji(lines[0])
    head = re.sub(r"#\S+", "", head).strip()
    points = []
    for l in lines[1:]:
        if l.startswith("#") or l.startswith("💬") or l.endswith("?"):
            continue
        e, t = split_emoji(l)
        if t:
            points.append((e or "📌", t))
    return icon or "📰", head, points[:2]


EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF]")


def hook_html(head, icon=""):
    head = re.sub(r"\s+", " ", EMOJI.sub("", head)).strip()
    words = head.split()
    n = max(2, round(len(words) * 0.3)) if len(words) > 3 else 1
    return f"<b>{html.escape(' '.join(words[:n]))}</b> {html.escape(' '.join(words[n:]))}"


def load_logo():
    try:
        r = requests.get(LOGO, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        mime = r.headers.get("content-type", "image/jpeg").split(";")[0]
        return f'<img src="data:{mime};base64,{base64.b64encode(r.content).decode()}">'
    except Exception as e:
        print(f"Logo nahi mila: {e}")
        return ""


CAT = {"now": "", "item": None}
FALLBACK = "cinematic photo of an Indian city skyline at golden hour, no people, no text, no logos"
SCENES = {
    "cricket": "wide cinematic photo of a floodlit cricket stadium at dusk, green pitch, bat and ball on the grass, no people, no text",
    "indore": "cinematic evening photo of an Indian city street with a historic palace, warm lights, no people close up, no text",
}


def image_prompt(item, cat):
    """Gemini se khabar ke hisaab ka angrezi image-prompt (bina chehre/text)."""
    ask = ("Write ONE English prompt (max 40 words) for an AI image generator: a realistic cinematic photo that "
           "visually matches this Indian news story. Show places, objects or symbols related to it. "
           "Strict rules: no human faces, no real persons, no text, no letters, no logos, no violence, no blood. "
           "Reply with only the prompt.\n\nNews: " + item["title"] + ". " + item["description"][:300])
    for model in dict.fromkeys([bot.MODEL, "gemini-3.1-flash-lite", "gemini-2.5-flash-lite"]):
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                json={"contents": [{"parts": [{"text": ask}]}]}, timeout=60)
            if r.ok:
                t = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip().strip('"')
                if 10 < len(t) < 600:
                    return t + ", no people, no text, no logos"
        except Exception as e:
            print("Image prompt error:", str(e)[:80])
    return SCENES.get(cat, FALLBACK)


def wants_ai():
    """Har doosri post (roz ~20) par AI background; test mode mein hamesha."""
    if os.getenv("TEST_MODE") == "true":
        return True
    return bot.current_slot(dt.datetime.now(bot.IST))[0] % 2 == 0


def ai_background(cat):
    """Cloudflare FLUX (free) se khabar ke hisaab ka background. Gadbad ho to None (seedha purana card)."""
    acc, tok = os.getenv("CF_ACCOUNT_ID"), os.getenv("CF_API_TOKEN")
    item = CAT.get("item")
    if not acc or not tok or not item or not (wants_ai() or cat == "cricket"):
        return None
    try:
        prompt = image_prompt(item, cat)
        print("Image prompt:", prompt)
        r = requests.post(
            f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell",
            headers={"Authorization": f"Bearer {tok}"}, json={"prompt": prompt, "steps": 4}, timeout=90)
        r.raise_for_status()
        return "data:image/jpeg;base64," + r.json()["result"]["image"]
    except Exception as e:
        print("AI image nahi bani, purana card chalega:", str(e).replace(tok, "***")[:120])
        return None


def render(post, link, logo=None, bg=None, cricket=False):
    from playwright.sync_api import sync_playwright
    icon, head, points = parse(post)
    pts = ""
    if points and len(head.split()) + len(points[0][1].split()) <= 26:
        head = head.rstrip(" .।") + "। " + points[0][1]
    logo_html = load_logo() if logo is None else logo
    if bg and cricket:
        c1, c2, hi = team_colors(head)
        page = (PAGE_CRICKET.replace("__FONTS__", font_css()).replace("__HEAD__", hook_html(head, icon))
                .replace("__LOGO__", logo_html).replace("__IMG__", bg)
                .replace("__C1__", c1).replace("__C2__", c2).replace("__HI__", hi))
    elif bg:
        page = (PAGE_AI.replace("__FONTS__", font_css()).replace("__HEAD__", hook_html(head, icon))
                .replace("__LOGO__", logo_html).replace("__IMG__", bg)
                .replace("__W1__", _wave(158, .5, False)).replace("__W2__", _wave(1350, 1, True)))
    else:
        page = (PAGE.replace("__FONTS__", font_css())
                .replace("__HEAD__", hook_html(head, icon)).replace("__LOGO__", logo_html))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(page)
        pg.evaluate("document.fonts.ready")
        pg.evaluate("fit()")
        data = pg.screenshot(type="jpeg", quality=90)
        browser.close()
    return data


def upload(data):
    """Threads ko image ka public link chahiye: repo ki ek hi file (cards/current.jpg) har baar badalti hai."""
    repo = os.environ["GITHUB_REPOSITORY"]
    url = f"https://api.github.com/repos/{repo}/contents/cards/current.jpg"
    head = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    body = {"message": "card", "content": base64.b64encode(data).decode()}
    old = requests.get(url, headers=head, timeout=30)
    if old.ok:
        body["sha"] = old.json()["sha"]
    r = requests.put(url, headers=head, json=body, timeout=60)
    r.raise_for_status()
    return r.json()["content"]["download_url"].split("?")[0] + f"?v={int(time.time())}"


text_publish = bot.publish
text_write = bot.write_post


def save_preview(name, data):
    """Test mode mein card repo ke preview/ folder mein rakhte hain, taaki GitHub par khol kar dekh sako."""
    repo = os.environ["GITHUB_REPOSITORY"]
    url = f"https://api.github.com/repos/{repo}/contents/preview/{name}"
    head = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    body = {"message": "preview", "content": base64.b64encode(data).decode()}
    old = requests.get(url, headers=head, timeout=30)
    if old.ok:
        body["sha"] = old.json()["sha"]
    requests.put(url, headers=head, json=body, timeout=60).raise_for_status()
    print(f"Preview: https://github.com/{repo}/blob/main/preview/{name}")


def write_post(item, category):
    CAT["now"] = category
    CAT["item"] = item
    post = text_write(item, category)
    if post and os.getenv("TEST_MODE") == "true":
        try:
            ai = render(post, item["link"], bg=ai_background(category))
            print(f"Card test OK: {len(ai) // 1024} KB")
            save_preview("card-ai.jpg", ai)
            save_preview("card-plain.jpg", render(post, item["link"]))
            if category == "cricket":
                save_preview("card-cricket.jpg", render(post, item["link"], bg=ai_background(category), cricket=True))
        except Exception as e:
            print(f"Card ERROR: {e}")
    return post


def publish(text, link):
    token = os.environ["THREADS_TOKEN"]
    up = None
    try:
        up = upload(render(text, link, bg=ai_background(CAT['now']), cricket=CAT['now'] == 'cricket'))
        time.sleep(10)
        r = requests.post(bot.THREADS + "threads", timeout=60, data={
            "media_type": "IMAGE", "image_url": up, "text": text, "access_token": token})
        r.raise_for_status()
        creation = r.json()["id"]
        time.sleep(30)
        r = requests.post(bot.THREADS + "threads_publish", timeout=60, data={
            "creation_id": creation, "access_token": token})
        r.raise_for_status()
        print("Image ke saath post")
    except Exception as e:
        # error mein token na chhape
        print("Image nahi gayi, sirf text ja raha hai:", str(e).replace(token, "***"))
        text_publish(text, link)


bot.write_post = write_post
bot.publish = publish

if __name__ == "__main__":
    bot.run_once()
