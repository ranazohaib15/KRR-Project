# Knowledge Graph Visualization & Architecture

## 1. Included Visualization Assets
- `T_Box_UML_Diagram.png`: UML diagram illustrating the conceptual ontology (classes, hierarchies, object properties, and schema constraints).
- `A_Box_UML_Diagram.png`: UML diagram illustrating representative instance data connections (Bosses, Areas, Items, Quests).
- `Protege_Class_Hierarchy.png`: Protégé active ontology screenshot showing the verified class taxonomy.
- `GraphDB_Knowledge_Graph_Visual.png`: Visual graph rendering in GraphDB showing dense clusters of entities and relationships.
- `ABox_TTL_Screenshots/`: Screenshots showing the formatted Turtle statements and data structures.

## 2. Graph Topology & Patterns Observed
1. **Hub Entities:**
   Bosses and Areas act as central structural hubs in the knowledge graph. A single Boss node connects to an Arena, multiple Item drops, Boss Souls, Damage Weaknesses, and Resistances.
2. **Progression Backbone:**
   The `succeedsArea` transitive chain forms a clear linear-backbone graph topology with branching subgraphs representing optional and DLC areas (e.g. *Archdragon Peak*, *Painted World of Ariandel*, *The Ringed City*).
3. **Bipartite Quest Connections:**
   NPC nodes and Quest nodes form bipartite relations that tie together disparate areas, keys, and game endings, enabling multi-hop pathfinding.
