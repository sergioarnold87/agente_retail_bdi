# Multi-Agent Retail System (BDI & OODA)
An autonomous retail management system using a **BDI (Belief-Desire-Intention)** agent for inventory and an **OODA Loop** agent for dynamic pricing.

## Stack
- **Storage:** MinIO (Docker)
- **Logic:** Python (boto3, loguru)
- **Architecture:** Multi-Agent System (MAS)

## Setup
1. Start MinIO via Docker.
2. Run `python3 setup_env.py`.
3. Run `python3 orquestador.py`.
