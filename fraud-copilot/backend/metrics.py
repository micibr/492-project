"""
Metrics calculation for fraud detection system.
"""
from typing import List, Dict, Any
from models import CaseResult


def calculate_confusion_matrix(results: List[CaseResult]) -> Dict[str, int]:
    """
    Calculate confusion matrix from case results.
    
    Args:
        results: List of case results with decisions and true labels
        
    Returns:
        Dictionary with tp, fp, fn, tn counts
    """
    tp = fp = fn = tn = 0
    
    for result in results:
        decision = result.decision
        true_label = result.true_label
        
        if decision == "FRAUD" and true_label == "FRAUD":
            tp += 1
        elif decision == "FRAUD" and true_label == "LEGIT":
            fp += 1
        elif decision == "LEGIT" and true_label == "FRAUD":
            fn += 1
        elif decision == "LEGIT" and true_label == "LEGIT":
            tn += 1
        # Note: NEEDS_REVIEW cases are not counted in confusion matrix
    
    return {
        "tp": tp,
        "fp": fp, 
        "fn": fn,
        "tn": tn
    }


def calculate_precision_recall(tp: int, fp: int, fn: int, tn: int) -> tuple[float, float]:
    """
    Calculate precision and recall from confusion matrix values.
    
    Args:
        tp: True positives
        fp: False positives
        fn: False negatives
        tn: True negatives
        
    Returns:
        Tuple of (precision, recall)
    """
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    
    return precision, recall


def calculate_metrics(results: List[CaseResult]) -> Dict[str, Any]:
    """
    Calculate comprehensive metrics from case results.
    
    Args:
        results: List of case results
        
    Returns:
        Dictionary with all calculated metrics
    """
    if not results:
        return {
            "tp": 0, "fp": 0, "fn": 0, "tn": 0,
            "precision": 0.0, "recall": 0.0,
            "avg_latency_ms": 0.0, "refusal_rate": 0.0
        }
    
    # Calculate confusion matrix
    cm = calculate_confusion_matrix(results)
    tp, fp, fn, tn = cm["tp"], cm["fp"], cm["fn"], cm["tn"]
    
    # Calculate precision and recall
    precision, recall = calculate_precision_recall(tp, fp, fn, tn)
    
    # Calculate average latency
    total_latency = sum(result.latency_ms for result in results)
    avg_latency_ms = total_latency / len(results) if results else 0.0
    
    # Calculate refusal rate (NEEDS_REVIEW cases)
    refusal_count = sum(1 for result in results if result.decision == "NEEDS_REVIEW")
    refusal_rate = refusal_count / len(results) if results else 0.0
    
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "avg_latency_ms": round(avg_latency_ms, 1),
        "refusal_rate": round(refusal_rate, 3)
    }


def validate_metrics(metrics: Dict[str, Any]) -> bool:
    """
    Validate that calculated metrics are reasonable.
    
    Args:
        metrics: Calculated metrics dictionary
        
    Returns:
        True if metrics are valid, False otherwise
    """
    # Check that counts are non-negative
    if any(metrics[key] < 0 for key in ["tp", "fp", "fn", "tn"]):
        return False
    
    # Check that precision and recall are in valid range
    if not (0.0 <= metrics["precision"] <= 1.0):
        return False
    if not (0.0 <= metrics["recall"] <= 1.0):
        return False
    
    # Check that refusal rate is in valid range
    if not (0.0 <= metrics["refusal_rate"] <= 1.0):
        return False
    
    # Check that latency is non-negative
    if metrics["avg_latency_ms"] < 0:
        return False
    
    return True
