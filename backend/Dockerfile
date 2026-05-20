FROM golang:1.25.10-alpine AS builder

WORKDIR /app

COPY go.mod go.sum* ./

RUN go mod download

COPY . .

RUN CGO_ENABLED=0 GOOS=linux go build -o /bin/backend ./cmd/server

FROM alpine:3.20

WORKDIR /app

COPY --from=builder /bin/backend /app/backend

EXPOSE 8080

CMD ["/app/backend"]