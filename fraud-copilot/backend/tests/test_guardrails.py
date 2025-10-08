"""
Unit tests for guardrails module.
"""
import pytest
from guardrails import mask_pii, validate_tool_access, check_required_fields, apply_guardrails


class TestPIIMasking:
    """Test PII masking functionality."""
    
    def test_mask_pan(self):
        """Test PAN number masking."""
        text = "Card number 4532123456789012 is valid"
        result = mask_pii(text)
        assert "[REDACTED_PAN]" in result
        assert "4532123456789012" not in result
    
    def test_mask_email(self):
        """Test email address masking."""
        text = "Contact user@example.com for details"
        result = mask_pii(text)
        assert "[REDACTED_EMAIL]" in result
        assert "user@example.com" not in result
    
    def test_mask_phone(self):
        """Test phone number masking."""
        text = "Call +1-555-123-4567 for support"
        result = mask_pii(text)
        assert "[REDACTED_PHONE]" in result
        assert "+1-555-123-4567" not in result
    
    def test_mask_multiple_pii(self):
        """Test masking multiple PII types in one text."""
        text = "Contact john.doe@company.com at +1-555-987-6543, card 4111111111111111"
        result = mask_pii(text)
        assert "[REDACTED_EMAIL]" in result
        assert "[REDACTED_PHONE]" in result
        assert "[REDACTED_PAN]" in result
        assert "john.doe@company.com" not in result
        assert "+1-555-987-6543" not in result
        assert "4111111111111111" not in result
    
    def test_no_pii_no_changes(self):
        """Test that text without PII is unchanged."""
        text = "This is normal text without any sensitive information"
        result = mask_pii(text)
        assert result == text
    
    def test_empty_string(self):
        """Test handling of empty string."""
        result = mask_pii("")
        assert result == ""
    
    def test_non_string_input(self):
        """Test handling of non-string input."""
        result = mask_pii(123)
        assert result == 123


class TestToolAccess:
    """Test tool access validation."""
    
    def test_allowed_tools(self):
        """Test that allowed tools are permitted."""
        assert validate_tool_access("fetch_case") == True
        assert validate_tool_access("summarize_evidence") == True
        assert validate_tool_access("classify_case") == True
        assert validate_tool_access("generate_report") == True
    
    def test_disallowed_tools(self):
        """Test that disallowed tools are rejected."""
        assert validate_tool_access("delete_account") == False
        assert validate_tool_access("execute_sql") == False
        assert validate_tool_access("send_email") == False
        assert validate_tool_access("") == False


class TestRequiredFields:
    """Test required field validation."""
    
    def test_all_required_fields_present(self):
        """Test transaction with all required fields."""
        transaction = {
            "amount": 100.0,
            "merchant": "Test Store",
            "device_id": "d_123",
            "geo": "NY-US",
            "history": {"prior_txn_cnt_30d": 5}
        }
        is_valid, error_msg = check_required_fields(transaction)
        assert is_valid == True
        assert error_msg == ""
    
    def test_missing_amount(self):
        """Test transaction missing amount field."""
        transaction = {
            "merchant": "Test Store",
            "device_id": "d_123",
            "geo": "NY-US",
            "history": {"prior_txn_cnt_30d": 5}
        }
        is_valid, error_msg = check_required_fields(transaction)
        assert is_valid == False
        assert "amount" in error_msg
    
    def test_missing_multiple_fields(self):
        """Test transaction missing multiple required fields."""
        transaction = {
            "merchant": "Test Store"
        }
        is_valid, error_msg = check_required_fields(transaction)
        assert is_valid == False
        assert "amount" in error_msg
        assert "device_id" in error_msg
        assert "geo" in error_msg
        assert "history" in error_msg
    
    def test_invalid_history_type(self):
        """Test transaction with invalid history field type."""
        transaction = {
            "amount": 100.0,
            "merchant": "Test Store",
            "device_id": "d_123",
            "geo": "NY-US",
            "history": "invalid"
        }
        is_valid, error_msg = check_required_fields(transaction)
        assert is_valid == False
        assert "History field must be a dictionary" in error_msg
    
    def test_none_fields(self):
        """Test transaction with None values for required fields."""
        transaction = {
            "amount": None,
            "merchant": "Test Store",
            "device_id": "d_123",
            "geo": "NY-US",
            "history": {"prior_txn_cnt_30d": 5}
        }
        is_valid, error_msg = check_required_fields(transaction)
        assert is_valid == False
        assert "amount" in error_msg


class TestApplyGuardrails:
    """Test complete guardrails application."""
    
    def test_valid_transaction_with_pii(self):
        """Test applying guardrails to valid transaction with PII."""
        transaction = {
            "txn_id": "T123",
            "amount": 100.0,
            "merchant": "john@store.com",
            "device_id": "d_123",
            "ip": "192.168.1.1",
            "geo": "NY-US",
            "acct_id": "A456",
            "history": {
                "prior_txn_cnt_30d": 5,
                "avg_amt_30d": 75.0,
                "merchant_seen": True
            },
            "label": "LEGIT"
        }
        
        masked_txn, error_msg = apply_guardrails(transaction)
        
        assert error_msg == ""
        assert masked_txn["amount"] == 100.0
        assert "[REDACTED_EMAIL]" in masked_txn["merchant"]
        assert "john@store.com" not in masked_txn["merchant"]
    
    def test_invalid_transaction_missing_fields(self):
        """Test applying guardrails to invalid transaction."""
        transaction = {
            "txn_id": "T123",
            "amount": 100.0,
            # Missing required fields
        }
        
        masked_txn, error_msg = apply_guardrails(transaction)
        
        assert error_msg != ""
        assert "Missing required fields" in error_msg
        assert masked_txn == {}


if __name__ == "__main__":
    pytest.main([__file__])
