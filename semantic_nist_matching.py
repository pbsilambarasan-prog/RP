"""
Extract the semantic meaning of object properties, domain and range from the owl file and compare it with the policy sentence from the csv files in the company list folder for each company.
Example : "Organizations" "address" "IoT device"
This example can be described as "Organizations address IoT devices by implementing robust management frameworks that ensure secure connectivity, real-time monitoring, and seamless integration across their digital infrastructure."
1. object properties: organizations (domain) address (object properties) IoT device (ranges)
2. policy sentence: How do we use PII?

Output : add the matching policy sentence to object properties of corresponding company instance under the nist class in owl file. create a column in the csv file to matching_Status and "Yes" for matching and "no" for no match. add the non matching policy sentence into Non-Matching class under the corresponding company instance. create the name of the instance to distinguish between the matching and non-matching.

context:{context}
Here both policy sentence and object properties relates to the organization handling its matters. This matter concerns about the personal information stored by the company.
"""

import csv
from sentence_transformers import SentenceTransformer, util
import os
import glob
import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
import shutil
nltk.download('stopwords')
# --- Force clean punkt download ---
punkt_path = os.path.join(nltk.data.find('corpora/stopwords').path.split('stopwords')[0], 'tokenizers', 'punkt')
try:
    shutil.rmtree(punkt_path)
except Exception:
    pass
nltk.download('punkt')  # Ensure punkt is available for sentence tokenization
stop_words = set(stopwords.words('english'))
from concurrent.futures import ThreadPoolExecutor, as_completed
from owlready2 import get_ontology, Thing, DataProperty, ObjectProperty, destroy_entity

# --- CSV fallback reader for company files ---
def read_company_csv_fallback(path):
    for enc in ('utf-8', 'utf-8-sig', 'latin1'):
        try:
            with open(path, encoding=enc) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError(f"Could not decode {path} with utf-8, utf-8-sig, or latin1.")

# --- Load NIST and PLAW policylist summaries ---
def read_csv_fallback(path, field1, field2):
    for enc in ('utf-8', 'utf-8-sig', 'latin1'):
        try:
            with open(path, newline='', encoding=enc) as csvfile:
                reader = csv.DictReader(csvfile)
                result = {}
                for row in reader:
                    cls_name = row.get(field1, '').strip()
                    summary = row.get(field2, '').strip()
                    if cls_name and summary:
                        result[cls_name] = summary
                return result
        except UnicodeDecodeError:
            continue
    return {}

NIST_POLICY_CSV = os.path.join(os.path.dirname(__file__), "NIST_Policylist.csv")
PLAW_POLICY_CSV = os.path.join(os.path.dirname(__file__), "PLAW_Policylist.csv")
nist_map = read_csv_fallback(NIST_POLICY_CSV, 'Class', 'Summary') if os.path.exists(NIST_POLICY_CSV) else {}
plaw_map = read_csv_fallback(PLAW_POLICY_CSV, 'Class', 'Sumary') if os.path.exists(PLAW_POLICY_CSV) else {}

# Load SBERT model
model = SentenceTransformer('all-MiniLM-L6-v2')
# Load or create ontology
owl_path = "nist8259.owl"
if os.path.exists(owl_path):
    onto = get_ontology(f"file://{os.path.abspath(owl_path)}").load()
else:
    onto = get_ontology("http://example.org/onto.owl")

# Always define Comparison, Matching, NonMatching, and data properties in the ontology
with onto:
    if 'Comparison' not in onto.classes():
        class Comparison(Thing):
            namespace = onto
    # Remove any Matching class not under Comparison (cleanup)
    if 'Matching' in onto.classes():
        for cls in list(onto.classes()):
            if cls.name == 'Matching' and not (cls.is_a and onto.Comparison in cls.is_a):
                print(f"Deleting Matching class not under Comparison: {cls}")
                destroy_entity(cls)
    if 'Matching' not in onto.classes():
        class Matching(onto.Comparison):
            namespace = onto
    if 'NonMatching' not in onto.classes():
        class NonMatching(onto.Comparison):
            namespace = onto
    # Data properties for Matching
    # REMOVE: matched_class, matched_summary
    # Data properties for NonMatching (ensure these exist)
    # REMOVE: nonmatched_class, nonmatched_summary

