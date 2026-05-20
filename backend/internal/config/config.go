package config

import (
	"os"
	"time"
)

type Config struct {
	HTTPAddr     string
	DatabaseURL  string
	MLServiceURL string
	MLTimeout    time.Duration
}

func Load() Config {
	return Config{
		HTTPAddr:     getEnv("HTTP_ADDR", ":8080"),
		DatabaseURL:  getEnv("DATABASE_URL", "postgres://postgres:postgres@localhost:5432/manipulation_db?sslmode=disable"),
		MLServiceURL: getEnv("ML_SERVICE_URL", "http://localhost:8000"),
		MLTimeout:    15 * time.Second,
	}
}

func getEnv(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
