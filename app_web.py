from flask import Flask, render_template, jsonify, request
import re
import os
import csv
from owlready2 import get_ontology
import os

app = Flask(__name__, template_folder="templates")

# Load ontology
ONTO_PATH = os.path.join(os.path.dirname(__file__), "nist8259.owl")
onto = get_ontology(f"file://{ONTO_PATH}").load()

# Load class comments CSV (optional). Format: class_name,comment
COMMENTS_CSV = os.path.join(os.path.dirname(__file__), "class_comments.csv")
comments_map = {}
if os.path.exists(COMMENTS_CSV):
    try:
        with open(COMMENTS_CSV, newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if not row:
                    continue
                cls_name = row[0].strip()
                comment = row[1].strip() if len(row) > 1 else ''
                if cls_name:
                    comments_map[cls_name] = comment
    except Exception:
        comments_map = {}

# Helper to get all Manufacturer individuals
def get_manufacturers():
    return [ind for ind in onto.individuals() if ind.is_a and hasattr(ind.is_a[0], "name") and ind.is_a[0].name == "Manufacturer"]

def get_policy_results(company_name, regulation):
    # Always search for individuals with companyname_NIST_ or companyname_PLAW_ prefix in the IRI
    reg = regulation.lower() if regulation else "nist"
    match_pattern = f"{company_name}_{reg}_matching"
    nonmatch_pattern = f"{company_name}_{reg}_nonmatching"

    # Find all Matching and NonMatching individuals for this company and regulation
    matching_inds = [ind for ind in onto.individuals() if ind.is_a and any(cls.name == "Matching" for cls in ind.is_a) and ind.name == match_pattern]
    nonmatching_inds = [ind for ind in onto.individuals() if ind.is_a and any(cls.name == "NonMatching" for cls in ind.is_a) and ind.name == nonmatch_pattern]

    matched_summaries = []
    nonmatched_summaries = []
    for ind in matching_inds:
        if hasattr(ind, 'matched_summary'):
            matched_summaries.extend(list(ind.matched_summary))
    for ind in nonmatching_inds:
        if hasattr(ind, 'nonmatched_summary'):
            nonmatched_summaries.extend(list(ind.nonmatched_summary))

    # Calculate compliance percentage
    total = len(matched_summaries) + len(nonmatched_summaries)
    compliance = (len(matched_summaries) / total * 100) if total > 0 else 0

    return {
        "matched_summary": matched_summaries,
        "nonmatched_summary": nonmatched_summaries,
        "compliance_percentage": round(compliance, 2)
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/companies")
def api_companies():
    companies = [ind.name for ind in get_manufacturers()]
    return jsonify(companies)


# Endpoint for regulation list
@app.route("/api/regulations")
def api_regulations():
    return jsonify(["NIST", "PLAW"])

@app.route("/api/policy_result")
def api_policy_result():
    company = request.args.get("company", "")
    regulation = request.args.get("regulation", "NIST")
    if not company:
        return jsonify({"matching": "", "non_matching": ""})
    result = get_policy_results(company, regulation)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
