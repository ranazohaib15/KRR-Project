# Dataset Documentation & Transformation

## 1. Domain & Data Overview
- **Domain:** Video Game Knowledge Graphs (Dark Souls 3 – Bosses, Areas, Weapons, NPCs, Items, Quests, Mechanics)
- **Course:** AI-3001 Knowledge Representation & Reasoning (Fall 2026)
- **Instructor:** Ms. Mehreen Javaid
- **Team Name:** Soul of Cinder
- **Team Members:**
  - Rana Muhammad Zohaib (23i-0096)
  - Abdur Rehman (23i-2082)

## 2. Data Sources
The dataset was gathered and curated from multiple primary and secondary sources:
1. **Primary Sources:**
   - In-game item descriptions, statistics, and weapon scaling parameters directly from Dark Souls 3 (FromSoftware, Bandai Namco).
   - Dark Souls 3 Community Wiki (Fextralife & Wikidot).
   - Extracted game parameter files and regulation data.
2. **Secondary Sources:**
   - Official Strategy Guides (Future Press) for verified boss HP, absorptions, and weakness values.
   - Speedrunning & progression routes for area succession chains and key item requirements.

## 3. Data Cleaning & Preparation
To ensure semantic consistency and RDF mapping fidelity, the following data cleaning procedures were applied:
1. **Entity Name Standardization:** Unified character and boss naming conventions (e.g., standardizing "Iudex Gundyr" vs. "Judge Gundyr").
2. **Numeric Normalization:** Normalized floating-point values for weights and percentages; unified damage values and defenses across physical, magic, fire, lightning, and dark attributes.
3. **Missing Value Imputation:** Cross-referenced incomplete boss soul transposition pathways and quest stages using community-verified databases.
4. **Relational Consistency:** Ensured bidirectional consistency (e.g., if Boss $B$ drops Soul $S$, then Soul $S$ references $B$; if Area $A_2$ succeeds Area $A_1$, both are registered in the succession network).
5. **Deduplication:** Merged duplicate enemy variants and consolidated armor sets into canonical four-piece sets (Helmet, Chest Armor, Gauntlets, Leggings).

## 4. Extracted CSV Datasets Summary
| CSV File | Entity Class | Row Count | Key Attributes |
|---|---|---|---|
| `bosses.csv` | `ds3:Boss` | 25 | HP, souls, absorptions, resistances, weaknesses, drops, location, isOptional |
| `enemies.csv` | `ds3:Enemy` | 35 | HP, souls, pack size, respawns, location, weaknesses, drops |
| `npcs.csv` | `ds3:NPC` | 36 | Location, covenant, questline, summonable, items given/sold |
| `merchants.csv` | `ds3:Merchant` | 8 | Sells items, location, covenant |
| `weapons.csv` | `ds3:Weapon` | 60 | Category, weight, damage types, STR/DEX/INT/FTH reqs, effects |
| `helmets.csv` | `ds3:Helmet` | 25 | Weight, poise, defenses, resistances, armor set |
| `chest_armors.csv` | `ds3:ChestArmor` | 25 | Weight, poise, defenses, resistances, armor set |
| `gauntlets.csv` | `ds3:Gauntlets` | 25 | Weight, poise, defenses, resistances, armor set |
| `leggings.csv` | `ds3:Leggings` | 25 | Weight, poise, defenses, resistances, armor set |
| `armor_sets.csv` | `ds3:ArmorSet` | 25 | Set name |
| `areas.csv` | `ds3:Area` | 22 | Is DLC, recommended level, bonfires count, succeeds area |
| `boss_arenas.csv` | `ds3:BossArena` | 25 | Area mapping, contains boss |
| `bonfires.csv` | `ds3:Bonfire` | 35 | Within area, can warp to |
| `quests.csv` | `ds3:Quest` | 20 | Number of stages, leads to ending, missable, requirements |
| `covenants.csv` | `ds3:Covenant` | 9 | Leader, max rank, hostile covenants |
| `spells.csv` | `ds3:Spell` | 40 | FP cost, cast time, INT/FTH requirements, damage type |
| `consumables.csv` | `ds3:Consumable` | 25 | Max carry, sell price, effect caused, value, duration |
| `key_items.csv` | `ds3:KeyItem` | 20 | Opens location, unlocks bonfire |
| `boss_souls.csv` | `ds3:BossSoul` | 25 | Soul value, transposes into weapons/spells |
| `damage_types.csv` | `ds3:DamageType` | 9 | Physical, Strike, Slash, Thrust, Magic, Fire, Lightning, Dark |
| `status_effects.csv` | `ds3:StatusEffect` | 5 | Poison, Toxic, Bleed, Frost, Curse |
| `weapon_categories.csv` | `ds3:WeaponCategory`| 24 | Category name |
| `endings.csv` | `ds3:Ending` | 4 | Ending name, is secret ending |

## 5. Automated RDF Generation
To regenerate the RDF Turtle graph from these CSV files, run:
```bash
python convert_csv_to_rdf.py
```
This script reads all 23 CSV files and generates valid RDF triples following the ontology specification.
