#!/bin/bash

# Linting script

set -e

echo "Running linters..."

# Run flake8
flake8 app tests --max-line-length=100 --extend-ignore=E203,W503

# Run mypy
mypy app --ignore-missing-imports

echo "Linting completed!"
