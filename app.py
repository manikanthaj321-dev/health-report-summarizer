import streamlit as st
import google.generativeai as genai
import PyPDF2
import io
import os

# --- CONFIG ---
GEMINI_API_KEY = "AIzaSyAiL48_daZyiOvR_n2xGgUHHR2KJtYv1kA"  # 🔹 Replace with your Gemini API key
genai.configure(api_key=GEMINI_API_KEY)

# --- PAGE SETTINGS ---
st.set_page_config(
    page_title="AI Health Report Summarizer",
    page_icon="🩺",
    layout="centered"
)

st.title("🩺 AI Health Report Summarizer")
st.write("Upload a medical or lab report (PDF) and get a concise AI-generated summary using Google's Gemini model.")

# --- USER INPUT ---
name = st.text_input("👤 Enter Patient Name (optional)")

# 👇 THIS LINE SHOWS THE PDF UPLOAD OPTION
uploaded_file = st.file_uploader("📄 Upload your medical/lab report (PDF only)", type=["pdf"])

# --- FUNCTION: EXTRACT TEXT FROM PDF ---
def extract_text_from_pdf(pdf_file):
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file.read()))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {e}"

# --- SUMMARIZE BUTTON ---
if st.button("🔍 Generate Summary"):
    if not GEMINI_API_KEY:
        st.error("Please set your Gemini API key in the code before running.")
    elif not uploaded_file:
        st.warning("Please upload a PDF file first.")
    else:
        with st.spinner("📑 Extracting text and analyzing report..."):
            report_text = extract_text_from_pdf(uploaded_file)

            if not report_text:
                st.error("Could not extract text from the PDF. Please check if it’s a scanned image.")
            else:
                try:
                    model = genai.GenerativeModel("gemini-2.5-flash")

                    prompt = f"""
                    You are a medical summarization assistant.
                    The following text is a medical or lab report for a patient.

                    Patient: {name if name else 'N/A'}
                    Report Content:
                    {report_text}

                    Summarize the report clearly and concisely.
                    Include:
                    - Key findings
                    - Abnormal results (if any)
                    - Suggested follow-ups or next steps
                    - Overall health impression
                    """

                    response = model.generate_content(prompt)
                    summary = response.text

                    st.success("✅ Summary generated successfully!")
                    st.subheader("🩻 Summarized Report")
                    st.write(summary)

                    st.download_button(
                        label="💾 Download Summary as Text File",
                        data=summary,
                        file_name=f"{name or 'report_summary'}.txt",
                        mime="text/plain"
                    )

                except Exception as e:
                    st.error(f"Error generating summary: {e}")

# --- FOOTER ---
st.markdown("---")
st.caption("💡 Powered by Google Gemini | Developed by Manikantha")
