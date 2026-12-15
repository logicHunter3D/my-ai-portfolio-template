
import streamlit as st
import pandas as pd
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
from collections import Counter
import os
import json

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Job Posting Skill Extractor",
    page_icon="💼",
    layout="wide"
)

st.title("💼 Job Posting Skill Extractor")
st.write("Discover the skills employers need from job descriptions.")

# =====================================
# 2. LOAD GROQ API KEY
# =====================================

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

# =====================================
# 3. SKILL SYNONYMS
# =====================================

SKILL_SYNONYMS = {
    "JS": "JavaScript",
    "ML": "Machine Learning",
    "AI": "Artificial Intelligence",
    "NLP": "Natural Language Processing",
    "Postgres": "PostgreSQL",
    "ReactJS": "React"
}

# =====================================
# 4. NORMALIZE SKILLS
# =====================================

def normalize_skill(skill):

    skill = str(skill).strip()

    for alias, standard in SKILL_SYNONYMS.items():
        if skill.lower() == alias.lower():
            return standard

    return skill


# =====================================
# 5. VERIFY SKILLS
# =====================================

def verify_skills(skills, description):

    verified = []
    dropped = 0
    description_lower = str(description).lower()

    for skill in skills:

        original = str(skill).strip()

        if not original:
            continue

        standard = normalize_skill(original)

        possible_names = [standard]

        for alias, value in SKILL_SYNONYMS.items():
            if value.lower() == standard.lower():
                possible_names.append(alias)

        is_supported = any(
            name.lower() in description_lower
            for name in possible_names
        )

        if is_supported:

            if standard.lower() not in [
                item.lower() for item in verified
            ]:
                verified.append(standard)

        else:
            dropped += 1

    return verified, dropped


# =====================================
# 6. GROQ AI SKILL EXTRACTION
# =====================================

def extract_skills(job_description):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": """
                You are a job skill extraction assistant.

                Extract technical skills and soft skills
                explicitly mentioned in the job description.

                Do not invent or assume skills.

                Return only valid JSON in this format:

                {
                    "technical_skills": [],
                    "soft_skills": []
                }
                """
            },
            {
                "role": "user",
                "content": str(job_description)
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    result = response.choices[0].message.content

    data = json.loads(result)

    if not isinstance(data, dict):
        raise ValueError("AI returned an invalid JSON object.")

    technical = data.get("technical_skills", [])
    soft = data.get("soft_skills", [])

    if not isinstance(technical, list):
        technical = []

    if not isinstance(soft, list):
        soft = []

    return {
        "technical_skills": technical,
        "soft_skills": soft
    }


# =====================================
# 7. LOAD CSV DATASET
# =====================================

REQUIRED_COLUMNS = [
    "job_id",
    "company",
    "role",
    "location",
    "experience",
    "description"
]

uploaded_file = st.file_uploader(
    "Upload job postings CSV",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

    except Exception as e:
        st.error(f"Unable to read CSV: {e}")
        st.stop()

else:

    sample_file = (
        Path(__file__).parent / "data" / "job_postings.csv"
    )

    if sample_file.exists():

        df = pd.read_csv(sample_file)

        st.info("Using sample job postings dataset.")

    else:

        st.warning("Please upload a CSV file.")
        st.stop()


# =====================================
# 8. VALIDATE CSV
# =====================================

missing = [
    col for col in REQUIRED_COLUMNS
    if col not in df.columns
]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

if df.empty:
    st.error("The CSV file is empty.")
    st.stop()

df = df.dropna(subset=["role", "description"])

if df.empty:
    st.error("No valid job descriptions found.")
    st.stop()


# =====================================
# 9. DATASET PREVIEW
# =====================================

st.subheader("📋 Job Postings Preview")

st.dataframe(df, width="stretch")

col1, col2 = st.columns(2)

col1.metric("Total Job Postings", len(df))

col2.metric("Total Job Roles", df["role"].nunique())


# =====================================
# 10. SELECT JOB ROLE
# =====================================

st.subheader("🤖 AI Skill Extraction")

selected_role = st.selectbox(
    "Select a job role",
    sorted(df["role"].unique())
)

role_df = df[df["role"] == selected_role]

st.write(f"Job postings found: {len(role_df)}")


# =====================================
# 11. EXTRACT SKILLS
# =====================================

if st.button("Extract Skills"):

    results = []
    dropped_total = 0
    errors = 0

    progress = st.progress(0)

    for index, (_, row) in enumerate(role_df.iterrows()):

        try:

            skills = extract_skills(row["description"])

            technical, dropped_tech = verify_skills(
                skills["technical_skills"],
                row["description"]
            )

            soft, dropped_soft = verify_skills(
                skills["soft_skills"],
                row["description"]
            )

            dropped_total += dropped_tech + dropped_soft

            results.append({
                "Job ID": row["job_id"],
                "Company": row["company"],
                "Role": row["role"],
                "Technical Skills": technical,
                "Soft Skills": soft
            })

        except Exception as e:

            errors += 1

        progress.progress((index + 1) / len(role_df))

    st.session_state["results"] = results
    st.session_state["dropped"] = dropped_total
    st.session_state["errors"] = errors


# =====================================
# 12. DISPLAY RESULTS
# =====================================

if "results" in st.session_state:

    results = st.session_state["results"]

    st.subheader("📊 Extracted Skills")

    if results:

        result_df = pd.DataFrame(results)

        display_df = result_df.copy()

        display_df["Technical Skills"] = (
            display_df["Technical Skills"].apply(
                lambda x: ", ".join(x)
            )
        )

        display_df["Soft Skills"] = (
            display_df["Soft Skills"].apply(
                lambda x: ", ".join(x)
            )
        )

        st.dataframe(display_df, width="stretch")

        # =====================================
        # 13. SKILL DEMAND SUMMARY
        # =====================================

        technical_counter = Counter()
        soft_counter = Counter()

        for result in results:

            technical_counter.update(
                set(result["Technical Skills"])
            )

            soft_counter.update(
                set(result["Soft Skills"])
            )

        all_skills = technical_counter + soft_counter

        st.subheader("📈 Skill Demand Summary")

        summary_df = pd.DataFrame(
            all_skills.items(),
            columns=[
                "Skill",
                "Number of Job Postings"
            ]
        )

        summary_df = summary_df.sort_values(
            "Number of Job Postings",
            ascending=False
        )

        st.dataframe(summary_df, width="stretch")

        # =====================================
        # 14. TOP 10 SKILLS BAR CHART
        # =====================================

        st.subheader("🏆 Top 10 Most Demanded Skills")

        top_10 = summary_df.head(10)

        if not top_10.empty:

            chart_data = top_10.set_index("Skill")

            st.bar_chart(
                chart_data,
                x_label="Skill",
                y_label="Number of Job Postings"
            )

        else:

            st.info("No skills available to display.")

        # =====================================
        # 15. EXTRACTION STATISTICS
        # =====================================

        st.subheader("📌 Extraction Statistics")

        col1, col2 = st.columns(2)

        col1.metric(
            "Unsupported Skills Dropped",
            st.session_state["dropped"]
        )

        col2.metric(
            "Failed Job Extractions",
            st.session_state["errors"]
        )

        # =====================================
        # 16. DOWNLOAD CSV
        # =====================================

        csv_data = display_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Extracted Skills CSV",
            data=csv_data,
            file_name="extracted_skills.csv",
            mime="text/csv"
        )

    else:

        st.warning("No skills were extracted successfully.")
