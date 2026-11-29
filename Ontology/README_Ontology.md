# Ontology Design & Schema Specification

## 1. Overview
The Dark Souls 3 ontology models domain knowledge using W3C standards: **OWL 2 DL**, **RDFS**, and **RDF**.
- **Base URI:** `http://www.darksouls3.org/ontology#`
- **Default Prefix:** `ds3:`
- **Ontology Files:**
  - `ontologywithoutIndividuals.ttl`: Clean T-Box schema without instances, ideal for Protégé inspection.
  - `ontologywithIndividuals.ttl`: T-Box schema populated with sample individuals.
  - `darksouls3_schema.owl`: Standard OWL/RDF/XML format compatible with all ontology editors.

## 2. Conceptual Architecture: T-Box vs. A-Box
- **T-Box (Terminology Box / Schema):** Defines the vocabulary, class hierarchies, property characteristics, domain/range constraints, and logical axioms (30 classes, 29 object properties, 69 datatype properties).
- **A-Box (Assertion Box / Instances):** Contains individual assertions and factual triples representing Dark Souls 3 entities (569 individuals, 4,796 triples).

## 3. Class Hierarchy (30 Meaningful Classes)
The course guideline requires at least 10 classes; this model contains **30 classes**:
```
owl:Thing
├── Character
│   ├── Boss (disjoint with Enemy, NPC, Merchant)
│   ├── Enemy (disjoint with Boss, NPC, Merchant)
│   ├── NPC (disjoint with Boss, Enemy, Merchant)
│   ├── Merchant (disjoint with Boss, Enemy, NPC)
│   ├── Hostile [Union Class: Boss ∪ Enemy]
│   ├── NonHostileCharacter [Complement Class: Character ⊓ ¬Hostile]
│   └── SpellcastingBoss [Intersection Class: Boss ⊓ (∃ usesMagic.Spell)]
├── Item
│   ├── Equipment
│   │   ├── Weapon
│   │   └── Armor
│   │       ├── Helmet
│   │       ├── ChestArmor
│   │       ├── Gauntlets
│   │       └── Leggings
│   ├── ArmorSet
│   ├── Consumable
│   ├── KeyItem
│   └── BossSoul
├── Location
│   ├── Area
│   └── BossArena
├── Bonfire
├── Quest
├── Covenant
├── Spell
├── StatusEffect
├── DamageType
├── WeaponCategory
└── Ending
```

## 4. Object Properties (29 Properties)
The course guideline requires at least 8 properties; our model defines **29 object properties**:
- `locatedIn` (Domain: `Character`, Range: `Location`)
- `containsBoss` (Domain: `Location`, Range: `Boss`)
- `bossarenatoarea` (Domain: `Location`, Range: `Area`) — *FunctionalProperty*
- `succeedsArea` (Domain: `Area`, Range: `Area`) — *TransitiveProperty*
- `containsBonfire` (Domain: `Area`, Range: `Bonfire`)
- `withinArea` (Domain: `Bonfire`, Range: `Area`)
- `dropsItem` (Domain: `Character`, Range: `Item`)
- `hasSoulItem` (Domain: `Boss`, Range: `BossSoul`)
- `transposesInto` (Domain: `BossSoul`, Range: `Item`)
- `weakTo` (Domain: `Character`, Range: `DamageType`)
- `resistantTo` (Domain: `Character`, Range: `DamageType`)
- `dealsDamageType` (Domain: `Weapon ∪ Spell`, Range: `DamageType`)
- `causesEffect` (Domain: `Weapon ∪ Spell`, Range: `StatusEffect`)
- `hasEffect` (Domain: `Consumable`, Range: `StatusEffect`)
- `belongsToCategory` (Domain: `Weapon`, Range: `WeaponCategory`)
- `belongsToArmorSet` (Domain: `Armor`, Range: `ArmorSet`)
- `belongsToCovenant` (Domain: `NPC`, Range: `Covenant`) — *FunctionalProperty*
- `hasCovenantLeader` (Domain: `Covenant`, Range: `NPC`)
- `hostileTo` (Domain: `Covenant`, Range: `Covenant`)
- `hasQuestline` (Domain: `NPC`, Range: `Quest`)
- `leadsToEnding` (Domain: `Quest`, Range: `Ending`)
- `requiresItem` (Domain: `Quest`, Range: `KeyItem`)
- `requiresDefeat` (Domain: `Quest`, Range: `Boss`)
- `givesItem` (Domain: `NPC`, Range: `Item`)
- `sellsItem` (Domain: `Merchant`, Range: `Item`)
- `dropkeyitem` (Domain: `Boss`, Range: `KeyItem`)
- `opensLocation` (Domain: `KeyItem`, Range: `Location`)
- `unlocksBonfire` (Domain: `KeyItem`, Range: `Bonfire`)
- `usesMagic` (Domain: `Boss`, Range: `Spell`)

## 5. Schema Constructs & Reasoning Capabilities
The guideline requires at least 3 reasoning-enabling constructs; our ontology demonstrates **6 distinct reasoning features**:
1. **Transitive Property (`owl:TransitiveProperty`):**
   `ds3:succeedsArea` enables multi-hop reachability inference across the game progression graph. If Area $A$ succeeds Area $B$, and Area $B$ succeeds Area $C$, then $A$ succeeds $C$.
2. **Functional Property (`owl:FunctionalProperty`):**
   `ds3:belongsToCovenant` and `ds3:bossarenatoarea` ensure unique mapping integrity.
3. **Union Classes (`owl:unionOf`):**
   `ds3:Hostile` is axiomatized as the union of `ds3:Boss` and `ds3:Enemy`. Reasoners infer that any instance of Boss or Enemy is automatically classified as Hostile.
4. **Intersection Classes (`owl:intersectionOf`):**
   `ds3:SpellcastingBoss` is axiomatized as `ds3:Boss ⊓ (∃ ds3:usesMagic.ds3:Spell)`. Any boss that casts spells is classified as a Spellcasting Boss.
5. **Complement Classes (`owl:complementOf`):**
   `ds3:NonHostileCharacter` is defined as `Character ⊓ ¬Hostile`, correctly identifying NPCs and Merchants.
6. **Disjoint Classes (`owl:disjointWith`):**
   Pairwise disjoint axioms between `Boss`, `Enemy`, `NPC`, and `Merchant` prevent semantic ambiguity.

## 6. How to Open in Protégé
1. Launch Protégé (version 5.5 or higher).
2. Click **File -> Open...** and select `ontologywithoutIndividuals.ttl` (or `darksouls3_schema.owl`).
3. View the **Entities** tab to inspect the class hierarchy, object properties, and data properties.
4. To test reasoning, select **Reasoner -> HermiT** (or Pellet) and click **Start Reasoner**.
