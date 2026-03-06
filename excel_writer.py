import pandas as pd
import re

ILLEGAL_CHARACTERS_RE = re.compile(r'[\000-\010]|[\013-\014]|[\016-\037]')

def clean_for_excel(text: str) -> str:
    """
    Remove illegal characters that cause openpyxl to fail, 
    and prevent Excel formula injection vulnerabilities.
    """
    if not isinstance(text, str):
        text = str(text) if text is not None else ""
        
    # Strip illegal characters
    text = ILLEGAL_CHARACTERS_RE.sub("", text).strip()
    
    # Prevent CSV/Excel macro injection
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        text = f"'{text}"
        
    return text

def write_qna_excel(en_qnas: list, hi_qnas: list, mr_qnas: list, output_file: str = "QnA.xlsx") -> None:
    """
    Write the generated and translated QnA dictionaries into an Excel file.
    The Excel file contains precisely three sheets: English, Hindi, and Marathi.
    Each sheet has exactly two columns: Questions and Answers. No specific styling.
    """
    try:
        def prepare_df(qna_list: list) -> pd.DataFrame:
            if not qna_list:
                return pd.DataFrame(columns=["Questions", "Answers"])
            
            cleaned_list = []
            for item in qna_list:
                cleaned_item = {
                    "Questions": clean_for_excel(item.get("question", "")),
                    "Answers": clean_for_excel(item.get("answer", ""))
                }
                cleaned_list.append(cleaned_item)
                
            df = pd.DataFrame(cleaned_list)
            # Ensure strict columns
            for col in ["Questions", "Answers"]:
                if col not in df.columns:
                    df[col] = ""
                    
            return df[["Questions", "Answers"]]
            
        df_en = prepare_df(en_qnas)
        df_hi = prepare_df(hi_qnas)
        df_mr = prepare_df(mr_qnas)
        
        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            df_en.to_excel(writer, sheet_name="English", index=False)
            df_hi.to_excel(writer, sheet_name="Hindi", index=False)
            df_mr.to_excel(writer, sheet_name="Marathi", index=False)
            
    except Exception as e:
        raise RuntimeError(f"Failed to write to Excel file: {e}")
