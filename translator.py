import torch
from transformers import MBartForConditionalGeneration, MBart50TokenizerFast

device_str = "cuda" if torch.cuda.is_available() else "cpu"
device = torch.device(device_str)

try:
    model_name = "facebook/mbart-large-50-many-to-many-mmt"
    tokenizer = MBart50TokenizerFast.from_pretrained(model_name)
    model = MBartForConditionalGeneration.from_pretrained(model_name).to(device)
except Exception as e:
    print(f"Error loading translation model: {e}")
    tokenizer = None
    model = None

def translate_qnas(qna_list: list, target_lang: str, batch_size: int = 8) -> list:
    """
    Translate English Question-Answer dictionaries to the target language 
    in batches to optimize performance.
    """
    if model is None or tokenizer is None:
        raise RuntimeError("Translation model not properly initialized.")
        
    if not qna_list:
        return []
        
    translated_qnas = []
    
    for i in range(0, len(qna_list), batch_size):
        batch = qna_list[i:i + batch_size]
        questions = [item["question"] for item in batch]
        answers = [item["answer"] for item in batch]
        
        try:
            # Explicitly set source language for each batch
            tokenizer.src_lang = "en_XX"
            
            # Safely get target language token ID
            target_id = tokenizer.lang_code_to_id.get(
                target_lang, 
                tokenizer.lang_code_to_id.get("en_XX")
            )
            
            q_inputs = tokenizer(questions, return_tensors="pt", padding=True, truncation=True).to(device)
            q_gen = model.generate(
                **q_inputs,
                forced_bos_token_id=target_id,
                max_length=256,
                num_beams=4,
                early_stopping=True
            )
            import re
            def clean_indic_text(text: str) -> str:
                # mBART Tokenizer sometimes outputs spaces around the Virama (Halant)
                # This breaks conjunctions in Hindi/Marathi. We remove spaces around it.
                return re.sub(r'\s*्\s*', '्', text)

            t_questions = [clean_indic_text(q) for q in tokenizer.batch_decode(q_gen, skip_special_tokens=True)]
            
            # Re-assert for answers just in case
            tokenizer.src_lang = "en_XX"
            a_inputs = tokenizer(answers, return_tensors="pt", padding=True, truncation=True).to(device)
            a_gen = model.generate(
                **a_inputs,
                forced_bos_token_id=target_id,
                max_length=256,
                num_beams=4,
                early_stopping=True
            )
            t_answers = [clean_indic_text(a) for a in tokenizer.batch_decode(a_gen, skip_special_tokens=True)]
            
            for q, a in zip(t_questions, t_answers):
                translated_qnas.append({"question": q, "answer": a})
                
        except Exception as e:
            print(f"Batch translation error to {target_lang}: {e}")
            for q, a in zip(questions, answers):
                translated_qnas.append({"question": q, "answer": a})
                
    return translated_qnas
