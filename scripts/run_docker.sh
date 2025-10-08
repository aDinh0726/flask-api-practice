#!/usr/bin/env bash
# Runs the Flask API application on Docker

docker run -dp 5000:5000 -w /app -v "$(pwd):/app" -e flask-smorest-api
