/**
 * Fraud Detection Demo Frontend JavaScript
 */

// Global state for fraud demo
let currentRunId = null;
let metricsData = null;

// API base URL
const API_BASE = 'http://localhost:8000';

/**
 * Utility functions
 */
function formatTimestamp(isoString) {
    return new Date(isoString).toLocaleString();
}

function formatConfidence(confidence) {
    return (confidence * 100).toFixed(1) + '%';
}

function formatLatency(latencyMs) {
    return latencyMs + 'ms';
}

function getDecisionBadgeClass(decision) {
    switch (decision) {
        case 'FRAUD': return 'badge risk-high';
        case 'LEGIT': return 'badge risk-low';
        case 'NEEDS_REVIEW': return 'badge risk-med';
        default: return 'badge';
    }
}

/**
 * API calls
 */
async function runSingleCase(txnId) {
    try {
        const response = await fetch(`${API_BASE}/run_case`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ txn_id: txnId })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('Error running single case:', error);
        throw error;
    }
}

async function runBatch(limit = 200) {
    try {
        const response = await fetch(`${API_BASE}/run_batch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ limit: limit })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('Error running batch:', error);
        throw error;
    }
}

async function fetchMetrics(runId) {
    try {
        const response = await fetch(`${API_BASE}/metrics?run_id=${encodeURIComponent(runId)}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('Error fetching metrics:', error);
        throw error;
    }
}

async function downloadAuditLog(runId) {
    try {
        const response = await fetch(`${API_BASE}/audit_log?run_id=${encodeURIComponent(runId)}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `audit_log_${runId}.jsonl`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Error downloading audit log:', error);
        throw error;
    }
}

/**
 * UI update functions
 */
function updateLiveLog(cases) {
    const tbody = document.querySelector('#fraudLogTable tbody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    // Show last 20 cases
    const recentCases = cases.slice(-20).reverse();
    
    recentCases.forEach(caseItem => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${formatTimestamp(caseItem.ts)}</td>
            <td>${caseItem.txn_id}</td>
            <td><span class="${getDecisionBadgeClass(caseItem.decision)}">${caseItem.decision}</span></td>
            <td>${formatConfidence(caseItem.confidence)}</td>
            <td>${caseItem.flags.join(', ') || '-'}</td>
            <td>${formatLatency(caseItem.latency_ms)}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateMetricsTiles(metrics) {
    // Update precision tile
    const precisionEl = document.querySelector('#fraudPrecision');
    if (precisionEl) {
        precisionEl.textContent = (metrics.precision * 100).toFixed(1) + '%';
    }
    
    // Update recall tile
    const recallEl = document.querySelector('#fraudRecall');
    if (recallEl) {
        recallEl.textContent = (metrics.recall * 100).toFixed(1) + '%';
    }
    
    // Update average latency tile
    const latencyEl = document.querySelector('#fraudLatency');
    if (latencyEl) {
        latencyEl.textContent = metrics.avg_latency_ms.toFixed(1) + 'ms';
    }
    
    // Update refusal rate tile
    const refusalEl = document.querySelector('#fraudRefusal');
    if (refusalEl) {
        refusalEl.textContent = (metrics.refusal_rate * 100).toFixed(1) + '%';
    }
}

function updateConfusionMatrix(metrics) {
    const matrixBody = document.querySelector('#confusionMatrix tbody');
    if (!matrixBody) return;
    
    matrixBody.innerHTML = `
        <tr>
            <td>True Positives (TP)</td>
            <td>${metrics.tp}</td>
        </tr>
        <tr>
            <td>False Positives (FP)</td>
            <td>${metrics.fp}</td>
        </tr>
        <tr>
            <td>False Negatives (FN)</td>
            <td>${metrics.fn}</td>
        </tr>
        <tr>
            <td>True Negatives (TN)</td>
            <td>${metrics.tn}</td>
        </tr>
    `;
}

function showError(message) {
    // Create error notification
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-notification';
    errorDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--danger);
        color: white;
        padding: 12px 16px;
        border-radius: 8px;
        z-index: 1000;
        max-width: 400px;
    `;
    errorDiv.textContent = message;
    
    document.body.appendChild(errorDiv);
    
    // Remove after 5 seconds
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, 5000);
}

function showSuccess(message) {
    // Create success notification
    const successDiv = document.createElement('div');
    successDiv.className = 'success-notification';
    successDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--ok);
        color: white;
        padding: 12px 16px;
        border-radius: 8px;
        z-index: 1000;
        max-width: 400px;
    `;
    successDiv.textContent = message;
    
    document.body.appendChild(successDiv);
    
    // Remove after 3 seconds
    setTimeout(() => {
        if (successDiv.parentNode) {
            successDiv.parentNode.removeChild(successDiv);
        }
    }, 3000);
}

/**
 * Event handlers
 */
async function handleRunBatch() {
    const button = document.querySelector('#runBatchBtn');
    if (!button) return;
    
    button.disabled = true;
    button.textContent = 'Running...';
    
    try {
        const result = await runBatch(200);
        currentRunId = result.run_id;
        metricsData = result.metrics;
        
        // Update UI with results
        updateLiveLog(result.per_case);
        updateMetricsTiles(result.metrics);
        updateConfusionMatrix(result.metrics);
        
        // Add telemetry
        if (window.__telemetryAdd) {
            window.__telemetryAdd('batch', 'Fraud detection batch completed', 
                `Processed ${result.per_case.length} cases, precision: ${(result.metrics.precision * 100).toFixed(1)}%`);
        }
        
        showSuccess(`Batch completed! Run ID: ${currentRunId}`);
        
    } catch (error) {
        showError(`Failed to run batch: ${error.message}`);
        console.error('Batch run failed:', error);
    } finally {
        button.disabled = false;
        button.textContent = 'Run Batch (200)';
    }
}

async function handleRunSingle() {
    const input = document.querySelector('#singleTxnInput');
    const button = document.querySelector('#runSingleBtn');
    
    if (!input || !button) return;
    
    const txnId = input.value.trim();
    if (!txnId) {
        showError('Please enter a transaction ID');
        return;
    }
    
    button.disabled = true;
    button.textContent = 'Running...';
    
    try {
        const result = await runSingleCase(txnId);
        
        // Add to live log (prepend to show most recent first)
        const newCase = {
            txn_id: txnId,
            decision: result.result.decision,
            confidence: result.result.confidence,
            flags: result.result.flags,
            latency_ms: result.result.latency_ms,
            ts: new Date().toISOString()
        };
        
        // Get current cases and add new one
        const currentCases = Array.from(document.querySelectorAll('#fraudLogTable tbody tr')).map(row => {
            const cells = row.querySelectorAll('td');
            return {
                ts: cells[0].textContent,
                txn_id: cells[1].textContent,
                decision: cells[2].textContent.trim(),
                confidence: parseFloat(cells[3].textContent.replace('%', '')) / 100,
                flags: cells[4].textContent === '-' ? [] : cells[4].textContent.split(', '),
                latency_ms: parseInt(cells[5].textContent.replace('ms', ''))
            };
        });
        
        currentCases.unshift(newCase);
        updateLiveLog(currentCases.slice(0, 20));
        
        // Add telemetry
        if (window.__telemetryAdd) {
            window.__telemetryAdd('case', 'Single case processed', 
                `Txn ${txnId}: ${result.result.decision} (${formatConfidence(result.result.confidence)})`);
        }
        
        showSuccess(`Case processed: ${result.result.decision}`);
        
    } catch (error) {
        showError(`Failed to process case: ${error.message}`);
        console.error('Single case run failed:', error);
    } finally {
        button.disabled = false;
        button.textContent = 'Run One';
        input.value = '';
    }
}

async function handleDownloadAuditLog() {
    if (!currentRunId) {
        showError('No run ID available. Run a batch first.');
        return;
    }
    
    try {
        await downloadAuditLog(currentRunId);
        showSuccess('Audit log downloaded successfully');
        
        // Add telemetry
        if (window.__telemetryAdd) {
            window.__telemetryAdd('download', 'Audit log downloaded', `Run ID: ${currentRunId}`);
        }
        
    } catch (error) {
        showError(`Failed to download audit log: ${error.message}`);
        console.error('Audit log download failed:', error);
    }
}

/**
 * Initialize fraud demo
 */
function initializeFraudDemo() {
    // Add event listeners
    const runBatchBtn = document.querySelector('#runBatchBtn');
    if (runBatchBtn) {
        runBatchBtn.addEventListener('click', handleRunBatch);
    }
    
    const runSingleBtn = document.querySelector('#runSingleBtn');
    if (runSingleBtn) {
        runSingleBtn.addEventListener('click', handleRunSingle);
    }
    
    const downloadBtn = document.querySelector('#downloadAuditBtn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', handleDownloadAuditLog);
    }
    
    // Allow Enter key in single transaction input
    const singleTxnInput = document.querySelector('#singleTxnInput');
    if (singleTxnInput) {
        singleTxnInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                handleRunSingle();
            }
        });
    }
    
    console.log('Fraud demo initialized');
}

// Initialize when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeFraudDemo);
} else {
    initializeFraudDemo();
}
