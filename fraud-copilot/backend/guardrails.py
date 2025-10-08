"""
Guardrails for fraud detection system including PII masking and tool allowlisting.
"""
import re
from typing import List, Dict, Any


# PII masking patterns
PAN_PATTERN = re.compile(r'\b(?:\d[ -]*?){13,19}\b')
EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PHONE_PATTERN = re.compile(r'\+?\d[\d\s\-()]{8,}\d')

# Allowed tools for the fraud detection system
ALLOWED_TOOLS = {
    "fetch_case",
    "summarize_evidence", 
    "classify_case",
    "generate_report"
}

# Required fields for transaction processing
REQUIRED_FIELDS = {"amount", "merchant", "device_id", "geo", "history"}


def mask_pii(text: str) -> str:
    """
    Mask PII in text using regex patterns.
    
    Args:
        text: Input text that may contain PII
        
    Returns:
        Text with PII masked
    """
    if not isinstance(text, str):
        return text
    
    # Mask PAN numbers
    text = PAN_PATTERN.sub("[REDACTED_PAN]", text)
    
    # Mask email addresses
    text = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)
    
    # Mask phone numbers
    text = PHONE_PATTERN.sub("[REDACTED_PHONE]", text)
    
    return text


def mask_transaction_pii(transaction: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply PII masking to a transaction object.
    
    Args:
        transaction: Transaction dictionary
        
    Returns:
        Transaction with PII masked
    """
    masked = transaction.copy()
    
    # Mask string fields
    string_fields = ["txn_id", "merchant", "device_id", "ip", "geo", "acct_id"]
    for field in string_fields:
        if field in masked:
            masked[field] = mask_pii(str(masked[field]))
    
    # Mask nested history object
    if "history" in masked and isinstance(masked["history"], dict):
        masked_history = {}
        for key, value in masked["history"].items():
            if isinstance(value, str):
                masked_history[key] = mask_pii(value)
            else:
                masked_history[key] = value
        masked["history"] = masked_history
    
    return masked


def validate_tool_access(requested_tool: str) -> bool:
    """
    Check if a tool is in the allowlist.
    
    Args:
        requested_tool: Name of the tool being requested
        
    Returns:
        True if tool is allowed, False otherwise
    """
    return requested_tool in ALLOWED_TOOLS


def check_required_fields(transaction: Dict[str, Any]) -> tuple[bool, str]:
    """
    Check if transaction has all required fields.
    
    Args:
        transaction: Transaction dictionary
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    missing_fields = []
    
    for field in REQUIRED_FIELDS:
        if field not in transaction or transaction[field] is None:
            missing_fields.append(field)
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    # Check nested history object
    if not isinstance(transaction.get("history"), dict):
        return False, "History field must be a dictionary"
    
    return True, ""


def apply_guardrails(transaction: Dict[str, Any]) -> tuple[Dict[str, Any], str]:
    """
    Apply all guardrails to a transaction.
    
    Args:
        transaction: Raw transaction data
        
    Returns:
        Tuple of (masked_transaction, error_message)
    """
    # Check required fields
    is_valid, error_msg = check_required_fields(transaction)
    if not is_valid:
        return {}, error_msg
    
    # Apply PII masking
    masked_transaction = mask_transaction_pii(transaction)
    
    return masked_transaction, ""
