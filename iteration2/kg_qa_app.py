"""
kg_qa_app.py
------------
Dark Souls 3 Knowledge-Grounded QA Application — Iteration 2 Core App.

Pipeline:
  User Question (NL)
       ↓
  Intent Classifier  (keyword/regex)
       ↓
  Multi-hop Reasoner OR SPARQL query
       ↓
  Retrieved KG Facts + Reasoning Path
       ↓
  Groq LLM  (grounded prompt)
       ↓
  Grounded Answer + Evidence

Usage:
  python kg_qa_app.py                    # interactive CLI
  streamlit run kg_qa_app.py             # Streamlit web UI
"""

import sys
import os
import re
from rdflib import ConjunctiveGraph

from kg_loader   import load_kg
from sparql_engine import run_query, run_named_query, format_facts
from multihop_reasoner import (
    chain_boss_to_weapon,
    chain_weakness_exploit,
    chain_boss_to_level,
    chain_npc_to_ending,
    chain_area_progression,
    chain_optional_boss_fire_weapons,
    answer_multihop,
)
from llm_groq import llm_only, llm_grounded
from config import check_config


# ═══════════════════════════════════════════════════════════════════════════════
# INTENT CLASSIFICATION
# ═══════════════════════════════════════════════════════════════════════════════

def classify_intent(question: str) -> tuple[str, str | None]:
    """
    Classify user question into an intent and extract an optional entity.

    Returns
    -------
    (intent_key, entity)
    """
    q = question.lower()

    # --- Multi-hop intents ---
    if any(w in q for w in ["soul", "transpose", "weapon from boss", "weapon i get from", "weapon can i get", "weapon drop", "weapons from"]):
        entity = _extract_boss_name(question)
        return "boss_to_weapon", entity

    if any(w in q for w in ["weak to", "weakness", "exploit", "effective against", "kill"]):
        entity = _extract_boss_name(question)
        return "weakness_exploit", entity

    if any(w in q for w in ["recommended level", "what level", "how strong", "what sl", "level should i be", "level for"]):
        entity = _extract_boss_name(question)
        return "boss_to_level", entity

    if any(w in q for w in ["secret ending", "ending", "questline leads", "leads to ending"]):
        # If asking general "which npcs / what npcs", entity is None (show all)
        if any(w in q for w in ["which", "what npcs", "who", "all npcs", "list"]):
            return "npc_to_ending", None
        entity = _extract_entity(question, ["npc", "questline", "ending", "quest"])
        return "npc_to_ending", entity

    if any(w in q for w in ["areas after", "progression", "reachable from", "succeeds", "path from area"]):
        entity = _extract_area_id(question)
        return "area_progression", entity

    if any(w in q for w in ["fire weapon", "optional boss fire", "fire damage weapon"]):
        return "optional_fire_weapons", None

    # --- Direct SPARQL intents ---
    if any(w in q for w in ["all bosses", "list bosses", "how many bosses"]):
        return "sparql_all_bosses", None

    if any(w in q for w in ["optional boss", "optional bosses", "skip boss"]):
        return "sparql_optional_bosses", None

    if any(w in q for w in ["average hp", "avg hp", "boss health", "max hp"]):
        return "sparql_boss_hp_stats", None

    if any(w in q for w in ["katana", "straight sword", "greatsword", "dagger",
                              "ultra greatsword", "curved sword", "spear", "halberd"]):
        cat = _extract_category(question)
        return "sparql_weapons_by_category", cat

    if any(w in q for w in ["light weapon", "fast weapon", "low weight weapon"]):
        return "sparql_light_weapons", None

    if any(w in q for w in ["str dex", "quality build", "balanced weapon"]):
        return "sparql_balanced_str_dex", None

    if any(w in q for w in ["armor set", "armor weight", "best armor", "poise"]):
        return "sparql_armor_sets", None

    if any(w in q for w in ["light armor", "balanced armor", "armor defense"]):
        return "sparql_light_armor", None

    if any(w in q for w in ["dlc", "ashes of ariandel", "ringed city"]):
        return "sparql_dlc_areas", None

    if any(w in q for w in ["covenant", "covenants"]):
        return "sparql_covenants", None

    if any(w in q for w in ["secret ending", "npc quest"]):
        return "sparql_secret_endings", None

    if any(w in q for w in ["spellcasting boss", "magic boss", "boss uses magic"]):
        return "sparql_spellcasting_bosses", None

    if any(w in q for w in ["high level", "hard boss", "level 90", "ng+ boss"]):
        return "sparql_high_level_bosses", None

    if any(w in q for w in ["bleed", "poison", "frostbite", "status effect"]):
        return "sparql_status_weapons", None

    if any(w in q for w in ["how many weapons", "weapon count", "weapon types"]):
        return "sparql_weapons_per_category", None

    # Fallback: generic DS3 question → KG general + LLM
    return "generic", None


