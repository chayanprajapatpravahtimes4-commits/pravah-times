"""Pravah Times: RSS se asli khabar -> Gemini se Hindi post -> Threads par publish."""
import datetime as dt
import email.utils
import html
import json
import os
import re
import subprocess
import sys
import random, time, unicodedata
import xml.etree.ElementTree as ET

import requests

try:
    sys.stdout.reconfigure(line_buffering=True)  # Actions log mein turant dikhe
except Exception:
    pass
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAY_START = 6 * 60      # pehli post 06:00 IST
GAP = 30                # minute
AMAR = "https://www.amarujala.com/rss/"
# Hindi sites ke general feeds (11 sites). Jo feed band ho wo apne aap skip ho jati hai.
GENERAL = [
    AMAR + "breaking-news.xml",                                        # Amar Ujala
    AMAR + "india-news.xml",
    AMAR + "editors-pick.xml",
    "https://feeds.feedburner.com/ndtvkhabar-latest",                  # NDTV Khabar
    "https://www.aajtak.in/rssfeeds/?id=home",                         # Aaj Tak
    "https://hindi.news18.com/rss/khabar/nation/nation.xml",           # News18 India
    "https://www.tv9hindi.com/feed",                                   # TV9 Hindi
    "https://hindi.oneindia.com/rss/hindi-news-fb.xml",                # Oneindia Hindi
    "https://www.bhaskar.com/rss-feed/1061/",                          # Dainik Bhaskar
    "https://www.bhaskarhindi.com/rss/national",                       # Bhaskar Hindi
    "https://www.nayaindia.com/feed",                                  # Naya India
    "https://navbharattimes.indiatimes.com/langapi/sitemap/gstandrssfeed.xml",  # Navbharat Times
    "https://feeds.bbci.co.uk/hindi/rss.xml",                          # BBC Hindi
    "https://www.bhaskar.com/rss-v1--category-1061.xml",
    "https://www.abplive.com/home/feed",                               # ABP News
    "https://feed.livehindustan.com/rss/3127",                         # Live Hindustan
    "https://www.jansatta.com/feed/",                                  # Jansatta
    "https://hindi.oneindia.com/rss/hindi-news.xml",
    "http://api.patrika.com/rss/india-news",                           # Patrika
    "https://vishvasnews.com/feed",                                    # Vishvas News
    "https://nayaindia.com/feed",
    "https://pravahtimes.com/feed/",                                   # Pravah Times (apni site)
    # ---- aur Hindi sites ----
    "https://zeenews.india.com/hindi/rss/india-news.xml",              # Zee News Hindi
    "https://www.jagran.com/rss/news/national.xml",                    # Dainik Jagran
    "https://www.livehindustan.com/rss/3141",                          # Live Hindustan
    "https://www.dainiktribuneonline.com/feed",                        # Dainik Tribune
    "https://www.punjabkesari.in/rss/national",                        # Punjab Kesari
    "https://www.indiatv.in/rssnews/topstory-india.xml",               # India TV
    "https://www.indiatv.in/rssnews/topstory.xml",
    "https://www.abplive.com/news/india/feed",
    "https://www.tv9hindi.com/india/feed",
    "https://www.tv9hindi.com/business/feed",
    "https://hindi.oneindia.com/rss/hindi-india-fb.xml",
    "https://www.aajtak.in/rssfeeds/?id=india",
    "https://www.newsnationtv.com/rss/india",
    # ---- English sites (post Hindi mein banegi) ----
    "https://www.thehindu.com/news/national/feeder/default.rss",       # The Hindu
    "https://www.thehindu.com/business/feeder/default.rss",
    "https://indianexpress.com/section/india/feed/",                   # Indian Express
    "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",      # Times of India
    "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms",
    "https://feeds.feedburner.com/ndtvnews-top-stories",               # NDTV
    "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml", # Hindustan Times
    "https://www.news18.com/rss/india.xml",                            # News18
    "https://www.firstpost.com/rss/india.xml",                         # Firstpost
    "https://www.livemint.com/rss/news",                               # Mint
    "https://economictimes.indiatimes.com/rssfeedstopstories.cms",     # Economic Times
    "https://www.business-standard.com/rss/home_page_top_stories.rss", # Business Standard
    "https://www.moneycontrol.com/rss/latestnews.xml",                 # Moneycontrol
]
# duniya ki badi khabrein (sirf "international" category mein)
WORLD_FEEDS = [
    AMAR + "world.xml",
    "https://feeds.bbci.co.uk/news/world/rss.xml",                     # BBC
    "https://feeds.bbci.co.uk/news/world/asia/india/rss.xml",
    "https://feeds.bbci.co.uk/news/business/rss.xml",
    "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
    "https://www.theguardian.com/world/rss",                           # The Guardian
    "https://www.theguardian.com/technology/rss",
    "https://www.aljazeera.com/xml/rss/all.xml",                       # Al Jazeera
    "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",          # NYT
    "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
    "https://www.dw.com/en/top-stories/s-9097/rss",                    # DW
    "https://feeds.skynews.com/feeds/rss/world.xml",                   # Sky News
    "https://feeds.npr.org/1001/rss.xml",                              # NPR
    "https://www.cnbc.com/id/100727362/device/rss/rss.html",           # CNBC
    "https://techcrunch.com/feed/",                                    # TechCrunch
    "https://www.theverge.com/rss/index.xml",                          # The Verge
]
LOCAL = ["https://feeds.feedburner.com/timesofmalwa"]                  # Times of Malwa (MP/Indore)

