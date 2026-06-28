# Lead Gen Agent

Turns a spreadsheet of cold leads into personalized, ready-to-send email openers — automatically.

A small automation tool that takes a CSV of leads (`name`, `company`, `website`), visits each company's homepage, reads a short description of what they do, and uses an LLM to write a personalized one-line cold-email opener for each lead. Results are saved to a downloadable CSV. Includes a Streamlit web UI so non-technical users can upload a CSV, run the pipeline, and download results without touching the command line.

## Status

Working end-to-end. Opener generation runs on the Groq API (free tier), with a mock mode retained as an offline fallback for development.

## The business problem

Writing a genuinely personalized first line for every lead in a cold outreach campaign doesn't scale. Either you send generic openers that get ignored, or you spend hours manually researching each company just to write one sentence.

## The solution

Upload a CSV of leads. For each one, the tool visits the company's website, reads what they actually do, and uses an LLM to write a one-line opener that references their real business — not a generic template. Results come back as a downloadable CSV, ready to drop into your outreach tool of choice.

## What it does

1. Reads a CSV of leads (`name`, `company`, `website` columns required)
2. Validates the CSV before processing (so one bad file can't crash a run)
3. Fetches each company's homepage and extracts a short text description
4. Sends that description to the LLM to generate a one-line cold-email opener
5. Writes everything to an output CSV
6. Wraps all of the above in a Streamlit UI for upload / run / download

## Features

- Upload a CSV and get personalized openers back — no command line required
- Automatically researches each company by reading their homepage
- One bad row or dead website never crashes the whole batch — failures are isolated and reported per-lead
- Input validation catches malformed CSVs before any processing starts
- Respects target sites' `robots.txt` and rate-limits requests
- API keys and lead data are never hardcoded, logged, or committed to version control

## Screenshots

**Upload screen** — drag in a CSV and click one button:

![Upload screen](assets/screenshot-upload.png)

**Results table** — personalized openers generated for each lead:

![Results table](assets/screenshot-results.png)

## Tech stack

- **Python** — core pipeline logic
- **Streamlit** — web UI
- **Requests / BeautifulSoup** — website scraping
- **Pandas** — CSV handling
- **Groq API** (OpenAI-compatible) — LLM-generated openers

## Setup

1. Clone this repo and `cd` into it
2. Create a virtual environment:
   ```
   python -m venv venv
   ```
3. Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Copy the example env file and add your own free Groq API key (get one at console.groq.com):
   - Windows: `copy .env.example .env`
   - Mac/Linux: `cp .env.example .env`

## How to run

**Web UI (recommended):**
```
streamlit run app.py
```
Upload a CSV with `name`, `company`, and `website` columns, click **Generate Openers**, then download the results.

**Command line:**
```
python pipeline.py
```
Runs against `sample_leads.csv` and writes `output_leads.csv`.

## Responsible data handling

This tool processes real lead data (names, companies, websites). It:
- Only collects the fields needed to do the job
- Never logs full lead records to the console or to files
- Never commits lead data or output files to version control (see `.gitignore`)
- Respects each target website's `robots.txt` and applies rate-limiting when scraping, to avoid placing load on third-party servers

## Cost

Currently configured to use Groq's free tier (no cost). The code is provider-agnostic (OpenAI-compatible), so swapping to a paid provider later is a one-line config change if you need higher-volume usage.

## Future improvements

- Send generated openers directly via an email API
- Configurable opener tone/style per campaign
- Cache scraped company descriptions to avoid re-fetching on re-runs
