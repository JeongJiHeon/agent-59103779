#!/bin/bash

# Code formatting script

set -e

echo "Formatting code..."

# Run black
black app tests

# Run isort
isort app tests

echo "Code formatting completed!"
