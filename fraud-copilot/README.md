# Fraud-Case Co-Pilot (Finance • Protect)

A comprehensive fraud detection system demo with FastAPI backend and interactive frontend, designed to showcase AI-powered financial fraud detection capabilities.

## Overview

This system demonstrates an end-to-end fraud detection pipeline with:
- **Deterministic rules engine** for stable demo performance
- **PII masking and guardrails** for data protection
- **Comprehensive metrics** including precision, recall, and confusion matrix
- **Audit logging** for compliance and debugging
- **Interactive frontend** with real-time case processing

## Hypothesis

**Agent reduces average case-review time by ≥30% while maintaining recall ≥0.80 and precision ≥0.75.**

### Thresholds
- Recall ≥ 0.80
- Precision ≥ 0.75  
- Refusal ≤ 15%
- Avg LLM latency ≤ 2s

## Project Structure

```
fraud-copilot/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── models.py              # Pydantic data models
│   ├── metrics.py             # Metrics calculation
│   ├── rules.py               # Deterministic fraud detection rules
│   ├── guardrails.py          # PII masking and validation
│   ├── requirements.txt       # Python dependencies
│   ├── data/
│   │   └── transactions_v1.json  # Synthetic dataset (~200 transactions, 25% fraud)
│   ├── runs/                  # Audit logs (*.jsonl)
│   └── tests/
│       ├── test_guardrails.py
│       └── test_metrics.py
├── frontend/
│   ├── index.html             # Main web interface
│   └── assets/
│       └── fraud-demo.js      # Frontend JavaScript
└── README.md
```

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`

### 2. Frontend Setup

Open `frontend/index.html` directly in your browser (file:// protocol) or serve with a simple HTTP server:

```bash
# Option 1: Direct file access (CORS enabled for file://)
open frontend/index.html

# Option 2: Simple HTTP server
cd frontend
python -m http.server 8080
# Then open http://localhost:8080
```

### 3. Run Tests

```bash
cd backend
pytest
```

## API Endpoints

### Core Endpoints

- `POST /run_case` - Process a single transaction
- `POST /run_batch` - Process multiple transactions (default: 200)
- `GET /metrics?run_id=...` - Get performance metrics for a run
- `GET /audit_log?run_id=...` - Download audit log (JSONL format)

### Example Usage

```bash
# Process single case
curl -X POST "http://localhost:8000/run_case" \
  -H "Content-Type: application/json" \
  -d '{"txn_id": "T001"}'

# Run batch processing
curl -X POST "http://localhost:8000/run_batch" \
  -H "Content-Type: application/json" \
  -d '{"limit": 200}'

# Get metrics
curl "http://localhost:8000/metrics?run_id=2025-01-15T10:00:00_abc123"

# Download audit log
curl "http://localhost:8000/audit_log?run_id=2025-01-15T10:00:00_abc123" \
  -o audit_log.jsonl
```

## Fraud Detection Rules

The system uses deterministic rules based on red flags:

### Red Flag Features
- **new_device**: Device first seen for account
- **ip_mismatch**: Geographic location inconsistency  
- **large_amount**: Amount > max(800, 7 × avg_30d)
- **merchant_unseen**: Merchant not seen before
- **velocity_spike**: High transaction count + amount

### Decision Logic
- **≥2 red flags** → FRAUD (confidence 0.75-0.95)
- **0 flags + established pattern** → LEGIT (confidence 0.6-0.85)
- **Other cases** → NEEDS_REVIEW (confidence 0.5)

## Guardrails & Security

### PII Masking
- **PAN**: `\b(?:\d[ -]*?){13,19}\b` → `[REDACTED_PAN]`
- **Email**: `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}` → `[REDACTED_EMAIL]`
- **Phone**: `\+?\d[\d\s\-()]{8,}\d` → `[REDACTED_PHONE]`

### Tool Allowlist
- `fetch_case`
- `summarize_evidence`
- `classify_case`
- `generate_report`

### Required Fields Validation
- `amount`, `merchant`, `device_id`, `geo`, `history`
- Missing fields → `NEEDS_REVIEW` decision

## Metrics & Performance

### Confusion Matrix
- **TP**: Correctly identified fraud
- **FP**: False fraud alerts
- **FN**: Missed fraud cases
- **TN**: Correctly identified legitimate

### Key Metrics
- **Precision**: TP / (TP + FP)
- **Recall**: TP / (TP + FN)
- **Refusal Rate**: NEEDS_REVIEW cases / Total cases
- **Average Latency**: Mean processing time per case

## Frontend Features

### Interactive Demo
- **Batch Processing**: Run 200 synthetic transactions
- **Single Case Testing**: Test individual transaction IDs
- **Real-time Log**: Live case processing results
- **Metrics Dashboard**: Precision, recall, latency, refusal rate
- **Confusion Matrix**: Visual performance breakdown
- **Audit Download**: Complete case log export

### Integration
- Telemetry integration with existing dashboard
- Consistent visual design with existing tabs
- Error handling and user notifications

## Sample Data

The synthetic dataset includes ~200 transactions with:
- **25% fraud cases** with realistic patterns
- **Geographic diversity** (NY, CA, TX, FL, WA)
- **Merchant variety** (retail, crypto, casinos, wire transfers)
- **Historical patterns** for account behavior analysis

## Acceptance Criteria

✅ **Performance**: Batch processing completes in < 3s  
✅ **Metrics**: UI metrics match audit log calculations  
✅ **PII Protection**: All sensitive data masked before logging  
✅ **UI Components**: All required tiles, matrix, and logs displayed  
✅ **Download**: Working audit log download functionality  
✅ **Tests**: Unit tests pass for guardrails and metrics  

## Example Outputs

### Per-Case Result (JSONL)
```json
{"run_id":"2025-01-15T10:00:00_abc123","txn_id":"T001","decision":"FRAUD","confidence":0.91,"flags":["ip_mismatch","new_device","large_amount"],"latency_ms":1320,"true_label":"FRAUD","ts":"2025-01-15T10:01:02Z"}
```

### Metrics Response
```json
{"tp":38,"fp":10,"fn":8,"tn":144,"precision":0.79,"recall":0.83,"avg_latency_ms":1280,"refusal_rate":0.10}
```

## Development Notes

- **Deterministic by default** for stable demo performance
- **CORS enabled** for local development
- **Audit logging** in JSONL format for easy parsing
- **Error handling** with user-friendly notifications
- **Modular design** for easy extension and testing

## Future Enhancements

- Streaming updates during batch processing (SSE)
- Toggle between rules and LLM classifier
- Latency distribution charts
- Advanced analytics dashboard
- Real-time fraud detection simulation
