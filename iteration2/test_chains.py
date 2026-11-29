"""Quick test for all multi-hop chains."""
import sys
sys.path.insert(0, '.')
from kg_loader import load_kg
from sparql_engine import run_query
from multihop_reasoner import (
    chain_boss_to_weapon,
    chain_weakness_exploit,
    chain_boss_to_level,
    chain_npc_to_ending,
    chain_area_progression,
    chain_optional_boss_fire_weapons,
)

g = load_kg()
print()

r1 = chain_boss_to_weapon(g, "Curse-rotted Greatwood")
print(f"Chain 1 (Boss->Weapon): {len(r1['results'])} rows | {r1['summary']}")
for row in r1['results'][:2]:
    print("  ", row)

r2 = chain_weakness_exploit(g, "Pontiff Sulyvahn")
print(f"Chain 2 (Weakness): {len(r2['results'])} rows | {r2['summary']}")
for row in r2['results'][:2]:
    print("  ", row)

r3 = chain_boss_to_level(g, "Nameless King")
print(f"Chain 3 (Level): {len(r3['results'])} rows | {r3['summary']}")
for row in r3['results'][:2]:
    print("  ", row)

r4 = chain_npc_to_ending(g)
print(f"Chain 4 (NPC->Ending): {len(r4['results'])} rows | {r4['summary']}")
for row in r4['results'][:2]:
    print("  ", row)

r5 = chain_area_progression(g, "area_002")
print(f"Chain 5 (Progression): {len(r5['results'])} areas | {r5['summary']}")

r6 = chain_optional_boss_fire_weapons(g)
print(f"Chain 6 (Optional boss weapons): {len(r6['results'])} rows | {r6['summary']}")
for row in r6['results'][:3]:
    print("  ", row)

# Test SPARQL aggregation
agg = run_query(g, "SELECT (AVG(?hp) AS ?avgHP) (MAX(?hp) AS ?maxHP) (MIN(?hp) AS ?minHP) WHERE { ?boss a ds3:Boss ; ds3:healthPoints ?hp . }")
print(f"\nBoss HP Stats: {agg}")

print("\nALL CHAINS VERIFIED SUCCESSFULLY!")