MP_WORDS = ["मध्य प्रदेश", "मध्यप्रदेश", "भोपाल", "इंदौर", "उज्जैन", "ग्वालियर", "जबलपुर", "मोहन यादव", "एमपी", "Madhya Pradesh", "Indore", "Bhopal"]
CRICKET_WORDS = ["क्रिकेट", "टी20", "वनडे", "आईपीएल", "बीसीसीआई", "टीम इंडिया", "बल्लेबाज", "गेंदबाज", "विकेट", "cricket", "IPL", "Test match", "T20", "BCCI", "Team India"]
WORLD_WORDS = ["अमेरिका", "चीन", "रूस", "यूक्रेन", "ब्रिटेन", "जापान", "ट्रंप", "पुतिन", "संयुक्त राष्ट्र",
               "इजरायल", "ईरान", "यूरोप", "पाकिस्तान", "बांग्लादेश", "फ्रांस", "जर्मनी", "कनाडा", "ऑस्ट्रेलिया"]
POLITICS = ["सरकार", "मंत्री", "संसद", "विधानसभा", "चुनाव", "भाजपा", "बीजेपी", "कांग्रेस",
            "मुख्यमंत्री", "प्रधानमंत्री", "विपक्ष", "कैबिनेट", "सांसद", "विधायक", "विधेयक", "राज्यसभा", "लोकसभा", "Lok Sabha", "Rajya Sabha", "parliament", "Modi", "BJP", "Congress", "election", "chief minister", "Supreme Court"]

# own = seedhe in feeds ki sab khabrein, words = GENERAL+LOCAL feeds se sirf in shabdon wali khabrein
CATS = {
    "trending": {"own": GENERAL, "words": None},
    "national": {"own": GENERAL, "words": None},
    "politics": {"own": [], "words": POLITICS},
    "mp": {"own": [AMAR + "madhya-pradesh.xml"], "words": MP_WORDS},
    "indore": {"own": [AMAR + "indore.xml"], "words": ["इंदौर"]},
    "cricket": {"own": [AMAR + "cricket.xml", "https://www.espncricinfo.com/rss/content/story/feeds/0.xml",
                        "https://www.cricbuzz.com/rss-feeds/cricket-news"], "words": CRICKET_WORDS},
    "international": {"own": WORLD_FEEDS, "words": WORLD_WORDS},
}
# 40 slots (har 30 minute, subah 6 se raat 2 baje tak): indore 2, mp 2, politics 3, international 2, cricket 2, baaki India trending
# 36 slot: subah 6:00 se raat 11:30 tak. Zyada reach wale ghante (7-9 subah, 7-10 shaam) mein bade vishay.
SPECIAL = {2: "politics", 8: "politics", 26: "politics", 30: "politics",
           12: "cricket", 20: "cricket", 28: "cricket", 34: "cricket",
           6: "indore", 22: "mp", 14: "international", 18: "international", 33: "international"}