# ── Entity extraction helpers ────────────────────────────────────────────────

_KNOWN_BOSSES = [
    "Iudex Gundyr", "Vordt", "Curse-rotted Greatwood", "Crystal Sage",
    "Deacons", "Abyss Watchers", "High Lord Wolnir", "Old Demon King",
    "Pontiff Sulyvahn", "Aldrich", "Dancer", "Dragonslayer Armour",
    "Oceiros", "Champion Gundyr", "Ancient Wyvern", "Nameless King",
    "Twin Princes", "Lothric", "Soul of Cinder", "Yhorm",
    "Sister Friede", "Halflight", "Demon in Pain", "Slave Knight Gael",
    "Darkeater Midir",
]

_KNOWN_AREAS = {
    "cemetery": "area_001", "firelink": "area_002", "high wall": "area_003",
    "undead settlement": "area_004", "road of sacrifices": "area_005",
    "cathedral": "area_006", "farron": "area_007", "catacombs": "area_008",
    "smouldering lake": "area_009", "irithyll": "area_010",
    "irithyll dungeon": "area_011", "profaned capital": "area_012",
    "anor londo": "area_013", "lothric castle": "area_014",
    "consumed king": "area_015", "untended graves": "area_016",
    "grand archives": "area_017", "archdragon": "area_018",
    "kiln": "area_019", "snowfield": "area_020", "dreg heap": "area_021",
}

_WEAPON_CATEGORIES = [
    "Katana", "Straight Sword", "Greatsword", "Ultra Greatsword",
    "Dagger", "Curved Sword", "Spear", "Halberd", "Greataxe", "Axe",
    "Hammer", "Great Hammer", "Fist", "Claw", "Reaper", "Whip",
    "Bow", "Crossbow", "Staff", "Talisman", "Chime", "Sacred Flame",
]


def _extract_boss_name(question: str) -> str | None:
    q = question.lower()
    for boss in _KNOWN_BOSSES:
        if boss.lower() in q:
            return boss
    return None


def _extract_area_id(question: str) -> str:
    q = question.lower()
    for key, area_id in _KNOWN_AREAS.items():
        if key in q:
            return area_id
    return "area_002"  # default: Firelink Shrine


def _extract_category(question: str) -> str:
    q = question.lower()
    for cat in _WEAPON_CATEGORIES:
        if cat.lower() in q:
            return cat
    return "Straight Sword"


def _extract_entity(question: str, skip_words: list) -> str | None:
    words = re.findall(r"[A-Z][a-z]+", question)
    for w in skip_words:
        words = [x for x in words if x.lower() != w.lower()]
    return " ".join(words) if words else None


# ═══════════════════════════════════════════════════════════════════════════════
# QUERY DISPATCHER
# ═══════════════════════════════════════════════════════════════════════════════

