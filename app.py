"""
Streamlit web UI for the lead opener pipeline.

Lets a user upload a leads CSV, runs the pipeline (scrape + generate
opener for each lead) with a live progress bar, then offers the results
as a downloadable CSV. No command line required.
"""

import pandas as pd
import streamlit as st

from pipeline import process_leads

st.set_page_config(page_title="Lead Opener Generator", page_icon="📧", layout="centered")

st.title("📧 Lead Opener Generator")
st.markdown(
    "Upload a CSV of leads (`name`, `company`, `website`) and get back a "
    "personalized one-line cold-email opener for each one."
)

uploaded_file = st.file_uploader("Upload your leads CSV", type=["csv"])

if uploaded_file is not None:
    try:
        preview_df = pd.read_csv(uploaded_file)
        uploaded_file.seek(0)  # rewind so the pipeline can read it again from the start
        st.subheader("Preview")
        st.dataframe(preview_df.head())
    except Exception:
        st.error("That file couldn't be read as a CSV. Please check the file and try again.")
        preview_df = None

    if st.button("Generate Openers", type="primary"):
        progress_bar = st.progress(0)
        status_text = st.empty()

        def update_progress(position: int, total: int, company: str) -> None:
            progress_bar.progress(position / total)
            status_text.text(f"Processing {position}/{total}: {company}")

        try:
            uploaded_file.seek(0)
            with st.spinner("Working..."):
                results_df = process_leads(uploaded_file, on_progress=update_progress)

            status_text.empty()
            st.success(f"Done! Processed {len(results_df)} lead(s).")
            st.dataframe(results_df)

            csv_bytes = results_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download results as CSV",
                data=csv_bytes,
                file_name="output_leads.csv",
                mime="text/csv",
            )

        except ValueError as exc:
            # Validation errors from process_leads - these have friendly messages
            st.error(str(exc))
        except Exception:
            st.error(
                "Something went wrong while processing your leads. "
                "Please check your CSV and try again."
            )
