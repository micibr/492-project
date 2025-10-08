"""
Deterministic fraud detection rules for stable demo performance.
"""
import time
from typing import Dict, List, Any, Tuple
from models import FraudDecision


def analyze_transaction(transaction: Dict[str, Any]) -> FraudDecision:
    """
    Analyze a transaction using deterministic rules.
    
    Args:
        transaction: Transaction data with required fields
        
    Returns:
        FraudDecision with decision, confidence, flags, and explanation
    """
    start_time = time.time()
    
    # Extract features
    amount = transaction.get("amount", 0)
    device_id = transaction.get("device_id", "")
    ip = transaction.get("ip", "")
    geo = transaction.get("geo", "")
    history = transaction.get("history", {})
    
    # Calculate red flag features
    flags = []
    
    # New device flag
    prior_txn_cnt = history.get("prior_txn_cnt_30d", 0)
    merchant_seen = history.get("merchant_seen", True)
    avg_amt_30d = history.get("avg_amt_30d", 0)
    
    if prior_txn_cnt == 0 or not merchant_seen:
        flags.append("new_device")
    
    # IP mismatch flag (synthetic - simulate geo inconsistency)
    if geo and geo not in ["NY-US", "CA-US", "TX-US", "FL-US", "WA-US"]:
        flags.append("ip_mismatch")
    
    # Large amount flag
    if avg_amt_30d > 0 and amount > max(800, 7 * avg_amt_30d):
        flags.append("large_amount")
    
    # Merchant unseen flag
    if not merchant_seen:
        flags.append("merchant_unseen")
    
    # Velocity spike flag
    if prior_txn_cnt > 20 and amount > 300:
        flags.append("velocity_spike")
    
    # Decision logic
    num_flags = len(flags)
    
    if num_flags >= 2:
        # High confidence fraud
        confidence = min(0.95, 0.75 + (num_flags - 2) * 0.05)
        decision = "FRAUD"
        explanation = f"Multiple red flags detected: {', '.join(flags)}"
    elif num_flags == 0 and prior_txn_cnt > 5 and merchant_seen and avg_amt_30d > 0:
        # Low risk legitimate transaction
        confidence = 0.6 + (prior_txn_cnt / 100) * 0.25  # 0.6 to 0.85
        decision = "LEGIT"
        explanation = "No red flags detected, established account pattern"
    else:
        # Needs review
        confidence = 0.5
        decision = "NEEDS_REVIEW"
        explanation = f"Uncertain case: {num_flags} red flags, limited history"
    
    # Calculate latency
    latency_ms = int((time.time() - start_time) * 1000)
    
    return FraudDecision(
        decision=decision,
        confidence=confidence,
        flags=flags,
        explanation=explanation,
        latency_ms=latency_ms
    )


def summarize_evidence(transaction: Dict[str, Any], flags: List[str]) -> str:
    """
    Generate a summary of evidence for the transaction.
    
    Args:
        transaction: Transaction data
        flags: List of triggered flags
        
    Returns:
        Evidence summary string
    """
    amount = transaction.get("amount", 0)
    merchant = transaction.get("merchant", "")
    geo = transaction.get("geo", "")
    history = transaction.get("history", {})
    
    evidence_parts = [
        f"Transaction amount: ${amount:,.2f}",
        f"Merchant: {merchant}",
        f"Location: {geo}",
        f"30-day history: {history.get('prior_txn_cnt_30d', 0)} transactions, avg ${history.get('avg_amt_30d', 0):,.2f}"
    ]
    
    if flags:
        evidence_parts.append(f"Red flags: {', '.join(flags)}")
    
    return "; ".join(evidence_parts)
