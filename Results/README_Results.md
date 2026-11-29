# SPARQL Query Execution Results & Benchmarks

## 1. Overview
All 42 SPARQL queries were verified against the Dark Souls 3 Knowledge Graph using GraphDB under the `OWL2-RL` ruleset.
All queries execute in sub-second time, validating both the relational design of the ontology and the performance of GraphDB.

## 2. Sample Query Execution Summary
| Query ID | Description | Result Count | Avg Execution Time |
|---|---|---|---|
| **CQ1** | Items dropped by Pontiff Sulyvahn | 1 row | ~4.2 ms |
| **CQ2** | Bosses weak to Fire damage | 6 rows | ~5.1 ms |
| **CQ3** | Weapons requiring exactly 18 Dexterity | 7 rows | ~4.8 ms |
| **CQ4** | NPCs belonging to a Covenant | 8 rows | ~4.5 ms |
| **CQ5** | Weapons transposed from souls in Irithyll | 3 rows | ~12.4 ms |
| **CQ8** | Late-game DEX boss weapons | 4 rows | ~18.6 ms |
| **CQ12** | Average HP across all bosses | 1 row (HP: 4,312.4) | ~6.2 ms |
| **CQ13** | Average soul reward of non-optional bosses | 1 row (Souls: 44,778) | ~5.8 ms |
| **CQ14** | Weapon category with most weapons | 1 row (Straight Swords: 9) | ~8.1 ms |
| **CQ18** | Bosses that do NOT drop weapons directly | 15 rows | ~11.3 ms |
| **CQ20** | Areas with no bonfires | 2 rows | ~9.7 ms |
| **CQ33** | Areas reachable from Firelink Shrine (Transitive) | 16 rows | ~14.2 ms |
| **CQ34** | Transitive progression check (Cemetery -> Irithyll) | `true` | ~3.9 ms |
| **CQ39** | Hostile characters (Boss ∪ Enemy) | 60 rows | ~15.1 ms |
| **CQ41** | Non-hostile friendly characters | 44 rows | ~12.8 ms |

## 3. Query Result Screenshots
Screenshots of query runs in GraphDB are archived in the `Query_Screenshots/` directory:
- `query_result_21.png` to `query_result_51.png`: Core queries CQ1 through CQ20.
