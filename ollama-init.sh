#!/bin/sh
set -eu

echo "Waiting for Ollama API..."
until curl -fsS http://ollama:11434/api/tags >/dev/null; do
  sleep 2
done

echo "Pulling main model: ${OLLAMA_MODEL}"
curl -fsS http://ollama:11434/api/pull \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"${OLLAMA_MODEL}\",\"stream\":false}"

echo "Pulling embedding model: ${OLLAMA_EMBEDDING_MODEL}"
curl -fsS http://ollama:11434/api/pull \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"${OLLAMA_EMBEDDING_MODEL}\",\"stream\":false}"

echo "Available models:"
curl -fsS http://ollama:11434/api/tags
echo
echo "Ollama init completed."