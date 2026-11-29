# Dark Souls 3 — Knowledge-Grounded QA System
## AI-3001 KRR Project — Iteration 2

> **Team:** Soul of Cinder  
> **Domain:** Dark Souls 3 Video Game Knowledge Graph  
> **LLM:** Groq API (llama3-8b-8192)  
> **Modern KG Reasoning:** Option C — Multi-Hop KG Reasoning  
> **Deadline:** 29 November 2026

---

## Project Overview

This system answers natural-language questions about Dark Souls 3 by:
1. Retrieving verified facts from an RDF Knowledge Graph (5000+ triples)
2. Traversing multiple connected relationships (multi-hop reasoning)
3. Passing the retrieved context to Groq LLM for grounded, explainable answers

```
User Question → Intent Classifier → KG Retrieval / Multi-hop Reasoning
             → Retrieved Facts → Groq LLM → Grounded Answer + Evidence
```

---

## Repository Structure

```
krr-project/
├── finalsubmission/                    ← Iteration 1 deliverables
│   ├── ontologywithIndividuals.ttl     ← OWL ontology (T-Box + individuals)
│   ├── darksouls3_dataa.ttl            ← RDF instance data (5000+ triples)
│   ├── all_queries.rq                  ← 42 SPARQL queries (CQ1–CQ42)
│   └── ...
│
└── iteration2/                         ← Iteration 2 code (this folder)
    ├── config.py                        ← API key + file path config
    ├── kg_loader.py                     ← RDFLib KG loader
    ├── sparql_engine.py                 ← SPARQL query runner + query bank
    ├── multihop_reasoner.py             ← Multi-hop reasoning (6 chain types)
    ├── llm_groq.py                      ← Groq LLM integration
    ├── kg_qa_app.py                     ← Main QA application (CLI + Streamlit)
    ├── evaluation.py                    ← 10-CQ LLM-only vs KG-grounded eval
    ├── provenance.py                    ← 3 explainability examples
    ├── requirements.txt
    ├── .env.example                     ← Copy to .env and add your API key
    ├── .gitignore
    └── README.md
```

---

## Prerequisites

- Python 3.11+
- A free [Groq API key](https://console.groq.com)

---

## Setup

### 1. Install dependencies
```bash
cd iteration2
pip install -r requirements.txt
```

### 2. Configure API key
```bash
# Copy the example config
copy .env.example .env     # Windows
cp .env.example .env       # Mac/Linux

# Edit .env and add your Groq API key:
# GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
```

> ⚠️ **Never commit your `.env` file to GitHub.** It is in `.gitignore`.

### 3. Verify knowledge graph files exist
The TTL files should be in `../finalsubmission/`:
- `ontologywithIndividuals.ttl`
- `darksouls3_dataa.ttl`

---

## Running the Application

### Interactive CLI (recommended for demo)
```bash
cd iteration2
python kg_qa_app.py
```

### Streamlit Web UI
```bash
cd iteration2
streamlit run kg_qa_app.py
```

Then open `http://localhost:8501` in your browser.

---

## Running Evaluation (10 CQs)
```bash
cd iteration2
python evaluation.py
```
Results are saved to `evaluation_results/evaluation_summary.csv` and `evaluation_full.json`.

---

## Running Provenance Examples
```bash
cd iteration2
python provenance.py
```
Results are saved to `provenance_results/provenance_examples.json`.

---

## Running Multi-Hop Reasoner (standalone)
```bash
cd iteration2
python multihop_reasoner.py
```
Demonstrates all 6 reasoning chains with output.

---

## Example Questions

| Question | Intent | Chain Type |
|---|---|---|
| What weapon can I get from the Abyss Watchers? | boss_to_weapon | Multi-hop 3 hops |
| What is my recommended level for Nameless King? | boss_to_level | Multi-hop 4 hops |
| Which NPCs lead to secret endings? | npc_to_ending | Multi-hop 3 hops |
| What weapons exploit Dancer's weakness? | weakness_exploit | Multi-hop join |
| What areas come after Firelink Shrine? | area_progression | Transitive |
| What fire weapons come from optional bosses? | optional_fire_weapons | Multi-hop + filter |
| List all DLC areas | sparql_dlc_areas | SPARQL direct |
| What bosses use magic spells? | sparql_spellcasting | SPARQL direct |
| Average HP across all bosses? | sparql_boss_hp_stats | SPARQL aggregation |

---

## Multi-Hop Reasoning Chains (Option C)

| Chain | Hops | Query |
|---|---|---|
| Boss → BossSoul → Weapon | 3 | "What weapon from boss soul?" |
| Boss → Weakness ← Weapon | 3 (join) | "Which weapons exploit weakness?" |
| Boss → Arena → Area → Level | 4 | "What level for boss?" |
| NPC → Quest → Ending | 3 | "Who leads to secret endings?" |
| Area → `succeedsArea+` → Area | Transitive N | "What areas come after?" |
| Optional Boss → Soul → Fire Weapon | 3 + filter | "Fire weapons from optional bosses?" |

---

## Knowledge Graph Statistics (Iteration 1)

| Entity | Count |
|---|---|
| OWL Classes | 20+ |
| Object Properties | 20+ |
| Datatype Properties | 30+ |
| Total RDF Triples | 5000+ |
| Bosses | ~20 |
| Weapons | ~100 |
| Armor pieces | ~80 |
| Areas | ~21+ |
| NPCs | ~15+ |
| SPARQL queries | 42 |

---

## Academic Integrity

This project was developed for AI-3001 (Fall 2026). All code, ontology, and data
are original work by the team. External libraries and resources are cited in the
project report.

**Do not include API keys in any submitted code.**