PLAN = [SPECIAL.get(i, "trending") for i in range(36)]

# Aarop aur sensitive khabrein auto-post nahi hongi
SKIP = ["आरोप", "रेप", "दुष्कर्म", "बलात्कार", "आत्महत्या", "सुसाइड", "खुदकुशी", "अश्लील", "यौन",
        "नाबालिग", "राशिफल", "Horoscope", "सेक्स", "न्यूड", "हनीट्रैप", "अवैध संबंध", "प्रेम प्रसंग",
        "हत्या", "मर्डर", "कत्ल", "खून", "लाश", "शव", "गोली", "फायरिंग", "हमला", "हिंसा", "हिंसक", "दंगा",
        "आतंक", "आतंकी", "धमाका", "विस्फोट", "बम", "चाकू", "तलवार", "मारपीट", "पिटाई", "बवाल", "झड़प",
        "मौत", "मृत", "निधन", "हादसा", "दुर्घटना", "फांसी", "गिरफ्तार", "कांड", "छेड़छाड़", "तस्करी",
        "नक्सल", "एनकाउंटर", "युद्ध",
        "murder", "killed", "kills", "dead", "death", "dies", "died", "rape", "suicide", "shot dead", "shooting",
        "stabbed", "blast", "bomb", "terror", "attack", "violence", "riot", "clash", "arrest", "accused",
        "alleged", "allegation", "porn", "nude", "horoscope", "massacre", "lynch", "hostage", "airstrike"]

DOWN = False  # Gemini band ho to baar-baar koshish na ho
HISTORY = "history.json"
THREADS = "https://graph.threads.net/v1.0/me/"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def load():
    try:
        with open(HISTORY, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {"links": [], "titles": [], "last_slot": "", "last_time": 0}


def save(data):
    data["links"] = data["links"][-1000:]
    data["titles"] = data.get("titles", [])[-500:]
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def current_slot(now):
    shifted = now - dt.timedelta(minutes=DAY_START)
    number = (shifted.hour * 60 + shifted.minute) // GAP
    return number, f"{shifted.date()}#{number}"


def clean(text):
    return " ".join(re.sub(r"<[^>]+>", " ", html.unescape(text or "")).split())


STOP = {"में", "पर", "की", "का", "के", "से", "को", "ने", "है", "हैं", "और", "एक", "भी", "कि", "लिए",
        "बाद", "क्या", "कैसे", "जानें", "खबर", "देखें", "यहां", "अब", "आज"}
HEAD = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/124.0 Safari/537.36",
        "Accept": "application/rss+xml, application/xml, text/xml, */*"}
_cache = {}


def tokens(text):
    words = re.findall(r"[\u0900-\u097FA-Za-z0-9]+", text)
    return {w for w in words if len(w) > 2 and w not in STOP}


def parse_date(text):
    try:
        when = email.utils.parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            when = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    return when if when.tzinfo else when.replace(tzinfo=IST)


def fetch_url(url):
    """Ek feed ki saari khabrein [(samay, item)] (ek run mein ek hi baar download)."""
    if url in _cache:
        return _cache[url]
    out = []
    try:
        r = requests.get(url, timeout=30, headers=HEAD)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        for node in root.iter("item"):
            desc = node.findtext("description") or node.findtext("{http://purl.org/rss/1.0/modules/content/}encoded")
            date = node.findtext("pubDate") or node.findtext("{http://purl.org/dc/elements/1.1/}date") or ""
            item = {"title": clean(node.findtext("title")), "description": clean(desc)[:700],
                    "link": clean(node.findtext("link")), "src": url.split("/")[2]}
            when = parse_date(date.strip())
            if when and item["title"] and item["link"]:
                out.append((when, item))
    except Exception as e:
        print(f"Feed band/kharab ({url.split('/')[2]}): {str(e)[:80]}")
    _cache[url] = out
    return out


