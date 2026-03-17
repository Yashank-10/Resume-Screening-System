import tempfile
from pathlib import Path

import streamlit as st

try:
    from .main import ResumeScreeningSystem
except ImportError:
    from main import ResumeScreeningSystem


st.set_page_config(page_title="Resume Screening System", layout="wide")
st.title("Resume Screening System")
st.markdown("AI-powered resume screening with weighted scoring")

if "system" not in st.session_state:
    st.session_state.system = ResumeScreeningSystem()

system = st.session_state.system
max_file_size_mb = system.config["file_processing"].get("max_file_size_mb", 5)

with st.sidebar:
    st.header("Configuration")
    st.info("Configure the job description and upload resumes to screen.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Job Description")
    jd_text = st.text_area(
        "Paste the Job Description here:",
        height=300,
        placeholder="Enter job description with REQUIRED SKILLS, PREFERRED SKILLS, etc.",
    )

    process_jd_button = st.button("Process JD", type="primary", use_container_width=True)

    if process_jd_button and jd_text:
        try:
            jd_data = system.process_job_description(jd_text)
            st.session_state.jd_processed = True
            st.session_state.jd_data = jd_data

            st.success("Job Description Processed")
            with st.expander("Extracted Requirements"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Required Skills:** {len(jd_data['required_skills'])}")
                    st.write(jd_data["required_skills"])
                with col_b:
                    st.write(f"**Preferred Skills:** {len(jd_data['preferred_skills'])}")
                    st.write(jd_data["preferred_skills"])
        except Exception as e:
            st.error(f"Error: {str(e)}")
    elif process_jd_button:
        st.warning("Please enter a job description.")

with col2:
    st.subheader("Resume Files")
    uploaded_files = st.file_uploader(
        "Upload resume files:",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help=f"Supported formats: PDF, DOCX, TXT (max {max_file_size_mb} MB each)",
    )

    screen_button = st.button("Screen Resumes", type="primary", use_container_width=True)

    if screen_button:
        if not st.session_state.get("jd_processed", False):
            st.warning("Please process the job description first.")
        elif not uploaded_files:
            st.warning("Please upload resume files.")
        else:
            oversized_files = [
                uploaded_file.name
                for uploaded_file in uploaded_files
                if uploaded_file.size > max_file_size_mb * 1024 * 1024
            ]
            if oversized_files:
                st.error(
                    f"These files exceed {max_file_size_mb} MB: "
                    + ", ".join(oversized_files)
                )
                st.stop()

            temp_files = []
            try:
                original_names = []
                for uploaded_file in uploaded_files:
                    suffix = f".{uploaded_file.name.split('.')[-1]}"
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(uploaded_file.getbuffer())
                        temp_files.append(tmp.name)
                        original_names.append(uploaded_file.name)

                with st.spinner("Screening resumes..."):
                    ranked_resumes = system.screen_resumes(temp_files, resume_names=original_names)

                st.success("Screening Complete")

                st.subheader("Results")
                results_data = []
                for resume in ranked_resumes:
                    results_data.append(
                        {
                            "Rank": resume["rank"],
                            "File": resume["file_name"],
                            "Total Score": resume["score_result"]["total_score"],
                            "Required": resume["score_result"]["required_skills_count"],
                            "Preferred": resume["score_result"]["preferred_skills_count"],
                            "Experience": resume["score_result"]["experience_count"],
                        }
                    )

                st.dataframe(results_data, use_container_width=True)

                if st.button("Generate Report", use_container_width=True):
                    system.generate_report(ranked_resumes)
                    report_path = Path(__file__).parent / "output" / "report.csv"
                    with open(report_path, "rb") as report_file:
                        st.download_button(
                            label="Download Report CSV",
                            data=report_file.read(),
                            file_name="report.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                    st.success(f"Report ready: {report_path}")

            except Exception as e:
                st.error(f"Error: {str(e)}")
            finally:
                for temp_file in temp_files:
                    try:
                        Path(temp_file).unlink(missing_ok=True)
                    except OSError:
                        pass
