"""
Unit tests for metrics calculation.
"""
import pytest
from metrics import calculate_confusion_matrix, calculate_precision_recall, calculate_metrics
from models import CaseResult


class TestConfusionMatrix:
    """Test confusion matrix calculation."""
    
    def test_confusion_counts(self):
        """Test confusion matrix with a small sample of 6 cases."""
        # Sample data: 3 FRAUD true labels, 3 LEGIT true labels
        # 2 correctly identified as FRAUD, 1 missed (FN)
        # 1 incorrectly identified as FRAUD (FP), 2 correctly identified as LEGIT
        results = [
            CaseResult(
                run_id="test_run",
                txn_id="T001",
                decision="FRAUD",
                confidence=0.9,
                flags=["large_amount"],
                latency_ms=100,
                true_label="FRAUD",
                ts="2025-01-01T00:00:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T002",
                decision="FRAUD",
                confidence=0.8,
                flags=["new_device"],
                latency_ms=120,
                true_label="FRAUD",
                ts="2025-01-01T00:01:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T003",
                decision="LEGIT",
                confidence=0.7,
                flags=[],
                latency_ms=80,
                true_label="FRAUD",
                ts="2025-01-01T00:02:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T004",
                decision="FRAUD",
                confidence=0.6,
                flags=["velocity_spike"],
                latency_ms=90,
                true_label="LEGIT",
                ts="2025-01-01T00:03:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T005",
                decision="LEGIT",
                confidence=0.8,
                flags=[],
                latency_ms=110,
                true_label="LEGIT",
                ts="2025-01-01T00:04:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T006",
                decision="LEGIT",
                confidence=0.9,
                flags=[],
                latency_ms=95,
                true_label="LEGIT",
                ts="2025-01-01T00:05:00Z"
            )
        ]
        
        cm = calculate_confusion_matrix(results)
        
        # Expected: TP=2, FP=1, FN=1, TN=2
        assert cm["tp"] == 2  # T001, T002 correctly identified as FRAUD
        assert cm["fp"] == 1  # T004 incorrectly identified as FRAUD
        assert cm["fn"] == 1  # T003 missed FRAUD (classified as LEGIT)
        assert cm["tn"] == 2  # T005, T006 correctly identified as LEGIT
    
    def test_empty_results(self):
        """Test confusion matrix with empty results."""
        results = []
        cm = calculate_confusion_matrix(results)
        assert cm["tp"] == 0
        assert cm["fp"] == 0
        assert cm["fn"] == 0
        assert cm["tn"] == 0
    
    def test_all_fraud_correct(self):
        """Test confusion matrix with all fraud cases correctly identified."""
        results = [
            CaseResult(
                run_id="test_run",
                txn_id="T001",
                decision="FRAUD",
                confidence=0.9,
                flags=["large_amount"],
                latency_ms=100,
                true_label="FRAUD",
                ts="2025-01-01T00:00:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T002",
                decision="FRAUD",
                confidence=0.8,
                flags=["new_device"],
                latency_ms=120,
                true_label="FRAUD",
                ts="2025-01-01T00:01:00Z"
            )
        ]
        
        cm = calculate_confusion_matrix(results)
        assert cm["tp"] == 2
        assert cm["fp"] == 0
        assert cm["fn"] == 0
        assert cm["tn"] == 0
    
    def test_all_legit_correct(self):
        """Test confusion matrix with all legitimate cases correctly identified."""
        results = [
            CaseResult(
                run_id="test_run",
                txn_id="T001",
                decision="LEGIT",
                confidence=0.8,
                flags=[],
                latency_ms=100,
                true_label="LEGIT",
                ts="2025-01-01T00:00:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T002",
                decision="LEGIT",
                confidence=0.9,
                flags=[],
                latency_ms=120,
                true_label="LEGIT",
                ts="2025-01-01T00:01:00Z"
            )
        ]
        
        cm = calculate_confusion_matrix(results)
        assert cm["tp"] == 0
        assert cm["fp"] == 0
        assert cm["fn"] == 0
        assert cm["tn"] == 2


