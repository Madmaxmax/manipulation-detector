package repository

import (
	"context"
	"encoding/json"
	"fmt"

	"github.com/jackc/pgx/v5/pgxpool"

	"manipulation-backend/internal/model"
)

type AnalysisRepository struct {
	pool *pgxpool.Pool
}

func NewAnalysisRepository(pool *pgxpool.Pool) *AnalysisRepository {
	return &AnalysisRepository{pool: pool}
}

func (r *AnalysisRepository) Create(ctx context.Context, text string, result model.PredictionResult) (model.AnalysisResponse, error) {
	resultJSON, err := json.Marshal(result)
	if err != nil {
		return model.AnalysisResponse{}, fmt.Errorf("marshal prediction result: %w", err)
	}

	var item model.AnalysisResponse
	var rawResult []byte

	err = r.pool.QueryRow(ctx, `
		INSERT INTO analysis_requests (input_text, result_json)
		VALUES ($1, $2)
		RETURNING id, input_text, result_json, created_at
	`, text, resultJSON).Scan(&item.ID, &item.Text, &rawResult, &item.CreatedAt)
	if err != nil {
		return model.AnalysisResponse{}, fmt.Errorf("insert analysis request: %w", err)
	}

	if err := json.Unmarshal(rawResult, &item.Result); err != nil {
		return model.AnalysisResponse{}, fmt.Errorf("unmarshal saved prediction result: %w", err)
	}

	return item, nil
}

func (r *AnalysisRepository) List(ctx context.Context, limit int) ([]model.HistoryItem, error) {
	rows, err := r.pool.Query(ctx, `
		SELECT id, input_text, result_json, created_at
		FROM analysis_requests
		ORDER BY created_at DESC
		LIMIT $1
	`, limit)
	if err != nil {
		return nil, fmt.Errorf("query analysis history: %w", err)
	}
	defer rows.Close()

	items := make([]model.HistoryItem, 0)
	for rows.Next() {
		var item model.HistoryItem
		var rawResult []byte

		if err := rows.Scan(&item.ID, &item.Text, &rawResult, &item.CreatedAt); err != nil {
			return nil, fmt.Errorf("scan analysis history row: %w", err)
		}

		if err := json.Unmarshal(rawResult, &item.Result); err != nil {
			return nil, fmt.Errorf("unmarshal history result: %w", err)
		}

		items = append(items, item)
	}

	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("iterate analysis history: %w", err)
	}

	return items, nil
}

func (r *AnalysisRepository) GetByID(ctx context.Context, id int64) (model.HistoryItem, error) {
	var item model.HistoryItem
	var rawResult []byte

	err := r.pool.QueryRow(ctx, `
		SELECT id, input_text, result_json, created_at
		FROM analysis_requests
		WHERE id = $1
	`, id).Scan(&item.ID, &item.Text, &rawResult, &item.CreatedAt)
	if err != nil {
		return model.HistoryItem{}, fmt.Errorf("get analysis by id: %w", err)
	}

	if err := json.Unmarshal(rawResult, &item.Result); err != nil {
		return model.HistoryItem{}, fmt.Errorf("unmarshal analysis result: %w", err)
	}

	return item, nil
}
