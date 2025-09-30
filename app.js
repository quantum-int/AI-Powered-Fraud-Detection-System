// Fraud Detection Dashboard JavaScript

// Global variables
let charts = {};
let refreshInterval;
let currentTheme = 'light';

// Application data
const appData = {
  "system_metrics": {
    "accuracy": 94.35,
    "total_transactions_today": 45234,
    "fraud_detected_today": 387,
    "fraud_rate": 0.86,
    "avg_risk_score": 23.7,
    "processing_speed": 0.23,
    "money_saved": 2847500
  },
  "hourly_data": [
    {"hour": "00:00", "transactions": 1234, "fraud": 12},
    {"hour": "01:00", "transactions": 890, "fraud": 8},
    {"hour": "02:00", "transactions": 567, "fraud": 5},
    {"hour": "03:00", "transactions": 432, "fraud": 4},
    {"hour": "04:00", "transactions": 654, "fraud": 7},
    {"hour": "05:00", "transactions": 987, "fraud": 9},
    {"hour": "06:00", "transactions": 1543, "fraud": 15},
    {"hour": "07:00", "transactions": 2109, "fraud": 18},
    {"hour": "08:00", "transactions": 2876, "fraud": 25},
    {"hour": "09:00", "transactions": 3245, "fraud": 31},
    {"hour": "10:00", "transactions": 3567, "fraud": 34},
    {"hour": "11:00", "transactions": 3890, "fraud": 38},
    {"hour": "12:00", "transactions": 4123, "fraud": 41},
    {"hour": "13:00", "transactions": 3985, "fraud": 37},
    {"hour": "14:00", "transactions": 3756, "fraud": 35},
    {"hour": "15:00", "transactions": 3234, "fraud": 29},
    {"hour": "16:00", "transactions": 2987, "fraud": 27},
    {"hour": "17:00", "transactions": 2654, "fraud": 24},
    {"hour": "18:00", "transactions": 2123, "fraud": 19},
    {"hour": "19:00", "transactions": 1876, "fraud": 17},
    {"hour": "20:00", "transactions": 1543, "fraud": 14},
    {"hour": "21:00", "transactions": 1234, "fraud": 11},
    {"hour": "22:00", "transactions": 987, "fraud": 9},
    {"hour": "23:00", "transactions": 765, "fraud": 7}
  ],
  "risk_distribution": {
    "Low": 38456,
    "Medium": 5234,
    "High": 1157,
    "Critical": 387
  },
  "fraud_by_type": {
    "PAYMENT": {"total": 18234, "fraud": 125},
    "TRANSFER": {"total": 12456, "fraud": 89},
    "CASH_OUT": {"total": 8765, "fraud": 156},
    "ONLINE_PAYMENT": {"total": 4321, "fraud": 67},
    "DEBIT": {"total": 987, "fraud": 12},
    "CASH_IN": {"total": 471, "fraud": 3}
  },
  "recent_alerts": [
    {
      "id": "ALT001",
      "timestamp": "2024-12-30 15:42:33",
      "transaction_id": "TXN87654321",
      "amount": 25000,
      "risk_level": "Critical",
      "customer": "C1234567",
      "reason": "High amount + International + Night transaction",
      "status": "Active"
    },
    {
      "id": "ALT002", 
      "timestamp": "2024-12-30 15:38:17",
      "transaction_id": "TXN87654322",
      "amount": 15750,
      "risk_level": "High",
      "customer": "C2345678",
      "reason": "Unusual merchant category + New account",
      "status": "Under Review"
    },
    {
      "id": "ALT003",
      "timestamp": "2024-12-30 15:35:42",
      "transaction_id": "TXN87654323", 
      "amount": 8900,
      "risk_level": "High",
      "customer": "C3456789",
      "reason": "Multiple transactions in short time",
      "status": "Resolved"
    }
  ],
  "live_transactions": [
    {
      "id": "TXN87654330",
      "timestamp": "2024-12-30 15:45:12",
      "amount": 234.56,
      "type": "PAYMENT",
      "risk_score": 15.2,
      "status": "Approved"
    },
    {
      "id": "TXN87654329",
      "timestamp": "2024-12-30 15:45:08",
      "amount": 1567.89,
      "type": "TRANSFER", 
      "risk_score": 34.7,
      "status": "Approved"
    },
    {
      "id": "TXN87654328",
      "timestamp": "2024-12-30 15:45:03",
      "amount": 12500.00,
      "type": "CASH_OUT",
      "risk_score": 78.9,
      "status": "Flagged"
    }
  ]
};

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeTheme();
    updateDateTime();
    initializeCharts();
    populateAlerts();
    populateLiveTransactions();
    setupEventListeners();
    startAutoRefresh();
});

