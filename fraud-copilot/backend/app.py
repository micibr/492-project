"""
FastAPI application for fraud detection system.
"""
import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from models import (
    CaseRequest, CaseResponse, BatchRequest, BatchResponse, 
    MetricsResponse, CaseResult, FraudDecision
)
from guardrails import apply_guardrails
from rules import analyze_transaction
from metrics import calculate_metrics


app = FastAPI(title="Fraud Detection API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "file://"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
transactions_data: List[Dict[str, Any]] = []
runs_dir = "runs"


def load_transactions():
    """Load transaction data from JSON file."""
    global transactions_data
    data_path = os.path.join("data", "transactions_v1.json")
    try:
        with open(data_path, "r") as f:
            transactions_data = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Transaction data not found")


def get_transaction_by_id(txn_id: str) -> Optional[Dict[str, Any]]:
    """Find transaction by ID."""
    return next((txn for txn in transactions_data if txn["txn_id"] == txn_id), None)


def generate_run_id() -> str:
    """Generate a unique run ID."""
    timestamp = datetime.now().isoformat()
    short_id = str(uuid.uuid4())[:8]
    return f"{timestamp}_{short_id}"


def write_audit_log(run_id: str, case_result: CaseResult):
    """Write case result to audit log file."""
    os.makedirs(runs_dir, exist_ok=True)
    log_file = os.path.join(runs_dir, f"{run_id}.jsonl")
    
    with open(log_file, "a") as f:
        f.write(json.dumps(case_result.dict()) + "\n")


def read_audit_log(run_id: str) -> List[CaseResult]:
    """Read all case results from audit log file."""
    log_file = os.path.join(runs_dir, f"{run_id}.jsonl")
    
    if not os.path.exists(log_file):
        return []
    
    results = []
    with open(log_file, "r") as f:
        for line in f:
            if line.strip():
                result_data = json.loads(line.strip())
                results.append(CaseResult(**result_data))
    
    return results


@app.on_event("startup")
async def startup_event():
    """Initialize the application."""
    load_transactions()


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Fraud Detection API is running", "version": "1.0.0"}


@app.post("/run_case", response_model=CaseResponse)
async def run_case(request: CaseRequest):
    """Process a single transaction case."""
    # Find transaction
    transaction = get_transaction_by_id(request.txn_id)
    if not transaction:
        raise HTTPException(status_code=404, detail=f"Transaction {request.txn_id} not found")
    
    # Generate run ID
    run_id = generate_run_id()
    
    # Apply guardrails
    masked_transaction, error_msg = apply_guardrails(transaction)
    if error_msg:
        # Handle refusal case
        decision = FraudDecision(
            decision="NEEDS_REVIEW",
            confidence=0.5,
            flags=[],
            explanation=f"Refusal: {error_msg}",
            latency_ms=50
        )
    else:
        # Analyze transaction
        decision = analyze_transaction(masked_transaction)
    
    # Create case result
    case_result = CaseResult(
        run_id=run_id,
        txn_id=request.txn_id,
        decision=decision.decision,
        confidence=decision.confidence,
        flags=decision.flags,
        latency_ms=decision.latency_ms,
        true_label=transaction["label"],
        ts=datetime.now().isoformat()
    )
    
    # Write to audit log
    write_audit_log(run_id, case_result)
    
    return CaseResponse(
        run_id=run_id,
        result=decision
    )


@app.post("/run_batch", response_model=BatchResponse)
async def run_batch(request: BatchRequest):
    """Process a batch of transactions."""
    # Use provided run_id or generate new one
    run_id = request.run_id or generate_run_id()
    
    # Determine transactions to process
    limit = min(request.limit, len(transactions_data))
    transactions_to_process = transactions_data[:limit]
    
    # Process transactions
    results = []
    for i, transaction in enumerate(transactions_to_process):
        # Apply guardrails
        masked_transaction, error_msg = apply_guardrails(transaction)
        
        if error_msg:
            # Handle refusal case
            decision = FraudDecision(
                decision="NEEDS_REVIEW",
                confidence=0.5,
                flags=[],
                explanation=f"Refusal: {error_msg}",
                latency_ms=50
            )
        else:
            # Analyze transaction
            decision = analyze_transaction(masked_transaction)
        
        # Create case result
        case_result = CaseResult(
            run_id=run_id,
            txn_id=transaction["txn_id"],
            decision=decision.decision,
            confidence=decision.confidence,
            flags=decision.flags,
            latency_ms=decision.latency_ms,
            true_label=transaction["label"],
            ts=datetime.now().isoformat()
        )
        
        # Write to audit log
        write_audit_log(run_id, case_result)
        results.append(case_result)
    
    # Calculate metrics
    metrics = calculate_metrics(results)
    
    # Return last 20 results for UI preview
    preview_results = results[-20:] if len(results) > 20 else results
    
    return BatchResponse(
        run_id=run_id,
        metrics=metrics,
        per_case=preview_results
    )


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics(run_id: str):
    """Get metrics for a specific run."""
    results = read_audit_log(run_id)
    if not results:
        raise HTTPException(status_code=404, detail=f"No results found for run {run_id}")
    
    metrics = calculate_metrics(results)
    return MetricsResponse(**metrics)


@app.get("/audit_log")
async def download_audit_log(run_id: str):
    """Download audit log file."""
    log_file = os.path.join(runs_dir, f"{run_id}.jsonl")
    
    if not os.path.exists(log_file):
        raise HTTPException(status_code=404, detail=f"Audit log not found for run {run_id}")
    
    return FileResponse(
        path=log_file,
        filename=f"audit_log_{run_id}.jsonl",
        media_type="application/json"
    )


@app.get("/transactions")
async def get_transactions():
    """Get all transactions (for debugging)."""
    return {"transactions": transactions_data, "count": len(transactions_data)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
