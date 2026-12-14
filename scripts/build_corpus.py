import json
import sqlite3
import urllib.request
import urllib.parse
from pathlib import Path

TOPICS = [
    # Tech, AI & Crypto
    ("Artificial_intelligence", "AI & Tech"),
    ("Machine_learning", "AI & Tech"),
    ("Mixture_of_experts", "AI & Tech"),
    ("Large_language_model", "AI & Tech"),
    ("Transformer_(deep_learning_architecture)", "AI & Tech"),
    ("Retrieval-augmented_generation", "AI & Tech"),
    ("Quantization_(signal_processing)", "AI & Tech"),
    ("Bitcoin", "Crypto & Systems"),
    ("Ethereum", "Crypto & Systems"),
    ("Blockchain", "Crypto & Systems"),
    ("Byzantine_fault", "Crypto & Systems"),
    ("Zero-knowledge_proof", "Crypto & Systems"),
    ("Cryptography", "Crypto & Systems"),
    ("Distributed_computing", "Crypto & Systems"),
    ("SQLite", "AI & Tech"),
    ("Linux", "AI & Tech"),
    # Science & Physics
    ("Quantum_computing", "Physics"),
    ("Quantum_mechanics", "Physics"),
    ("General_relativity", "Physics"),
    ("Nuclear_fusion", "Physics"),
    ("Nuclear_fission", "Physics"),
    ("Thermodynamics", "Physics"),
    ("Electromagnetism", "Physics"),
    ("Semiconductor", "Physics"),
    ("Solar_energy", "Physics"),
    # Biology & Medicine
    ("Photosynthesis", "Biology & Med"),
    ("Cellular_respiration", "Biology & Med"),
    ("DNA", "Biology & Med"),
    ("CRISPR", "Biology & Med"),
    ("Immune_system", "Biology & Med"),
    ("Vaccine", "Biology & Med"),
    ("Antibiotic", "Biology & Med"),
    ("Hypothermia", "Biology & Med"),
    ("Dehydration", "Biology & Med"),
    ("Cardiopulmonary_resuscitation", "Biology & Med"),
    ("First_aid", "Biology & Med"),
    # History & Economics
    ("Late_Bronze_Age_collapse", "History"),
    ("Fall_of_the_Western_Roman_Empire", "History"),
    ("Industrial_Revolution", "History"),
    ("Renaissance", "History"),
    ("Silk_Road", "History"),
    ("Printing_press", "History"),
    ("World_War_II", "History"),
    ("Cold_War", "History"),
    ("Inflation", "Economics"),
    ("Supply_and_demand", "Economics"),
    ("Game_theory", "Economics"),
    ("Central_bank", "Economics"),
    # Earth & Space
    ("Climate_change", "Earth & Space"),
    ("Plate_tectonics", "Earth & Space"),
    ("Black_hole", "Earth & Space"),
    ("Exoplanet", "Earth & Space"),
    ("Solar_System", "Earth & Space"),
    ("Water_cycle", "Earth & Space"),
]

articles = []
headers = {"User-Agent": "OfflineResearchHub/1.0 (https://github.com/andryaoe/research-hub)"}

print(f"Fetching {len(TOPICS)} real Wikipedia articles...")
for slug, category in TOPICS:
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(slug)}"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            extract = data.get("extract", "").strip()
            title = data.get("title", slug.replace("_", " "))
            if extract:
                articles.append({
                    "id": slug.lower(),
                    "title": title,
                    "source": "Wikipedia (Offline Pack)",
                    "category": category,
                    "content": extract,
                })
                print(f"  + {title}")
    except Exception as e:
        print(f"  ! Skipped {slug}: {e}")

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
for art in articles:
    cur.execute(
        "INSERT INTO articles_fts (id, title, source, category, content) VALUES (?, ?, ?, ?, ?)",
        (art["id"], art["title"], art["source"], art["category"], art["content"]),
    )
conn.commit()
conn.close()

Path("public/corpus.json").write_text(json.dumps(articles, indent=2), encoding="utf-8")
print(f"\nDone! Saved {len(articles)} real articles to data/knowledge.db and public/corpus.json.")
