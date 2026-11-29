"""
evaluation.py
-------------
LLM-only vs KG-Grounded Evaluation — Iteration 2.

Runs all 10 selected Competency Questions through two settings:
  (A) LLM Only    — Groq with no context
  (B) LLM + KG   — Full pipeline with KG retrieval

Outputs a comparison table (console + CSV) showing:
  - Expected answer (manual / known correct)
  - LLM-only answer
  - KG-grounded answer
  - Correct? A / B
  - Evidence available? A / B

Usage:
  python evaluation.py
"""

import csv
import json
import time
from pathlib import Path
from rdflib import ConjunctiveGraph

from kg_loader        import load_kg
from sparql_engine    import run_named_query, run_query, format_facts
from multihop_reasoner import (
    chain_boss_to_weapon,
    chain_weakness_exploit,
    chain_boss_to_level,
    chain_npc_to_ending,
    chain_area_progression,
    chain_optional_boss_fire_weapons,
)
from llm_groq  import llm_only, llm_grounded
from config    import check_config

OUT_DIR = Path(__file__).parent / "evaluation_results"
OUT_DIR.mkdir(exist_ok=True)

PREFIX = """PREFIX ds3: <http://www.darksouls3.org/ontology#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>"""

# ═══════════════════════════════════════════════════════════════════════════════
# THE 10 COMPETENCY QUESTIONS
# Each entry: (cq_id, question, expected_answer, kg_retrieval_fn)
# kg_retrieval_fn returns (kg_context_str, reasoning_path, chain_name)
# ═══════════════════════════════════════════════════════════════════════════════

def _fmt(results, label="KG Facts") -> tuple[str, list[str]]:
    """Helper: format results into (context_string, hops_list)."""
    ctx = format_facts(results, label)
    hops = [f"SPARQL query: {label}"]
    return ctx, hops


