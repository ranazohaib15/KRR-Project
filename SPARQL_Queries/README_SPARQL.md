# SPARQL Queries Catalog & Execution Guide

## 1. Overview
This directory contains the SPARQL queries created to satisfy the competency requirements of the Dark Souls 3 Knowledge Graph.
- Total Queries Provided: **42 Queries** in `all_queries.rq`
- Core Competency Queries: **20 Queries** in `all_queries_original.rq`
- Individual showcase query files are provided for straightforward execution in GraphDB.

## 2. Requirement Coverage Matrix
The course requires at least 8 queries covering specific SPARQL features. Our query suite covers every single one:
| Requirement | Covered Queries | Example File |
|---|---|---|
| **Basic Graph Patterns** | CQ1, CQ3, CQ6, CQ8 | `cq03_strength_weapons.rq` |
| **FILTER** | CQ12, CQ15, CQ19, CQ29 | `cq23_filter_bosses_weak_to_fire.rq` |
| **OPTIONAL or UNION** | CQ39, CQ40 | `cq39_union_hostile_characters.rq` |
| **Aggregation (COUNT, AVG, SUM, GROUP BY)** | CQ12, CQ13, CQ14, CQ15 | `cq12_aggregation_average_boss_hp.rq` |
| **Multi-hop Traversal (3 to 5 hops)** | CQ1, CQ2, CQ5, CQ8, CQ9, CQ10 | `cq01_multihop_weapons_from_undead_settlement.rq` |
| **Property Paths / Transitivity** | CQ33, CQ34 | `cq33_transitive_path_firelink_shrine.rq` |
| **Negation (FILTER NOT EXISTS)** | CQ18, CQ19, CQ20, CQ21 | `cq18_negation_bosses_no_weapon_drop.rq` |
| **Inference-Dependent Queries** | CQ28, CQ33, CQ39, CQ41 | `cq41_complement_non_hostile_characters.rq` |

## 3. Key Query Descriptions

### CQ1 (Multi-Hop): Weapons obtained from boss souls in Undead Settlement
- **Path:** `Area -> BossArena -> Boss -> BossSoul -> Weapon`
- **File:** `cq01_multihop_weapons_from_undead_settlement.rq`

### CQ8 (Complex Multi-Hop): DEX weapons from bosses in late-game areas
- **Path:** `Weapon -> BossSoul -> Boss -> Area (recommendedLevel > 70) -> requiredDexterity >= 20`
- **File:** `cq08_multihop_dex_weapons_late_game.rq`

### CQ12 (Aggregation): Average HP of all bosses
- **Construct:** `AVG(?hp)` grouped across all `ds3:Boss` entities.
- **File:** `cq12_aggregation_average_boss_hp.rq`

### CQ13 (Aggregation + Filter): Average soul reward from non-optional bosses
- **Construct:** `AVG(?souls)` with `FILTER(?opt = false)`.
- **File:** `cq13_aggregation_avg_souls_non_optional_bosses.rq`

### CQ18 (Negation): Bosses that do NOT drop any weapons directly
- **Construct:** `FILTER NOT EXISTS { ?boss ds3:dropsItem ?item . ?item a ds3:Weapon . }`
- **File:** `cq18_negation_bosses_no_weapon_drop.rq`

### CQ33 (Transitive Property Path): Areas reachable from Firelink Shrine
- **Construct:** Property path `ds3:succeedsArea+`.
- **File:** `cq33_transitive_path_firelink_shrine.rq`

### CQ39 (Union Reasoning): Hostile characters (Bosses or Enemies)
- **Construct:** Leveraging union class `ds3:Hostile`.
- **File:** `cq39_union_hostile_characters.rq`

## 4. How to Execute Queries in GraphDB
1. Open GraphDB Console (`http://localhost:7200`) and connect to your repository (`DarkSouls3_KG`).
2. Go to the **SPARQL** tab in the left sidebar.
3. Paste the contents of any `.rq` file into the query editor.
4. Click the blue **Run** button (play icon).
5. The result table will appear below the editor, displaying bindings, counts, and execution duration.
