import json
import os
import sqlite3
from pathlib import Path

ARTICLES = [
    {
        "id": "late-bronze-age-collapse",
        "title": "Late Bronze Age Collapse",
        "source": "Wikipedia Vital Articles",
        "category": "History",
        "content": (
            "The Late Bronze Age collapse (~1200-1150 BCE) was a rapid systemic breakdown "
            "of Mediterranean and Near Eastern civilizations including Mycenaean Greece, "
            "the Hittite Empire, and Ugarit. Pollen and paleoclimate records indicate a "
            "prolonged multi-century megadrought across the Eastern Mediterranean, which "
            "triggered famine, disrupted tin and copper trade routes required for bronze, "
            "and coincided with Sea Peoples migrations and internal palace rebellions."
        ),
    },
    {
        "id": "photosynthesis-vs-respiration",
        "title": "Photosynthesis vs. Cellular Respiration",
        "source": "OpenStax Biology 2e",
        "category": "Biology",
        "content": (
            "Photosynthesis converts solar energy, carbon dioxide, and water into glucose "
            "and oxygen inside chloroplasts (an endergonic, anabolic process). Cellular "
            "respiration breaks down glucose and oxygen inside mitochondria to produce ATP, "
            "carbon dioxide, and water (an exergonic, catabolic process), yielding roughly "
            "30 to 32 ATP molecules per glucose molecule via glycolysis, the Krebs cycle, "
            "and oxidative phosphorylation."
        ),
    },
    {
        "id": "byzantine-fault-tolerance",
        "title": "Byzantine Fault Tolerance (BFT)",
        "source": "arXiv CS.DC / Lamport 1982",
        "category": "Computer Science",
        "content": (
            "Byzantine Fault Tolerance is the ability of a distributed system to reach "
            "consensus even when some nodes fail or send conflicting malicious messages. "
            "In an asynchronous or unauthenticated model, tolerating f Byzantine nodes "
            "requires at least 3f + 1 total nodes so honest nodes maintain a strict quorum."
        ),
    },
    {
        "id": "mixture-of-experts-moe",
        "title": "Mixture of Experts (MoE) for Edge Devices",
        "source": "AI Systems Reference",
        "category": "AI Architecture",
        "content": (
            "Mixture of Experts (MoE) replaces dense feed-forward layers with multiple "
            "specialized expert sub-networks and a learned gating router. Per token, only "
            "a sparse subset of experts (e.g., 1B-3B active parameters out of 35B-100B total) "
            "is activated, allowing high factual capacity while keeping per-token compute "
            "low when inactive weights are streamed from flash storage."
        ),
    },
    {
        "id": "fall-of-western-rome",
        "title": "Fall of the Western Roman Empire",
        "source": "Wikipedia Vital Articles",
        "category": "History",
        "content": (
            "The Western Roman Empire collapsed in 476 CE under compounding pressures: "
            "currency debasement and severe inflation, heavy taxation, civil wars over "
            "succession, administrative split between East and West, reliance on federated "
            "mercenary armies, and sustained Germanic migrations."
        ),
    },
    {
        "id": "hypothermia-first-aid",
        "title": "First Aid for Hypothermia",
        "source": "Field Survival & First Aid Pack",
        "category": "Medical",
        "content": (
            "Hypothermia occurs when core body temperature falls below 35 C (95 F). "
            "Immediate offline first aid: move the casualty to dry shelter, remove wet "
            "clothing, insulate from cold ground, and apply gentle rewarming to the core "
            "(chest, neck, groin). Do not rub extremities vigorously or give alcohol."
        ),
    },
    {
        "id": "nuclear-fusion-vs-fission",
        "title": "Nuclear Fusion vs. Nuclear Fission",
        "source": "OpenStax Physics",
        "category": "Physics",
        "content": (
            "Nuclear fission splits heavy nuclei such as Uranium-235 into lighter fragments, "
            "releasing energy and long-lived radioactive waste. Nuclear fusion combines light "
            "nuclei like deuterium and tritium at extreme temperatures (>100 million K) into "
            "helium, yielding higher energy density per kilogram with minimal long-lived waste."
        ),
    },
]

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

for art in ARTICLES:
    cur.execute(
        "INSERT INTO articles_fts (id, title, source, category, content) VALUES (?, ?, ?, ?, ?)",
        (art["id"], art["title"], art["source"], art["category"], art["content"]),
    )

conn.commit()

# Test real BM25 query
test_rows = cur.execute(
    """
    SELECT title, source, round(bm25(articles_fts), 3) as score
    FROM articles_fts
    WHERE articles_fts MATCH 'bronze OR drought'
    ORDER BY score
    LIMIT 3
    """
).fetchall()

conn.close()

# Also export JSON pack for web/PWA fallback
Path("public/corpus.json").write_text(json.dumps(ARTICLES, indent=2), encoding="utf-8")

print(f"Built {db_path} ({db_path.stat().st_size} bytes) with {len(ARTICLES)} FTS5 articles.")
print("BM25 test query ('bronze OR drought'):", test_rows)
