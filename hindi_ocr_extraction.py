import os
import sys
import re
import argparse
import pandas as pd
import pytesseract
from pdf2image import convert_from_path
from tqdm import tqdm

# Configure Tesseract path if necessary (e.g., for Mac/Linux it's usually in PATH)
# pytesseract.pytesseract.tesseract_cmd = r'/usr/local/bin/tesseract' 

def clean_text(text):
    """
    Basic text cleaning:
    - Replace newlines with spaces
    - Remove multiple spaces
    """
    text = text.replace('\n', ' ')
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def split_into_sentences(text):
    """
    Splits text into sentences based on Hindi and English delimiters.
    Delimiters: ।, |, ?, !, .
    """
    # Regex to split while keeping the delimiter.
    # [।?!|] matches the delimiters.
    # We allow . for English sentences if any, but primarily focus on Hindi danda (।)
    pattern = r'([।?!|])' 
    parts = re.split(pattern, text)
    
    sentences = []
    current_sent = ""
    
    for part in parts:
        if re.match(pattern, part):
            current_sent += part
            sentences.append(current_sent.strip())
            current_sent = ""
        else:
            current_sent += part
            
    if current_sent.strip():
        sentences.append(current_sent.strip())
        
    return sentences

def is_valid_hindi_sentence(sentence):
    """
    Validates if the segment is a proper Hindi sentence.
    Rules:
    - Must strictly end with a valid terminator (।, |, ?, !)
    - Must ignore "sentences" that are likely headers (too short, no verb/ending).
    - Must not be a graph label or math expression (numbers > words).
    """
    sentence = sentence.strip()
    
    # Rule 1: Must end with valid punctuation
    if not re.search(r'[।?!|]$', sentence):
        return False

    # Rule 2: Minimum length (e.g., at least 3 words to be a meaningful sentence)
    words = sentence.split()
    if len(words) < 3:
        return False
        
    # Rule 3: Check for Hindi characters. At least 50% of chars should be Hindi.
    hindi_chars = len(re.findall(r'[\u0900-\u097F]', sentence))
    total_chars = len(sentence.replace(' ', ''))
    if total_chars > 0 and (hindi_chars / total_chars) < 0.5:
        return False

    # Rule 4: Reject if it looks like a math formula or weird graph label
    # (e.g., mostly numbers or special symbols excluding punctuation)
    # Simple check: if numbers count > word count (heuristic)
    digit_count = len(re.findall(r'\d', sentence))
    if digit_count > len(words):
        return False

    return True

def process_pdf(pdf_path, output_excel):
    """
    Main processing function.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: File {pdf_path} not found.")
        return

    print(f"Converting PDF to images: {pdf_path}")
    try:
        # Convert PDF to images
        pages = convert_from_path(pdf_path)
    except Exception as e:
        print(f"Error converting PDF: {e}")
        print("Ensure 'poppler' is installed (e.g., `brew install poppler`).")
        return

    extracted_data = []

    print("Starting OCR extraction...")
    for page_num, image in enumerate(tqdm(pages), start=1):
        # OCR
        raw_text = pytesseract.image_to_string(image, lang='hin')
        
        # Clean and Split
        cleaned_text = clean_text(raw_text)
        sentences = split_into_sentences(cleaned_text)
        
        # Filter and Collect
        for sent in sentences:
            if is_valid_hindi_sentence(sent):
                extracted_data.append({
                    "Page No": page_num,
                    "Sentence": sent
                })

    # Create DataFrame
    df = pd.DataFrame(extracted_data)
    
    # Save to Excel
    print(f"Saving {len(df)} extracted sentences to {output_excel}...")
    df.to_excel(output_excel, index=False)
    print("Done!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract Hindi sentences from PDF via OCR.")
    parser.add_argument("--input", required=True, help="Path to input PDF file.")
    parser.add_argument("--output", default="extracted_hindi_sentences.xlsx", help="Path to output Excel file.")
    
    args = parser.parse_args()
    
    process_pdf(args.input, args.output)
