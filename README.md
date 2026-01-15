# Hindi Data Collection & Processing Pipeline

This repository hosts a set of automation tools designed to extract, clean, and curate Hindi monolingual text data from PDF documents. The pipeline ensures high-quality data collection by applying strict OCR extraction rules and balancing the dataset according to specific sentence-length distributions.

## 📂 Project Structure

- **`hindi_ocr_extraction.py`**: The core extraction engine. It converts PDF documents into images, performs OCR using Tesseract, splits text into sentences, and applies initial quality filters (e.g., Hindi character ratio, minimum length).
- **`hindi_data_filtering.py`**: The curation and filtering tool. It takes the raw extracted sentences and categorizes them into length-based buckets (e.g., Medium, Long) to enforce a strict percentage distribution for the final dataset.
- **`create_test_data.py`**: A utility script to generate synthetic test data. It creates a dummy Excel file with sentences of varying lengths and invalid formats to test the filtering logic.

## 🚀 Key Features

*   **PDF OCR with Tesseract**: Automated conversion of multi-page PDFs to Hindi text.
*   **Intelligent Sentence Splitting**: Handles specific Hindi delimiters (poorna viram `।`).
*   **Quality Gates**: Filters out math formulas, graph labels, and incomplete sentences.
*   **Distribution Balancing**: Ensures the final dataset meets precise statistical requirements (e.g., 60% Medium length, 10% Long).

## 🛠️ Prerequisites

### System Dependencies
You must have the following installed on your system:
*   **Python 3.8+**
*   **Tesseract OCR**: The engine required for text recognition.
    *   *Mac*: `brew install tesseract`
    *   *Linux*: `sudo apt-get install tesseract-ocr tesseract-ocr-hin`
*   **Poppler**: Required for converting PDFs to images.
    *   *Mac*: `brew install poppler`
    *   *Linux*: `sudo apt-get install poppler-utils`

### Python Libraries
Install the required Python packages:

```bash
pip install pandas openpyxl pytesseract pdf2image tqdm
```

## 📖 Usage

### 1. Extracting Text from PDFs
Run the extraction script on a target PDF file. This will generate an Excel file containing raw valid sentences.

```bash
python hindi_ocr_extraction.py --input "path/to/document.pdf" --output "extracted_data.xlsx"
```

### 2. Filtering and Curating Data
Feed the extracted Excel file into the filtering script to generate the final balanced dataset.

```bash
python hindi_data_filtering.py --input "extracted_data.xlsx"
```
**Output Files:**
*   `output_1_accepted.txt`: The final clean dataset ready for use.
*   `output_2_rejected.txt`: Valid sentences that were trimmed to fit distribution quotas.
*   `output_3_invalid.txt`: Sentences rejected due to formatting errors or length rules.

### 3. Testing the Pipeline
You can generate a test Excel file to verify the filtering logic without running OCR.

```bash
python create_test_data.py
python hindi_data_filtering.py --input "test_input.xlsx"
```

## 📊 Distribution Rules

The filtering script enforces the following distribution for the final dataset:
- **Short (5-10 words)**: 5%
- **Medium (11-20 words)**: 60%
- **Extra-Medium (21-30 words)**: 20%
- **Long (31-40 words)**: 10%
- **Extra-Long (41-55 words)**: 5%
