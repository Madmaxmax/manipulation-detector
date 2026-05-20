package service

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"

	"manipulation-backend/internal/model"
)

type MLClient struct {
	baseURL    string
	httpClient *http.Client
}

func NewMLClient(baseURL string, timeout time.Duration) *MLClient {
	return &MLClient{
		baseURL: strings.TrimRight(baseURL, "/"),
		httpClient: &http.Client{
			Timeout: timeout,
		},
	}
}

func (c *MLClient) Predict(ctx context.Context, text string) (model.PredictionResult, error) {
	payload := model.AnalyzeRequest{Text: text}

	body, err := json.Marshal(payload)
	if err != nil {
		return model.PredictionResult{}, fmt.Errorf("marshal ml request: %w", err)
	}

	req, err := http.NewRequestWithContext(ctx, http.MethodPost, c.baseURL+"/predict", bytes.NewReader(body))
	if err != nil {
		return model.PredictionResult{}, fmt.Errorf("create ml request: %w", err)
	}
	req.Header.Set("Content-Type", "application/json")

	resp, err := c.httpClient.Do(req)
	if err != nil {
		return model.PredictionResult{}, fmt.Errorf("call ml service: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return model.PredictionResult{}, fmt.Errorf("ml service returned status %d", resp.StatusCode)
	}

	var result model.PredictionResult
	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return model.PredictionResult{}, fmt.Errorf("decode ml response: %w", err)
	}

	if result.Spans == nil {
		result.Spans = []model.Span{}
	}
	if result.DetectedTypes == nil {
		result.DetectedTypes = []string{}
	}

	return result, nil
}
