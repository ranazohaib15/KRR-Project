# Demonstrated Inferred Facts & Symbolic Reasoning

## 1. Overview
The course guideline for Iteration 1 requires:
> **"Demonstrate at least 3 inferred facts that are not explicitly stored as triples. For every inference, show: Explicit Facts → Rule/Schema Knowledge → Inferred Fact."**

Our Dark Souls 3 Knowledge Graph demonstrates **5 verified inference examples** leveraging OWL 2 DL / RDFS reasoning.

---

## Inference Example 1: Transitive Progression Closure
### 1. Context & Problem
In Dark Souls 3, world navigation progresses through connected areas. A player starting at *Cemetery of Ash* (`ds3:area_001`) travels to *Firelink Shrine* (`ds3:area_002`), then to *High Wall of Lothric* (`ds3:area_003`), *Undead Settlement* (`ds3:area_004`), and eventually *Irithyll of the Boreal Valley* (`ds3:area_010`).
Without reasoning, answering "Can a player reach Irithyll from Cemetery of Ash?" requires hardcoding every intermediate jump.

### 2. Triplet Derivation
- **Explicit Facts (A-Box):**
  ```turtle
  ds3:area_001 ds3:succeedsArea ds3:area_002 .
  ds3:area_002 ds3:succeedsArea ds3:area_003 .
  ds3:area_003 ds3:succeedsArea ds3:area_004 .
  ds3:area_004 ds3:succeedsArea ds3:area_005 .
  ...
  ds3:area_009 ds3:succeedsArea ds3:area_010 .
  ```
  *(Note: There is NO explicit triple `ds3:area_001 ds3:succeedsArea ds3:area_010` in the graph)*
- **Rule / Schema Knowledge (T-Box):**
  ```turtle
  ds3:succeedsArea rdf:type owl:TransitiveProperty .
  ```
  *Formal Rule:*
  $$orall x, y, z : (	ext{succeedsArea}(x, y) \land 	ext{succeedsArea}(y, z)) \implies 	ext{succeedsArea}(x, z)$$
- **Inferred Fact:**
  ```turtle
  ds3:area_001 ds3:succeedsArea ds3:area_010 .
  ```
  *(Area 001 transitively succeeds Area 010 through the progression chain of length 9)*

### 3. SPARQL Verification Query (CQ33 / CQ34)
```sparql
PREFIX ds3: <http://www.darksouls3.org/ontology#>
SELECT ?reachableArea ?areaName WHERE {
    ds3:area_001 ds3:succeedsArea+ ?reachableArea .
    ?reachableArea ds3:areaName ?areaName .
}
```

---

## Inference Example 2: Hostile Entity Classification (Union Class)
### 1. Context & Problem
Combat and targeting systems need to identify all hostile entities without writing queries that manually enumerate every boss and enemy class.

### 2. Triplet Derivation
- **Explicit Facts (A-Box):**
  ```turtle
  ds3:boss_001 rdf:type ds3:Boss .
  ds3:enemy_001 rdf:type ds3:Enemy .
  ```
- **Rule / Schema Knowledge (T-Box):**
  ```turtle
  ds3:Hostile rdf:type owl:Class ;
              owl:unionOf ( :Boss :Enemy ) .
  ```
  *Formal Rule:*
  $$orall x : (	ext{Boss}(x) \lor 	ext{Enemy}(x)) \implies 	ext{Hostile}(x)$$
- **Inferred Facts:**
  ```turtle
  ds3:boss_001 rdf:type ds3:Hostile .
  ds3:enemy_001 rdf:type ds3:Hostile .
  ```

### 3. SPARQL Verification Query (CQ39)
```sparql
PREFIX ds3: <http://www.darksouls3.org/ontology#>
SELECT ?character ?name WHERE {
    ?character a ds3:Hostile ;
               ds3:characterName ?name .
}
```

---

## Inference Example 3: Non-Hostile Character Identification (Complement Class)
### 1. Context & Problem
Distinguishing friendly characters (NPCs, vendors, firekeepers) from enemies and bosses.

### 2. Triplet Derivation
- **Explicit Facts (A-Box):**
  ```turtle
  ds3:npc_001 rdf:type ds3:NPC .
  ds3:merchant_001 rdf:type ds3:Merchant .
  ```
- **Rule / Schema Knowledge (T-Box):**
  ```turtle
  ds3:NPC rdfs:subClassOf ds3:Character .
  ds3:Merchant rdfs:subClassOf ds3:Character .
  ds3:NonHostileCharacter owl:equivalentClass [
      owl:intersectionOf ( :Character [ owl:complementOf :Hostile ] )
  ] .
  ```
  *Formal Rule:*
  $$orall x : (	ext{Character}(x) \land 
eg	ext{Hostile}(x)) \implies 	ext{NonHostileCharacter}(x)$$
- **Inferred Facts:**
  ```turtle
  ds3:npc_001 rdf:type ds3:NonHostileCharacter .
  ds3:merchant_001 rdf:type ds3:NonHostileCharacter .
  ```

### 3. SPARQL Verification Query (CQ41)
```sparql
PREFIX ds3: <http://www.darksouls3.org/ontology#>
SELECT ?character ?name WHERE {
    ?character a ds3:NonHostileCharacter ;
               ds3:characterName ?name .
}
```

---

## Inference Example 4: Spellcasting Boss Classification (Intersection Class)
### 1. Context & Problem
Identifying bosses that wield magical abilities for lore and defensive preparation.

### 2. Triplet Derivation
- **Explicit Facts (A-Box):**
  ```turtle
  ds3:boss_007 rdf:type ds3:Boss .
  ds3:boss_007 ds3:usesMagic ds3:spell_001 .
  ```
- **Rule / Schema Knowledge (T-Box):**
  ```turtle
  ds3:SpellcastingBoss owl:equivalentClass [
      rdf:type owl:Class ;
      owl:intersectionOf ( :Boss [
          rdf:type owl:Restriction ;
          owl:onProperty :usesMagic ;
          owl:someValuesFrom :Spell
      ] )
  ] .
  ```
  *Formal Rule:*
  $$orall x : (	ext{Boss}(x) \land \exists y : (	ext{usesMagic}(x, y) \land 	ext{Spell}(y))) \implies 	ext{SpellcastingBoss}(x)$$
- **Inferred Fact:**
  ```turtle
  ds3:boss_007 rdf:type ds3:SpellcastingBoss .
  ```

### 3. SPARQL Verification Query (CQ28)
```sparql
PREFIX ds3: <http://www.darksouls3.org/ontology#>
SELECT ?boss ?bossName ?spellName WHERE {
    ?boss a ds3:SpellcastingBoss ;
          ds3:characterName ?bossName ;
          ds3:usesMagic ?spell .
    ?spell ds3:spellName ?spellName .
}
```

---

## Inference Example 5: Superclass Taxonomy Inheritance
### 1. Context & Problem
Querying all entities of type `ds3:Character` across bosses, regular enemies, merchants, and quest givers.

### 2. Triplet Derivation
- **Explicit Facts (A-Box):**
  ```turtle
  ds3:boss_009 rdf:type ds3:Boss .
  ds3:npc_005 rdf:type ds3:NPC .
  ```
- **Rule / Schema Knowledge (T-Box):**
  ```turtle
  ds3:Boss rdfs:subClassOf ds3:Character .
  ds3:NPC rdfs:subClassOf ds3:Character .
  ```
- **Inferred Facts:**
  ```turtle
  ds3:boss_009 rdf:type ds3:Character .
  ds3:npc_005 rdf:type ds3:Character .
  ```