# Parse NIST rules
owl_classes = [cls for cls in onto.classes() if cls.name not in ['Matching', 'NIST'] and not issubclass(cls, onto.Matching)]

import concurrent.futures
def process_company_file(csv_file, idx, total, tracker_path, nist_map, plaw_map, stop_words, model, onto):
    company_base = os.path.splitext(os.path.basename(csv_file))[0]
    print(f"\nProcessing file {idx}/{total}: {csv_file}")
    # Replace direct file open with fallback reader
    reader = read_company_csv_fallback(csv_file)
    filtered_rows = []
    for row in reader:
        # Do not modify or strip policy_sentence, just check for presence
        policy_sentence = row.get("policy_sentence", None)
        if not policy_sentence or re.fullmatch(r"\d+\.?", str(policy_sentence)):
            continue
        filtered_rows.append(row)
    output_rows = []
    # Determine if status columns already exist
    existing_fieldnames = list(reader[0].keys()) if reader else []
    has_nist_col = "NIST_Matching_Status" in existing_fieldnames
    has_plaw_col = "PLAW_Matching_Status" in existing_fieldnames
    nist_matched_classes = set()
    plaw_matched_classes = set()
    # Precompute NIST/PLAW summary embeddings
    nist_classes = list(nist_map.keys())
    nist_summaries = [nist_map[c] for c in nist_classes]
    # --- Split NIST summaries into sentences for semantic comparison (regex-based) ---
    def regex_sent_tokenize(text):
        # Split on period, exclamation, or question mark followed by space or end of string
        return [s.strip() for s in re.split(r'(?<=[.!?]) +', text) if s.strip()]
    nist_summary_sentences = [regex_sent_tokenize(summary) for summary in nist_summaries]
    # Build a list of (class_idx, sentence, class_name, full_summary) for all sentences
    nist_sentences_info = []
    for class_idx, (class_name, summary) in enumerate(zip(nist_classes, nist_summaries)):
        for sent in nist_summary_sentences[class_idx]:
            nist_sentences_info.append((class_idx, sent, class_name, summary))
    nist_sentences_texts = [info[1] for info in nist_sentences_info]
    nist_sentences_embs = model.encode(nist_sentences_texts, convert_to_tensor=True, normalize_embeddings=True)
    plaw_classes = list(plaw_map.keys())
    plaw_summaries = [plaw_map[c] for c in plaw_classes]
    # --- Split PLAW summaries into sentences for semantic comparison (regex-based) ---
    plaw_summary_sentences = [regex_sent_tokenize(summary) for summary in plaw_summaries]
    # Build a list of (class_idx, sentence, class_name, full_summary) for all sentences
    plaw_sentences_info = []
    for class_idx, (class_name, summary) in enumerate(zip(plaw_classes, plaw_summaries)):
        for sent in plaw_summary_sentences[class_idx]:
            plaw_sentences_info.append((class_idx, sent, class_name, summary))
    plaw_sentences_texts = [info[1] for info in plaw_sentences_info]
    plaw_sentences_embs = model.encode(plaw_sentences_texts, convert_to_tensor=True, normalize_embeddings=True)

    # --- Clear properties ONCE per instance before processing sentences, only if company is pending in tracker ---
    company = None
    if filtered_rows:
        company = filtered_rows[0].get("company_name", "").strip()
    clear_properties = True
    if company and os.path.exists(tracker_path):
        tracker_df = pd.read_csv(tracker_path)
        status = tracker_df.loc[tracker_df["company"] == company, "status"].values
        if len(status) > 0 and status[0] == "done":
            clear_properties = False
    if company and clear_properties:
        # Clear both NIST and PLAW matching and nonmatching instances
        nist_match_inst_name = f"{company}_nist_matching"
        nist_nonmatch_inst_name = f"{company}_nist_nonmatching"
        nist_match_inst = onto.search_one(type=onto.Matching, name=nist_match_inst_name)
        if not nist_match_inst:
            nist_match_inst = onto.Matching(nist_match_inst_name)
        nist_nonmatch_inst = onto.search_one(type=onto.NonMatching, name=nist_nonmatch_inst_name)
        if not nist_nonmatch_inst:
            nist_nonmatch_inst = onto.NonMatching(nist_nonmatch_inst_name)
        nist_match_inst.matched_summary = []
        nist_nonmatch_inst.nonmatched_summary = []
        plaw_match_inst_name = f"{company}_plaw_matching"
        plaw_nonmatch_inst_name = f"{company}_plaw_nonmatching"
        plaw_match_inst = onto.search_one(type=onto.Matching, name=plaw_match_inst_name)
        if not plaw_match_inst:
            plaw_match_inst = onto.Matching(plaw_match_inst_name)
        plaw_nonmatch_inst = onto.search_one(type=onto.NonMatching, name=plaw_nonmatch_inst_name)
        if not plaw_nonmatch_inst:
            plaw_nonmatch_inst = onto.NonMatching(plaw_nonmatch_inst_name)
        plaw_match_inst.matched_summary = []
        plaw_nonmatch_inst.nonmatched_summary = []

    for row in filtered_rows:
        company = row.get("company_name", "").strip()
        policy_sentence = row.get("policy_sentence", None)
        if not company or not policy_sentence:
            continue
        policy_for_match = str(policy_sentence)
        if not policy_for_match.strip():
            continue
        policy_emb = model.encode(policy_for_match, convert_to_tensor=True, normalize_embeddings=True)

        # --- NIST semantic matching (sentence-level, all classes) ---
        nist_sims = util.cos_sim(policy_emb, nist_sentences_embs).cpu().numpy().flatten()
        best_sent_idx = nist_sims.argmax()
        best_sent_score = nist_sims[best_sent_idx]
        best_class_idx, best_sentence, nist_best_class, nist_best_summary = nist_sentences_info[best_sent_idx]
        nist_match_found = best_sent_score >= 0.5
        nist_match_inst_name = f"{company}_nist_matching"
        nist_nonmatch_inst_name = f"{company}_nist_nonmatching"
        nist_match_inst = onto.search_one(type=onto.Matching, name=nist_match_inst_name)
        if not nist_match_inst:
            nist_match_inst = onto.Matching(nist_match_inst_name)
        nist_nonmatch_inst = onto.search_one(type=onto.NonMatching, name=nist_nonmatch_inst_name)
        if not nist_nonmatch_inst:
            nist_nonmatch_inst = onto.NonMatching(nist_nonmatch_inst_name)
        nist_class_summary = f"{nist_best_class} - {nist_best_summary}"
        if nist_match_found:
            if nist_class_summary and nist_class_summary not in nist_match_inst.matched_summary:
                nist_match_inst.matched_summary.append(nist_class_summary)
                nist_matched_classes.add(nist_class_summary)
            nist_status = nist_best_class
        else:
            nist_status = "none"
        # --- PLAW semantic matching (sentence-level, all classes) ---
        plaw_sims = util.cos_sim(policy_emb, plaw_sentences_embs).cpu().numpy().flatten()
        plaw_best_sent_idx = plaw_sims.argmax()
        plaw_best_sent_score = plaw_sims[plaw_best_sent_idx]
        plaw_best_class_idx, plaw_best_sentence, plaw_best_class, plaw_best_summary = plaw_sentences_info[plaw_best_sent_idx]
        plaw_match_found = plaw_best_sent_score >= 0.5
        plaw_match_inst_name = f"{company}_plaw_matching"
        plaw_nonmatch_inst_name = f"{company}_plaw_nonmatching"
        plaw_match_inst = onto.search_one(type=onto.Matching, name=plaw_match_inst_name)
        if not plaw_match_inst:
            plaw_match_inst = onto.Matching(plaw_match_inst_name)
        plaw_nonmatch_inst = onto.search_one(type=onto.NonMatching, name=plaw_nonmatch_inst_name)
        if not plaw_nonmatch_inst:
            plaw_nonmatch_inst = onto.NonMatching(plaw_nonmatch_inst_name)
        plaw_class_summary = f"{plaw_best_class} - {plaw_best_summary}"
        if plaw_match_found:
            if plaw_class_summary and plaw_class_summary not in plaw_match_inst.matched_summary:
                plaw_match_inst.matched_summary.append(plaw_class_summary)
                plaw_matched_classes.add(plaw_class_summary)
            plaw_status = plaw_best_class
        else:
            plaw_status = "none"
        # Build output row: do not modify policy_sentence, just add status columns
        output_row = dict(row)
        # Update or add status columns as needed
        if has_nist_col:
            output_row["NIST_Matching_Status"] = nist_status
        else:
            output_row["NIST_Matching_Status"] = nist_status
        if has_plaw_col:
            output_row["PLAW_Matching_Status"] = plaw_status
        else:
            output_row["PLAW_Matching_Status"] = plaw_status
        output_rows.append(output_row)
    # --- After all sentences, add all unmatched class-summaries to nonmatching instance ---
    nist_nonmatch_inst.nonmatched_summary = []
    for nist_class, nist_summary in zip(nist_classes, nist_summaries):
        nist_class_summary = f"{nist_class} - {nist_summary}"
        if nist_class_summary not in nist_matched_classes:
            nist_nonmatch_inst.nonmatched_summary.append(nist_class_summary)
    plaw_nonmatch_inst.nonmatched_summary = []
    for plaw_class, plaw_summary in zip(plaw_classes, plaw_summaries):
        plaw_class_summary = f"{plaw_class} - {plaw_summary}"
        if plaw_class_summary not in plaw_matched_classes:
            plaw_nonmatch_inst.nonmatched_summary.append(plaw_class_summary)
    # Write updated CSV, updating columns if they exist, or adding if not
    if reader:
        fieldnames = list(reader[0].keys())
        if not has_nist_col:
            fieldnames.append("NIST_Matching_Status")
        if not has_plaw_col:
            fieldnames.append("PLAW_Matching_Status")
    else:
        fieldnames = ["NIST_Matching_Status", "PLAW_Matching_Status"]
    with open(csv_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)
    # Return company_base for tracker update in main thread
    print(f"Processed {company_base} ({idx}/{total}).")
    return company_base