def dispatch_query(graph: ConjunctiveGraph, intent: str, entity: str | None,
                   question: str) -> dict:
    """
    Route an intent to the correct KG retrieval (multi-hop or SPARQL).

    Returns
    -------
    dict:
        kg_context      : str           — formatted facts
        reasoning_path  : list[str]     — hop labels
        chain_name      : str           — descriptive chain name
        raw_results     : list[dict]    — raw SPARQL rows
        sparql_used     : str           — the SPARQL executed
    """
    # ── Multi-hop chains ──────────────────────────────────────────────────────
    if intent == "boss_to_weapon":
        result = chain_boss_to_weapon(graph, boss_name=entity)

    elif intent == "weakness_exploit":
        if entity:
            result = chain_weakness_exploit(graph, boss_name=entity)
        else:
            result = chain_boss_to_weapon(graph)

    elif intent == "boss_to_level":
        result = chain_boss_to_level(graph, boss_name=entity)

    elif intent == "npc_to_ending":
        result = chain_npc_to_ending(graph, npc_name=entity)

    elif intent == "area_progression":
        result = chain_area_progression(graph, start_area_id=entity or "area_002")

    elif intent == "optional_fire_weapons":
        result = chain_optional_boss_fire_weapons(graph)

    # ── Direct SPARQL queries ─────────────────────────────────────────────────
    elif intent == "sparql_all_bosses":
        rows = run_named_query(graph, "all_bosses")
        result = _wrap_sparql(rows, "All Bosses in KG", "Direct SPARQL — ds3:Boss class")

    elif intent == "sparql_optional_bosses":
        rows = run_named_query(graph, "optional_bosses_by_souls")
        result = _wrap_sparql(rows, "Optional Bosses by Soul Reward", "Direct SPARQL — isOptional=true")

    elif intent == "sparql_boss_hp_stats":
        rows = run_named_query(graph, "boss_avg_hp")
        result = _wrap_sparql(rows, "Boss HP Statistics", "SPARQL Aggregation — AVG/MAX/MIN hp")

    elif intent == "sparql_weapons_by_category":
        cat = entity or "Straight Sword"
        rows = run_named_query(graph, "weapons_by_category", CATEGORY=cat)
        result = _wrap_sparql(rows, f"Weapons: {cat}", f"SPARQL FILTER on categoryName containing '{cat}'")

    elif intent == "sparql_light_weapons":
        rows = run_named_query(graph, "light_fast_weapons")
        result = _wrap_sparql(rows, "Light Fast Weapons (weight<5, dmg>100)", "SPARQL FILTER")

    elif intent == "sparql_balanced_str_dex":
        rows = run_named_query(graph, "balanced_str_dex_weapons")
        result = _wrap_sparql(rows, "Balanced STR/DEX Weapons", "SPARQL FILTER with ABS()")

    elif intent == "sparql_armor_sets":
        rows = run_named_query(graph, "armor_sets_by_weight")
        result = _wrap_sparql(rows, "Armor Sets by Total Weight", "SPARQL GROUP BY + COUNT")

    elif intent == "sparql_light_armor":
        rows = run_named_query(graph, "balanced_light_armor_sets")
        result = _wrap_sparql(rows, "Balanced Light Armor Sets", "SPARQL GROUP BY + HAVING")

    elif intent == "sparql_dlc_areas":
        rows = run_named_query(graph, "dlc_areas")
        result = _wrap_sparql(rows, "DLC Areas", "SPARQL FILTER isDLCArea=true")

    elif intent == "sparql_covenants":
        rows = run_named_query(graph, "covenants")
        result = _wrap_sparql(rows, "All Covenants", "Direct SPARQL — ds3:Covenant class")

    elif intent == "sparql_secret_endings":
        rows = run_named_query(graph, "secret_endings")
        result = _wrap_sparql(rows, "NPCs with Secret Ending Questlines",
                              "SPARQL — NPC → Quest → Ending (isSecretEnding=true)")

    elif intent == "sparql_spellcasting_bosses":
        rows = run_named_query(graph, "spellcasting_bosses")
        result = _wrap_sparql(rows, "Spellcasting Bosses", "SPARQL — Boss with usesMagic")

    elif intent == "sparql_high_level_bosses":
        rows = run_named_query(graph, "high_level_bosses")
        result = _wrap_sparql(rows, "Bosses in High-Level Areas (≥90)", "SPARQL — multi-hop + FILTER")

    elif intent == "sparql_status_weapons":
        rows = run_named_query(graph, "status_weapons")
        result = _wrap_sparql(rows, "Weapons with Status Effects", "SPARQL — causesEffect property")

    elif intent == "sparql_weapons_per_category":
        rows = run_named_query(graph, "weapons_per_category")
        result = _wrap_sparql(rows, "Weapon Count per Category", "SPARQL GROUP BY + COUNT")

    else:
        # Generic fallback: search all bosses and all areas
        rows_b = run_named_query(graph, "all_bosses")
        rows_a = run_named_query(graph, "all_areas")
        rows = rows_b[:5] + rows_a[:5]
        result = _wrap_sparql(rows, "General KG Overview", "Direct SPARQL fallback")

    return result