// Theme management
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    currentTheme = savedTheme;
    document.documentElement.setAttribute('data-color-scheme', currentTheme);
    updateThemeToggle();
}

function toggleTheme() {
    currentTheme = currentTheme === 'light' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-color-scheme', currentTheme);
    localStorage.setItem('theme', currentTheme);
    updateThemeToggle();
    
    // Recreate charts with new theme
    Object.keys(charts).forEach(chartKey => {
        if (charts[chartKey]) {
            charts[chartKey].destroy();
        }
    });
    setTimeout(() => initializeCharts(), 100);
}

function updateThemeToggle() {
    const toggle = document.getElementById('themeToggle');
    const sunIcon = toggle.querySelector('.sun-icon');
    const moonIcon = toggle.querySelector('.moon-icon');
    
    if (currentTheme === 'dark') {
        sunIcon.style.display = 'none';
        moonIcon.style.display = 'inline';
    } else {
        sunIcon.style.display = 'inline';
        moonIcon.style.display = 'none';
    }
}

// Date and time updates
function updateDateTime() {
    const now = new Date();
    const options = {
        weekday: 'long',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        timeZoneName: 'short'
    };
    
    document.getElementById('datetime').textContent = 
        now.toLocaleDateString('en-US', options) + ' IST';
}

// Chart initialization
function initializeCharts() {
    const isDark = currentTheme === 'dark';
    const textColor = isDark ? '#f5f5f5' : '#134252';
    const gridColor = isDark ? 'rgba(119, 124, 124, 0.2)' : 'rgba(94, 82, 64, 0.2)';

    Chart.defaults.color = textColor;
    Chart.defaults.borderColor = gridColor;

    // Volume Chart
    initializeVolumeChart(textColor, gridColor);
    
    // Risk Distribution Chart
    initializeRiskChart();
    
    // Fraud by Type Chart
    initializeFraudTypeChart(textColor, gridColor);
    
    // Performance Chart
    initializePerformanceChart(textColor, gridColor);
}

function initializeVolumeChart(textColor, gridColor) {
    const ctx = document.getElementById('volumeChart').getContext('2d');
    const hours = appData.hourly_data.map(item => item.hour);
    const transactions = appData.hourly_data.map(item => item.transactions);
    const fraudData = appData.hourly_data.map(item => item.fraud);

    charts.volumeChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: hours,
            datasets: [{
                label: 'Total Transactions',
                data: transactions,
                borderColor: '#1FB8CD',
                backgroundColor: 'rgba(31, 184, 205, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: 'Fraud Detected',
                data: fraudData,
                borderColor: '#DB4545',
                backgroundColor: 'rgba(219, 69, 69, 0.1)',
                fill: true,
                tension: 0.4,
                yAxisID: 'y1'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                x: {
                    grid: { color: gridColor },
                    ticks: { color: textColor }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    grid: { color: gridColor },
                    ticks: { color: textColor }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    ticks: { color: textColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: textColor }
                }
            }
        }
    });
}

function initializeRiskChart() {
    const ctx = document.getElementById('riskChart').getContext('2d');
    const data = appData.risk_distribution;

    charts.riskChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                backgroundColor: ['#1FB8CD', '#FFC185', '#B4413C', '#DB4545'],
                borderWidth: 2,
                borderColor: currentTheme === 'dark' ? '#262828' : '#fcfcf9'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { 
                        color: currentTheme === 'dark' ? '#f5f5f5' : '#134252',
                        usePointStyle: true,
                        padding: 15
                    }
                }
            }
        }
    });
}

