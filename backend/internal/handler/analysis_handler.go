package handler

import (
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strconv"
	"strings"

	"github.com/go-chi/chi/v5"
	"github.com/jackc/pgx/v5"

	"manipulation-backend/internal/model"
	"manipulation-backend/internal/repository"
	"manipulation-backend/internal/service"
)

type AnalysisHandler struct {
	repo     *repository.AnalysisRepository
	mlClient *service.MLClient
	logger   *slog.Logger
}

func NewAnalysisHandler(repo *repository.AnalysisRepository, mlClient *service.MLClient, logger *slog.Logger) *AnalysisHandler {
	return &AnalysisHandler{
		repo:     repo,
		mlClient: mlClient,
		logger:   logger,
	}
}

func (h *AnalysisHandler) RegisterRoutes(r chi.Router) {
	r.Get("/health", h.Health)
	r.Post("/api/analyze", h.Analyze)
	r.Get("/api/history", h.ListHistory)
	r.Get("/api/history/{id}", h.GetHistoryItem)
}

func (h *AnalysisHandler) Health(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
}

func (h *AnalysisHandler) Analyze(w http.ResponseWriter, r *http.Request) {
	var req model.AnalyzeRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, model.ErrorResponse{Error: "Некорректное тело запроса"})
		return
	}

	req.Text = strings.TrimSpace(req.Text)
	if req.Text == "" {
		writeJSON(w, http.StatusBadRequest, model.ErrorResponse{Error: "Текст для анализа не может быть пустым"})
		return
	}

	if len([]rune(req.Text)) > 10_000 {
		writeJSON(w, http.StatusBadRequest, model.ErrorResponse{Error: "Текст слишком длинный. Максимум 10000 символов"})
		return
	}

	prediction, err := h.mlClient.Predict(r.Context(), req.Text)
	if err != nil {
		h.logger.Error("ml prediction failed", "error", err)
		writeJSON(w, http.StatusBadGateway, model.ErrorResponse{Error: "Не удалось получить результат от ML-сервиса"})
		return
	}

	created, err := h.repo.Create(r.Context(), req.Text, prediction)
	if err != nil {
		h.logger.Error("save analysis failed", "error", err)
		writeJSON(w, http.StatusInternalServerError, model.ErrorResponse{Error: "Не удалось сохранить результат анализа"})
		return
	}

	writeJSON(w, http.StatusCreated, created)
}

func (h *AnalysisHandler) ListHistory(w http.ResponseWriter, r *http.Request) {
	limit := 20
	if rawLimit := r.URL.Query().Get("limit"); rawLimit != "" {
		parsed, err := strconv.Atoi(rawLimit)
		if err != nil || parsed <= 0 || parsed > 100 {
			writeJSON(w, http.StatusBadRequest, model.ErrorResponse{Error: "Параметр limit должен быть числом от 1 до 100"})
			return
		}
		limit = parsed
	}

	items, err := h.repo.List(r.Context(), limit)
	if err != nil {
		h.logger.Error("list history failed", "error", err)
		writeJSON(w, http.StatusInternalServerError, model.ErrorResponse{Error: "Не удалось получить историю анализов"})
		return
	}

	writeJSON(w, http.StatusOK, items)
}

func (h *AnalysisHandler) GetHistoryItem(w http.ResponseWriter, r *http.Request) {
	rawID := chi.URLParam(r, "id")
	id, err := strconv.ParseInt(rawID, 10, 64)
	if err != nil || id <= 0 {
		writeJSON(w, http.StatusBadRequest, model.ErrorResponse{Error: "Некорректный идентификатор анализа"})
		return
	}

	item, err := h.repo.GetByID(r.Context(), id)
	if err != nil {
		if errors.Is(err, pgx.ErrNoRows) {
			writeJSON(w, http.StatusNotFound, model.ErrorResponse{Error: "Анализ не найден"})
			return
		}
		h.logger.Error("get history item failed", "error", err)
		writeJSON(w, http.StatusInternalServerError, model.ErrorResponse{Error: "Не удалось получить анализ"})
		return
	}

	writeJSON(w, http.StatusOK, item)
}

func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(value)
}
