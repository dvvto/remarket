#!/bin/bash

# Script to generate Pydantic models from OpenAPI specification

set -e

echo "Generating models from OpenAPI specification..."

# Create output directory if it doesn't exist
mkdir -p app/generated

# Generate Pydantic models from OpenAPI spec
datamodel-codegen \
  --input src/main/resources/openapi/products-api.yaml \
  --output app/generated/models.py \
  --input-file-type openapi \
  --output-model-type pydantic_v2.BaseModel \
  --use-standard-collections \
  --use-schema-description \
  --field-constraints \
  --use-default \
  --enum-field-as-literal one

echo "Models generated successfully in app/generated/models.py"