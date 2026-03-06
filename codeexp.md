# Code Explanation: Multilingual QnA Generator

This document thoroughly explains the internal workings of the Multilingual Question-Answer Generation System.

## Full Pipeline Overview
**Document → Text Extraction → QnA Generation → Translation → Excel Output**

The system accepts a user document (`.pdf`, `.docx`, or `.txt`) and funnels it sequentially through highly specialized modules. First, the text is extracted. Next, large texts are chunked in manageable token limits and fed into the `google/flan-t5-large` LLM to deduce logical questions and corresponding factual answers. Those English dictionaries are batched and handed off to `facebook/mbart-large-50-many-to-many-mmt`, which perfectly maps the context into `hi_IN` (Hindi) and `mr_IN` (Marathi). Finally, all three arrays of dictionaries are loaded into standard Pandas DataFrames, sanitized for spreadsheet injections, and compiled into a single clean `QnA.xlsx` file. 

---

## 1. `main.py`
### Purpose
Serves as the primary entry point for executing the pipeline from a Command Line Interface (CLI).
### Key Functions
- `main()`: Contains the sequential logical flow.
### How It Works
It parses `sys.argv` to grab a file path argument. It calls `extract_text()`, validates the string length, and passes it to `generate_qna()`. Once English QnAs return, it passes them twice to `translate_qnas()` for Hindi and Marathi outputs. Finally, it invokes `write_qna_excel()`.
### Dependencies
`sys`, `os`

---

## 2. `file_parser.py`
### Purpose
To open user documents seamlessly regardless of their localized extension and return uniform, plain English strings.
### Key Functions
- `extract_text(file_path)`: Detects the file extension, extracts paragraphs/pages, and combines them into one string.
### How It Works
It leverages standard library tools to look at the `.ext` suffix. If it sees `.pdf`, it uses `pdfplumber` page by page. If it sees `.docx`, it reads `docx.Document` paragraphs sequentially. If it sees `.txt`, it reads the raw OS file. Before returning the text, it sanitizes all extra spaces out using string splits.
### Dependencies
`pdfplumber`, `docx`, `os`

---

## 3. `qna_generator.py`
### Purpose
Leverage HuggingFace Transformers to automatically construct valid question/answer pairings from the text context without repeating itself.
### Key Functions
- `chunk_text(text, max_words)`: Because LLMs have token limits (`flan-t5` has 512 max input length), this uses `nltk.tokenize.sent_tokenize()` to safely break the extraction payload into sub-300-word blocks without cutting through the middle of a sentence.
- `generate_qna(text)`: Core generative logic.
### How It Works
The `AutoModelForSeq2SeqLM` and `AutoTokenizer` instances are loaded globally into device memory so they don't block subsequent requests. `generate_qna` feeds every text chunk into a sophisticated prompt loop. It attempts multiple distinct instructions (e.g. "Ask a factual question", "Ask a how/why question") and triggers `model.generate()`. Once a unique question is yielded, a second prompt runs to extract the answer. It maintains a running `set` of observed queries to forcefully prevent repeat generation.
### Dependencies
`torch`, `nltk`, `transformers`

---

## 4. `translator.py`
### Purpose
To map the English string attributes of the QnA dictionaries into equivalent Hindi and Marathi languages seamlessly without breaking data structures.
### Key Functions
- `translate_qnas(qna_list, target_lang, batch_size)`: Executes model translation iteratively in chunks.
- `clean_indic_text(text)`: An internal regex sanitization tool.
### How It Works
It globally loads `facebook/mbart-large-50-many-to-many-mmt`. To prevent `OutOfMemory` GPU crashes, it iterates over the QnA list 8 dictionaries at a time. It splits questions and answers apart into parallel batches. It strictly sets `tokenizer.src_lang = 'en_XX'` and triggers token generation mapped directly against the target vocabulary ID equivalent (`hi_IN` or `mr_IN`). Because mBART notoriously adds inappropriate whitespace around indic Virama/Halant characters (`्`), the local regex cleaner scrubs the decode before remapping it back to a standard Python list of dictionaries.
### Dependencies
`torch`, `transformers`, `re`

---

## 5. `excel_writer.py`
### Purpose
To export raw python dictionaries cleanly into a readable and injection-safe `.xlsx` spreadsheet.
### Key Functions
- `write_qna_excel(en_qnas, hi_qnas, mr_qnas, output_file)`: Bootstraps the 3 dictionaries into Pandas Dataframes.
- `clean_for_excel(text)`: Security utility.
### How It Works
It sets up an `openpyxl` engine layout. `clean_for_excel` scrubs every single generated sentence against an OS Regex pattern designed to prevent execution of `=` or `@` logic in Excel files and purges null-bytes. Finally, it uses `df.to_excel` to render exactly three tabs (`English`, `Hindi`, `Marathi`) and enforcing the specific `Questions`/`Answers` schema.
### Dependencies
`pandas`, `re`

---

## 6. `app.py`
### Purpose
Provide a user-friendly Web UI.
### Key Functions
None (pure procedural Streamlit script logic).
### How It Works
Using Streamlit state functionality, it mounts a `st.file_uploader`. When a user provides a file, it dumps the binaries into a localized `tempfile` so `file_parser.py` can read it like a normal file. In doing so, it hooks the exact same logic `main.py` uses to parse, generate, translate, and invoke Excel logic. It wraps the execution inside `st.spinner` threads and provides dynamic user feedback. When `QnA.xlsx` finishes saving, Streamlit creates an instantaneous `st.download_button` so the user can immediately pull their data payload securely.
### Dependencies
`streamlit`, `tempfile`, `os`
