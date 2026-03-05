# How to Run: Denial Prediction Dashboard (v2.0)

Follow these steps to launch the enhanced Executive Denial Prediction Dashboard.

## 1. Prerequisites

Ensure you have Python 3.9+ installed and a valid OpenAI API Key.

## 2. Environment Setup

Clone/open the repository and install dependencies:

```bash
pip install -r requirements.txt
```

Verify your `.env` file contains:

```env
OPENAI_API_KEY=your_key_here
```

## 3. Launching the App

Run the Streamlit server from the project root:

```bash
streamlit run app.py
```

## 4. Using the Dashboard

1.  **Start with Strategic Intent**: Review the first tab to align on _why_ CMS mining matters.
2.  **Upload Rule Change**: In the sidebar, upload the provided `sample_cms_rule.txt.txt` (or a real 2025 PDF).
3.  **Explore Risks**: Navigate to **Executive Overview** to see the simulated $ Revenue at Risk.
4.  **Deep Dive**: Click on the 📊 expanders to see the "What & Why" behind each metric.
5.  **AI Assistant**: Go to **AI Intelligence** to ask "What is our cardiology exposure?"

## 5. File Structure

- `app.py`: Main UI and Narrative logic.
- `simulation_engine.py`: Impact calculation and RAG scoring.
- `branding.css`: Premium white theme definitions.
- `Data/`: Sample claims, denials, and CMS rule templates.
