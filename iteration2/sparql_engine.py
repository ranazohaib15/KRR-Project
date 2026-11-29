"""
sparql_engine.py
----------------
SPARQL query runner for the Dark Souls 3 KG.

Provides:
  - run_query()       : execute any SPARQL SELECT string, returns list of dicts
  - Preset query bank : named queries that the QA app and reasoner can call
  - format_facts()    : pretty-print results as provenance evidence
"""

from rdflib import ConjunctiveGraph
from typing import Any


# ── Shared prefix block ──────────────────────────────────────────────────────
PREFIX = """
PREFIX ds3: <http://www.darksouls3.org/ontology#>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
"""

# ── Core runner ──────────────────────────────────────────────────────────────

def run_query(graph: ConjunctiveGraph, sparql: str) -> list[dict[str, Any]]:
    """
    Execute a SPARQL SELECT query and return results as a list of dicts.

    Parameters
    ----------
    graph  : loaded RDFLib ConjunctiveGraph
    sparql : SPARQL SELECT string (prefixes optional — added automatically)

    Returns
    -------
    list of dicts mapping variable name → value string
    """
    full_query = PREFIX + sparql
    results = []
    for row in graph.query(full_query):
        row_dict = {}
        for var in row.labels:
            val = row[var]
            if val is not None:
                # Strip namespace for readability
                s = str(val)
                if "#" in s:
                    s = s.split("#")[-1]
                row_dict[str(var)] = s
            else:
                row_dict[str(var)] = None
        results.append(row_dict)
    return results


def format_facts(results: list[dict], label: str = "KG Facts") -> str:
    """Format query results as a readable string for LLM context."""
    if not results:
        return f"[{label}: no results found]"
    lines = [f"[{label}]"]
    for i, row in enumerate(results, 1):
        parts = "  |  ".join(f"{k}: {v}" for k, v in row.items() if v)
        lines.append(f"  {i}. {parts}")
    return "\n".join(lines)


# ── Preset named queries ─────────────────────────────────────────────────────