def build_cq_suite(graph: ConjunctiveGraph) -> list[dict]:
    """Return the 10 CQs with their KG retrieval already executed."""

    suite = []

    # CQ1 (from original CQ-02) — What bosses are weak to fire? (direct SPARQL / damage_002)
    rows = run_query(graph, """
        SELECT ?bossName ?damageType WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:weakTo ?dmg .
            ?dmg ds3:damageTypeName ?damageType .
            FILTER(CONTAINS(LCASE(?damageType), "fire"))
        } ORDER BY ?bossName
    """)
    ctx, hops = _fmt(rows, "Bosses Weak to Fire (CQ2)")
    expected = "Iudex Gundyr, Vordt, Curse-rotted Greatwood, Deacons, Wolnir, Pontiff Sulyvahn, Aldrich, Yhorm, Dragonslayer Armour, Soul of Cinder, Sister Friede, Champion Gravetender"
    suite.append({
        "cq_id": "CQ-02",
        "question": "Which bosses are weak to fire damage in Dark Souls 3?",
        "expected": expected,
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "SPARQL — Boss → weakTo → DamageType (Fire / damage_002)",
        "type": "Direct SPARQL",
    })

    # CQ2 — Optional bosses with highest soul reward (aggregation)
    rows = run_named_query(graph, "optional_bosses_by_souls")
    ctx, hops = _fmt(rows, "Optional Bosses by Soul Reward")
    suite.append({
        "cq_id": "CQ-05",
        "question": "Which optional bosses give the most souls when defeated?",
        "expected": "Soul of Cinder / Nameless King typically highest; depends on data",
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "SPARQL — Boss (isOptional=true) → soulReward, ORDER BY DESC",
        "type": "SPARQL Aggregation",
    })

    # CQ3 — Weapons from Undead Settlement bosses (multi-hop)
    r = chain_boss_to_weapon(graph, "Greatwood")
    ctx = format_facts(r["results"], r["chain"])
    suite.append({
        "cq_id": "CQ-09",
        "question": "What weapons can be obtained from the boss in Undead Settlement?",
        "expected": "Weapon(s) from Curse-rotted Greatwood boss soul transposition",
        "kg_context": ctx,
        "reasoning_path": r["hops"],
        "chain": r["chain"],
        "type": "Multi-hop (3 hops)",
    })

    # CQ4 — Bosses with high HP but low souls (filter)
    rows = run_query(graph, """
        SELECT ?bossName ?hp ?souls WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:healthPoints ?hp ;
                  ds3:soulReward ?souls .
            FILTER(?hp > 5000 && ?souls < 30000)
        } ORDER BY DESC(?hp)
    """)
    ctx, hops = _fmt(rows, "High-HP Low-Soul Bosses")
    suite.append({
        "cq_id": "CQ-10 (variant)",
        "question": "Which bosses have more than 5000 HP but reward fewer than 30000 souls?",
        "expected": "Specific bosses fitting both criteria from the KG",
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "SPARQL FILTER — healthPoints>5000 && soulReward<30000",
        "type": "SPARQL Filter",
    })

    # CQ5 — Boss area recommended level 90+ (multi-hop, 4 hops)
    r = chain_boss_to_level(graph)
    # filter to level >= 90
    filtered = [row for row in r["results"] if row.get("level") and int(row["level"]) >= 90]
    ctx = format_facts(filtered, "High-Level Bosses (Level ≥90)")
    suite.append({
        "cq_id": "CQ-12",
        "question": "Which bosses are located in areas with a recommended level of 90 or above?",
        "expected": "Late-game bosses like Nameless King, Soul of Cinder, etc.",
        "kg_context": ctx,
        "reasoning_path": r["hops"],
        "chain": r["chain"],
        "type": "Multi-hop (4 hops)",
    })

    # CQ6 — NPCs leading to secret endings (multi-hop)
    r = chain_npc_to_ending(graph, secret_only=True)
    ctx = format_facts(r["results"], r["chain"])
    suite.append({
        "cq_id": "CQ-14",
        "question": "Which NPCs have questlines that lead to a secret ending?",
        "expected": "Yuria of Londor (Lord of Hollows ending), Fire Keeper (Age of Dark ending)",
        "kg_context": ctx,
        "reasoning_path": r["hops"],
        "chain": r["chain"],
        "type": "Multi-hop (3 hops)",
    })

    # CQ7 — Average, max, min boss HP (aggregation)
    rows = run_named_query(graph, "boss_avg_hp")
    ctx, hops = _fmt(rows, "Boss HP Statistics")
    suite.append({
        "cq_id": "CQ-19",
        "question": "What is the average, maximum, and minimum health points across all bosses?",
        "expected": "Computed aggregation from KG — exact values depend on stored data",
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "SPARQL Aggregation — AVG/MAX/MIN(healthPoints)",
        "type": "SPARQL Aggregation",
    })

    # CQ8 — Areas reachable from Firelink Shrine (transitive)
    r = chain_area_progression(graph, "area_002")
    ctx = format_facts(r["results"], r["chain"])
    suite.append({
        "cq_id": "CQ-33",
        "question": "What areas can be reached (directly or transitively) after Firelink Shrine?",
        "expected": "All progression areas after area_002 via transitive succeedsArea",
        "kg_context": ctx,
        "reasoning_path": r["hops"],
        "chain": r["chain"],
        "type": "Multi-hop Transitive",
    })

    # CQ9 — Dex weapons from high-level boss souls (multi-hop, 4 hops)
    rows = run_query(graph, """
        SELECT ?weaponName ?bossName ?level WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:locatedIn ?arena ;
                  ds3:dropsItem ?soul .
            ?arena ds3:bossarenatoarea ?area .
            ?area ds3:recommendedLevel ?level .
            ?soul ds3:transposesInto ?weapon .
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?weaponName ;
                    ds3:requiredDexterity ?dex .
            FILTER(?dex > 0 && ?level > 80)
        } ORDER BY DESC(?level)
    """)
    ctx, hops = _fmt(rows, "High-Level DEX Boss Soul Weapons")
    hops = ["Boss (level>80 area)", "→ [dropsItem] →", "BossSoul",
            "→ [transposesInto] →", "Weapon (requiredDexterity>0)"]
    suite.append({
        "cq_id": "CQ-39",
        "question": "What dexterity weapons can be obtained from bosses in high-level areas (level > 80)?",
        "expected": "Late-game dex weapons from boss soul transpositions",
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "Multi-hop (4 hops): Boss → Arena → Area(level>80) → Soul → Weapon(dex>0)",
        "type": "Multi-hop (4 hops)",
    })

    # CQ10 (from original CQ-41) — Optional bosses yielding lightning weapons (multi-hop: Nameless King -> Dragonslayer Spear)
    rows_cq41 = run_query(graph, """
        SELECT ?bossName ?soulName ?weaponName ?damageType WHERE {
            ?boss a ds3:Boss ;
                  ds3:characterName ?bossName ;
                  ds3:isOptional true ;
                  ds3:dropsItem ?bossSoul .
            ?bossSoul ds3:itemName ?soulName ;
                      ds3:transposesInto ?weapon .
            ?weapon a ds3:Weapon ;
                    ds3:itemName ?weaponName ;
                    ds3:dealsDamageType ?dmg .
            ?dmg ds3:damageTypeName ?damageType .
            FILTER(CONTAINS(LCASE(?damageType), "lightning"))
        }
    """)
    ctx = format_facts(rows_cq41, "Optional Boss Transposing into Lightning Weapon (CQ41)")
    hops = [
        "Boss (isOptional = true)",
        "→ [dropsItem] →",
        "BossSoul",
        "→ [transposesInto] →",
        "Weapon",
        "→ [dealsDamageType] →",
        "Lightning (damage_003)",
    ]
    suite.append({
        "cq_id": "CQ-41",
        "question": "What lightning damage weapons can be obtained from optional bosses via soul transposition?",
        "expected": "Dragonslayer Spear transposed from the Soul of the Nameless King",
        "kg_context": ctx,
        "reasoning_path": hops,
        "chain": "Multi-hop (3 hops + filter): Optional Boss → Soul → Transposed Lightning Weapon",
        "type": "Multi-hop (3 hops + filter)",
    })

    return suite


