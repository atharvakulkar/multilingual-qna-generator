import streamlit as st
import tempfile
import os
from file_parser import extract_text
from qna_generator import generate_qna
from translator import translate_qnas
from excel_writer import write_qna_excel

# Page Configuration
st.set_page_config(page_title="Multilingual QnA Generator", layout="centered")

# UI Header Elements
st.markdown("**Developed by Shubhangi Isankar**")
st.title("Multilingual QnA Generator")
st.markdown("Generate Question-Answer pairs from documents and export them to Excel in English, Hindi, and Marathi.")

# File Uploader
uploaded_file = st.file_uploader("Upload a document", type=["pdf", "docx", "txt"])

if uploaded_file is not None:
    st.write(f"**Uploaded File:** {uploaded_file.name}")
    
    if st.button("Generate QnA"):
        output_file = "QnA.xlsx"
        
        # Save file to temp directory for processing
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
            
        try:
            with st.spinner("Generating QnA... Please wait"):
                # Run the backend logic from main.py components
                text = extract_text(tmp_file_path)
                
                if not text.strip():
                    st.error("Document is empty or could not be parsed.")
                else:
                    en_qnas = generate_qna(text)
                    
                    if not en_qnas:
                        st.error("No Question-Answer pairs could be generated.")
                    else:
                        hi_qnas = translate_qnas(en_qnas, target_lang="hi_IN")
                        mr_qnas = translate_qnas(en_qnas, target_lang="mr_IN")
                        
                        write_qna_excel(en_qnas, hi_qnas, mr_qnas, output_file=output_file)
                        
                        st.success("QnA generated successfully!")
                        
                        # Provide download button
                        with open(output_file, "rb") as file:
                            st.download_button(
                                label="Download QnA Setup",
                                data=file,
                                file_name="QnA.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                            
        except Exception as e:
            st.error("Error occurred while generating QnA")
            print(f"Exception Backend Error: {e}")
            
        finally:
            # Clean up the temporary file
            if os.path.exists(tmp_file_path):
                os.remove(tmp_file_path)
