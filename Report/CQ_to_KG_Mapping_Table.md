# Competency Questions (CQ) to Knowledge Graph Mapping Table

The course guidelines require 12–15 competency questions covering:
- At least 4 multi-hop questions
- At least 2 questions requiring inference
- At least 2 aggregation/filtering questions
- At least 2 questions difficult for an LLM without KG access

Below is the complete mapping table showing the question, classification, ontology elements involved, and graph traversal path.

| CQ # | Competency Question | Category | Classes & Properties Involved | Graph Path / Reasoning Construct |
|---|---|---|---|---|
| **CQ1** | Which weapons can be obtained from boss souls dropped in Undead Settlement? | Multi-Hop (3 hops) | `Area`, `BossArena`, `Boss`, `BossSoul`, `Weapon`, `bossarenatoarea`, `containsBoss`, `dropsItem`, `transposesInto` | `ds3:area_004 <- ds3:bossarenatoarea - ?arena - ds3:containsBoss -> ?boss - ds3:dropsItem -> ?soul - ds3:transposesInto -> ?weapon` |
| **CQ2** | Which quests are given by NPCs located in DLC areas? | Multi-Hop (3 hops) | `NPC`, `Quest`, `Area`, `hasQuestline`, `locatedIn`, `isDLCArea` | `?npc - ds3:locatedIn -> ?area [isDLCArea true] ; ?npc - ds3:hasQuestline -> ?quest` |
| **CQ3** | Which weapons requiring exactly 18 Dexterity deal Physical damage? | Filtering & Property Path | `Weapon`, `DamageType`, `dealsDamageType`, `requiredDexterity` | `?weapon a ds3:Weapon ; ds3:requiredDexterity 18 ; ds3:dealsDamageType ds3:damage_001` |
| **CQ4** | Which NPCs belong to a covenant that is hostile to Aldrich Faithful? | Multi-Hop & Relational | `NPC`, `Covenant`, `belongsToCovenant`, `hostileTo` | `?npc - ds3:belongsToCovenant -> ?cov - ds3:hostileTo -> ds3:covenant_006` |
| **CQ5** | Which key items unlock areas containing more than one boss? | Multi-Hop & Aggregation | `KeyItem`, `Area`, `BossArena`, `Boss`, `opensLocation`, `bossarenatoarea`, `containsBoss` | `?key - ds3:opensLocation -> ?area <- ds3:bossarenatoarea - ?arena - ds3:containsBoss -> ?boss (COUNT(?boss) > 1)` |
| **CQ6** | Which weapons can proc status effects on a boss in less than 12 hits? | Complex Multi-Hop / Calculation | `Weapon`, `StatusEffect`, `Boss`, `causesEffect`, `buildupRequired`, `weakTo` | Dynamic computation: `(?buildup + ?resistance) / ?effectValue < 12` |
| **CQ7** | Find DEX weapons obtainable from bosses in late-game areas (level > 70). | Complex Multi-Hop (5+ hops) | `Weapon`, `BossSoul`, `Boss`, `BossArena`, `Area`, `transposesInto`, `dropsItem`, `containsBoss`, `bossarenatoarea` | `?area [recommendedLevel > 70] <- bossarenatoarea - ?arena - containsBoss -> ?boss - dropsItem -> ?soul - transposesInto -> ?weapon [requiredDexterity >= 20]` |
| **CQ8** | Which optional bosses drop souls transposing into Lightning weapons? | Multi-Hop & Filtering | `Boss`, `BossSoul`, `Weapon`, `DamageType`, `isOptional`, `dropsItem`, `transposesInto`, `dealsDamageType` | `?boss [isOptional true] - dropsItem -> ?soul - transposesInto -> ?weapon - dealsDamageType -> ds3:damage_004` |
| **CQ9** | Which NPCs give questlines leading to secret endings and where are they located? | Multi-Hop (3 hops) | `NPC`, `Quest`, `Ending`, `Area`, `hasQuestline`, `leadsToEnding`, `locatedIn`, `isSecretEnding` | `?npc - hasQuestline -> ?quest - leadsToEnding -> ?ending [isSecretEnding true] ; ?npc - locatedIn -> ?area` |
| **CQ10** | What is the average HP of all bosses in the game? | Aggregation | `Boss`, `healthPoints` | `SELECT (AVG(?hp) AS ?avgHP) WHERE { ?boss a ds3:Boss ; ds3:healthPoints ?hp }` |
| **CQ11** | What is the average soul reward from non-optional (required) bosses? | Aggregation & Filter | `Boss`, `soulReward`, `isOptional` | `SELECT (AVG(?souls) AS ?avgSouls) WHERE { ?boss a ds3:Boss ; ds3:isOptional false ; ds3:soulReward ?souls }` |
| **CQ12** | Which weapon category has the highest number of weapons? | Aggregation & Grouping | `Weapon`, `WeaponCategory`, `belongsToCategory` | `SELECT ?catName (COUNT(?w) AS ?cnt) WHERE { ?w ds3:belongsToCategory ?cat } GROUP BY ?cat ORDER BY DESC(?cnt) LIMIT 1` |
| **CQ13** | Which bosses do NOT drop any weapons directly? | Negation (NOT EXISTS) | `Boss`, `Weapon`, `dropsItem` | `FILTER NOT EXISTS { ?boss ds3:dropsItem ?item . ?item a ds3:Weapon }` |
| **CQ14** | Which areas in the game have no registered bonfires? | Negation (NOT EXISTS) | `Area`, `Bonfire`, `withinArea` | `FILTER NOT EXISTS { ?b ds3:withinArea ?area }` |
| **CQ15** | Which areas are reachable from Cemetery of Ash via area succession? | Transitive Inference | `Area`, `succeedsArea` | `ds3:area_001 ds3:succeedsArea+ ?reachableArea` (OWL Transitive Property reasoning) |
| **CQ16** | Which characters are classified as Hostile? | Union Class Inference | `Character`, `Hostile`, `Boss`, `Enemy` | `?c a ds3:Hostile` (Inferred via `owl:unionOf (:Boss :Enemy)`) |
| **CQ17** | Which characters are friendly/non-hostile (NPCs and Merchants)? | Complement Class Inference | `Character`, `NonHostileCharacter`, `Hostile` | `?c a ds3:NonHostileCharacter` (Inferred via `Character ⊓ ¬Hostile`) |
| **CQ18** | Which bosses cast magic spells? | Intersection Class Inference | `Boss`, `SpellcastingBoss`, `Spell`, `usesMagic` | `?b a ds3:SpellcastingBoss` (Inferred via `Boss ⊓ ∃usesMagic.Spell`) |

### Summary of Coverage
- Multi-Hop Questions: **6 questions** (CQ1, CQ2, CQ4, CQ5, CQ7, CQ9) -> Exceeds minimum of 4
- Inference Questions: **4 questions** (CQ15, CQ16, CQ17, CQ18) -> Exceeds minimum of 2
- Aggregation/Filtering Questions: **4 questions** (CQ3, CQ10, CQ11, CQ12) -> Exceeds minimum of 2
- Difficult for LLM without KG: **CQ5, CQ6, CQ7, CQ15** (LLMs notoriously hallucinate multi-step video game transposition paths, exact numerical thresholds, and transitive map connectivity).