def similar(a, b, ratio=0.5, need=3):
    x, y = tokens(a), tokens(b)
    common = len(x & y)
    return common >= need and common / min(len(x), len(y)) >= ratio


def fetch(category):
    conf = CATS[category]
    limit = dt.datetime.now(IST) - dt.timedelta(hours=8)
    items, seen = [], set()
    pool = [] if conf["words"] is None else GENERAL + LOCAL
    for url in conf["own"] + [u for u in pool if u not in conf["own"]]:
        for when, item in fetch_url(url):
            text = item["title"] + " " + item["description"]
            if url not in conf["own"] and not any(w.lower() in text.lower() for w in conf["words"]):
                continue
            if when > limit and item["link"] not in seen:
                seen.add(item["link"])
                items.append((when, item))
    items.sort(key=lambda x: x[0], reverse=True)
    if category == "trending":  # jis khabar ko zyada sites ne chhapa wo pehle
        def votes(it):
            return len({o["src"] for _, o in items if o["src"] != it["src"] and similar(it["title"], o["title"], 0.4, 2)})
        items.sort(key=lambda x: votes(x[1]), reverse=True)
    return [i for _, i in items]


def _norm(t):
    """nukta hatao (खबर / ख़बर, बड़ी / बडी sab ek jaise) aur chhote akshar karo."""
    return unicodedata.normalize("NFD", t).replace("़", "").lower()


ROUNDUP = re.compile(_norm(
    r"\d+\s*(बड़ी|बड़े|मुख्य|प्रमुख|खास|ताज़ा|ताजा|अहम|top|big|major)?\s*(खबर|समाचार|न्यूज|सुर्खि|headline|news|stories|updates)|"
    r"(बड़ी|मुख्य|प्रमुख|आज की|ताज़ा|ताजा|दिन ?भर की|आज के|अहम)\s*(खबरें|खबरों|सुर्खियां|सुर्खियाँ|हेडलाइंस)|"
    r"सुर्खियां|सुर्खियाँ|टॉप ?\d+|हेडलाइंस|बुलेटिन|लाइव अपडेट|लाइव ब्लॉग|एक नज़र में|एक नजर में|राशिफल|पंचांग|"
    r"आज का मौसम|मौसम का हाल|भाव आज|न्यूज़ अपडेट|न्यूज अपडेट|खबरें एक साथ|खबरें एक जगह|"
    r"top stories|top news|top headlines|news wrap|news today|today'?s news|what happened today|morning briefing|"
    r"evening briefing|daily digest|news digest|live updates?|live blog|live:|newsletter|roundup|round-up|in pics|photos:|"
    r"watch:|video:|quiz|crossword|horoscope|panchang|weather today|rate today|price today"))


JUNK = re.compile(_norm(
    r"सक्सेस स्टोरी|सफलता की कहानी|सफलता की मिसाल|प्रेरणा|प्रेरक|प्रेरित|मोटिवेशन|संघर्ष की कहानी|कैसे बना|कैसे बनीं|कैसे बनी|"
    r"करोड़पति बन|चाय बेचने|छोड़ी नौकरी|आईएएस बन|आईपीएस बन|यूपीएससी टॉपर|टॉपर की|"
    r"success story|inspiring|inspiration|motivat|against all odds|rags to riches|how she became|how he became|"
    r"playing xi|playing 11|pitch report|match preview|preview:|probable|dream ?11|fantasy|prediction|toss update|"
    r"live score|scorecard|ranji|under-19|u-19|u19|syed mushtaq|vijay hazare|domestic|net session|practice session|"
    r"प्लेइंग इलेवन|प्लेइंग 11|ड्रीम ?11|पिच रिपोर्ट|प्रेडिक्शन|भविष्यवाणी|लाइव स्कोर|स्कोरकार्ड|रणजी|प्रीव्यू|अंडर-19|"
    r"मैच प्रीव्यू|संभावित"))