# ═══════════════════════════════════════════════════════════════════════════════
# RUN EVALUATION
# ═══════════════════════════════════════════════════════════════════════════════

def run_evaluation(graph: ConjunctiveGraph) -> list[dict]:
    """
    Run all 10 CQs through both LLM-only and KG-grounded modes.
    Returns a list of evaluation result dicts.
    """
    suite = build_cq_suite(graph)
    evaluation_results = []

    print("\n" + "═" * 70)
    print("  LLM-only vs KG-Grounded Evaluation  (10 Competency Questions)")
    print("═" * 70)

    for i, cq in enumerate(suite, 1):
        print(f"\n[{i}/10] {cq['cq_id']} — {cq['question'][:70]}...", flush=True)

        # Mode A: LLM only
        print("  Running Mode A (LLM only)...", flush=True)
        answer_a = llm_only(cq["question"])
        time.sleep(1.0)

        # Mode B: KG-grounded
        print("  Running Mode B (KG-grounded)...", flush=True)
        result_b = llm_grounded(
            cq["question"],
            cq["kg_context"],
            cq["reasoning_path"],
            cq["chain"],
        )
        time.sleep(1.0)

        row = {
            "cq_id":          cq["cq_id"],
            "type":           cq["type"],
            "question":       cq["question"],
            "expected":       cq["expected"],
            "llm_only":       answer_a,
            "kg_grounded":    result_b["answer"],
            "chain":          cq["chain"],
            "has_evidence_b": result_b["has_evidence"],
            "kg_context":     cq["kg_context"],
            "reasoning_path": " → ".join(cq["reasoning_path"]),
        }
        evaluation_results.append(row)

        print(f"  ✓ Done — KG evidence: {'YES' if result_b['has_evidence'] else 'NO'}", flush=True)

    return evaluation_results


def print_evaluation_table(results: list[dict]):
    """Print the evaluation comparison table to console."""
    print("\n" + "═" * 70)
    print("EVALUATION RESULTS SUMMARY")
    print("═" * 70)
    header = f"{'CQ':<12} {'Type':<22} {'Evidence?':<10}"
    print(header)
    print("─" * 70)
    for r in results:
        print(f"{r['cq_id']:<12} {r['type']:<22} {'✅ YES' if r['has_evidence_b'] else '❌ NO':<10}")
    print("═" * 70)
    evidence_count = sum(1 for r in results if r["has_evidence_b"])
    print(f"KG Evidence available: {evidence_count}/10 questions")
    print("═" * 70)


def save_results(results: list[dict]):
    """Save evaluation results to CSV and JSON."""
    # JSON (full)
    json_path = OUT_DIR / "evaluation_full.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Full results saved to: {json_path}")

    # CSV (summary)
    csv_path = OUT_DIR / "evaluation_summary.csv"
    fieldnames = ["cq_id", "type", "question", "expected",
                  "llm_only", "kg_grounded", "has_evidence_b", "chain"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)
    print(f"✓ CSV summary saved to: {csv_path}")


if __name__ == "__main__":
    check_config()
    graph = load_kg()
    results = run_evaluation(graph)
    print_evaluation_table(results)
    save_results(results)
