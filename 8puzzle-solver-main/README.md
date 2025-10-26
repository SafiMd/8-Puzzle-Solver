# 8-Puzzle Solver

A monorepo containing a React frontend and Flask backend for solving the 8-puzzle problem using A* algorithm.

## Project Structure

- `frontend/` - React + Vite + TypeScript + Tailwind CSS
- `backend/` - Flask API with A* solver
- `docs/` - IEEE paper documentation (LaTeX)
- `media/` - Demo assets and screenshots
- `tests/` - API tests (pytest)

## Quick Start

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

- `POST /api/solve` - Solve 8-puzzle board
  - Input: `{ "start": [1,2,3,4,5,6,7,8,0] }`
  - Output: `{ "steps": [...], "expanded": 123, "cost": 15 }`

## Development

Run tests:
```bash
cd backend && python -m pytest
cd frontend && npm run test
```
