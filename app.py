import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
import PyPDF2
import requests
from bs4 import BeautifulSoup  # Our new web scraping tools

# 1. Load the secret API key and set up the AI client
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# 2. Configure the page tab and layout
st.set_page_config(page_title="AI Resume Tailor", page_icon="🎯", layout="wide")

# Visual Polish: Top Action Banner
st.markdown("### 🚀 Omar's Developer Portfolio")
st.title("🎯 Smart AI Resume Tailor & Optimization Hub")
st.write("Align your skills with market demands. Upload your CV or paste standard requirements below.")
st.divider()

# 3. Create two main columns for layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 1. Job Description")
    
    # Create two interactive tabs for the Job Description
    job_tab1, job_tab2 = st.tabs(["✍️ Paste Text", "🔗 Paste Link"])
    
    job_desc = ""  # Initialize an empty container for the text
    
    with job_tab1:
        manual_job_text = st.text_area("Paste the job description criteria:", height=360, placeholder="Paste requirements, duties, and core stack here...")
        if manual_job_text:
            job_desc = manual_job_text
            
    with job_tab2:
        st.warning("⚠️ **Heads Up:** Many large job boards (like LinkedIn or Indeed) use strict security that blocks automated web readers. If the link fails, please use the 'Paste Text' tab!")
        job_url = st.text_input("Paste the job posting URL here:")
        
        if job_url:
            try:
                # We use a custom User-Agent to make our script look more like a regular web browser
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                response = requests.get(job_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    # This extracts all the visible text from the webpage and cleans up the spacing
                    job_desc = ' '.join(soup.stripped_strings)
                    st.success("Successfully scraped text from the URL!")
                else:
                    st.error(f"Failed to access the webpage (Status code: {response.status_code}). The site might be blocking bots.")
            except Exception as e:
                st.error(f"Could not read the URL: {e}")

with col2:
    st.subheader("📂 2. Your Resume")
    
    resume_tab1, resume_tab2 = st.tabs(["📄 Upload PDF CV", "✍️ Paste Text"])
    
    resume_text = ""
    
    with resume_tab1:
        uploaded_file = st.file_uploader("Upload your resume in PDF format:", type=["pdf"])
        if uploaded_file is not None:
            try:
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                extracted_text = ""
                for page in pdf_reader.pages:
                    extracted_text += page.extract_text() + "\n"
                
                resume_text = extracted_text
                st.success(f"Successfully extracted data from: {uploaded_file.name}")
            except Exception as pdf_err:
                st.error(f"Could not parse this PDF file: {pdf_err}")
                
    with resume_tab2:
        manual_text = st.text_area("Paste your resume text manually:", height=300, placeholder="Paste your experience, projects, and skills here...")
        if manual_text:
            resume_text = manual_text

st.divider() 
analyze_button = st.button("⚡ Run Full AI Match Analysis", type="primary", use_container_width=True)

# 4. The AI Analysis Logic
if analyze_button:
    if job_desc and resume_text:
        with st.spinner("Analyzing your resume against the job description..."):
            try:
                prompt = f"""
                You are an expert technical recruiter. Analyze the following resume against the job description.
                Provide your feedback using this exact markdown formatting:
                
                ### MATCH_SCORE: [Just the number, e.g., 75]
                
                ### MISSING_KEYWORDS
                * [Keyword 1]
                * [Keyword 2]
                
                ### IMPROVEMENTS
                * **Original:** [Brief mention of old point] -> **Suggested:** [Rewritten bullet point using action verbs and quantifiable results matching the job description]
                
                Job Description:
                {job_desc}

                Resume:
                {resume_text}
                """

                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                
                raw_text = response.text

                st.balloons()
                st.success("Analysis Complete!")
                st.divider()
                
                st.subheader("📊 Optimization Blueprint")
                st.info("Review your tailored optimization metrics below:")
                st.markdown(raw_text)

            except Exception as e:
                st.error(f"An error occurred while connecting to the AI: {e}")
    else:
        st.warning("Please provide both a job description and your resume (via upload, link, or paste) to continue.")