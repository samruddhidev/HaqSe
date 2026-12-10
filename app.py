import hashlib, io, json, os
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from google import genai
from rules import FIELDS, UNKNOWN, match, next_missing_field

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
LANGS = {"मराठी": ("mr", "mr-IN", "Marathi"), "हिंदी": ("hi", "hi-IN", "Hindi")}
INTRO = "intro"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def llm(prompt, as_json=False):
    cfg = {"response_mime_type": "application/json"} if as_json else None
    r = client.models.generate_content(model=MODEL, contents=prompt, config=cfg)
    return json.loads(r.text) if as_json else r.text.strip()


def speak(text, lang):
    buf = io.BytesIO()
    gTTS(text, lang=lang).write_to_fp(buf)
    st.audio(buf.getvalue(), format="audio/mp3", autoplay=True)


def transcribe(audio_bytes, locale):
    r = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(audio_bytes)) as src:
        return r.recognize_google(r.record(src), language=locale)


def ask_question(field, lang_name):
    if field == INTRO:
        goal = ("a short introduction: their age, whether they are a man or woman, "
                "what work they do, and about their family. Greet them warmly first")
    else:
        goal = f"{FIELDS[field][1]}. Mention the possible answers if that helps"
    return llm(f"You help rural people with low literacy find government schemes. "
               f"In very simple, warm, spoken {lang_name}, ask ONE short, respectful question "
               f"to find out {goal}. Do not assume their gender, marital status or situation. "
               f"Tell them they can say 'I don't know'. Output only the question.")


def extract(answer, field, profile):
    types = {k: v[0] for k, v in FIELDS.items()}
    asked = "an introduction about themselves" if field == INTRO else FIELDS[field][1]
    data = llm(f"""A person answered a question about {asked}.
Answer (Marathi/Hindi/English/mixed): "{answer}"
Already known: {json.dumps(profile, ensure_ascii=False)}
Allowed keys and values: {json.dumps(types)}
Return ONLY a JSON object with every key you can confidently fill from this answer.
Only fill a key if the answer clearly says it; never guess.
annual_income = whole household income in rupees per year (convert monthly/daily if needed).
If they say they don't know the asked thing, set that key to "unknown".""", as_json=True)
    return {k: v for k, v in data.items() if k in FIELDS and v is not None}


def status_label(s):
    return "✅ Eligible" if s["status"] == "eligible" else "🟡 Likely eligible, confirm at the office"


# ---------- UI ----------
st.set_page_config(page_title="HaqSe", page_icon="⚖️")
st.title("⚖️ HaqSe")
st.caption("Apna haq, apni bhasha mein. Speak in your language and find every scheme you're entitled to.")

lang_label = st.sidebar.radio("भाषा / Language", list(LANGS))
tts_lang, locale, lang_name = LANGS[lang_label]
if st.sidebar.button("Start over"):
    st.session_state.clear()
    st.rerun()

ss = st.session_state
for k, v in {"profile": {}, "chat": [], "field": None, "last_audio": None, "tries": {},
             "to_speak": None, "started": False, "summary": None}.items():
    ss.setdefault(k, v)


def ask(field):
    ss.field = field
    if field:
        q = ask_question(field, lang_name)
        ss.chat.append(("assistant", q))
        ss.to_speak = q


if not ss.started:
    ss.started = True
    ask(INTRO)

for role, msg in ss.chat:
    st.chat_message(role).write(msg)
if ss.to_speak:
    speak(ss.to_speak, tts_lang)
    ss.to_speak = None

if ss.field:
    audio = st.audio_input("🎤 Tap and speak your answer")
    typed = st.chat_input("…or type here")
    answer = typed
    if audio and not typed:
        h = hashlib.md5(audio.getvalue()).hexdigest()
        if h != ss.last_audio:
            ss.last_audio = h
            try:
                answer = transcribe(audio.getvalue(), locale)
            except Exception:
                st.warning("Couldn't catch that. Speak again, or type your answer.")
    if answer:
        ss.chat.append(("user", answer))
        ss.profile.update(extract(answer, ss.field, ss.profile))
        # if the asked thing still isn't answered, ask once more, then move on
        if ss.field != INTRO and ss.field not in ss.profile:
            ss.tries[ss.field] = ss.tries.get(ss.field, 0) + 1
            if ss.tries[ss.field] >= 2:
                ss.profile[ss.field] = UNKNOWN
        ask(next_missing_field(ss.profile))
        st.rerun()
else:
    schemes = match(ss.profile)
    age = ss.profile.get("age")
    minor = isinstance(age, (int, float)) and age < 18
    if ss.summary is None:
        brief = [(s["name"], s["benefit"], s["status"]) for s in schemes]
        ss.summary = llm(
            f"In very simple spoken {lang_name}, 4-6 short sentences, tell the person which "
            f"government schemes they can get and what they get. 'maybe' means they should confirm "
            f"at the office. Then say the documents are listed on screen. "
            f"{'They are under 18: gently say most schemes are applied for by a parent or guardian, so a parent can use this app for the family. ' if minor else ''}"
            f"Schemes: {json.dumps(brief, ensure_ascii=False)}. If the list is empty, gently say "
            f"nothing matched right now and suggest the gram panchayat or nearest CSC.")
        speak(ss.summary, tts_lang)
    st.success(ss.summary)
    for s in schemes:
        with st.expander(f"{s['name']}  ·  {status_label(s)}"):
            st.write(f"**Who it's for:** {s['for']}")
            st.write(f"**What you get:** {s['benefit']}")
            st.write("**Documents to keep ready:**")
            for d in s["documents"]:
                st.write(f"- {d}")
            st.markdown(f"[Official site]({s['source']})")

with st.sidebar.expander("Debug: profile so far"):
    st.json(ss.profile)
