from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.model import ManipulationModel, TYPE_MODEL_PATH, SPAN_MODEL_PATH
from app.schemas import AnalyzeRequest, AnalyzeResponse

app = FastAPI(
    title="Manipulation Detection ML Service",
    description="ML microservice for detecting manipulation types and spans in Russian media texts.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = ManipulationModel()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "type_model_path": TYPE_MODEL_PATH,
        "span_model_path": SPAN_MODEL_PATH,
        "model_status": "loaded",
    }


@app.post("/predict", response_model=AnalyzeResponse)
def predict(request: AnalyzeRequest) -> AnalyzeResponse:
    text = request.text.replace("\ufeff", "").strip()

    if not text:
        raise HTTPException(status_code=400, detail="Text must not be empty")

    return model.predict(text)