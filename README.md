# Multilingual Question-Answer Generation System

Developed by **Shubhangi Isankar**

## Project Overview

The Multilingual Question-Answer Generation System is a robust Python-based pipeline that automatically extracts text from various document formats, generates fact-based Question-Answer pairs using Advanced Natural Language Processing (NLP), and translates the results into multiple languages. Finally, it exports the generated English, Hindi, and Marathi QnA pairs into a clean, structured Excel file.

## Features

- **Document Parsing**: Seamlessly extract text from `.pdf`, `.docx`, and `.txt` files.
- **Automated QnA Generation**: Uses `google/flan-t5-large` to generate contextually relevant, factual Question-Answer pairs.
- **Automated Translation**: Uses `facebook/mbart-large-50-many-to-many-mmt` to perfectly translate the generated pairs into Hindi and Marathi.
- **Excel Export**: Organizes all generated QnAs into a three-sheet `QnA.xlsx` file with clean formatting.
- **Streamlit Interface**: Features an easy-to-use web UI to upload files and download the resultant Excel file in a single click.

## System Architecture

Document → Text Extraction → QnA Generation → Translation → Excel Output

1. **Input**: A document is uploaded via the UI or passed via the CLI.
2. **Extraction (`file_parser.py`)**: The text content is extracted based on its extension.
3. **Generation (`qna_generator.py`)**: The text is chunked and passed through the `flan-t5` model to extract Q&A pairs while preventing repetitions.
4. **Translation (`translator.py`)**: The english pairs are batched and translated into Hindi and Marathi using `mBART`.
5. **Output (`excel_writer.py`)**: Everything is packaged into a cleanly formatted `QnA.xlsx` spreadsheet using Pandas.

## Project Structure

```
multilingual_qna/
│
├── app.py                 # Streamlit User Interface
├── main.py                # Command Line pipeline execution
├── file_parser.py         # Document parsing and text extraction module
├── qna_generator.py       # T5 model generation logic
├── translator.py          # mBART translation logic
├── excel_writer.py        # Pandas Excel formatting module
├── requirements.txt       # Project dependencies
```

## Technologies Used

- **Python 3**
- **Streamlit (UI)**
- **HuggingFace Transformers**
- **PyTorch**
- `google/flan-t5-large` (for QnA generation)
- `facebook/mbart-large-50-many-to-many-mmt` (for translation)
- **pdfplumber**, **python-docx** (for parsing)
- **pandas**, **openpyxl** (for Excel formatting)
- **nltk** (for sentence tokenization)

## Installation Guide

1. Clone or download this repository.
2. Create and activate a Virtual Environment:
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Ensure you have PyTorch configured for CUDA if you wish to utilize GPU acceleration).*

## Model Information (First Run)

When you run the application for the very first time, the HuggingFace `transformers` library will automatically download the required model weights (`flan-t5-large` and `mbart-large-50`). These downloads total a few gigabytes. Ensure you have a stable internet connection for the first execution.

## Step-by-Step Instructions to Run the Application (CLI)

To process a file directly from your terminal securely without the UI:
```bash
python main.py path/to/your/document.pdf
```
*Supported formats: `.pdf`, `.docx`, `.txt`*

## Running the Streamlit UI

To run the interactive web interface, ensure your virtual environment is activated and execute:
```bash
python -m streamlit run app.py
```
This will open the user-friendly interface in your default web browser where you can drag-and-drop files.
#alternate option
.\venv\Scripts\streamlit run app.py


## Example Workflow

1. You upload `chapter_1.pdf` through the Streamlit interface.
2. The UI displays "Generating QnA... Please wait".
3. The system processes the text and extracts 15 distinct QnA pairs in English.
4. The system translates those 15 pairs into Hindi and Marathi.
5. The system saves everything to `QnA.xlsx`.
6. You click the "Download QnA Setup" button to retrieve your spreadsheet.

## Output Format

The output is a single Excel file (`QnA.xlsx`) with exactly three separate sheets:
- `English`
- `Hindi`
- `Marathi`

Each sheet contains exactly two columns:
- `Questions`
- `Answers`

## Future Improvements

- Support for more input formats like `.csv` or `.rtf`.
- Allow the user to select specific language targets dynamically.
- Implement fine-tuned LLMs specifically for domain-specific contexts (e.g. Legal or Medical QnA).

## Credits
Developed and Maintained by Shubhangi Isankar.
