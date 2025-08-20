import os
import docx2txt
from PyPDF2 import PdfReader
from groq import Groq
import json

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
load_dotenv("envire.env")
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_text_from_pdf(path):
    try:
        text = ""
        reader = PdfReader(path)
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except:
        return ""

def extract_text_from_docx(path):
    try:
        return docx2txt.process(path)
    except:
        return ""

def analyze_resume_with_groq(text):
    prompt = f"""
    You are a resume parser. Extract the following from the resume text below:
    1. Skills (list of technical & soft skills).
    2. Work Experience (roles, years of experience, companies if available).
    Return result in JSON format with keys 'skills' and 'experience'.

    Resume Text:
    {text}
    """
    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        content = response.choices[0].message.content
        start = content.find("{")
        end = content.rfind("}") + 1
        json_data = json.loads(content[start:end])
        return {
            "skills": json_data.get("skills", []),
            "work_experience": json_data.get("experience", [])
        }
    except:
        return {"skills": [], "work_experience": []}
