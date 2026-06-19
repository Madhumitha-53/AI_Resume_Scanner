import streamlit as st
import PyPDF2
import json
import os
from dotenv import load_dotenv
from groq import Groq


# Load .env file
load_dotenv()


# AI setup
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def ask_ai(prompt):

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content



# PDF Extraction

def extract_pdf(file):

    reader = PyPDF2.PdfReader(file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text

    return text



# Page UI

st.set_page_config(
    page_title="AI Resume Scanner",
    page_icon="📄",
    layout="wide"
)


st.title("📄 AI Resume Scanner")
st.write(
    "Upload your resume and get ATS score, keywords and improvement tips"
)



# Two columns

left, right = st.columns([1,1])


# LEFT SIDE INPUTS

with left:

    st.subheader("Upload Resume")


    resume_file = st.file_uploader(
        "Upload PDF Resume",
        type=["pdf"]
    )


    job_role = st.text_input(
        "Target Job Role",
        placeholder="Example: Data Scientist"
    )


    job_desc = st.text_area(
        "Paste Job Description (Optional)",
        height=130
    )


    scan_btn = st.button(
        "Scan Resume",
        use_container_width=True
    )



# RIGHT SIDE OUTPUT

with right:


    if scan_btn:


        if resume_file is None:

            st.error(
                "Please upload your resume"
            )


        elif job_role == "":

            st.error(
                "Please enter job role"
            )


        else:


            with st.spinner(
                "AI is scanning your resume..."
            ):


                # Extract PDF text

                resume_text = extract_pdf(
                    resume_file
                )


                prompt = f"""

You are an expert ATS recruiter and HR analyst.

Analyze this resume for the job role:

{job_role}


Job Description:

{job_desc}


Resume:

{resume_text[:3000]}


Return ONLY valid JSON.

Format:

{{
"ats_score": number 0-100,
"overall_rating": "text",
"strengths": [
"point1",
"point2",
"point3"
],
"weaknesses": [
"point1",
"point2",
"point3"
],
"missing_keywords": [
"keyword1",
"keyword2",
"keyword3",
"keyword4",
"keyword5"
],
"improvement_tips": [
"tip1",
"tip2",
"tip3"
],
"summary": "two sentence summary"
}}

"""


                raw = ask_ai(prompt).strip()



                # Clean JSON

                if "```" in raw:

                    raw = raw.split("```")[1]

                    if raw.startswith("json"):

                        raw = raw[4:]



                result = json.loads(raw)



                score = result["ats_score"]



                if score >= 75:

                    color = "green"

                elif score >= 50:

                    color = "orange"

                else:

                    color = "red"



                # Score Card

                st.markdown(

f"""

<div style="
text-align:center;
padding:20px;
background:#1a1a2e;
border-radius:12px;
border:2px solid {color};
">

<h1 style="
color:{color};
font-size:60px;
">

{score}

</h1>

<h3>ATS Score / 100</h3>

<p>
{result["overall_rating"]}
</p>

</div>

""",

unsafe_allow_html=True

                )


                st.info(
                    result["summary"]
                )



                # Output sections

                c1,c2 = st.columns(2)



                with c1:


                    st.success(
                        "Strengths"
                    )

                    for item in result["strengths"]:

                        st.write(
                            "- " + item
                        )



                    st.error(
                        "Weaknesses"
                    )

                    for item in result["weaknesses"]:

                        st.write(
                            "- " + item
                        )




                with c2:


                    st.warning(
                        "Missing Keywords"
                    )

                    for item in result["missing_keywords"]:

                        st.write(
                            "- " + item
                        )



                    st.info(
                        "Improvement Tips"
                    )

                    for item in result["improvement_tips"]:

                        st.write(
                            "- " + item
                        )