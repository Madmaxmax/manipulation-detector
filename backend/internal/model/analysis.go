package model

import "time"

type AnalyzeRequest struct {
	Text string `json:"text"`
}

type ScoreLabels struct {
	InformationalSemantic  float64 `json:"informational_semantic"`
	EmotionalPsychological float64 `json:"emotional_psychological"`
	RhetoricalLinguistic   float64 `json:"rhetorical_linguistic"`
}

type Span struct {
	Start int      `json:"start"`
	End   int      `json:"end"`
	Text  string   `json:"text"`
	Label string   `json:"label"`
	Score *float64 `json:"score,omitempty"`
}

type PredictionResult struct {
	Labels        ScoreLabels `json:"labels"`
	DetectedTypes []string    `json:"detected_types"`
	Spans         []Span      `json:"spans"`
}

type AnalysisResponse struct {
	ID        int64            `json:"id"`
	Text      string           `json:"text"`
	Result    PredictionResult `json:"result"`
	CreatedAt time.Time        `json:"created_at"`
}

type HistoryItem struct {
	ID        int64            `json:"id"`
	Text      string           `json:"text"`
	Result    PredictionResult `json:"result"`
	CreatedAt time.Time        `json:"created_at"`
}

type ErrorResponse struct {
	Error string `json:"error"`
}
