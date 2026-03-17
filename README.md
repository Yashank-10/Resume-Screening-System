# Resume Parser / Screening System

Streamlit app to parse job descriptions, extract skills from resumes, score candidates, and export a CSV report.

## Local Run

1. Create/activate a virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Start app:
   - `streamlit run resume_screening_system/app.py`

## Quick Test

- `python resume_screening_system/test_system.py`

## Deployment Notes

- `Procfile` and `.streamlit/config.toml` are included for platform deployment.
- App binds to `0.0.0.0` and reads port from CLI args.
- Report files are generated under `resume_screening_system/output/`.
