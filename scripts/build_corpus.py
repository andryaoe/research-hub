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

def api_get(params):
    qs = urllib.parse.urlencode(params)
    url = f"https://en.wikipedia.org/w/api.php?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

def fetch_vital_titles(limit=950):
    titles = list(EXTRA_TITLES)
    seen = set(titles)
    plcontinue = None
    while len(titles) < limit:
        params = {
            "action": "query",
            "titles": "Wikipedia:Vital_articles/Level/3",
            "prop": "links",
            "plnamespace": "0",
            "pllimit": "500",
            "format": "json",
        }
        if plcontinue:
            params["plcontinue"] = plcontinue
        data = api_get(params)
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            for link in page.get("links", []):
                t = link.get("title", "")
                if t and t not in seen:
                    seen.add(t)
                    titles.append(t)
                    if len(titles) >= limit:
                        break
        plcontinue = data.get("continue", {}).get("plcontinue")
        if not plcontinue:
            break
    return titles

def fetch_batch(batch):
    params = {
        "action": "query",
        "prop": "extracts",
        "exintro": "1",
        "explaintext": "1",
        "exlimit": str(len(batch)),
        "redirects": "1",
        "titles": "|".join(batch),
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
                "source": "Wikipedia Vital (Offline Pack)",
                "category": "Encyclopedia",
                "content": extract,
            })
    return out

print("1. Fetching Vital Articles title list...")
titles = fetch_vital_titles(950)
print(f"   Collected {len(titles)} titles. Downloading extracts in parallel...")

batches = [titles[i:i+20] for i in range(0, len(titles), 20)]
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

# Deduplicate by id
unique = {}
for a in articles:
    unique[a["id"]] = a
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
