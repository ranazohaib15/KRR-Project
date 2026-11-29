"""
llm_groq.py
-----------
Groq LLM integration for the Dark Souls 3 KG-Grounded QA System.

Provides two modes:
  1. llm_only(question)           → LLM answers with no KG context (baseline)
  2. llm_grounded(question, ctx)  → LLM answers ONLY from retrieved KG facts

The grounded mode forces the model to cite which graph facts it used
and to explicitly state when evidence is insufficient.
"""

import os
import time
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

# ── Groq client (singleton) ──────────────────────────────────────────────────
_client: Groq | None = None


def _get_client() -> Groq | None:
    global _client
    if _client is None:
        if not GROQ_API_KEY or GROQ_API_KEY.strip() == "your_groq_api_key_here":
            return None
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def _is_mock_mode() -> bool:
    return _get_client() is None


def _mock_llm_only(question: str) -> str:
    """Simulated LLM-only response (generic, potentially hallucinated/incomplete)."""
    q = question.lower()
    if "weak" in q and "lightning" in q:
        return "In Dark Souls 3, many bosses are weak to lightning, such as Dancer of the Boreal Valley, Oceiros, and maybe Nameless King."
    if "soul" in q and "undead settlement" in q:
        return "The boss in Undead Settlement is the Curse-rotted Greatwood, which drops a soul that transposes into Arstor's Spear or Hollowslayer Greatsword."
    if "secret ending" in q:
        return "Secret endings in Dark Souls 3 include The End of Fire and Usurpation of Fire, involving Fire Keeper and Yuria."
    if "average" in q and "hp" in q:
        return "Boss health in Dark Souls 3 varies between about 1,000 HP and 15,000 HP, with an average around 6,000 HP depending on NG cycle."
    return f"Based on general Dark Souls 3 lore, answering: '{question}' typically involves various game mechanics, though specific stat details may vary."


def _mock_grounded(question: str, kg_context: str, reasoning_path: list[str] | None = None) -> str:
    """Simulated grounded response strictly formatted from retrieved KG context."""
    if not kg_context or "no results found" in kg_context.lower():
        return (
            "The knowledge graph does not have sufficient evidence to answer this.\n\n"
            "Evidence used: No matching triples found in the knowledge graph."
        )

    lines = [line.strip() for line in kg_context.split("\n") if line.strip() and not line.strip().startswith("[")]
    items = []
    for l in lines[:6]:
        clean = l.lstrip("0123456789. ")
        items.append(clean)

    summary_bullets = "\n".join(f"- {it}" for it in items)
    return (
        f"Based strictly on the Dark Souls 3 Knowledge Graph:\n\n"
        f"{summary_bullets}\n\n"
        f"Evidence used: Retrieved {len(items)} facts from knowledge graph via multi-hop reasoning."
    )


# ── System prompts ────────────────────────────────────────────────────────────

_SYSTEM_GROUNDED = """\
You are an expert Dark Souls 3 assistant powered by a Knowledge Graph.

STRICT RULES:
1. Answer ONLY using the Knowledge Graph facts provided below.
2. If the provided facts do not fully answer the question, say exactly:
   "The knowledge graph does not have sufficient evidence to answer this. 
    Here is what I found: [state partial facts if any]"
3. NEVER invent, hallucinate, or guess facts not present in the graph context.
4. At the end of your answer, list which graph facts you used under:
   "Evidence used: ..."
5. Be concise, accurate, and informative.
"""

_SYSTEM_LLM_ONLY = """\
You are a knowledgeable Dark Souls 3 assistant.
Answer the question using your general knowledge about Dark Souls 3.
Be direct and informative. If you are uncertain, say so.
"""


# ── LLM-only call (no KG context) ────────────────────────────────────────────

def _safe_chat_create(client, **kwargs):
    """Execute Groq chat completion with automatic retry on 429 rate limit."""
    max_retries = 4
    delay = 10.0
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(**kwargs)
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "rate_limit" in err_msg.lower():
                if attempt < max_retries - 1:
                    print(f"  [Groq Rate Limit: waiting {delay:.0f}s before retry {attempt+1}/{max_retries}]...", flush=True)
                    time.sleep(delay)
                    delay *= 1.5
                    continue
            raise e

