# syntax=docker/dockerfile:1

# ---------------------------------------------------------------
# CosmicWatch — Multi-stage Dockerfile
#   Stage 1: Build the Next.js dashboard
#   Stage 2: Run the Python ETL pipeline + serve the dashboard
# ---------------------------------------------------------------

ARG NODE_IMAGE=node:24-alpine
ARG PYTHON_IMAGE=python:3.11-slim

# ===============================================================
# Stage 1 — Dashboard build
# ===============================================================
FROM ${NODE_IMAGE} AS dashboard-builder
WORKDIR /app

# Install dependencies (separate layer for caching)
COPY package.json bun.lock ./
RUN corepack enable && bun install --frozen-lockfile

# Copy source and build
COPY . .
RUN npm run build

# ===============================================================
# Stage 2 — Python pipeline + runtime
# ===============================================================
FROM ${PYTHON_IMAGE} AS runner
WORKDIR /app

# System dependencies for better-sqlite3 (native module)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY cosmicwatch_pipeline/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy built dashboard from stage 1
COPY --from=dashboard-builder /app/.next ./.next
COPY --from=dashboard-builder /app/node_modules ./node_modules
COPY --from=dashboard-builder /app/package.json ./package.json
COPY --from=dashboard-builder /app/src ./src
COPY --from=dashboard-builder /app/public ./public
COPY --from=dashboard-builder /app/tsconfig.json ./tsconfig.json
COPY --from=dashboard-builder /app/tailwind.config.ts ./tailwind.config.ts
COPY --from=dashboard-builder /app/components.json ./components.json

# Copy pipeline code and data
COPY cosmicwatch_pipeline/ ./cosmicwatch_pipeline/
COPY db/ ./db/

# Environment
ENV DATABASE_URL="file:./db/cosmicwatch.db"
ENV NODE_ENV=production
ENV PORT=3000

EXPOSE 3000

# Default: run the dashboard
CMD ["npm", "start"]