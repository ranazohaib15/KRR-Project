"""
multihop_reasoner.py
--------------------
Option C — Multi-Hop KG Reasoning for the Dark Souls 3 Knowledge Graph.

This module answers questions by traversing MULTIPLE connected relationships
in the graph and returns the FULL reasoning path (each intermediate hop) so
the answer is fully explainable and traceable.

Six reasoning chains are implemented:

  Chain 1  — Boss → Soul → Weapon              (3 hops)
  Chain 2  — Boss → Weakness + Weapon Match     (3 hops, join)
  Chain 3  — Boss → Arena → Area → Level        (4 hops)
  Chain 4  — NPC  → Quest → Ending (secret)     (3 hops)
  Chain 5  — Area → succeedsArea+ → Area         (transitive, N hops)
  Chain 6  — Weapon → Status Effect → Boss (resistance check)  (3 hops)

Each function returns a dict:
{
    "chain":        str,            # name of the reasoning chain used
    "input":        str,            # the query entity
    "hops":         list[str],      # human-readable hop descriptions
    "results":      list[dict],     # structured result rows
    "summary":      str,            # one-line answer summary
    "sparql_used":  str,            # the SPARQL string executed
}
"""

from rdflib import ConjunctiveGraph
from sparql_engine import run_query, format_facts, PREFIX


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 1 — Boss → BossSoul → Weapon
# "What weapon(s) can I get from defeating <boss>?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_boss_to_weapon(graph: ConjunctiveGraph, boss_name: str = None) -> dict:
    """
    Hop 1: Boss  --dropsItem-->  BossSoul
    Hop 2: BossSoul  --transposesInto-->  Weapon

    If boss_name is None, returns ALL boss→weapon chains.
    """
    if boss_name:
        sparql = f"""
        SELECT ?bossName ?soulName ?weaponName ?category ?physDmg WHERE {{
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:dropsItem ?soul .
            ?soul a ds3:BossSoul ;
                  ds3:itemName ?soulName ;
                  ds3:transposesInto ?weapon .
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?weaponName .
            OPTIONAL {{ ?weapon ds3:physicalDamage ?physDmg . }}
            OPTIONAL {{
                ?weapon ds3:belongsToCategory ?cat .
                ?cat ds3:categoryName ?category .
            }}
            FILTER(CONTAINS(LCASE(?bossName), LCASE("{boss_name}")))
        }} ORDER BY DESC(?physDmg)
        """
        hops = [
            f"Boss '{boss_name}'",
            "→ [dropsItem] →",
            "BossSoul",
            "→ [transposesInto] →",
            "Weapon",
        ]
    else:
        sparql = """
        SELECT ?bossName ?soulName ?weaponName ?category ?physDmg WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:dropsItem ?soul .
            ?soul a ds3:BossSoul ;
                  ds3:itemName ?soulName ;
                  ds3:transposesInto ?weapon .
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?weaponName .
            OPTIONAL { ?weapon ds3:physicalDamage ?physDmg . }
            OPTIONAL {
                ?weapon ds3:belongsToCategory ?cat .
                ?cat ds3:categoryName ?category .
            }
        } ORDER BY ?bossName DESC(?physDmg)
        """
        hops = ["All Bosses", "→ [dropsItem] →", "BossSoul", "→ [transposesInto] →", "Weapon"]

    results = run_query(graph, sparql)
    summary = (
        f"Found {len(results)} weapon(s) obtainable via boss soul transposition"
        + (f" from '{boss_name}'" if boss_name else "")
        + "."
    )

    return {
        "chain": "Boss → BossSoul → Weapon (3 hops)",
        "input": boss_name or "ALL bosses",
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 2 — Boss Weakness → Matching Weapon
# "Which weapons exploit <boss>'s weakness?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_weakness_exploit(graph: ConjunctiveGraph, boss_name: str) -> dict:
    """
    Hop 1: Boss  --weakTo-->  DamageType (e.g. Fire, Lightning, etc.)
    Hop 2: DamageType  --damageTypeName-->  Name (e.g. "Fire")
    Hop 3: Weapon  --dealsDamageType-->  DamageType  (join on shared DamageType)

    Returns weapons that deal exactly the damage type a boss is weak to.
    """
    sparql = f"""
    SELECT ?bossName ?damageTypeName ?weaponName ?physDmg ?category WHERE {{
        ?boss a ds3:Boss ;
              ds3:characterName ?bossName ;
              ds3:weakTo ?dmgType .
        ?dmgType ds3:damageTypeName ?damageTypeName .
        ?weapon a ds3:Weapon ;
                ds3:itemName ?weaponName ;
                ds3:dealsDamageType ?dmgType .
        OPTIONAL {{ ?weapon ds3:physicalDamage ?physDmg . }}
        OPTIONAL {{
            ?weapon ds3:belongsToCategory ?cat .
            ?cat ds3:categoryName ?category .
        }}
        FILTER(CONTAINS(LCASE(?bossName), LCASE("{boss_name}")))
    }} ORDER BY DESC(?physDmg) LIMIT 20
    """
    results = run_query(graph, sparql)

    # Collect unique damage types found
    dmg_types = list({r.get("damageTypeName") for r in results if r.get("damageTypeName")})

    hops = [
        f"Boss '{boss_name}'",
        "→ [weakTo] →",
        f"DamageType: {', '.join(dmg_types) if dmg_types else 'Weakness in KG'}",
        "← [dealsDamageType] ←",
        "Weapon (exploits weakness)",
    ]

    summary = (
        f"Boss '{boss_name}' is weak to: {', '.join(dmg_types) if dmg_types else 'N/A'}. "
        f"Found {len(results)} weapon(s) that deal this damage type."
    )

    return {
        "chain": "Boss → Weakness ← Weapon (3 hops, join)",
        "input": boss_name,
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 3 — Boss → Arena → Area → Recommended Level
# "What level should I be to fight <boss>?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_boss_to_level(graph: ConjunctiveGraph, boss_name: str = None) -> dict:
    """
    Hop 1: Boss  --locatedIn-->  BossArena
    Hop 2: BossArena  --bossarenatoarea-->  Area
    Hop 3: Area  --recommendedLevel-->  Level (data property)

    Returns the recommended player level to reach the boss.
    """
    filter_clause = f'FILTER(CONTAINS(LCASE(?bossName), LCASE("{boss_name}")))' if boss_name else ""

    sparql = f"""
    SELECT ?bossName ?arenaName ?areaName ?level ?isDLC WHERE {{
        ?boss a ds3:Boss ;
              ds3:characterName ?bossName ;
              ds3:locatedIn ?arena .
        ?arena ds3:bossarenatoarea ?area ;
               ds3:areaName ?arenaName .
        ?area ds3:areaName ?areaName ;
              ds3:recommendedLevel ?level .
        OPTIONAL {{ ?area ds3:isDLCArea ?isDLC . }}
        {filter_clause}
    }} ORDER BY ?level
    """
    results = run_query(graph, sparql)

    hops = [
        f"Boss '{boss_name or 'ALL'}'",
        "→ [locatedIn] →",
        "BossArena",
        "→ [bossarenatoarea] →",
        "Area",
        "→ [recommendedLevel] →",
        "Recommended Player Level",
    ]

    summary = (
        f"Found {len(results)} boss(es)" + (f" matching '{boss_name}'" if boss_name else "")
        + " with recommended level data."
    )

    return {
        "chain": "Boss → Arena → Area → Level (4 hops)",
        "input": boss_name or "ALL bosses",
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 4 — NPC → Quest → Ending
# "Which NPCs lead to secret endings?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_npc_to_ending(graph: ConjunctiveGraph, npc_name: str = None,
                         secret_only: bool = True) -> dict:
    """
    Hop 1: NPC  --hasQuestline-->  Quest
    Hop 2: Quest  --leadsToEnding-->  Ending
    Hop 3: (filter) Ending  --isSecretEnding-->  true

    Returns NPCs whose questlines lead to (secret) endings.
    """
    secret_filter = "?ending ds3:isSecretEnding true ." if secret_only else ""
    npc_filter    = f'FILTER(CONTAINS(LCASE(?npcName), LCASE("{npc_name}")))' if npc_name else ""

    sparql = f"""
    SELECT ?npcName ?questName ?endingName ?areaName ?isSecret WHERE {{
        ?npc a ds3:NPC ;
             ds3:characterName ?npcName ;
             ds3:hasQuestline ?quest ;
             ds3:locatedIn ?location .
        ?quest ds3:questName ?questName ;
               ds3:leadsToEnding ?ending .
        ?ending ds3:endingName ?endingName .
        OPTIONAL {{ ?ending ds3:isSecretEnding ?isSecret . }}
        ?location a ds3:Area ;
                  ds3:areaName ?areaName .
        {secret_filter}
        {npc_filter}
    }} ORDER BY ?npcName
    """
    results = run_query(graph, sparql)

    hops = [
        f"NPC '{npc_name or 'ALL NPCs'}'",
        "→ [hasQuestline] →",
        "Quest",
        "→ [leadsToEnding] →",
        f"Ending {'(secret endings only)' if secret_only else '(all endings)'}",
    ]

    summary = (
        f"Found {len(results)} NPC(s) whose questlines lead to "
        + ("secret " if secret_only else "")
        + "endings."
    )

    return {
        "chain": "NPC → Quest → Ending (3 hops)",
        "input": npc_name or "ALL NPCs",
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 5 — Area → succeedsArea+ → Area  (Transitive Multi-hop)
# "What is the full progression path from <area>?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_area_progression(graph: ConjunctiveGraph, start_area_id: str = "area_002") -> dict:
    """
    Uses succeedsArea as a TRANSITIVE property (rdfs:TransitiveProperty in ontology).
    Traverses with SPARQL property path (+) to find all reachable areas.

    Hop 1..N: Area --succeedsArea+--> Area (N hops, inferred via transitivity)
    """
    sparql = f"""
    SELECT ?area ?areaName ?level ?isDLC WHERE {{
        ds3:{start_area_id} ds3:succeedsArea+ ?area .
        ?area ds3:areaName ?areaName .
        OPTIONAL {{ ?area ds3:recommendedLevel ?level . }}
        OPTIONAL {{ ?area ds3:isDLCArea ?isDLC . }}
    }} ORDER BY ?area
    """
    results = run_query(graph, sparql)

    hops = [
        f"Area '{start_area_id}'",
        "→ [succeedsArea]+ →",
        "All reachable successor areas (transitive traversal)",
        "→ [areaName, recommendedLevel] →",
        "Area details",
    ]

    summary = (
        f"Starting from {start_area_id}, found {len(results)} reachable areas "
        "via transitive succeedsArea+ traversal."
    )

    return {
        "chain": f"Area → succeedsArea+ → Area (N hops, transitive)",
        "input": start_area_id,
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CHAIN 6 — Optional Boss → Soul → Transposed Elemental Weapon (CQ41)
# "What weapons can be transposed from optional bosses (e.g. lightning/magic)?"
# ═══════════════════════════════════════════════════════════════════════════════

def chain_optional_boss_weapons(graph: ConjunctiveGraph, damage_type: str = None) -> dict:
    """
    Hop 1: Boss (isOptional=true)  --dropsItem-->  BossSoul
    Hop 2: BossSoul  --transposesInto-->  Weapon
    Hop 3: Weapon  --dealsDamageType-->  DamageType (e.g. Lightning, Magic, Physical)

    Returns weapons obtainable from optional bosses, with their elemental damage types.
    """
    filter_dmg = ""
    if damage_type:
        filter_dmg = f'FILTER(CONTAINS(LCASE(?damageTypeName), LCASE("{damage_type}")))'

    sparql = f"""
    SELECT ?bossName ?soulName ?weaponName ?damageTypeName WHERE {{
        ?boss a ds3:Boss ;
              ds3:characterName ?bossName ;
              ds3:isOptional true ;
              ds3:dropsItem ?soul .
        ?soul a ds3:BossSoul ;
              ds3:itemName ?soulName ;
              ds3:transposesInto ?weapon .
        ?weapon a ds3:Weapon ;
                ds3:itemName ?weaponName .
        OPTIONAL {{
            ?weapon ds3:dealsDamageType ?dmgType .
            ?dmgType ds3:damageTypeName ?damageTypeName .
        }}
        {filter_dmg}
    }} ORDER BY ?bossName
    """
    results = run_query(graph, sparql)

    hops = [
        "Boss (isOptional = true)",
        "→ [dropsItem] →",
        "BossSoul",
        "→ [transposesInto] →",
        "Weapon",
        "→ [dealsDamageType] →",
        f"DamageType: {damage_type if damage_type else 'All types'}",
    ]

    summary = (
        f"Found {len(results)} weapon(s) obtainable from optional bosses"
        + (f" dealing {damage_type} damage." if damage_type else ".")
    )

    return {
        "chain": "Optional Boss → Soul → Transposed Weapon (3 hops)",
        "input": f"optional bosses ({damage_type or 'all types'})",
        "hops": hops,
        "results": results,
        "summary": summary,
        "sparql_used": PREFIX + sparql,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MASTER DISPATCHER
# ═══════════════════════════════════════════════════════════════════════════════

def answer_multihop(graph: ConjunctiveGraph, intent: str, entity: str = None) -> dict:
    """
    Route a user intent to the appropriate multi-hop chain.

    Parameters
    ----------
    graph  : loaded RDFLib graph
    intent : one of the INTENT keys below
    entity : optional entity name (boss name, area id, etc.)

    Returns
    -------
    dict with keys: chain, input, hops, results, summary, sparql_used
    """
    intent = intent.lower().strip()

    if "soul" in intent or "transpose" in intent or "weapon from boss" in intent:
        return chain_boss_to_weapon(graph, boss_name=entity)

    elif "weak" in intent or "exploit" in intent or "effective" in intent:
        if entity:
            return chain_weakness_exploit(graph, boss_name=entity)
        return chain_boss_to_weapon(graph)       # fallback

    elif "level" in intent or "recommended" in intent or "how strong" in intent:
        return chain_boss_to_level(graph, boss_name=entity)

    elif "ending" in intent or "quest" in intent or "npc" in intent:
        return chain_npc_to_ending(graph, npc_name=entity)

    elif "area" in intent or "progression" in intent or "path" in intent:
        area_id = entity if entity else "area_002"
        return chain_area_progression(graph, start_area_id=area_id)

    elif "fire weapon" in intent or "optional boss" in intent or "optional weapon" in intent:
        dmg = "Fire" if "fire" in intent else ("Lightning" if "lightning" in intent else None)
        return chain_optional_boss_weapons(graph, damage_type=dmg)

    else:
        # Default: show boss → weapon chains for the given entity
        return chain_boss_to_weapon(graph, boss_name=entity)


# Backward-compatible alias
chain_optional_boss_fire_weapons = chain_optional_boss_weapons


def print_reasoning_result(result: dict) -> None:
    """Pretty-print a multi-hop reasoning result to the console."""
    print("\n" + "═" * 65)
    print(f"  MULTI-HOP CHAIN: {result['chain']}")
    print(f"  INPUT:           {result['input']}")
    print("═" * 65)
    print("  Reasoning Path:")
    for i, hop in enumerate(result["hops"]):
        indent = "    " if hop.startswith("→") or hop.startswith("←") else "  "
        print(f"{indent}[{i}] {hop}")
    print(f"\n  Summary: {result['summary']}")
    print(f"\n  Results ({len(result['results'])} rows):")
    for row in result["results"][:10]:
        print("    •", "  |  ".join(f"{k}: {v}" for k, v in row.items() if v))
    if len(result["results"]) > 10:
        print(f"    ... and {len(result['results']) - 10} more rows.")
    print("═" * 65)


if __name__ == "__main__":
    from kg_loader import load_kg

    g = load_kg()

    print("\n\n=== CHAIN 1: Boss → Soul → Weapon ===")
    r = chain_boss_to_weapon(g, "Abyss Watchers")
    print_reasoning_result(r)

    print("\n\n=== CHAIN 2: Weakness exploit ===")
    r2 = chain_weakness_exploit(g, "Dancer")
    print_reasoning_result(r2)

    print("\n\n=== CHAIN 3: Boss → Level ===")
    r3 = chain_boss_to_level(g, "Nameless King")
    print_reasoning_result(r3)

    print("\n\n=== CHAIN 4: NPC → Quest → Ending ===")
    r4 = chain_npc_to_ending(g)
    print_reasoning_result(r4)

    print("\n\n=== CHAIN 5: Area Progression ===")
    r5 = chain_area_progression(g, "area_002")
    print_reasoning_result(r5)

    print("\n\n=== CHAIN 6: Optional Boss → Fire Weapon ===")
    r6 = chain_optional_boss_fire_weapons(g)
    print_reasoning_result(r6)