def is_roundup(item):
    """'Aaj ki 10 badi khabrein' jaise sankalan (website ka apna roundup) ko pehchaan kar hatao."""
    t = _norm(item["title"])
    return bool(ROUNDUP.search(t) or ROUNDUP.search(_norm(item["description"])[:90]) or JUNK.search(t))


def candidates(category, used, titles=(), minlen=150):
    out = []
    for item in fetch(category):
        text = item["title"] + " " + item["description"]
        low = text.lower()
        if item["link"] in used or any(w.lower() in low for w in SKIP) or is_roundup(item):
            continue
        if any(similar(item["title"], t) for t in titles):
            continue
        if any(similar(item["title"], o["title"]) for o in out):
            continue
        # bahut chhoti jankari par AI andaaza lagata hai, isliye chhod do
        if len(item["description"]) < minlen:
            continue
        out.append(item)
    return out


def numbers(text):
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789")).replace(",", "")
    return set(re.findall(r"\d+", text))


def length(text):
    # Threads emoji ko UTF-8 bytes mein ginta hai
    return sum(len(c.encode()) if ord(c) > 0x2100 else 1 for c in text)


def check_feeds():
    limit = dt.datetime.now(IST) - dt.timedelta(hours=8)
    for url in dict.fromkeys(GENERAL + LOCAL + [u for c in CATS.values() for u in c["own"]]):
        rows = fetch_url(url)
        fresh = sum(1 for w, _ in rows if w > limit)
        print(f"{url[8:62]:54} kul {len(rows):3} | pichhle 8 ghante ki {fresh:3}")
    for cat in CATS:
        print(f"Category {cat}: {len(candidates(cat, set()))} khabrein")


FORMATS = [
    ("seedha", "headline; phir 2-3 chhote tathya-vakya, har line alag emoji se shuru; khali line; 💬 sawaal; khali line; hashtags."),
    ("bullet", "headline; phir '👉' se shuru hone wali 3 chhoti lines (kaun, kya, kitna/kab); khali line; 💬 sawaal; khali line; hashtags."),
    ("kahani", "headline; phir ek hi chhote paragraph mein 2 vakya, jaise dost ko bata rahe ho (koi bullet nahi); khali line; 💬 sawaal; khali line; hashtags."),
    ("kya-kyun-aage", "headline; phir 3 lines: '📍 क्या हुआ: ...', '🔎 क्यों ज़रूरी: ...', '➡️ आगे क्या: ...' (har ek chhoti); khali line; 💬 sawaal; khali line; hashtags."),
    ("aankde", "headline; pehli line mein sabse bada number/aankda '🔢 ...' ke saath; phir 1-2 line asar ya matlab; khali line; 💬 sawaal; khali line; hashtags."),
    ("do-vikalp", "headline; phir 2 chhote vakya; phir 💬 wali line mein do vikalp ka sawaal ('A ya B? Comment mein bataiye'); khali line; hashtags."),
]
LAST_FMT = [""]
REJECTED = set()   # is run mein jo khabrein layak nahi nikli, dobara na poochhein


