import pandas as pd
import argparse
import sys
import re
import math

# Distribution Guidelines
DISTRIBUTION_TARGETS = {
    'Short': {'range': (5, 10), 'percent': 0.05},
    'Medium': {'range': (11, 20), 'percent': 0.60},
    'Extra-Medium': {'range': (21, 30), 'percent': 0.20},
    'Long': {'range': (31, 40), 'percent': 0.10},
    'Extra-Long': {'range': (41, 55), 'percent': 0.05}
}

def clean_sentence(text):
    """
    Applies strict formatting rules:
    - No empty lines (handled by calling code skipping empty strings)
    - No whitespace errors: trimming, single space between words.
    - Quotation marks: 
      - If starts with ", must end with ".
      - If starts with " but no closing ", remove start ".
    """
    if str(text) == 'nan' or text is None:
        return ""
        
    # Whitespace cleanup
    text = text.strip()
    text = re.sub(r'\s+', ' ', text)
    
    # Quotation handling (Double quotes)
    if text.startswith('"'):
        if not text.endswith('"'):
            # Remove initial quote if not closed
            text = text[1:].strip()
    
    return text

def get_word_count(text):
    return len(text.split())

def determine_category(word_count):
    for cat, rules in DISTRIBUTION_TARGETS.items():
        min_len, max_len = rules['range']
        if min_len <= word_count <= max_len:
            return cat
    return None

def process_data(input_excel):
    print(f"Loading data from {input_excel}...")
    try:
        df = pd.read_excel(input_excel)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    if "Sentence" not in df.columns:
        print("Error: Excel must have a 'Sentence' column.")
        return

    # Categories
    buckets = {k: [] for k in DISTRIBUTION_TARGETS.keys()}
    rejected_overflow = []
    invalid_sentences = []

    print("Cleaning and categorizing sentences...")
    for idx, row in df.iterrows():
        original_text = row['Sentence']
        cleaned_text = clean_sentence(original_text)
        
        if not cleaned_text:
            invalid_sentences.append(original_text if original_text else "EMPTY_LINE")
            continue

        # Check grammar/meaning rules? (Hard to automate fully, relying on cleaned structure)
        # Check Length
        wc = get_word_count(cleaned_text)
        category = determine_category(wc)
        
        if category:
            buckets[category].append(cleaned_text)
        else:
            # Too short (<5) or too long (>55)
            invalid_sentences.append(cleaned_text)

    # Calculate optimal distribution
    # We want to maximize Total N such that for each bucket i: Count_i >= N * Percent_i
    # Therefore, max possible N for bucket i is Count_i / Percent_i
    # The constrained total N is min({Count_i / Percent_i})
    
    max_totals = []
    print("\n--- Bucket Availability ---")
    for cat, items in buckets.items():
        count = len(items)
        target_pct = DISTRIBUTION_TARGETS[cat]['percent']
        possible_total_implied = count / target_pct
        max_totals.append(possible_total_implied)
        print(f"{cat} ({target_pct*100}%): Available {count}, Max Total Implied: {int(possible_total_implied)}")
    
    # To strictly maintain percentages, we are limited by the bottleneck bucket
    optimal_total = min(max_totals)
    print(f"\nOptimal Total Dataset Size (limited by bottleneck): {int(optimal_total)}")
    
    final_accepted = []
    final_rejected = [] # Overflow from valid buckets

    print("\n--- Final Allocation ---")
    for cat, items in buckets.items():
        target_pct = DISTRIBUTION_TARGETS[cat]['percent']
        target_count = int(optimal_total * target_pct)
        
        # Take the target amount
        accepted_slice = items[:target_count]
        rejected_slice = items[target_count:]
        
        final_accepted.extend(accepted_slice)
        final_rejected.extend(rejected_slice)
        
        print(f"{cat}: Taking {len(accepted_slice)} (Target {target_count}), Rejected {len(rejected_slice)}")

    # Write Outputs
    print("\nWriting outputs...")
    
    # 1. Accepted
    with open("output_1_accepted.txt", "w", encoding="utf-8") as f:
        for sent in final_accepted:
            f.write(sent + "\n")
            
    # 2. Rejected (Valid rules but percentage overflow)
    with open("output_2_rejected.txt", "w", encoding="utf-8") as f:
        for sent in final_rejected:
            f.write(sent + "\n")
            
    # 3. Invalid (Failed rules/length)
    with open("output_3_invalid.txt", "w", encoding="utf-8") as f:
        for sent in invalid_sentences:
            f.write(str(sent) + "\n")

    print(f"\nDone! Files generated:\n - output_1_accepted.txt ({len(final_accepted)})\n - output_2_rejected.txt ({len(final_rejected)})\n - output_3_invalid.txt ({len(invalid_sentences)})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Filter Hindi sentences based on strict distribution rules.")
    parser.add_argument("--input", required=True, help="Path to validated Excel file.")
    
    args = parser.parse_args()
    
    process_data(args.input)
