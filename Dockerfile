# Base Python image
FROM python:3.14-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install project dependencies, including testing dependencies
RUN uv sync --locked --dev --no-install-project

# Copy source code
COPY src/ ./src/

# Copy sample input data
COPY data/ ./data/

# Copy automated tests
COPY tests/ ./tests/

# Create the output directory
RUN mkdir -p /app/output

# Run the ETL pipeline
CMD ["uv", "run", "--no-sync", "python", "src/pipeline.py"]