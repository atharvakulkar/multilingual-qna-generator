import torch
import nltk
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('punkt_tab', quiet=True)

from nltk.tokenize import sent_tokenize

# Set device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load pipeline globally to avoid reloading
try:
    model_name = "google/flan-t5-large"
    qna_tokenizer = AutoTokenizer.from_pretrained(model_name)
    qna_model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device)
except Exception as e:
    print(f"Error loading QnA model: {e}")
    qna_tokenizer = None
    qna_model = None

def chunk_text(text: str, max_words: int = 250) -> list:
    """
    Chunk text into smaller parts ensuring it doesn't exceed max_words limit.
    """
    try:
        sentences = sent_tokenize(text)
    except Exception as e:
        print(f"Error during sentence tokenization: {e}. Splitting by period.")
        sentences = text.split('.')
        
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        words = len(sentence.split())
        if current_length + words > max_words and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = [sentence]
            current_length = words
        else:
            current_chunk.append(sentence)
            current_length += words
            
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        
    return chunks

def generate_qna(text: str) -> list:
    """
    Generate Question-Answer pairs from the provided text using flan-t5-large.
    Returns a list of dictionaries.
    """
    if qna_model is None or qna_tokenizer is None:
        raise RuntimeError("QnA model pipeline is not available.")
        
    words_count = len(text.split())
    if words_count > 300:
        chunks = chunk_text(text, max_words=250)
    else:
        chunks = [text]
        
    qnas = []
    seen_questions = set()
    
    for chunk in chunks:
        # We want 5 unique questions per chunk. Try up to 10 times to get 5.
        chunk_qnas = []
        
        for i in range(1, 11):
            if len(chunk_qnas) >= 5:
                break
                
            if i % 5 == 1:
                prompt = f"Ask a question about the main topic of this text:\n\n{chunk}\n\nQuestion:"
            elif i % 5 == 2:
                prompt = f"Ask a specific factual question based on this text:\n\n{chunk}\n\nQuestion:"
            elif i % 5 == 3:
                prompt = f"Ask a 'how' or 'why' question about this text:\n\n{chunk}\n\nQuestion:"
            elif i % 5 == 4:
                prompt = f"Ask a question about a detail mentioned in this text:\n\n{chunk}\n\nQuestion:"
            else:
                # Add previously generated questions to the prompt to discourage repetition
                prev_qs = " ".join([q["question"] for q in chunk_qnas])
                prompt = f"Read the text and ask a completely new question that is different from these: {prev_qs}\n\nText: {chunk}\n\nQuestion:"
                
            try:
                # Generate question (added repetition_penalty)
                q_inputs = qna_tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024).to(device)
                q_outputs = qna_model.generate(
                    **q_inputs, 
                    max_length=128, 
                    num_beams=4, 
                    early_stopping=True,
                    repetition_penalty=1.5
                )
                question = qna_tokenizer.decode(q_outputs[0], skip_special_tokens=True).strip()
                
                # Check uniqueness case-insensitively
                if not question or question.lower() in [q.lower() for q in seen_questions]:
                    continue
                    
                # Generate answer for the question
                a_prompt = f"Answer the following question based on the text.\n\nText: {chunk}\n\nQuestion: {question}\n\nAnswer:"
                a_inputs = qna_tokenizer(a_prompt, return_tensors="pt", truncation=True, max_length=1024).to(device)
                a_outputs = qna_model.generate(
                    **a_inputs, 
                    max_length=256, 
                    num_beams=4, 
                    early_stopping=True,
                    repetition_penalty=1.2
                )
                answer = qna_tokenizer.decode(a_outputs[0], skip_special_tokens=True).strip()
                
                if answer and answer.lower() not in [q["answer"].lower() for q in chunk_qnas]:
                    chunk_qnas.append({"question": question, "answer": answer})
                    seen_questions.add(question)
                    
            except Exception as e:
                print(f"Error processing question {i} for chunk: {e}")
                
        qnas.extend(chunk_qnas)
                
    return qnas
