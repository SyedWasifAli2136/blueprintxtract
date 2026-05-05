import streamlit as st
import os
from drawing_parser import DrawingParser
import tempfile
import json
import pandas as pd

def main():
    st.set_page_config(page_title="BlueprintXtract", layout="wide")
    
    st.title("BlueprintXtract")
    st.write("Upload architecture drawings in PDF format to extract text and analyze content.")

    # Initialize DrawingParser
    parser = DrawingParser()

    # File uploader
    uploaded_file = st.file_uploader("Choose a PDF file", type=['pdf'])

    if uploaded_file is not None:
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name

            status_text.text("Processing PDF... This may take a few minutes.")
            
            # Process the PDF
            text_data = parser.process_pdf(tmp_path)
            
            # Update progress
            progress_bar.progress(100)
            status_text.text("Processing complete!")

            # Display results in tabs
            tab1, tab2, tab3 = st.tabs(["Extracted Text", "Page-wise View", "Download Results"])

            with tab1:
                st.subheader("Extracted Text")
                # Convert to DataFrame for better display
                df = pd.DataFrame(text_data)
                st.dataframe(df)

            with tab2:
                st.subheader("Page-wise Text")
                # Group by pages
                pages = {}
                for item in text_data:
                    page_num = item['page']
                    if page_num not in pages:
                        pages[page_num] = []
                    pages[page_num].append(item['text'])

                # Display text page by page
                for page_num in sorted(pages.keys()):
                    with st.expander(f"Page {page_num}"):
                        st.write("\n".join(pages[page_num]))

            with tab3:
                st.subheader("Download Results")
                
                # Create download buttons
                # JSON download
                json_str = json.dumps(text_data, indent=2)
                st.download_button(
                    label="Download JSON",
                    data=json_str,
                    file_name="drawing_analysis.json",
                    mime="application/json"
                )

                # Text report download
                report = "Construction Drawing Analysis Report\n"
                report += "=" * 50 + "\n\n"
                
                for page_num, texts in pages.items():
                    report += f"Page {page_num}\n"
                    report += "-" * 30 + "\n"
                    for text in texts:
                        report += f"{text}\n"
                    report += "\n"

                st.download_button(
                    label="Download Text Report",
                    data=report,
                    file_name="drawing_analysis.txt",
                    mime="text/plain"
                )

            # Cleanup temporary file
            os.unlink(tmp_path)

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            if 'tmp_path' in locals():
                os.unlink(tmp_path)

if __name__ == "__main__":
    main()