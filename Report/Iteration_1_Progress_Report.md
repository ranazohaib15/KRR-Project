# AI-3001 Knowledge Representation & Reasoning
# Project Work File – 1: Progress Report
**Submission Deadline:** 15 November 2026  
**Project Title:** Dark Souls 3 Knowledge Graph  
**Team Name:** Soul of Cinder  
**Selected Domain:** Video-Game Knowledge Graphs (Dark Souls 3 – Bosses, Areas, Weapons, NPCs, Items, Quests)

---

## 1. Team Details
| Member Name | Student ID | Major Role & Responsibilities |
|---|---|---|
| **Rana Muhammad Zohaib** | 23i-0096 | Data collection, CSV dataset generation (23 tables), A-Box knowledge graph construction (~4,800 triples), Python CSV-to-RDF conversion script, GraphDB storage, and report documentation |
| **Abdur Rehman** | 23i-2082 | Competency questions design (20 core CQs), CQ-to-KG mapping table, T-Box ontology modeling in Protégé (30 classes, 29 object props), OWL DL reasoning axioms, SPARQL query implementation (42 queries), inference proofs, and UML modeling |

---

## 2. Completed Work in Iteration 1
1. **Domain Selection & Problem Definition:**
   - Selected the complex, highly interconnected universe of *Dark Souls 3*.
   - Proved novelty by showing that public linked open data (DBpedia/Wikidata) lacks structured game mechanics, boss weaknesses, item transpositions, and questline progression.
2. **Competency Questions:**
   - Designed 20 core competency questions and expanded them to 42 detailed SPARQL-executable questions.
   - Categorized into Multi-hop, Aggregation, Negation (NOT EXISTS), Transitive, Conditional, and Class Reasoning.
   - Built the complete CQ-to-KG mapping table.
3. **Ontology Design (T-Box):**
   - Implemented in Protégé 5.x.
   - Modeled **30 Classes**, **29 Object Properties**, and **69 Datatype Properties** (far exceeding the minimum 10 classes and 8 properties).
   - Incorporated 6 reasoning-enabling constructs: Transitive properties (`succeedsArea`), Functional properties (`belongsToCovenant`, `bossarenatoarea`), Union classes (`Hostile`), Intersection classes (`SpellcastingBoss`), Complement classes (`NonHostileCharacter`), and Disjoint classes.
4. **Dataset Collection & Knowledge Graph Construction (A-Box):**
   - Curated structured data across 23 entity categories.
   - Converted datasets into RDF Turtle (`darksouls3_dataa.ttl`) using a deterministic URI strategy (`http://www.darksouls3.org/ontology#`).
   - Populated **569 individuals** resulting in **~4,800 meaningful triples** (nearly 10x the 500-triple course requirement).
5. **GraphDB Storage & Visualization:**
   - Imported the graph into GraphDB repository under OWL2-RL reasoning.
   - Verified data integrity and generated visual graph representations.
6. **SPARQL Querying & Symbolic Reasoning:**
   - Implemented and executed 42 SPARQL queries covering basic patterns, FILTER, UNION, OPTIONAL, Aggregations, Multi-hop traversal, Property Paths, and Negation.
   - Documented 5 verified inference examples showing: Explicit Facts $\to$ Rule/Schema Knowledge $\to$ Inferred Fact.

---

## 3. Incomplete / Future Work (Milestones 4 & 5)
In accordance with the project roadmap, the following components are scheduled for subsequent iterations:
- **Milestone 4 (Modern Knowledge Graph Reasoning):** Implement Knowledge Graph Embeddings (TransE / ComplEx) or Link Prediction to predict missing weapon-boss weakness links and undiscovered NPC associations.
- **Milestone 5 (Knowledge-Grounded LLM Application):** Build an end-to-end GraphRAG pipeline where natural language user questions retrieve context from the KG via SPARQL before prompting an LLM.
- **Evaluation:** Conduct comparative evaluation between LLM-only and KG-grounded answers across 10 competency questions.

---

## 4. Issues Faced & Resolutions
1. **Issue:** GraphDB namespace prefixes not automatically binding in visual graph.  
   *Resolution:* Declared standard `@prefix ds3:` and `@base` explicitly at the head of all TTL files and pre-registered the namespace in GraphDB repository settings.
2. **Issue:** Modeling multi-valued properties (e.g., bosses dropping multiple items or weak to multiple damage types) in tabular CSVs without data explosion.  
   *Resolution:* Used semicolon-delimited lists in CSV cells and designed the Python RDF converter to parse and generate multiple independent RDF statement triples for each object.
3. **Issue:** Transitive property paths running into infinite recursion in cyclical area paths.  
   *Resolution:* Structured area progression hierarchically using directed `succeedsArea` links representing canonical storyline progression.

---

## 5. Detailed Individual Contribution Statements
- **Rana Muhammad Zohaib (23i-0096):**
  - Spearheaded domain research and data extraction from game parameter files, Fextralife Wiki, and official strategy guides.
  - Formatted, cleaned, and normalized 23 tabular CSV datasets covering Bosses, Enemies, Weapons, Armors, NPCs, Spells, Quests, and Covenants.
  - Engineered the automated Python CSV-to-RDF conversion script (`convert_csv_to_rdf.py`) to systematically map CSV records to RDF statements.
  - Generated the full A-Box Turtle knowledge graph containing 569 instances and ~4,800 triples.
  - Set up and managed the GraphDB repository (`DarkSouls3_KG`), imported ontology and data under `OWL2-RL`, and generated knowledge graph visualizations.
  - Authored report sections on Dataset Source, Data Cleaning & Normalization, URI Strategy, and GraphDB Storage.

- **Abdur Rehman (23i-2082):**
  - Formulated the 20 primary competency questions (and 42 expanded queries) and developed the comprehensive CQ-to-KG mapping table.
  - Designed the formal T-Box ontology schema in Protégé 5.x, defining 30 classes, 29 object properties, and 69 datatype properties.
  - Axiomatized Description Logic reasoning constructs: Transitive `succeedsArea`, Functional `belongsToCovenant`, Union `Hostile`, Intersection `SpellcastingBoss`, and Complement `NonHostileCharacter`.
  - Authored conceptual UML diagrams for both T-Box (conceptual model) and A-Box (instance relationships).
  - Wrote, optimized, and benchmarked all 42 SPARQL queries and documented the 5 formal inference proofs (Explicit Facts $\to$ Rule Knowledge $\to$ Inferred Fact) in GraphDB.
  - Authored report sections on Competency Questions, Ontology Design, Reasoning Axioms, and SPARQL Evaluation.