function initializeFraudTypeChart(textColor, gridColor) {
    const ctx = document.getElementById('fraudTypeChart').getContext('2d');
    const types = Object.keys(appData.fraud_by_type);
    const fraudRates = types.map(type => {
        const data = appData.fraud_by_type[type];
        return ((data.fraud / data.total) * 100).toFixed(2);
    });

    charts.fraudTypeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: types,
            datasets: [{
                label: 'Fraud Rate (%)',
                data: fraudRates,
                backgroundColor: '#B4413C',
                borderColor: '#964325',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { color: gridColor },
                    ticks: { 
                        color: textColor,
                        maxRotation: 45
                    }
                },
                y: {
                    grid: { color: gridColor },
                    ticks: { color: textColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: textColor }
                }
            }
        }
    });
}

function initializePerformanceChart(textColor, gridColor) {
    const ctx = document.getElementById('performanceChart').getContext('2d');
    const mockData = [94.2, 94.5, 93.8, 94.1, 94.7, 94.3, 94.35];
    const labels = ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'];

    charts.performanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Accuracy (%)',
                data: mockData,
                borderColor: '#1FB8CD',
                backgroundColor: 'rgba(31, 184, 205, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { color: gridColor },
                    ticks: { color: textColor }
                },
                y: {
                    grid: { color: gridColor },
                    ticks: { color: textColor },
                    min: 93,
                    max: 95
                }
            },
            plugins: {
                legend: {
                    labels: { color: textColor }
                }
            }
        }
    });
}

// Populate alerts
function populateAlerts() {
    const container = document.getElementById('alertsContainer');
    container.innerHTML = '';

    appData.recent_alerts.forEach(alert => {
        const alertElement = createAlertElement(alert);
        container.appendChild(alertElement);
    });
}

function createAlertElement(alert) {
    const div = document.createElement('div');
    div.className = `alert-item ${alert.risk_level.toLowerCase()}-risk`;
    div.setAttribute('data-risk-level', alert.risk_level.toLowerCase());
    div.setAttribute('data-status', alert.status.toLowerCase().replace(' ', '-'));
    
    div.innerHTML = `
        <div class="alert-header">
            <div class="alert-title">Alert ${alert.id}</div>
            <div class="alert-time">${formatTimestamp(alert.timestamp)}</div>
        </div>
        <div class="alert-details">
            <div class="alert-detail">
                <div class="alert-detail-label">Transaction ID</div>
                <div class="alert-detail-value">${alert.transaction_id}</div>
            </div>
            <div class="alert-detail">
                <div class="alert-detail-label">Amount</div>
                <div class="alert-detail-value">$${alert.amount.toLocaleString()}</div>
            </div>
            <div class="alert-detail">
                <div class="alert-detail-label">Customer</div>
                <div class="alert-detail-value">${alert.customer}</div>
            </div>
        </div>
        <div class="alert-reason">${alert.reason}</div>
        <div class="alert-footer">
            <span class="risk-badge ${alert.risk_level.toLowerCase()}">${alert.risk_level}</span>
            <span class="status">${alert.status}</span>
        </div>
    `;

    div.addEventListener('click', () => openTransactionModal(alert));
    
    return div;
}

// Populate live transactions
function populateLiveTransactions() {
    const container = document.getElementById('transactionStream');
    container.innerHTML = '';

    appData.live_transactions.forEach(transaction => {
        const transactionElement = createTransactionElement(transaction);
        container.appendChild(transactionElement);
    });
}

function createTransactionElement(transaction) {
    const div = document.createElement('div');
    const riskClass = getRiskClass(transaction.risk_score);
    
    div.className = `transaction-item ${riskClass}`;
    div.innerHTML = `
        <div class="transaction-info">
            <div class="transaction-id">${transaction.id}</div>
            <div class="transaction-details">
                ${transaction.type} • $${transaction.amount.toLocaleString()} • ${formatTimestamp(transaction.timestamp)}
            </div>
        </div>
        <div class="transaction-risk">
            <div class="risk-score ${riskClass}">${transaction.risk_score.toFixed(1)}%</div>
            <div class="status ${transaction.status.toLowerCase()}">${transaction.status}</div>
        </div>
    `;

    div.addEventListener('click', () => openTransactionModal(transaction));
    
    return div;
}

function getRiskClass(score) {
    if (score < 30) return 'low';
    if (score < 60) return 'medium';
    return 'high';
}

