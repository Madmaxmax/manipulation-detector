from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000, description="Text for manipulation analysis")


class SpanResult(BaseModel):
    start: int
    end: int
    text: str
    label: str
    score: Optional[float] = None


class AnalyzeResponse(BaseModel):
    labels: Dict[str, float]
    detected_types: List[str]
    spans: List[SpanResult] = Field(default_factory=list)