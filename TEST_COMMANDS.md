# 🧪 Dark Souls 3 KG-QA — Quick Test Commands & Instructions

This document lists all commands to run, test, and demonstrate the Dark Souls 3 Knowledge-Grounded QA System.

---

## 1. 🌐 Visual Web Interface (Streamlit UI)

Launches the dual-pane interactive web application in your browser.

```powershell
cd c:\Users\ranaz\OneDrive\Documents\krr-project\iteration2
streamlit run kg_qa_app.py
```
- **URL:** Automatically opens at `http://localhost:8501`
- **Features:**
  - **Left Column:** Displays the step-by-step Knowledge Graph reasoning path and raw retrieved triples.
  - **Right Column:** Displays the Groq LLM grounded answer, cited evidence, and provenance metadata.
  - **Sidebar:** 15 pre-built, one-click example question buttons.

---

## 2. 💻 Interactive Terminal App (CLI)

Runs the direct command-line conversational interface.

```powershell
cd c:\Users\ranaz\OneDrive\Documents\krr-project\iteration2
python kg_qa_app.py
```
- **How to use:** Enter any question at the `❓ Your question:` prompt.
- **To exit:** Type `exit`, `quit`, or `q`.

---

## 3. ⚡ Quick Automated Multi-Hop Chains Verification

Tests all 6 multi-hop reasoning chains in 2 seconds against the 5,611-triple knowledge graph.

```powershell
cd c:\Users\ranaz\OneDrive\Documents\krr-project\iteration2
python test_chains.py
```
- **What it verifies:**
  1. `Chain 1 (Boss → Soul → Transposed Weapon)`: Curse-rotted Greatwood $\to$ Hollowslayer Greatsword
  2. `Chain 2 (Boss Weakness Exploit Match)`: Pontiff Sulyvahn (weak to Fire) $\leftarrow$ Black Knight Greataxe
  3. `Chain 3 (Boss → Arena → Area → Level)`: Nameless King $\to$ Archdragon Peak $\to$ Level 85
  4. `Chain 4 (NPC → Questline → Secret Ending)`: Anri of Astora $\to$ Usurpation of Fire
  5. `Chain 5 (Transitive Area Progression)`: `succeedsArea+` reachability from Firelink Shrine
  6. `Chain 6 (Optional Boss Transpositions)`: Nameless King $\to$ Dragonslayer Spear (Lightning)

---

## 4. 📊 10-CQ Comparative Evaluation (LLM-Only vs. KG-Grounded)

Runs the 10 competency questions through both settings and updates the CSV/JSON results.

```powershell
cd c:\Users\ranaz\OneDrive\Documents\krr-project\iteration2
python evaluation.py
```
- **Output Files:**
  - `iteration2/evaluation_results/evaluation_summary.csv`
  - `iteration2/evaluation_results/evaluation_full.json`

---

## 5. 🔍 Explainability & Provenance (3 Scenarios)

Executes the 3 required provenance demonstrations (Explicit, Multi-Hop Inferred, and Insufficient Evidence).

```powershell
cd c:\Users\ranaz\OneDrive\Documents\krr-project\iteration2
python provenance.py
```
- **Output File:**
  - `iteration2/provenance_results/provenance_examples.json`

---

## 📋 Recommended Test Questions to Copy & Paste

You can paste any of these directly into the Terminal CLI or Streamlit text input:

### 🗡️ Multi-Hop Weapon Transpositions
- `What weapon can I get from Curse-rotted Greatwood?`
- `What weapon can I get from Abyss Watchers?`
- `What weapon can I get from Nameless King?`
- `What weapon can I get from Vordt?`
- `What weapon can I get from Oceiros?`
- `What weapon can I get from Pontiff Sulyvahn?`
- `What weapon can I get from Dragonslayer Armour?`

### 🛡️ Boss Weakness Exploitation (Join Queries)
- `What weapons exploit Pontiff Sulyvahn weakness?`
- `What weapons exploit Iudex Gundyr weakness?`

### 🗺️ Area & Level Traversal
- `What level should I be for Nameless King?`
- `What level should I be for Soul of Cinder?`
- `List all DLC areas.`

### 📜 NPC Questlines & Secret Endings
- `Which NPCs lead to secret endings?`
- `What ending does Anri of Astora lead to?`

### ⚡ Elemental Weapon Drops
- `What lightning damage weapons come from optional bosses?`

### 📈 Statistical Aggregation
- `What is the average, maximum, and minimum health points across all bosses?`
- `How many weapons are in each weapon category?`

### 🚫 Insufficient Evidence Handling (Refusal Demo)
- `What is the best PvP invasion build for Ringed City?`
*(Notice: The system presents verified area facts and explicitly refuses to hallucinate unverified PvP meta builds!)*
