"""
config.py
---------
Central configuration for the Dark Souls 3 KG-Grounded QA System.
Loads the GROQ_API_KEY from a .env file — never hardcoded.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env from the same directory as this file ──────────────────────────
_HERE = Path(__file__).parent
load_dotenv(_HERE / ".env")

# ── Groq settings ────────────────────────────────────────────────────────────
GROQ_API_KEY: str = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL: str = "qwen/qwen3.8-27b"         # active & verified on Groq API
# GROQ_MODEL = "openai/gpt-oss-120b"        # alternative available on account

# ── Knowledge graph file paths ────────────────────────────────────────────────
_PARENT = _HERE.parent

# Check official root folders first, fallback to finalsubmission
if (_PARENT / "Ontology" / "ontologywithIndividuals.ttl").exists():
    ONTOLOGY_PATH: Path = _PARENT / "Ontology" / "ontologywithIndividuals.ttl"
else:
    ONTOLOGY_PATH: Path = _PARENT / "finalsubmission" / "ontologywithIndividuals.ttl"

if (_PARENT / "RDF_Knowledge_Graph" / "darksouls3_dataa.ttl").exists():
    DATA_PATH: Path = _PARENT / "RDF_Knowledge_Graph" / "darksouls3_dataa.ttl"
else:
    DATA_PATH: Path = _PARENT / "finalsubmission" / "darksouls3_dataa.ttl"

# ── RDF namespace prefix ─────────────────────────────────────────────────────
DS3_PREFIX = "http://www.darksouls3.org/ontology#"
DS3_NS     = f"PREFIX ds3: <{DS3_PREFIX}>"

def check_config(require_api_key: bool = False) -> None:
    """Check configuration and paths. Warns if API key is not yet set."""
    for p in (ONTOLOGY_PATH, DATA_PATH):
        if not p.exists():
            raise FileNotFoundError(f"Required KG file not found: {p}")

    if not GROQ_API_KEY or GROQ_API_KEY.strip() == "your_groq_api_key_here":
        if require_api_key:
            raise EnvironmentError(
                "GROQ_API_KEY not set. Copy .env.example to .env and add your key."
            )
        else:
            print("  ⚠️  Notice: GROQ_API_KEY is not set in .env. Running in demonstration mode.")
            print("      To enable live Groq calls, add your key to iteration2/.env")
