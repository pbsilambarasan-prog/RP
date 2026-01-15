from owlready2 import get_ontology
import matplotlib.pyplot as plt
import pandas as pd

# Load your ontology
onto = get_ontology("nist8259.owl").load()

# Get manufacturer names (limit to 70)
manufacturers = [m for m in onto.Manufacturer.instances()]
results = []

for m in manufacturers[:70]:
    name = m.name
    # Find matching/nonmatching individuals for NIST
    nist_match_ind = onto.search(type=onto.Matching, iri="*{}_nist_matching".format(name))
    nist_nonmatch_ind = onto.search(type=onto.NonMatching, iri="*{}_nist_nonmatching".format(name))
    # Count matched/nonmatched summaries
    nist_matched = sum([len(getattr(ind, "matched_summary", [])) for ind in nist_match_ind])
    nist_nonmatched = sum([len(getattr(ind, "nonmatched_summary", [])) for ind in nist_nonmatch_ind])
    total = nist_matched + nist_nonmatched
    TP = nist_matched
    FP = 0  # Adjust if you have external ground truth
    FN = nist_nonmatched
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    compliance = TP / total * 100 if total > 0 else 0
    results.append([name, precision, recall, f1, compliance])

# Create DataFrame and plot
df = pd.DataFrame(results, columns=['Manufacturer', 'Precision', 'Recall', 'F1-score', 'Compliance %'])
df.plot(x='Manufacturer', y=['Precision', 'Recall', 'F1-score', 'Compliance %'], kind='bar', figsize=(20,8))
plt.ylabel('Score / Percentage')
plt.title('Compliance Metrics for Manufacturers')
plt.tight_layout()
plt.show()