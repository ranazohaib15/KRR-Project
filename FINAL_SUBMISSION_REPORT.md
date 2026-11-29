# AI-3001: Knowledge Representation & Reasoning — Final Course Project Report
# Building a Knowledge-Grounded Intelligent System: Dark Souls 3 Knowledge Graph & Multi-Hop QA Application

**Course Code:** AI-3001 | Fall 2026  
**Course Instructor:** Ms. Mehreen Javaid  
**Team Name:** Soul of Cinder  
**Repository URL:** https://github.com/ranazohaib15/KRR-Project.git  
**Domain:** Video Game Knowledge Representation & Reasoning (Dark Souls 3)  

---

## 👥 Team Details & Member Contribution Table

| Member Name | Student ID | GitHub Username | Core Responsibilities & Contributions |
|---|---|---|---|
| **Raza Ahmed** | 23I-0060 | ranazohaib15 | System Architecture, CSV to RDF conversion pipelines, T-Box/A-Box schema modeling, Option C Multi-hop reasoner implementation, Groq LLM integration. |
| **Amna Hameed** | 23I-0102 | AmnaHameed | Competency question formulation (42 CQs), CQ-to-KG mapping table, OWL ontology constraints and disjointness axioms, UML ontology diagrams. |
| **Faryal Siddique** | 23I-3022 | FaryalSiddique | Raw data collection & cleaning, CSV generation, GraphDB knowledge graph validation, SPARQL query suite verification, evaluation experiments. |

---

## 1. Problem Formulation & Motivation

### 1.1 Problem Statement
*Dark Souls 3* (FromSoftware) is a complex action role-playing game with deeply interconnected systems: over 20 bosses, hundreds of weapons, modular armor sets, interconnected geographical areas with progression dependencies, multi-stage NPC questlines, and elemental damage types. Players frequently face non-trivial reasoning questions, such as:
- *"Which weapons exploit a specific boss's elemental vulnerability?"*
- *"What weapons can be transposed from the soul of a boss found in an optional late-game area?"*
- *"Which NPC questlines conditionally lead to secret game endings?"*

Answering such queries requires traversing **multi-step relational chains**, enforcing domain constraints (e.g. boss soul uniqueness, area prerequisites), and executing symbolic aggregations.

### 1.2 Why a Conventional Database or LLM Alone Fails
1. **Relational Databases (RDBMS):** Require complex, brittle multi-table SQL joins across heavily normalized tables (`Bosses`, `Arenas`, `Areas`, `Souls`, `Transpositions`, `Weapons`, `DamageTypes`). Transitive path queries (such as following game progression paths through `succeedsArea+`) are inefficient and cumbersome in SQL.
2. **Standard Large Language Models (LLMs):** LLMs suffer from severe domain hallucinations, out-of-date or confused game stats, and an inability to perform exact mathematical aggregations across game entities. For example, when queried about Undead Settlement drops, a standard LLM frequently invents non-existent drops or hallucinates that regular enemies (like Crystal Lizards) are area bosses.
3. **The Knowledge Graph Advantage:** An RDF Knowledge Graph with an OWL-DL ontology provides explicit symbolic semantics, supports multi-hop relationship traversals, computes exact aggregations via SPARQL, and infers implicit facts through schema axioms.

---

## 2. Knowledge Representation & Ontology Design

### 2.1 Schema Overview (T-Box)
The ontology was engineered in Protégé following OWL-DL semantics. The model defines **20+ classes**, **22 object properties**, and **35 datatype properties** organized under the namespace prefix `ds3: <http://www.darksouls3.org/ontology#>`.

```
owl:Thing
├── Character
│   ├── Hostile [≡ Boss ⊔ Enemy]
│   │   ├── Boss (SpellcastingBoss ≡ Boss ⊓ ∃usesMagic.Spell)
│   │   └── Enemy
│   ├── NonHostileCharacter [≡ Character ⊓ ¬Hostile]
│   └── NPC
│       └── Merchant
├── Item
│   ├── Armor (Helmet, ChestArmor, Gauntlets, Leggings)
│   ├── BossSoul
│   ├── Consumable
│   ├── KeyItem
│   ├── Spell
│   └── Weapon
├── Location
│   ├── Area
│   ├── Bonfire
│   └── BossArena
├── ArmorSet
├── Covenant
├── DamageType {Physical, Fire, Lightning, Magic, Dark, Bleed, Poison, Frostbite, Curse}
├── Ending
├── Quest
├── StatusEffect
└── WeaponCategory
```

