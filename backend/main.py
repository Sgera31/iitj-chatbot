from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from translation import get_translator
from rag_engine import get_rag_engine
from models import ChatRequest, ChatResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="IIT Jammu Unified Bot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

translator = get_translator()
rag = get_rag_engine()

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # 1. Input Processing
        english_query, detected_lang = translator.translate_to_english(request.message)
        target_lang = request.language if request.language else detected_lang
        logger.info(f"📥 Processing {target_lang} query: {request.message}")
        
        # 2. RAG Execution
        raw_answer = await rag.get_answer(english_query, target_lang=target_lang)
        
        # 3. Output Routing Logic
        # We trust Gemini's native output for these languages to keep the "vibe"
        native_mirror_langs = ["hinglish", "hi", "pa", "roman_hindi", "punjabi", "hindi"]
        
        if target_lang.lower() in native_mirror_langs:
            logger.info(f"⏩ Native Mirroring: {target_lang}")
            final_answer = raw_answer
        else:
            final_answer = translator.translate_back(raw_answer, target_lang)
        
        return ChatResponse(
            answer=final_answer,
            detected_language=target_lang,
            sources=[], # Populated in rag_engine if needed
            confidence=1.0,
            session_id=request.session_id
        )

    except Exception as e:
        logger.error(f"💥 Backend Error: {str(e)}")
        return ChatResponse(
            answer="Technical error occurred. Please try again.",
            detected_language="en",
            status="error"
        )