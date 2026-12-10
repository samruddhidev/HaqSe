# ⚖️ HaqSe

**Apna haq, apni bhasha mein.** A voice-first AI assistant that helps rural citizens in India discover the government welfare schemes they are entitled to, in their own language.

🔗 **Live demo:** https://haqsev1.streamlit.app/

Built for the **Bharat Languages** hackathon track.

---

## 🧩 The problem

Eligible rural citizens in India, especially farmers, widows, elderly people and daily-wage workers, miss government welfare benefits they qualify for. Scheme information is in English or formal Hindi, spread across many portals, and hard to read.

People who speak only a local language or have low literacy cannot find out what they qualify for, which documents they need, or how to apply. They depend on paid middlemen, and a single missing document leads to a silent rejection.

## 💡 What HaqSe does

1. **Ask**: the user speaks in Marathi or Hindi; HaqSe asks simple follow-up questions by voice.
2. **Match**: a deterministic rules engine finds every scheme they qualify for.
3. **Prepare**: it lists the exact documents needed for each scheme.
4. **Apply**: it points them to the official source and next steps.

The LLM only **understands and speaks**. Eligibility is decided by transparent rules in `schemes.json`, so every result is explainable and verifiable.

## 👥 Who it works for

Farmers, daily-wage and domestic workers, women, pregnant mothers, widows and divorced women, elderly people, and people with disabilities. For users under 18, HaqSe suggests a parent or guardian check for the family.

## 📋 Schemes covered (prototype)

| Scheme | For |
|---|---|
| PM-Kisan Samman Nidhi | Farmer families |
| Indira Gandhi National Old Age Pension | Elderly (60+) from poor families |
| Indira Gandhi National Widow Pension | Widows (40–79) from poor families |
| Indira Gandhi National Disability Pension | People with severe disability |
| Sanjay Gandhi Niradhar Anudan Yojana (MH) | Widows, divorced women, disabled, destitute |
| Mukhyamantri Majhi Ladki Bahin Yojana (MH) | Women 21–65 from low-income families |
| PM Matru Vandana Yojana | Pregnant women |
| PM Ujjwala Yojana | Women from poor families without LPG |
| Ayushman Bharat PM-JAY | Poor families and everyone 70+ |
| e-Shram | Informal and daily-wage workers |
| PM Shram Yogi Maan-dhan | Low-income informal workers (18–40) |

> Scheme criteria are simplified for this prototype. Always confirm on the official scheme website.

## 🛠️ Tech stack

- **UI:** Streamlit
- **Speech-to-text:** Google Speech Recognition (Marathi `mr-IN`, Hindi `hi-IN`)
- **Language understanding:** Gemini API
- **Text-to-speech:** gTTS
- **Eligibility:** rule engine over `schemes.json`

## 📁 Project structure

```
HaqSe/
├── app.py            # Streamlit app: voice flow, questions, results
├── rules.py          # Eligibility engine + next-question logic
├── schemes.json      # Scheme rules, benefits, documents, official links
├── requirements.txt  # Python dependencies
└── README.md
```

## 🚀 Run locally

Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com), then:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
setx GEMINI_API_KEY "your_key"
python -m streamlit run app.py
```

On Mac/Linux, use `source venv/bin/activate` and `export GEMINI_API_KEY="your_key"` instead. On Windows, reopen the terminal after `setx`.

## ☁️ Deploy (Streamlit Community Cloud)

1. Fork this repo and go to [share.streamlit.io](https://share.streamlit.io).
2. Click **Create app** and select this repo, branch `main`, file `app.py`.
3. In **Advanced settings → Secrets**, add your key (format below).
4. Click **Deploy**. Every push to `main` redeploys automatically.

```toml
GEMINI_API_KEY = "your_key"
```

## 🔒 API key safety

- The API key is **never stored in this repo**. It is read from an environment variable or Streamlit Secrets.
- Never paste your key into `app.py` or commit it. `.gitignore` already excludes `.env` and `.streamlit/secrets.toml`.

## 🗺️ Roadmap

- **Document photo check:** OCR + mismatch detection (e.g. name on Aadhaar vs bank passbook) to prevent silent rejections
- **Rejection explainer:** photograph a rejection letter, hear why and how to fix it
- **Family mode:** check schemes for every family member in one go
- **Nearest help point:** CSC / gram panchayat locator
- **Indic models:** Bhashini / AI4Bharat for dialect-level speech
- **More access:** WhatsApp bot and IVR for feature-phone users
- **More languages and states**

## 👩‍💻 Team

- Samruddhi Jain ([@samruddhidev](https://github.com/samruddhidev))
