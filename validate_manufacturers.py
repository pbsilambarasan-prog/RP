from owlready2 import get_ontology

onto = get_ontology("nist8259.owl").load()

print("Manufacturer Individuals and Policy Descriptions from nist8259.owl:")
for mfg in onto.Manufacturer.instances():
    print(f"Manufacturer: {mfg.name}")
    desc = getattr(mfg, 'policy_description', None)
    if desc:
        print(f"  Policy Description: {desc[0][:120]}{'...' if len(desc[0]) > 120 else ''}")
    else:
        print("  Policy Description: None")
