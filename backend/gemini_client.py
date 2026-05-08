import os
import asyncio
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

# Few-shot examples showing the expected tone/script for each language
LANGUAGE_EXAMPLES = {
    "hinglish": (
        "HINGLISH (Roman script — Hindi words written in English letters, mixed with English). "
        "Example Q: 'Fee kitni hogi BTech ki?' "
        "Example A: 'BTech ki fees approximately ₹2.5 lakh per semester hoti hai. "
        "Isme tuition fee, hostel, aur mess charges sab include hain. "
        "SC/ST students ko fee waiver bhi milta hai. Koi aur sawaal ho toh poochho!'"
    ),
    "hi": (
        "शुद्ध हिंदी में देवनागरी लिपि में उत्तर दें। "
        "उदाहरण: 'IIT जम्मू में बी.टेक की फीस लगभग ₹2.5 लाख प्रति सेमेस्टर है।'"
    ),
    "pa": (
        "ਪੰਜਾਬੀ ਵਿੱਚ ਗੁਰਮੁਖੀ ਲਿਪੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ। "
        "ਉਦਾਹਰਣ: 'IIT ਜੰਮੂ ਵਿੱਚ ਬੀ.ਟੈਕ ਦੀ ਫੀਸ ਲਗਭਗ ₹2.5 ਲੱਖ ਪ੍ਰਤੀ ਸਮੈਸਟਰ ਹੈ।'"
    ),
    "en": (
        "ENGLISH only. Do NOT use Hindi, Hinglish, or any other language. "
        "Example A: 'The BTech fee at IIT Jammu is approximately ₹2.5 lakh per semester.'"
    ),
}


class GeminiClient:
    def __init__(self):
        """
        Initializes the Gemini Client using the Google GenAI SDK.
        Make sure GEMINI_API_KEY is set in your .env file.
        """
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_id = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")

        if not self.api_key:
            logger.error("❌ GEMINI_API_KEY not found in environment variables!")

        self.client = genai.Client(api_key=self.api_key)

    async def generate_response(self, query: str, context: str, target_lang: str = "en"):
        """
        Generates a grounded response based on the provided RAG context.
        """
        lang_key = target_lang.lower()

        # Get language-specific instruction with few-shot example
        if lang_key in LANGUAGE_EXAMPLES:
            lang_instruction = LANGUAGE_EXAMPLES[lang_key]
        else:
            lang_instruction = (
                f"Respond in {target_lang.upper()} language only. "
                "Do not use English or Hindi unless the target language is one of them."
            )

        # System instructions
        instruction = (
            "You are the Official IIT Jammu Knowledge Bot. "
            f"Current Date: April 17, 2026.\n\n"
            f"=== LANGUAGE RULE (STRICTLY FOLLOW) ===\n"
            f"{lang_instruction}\n"
            f"=========================================\n\n"
            "CONTENT INSTRUCTIONS:\n"
            "1. Answer ONLY using the provided Context below.\n"
            "2. Extract names (HODs/Director), fees, and deadlines precisely.\n"
            "3. If context is thin, summarize what is available — don't make things up.\n"
            "4. Keep a warm, helpful tone matching the user's style.\n"
            "5. Never say 'I don't know' unless the context is completely empty."
        )

        # Closing tag reinforces the target language one more time
        lang_tag = {
            "hinglish": "HINGLISH MEIN JAWAB",
            "hi":       "हिंदी में उत्तर",
            "pa":       "ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ",
            "en":       "ANSWER IN ENGLISH",
        }.get(lang_key, f"ANSWER IN {target_lang.upper()}")

        full_prompt = (
            f"SYSTEM:\n{instruction}\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"USER QUERY: {query}\n\n"
            f"{lang_tag}:"
        )

        # Retry logic for rate limits (429 errors)
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.3,  # Slightly higher for natural language style
                        max_output_tokens=1000
                    )
                )

                if not response.text:
                    return "Information not found."

                # Clean label prefix if model prepends one (e.g., "ANSWER: ...")
                clean_ans = response.text.strip()
                first_line = clean_ans.split("\n")[0]
                if ":" in first_line and len(first_line) < 40:
                    clean_ans = clean_ans.split(":", 1)[-1].strip()

                return clean_ans

            except Exception as e:
                if "429" in str(e) and attempt < max_retries - 1:
                    wait_time = 10
                    logger.warning(f"⚠️ Quota hit. Retrying in {wait_time}s... (Attempt {attempt + 1})")
                    await asyncio.sleep(wait_time)
                    continue

                logger.error(f"❌ Gemini Error: {e}")
                return "Bhai, server side thoda traffic hai ya technical issue. Please thodi der baad try karein."


def get_gemini_client():
    """Helper function to provide the GeminiClient instance to other modules."""
    return GeminiClient()