# --- Parallel processing of company files ---
if __name__ == "__main__":
    # --- Remove duplicate columns in all company files after processing ---
    import collections
    def remove_duplicate_columns_from_csv(csv_path):
        # Try multiple encodings for reading
        for enc in ('utf-8', 'utf-8-sig', 'latin1'):
            try:
                with open(csv_path, 'r', encoding=enc) as f:
                    reader = list(csv.reader(f))
                break
            except UnicodeDecodeError:
                continue
        else:
            print(f"Could not decode {csv_path} with utf-8, utf-8-sig, or latin1.")
            return
        if not reader:
            return
        header = reader[0]
        # Only keep the first occurrence of each column name
        seen = set()
        new_header = []
        col_indices = []
        for idx, col in enumerate(header):
            if col not in seen:
                seen.add(col)
                new_header.append(col)
                col_indices.append(idx)
        # Filter each row to only keep the first occurrence columns
        new_rows = [new_header]
        for row in reader[1:]:
            new_row = [row[i] for i in col_indices if i < len(row)]
            new_rows.append(new_row)
        # Always write as utf-8
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(new_rows)

    # Remove duplicate columns from all company files in company_list
    for csv_path in glob.glob(os.path.join('company_list', '*.csv')):
        remove_duplicate_columns_from_csv(csv_path)
    # Gather all company files
    company_files = glob.glob(os.path.join("company_list", "*.csv"))
    # Use a tracker file in the project root (create if not exists)
    tracker_path = os.path.join(os.path.dirname(__file__), "company_processing_status.csv")
    if not os.path.exists(tracker_path):
        tracker_df = pd.DataFrame({"company": [os.path.splitext(os.path.basename(f))[0] for f in company_files], "status": ["pending"]*len(company_files)})
        tracker_df.to_csv(tracker_path, index=False)
    else:
        tracker_df = pd.read_csv(tracker_path)
        # Add any new companies to tracker
        known = set(tracker_df["company"])
        new_companies = [os.path.splitext(os.path.basename(f))[0] for f in company_files if os.path.splitext(os.path.basename(f))[0] not in known]
        if new_companies:
            new_df = pd.DataFrame({"company": new_companies, "status": ["pending"]*len(new_companies)})
            tracker_df = pd.concat([tracker_df, new_df], ignore_index=True)
            tracker_df.to_csv(tracker_path, index=False)

    # Build a mapping from company name to file path
    company_file_map = {os.path.splitext(os.path.basename(f))[0]: f for f in company_files}
    # Process up to 50 pending files in tracker order
    pending_companies = [row["company"] for _, row in tracker_df.iterrows() if row["status"] != "done" and row["company"] in company_file_map]
    if not pending_companies:
        print("All company files already processed.")
    else:
        to_process = pending_companies[:50]
        total = len(to_process)
        for idx, company in enumerate(to_process, 1):
            csv_file = company_file_map[company]
            company_base = process_company_file(csv_file, idx, total, tracker_path, nist_map, plaw_map, stop_words, model, onto)
            # Update tracker status to 'done' for this company after processing
            tracker_df = pd.read_csv(tracker_path)
            tracker_df.loc[tracker_df["company"] == company_base, "status"] = "done"
            tracker_df.to_csv(tracker_path, index=False)
            print(f"Updated tracker for company: {company_base}")
            # Save ontology after each file
            onto.save(file="nist8259.owl", format="rdfxml")



