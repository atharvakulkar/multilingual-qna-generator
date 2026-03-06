import sys
import os
from file_parser import extract_text
from qna_generator import generate_qna
from translator import translate_qnas
from excel_writer import write_qna_excel

def main():
    """
    Main flow to execute file parsing, QnA generation, translation, 
    and Excel writing processes robustly.
    """
    if len(sys.argv) != 2:
        print("Usage: python main.py <file_path>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    output_file = "QnA.xlsx"
    
    if not os.path.isfile(file_path):
        print(f"Error: File '{file_path}' does not exist.")
        sys.exit(1)
    
    try:
        print(f"Extracting text from: {file_path}")
        text = extract_text(file_path)
        
        if not text.strip():
            print("Error: Extracted text is empty.")
            sys.exit(1)
            
        print("Generating English Question-Answer pairs...")
        en_qnas = generate_qna(text)
        
        if not en_qnas:
            print("Warning: No Question-Answer pairs were generated.")
            sys.exit(1)
            
        num_qnas = len(en_qnas)
        print(f"Generated {num_qnas} pairs. Translating to Hindi...")
        hi_qnas = translate_qnas(en_qnas, target_lang="hi_IN")
        
        print("Translating to Marathi...")
        mr_qnas = translate_qnas(en_qnas, target_lang="mr_IN")
        
        print(f"Writing all output to {output_file}...")
        write_qna_excel(en_qnas, hi_qnas, mr_qnas, output_file=output_file)
        
        print(f"Success! Question-Answer generation and translation completed successfully.")
        
    except Exception as e:
        print(f"An error occurred during execution: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
