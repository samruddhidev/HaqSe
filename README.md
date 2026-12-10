# ⚖️ HaqSe

**Apna haq, apni bhasha mein.** A voice-first assistant that helps rural citizens in India discover the government welfare schemes they are entitled to, in their own language.

Built for the **Bharat Languages** hackathon track.

## The problem
Eligible farmers, widows, elderly people and daily-wage workers miss welfare benefits because scheme information is in English or formal Hindi, scattered across portals, and hard to read. They depend on paid middlemen, and one missing document leads to a silent rejection.

## What HaqSe does
1. **Ask**: the user speaks in Marathi or Hindi; HaqSe asks simple follow-up questions by voice.
2. **Match**: a deterministic rules engine finds every scheme they qualify for.
3. **Prepare**: it lists the exact documents needed for each scheme.
4. **Apply**: it points them to the official source and next steps.

The LLM only **understands and speaks**. Eligibility is decided by transparent rules in `schemes.json`, so every result is explainable and verifiable.

## Schemes covered (prototype)
PM-Kisan, Old Age / Widow / Disability Pensions (NSAP), Sanjay Gandhi Niradhar Anudan Yojana, Majhi Ladki Bahin Yojana, PM Matru Vandana Yojana, PM Ujjwala Yojana, Ayushman Bharat PM-JAY, e-Shram, PM Shram Yogi Maan-dhan.

## Tech stack
- **UI:** Streamlit
- **Speech-to-text:** Google Speech Recognition (mr-IN, hi-IN)
- **Language understanding:** Gemini API
- **Text-to-speech:** gTTS
- **Eligibility:** rule engine over `schemes.json`

## Run locally
```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
set GEMINI_API_KEY=your_key    # or setx / export
python -m streamlit run app.py
```

## Roadmap
- Document photo check (OCR + mismatch detection) to prevent silent rejections
- Rejection-letter explainer, family mode, nearest help point (CSC)
- Bhashini / AI4Bharat models for dialect-level speech
- WhatsApp and IVR access for feature-phone users

> Scheme criteria are simplified for the prototype. Always confirm on the official scheme website.