// Modal functionality
function openTransactionModal(data) {
    const modal = document.getElementById('transactionModal');
    const modalBody = document.getElementById('modalBody');
    
    modalBody.innerHTML = `
        <div class="transaction-modal-content">
            <div class="detail-row">
                <strong>Transaction ID:</strong> ${data.transaction_id || data.id}
            </div>
            <div class="detail-row">
                <strong>Amount:</strong> $${(data.amount || 0).toLocaleString()}
            </div>
            <div class="detail-row">
                <strong>Type:</strong> ${data.type || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Risk Score:</strong> ${data.risk_score || 'N/A'}%
            </div>
            <div class="detail-row">
                <strong>Status:</strong> ${data.status || 'N/A'}
            </div>
            <div class="detail-row">
                <strong>Timestamp:</strong> ${formatTimestamp(data.timestamp)}
            </div>
            ${data.reason ? `<div class="detail-row"><strong>Risk Factors:</strong> ${data.reason}</div>` : ''}
            ${data.customer ? `<div class="detail-row"><strong>Customer:</strong> ${data.customer}</div>` : ''}
        </div>
    `;
    
    modal.classList.remove('hidden');
}

function closeModal() {
    const modal = document.getElementById('transactionModal');
    modal.classList.add('hidden');
}

// Event listeners
function setupEventListeners() {
    // Theme toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);
    
    // Modal controls
    document.getElementById('modalClose').addEventListener('click', closeModal);
    document.getElementById('modalCancel').addEventListener('click', closeModal);
    document.getElementById('modalBackdrop').addEventListener('click', closeModal);
    
    // Alert filters
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            filterAlerts(e.target.dataset.filter);
        });
    });
    
    // Time range selector
    document.getElementById('timeRange').addEventListener('change', (e) => {
        // Simulate data refresh for different time ranges
        showRefreshIndicator();
        setTimeout(hideRefreshIndicator, 2000);
    });
}

// Alert filtering
function filterAlerts(filter) {
    const alerts = document.querySelectorAll('.alert-item');
    
    alerts.forEach(alert => {
        if (filter === 'all') {
            alert.style.display = 'block';
        } else if (filter === 'active') {
            alert.style.display = alert.dataset.status === 'active' ? 'block' : 'none';
        } else {
            alert.style.display = alert.dataset.riskLevel === filter ? 'block' : 'none';
        }
    });
}

// Auto-refresh functionality
function startAutoRefresh() {
    refreshInterval = setInterval(() => {
        showRefreshIndicator();
        
        // Simulate data updates
        setTimeout(() => {
            updateLiveData();
            hideRefreshIndicator();
        }, 2000);
        
    }, 30000); // Refresh every 30 seconds
}

function updateLiveData() {
    // Simulate new transactions
    const newTransaction = {
        id: `TXN${Math.floor(Math.random() * 100000000)}`,
        timestamp: new Date().toISOString(),
        amount: Math.floor(Math.random() * 50000) + 100,
        type: ['PAYMENT', 'TRANSFER', 'CASH_OUT'][Math.floor(Math.random() * 3)],
        risk_score: Math.random() * 100,
        status: Math.random() > 0.9 ? 'Flagged' : 'Approved'
    };
    
    // Add to beginning of live transactions
    appData.live_transactions.unshift(newTransaction);
    appData.live_transactions = appData.live_transactions.slice(0, 10); // Keep only latest 10
    
    // Update the display
    populateLiveTransactions();
    
    // Update KPI values with small random changes
    updateKPIValues();
}

function updateKPIValues() {
    const kpiCards = document.querySelectorAll('.kpi-value');
    // Add small random variations to simulate real-time updates
    // This is just for demo purposes
}

function showRefreshIndicator() {
    document.getElementById('refreshIndicator').classList.add('show');
}

function hideRefreshIndicator() {
    document.getElementById('refreshIndicator').classList.remove('show');
}

// Utility functions
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Update date/time every minute
setInterval(updateDateTime, 60000);

// Add CSS for modal detail rows
const style = document.createElement('style');
style.textContent = `
    .detail-row {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px solid var(--color-card-border-inner);
    }
    .detail-row:last-child {
        border-bottom: none;
    }
    .transaction-modal-content {
        font-size: 14px;
    }
`;
document.head.appendChild(style);

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
    Object.keys(charts).forEach(chartKey => {
        if (charts[chartKey]) {
            charts[chartKey].destroy();
        }
    });
});