def write_post(item, category):
    global DOWN
    last = load().get("fmt", "")
    fmt = random.choice([f for f in FORMATS if f[0] != last])
    LAST_FMT[0] = fmt[0]
    prompt = f"""Tum Hindi news page "Pravah Times" ke tez-tarraar editor ho. Neeche di gayi khabar par Threads post likho.

STEP 1 - KHABAR KA SCORE: pehli line mein sirf "SCORE: <1 se 10>" likho.
 10 = bahut badi, mahatvpurn, jise log share karenge (jaise badi sarkari ghoshna, bada faisla, bada record, sabko chhune wali khabar).
 7 = achhi, logon ke kaam ya jigyasa ki. 4 = routine / chhoti / sirf ek shehar ya vibhag ki. 1 = faltu.
 Website ka apna "aaj ki badi khabrein / roundup / live update / rashifal / photo gallery" jaisa sankalan ho to score 1.
 Score 7 se kam ho to uske baad kuch mat likho.
{'Cricket mein sirf badi khabar lo: Bharat ke international match ke nateeje/record, IPL ke bade faisle ya auction, bade khiladi ki badi ghoshna (sanyas, captaincy, chot jisse series badle). Practice, preview, fitness update, rai, aankda-trivia, ghareloo match ho to score 3.' if category == 'cricket' else ''}
{'International khabar tabhi lo jab Bharat ko asar kare ya poori duniya mein badi ho.' if category == 'international' else ''}

STEP 2 - POST (sirf score 7+ par). Niyam:
- Aasaan bolchaal wali Hindi (Devanagari). Khabar angrezi mein ho to bhi Hindi mein likho; naam (khilaadi, neta, team, jagah) sahi Hindi spelling mein.
- Sirf di gayi jankari use karo. Apni taraf se koi fact, number, naam ya andaaza mat jodo. Source ke vakya copy mat karo.
- Koi gali, adult ya hinsak shabd nahi (hatya, maut, hamla, khoon jaise bhi nahi), na aarop, raay ya kisi ka paksh.
- Koi link / URL / website ka naam post mein kabhi nahi.
- HEADLINE (pehli line) sabse zaroori: emoji + 8-12 shabd. Aisi ho ki feed mein ungli ruk jaye: asli baat + ek jigyasa ya aankda/naam/asar.
  Achhi headline ke dhang: "🚨 अब हर घर को मिलेगा ... जानिए कब से", "💰 सोना ₹... सस्ता: जानिए आज का भाव", "🏏 ... ने रचा इतिहास", "⚡ सिर्फ़ 3 दिन में बदल जाएगा ...".
  Buri headline: "बड़ी खबर सामने आई", "जानिए क्या हुआ", adhoori ya bahut lambi line. Jhooth ya clickbait nahi, headline khabar ke sach se mel khaaye.
- Poori post 380 characters se kam. Emoji khabar se match karein; haadse ya dukh ki khabar mein jashn wale emoji nahi.
- Sirf ek sawaal (💬 wala), seedha aur nirpaksh; "like/share/repost karo" jaisi baat kabhi nahi.
- Aakhri line: sirf EK hashtag khabar ke sabse bade vishay ka (jaise #Cricket ya #Indore) aur #PravahTimes.
- Is baar ka FORMAT (bilkul isi dhang se): {fmt[1]}
- Sirf post likho, aur kuch nahi.

Category: {category}
Headline: {item['title']}
Jankari: {item['description']}"""
    post = ""
    for model in dict.fromkeys([MODEL, "gemini-3.1-flash-lite", "gemini-2.5-flash-lite"]):
        for wait in (0, 8, 20):
            time.sleep(wait)
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=90,
            )
            if r.ok:
                break
            print(f"Gemini {model} error {r.status_code}")
            if r.status_code not in (429, 500, 503):
                break  # model hi nahi mila ya key ki dikkat: agla model
        if r.ok:
            parts = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
            post = "".join(p.get("text", "") for p in parts if not p.get("thought")).replace("**", "").strip()
            if post:
                break
    if not r.ok and not post:
        print("Gemini abhi kaam nahi kar raha, agli baar koshish hogi:", r.text[:200])
        DOWN = True
        return None
    if not post:
        return None
    m = re.match(r"\s*SCORE\s*:?\s*(\d+)", post, re.I)
    if m:
        score = int(m.group(1))
        post = re.sub(r"^\s*(/\s*10)?\s*", "", post[m.end():]) if score >= (8 if category == "cricket" else 7) else ""
        if score < (8 if category == "cricket" else 7):
            print(f"Khabar layak nahi (score {score}), chhodi:", item["title"][:60])
            REJECTED.add(item["link"])
            return None
    if not post or post.strip().upper().startswith("SKIP"):
        print("Khabar layak nahi lagi, chhodi:", item["title"][:60])
        REJECTED.add(item["link"])
        return None
    post = re.sub(r"(https?://|www\.)\S+", "", post)           # koi link nahi
    post = "\n".join(l.rstrip() for l in post.splitlines()).strip()
    # AI ne koi naya number joda to post reject
    extra = numbers(post) - numbers(item["title"] + " " + item["description"])
    if extra or length(post) > 490 or any(w.lower() in post.lower() for w in SKIP):
        print("Post reject hui:", extra or "lambi ya sensitive")
        return None
    return post


