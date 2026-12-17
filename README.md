
# Job Posting Skill Extractor

**Name:** Shaik Alifin Thaj  
**Course:** Generative AI Campus Training – T.I.M.E. Chennai  


## Problem Statement
This project extracts technical and soft skills from job postings using Generative AI and identifies the most demanded skills for a selected job role.
live link: (https://app-template-kit--44110042-aqpfqdsk59psgqn5mjchaa.streamlit.app/)
## Technologies Used
- Python
- Streamlit
- Groq API
- Pandas

## AI Model
openai/gpt-oss-20b

## Features
- Upload job posting CSV files.
- Preview job posting data.
- Extract technical and soft skills using AI.
- Normalize skill synonyms.
- Verify extracted skills against original descriptions.
- Display skill-demand summaries.
- Show the top 10 demanded skills in a bar chart.
- Download extracted results as CSV.

## Dataset
The project uses a synthetic dataset containing 80 job postings across different roles.

## Responsible AI
- Unsupported skills are removed through Python verification.
- API keys are stored securely in environment variables.
- Only required job-posting information is sent to the AI model.

## Testing
See `test-log.md` for the test results.

## Prompt Improvement
Initial prompts were created using rule-based, structured, and contextual prompting. Further improvement and retesting results will be documented here.

## Deployment
Live application link: To be added.
