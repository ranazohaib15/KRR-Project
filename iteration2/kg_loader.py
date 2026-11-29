"""
kg_loader.py
------------
Loads the Dark Souls 3 OWL ontology + RDF data into a single RDFLib graph.
Both TTL files are merged so SPARQL queries work across schema + instances.
"""

from rdflib import ConjunctiveGraph, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
from config import ONTOLOGY_PATH, DATA_PATH, DS3_PREFIX

DS3 = Namespace(DS3_PREFIX)


def load_kg() -> ConjunctiveGraph:
    """
    Parse ontologywithIndividuals.ttl and darksouls3_dataa.ttl into one graph.

    Returns
    -------
    ConjunctiveGraph
        Merged knowledge graph ready for SPARQL queries.
    """
    print("Loading knowledge graph ...")
    g = ConjunctiveGraph()

    # Load ontology (T-Box: classes, properties, restrictions)
    g.parse(str(ONTOLOGY_PATH), format="turtle")
    print(f"  ✓ Ontology loaded   ({ONTOLOGY_PATH.name})")

    # Load instance data (A-Box: individuals)
    # darksouls3_dataa.ttl uses owl:sameAs but doesn't declare the owl: prefix.
    # We prepend it at load time so parsing succeeds without modifying the original file.
    _OWL_PREFIX_HEADER = (
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
    )
    raw_data = DATA_PATH.read_text(encoding="utf-8")
    patched_data = _OWL_PREFIX_HEADER + raw_data
    g.parse(data=patched_data, format="turtle")
    print(f"  ✓ Instance data loaded ({DATA_PATH.name})")

    triple_count = len(g)
    print(f"  ✓ Total triples in graph: {triple_count:,}")
    return g


def get_namespace(graph: ConjunctiveGraph) -> Namespace:
    """Return the ds3 namespace bound to the given graph."""
    graph.bind("ds3", DS3)
    return DS3


if __name__ == "__main__":
    g = load_kg()
    print("\nSample — first 5 areas:")
    q = """
    PREFIX ds3: <http://www.darksouls3.org/ontology#>
    SELECT ?area ?name WHERE {
        ?area a ds3:Area ; ds3:areaName ?name .
    } LIMIT 5
    """
    for row in g.query(q):
        print(f"  {row.area.split('#')[-1]}  →  {row.name}")