def _wrap_sparql(rows: list[dict], label: str, chain: str) -> dict:
    """Wrap plain SPARQL results in the standard result dict format."""
    return {
        "chain": chain,
        "input": label,
        "hops": [f"SPARQL query: {chain}"],
        "results": rows,
        "summary": f"{len(rows)} result(s) found.",
        "sparql_used": "",
        "kg_context": format_facts(rows, label),
        "reasoning_path": [chain],
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN QA FUNCTION
# ═══════════════════════════════════════════════════════════════════════════════

def ask(graph: ConjunctiveGraph, question: str, verbose: bool = True) -> dict:
    """
    Full end-to-end KG-grounded QA for one question.

    Returns
    -------
    dict:
        question, intent, entity, kg_context, reasoning_path,
        chain, grounded_answer, has_evidence, evidence_used
    """
    intent, entity = classify_intent(question)

    if verbose:
        print(f"\n  Intent : {intent}")
        print(f"  Entity : {entity}")

    # Retrieve from KG
    result = dispatch_query(graph, intent, entity, question)

    # Build KG context string
    if "kg_context" in result:
        kg_context = result["kg_context"]
    else:
        kg_context = format_facts(result.get("results", []), result.get("chain", "KG Facts"))

    reasoning_path = result.get("hops", [])
    chain_name     = result.get("chain", "")

    if verbose:
        print(f"  Chain  : {chain_name}")
        print(f"  Facts  : {len(result.get('results', []))} rows retrieved")

    # Grounded LLM call
    grounded = llm_grounded(question, kg_context, reasoning_path, chain_name)

    return {
        "question":        question,
        "intent":          intent,
        "entity":          entity,
        "kg_context":      kg_context,
        "reasoning_path":  reasoning_path,
        "chain":           chain_name,
        "grounded_answer": grounded["answer"],
        "has_evidence":    grounded["has_evidence"],
        "evidence_used":   grounded["evidence_used"],
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CLI MODE
# ═══════════════════════════════════════════════════════════════════════════════

def _print_banner():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║   Dark Souls 3 — Knowledge-Grounded QA System  (Iteration 2)   ║
║   KG: RDFLib + Dark Souls 3 Ontology & Data                    ║
║   LLM: Groq  (answers only from verified KG facts)             ║
╚══════════════════════════════════════════════════════════════════╝
Type a question. Type 'exit' or 'quit' to stop.
Example questions:
  • What weapon can I get from Curse-rotted Greatwood?
  • What weapon can I get from Nameless King?
  • What weapon can I get from Abyss Watchers?
  • What weapon can I get from Vordt?
  • What weapon can I get from Oceiros?
  • What weapons exploit Pontiff Sulyvahn weakness?
  • What level should I be for Nameless King?
  • Which NPCs lead to secret endings?
  • What lightning damage weapons come from optional bosses?
  • What is the average, maximum, and minimum health points across all bosses?
  • What is the best PvP invasion build for Ringed City? (Tests insufficient evidence)
""")


def _print_answer(result: dict):
    sep = "─" * 65
    print(f"\n{sep}")
    print(f"Q: {result['question']}")
    print(sep)
    print("REASONING PATH:")
    for hop in result["reasoning_path"]:
        print(f"  {hop}")
    print(sep)
    print("KG FACTS RETRIEVED:")
    # Show up to 10 lines of context
    lines = result["kg_context"].split("\n")[:12]
    print("\n".join(lines))
    print(sep)
    print("GROUNDED ANSWER (Groq LLM + KG):")
    print(result["grounded_answer"])
    if not result["has_evidence"]:
        print("\n⚠️  Insufficient KG evidence — answer may be limited.")
    print(sep)


def run_cli(graph: ConjunctiveGraph):
    _print_banner()
    while True:
        try:
            question = input("\n❓ Your question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye, Ashen One! ⚔️")
            break

        if question.lower() in ("exit", "quit", "q"):
            print("Goodbye, Ashen One! ⚔️")
            break
        if not question:
            continue

        result = ask(graph, question)
        _print_answer(result)


# ═══════════════════════════════════════════════════════════════════════════════
# STREAMLIT UI MODE
# ═══════════════════════════════════════════════════════════════════════════════

def run_streamlit():
    import streamlit as st

    st.set_page_config(
        page_title="Dark Souls 3 KG-QA",
        page_icon="⚔️",
        layout="wide",
    )

    st.title("⚔️ Dark Souls 3 — Knowledge-Grounded QA System")
    st.caption("Powered by RDF Knowledge Graph + Groq LLM • Iteration 2 • AI-3001")

    # Load KG once and cache
    @st.cache_resource
    def get_graph():
        return load_kg()

    graph = get_graph()

    # Sidebar info
    with st.sidebar:
        st.header("About")
        st.markdown("""
**Pipeline:**
1. User question
2. Intent classification
3. Multi-hop KG reasoning / SPARQL query
4. Retrieved facts → Groq LLM
5. Grounded answer + evidence

**KG Stats:**
- 5000+ RDF triples
- 20+ OWL classes
- 30+ properties
        """)
        st.header("Example Questions")
        st.markdown("**Click any button to test:**")
        examples = [
            "What weapon can I get from Curse-rotted Greatwood?",
            "What weapon can I get from Nameless King?",
            "What weapon can I get from Abyss Watchers?",
            "What weapon can I get from Vordt?",
            "What weapon can I get from Oceiros?",
            "What weapon can I get from Pontiff Sulyvahn?",
            "What weapon can I get from Dragonslayer Armour?",
            "What weapons exploit Pontiff Sulyvahn weakness?",
            "What level should I be for Nameless King?",
            "Which NPCs lead to secret endings?",
            "What lightning damage weapons come from optional bosses?",
            "List all DLC areas.",
            "What bosses use magic spells?",
            "What is the average, maximum, and minimum health points across all bosses?",
            "What is the best PvP invasion build for Ringed City?",
        ]
        for ex in examples:
            if st.button(ex, key=ex):
                st.session_state["question_input"] = ex

    # Main input
    question = st.text_input(
        "Ask a question about Dark Souls 3:",
        value=st.session_state.get("question_input", ""),
        placeholder="e.g. What weapon can I get from Abyss Watchers?",
        key="question_input",
    )

    if st.button("🔍 Ask", type="primary") and question:
        with st.spinner("Retrieving from Knowledge Graph and querying Groq..."):
            result = ask(graph, question, verbose=False)

        # ── Results layout ────────────────────────────────────────────────────
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("🔗 KG Reasoning Path")
            for i, hop in enumerate(result["reasoning_path"]):
                st.markdown(f"**[{i}]** {hop}")

            st.subheader("📊 Retrieved KG Facts")
            st.code(result["kg_context"], language="text")

        with col2:
            st.subheader("🤖 Grounded Answer (Groq LLM)")
            if result["has_evidence"]:
                st.success(result["grounded_answer"])
            else:
                st.warning(result["grounded_answer"])
                st.info("⚠️ The knowledge graph did not have enough evidence to fully answer this question.")

            st.subheader("🏷️ Provenance")
            st.markdown(f"""
| Field | Value |
|---|---|
| **Intent** | `{result['intent']}` |
| **Entity** | `{result.get('entity', 'N/A')}` |
| **Chain** | {result['chain']} |
| **Has Evidence** | {'✅ Yes' if result['has_evidence'] else '❌ No'} |
            """)


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Detect if running under Streamlit
    try:
        import streamlit as st
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx() is not None:
            run_streamlit()
            sys.exit(0)
    except Exception:
        pass

    # CLI mode
    check_config()
    graph = load_kg()
    run_cli(graph)
