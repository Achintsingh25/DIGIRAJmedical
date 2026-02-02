/**
 * Medicine Demand Forecasting - Main JavaScript
 */

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', function () {
    // Update timestamp
    document.getElementById('last-updated-time').textContent = new Date().toLocaleString('en-IN');

    // Load all data
    loadStats();
    loadAlerts();
    loadRedistribution();
    initCharts();
});

// =============================================================================
// API CALLS
// =============================================================================

async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`/api/${endpoint}`);
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error);
        return null;
    }
}

// =============================================================================
// LOAD STATISTICS
// =============================================================================

async function loadStats() {
    const stats = await fetchAPI('stats');
    if (stats) {
        document.getElementById('stat-hospitals').textContent = stats.total_hospitals;
        document.getElementById('stat-accuracy').textContent = stats.forecast_accuracy + '%';
        document.getElementById('stat-warnings').textContent = stats.warning_alerts;
        document.getElementById('stat-critical').textContent = stats.critical_alerts;
        document.getElementById('stat-savings').textContent = '₹' + (stats.potential_savings / 100000).toFixed(1) + 'L';
    }
}

// =============================================================================
// LOAD ALERTS
// =============================================================================

async function loadAlerts() {
    const alerts = await fetchAPI('alerts');
    const container = document.getElementById('alerts-container');

    if (alerts && alerts.length > 0) {
        container.innerHTML = alerts.slice(0, 4).map(alert => `
            <div class="alert-item ${alert.type.toLowerCase()}">
                <div class="alert-icon">${getAlertIcon(alert.type)}</div>
                <div class="alert-content">
                    <div class="alert-message">${alert.message}</div>
                    <div class="alert-meta">${alert.hospital} • ${alert.time}</div>
                </div>
            </div>
        `).join('');
    } else {
        container.innerHTML = '<p style="text-align: center; color: #666;">No active alerts</p>';
    }
}

function getAlertIcon(type) {
    const icons = {
        'CRITICAL': '🚨',
        'WARNING': '⚠️',
        'INFO': 'ℹ️'
    };
    return icons[type] || 'ℹ️';
}

// =============================================================================
// LOAD REDISTRIBUTION
// =============================================================================

async function loadRedistribution() {
    const data = await fetchAPI('redistribution');
    const container = document.getElementById('redistribution-container');

    if (data && data.length > 0) {
        container.innerHTML = data.slice(0, 3).map(item => `
            <div class="redistribution-card ${item.urgency.toLowerCase()}">
                <div class="redistribution-arrow">
                    <div class="hospital-box">
                        <div class="hospital-label">From</div>
                        <div class="hospital-name">${item.from.split(' ').slice(0, 2).join(' ')}</div>
                    </div>
                    <div class="arrow-icon">→</div>
                    <div class="hospital-box">
                        <div class="hospital-label">To</div>
                        <div class="hospital-name">${item.to.split(' ').slice(0, 2).join(' ')}</div>
                    </div>
                </div>
                <div class="transfer-details">
                    <div class="transfer-qty">${item.quantity.toLocaleString()} units</div>
                    <div class="transfer-meta">${item.medicine}</div>
                    <div class="transfer-savings">Save ₹${(item.savings / 1000).toFixed(1)}K</div>
                </div>
            </div>
        `).join('');
    } else {
        container.innerHTML = '<p style="text-align: center; color: #666;">No pending redistributions</p>';
    }
}

// =============================================================================
// CHARTS
// =============================================================================

async function initCharts() {
    await initForecastChart();
    await initInventoryChart();
}

async function initForecastChart() {
    const forecast = await fetchAPI('forecast');
    if (!forecast) return;

    const ctx = document.getElementById('forecastChart').getContext('2d');

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: forecast.map(f => f.day + ' ' + f.date.split('-')[2]),
            datasets: [
                {
                    label: 'Predicted Demand',
                    data: forecast.map(f => f.predicted_demand),
                    borderColor: '#1E3A8A',
                    backgroundColor: 'rgba(30, 58, 138, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Upper Bound',
                    data: forecast.map(f => f.upper_bound),
                    borderColor: '#94A3B8',
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0
                },
                {
                    label: 'Lower Bound',
                    data: forecast.map(f => f.lower_bound),
                    borderColor: '#94A3B8',
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: 'Units'
                    }
                }
            }
        }
    });
}

async function initInventoryChart() {
    const medicines = await fetchAPI('medicines');
    if (!medicines) return;

    const ctx = document.getElementById('inventoryChart').getContext('2d');

    // Take top 6 medicines
    const topMeds = medicines.slice(0, 6);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: topMeds.map(m => m.name.split(' ')[0]),
            datasets: [
                {
                    label: 'Current Stock',
                    data: topMeds.map(m => m.current_stock),
                    backgroundColor: topMeds.map(m =>
                        m.status === 'Critical' ? '#DC2626' :
                            m.status === 'Low' ? '#F59E0B' : '#059669'
                    )
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Units'
                    }
                }
            }
        }
    });
}

// =============================================================================
// ACTIONS
// =============================================================================

async function runForecast() {
    alert('Running new forecast... This would trigger the ML pipeline in production.');

    // Simulate API call
    const result = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ medicine_id: 1, hospital_id: 1 })
    });

    if (result.ok) {
        alert('Forecast completed successfully! Dashboard will refresh.');
        location.reload();
    }
}

// =============================================================================
// UTILITY FUNCTIONS
// =============================================================================

function formatNumber(num) {
    if (num >= 10000000) return (num / 10000000).toFixed(1) + ' Cr';
    if (num >= 100000) return (num / 100000).toFixed(1) + ' L';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-IN', { day: '2-digit', month: 'short' });
}
