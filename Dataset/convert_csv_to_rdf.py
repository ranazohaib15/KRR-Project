"""
Dark Souls 3 Knowledge Graph - CSV to RDF Turtle Converter
Team Name: Soul of Cinder
Team Members:
- Rana Muhammad Zohaib (23i-0096)
- Abdur Rehman (23i-2082)

Course: AI-3001 Knowledge Representation & Reasoning (Fall 2026)
Instructor: Ms. Mehreen Javaid
"""

import os
import csv
import glob
import re

BASE_URI = "http://www.darksouls3.org/ontology#"

def format_value(prop_name, val):
    val = val.strip()
    if not val:
        return None
    # Boolean
    if val.lower() in ['true', 'false']:
        return f"{val.lower()}"
    # Float
    if re.match(r'^-?\d+\.\d+$', val):
        return f'"{val}"^^<http://www.w3.org/2001/XMLSchema#float>'
    # Integer
    if re.match(r'^-?\d+$', val):
        return f'{val}'
    # URI reference (starts with ds3: or known id)
    if any(val.startswith(p) for p in ['boss_', 'enemy_', 'npc_', 'merchant_', 'weapon_', 'armor_', 'area_', 'boss_arena_', 'bonfire_', 'quest_', 'covenant_', 'spell_', 'consumable_', 'key_', 'boss_soul_', 'damage_', 'effect_', 'category_', 'set_', 'ending_']):
        return f"ds3:{val}"
    # String literal
    clean_str = val.replace('"', '\\"')
    return f'"{clean_str}"^^<http://www.w3.org/2001/XMLSchema#string>'

def convert_all(dataset_dir=".", output_file="darksouls3_generated.ttl"):
    print(f"Reading CSV datasets from {dataset_dir}...")
    lines = [
        "@prefix ds3: <http://www.darksouls3.org/ontology#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        ""
    ]

    csv_files = glob.glob(os.path.join(dataset_dir, "*.csv"))
    triple_count = 0

    class_map = {
        'bosses': 'Boss',
        'enemies': 'Enemy',
        'npcs': 'NPC',
        'merchants': 'Merchant',
        'weapons': 'Weapon',
        'helmets': 'Helmet',
        'chestarmors': 'ChestArmor',
        'chest_armors': 'ChestArmor',
        'gauntletss': 'Gauntlets',
        'gauntlets': 'Gauntlets',
        'leggingss': 'Leggings',
        'leggings': 'Leggings',
        'armorsets': 'ArmorSet',
        'armor_sets': 'ArmorSet',
        'areas': 'Area',
        'bossarenas': 'BossArena',
        'boss_arenas': 'BossArena',
        'bonfires': 'Bonfire',
        'quests': 'Quest',
        'covenants': 'Covenant',
        'spells': 'Spell',
        'consumables': 'Consumable',
        'keyitems': 'KeyItem',
        'key_items': 'KeyItem',
        'bosssouls': 'BossSoul',
        'boss_souls': 'BossSoul',
        'damagetypes': 'DamageType',
        'damage_types': 'DamageType',
        'statuseffects': 'StatusEffect',
        'status_effects': 'StatusEffect',
        'weaponcategorys': 'WeaponCategory',
        'weapon_categories': 'WeaponCategory',
        'endings': 'Ending'
    }

    for csv_path in sorted(csv_files):
        base_name = os.path.splitext(os.path.basename(csv_path))[0].lower()
        cls_name = class_map.get(base_name)
        if not cls_name:
            continue

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                entity_id = row.get('id')
                if not entity_id:
                    continue
                subj = f"ds3:{entity_id}"
                statements = [f"a ds3:{cls_name}"]
                triple_count += 1

                for prop_name, prop_val in row.items():
                    if prop_name == 'id' or not prop_val:
                        continue
                    values = [v.strip() for v in prop_val.split(';') if v.strip()]
                    for v in values:
                        formatted = format_value(prop_name, v)
                        if formatted:
                            statements.append(f"ds3:{prop_name} {formatted}")
                            triple_count += 1

                lines.append(f"{subj} " + " ;\n    ".join(statements) + " .\n")

    with open(output_file, 'w', encoding='utf-8') as f_out:
        f_out.write("\n".join(lines))

    print(f"Conversion complete! Generated {triple_count} triples into {output_file}")

if __name__ == "__main__":
    convert_all()
