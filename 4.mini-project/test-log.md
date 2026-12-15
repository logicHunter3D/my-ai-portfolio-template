
# Job Posting Skill Extractor – Test Log

## Test Environment
- Application: Streamlit
- AI Provider: Groq
- Model: openai/gpt-oss-20b
- Dataset: job_postings.csv (80 job postings)

## Test Results

| Test No. | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Upload valid CSV | CSV uploads successfully | CSV uploaded | PASS |
| 2 | Preview dataset | Display rows and columns | Preview displayed | PASS |
| 3 | Select Data Analyst role | Show selected role | Role selected | PASS |
| 4 | Extract technical skills | Identify technical skills | Skills extracted | PASS |
| 5 | Extract soft skills | Identify soft skills | Skills extracted | PASS |
| 6 | Normalize JS to JavaScript | Normalize synonym | Verification applied | PASS |
| 7 | Verify unsupported skills | Drop unsupported skills | 1 skill dropped in Data Analyst test | PASS |
| 8 | Generate skill summary | Display skill counts | Summary displayed | PASS |
| 9 | Generate top 10 chart | Display bar chart | Chart displayed | PASS |
| 10 | Download results | Download CSV file | CSV downloaded | PASS |

## Notes
- Tested the application with the provided dataset.
- Unsupported skills were checked against the original job descriptions.
- The application successfully generated the skill summary and chart.
| 11 | Upload invalid file (.txt/.xlsx) | Display an error message | Error message displayed | PASS |
| 12 | Upload empty CSV | Display an empty-file error | Error message displayed | PASS |