QUERIES: dict[str, str] = {

    # ── Bosses ────────────────────────────────────────────────────────────────
    "all_bosses": """
        SELECT ?id ?name ?hp ?souls ?optional WHERE {
            ?id a ds3:Boss ;
                ds3:characterName ?name ;
                ds3:healthPoints  ?hp ;
                ds3:soulReward    ?souls ;
                ds3:isOptional    ?optional .
        } ORDER BY ?name
    """,

    "boss_weak_to": """
        SELECT ?boss ?bossName ?dmgType WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:weakTo ?dmgType .
        } ORDER BY ?bossName
    """,

    "boss_by_name": """
        SELECT ?boss ?hp ?souls ?optional WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName "{NAME}" ;
                  ds3:healthPoints  ?hp ;
                  ds3:soulReward    ?souls ;
                  ds3:isOptional    ?optional .
        }
    """,

    "optional_bosses_by_souls": """
        SELECT ?boss ?bossName ?souls WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:isOptional    true ;
                  ds3:soulReward    ?souls .
        } ORDER BY DESC(?souls)
    """,

    "boss_avg_hp": """
        SELECT (AVG(?hp) AS ?avgHP) (MAX(?hp) AS ?maxHP) (MIN(?hp) AS ?minHP)
               (COUNT(?boss) AS ?count) WHERE {
            ?boss a ds3:Boss ; ds3:healthPoints ?hp .
        }
    """,

    "high_level_bosses": """
        SELECT ?boss ?bossName ?level ?areaName WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:locatedIn ?arena .
            ?arena ds3:bossarenatoarea ?area .
            ?area ds3:recommendedLevel ?level ;
                  ds3:areaName ?areaName .
            FILTER(?level >= 90)
        } ORDER BY ?level
    """,

    "spellcasting_bosses": """
        SELECT ?boss ?bossName ?spell ?spellName WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:usesMagic ?spell .
            ?spell ds3:itemName ?spellName .
        }
    """,

    # ── Weapons ───────────────────────────────────────────────────────────────
    "all_weapons": """
        SELECT ?weapon ?name ?physDmg ?category WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:physicalDamage ?physDmg ;
                    ds3:belongsToCategory ?cat .
            ?cat ds3:categoryName ?category .
        } ORDER BY ?name LIMIT 50
    """,

    "weapons_by_category": """
        SELECT ?weapon ?name ?physDmg WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:physicalDamage ?physDmg ;
                    ds3:belongsToCategory ?cat .
            ?cat ds3:categoryName ?category .
            FILTER(CONTAINS(LCASE(?category), LCASE("{CATEGORY}")))
        } ORDER BY DESC(?physDmg)
    """,

    "light_fast_weapons": """
        SELECT ?weapon ?name ?weight ?physDmg WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:weaponWeight ?weight ;
                    ds3:physicalDamage ?physDmg .
            FILTER(?weight < 5.0 && ?physDmg > 100)
        } ORDER BY DESC(?physDmg) LIMIT 15
    """,

    "balanced_str_dex_weapons": """
        SELECT ?weapon ?name ?str ?dex WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:requiredStrength ?str ;
                    ds3:requiredDexterity ?dex .
            FILTER(?str > 10 && ?dex > 10 && ABS(?str - ?dex) <= 5)
        } ORDER BY ?str LIMIT 15
    """,

    "fire_weapons": """
        SELECT ?weapon ?name ?physDmg ?fireDmg WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:physicalDamage ?physDmg ;
                    ds3:fireDamage ?fireDmg .
            FILTER(?physDmg > 0 && ?fireDmg > 0)
        } ORDER BY DESC(?fireDmg)
    """,

    # ── Areas ─────────────────────────────────────────────────────────────────
    "all_areas": """
        SELECT ?area ?name ?level ?dlc WHERE {
            ?area a ds3:Area ;
                  ds3:areaName ?name .
            OPTIONAL { ?area ds3:recommendedLevel ?level . }
            OPTIONAL { ?area ds3:isDLCArea ?dlc . }
        } ORDER BY ?name
    """,

    "dlc_areas": """
        SELECT ?area ?name WHERE {
            ?area a ds3:Area ;
                  ds3:areaName ?name ;
                  ds3:isDLCArea true .
        } ORDER BY ?name
    """,

    "area_succession": """
        SELECT ?area ?areaName WHERE {
            ds3:{START_AREA} ds3:succeedsArea+ ?area .
            ?area ds3:areaName ?areaName .
        } ORDER BY ?area
    """,

    # ── Armor ─────────────────────────────────────────────────────────────────
    "armor_sets_by_weight": """
        SELECT ?setName (SUM(?weight) AS ?totalWeight) (COUNT(?piece) AS ?pieces) WHERE {
            ?piece ds3:belongsToArmorSet ?armorSet ;
                   ds3:armorWeight ?weight .
            ?armorSet ds3:setName ?setName .
        } GROUP BY ?setName HAVING (COUNT(?piece) = 4)
        ORDER BY ?totalWeight LIMIT 10
    """,

    "balanced_light_armor_sets": """
        SELECT ?setName (SUM(?weight) AS ?totalWeight)
               (AVG(?physDef) AS ?avgPhys) (AVG(?fireDef) AS ?avgFire)
               (AVG(?lightDef) AS ?avgLight) WHERE {
            ?piece ds3:belongsToArmorSet ?armorSet ;
                   ds3:armorWeight ?weight ;
                   ds3:physicalDefense ?physDef ;
                   ds3:fireDefense ?fireDef ;
                   ds3:lightningDefense ?lightDef .
            ?armorSet ds3:setName ?setName .
        } GROUP BY ?setName
        HAVING (COUNT(?piece) = 4 && SUM(?weight) < 40 &&
                AVG(?physDef) > 8 && AVG(?fireDef) > 8 && AVG(?lightDef) > 8)
        ORDER BY ?totalWeight
    """,

    "high_poise_light_armor": """
        SELECT ?armor ?armorName ?poise ?weight WHERE {
            { ?armor a ds3:Helmet } UNION { ?armor a ds3:ChestArmor }
            UNION { ?armor a ds3:Gauntlets } UNION { ?armor a ds3:Leggings }
            ?armor ds3:itemName ?armorName ;
                   ds3:poise ?poise ;
                   ds3:armorWeight ?weight .
            FILTER(?poise > 5 && ?weight < 7)
        } ORDER BY DESC(?poise)
    """,

    # ── NPCs / Quests / Covenants ─────────────────────────────────────────────
    "npcs_with_quests": """
        SELECT ?npc ?npcName ?questName WHERE {
            ?npc a ds3:NPC ;
                 ds3:characterName ?npcName ;
                 ds3:hasQuestline ?quest .
            ?quest ds3:questName ?questName .
        } ORDER BY ?npcName
    """,

    "secret_endings": """
        SELECT ?npc ?npcName ?questName ?endingName ?areaName WHERE {
            ?npc a ds3:NPC ;
                 ds3:characterName ?npcName ;
                 ds3:hasQuestline ?quest ;
                 ds3:locatedIn ?location .
            ?quest ds3:questName ?questName ;
                   ds3:leadsToEnding ?ending .
            ?ending ds3:endingName ?endingName ;
                    ds3:isSecretEnding true .
            ?location a ds3:Area ;
                      ds3:areaName ?areaName .
        }
    """,

    "dlc_npcs": """
        SELECT ?npc ?npcName WHERE {
            ?quest a ds3:Quest ; ds3:associatedNPC ?npc .
            ?npc a ds3:NPC ;
                 ds3:characterName ?npcName ;
                 ds3:locatedIn ?location .
            ?location a ds3:Area ; ds3:isDLCArea true .
        }
    """,

    "covenants": """
        SELECT ?covenant ?name ?maxRank WHERE {
            ?covenant a ds3:Covenant ;
                      ds3:covenantName ?name ;
                      ds3:maxRank ?maxRank .
        } ORDER BY ?name
    """,

    # ── Status effects ────────────────────────────────────────────────────────
    "status_weapons": """
        SELECT ?weapon ?name ?effect ?effectName ?value WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?name ;
                    ds3:causesEffect ?effect ;
                    ds3:EffectValue ?value .
            ?effect ds3:effectName ?effectName .
        } ORDER BY ?effectName ?name
    """,

    # ── Weapon count per category ─────────────────────────────────────────────
    "weapons_per_category": """
        SELECT ?categoryName (COUNT(?weapon) AS ?weaponCount) WHERE {
            ?weapon a ds3:Weapon ;
                    ds3:belongsToCategory ?category .
            ?category ds3:categoryName ?categoryName .
        } GROUP BY ?categoryName ORDER BY DESC(?weaponCount)
    """,
}


def get_query(name: str) -> str:
    """Return a preset SPARQL query string by name."""
    if name not in QUERIES:
        raise KeyError(f"Query '{name}' not found. Available: {list(QUERIES.keys())}")
    return QUERIES[name]


def run_named_query(graph: ConjunctiveGraph, name: str, **subs) -> list[dict]:
    """
    Run a named preset query with optional string substitutions.
    E.g. run_named_query(g, "boss_by_name", NAME="Gundyr")
    """
    q = get_query(name)
    for key, val in subs.items():
        q = q.replace(f"{{{key}}}", str(val))
    return run_query(graph, q)


if __name__ == "__main__":
    from kg_loader import load_kg
    g = load_kg()
    print("\n--- All bosses weak to fire ---")
    results = run_query(g, """
        SELECT ?bossName WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:weakTo ds3:Fire .
        } ORDER BY ?bossName
    """)
    for r in results:
        print(" ", r)
    print(format_facts(results, "Bosses Weak to Fire"))
