from owlready2 import get_ontology
onto = get_ontology('nist8259.owl').load()
NIST_class = onto.search_one(iri='*NIST')
nist_instances = list(NIST_class.instances()) if NIST_class else []
for inst in nist_instances[:20]:
    print(f'Instance: {inst.name}')
    print(f'Policy sentences: {getattr(inst, 'policy_sentence', None)}')
