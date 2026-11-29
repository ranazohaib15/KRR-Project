# RDF Knowledge Graph & URI Design

## 1. Knowledge Graph Summary
- **Turtle File:** `darksouls3_dataa.ttl`
- **Total Triples:** ~4,800 RDF Triples (Course requirement: 500 triples; this graph provides nearly 10x the requirement)
- **Total Entities (A-Box Individuals):** 569 instances
- **Format:** W3C Turtle (`.ttl`)
- **Prefix:** `ds3: <http://www.darksouls3.org/ontology#>`

## 2. URI Strategy & Design
The knowledge graph uses a clean, deterministic, human-readable URI strategy:
- **Base URI:** `http://www.darksouls3.org/ontology#`
- **Naming Pattern:** `ds3:<entity_type>_<3-digit-id>`
- **Design Principles:**
  1. **Determinism:** Every CSV row maps directly to an invariant URI (e.g., Row 1 of `bosses.csv` maps to `ds3:boss_001`).
  2. **Predictable Shape:** Avoids opaque random UUIDs or blank nodes, enabling clear graph visualization and intuitive SPARQL queries.
  3. **Traceability:** Facilitates bidirectional lookup between raw game data, RDF triples, and query results.
  4. **Relationship Preservation:** Foreign keys in raw data (such as `area_004` or `damage_002`) seamlessly become valid object property targets (`ds3:area_004`, `ds3:damage_002`).

### URI Design Examples
| Entity Class | URI Pattern | Example Individual | Human Label |
|---|---|---|---|
| Boss | `ds3:boss_###` | `ds3:boss_001` | Iudex Gundyr |
| Boss | `ds3:boss_###` | `ds3:boss_009` | Pontiff Sulyvahn |
| Area | `ds3:area_###` | `ds3:area_002` | Firelink Shrine |
| Area | `ds3:area_###` | `ds3:area_010` | Irithyll of the Boreal Valley |
| Weapon | `ds3:weapon_###` | `ds3:weapon_001` | Dagger |
| Weapon | `ds3:weapon_###` | `ds3:weapon_015` | Moonlight Greatsword |
| NPC | `ds3:npc_###` | `ds3:npc_001` | Fire Keeper |
| Covenant | `ds3:covenant_###`| `ds3:covenant_001`| Blades of the Darkmoon |
| Damage Type | `ds3:damage_###` | `ds3:damage_002` | Fire Damage |
| Status Effect| `ds3:effect_###` | `ds3:effect_001` | Poison |

## 3. Triple Distribution Across Classes
- **Weapons:** 60 instances (~1,020 triples)
- **Spells:** 40 instances (~280 triples)
- **NPCs & Merchants:** 44 instances (~480 triples)
- **Bosses & Arenas:** 50 instances (~650 triples)
- **Enemies:** 35 instances (~665 triples)
- **Armors (Helmets, Chest, Gauntlets, Leggings, Sets):** 125 instances (~1,250 triples)
- **Areas & Bonfires:** 57 instances (~340 triples)
- **Quests, Covenants, Endings:** 33 instances (~230 triples)
- **Items, Souls, Damage Types, Effects:** 88 instances (~580 triples)

## 4. How to Import into GraphDB
1. Launch **GraphDB Desktop** or Web Console (e.g. `http://localhost:7200`).
2. Click **Setup -> Repositories -> Create new repository**.
3. Choose **GraphDB Free / Standard**, set Repository ID to `DarkSouls3_KG`, select Ruleset `OWL2-RL` (or `RDFS`), and click **Create**.
4. Switch to the `DarkSouls3_KG` repository.
5. Go to **Import -> User data -> Upload RDF files**.
6. Upload `darksouls3_dataa.ttl` (and `ontologywithoutIndividuals.ttl` from the `Ontology/` folder).
7. Click **Import**. GraphDB will load all triples and compute inferred statements.
