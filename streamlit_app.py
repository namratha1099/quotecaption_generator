"""Streamlit web app for writers.

Run locally:  streamlit run streamlit_app.py
"""

from __future__ import annotations

import os

import streamlit as st

# On Streamlit Community Cloud, keys are stored as "secrets". Copy them into
# environment variables so app/config.py reads them the same way as a local .env.
try:
    for key, value in st.secrets.items():
        if isinstance(value, (str, int, float)):
            os.environ.setdefault(key, str(value))
except Exception:
    pass  # no secrets file locally: .env is used instead

from app.config import get_settings  # noqa: E402
from app.generator import GenerationError, UnsafeInputError, build_generator  # noqa: E402
from app.llm_client import LLMError  # noqa: E402
from app.schemas import FeedbackRequest, GenerateRequest  # noqa: E402
from app.storage import Storage  # noqa: E402

st.set_page_config(page_title="Quote & Caption Generator", page_icon="\u270d\ufe0f", layout="centered")


@st.cache_resource
def load_services():
    settings = get_settings()
    return build_generator(settings), Storage(settings.db_path), settings


generator, storage, settings = load_services()

st.title("Quote & Caption Generator")
st.caption(f"Original quotes, a caption and hashtags in seconds. Model: {settings.model} "
           f"({settings.provider}) \u00b7 prompt {settings.prompt_version}")

with st.form("generate"):
    theme = st.text_input("Theme", placeholder="letting go, first rain, old friends\u2026")
    col1, col2 = st.columns(2)
    mood = col1.selectbox("Mood", ["reflective", "bittersweet", "hopeful", "nostalgic",
                                   "calm", "fierce", "romantic", "melancholic"])
    voice = col2.selectbox("Brand voice", ["poetic", "calm", "bold"])
    creativity = st.slider("Creativity", 0.0, 1.5, 0.8, 0.1,
                           help="Higher = more surprising, lower = safer and more predictable")
    submitted = st.form_submit_button("Generate", type="primary", width="stretch")

if submitted:
    try:
        request = GenerateRequest(theme=theme, mood=mood, voice=voice, creativity=creativity)
    except ValueError:
        st.warning("Please enter a theme of at least 2 characters.")
        st.stop()
    with st.spinner("Writing\u2026"):
        try:
            result = generator.generate(request)
            storage.save_generation(request, result)
            st.session_state["result"] = result
            st.session_state["voted"] = False
        except UnsafeInputError as error:
            st.error(f"That theme isn't allowed for brand pages. {error}")
        except GenerationError as error:
            st.error(str(error))
        except LLMError as error:
            st.error(f"Can't reach the model. Is Ollama running, or is your API key set? \n\n{error}")

result = st.session_state.get("result")
if result:
    copied = {match.quote_index: match for match in result.flags.possible_copies}

    st.subheader("Quotes")
    for index, quote in enumerate(result.quotes):
        st.code(quote, language=None, wrap_lines=True)  # code blocks have a copy button
        if index in copied:
            st.warning(f"Too close to a known quote: \u201c{copied[index].matched_quote}\u201d "
                       f"(similarity {copied[index].score:.0%}). Don't publish this one.")

    st.subheader("Caption")
    st.code(result.caption, language=None, wrap_lines=True)

    st.subheader("Hashtags")
    st.code(" ".join(result.hashtags), language=None, wrap_lines=True)

    st.caption(f"Generated in {result.latency_ms / 1000:.1f}s \u00b7 request {result.request_id}")

    if not st.session_state.get("voted"):
        st.write("Was this useful?")
        up, down, _ = st.columns([1, 1, 4])
        for button, rating in ((up, "up"), (down, "down")):
            if button.button("\U0001F44D" if rating == "up" else "\U0001F44E", key=rating):
                storage.save_feedback(FeedbackRequest(request_id=result.request_id, rating=rating))
                st.session_state["voted"] = True
                st.rerun()
    else:
        st.success("Thanks for the feedback!")