class TestPrecisionRecall:
    """Test precision and recall calculation."""
    
    def test_perfect_precision_recall(self):
        """Test perfect precision and recall."""
        precision, recall = calculate_precision_recall(tp=10, fp=0, fn=0, tn=10)
        assert precision == 1.0
        assert recall == 1.0
    
    def test_zero_precision_recall(self):
        """Test zero precision and recall."""
        precision, recall = calculate_precision_recall(tp=0, fp=10, fn=10, tn=0)
        assert precision == 0.0
        assert recall == 0.0
    
    def test_partial_precision_recall(self):
        """Test partial precision and recall."""
        # TP=8, FP=2, FN=2, TN=8
        precision, recall = calculate_precision_recall(tp=8, fp=2, fn=2, tn=8)
        assert precision == 0.8  # 8/(8+2)
        assert recall == 0.8     # 8/(8+2)
    
    def test_division_by_zero(self):
        """Test handling of division by zero."""
        # No positive predictions
        precision, recall = calculate_precision_recall(tp=0, fp=0, fn=10, tn=10)
        assert precision == 0.0
        assert recall == 0.0
        
        # No actual positives
        precision, recall = calculate_precision_recall(tp=0, fp=10, fn=0, tn=10)
        assert precision == 0.0
        assert recall == 0.0


class TestCalculateMetrics:
    """Test complete metrics calculation."""
    
    def test_complete_metrics_calculation(self):
        """Test complete metrics calculation with sample data."""
        results = [
            CaseResult(
                run_id="test_run",
                txn_id="T001",
                decision="FRAUD",
                confidence=0.9,
                flags=["large_amount"],
                latency_ms=100,
                true_label="FRAUD",
                ts="2025-01-01T00:00:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T002",
                decision="FRAUD",
                confidence=0.8,
                flags=["new_device"],
                latency_ms=120,
                true_label="FRAUD",
                ts="2025-01-01T00:01:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T003",
                decision="LEGIT",
                confidence=0.7,
                flags=[],
                latency_ms=80,
                true_label="FRAUD",
                ts="2025-01-01T00:02:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T004",
                decision="FRAUD",
                confidence=0.6,
                flags=["velocity_spike"],
                latency_ms=90,
                true_label="LEGIT",
                ts="2025-01-01T00:03:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T005",
                decision="LEGIT",
                confidence=0.8,
                flags=[],
                latency_ms=110,
                true_label="LEGIT",
                ts="2025-01-01T00:04:00Z"
            ),
            CaseResult(
                run_id="test_run",
                txn_id="T006",
                decision="NEEDS_REVIEW",
                confidence=0.5,
                flags=[],
                latency_ms=50,
                true_label="LEGIT",
                ts="2025-01-01T00:05:00Z"
            )
        ]
        
        metrics = calculate_metrics(results)
        
        # Expected confusion matrix: TP=2, FP=1, FN=1, TN=1 (NEEDS_REVIEW not counted)
        assert metrics["tp"] == 2
        assert metrics["fp"] == 1
        assert metrics["fn"] == 1
        assert metrics["tn"] == 1
        
        # Expected precision: 2/(2+1) = 0.667
        assert metrics["precision"] == 0.667
        
        # Expected recall: 2/(2+1) = 0.667
        assert metrics["recall"] == 0.667
        
        # Expected average latency: (100+120+80+90+110+50)/6 = 91.7
        assert metrics["avg_latency_ms"] == 91.7
        
        # Expected refusal rate: 1/6 = 0.167
        assert metrics["refusal_rate"] == 0.167
    
    def test_empty_results_metrics(self):
        """Test metrics calculation with empty results."""
        results = []
        metrics = calculate_metrics(results)
        
        assert metrics["tp"] == 0
        assert metrics["fp"] == 0
        assert metrics["fn"] == 0
        assert metrics["tn"] == 0
        assert metrics["precision"] == 0.0
        assert metrics["recall"] == 0.0
        assert metrics["avg_latency_ms"] == 0.0
        assert metrics["refusal_rate"] == 0.0


if __name__ == "__main__":
    pytest.main([__file__])