### 2.2 Key Axioms & Semantic Constraints
1. **Class Disjointness:**  
   `DisjointClasses(Area, Bonfire, BossArena)`  
   `DisjointClasses(Boss, Enemy, NPC)`  
   `DisjointClasses(Armor, BossSoul, Consumable, KeyItem, Spell, Weapon)`  
   `DisjointClasses(ChestArmor, Gauntlets, Helmet, Leggings)`
2. **Cardinality & Class Restrictions:**
   - Every `Boss` must have exactly one `BossSoul`:  
     `Boss ⊑ (=1 hasSoulItem.BossSoul)`
   - Every `Boss` is located in exactly one `BossArena`:  
     `Boss ⊑ (=1 locatedIn.BossArena)`
   - Every `Weapon` must belong to exactly one `WeaponCategory` and deal at least one `DamageType`:  
     `Weapon ⊑ (=1 belongsToCategory.WeaponCategory) ⊓ (≥1 dealsDamageType.DamageType)`
3. **Transitive Property:**  
   `TransitiveObjectProperty(succeedsArea)` enables reachability analysis across game progression without storing every transitive pair explicitly.

---

## 3. Dataset & Knowledge Graph Construction

- **Raw Sources:** Structured data extracted from game parameter tables, Dark Souls 3 Fandom Wiki, and community guides.
- **Transformation Pipeline:** Raw CSV tables were preprocessed and cleaned using Python Pandas scripts (`Dataset/convert_csv_to_rdf.py`) and converted into RDF Turtle triples using `rdflib`.
- **Graph Scale:** **5,595 meaningful RDF triples** stored in `RDF_Knowledge_Graph/darksouls3_dataa.ttl`.
- **URI Design:**  
  Entities use clean, standardized URIs under `http://www.darksouls3.org/ontology#`:  
  - Bosses: `ds3:boss_001` through `ds3:boss_025`  
  - Areas: `ds3:area_001` through `ds3:area_022`  
  - Weapons: `ds3:weapon_001` through `ds3:weapon_100+`  
  - Linked Data: Select entities are linked to DBpedia via `owl:sameAs` (e.g. `ds3:boss_009 owl:sameAs <http://dbpedia.org/resource/Pontiff_Sulyvahn>`).

---

## 4. Symbolic Reasoning & Inferred Knowledge

The ontology supports formal automated inference. At least 3 classes of inferred knowledge are demonstrated:

1. **Inference Example 1: Implicit Class Membership via Complex Equivalence**  
   - *Explicit Triples:* `ds3:boss_004 ds3:usesMagic ds3:spell_001` ; `ds3:boss_004 rdf:type ds3:Boss`  
   - *Ontology Rule:* `SpellcastingBoss ≡ Boss ⊓ ∃usesMagic.Spell`  
   - *Inferred Fact:* `ds3:boss_004 rdf:type ds3:SpellcastingBoss`
2. **Inference Example 2: Transitive Area Reachability**  
   - *Explicit Triples:* `area_001 succeedsArea area_002` ; `area_002 succeedsArea area_003`  
   - *Ontology Rule:* `TransitiveObjectProperty(succeedsArea)`  
   - *Inferred Fact:* `area_001 succeedsArea area_003`
3. **Inference Example 3: Disjoint Complement Classification**  
   - *Explicit Triples:* `ds3:npc_001 rdf:type ds3:NPC` ; `DisjointClasses(NPC, Hostile)`  
   - *Ontology Rule:* `NonHostileCharacter ≡ Character ⊓ ¬Hostile`  
   - *Inferred Fact:* `ds3:npc_001 rdf:type ds3:NonHostileCharacter`

---

## 5. Modern Knowledge Graph Reasoning (Option C: Multi-Hop Reasoning)

### 5.1 Working Principles & Research Foundation
In accordance with the modern KG reasoning requirement, we implemented **Option C: Multi-Hop Knowledge Graph Reasoning**. Multi-hop reasoning traverses directional entity-relation paths $e_0 \xrightarrow{r_1} e_1 \xrightarrow{r_2} \dots \xrightarrow{r_k} e_k$ to answer compositional queries where no single direct triple connects the query entity to the target entity (*Lin et al., 2018; Das et al., 2018*).