# After processing all CSVs, ensure any Matching class not under Comparison is deleted
with onto:

    # Remove all separate matched_class, matched_summary, nonmatched_class, nonmatched_summary properties from instances
    for inst in list(onto.individuals()):
        if hasattr(inst, 'matched_class'):
            del inst.matched_class
        if hasattr(inst, 'matched_summary'):
            del inst.matched_summary
        if hasattr(inst, 'nonmatched_class'):
            del inst.nonmatched_class
        if hasattr(inst, 'nonmatched_summary'):
            del inst.nonmatched_summary
        # Also remove from NonMatching instances if present
        if inst.is_a and onto.NonMatching in inst.is_a:
            if hasattr(inst, 'nonmatched_class'):
                del inst.nonmatched_class
            if hasattr(inst, 'nonmatched_summary'):
                del inst.nonmatched_summary

    # Remove all company instances with names ending in '_nist' or '_NIST' but not ending with '_nist_matching', '_nist_nonmatching', '_NIST_matching', or '_NIST_nonmatching'
    for inst in list(onto.individuals()):
        name = inst.name
        lname = name.lower()
        if (lname.endswith('_nist') or name.endswith('_NIST')) and not (lname.endswith('_nist_matching') or lname.endswith('_nist_nonmatching') or name.endswith('_NIST_matching') or name.endswith('_NIST_nonmatching')):
            print(f"Removing legacy or incorrect instance: {inst.name}")
            destroy_entity(inst)

    # Remove all company instances with names ending in '_NonMatching' (case-sensitive)
    for inst in list(onto.individuals()):
        if inst.name.endswith('_NonMatching'):
            print(f"Removing instance ending with _NonMatching: {inst.name}")
            destroy_entity(inst)

    # Remove all company instances with names ending in '_plaw' (case-sensitive)
    for inst in list(onto.individuals()):
        if inst.name.endswith('_plaw'):
            print(f"Removing instance ending with _plaw: {inst.name}")
            destroy_entity(inst)

    if 'Matching' in onto.classes():
        for cls in list(onto.classes()):
            if cls.name == 'Matching' and not (cls.is_a and onto.Comparison in cls.is_a):
                print(f"Deleting Matching class not under Comparison (post-check): {cls}")
                destroy_entity(cls)

    onto.save(file="nist8259.owl", format="rdfxml")
    print("Semantic NIST matching complete for all processed files. Ontology updated.")
