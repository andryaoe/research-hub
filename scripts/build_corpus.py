import json
import sqlite3
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HEADERS = {"User-Agent": "OfflineResearchHub/1.0 (https://github.com/andryaoe/research-hub)"}

EXTRA_TITLES = [
    "Artificial intelligence", "Machine learning", "Mixture of experts",
    "Large language model", "Transformer (deep learning architecture)",
    "Retrieval-augmented generation", "Bitcoin", "Ethereum", "Blockchain",
    "Byzantine fault", "Zero-knowledge proof", "Cryptography",
    "Distributed computing", "SQLite", "Quantum computing", "CRISPR",
    "Hypothermia", "Cardiopulmonary resuscitation", "First aid",
    "Late Bronze Age collapse", "Fall of the Western Roman Empire",
]

CATEGORIES = [
    ("Category:Artificial intelligence", "AI & Tech"),
    ("Category:Distributed computing", "Crypto & Systems"),
    ("Category:Cryptography", "Crypto & Systems"),
    ("Category:Quantum mechanics", "Physics"),
    ("Category:Molecular biology", "Biology & Med"),
    ("Category:First aid", "Biology & Med"),
    ("Category:Macroeconomics", "Economics"),
    ("Category:Ancient history", "History"),
]

def api_get(params):
    qs = urllib.parse.urlencode(params)
    url = f"https://en.wikipedia.org/w/api.php?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

def fetch_titles_from_categories(per_cat=120):
    title_to_cat = {t: "Core Topic" for t in EXTRA_TITLES}
    for cat_title, label in CATEGORIES:
        try:
            data = api_get({
                "action": "query",
                "list": "categorymembers",
                "cmtitle": cat_title,
                "cmnamespace": "0",
                "cmlimit": str(per_cat),
                "format": "json",
            })
            members = data.get("query", {}).get("categorymembers", [])
            for m in members:
                t = m.get("title", "")
                if t and t not in title_to_cat:
                    title_to_cat[t] = label
            print(f"   + {cat_title}: {len(members)} titles")
        except Exception as e:
            print(f"   ! {cat_title} error: {e}")
    return title_to_cat

def fetch_batch(batch_items):
    titles = [t for t, _ in batch_items]
    cat_map = {t: c for t, c in batch_items}
    params = {
        "action": "query",
        "prop": "extracts",
        "exintro": "1",
        "explaintext": "1",
        "exlimit": str(len(titles)),
        "redirects": "1",
        "titles": "|".join(titles),
        "format": "json",
    }
    data = api_get(params)
    out = []
    for page in data.get("query", {}).get("pages", {}).values():
        title = page.get("title", "").strip()
        extract = page.get("extract", "").strip()
        if title and len(extract) >= 80:
            out.append({
                "id": title.lower().replace(" ", "_"),
                "title": title,
                "source": "Wikipedia (Offline Pack)",
                "category": cat_map.get(title, "Encyclopedia"),
                "content": extract,
            })
    return out

print("1. Fetching titles from 8 Wikipedia categories...")
title_to_cat = fetch_titles_from_categories(120)
items = list(title_to_cat.items())
print(f"   Total unique titles: {len(items)}. Downloading extracts in parallel...")

batches = [items[i:i+20] for i in range(0, len(items), 20)]
articles = []
with ThreadPoolExecutor(max_workers=8) as pool:
    futures = [pool.submit(fetch_batch, b) for b in batches]
    for idx, fut in enumerate(as_completed(futures), 1):
        try:
            articles.extend(fut.result())
        except Exception as e:
            print(f"   ! Batch error: {e}")
        if idx % 10 == 0 or idx == len(batches):
            print(f"   Progress: {idx}/{len(batches)} batches ({len(articles)} articles)")

unique = {a["id"]: a for a in articles}
final_articles = list(unique.values())

db_path = Path("data/knowledge.db")
if db_path.exists():
    db_path.unlink()

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute(
    """
    CREATE VIRTUAL TABLE articles_fts USING fts5(
        id UNINDEXED,
        title,
        source,
        category,
        content,
        tokenize = 'porter unicode61'
    );
    """
)
for art in final_articles:
    cur.execute(
        "INSERT INTO articles_fts (id, title, source, category, content) VALUES (?, ?, ?, ?, ?)",
        (art["id"], art["title"], art["source"], art["category"], art["content"]),
    )
conn.commit()
conn.close()

Path("public/corpus.json").write_text(json.dumps(final_articles), encoding="utf-8")
db_mb = db_path.stat().st_size / (1024 * 1024)
json_mb = Path("public/corpus.json").stat().st_size / (1024 * 1024)
print(f"\nDone! {len(final_articles)} articles saved.")
print(f"data/knowledge.db: {db_mb:.2f} MB | public/corpus.json: {json_mb:.2f} MB")