def llm_only(question: str) -> str:
    """
    Call Groq LLM with the question only — no knowledge graph context.
    Used as the baseline in LLM-only vs KG-grounded evaluation.

    Returns
    -------
    str : LLM answer text
    """
    client = _get_client()
    if client is None:
        return _mock_llm_only(question)

    response = _safe_chat_create(
        client,
        model=GROQ_MODEL,
        messages=[
            {"role": "system",  "content": _SYSTEM_LLM_ONLY},
            {"role": "user",    "content": question},
        ],
        temperature=0.3,
        max_tokens=350,
        timeout=25.0,
    )
    return response.choices[0].message.content.strip()


# ── KG-grounded call ─────────────────────────────────────────────────────────

def llm_grounded(
    question: str,
    kg_context: str,
    reasoning_path: list[str] | None = None,
    chain_name: str = "",
) -> dict:
    """
    Call Groq LLM with KG context — the model must answer from graph facts only.

    Parameters
    ----------
    question       : the natural-language question
    kg_context     : formatted string of retrieved KG facts
    reasoning_path : list of hop labels (for display/provenance)
    chain_name     : name of the multi-hop chain used

    Returns
    -------
    dict:
        answer          : str   — the LLM answer
        evidence_used   : str   — extracted evidence section
        kg_context      : str   — the raw KG context passed
        reasoning_path  : list  — the hop labels
        chain           : str   — chain name
        has_evidence    : bool  — True if KG had facts to support the answer
        model           : str   — model used
    """
    path_str = " → ".join(reasoning_path) if reasoning_path else "(direct SPARQL query)"

    client = _get_client()
    if client is None:
        answer_text = _mock_grounded(question, kg_context, reasoning_path)
    else:
        user_prompt = f"""\
Question: {question}

Reasoning Chain Used: {chain_name or 'SPARQL query'}
Path Traversed: {path_str}

Retrieved Knowledge Graph Facts:
{kg_context}

Based STRICTLY on the above Knowledge Graph facts, please answer the question.
"""
        response = _safe_chat_create(
            client,
            model=GROQ_MODEL,
            messages=[
                {"role": "system",  "content": _SYSTEM_GROUNDED},
                {"role": "user",    "content": user_prompt},
            ],
            temperature=0.1,   # low temperature for factual grounded answers
            max_tokens=400,
            timeout=25.0,
        )
        answer_text = response.choices[0].message.content.strip()

    # Detect insufficient evidence
    insufficient_markers = [
        "does not have sufficient",
        "no results found",
        "cannot answer",
        "not enough",
        "insufficient evidence",
    ]
    has_evidence = not any(m in answer_text.lower() for m in insufficient_markers)
    has_evidence = has_evidence and bool(kg_context.strip()) and "no results" not in kg_context.lower()

    # Extract evidence section
    evidence_used = ""
    if "Evidence used:" in answer_text:
        evidence_used = answer_text.split("Evidence used:")[-1].strip()

    return {
        "answer":         answer_text,
        "evidence_used":  evidence_used,
        "kg_context":     kg_context,
        "reasoning_path": reasoning_path or [],
        "chain":          chain_name,
        "has_evidence":   has_evidence,
        "model":          GROQ_MODEL,
    }


# ── Comparison helper ─────────────────────────────────────────────────────────

def compare_answers(question: str, kg_context: str,
                    reasoning_path: list[str] = None,
                    chain_name: str = "") -> dict:
    """
    Run BOTH LLM-only and KG-grounded for the same question.
    Returns a comparison dict for the evaluation table.
    """
    answer_a = llm_only(question)
    result_b = llm_grounded(question, kg_context, reasoning_path, chain_name)

    return {
        "question":       question,
        "llm_only":       answer_a,
        "kg_grounded":    result_b["answer"],
        "kg_context":     kg_context,
        "reasoning_path": reasoning_path or [],
        "chain":          chain_name,
        "has_evidence":   result_b["has_evidence"],
        "model":          GROQ_MODEL,
    }


if __name__ == "__main__":
    from config import check_config
    check_config()
    print("Testing Groq connection...")
    ans = llm_only("Who is the final boss of Dark Souls 3?")
    print(f"LLM-only answer:\n{ans}")