def publish(text, link):
    token = os.environ["THREADS_TOKEN"]
    r = requests.post(THREADS + "threads", timeout=60, data={
        "media_type": "TEXT", "text": text, "access_token": token})
    if not r.ok:
        sys.exit(f"Threads error {r.status_code}: {r.text[:500]}")
    time.sleep(30)
    r = requests.post(THREADS + "threads_publish", timeout=60, data={
        "creation_id": r.json()["id"], "access_token": token})
    if not r.ok:
        sys.exit(f"Publish error {r.status_code}: {r.text[:500]}")


DAILY_MAX = int(os.getenv("DAILY_MAX", "40"))  # ek din mein zyada se zyada itni post


def due(data):
    now = dt.datetime.now(IST)
    number, slot = current_slot(now)
    if data.get("day") == slot.split("#")[0] and data.get("count", 0) >= DAILY_MAX:
        return False
    return number < len(PLAN) and slot != data["last_slot"] and time.time() - data["last_time"] >= 25 * 60


def gate():
    """GitHub Actions ke liye: abhi post ka time hai ya nahi (tab hi bhaari tools install honge)."""
    go = os.getenv("TEST_MODE") == "true" or due(load())
    print("go =", go)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"go={'true' if go else 'false'}\n")


def main():
    test = os.getenv("TEST_MODE") == "true"
    if test:
        check_feeds()
    data = load()
    number, slot = current_slot(dt.datetime.now(IST))
    if not test:
        if not due(data):
            print("Abhi post ka time nahi hai.")
            return
    category = PLAN[number % len(PLAN)]

    # pehle badi khabrein (lambi jankari), na mile to thodi chhoti
    for cat, minlen in [(c, m) for m in (150, 90) for c in dict.fromkeys([category, "trending", "national"])]:
        try:
            items = candidates(cat, set(data["links"]), data.get("titles", []), minlen)
        except Exception as e:
            print(f"Feed problem ({cat}): {e}")
            continue
        for item in [i for i in items if i["link"] not in REJECTED][:5]:
            post = write_post(item, cat)
            if DOWN:
                return
            if not post:
                time.sleep(5)
                continue
            print(f"--- {cat} ---\n{post}\n{item['link']}")
            if test:
                print("\nTEST MODE: kuch publish nahi hua.")
                return
            publish(post, item["link"])
            data["links"].append(item["link"])
            data.setdefault("titles", []).append(item["title"])
            today = slot.split("#")[0]
            data["count"] = data.get("count", 0) + 1 if data.get("day") == today else 1
            data.update(day=today, last_slot=slot, last_time=time.time(), fmt=LAST_FMT[0])
            save(data)
            print("Publish ho gaya ✅")
            return
    print("Koi nayi khabar nahi mili.")


def push_history():
    """history.json GitHub par save, taaki agla run yaad rakhe ki kya post ho chuka."""
    for cmd in (["git", "config", "user.name", "pravah-bot"],
                ["git", "config", "user.email", "bot@users.noreply.github.com"],
                ["git", "add", "history.json"], ["git", "commit", "-m", "history"],
                ["git", "pull", "--rebase"], ["git", "push"]):
        subprocess.run(cmd, capture_output=True)


def run_once():
    """Ek baar chalao: time ho to ek post karo aur history GitHub par save karo."""
    before = load()["last_slot"]
    main()
    if os.getenv("TEST_MODE") != "true" and load()["last_slot"] != before:
        push_history()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "gate":
        gate()
    else:
        run_once()
