"""
Pydantic models for the fraud detection API.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class Transaction(BaseModel):
    """Transaction data model."""
    txn_id: str
    amount: float
    merchant: str
    timestamp: str  # ISO format
    device_id: str
    ip: str
    geo: str
    acct_id: str
    history: Dict[str, Any]
    label: Literal["FRAUD", "LEGIT"]


class CaseRequest(BaseModel):
    """Request to process a single transaction case."""
    txn_id: str


class BatchRequest(BaseModel):
    """Request to process a batch of transactions."""
    limit: Optional[int] = 200
    run_id: Optional[str] = None


class FraudDecision(BaseModel):
    """Fraud detection decision result."""
    decision: Literal["FRAUD", "LEGIT", "NEEDS_REVIEW"]
    confidence: float = Field(ge=0.0, le=1.0)
    flags: List[str] = []
    explanation: str = ""
    latency_ms: int


class CaseResult(BaseModel):
    """Complete result for a single case."""
    run_id: str
    txn_id: str
    decision: str
    confidence: float
    flags: List[str]
    latency_ms: int
    true_label: str
    ts: str


class CaseResponse(BaseModel):
    """Response for single case processing."""
    run_id: str
    result: FraudDecision


class BatchResponse(BaseModel):
    """Response for batch processing."""
    run_id: str
    metrics: Dict[str, Any]
    per_case: List[CaseResult]  # Last 20 results for UI preview


class MetricsResponse(BaseModel):
    """Computed metrics from audit log."""
    tp: int
    fp: int
    fn: int
    tn: int
    precision: float
    recall: float
    avg_latency_ms: float
    refusal_rate: float