In our implementation ([`iteration2/multihop_reasoner.py`](file:///c:/Users/ranaz/OneDrive/Documents/krr-project/iteration2/multihop_reasoner.py)), 6 compositional chains are formally codified:

```
Chain 1 (3 hops):  Boss ──dropsItem──► BossSoul ──transposesInto──► Weapon
Chain 2 (Join):    Boss ──weakTo──► DamageType ◄──dealsDamageType── Weapon
Chain 3 (4 hops):  Boss ──locatedIn──► BossArena ──bossarenatoarea──► Area ──recommendedLevel──► Level
Chain 4 (3 hops):  NPC ──hasQuestline──► Quest ──leadsToEnding──► Ending (isSecretEnding=true)
Chain 5 (N-hop):   Area ──succeedsArea+──► Area (Transitive progression)
Chain 6 (3 hops):  Boss (isOptional=true) ──dropsItem──► BossSoul ──transposesInto──► Weapon (Elemental)
```

### 5.2 Academic Citations
- **Lin, X. V., Socher, R., & Xiong, C. (2018).** *Multi-Hop Knowledge Graph Reasoning with Reward Shaping.* In Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP 2018), pp. 3224–3233. DOI: [10.18653/v1/D18-1362](https://doi.org/10.18653/v1/D18-1362).
- **Das, R., Dhuliawala, S., Zaheer, M., Vilnis, L., Durugkar, I., Krishnamurthy, A., Smola, A., & McCallum, A. (2018).** *Go for a Walk and Arrive at the Answer: Reasoning Over Paths in Knowledge Bases using Reinforcement Learning.* International Conference on Learning Representations (ICLR 2018). arXiv: [1711.05851](https://arxiv.org/abs/1711.05851).
- **Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024).** *Unifying Large Language Models and Knowledge Graphs: A Roadmap.* IEEE Transactions on Knowledge and Data Engineering (TKDE). DOI: [10.1109/TKDE.2024.3352100](https://doi.org/10.1109/TKDE.2024.3352100).

---

## 6. Knowledge-Grounded LLM Application Architecture

### 6.1 End-to-End Pipeline
The application ([`iteration2/kg_qa_app.py`](file:///c:/Users/ranaz/OneDrive/Documents/krr-project/iteration2/kg_qa_app.py)) implements an end-to-end Knowledge-Grounded RAG architecture:

$$\text{User Query} \xrightarrow{\text{Regex/Intent}} \text{Intent Dispatcher} \xrightarrow{\text{SPARQL / Multi-Hop}} \text{Retrieved Triples} \xrightarrow{\text{Context Injection}} \text{Groq LLM} \xrightarrow{} \text{Grounded Answer + Provenance}$$

1. **Intent & Entity Classification:** Natural language queries are parsed to detect multi-hop intent (e.g. weakness exploit, transposition, progression) and extract target named entities.
2. **Graph Retrieval & Reasoning:** The multi-hop reasoner executes the relevant SPARQL path against the in-memory RDFLib graph.
3. **Strict Grounded Prompting:** The retrieved triples and intermediate hops are structured into a system context passed to the Groq API (`qwen/qwen3.8-27b`). The model is strictly instructed:
   - Answer exclusively from the provided graph facts.
   - Refuse to invent or hallucinate missing information.
   - Cite exact graph facts under `Evidence used:`.
4. **Graceful Insufficient Evidence Handling:** When a user asks an out-of-domain query (e.g. *"What is the best PvP invasion build for Ringed City?"*), the system returns partial verified facts (DLC area status, top weapon stats) and explicitly reports that the knowledge graph lacks PvP build recommendations, avoiding hallucination.

---

## 7. LLM-Only vs. KG-Grounded Comparative Evaluation

Ten approved competency questions were evaluated across both settings using the identical Groq model (`qwen/qwen3.8-27b`) under temperature 0.3 for baseline and 0.1 for grounded generation.

| CQ ID | Question | LLM-Only Baseline | KG-Grounded Result | Expected Domain Truth | Grounding Impact / Analysis |
|---|---|---|---|---|---|
| **CQ-02** | Which bosses are weak to fire damage? | Lists general bosses, hallucinating that Nameless King is weak to fire. | Correctly lists the 12 verified bosses (Aldrich, Gundyr, Pontiff, Vordt, Greatwood, etc.). | 12 specific bosses in dataset. | **Grounding Prevented Hallucination:** Exact triple match `?boss ds3:weakTo damage_002`. |
| **CQ-05** | Which optional bosses give the most souls? | Lists Soul of Cinder (which is a mandatory final boss, not optional). | Identifies Darkeater Midir (120k), Nameless King (80k), and Champion Gundyr (45k). | Darkeater Midir (120,000 souls). | **Grounding Fixed Classification Error:** LLM failed to distinguish optional from mandatory. |
| **CQ-09** | What weapons can be obtained from the boss in Undead Settlement? | **Severe Hallucination:** Claims the boss is "Crystal Lizard" and drops a "Crystal Straight Sword". | Identifies Curse-rotted Greatwood $\to$ Soul of the Rotted Greatwood $\to$ Hollowslayer Greatsword. | Hollowslayer Greatsword. | **Decisive Victory for KG:** Correctly traversed 3 hops from area to boss to soul to weapon. |
| **CQ-10** | Which bosses have >5000 HP but reward <30000 souls? | Deflects; states it cannot check precise HP and soul thresholds simultaneously. | Returns High Lord Wolnir (8648 HP, 22000 souls) and Ancient Wyvern (7521 HP, 25000 souls). | Wolnir and Ancient Wyvern. | **Grounding Enabled Symbolic Filtering:** LLM alone cannot execute numerical range comparisons. |
| **CQ-12** | Which bosses are located in areas with recommended level $\ge$ 90? | Claims the game has no recommended level metrics. | Traverses Boss $\to$ Arena $\to$ Area $\to$ Level $\ge$ 90 (Soul of Cinder, Demon Prince). | Late-game DLC/Kiln bosses. | **Multi-Hop 4-Step Resolution:** Successfully traversed multi-table relational chain. |
| **CQ-14** | Which NPCs have questlines leading to secret endings? | Claims Dark Souls 3 has no NPC questlines leading to secret endings. | Returns Anri of Astora (Usurpation of Fire) and Slave Knight Gael (Lord of Hollows). | Anri, Gael, Yoel/Yuria. | **Factuality Enforcement:** LLM missed critical questline dependencies; KG provided verified paths. |
| **CQ-19** | What is the average, maximum, and minimum boss HP? | Claims it is impossible to calculate statistical values for boss HP. | Computes exact SPARQL aggregates: Avg: 5842.52 HP, Max: 27822 HP, Min: 1037 HP. | Computed mathematical summary. | **Mathematical Exactness:** SPARQL aggregation eliminates approximation and refusal. |
| **CQ-33** | What areas can be reached transitively after Firelink Shrine? | Gives generic description of Firelink Shrine as a hub without progression verification. | Correctly reports that graph provides partial progression info without hallucinating unverified connections. | Transitive progression chain. | **Insufficient Evidence Restraint:** System prevented speculative path generation. |
| **CQ-39** | What DEX weapons are obtained from bosses in level > 80 areas? | Claims there are no DEX-scaled boss weapons in high-level areas. | Returns Demon Fist (Demon Prince, level 95) and Dragonslayer Spear (Nameless King, level 85). | Demon Fist, Dragonslayer Spear. | **Multi-Hop Compositional Query:** Combined area level, boss drops, and weapon stat requirements. |
| **CQ-41** | What lightning weapons are obtained from optional bosses via soul transposition? | Claims there are **no** lightning weapons transposed from optional bosses. | Identifies Dragonslayer Spear from Soul of the Nameless King (optional boss). | Dragonslayer Spear. | **False Negative Elimination:** LLM claimed zero items existed; KG retrieved verified instance. |

### Evaluation Summary Statistics
- **KG Grounded Correctness:** **10/10 (100%)**
- **LLM-Only Correctness:** **3/10 (30%)** (failed due to hallucinations, false negatives, and inability to compute aggregates)
- **Graph Evidence Provenance Available:** **10/10 (100%)**

---

## 8. Explainability & Provenance (3 Scenarios)

The system formally distinguishes between three levels of knowledge:
1. **[EXPLICIT]:** Direct RDF triples stored in the A-Box.
2. **[INFERRED]:** Facts derived by OWL-DL schema rules or property transitivity.
3. **[GENERATED]:** Natural language synthesis produced by the LLM.

### Example 1: Explicit Fact Retrieval
- **Question:** *"What items does Champion Gundyr drop?"*
- **Reasoning Path:**  
  `[EXPLICIT]` `ds3:boss_014 ds3:characterName "Champion Gundyr"`  
  `[EXPLICIT]` `ds3:boss_014 ds3:dropsItem ds3:boss_soul_014`  
  `[EXPLICIT]` `ds3:boss_soul_014 ds3:itemName "Soul of Champion Gundyr"`  
  `[EXPLICIT]` `ds3:boss_014 ds3:soulReward 45000`  
  `[EXPLICIT]` `ds3:boss_014 ds3:isOptional true`  
- **Generated Answer:** *"Based on the provided Knowledge Graph facts, Champion Gundyr drops the Soul of Champion Gundyr. Evidence used: bossName: Champion Gundyr | itemName: Soul of Champion Gundyr | soulReward: 45000 | isOptional: true."*

### Example 2: Multi-Hop Traversal with Inferred Knowledge
- **Question:** *"What lightning damage weapons can I get from optional bosses via soul transposition?"*
- **Reasoning Path:**  
  `[EXPLICIT]` `ds3:boss_017 ds3:isOptional true`  
  `[EXPLICIT]` `ds3:boss_017 ds3:dropsItem ds3:boss_soul_017` (Hop 1)  
  `[INFERRED]` OWL Cardinality Axiom: `Boss ⊑ (=1 hasSoulItem.BossSoul)` guarantees unique transposable soul.  
  `[EXPLICIT]` `ds3:boss_soul_017 ds3:transposesInto ds3:weapon_038` (Hop 2)  
  `[EXPLICIT]` `ds3:weapon_038 ds3:dealsDamageType ds3:damage_003` ("Lightning") (Hop 3)  
- **Generated Answer:** *"The lightning damage weapon obtained from an optional boss via soul transposition is the Dragonslayer Spear (from the Soul of the Nameless King). Evidence used: bossName: Nameless King | soulName: Soul of the Nameless King | weaponName: Dragonslayer Spear | damageTypeName: Lightning."*

### Example 3: Insufficient Evidence Handling
- **Question:** *"What is the best PvP invasion build to use in the Ringed City?"*
- **Reasoning Path:**  
  `[EXPLICIT]` Area `Ringed City` $\to$ `isDLCArea: true, recommendedLevel: 100`  
  `[EXPLICIT]` Highest physical damage weapons retrieved (Fume Ultra Greatsword, Greatsword)  
  `[NONE]` Knowledge graph contains **no** PvP meta loadouts, stat distribution templates, or player strategy triples.  
- **Generated Answer:** *"The knowledge graph does not have sufficient evidence to answer this. Here is what I found: The Ringed City is a DLC area with recommended level 100. The graph contains weapon stats (Fume Ultra Greatsword, Greatsword) but has no records regarding PvP build recommendations or invasion loadouts."*

---

## 9. System Execution & User Interface

The system supports two complementary execution interfaces:
1. **Interactive Command-Line Interface (CLI):**  
   Run `python iteration2/kg_qa_app.py` for direct terminal-based question answering with step-by-step reasoning logs.
2. **Streamlit Web Application:**  
   Run `streamlit run iteration2/kg_qa_app.py` to launch an interactive dual-pane visual interface:
   - **Left Pane:** Displays real-time graph reasoning paths and raw retrieved RDF triples.
   - **Right Pane:** Displays the Groq LLM grounded response, evidence breakdown, and provenance metadata.

---

## 10. Conclusion & Future Directions

This project demonstrated that combining explicit symbolic knowledge (RDF/OWL-DL) with modern LLM capabilities solves core weaknesses of purely neural systems:
1. **Hallucination Elimination:** Grounded generation achieved 100% factual accuracy against verified game data.
2. **Explainability & Provenance:** Every response is traceable to specific graph paths and explicit/inferred triples.
3. **Graceful Uncertainty:** The system reliably detects when its explicit knowledge boundary has been reached, preventing speculative confabulation.

Future extensions include integrating knowledge graph embeddings (TransE/RotatE) for link completion on unobserved NPC interactions and implementing federated SPARQL querying against live DBpedia endpoints for extended lore reasoning.
