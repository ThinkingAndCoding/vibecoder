#!/usr/bin/env bash
set -euo pipefail

echo "=== vibecoder Example Workflow ==="
echo ""

# Init a lightweight-layered project
echo "1. Initializing lightweight-layered project..."
vibecoder init --project-name demo-service --package-name com.gaia.demo --architecture-mode lightweight-layered
echo ""

# Generate a REST endpoint
echo "2. Generating REST endpoint for 'order'..."
vibecoder generate --project-path ./demo-service --template-name rest-endpoint --resource-name order
echo ""

# Generate DTO/Assembler
echo "3. Generating DTO/Assembler for 'order'..."
vibecoder generate --project-path ./demo-service --template-name dto-assembler --resource-name order
echo ""

# Run rule check
echo "4. Running rule check..."
vibecoder check --project-path ./demo-service
echo ""

# Init a full-ddd project
echo "5. Initializing full-ddd project..."
vibecoder init --project-name ddd-service --package-name com.gaia.ddd --architecture-mode full-ddd
echo ""

# Generate in full-ddd
echo "6. Generating REST endpoint for 'product'..."
vibecoder generate --project-path ./ddd-service --template-name rest-endpoint --resource-name product
echo ""

# Check full-ddd
echo "7. Running rule check on full-ddd project..."
vibecoder check --project-path ./ddd-service
echo ""

echo "=== All steps completed successfully! ==="
