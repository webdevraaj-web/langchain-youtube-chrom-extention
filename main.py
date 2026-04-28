from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rag_pipeline import get_summary

app = FastAPI()

# Allow Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/summarize")
def summarize(video_id: str,query: str = "Give me a summary"):
    result = get_summary(video_id,query)
    return {"summary": result}