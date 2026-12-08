# Sentiment Analysis (Streamlit + Hugging Face)

Classifies comments as POSITIVE or NEGATIVE with
`distilbert/distilbert-base-uncased-finetuned-sst-2-english`.

## Run locally
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # optional: add your HF_TOKEN
streamlit run app.py
```

## Token (optional but recommended)
Create a read token at https://huggingface.co/settings/tokens.
Locally put it in `.env` as `HF_TOKEN=...`.
On Streamlit Cloud: App settings > Secrets, add `HF_TOKEN = "hf_..."`.

## Limits
English only, max 512 tokens per comment, no neutral class, sarcasm can fool it.
