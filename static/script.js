// Chart Configuration
Chart.defaults.color = '#6a8aaa';
Chart.defaults.font.family = "'Space Mono', monospace";
let shapChartInstance = null;

const form = document.getElementById('scanForm');
const urlInput = document.getElementById('urlInput');
const scanBtn = document.getElementById('scanBtn');
const btnText = document.querySelector('.btn-text');
const btnSpinner = document.getElementById('btnSpinner');
const trySampleBtn = document.getElementById('trySample');
const resultsSection = document.getElementById('resultsSection');

// Try Sample feature
trySampleBtn.addEventListener('click', () => {
    urlInput.value = "http://paypal-secure-verify.xyz/login?token=abc123";
    form.dispatchEvent(new Event('submit'));
});

// Form Submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (!url) return;

    // UI Loading State
    setLoading(true);
    resultsSection.style.display = 'none';

    try {
        const response = await fetch('/api/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Failed to scan URL');
        }

        renderResults(data);

    } catch (error) {
        alert("Error: " + error.message);
    } finally {
        setLoading(false);
    }
});

function setLoading(isLoading) {
    if (isLoading) {
        scanBtn.disabled = true;
        btnText.style.display = 'none';
        btnSpinner.style.display = 'block';
    } else {
        scanBtn.disabled = false;
        btnText.style.display = 'block';
        btnSpinner.style.display = 'none';
    }
}

function renderResults(data) {
    const isPhishing = data.prediction === 'phishing';
    
    // Update Banner
    const banner = document.getElementById('verdictBanner');
    const vIcon = document.getElementById('verdictIcon');
    const vTitle = document.getElementById('verdictTitle');
    const vUrl = document.getElementById('verdictUrl');

    banner.className = `verdict-banner ${isPhishing ? 'phishing' : 'legit'}`;
    vIcon.innerText = isPhishing ? '🚨' : '✅';
    vTitle.innerText = isPhishing ? 'PHISHING DETECTED' : 'DOMAIN LEGITIMATE';
    vUrl.innerText = data.url;

    // Update Metrics
    document.getElementById('confValue').innerText = `${(data.confidence * 100).toFixed(1)}%`;
    document.getElementById('entropyValue').innerText = (data.all_features.url_entropy || 0).toFixed(2);
    document.getElementById('lengthValue').innerText = data.all_features.url_length || 0;
    
    // Update metric colors based on verdict
    document.getElementById('confValue').style.color = isPhishing ? 'var(--accent-red)' : 'var(--accent-green)';

    // Render Chart
    renderShapChart(data.top_features);

    // Show Results
    resultsSection.style.display = 'flex';
    // Smooth scroll
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderShapChart(featuresData) {
    const ctx = document.getElementById('shapChart').getContext('2d');
    
    if (shapChartInstance) {
        shapChartInstance.destroy();
    }

    if (!featuresData || featuresData.length === 0) return;

    const labels = featuresData.map(f => f.feature).reverse();
    const values = featuresData.map(f => f.shap_value).reverse();
    const rawVals = featuresData.map(f => f.raw_value).reverse();

    const colors = values.map(v => v > 0 ? 'rgba(255, 64, 96, 0.8)' : 'rgba(0, 229, 160, 0.8)');
    const borders = values.map(v => v > 0 ? '#ff4060' : '#00e5a0');

    shapChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'SHAP Value',
                data: values,
                backgroundColor: colors,
                borderColor: borders,
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: { color: 'rgba(30, 45, 69, 0.5)' },
                    title: {
                        display: true,
                        text: 'SHAP Value (Positive pushes toward PHISHING)',
                        color: '#6a8aaa',
                        font: { family: "'Space Mono', monospace" }
                    }
                },
                y: { grid: { display: false } }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const idx = context.dataIndex;
                            return [
                                `Impact: ${context.raw.toFixed(4)}`,
                                `Raw Value: ${rawVals[idx]}`
                            ];
                        }
                    }
                }
            }
        }
    });
}
