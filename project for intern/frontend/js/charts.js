/**
 * Charts Module — handles all Chart.js chart rendering.
 * Creates line charts for stock prices, comparisons, and predictions.
 */

class StockCharts {
    constructor() {
        this.priceChart = null;
        this.compareChart = null;
    }

    /**
     * Destroy existing chart instance safely.
     */
    destroyChart(chartRef) {
        if (chartRef) {
            chartRef.destroy();
        }
    }

    /**
     * Common chart configuration for dark theme.
     */
    getBaseConfig() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    align: 'end',
                    labels: {
                        color: '#94a3b8',
                        font: { family: 'Inter', size: 12 },
                        padding: 16,
                        usePointStyle: true,
                        pointStyleWidth: 8,
                    },
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(148, 163, 184, 0.2)',
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: { family: 'Inter', weight: '600' },
                    bodyFont: { family: 'JetBrains Mono', size: 12 },
                    displayColors: true,
                    callbacks: {
                        label: function(context) {
                            return ` ${context.dataset.label}: ₹${context.parsed.y.toFixed(2)}`;
                        }
                    }
                },
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(148, 163, 184, 0.06)',
                        drawBorder: false,
                    },
                    ticks: {
                        color: '#64748b',
                        font: { family: 'Inter', size: 11 },
                        maxTicksLimit: 12,
                        maxRotation: 45,
                    },
                    border: { display: false },
                },
                y: {
                    grid: {
                        color: 'rgba(148, 163, 184, 0.06)',
                        drawBorder: false,
                    },
                    ticks: {
                        color: '#64748b',
                        font: { family: 'JetBrains Mono', size: 11 },
                        callback: function(value) {
                            return '₹' + value.toLocaleString('en-IN');
                        },
                    },
                    border: { display: false },
                },
            },
        };
    }

    /**
     * Create a gradient fill for a dataset.
     */
    createGradient(ctx, color1, color2) {
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, color1);
        gradient.addColorStop(1, color2);
        return gradient;
    }

    /**
     * Render price chart for a single stock.
     * @param {string} canvasId - Canvas element ID
     * @param {Array} data - Stock data array
     * @param {string} symbol - Stock symbol
     * @param {Array|null} predictions - Optional prediction data
     * @param {boolean} showMA - Show 7-day moving average
     */
    renderPriceChart(canvasId, data, symbol, predictions = null, showMA = true) {
        this.destroyChart(this.priceChart);

        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        const ctx = canvas.getContext('2d');

        const labels = data.map(d => {
            const date = new Date(d.date);
            return date.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
        });

        const closePrices = data.map(d => d.close);
        const maPrices = data.map(d => d.ma_7);

        // Build datasets
        const datasets = [];

        // Close price line
        const priceGradient = this.createGradient(ctx, 'rgba(59, 130, 246, 0.15)', 'rgba(59, 130, 246, 0.0)');
        datasets.push({
            label: `${symbol} Close`,
            data: closePrices,
            borderColor: '#3b82f6',
            backgroundColor: priceGradient,
            borderWidth: 2.5,
            fill: true,
            tension: 0.3,
            pointRadius: 0,
            pointHoverRadius: 5,
            pointHoverBackgroundColor: '#3b82f6',
            pointHoverBorderColor: '#fff',
            pointHoverBorderWidth: 2,
        });

        // 7-day MA line
        if (showMA && maPrices.some(v => v !== null)) {
            datasets.push({
                label: '7-Day MA',
                data: maPrices,
                borderColor: '#f59e0b',
                borderWidth: 1.5,
                borderDash: [6, 3],
                fill: false,
                tension: 0.3,
                pointRadius: 0,
                pointHoverRadius: 4,
            });
        }

        // Prediction line
        if (predictions && predictions.length > 0) {
            const predLabels = predictions.map(p => {
                const date = new Date(p.date);
                return date.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
            });

            // Extend labels
            labels.push(...predLabels);

            // Pad existing data
            const padLength = predictions.length;
            closePrices.push(...new Array(padLength).fill(null));
            if (showMA) maPrices.push(...new Array(padLength).fill(null));

            // Create prediction data (connect from last real price)
            const predData = new Array(data.length - 1).fill(null);
            predData.push(closePrices[data.length - 1]); // Connect point
            predData.push(...predictions.map(p => p.predicted_close));

            datasets.push({
                label: 'AI Prediction',
                data: predData,
                borderColor: '#8b5cf6',
                backgroundColor: 'rgba(139, 92, 246, 0.08)',
                borderWidth: 2.5,
                borderDash: [4, 4],
                fill: true,
                tension: 0.3,
                pointRadius: predictions.map((_, i) => i === predictions.length - 1 ? 5 : 0).concat([0]),
                pointBackgroundColor: '#8b5cf6',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
            });

            // Update datasets data lengths
            datasets[0].data = closePrices;
            if (showMA && datasets.length > 1 && datasets[1].label === '7-Day MA') {
                datasets[1].data = maPrices;
            }
        }

        const config = this.getBaseConfig();

        this.priceChart = new Chart(ctx, {
            type: 'line',
            data: { labels, datasets },
            options: config,
        });

        return this.priceChart;
    }

    /**
     * Render comparison chart for two stocks.
     * Normalizes prices to percentage change from first day.
     */
    renderCompareChart(canvasId, data1, data2, symbol1, symbol2) {
        this.destroyChart(this.compareChart);

        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        const ctx = canvas.getContext('2d');

        // Normalize: convert to % change from first close
        const normalize = (data) => {
            if (!data.length) return [];
            const base = data[0].close;
            return data.map(d => ((d.close - base) / base) * 100);
        };

        const norm1 = normalize(data1);
        const norm2 = normalize(data2);

        // Use the longer dataset's labels
        const longerData = data1.length >= data2.length ? data1 : data2;
        const labels = longerData.map(d => {
            const date = new Date(d.date);
            return date.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
        });

        const gradient1 = this.createGradient(ctx, 'rgba(59, 130, 246, 0.12)', 'rgba(59, 130, 246, 0.0)');
        const gradient2 = this.createGradient(ctx, 'rgba(16, 185, 129, 0.12)', 'rgba(16, 185, 129, 0.0)');

        const config = this.getBaseConfig();
        config.scales.y.ticks.callback = function(value) {
            return value.toFixed(1) + '%';
        };
        config.plugins.tooltip.callbacks.label = function(context) {
            return ` ${context.dataset.label}: ${context.parsed.y.toFixed(2)}%`;
        };

        this.compareChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [
                    {
                        label: symbol1,
                        data: norm1,
                        borderColor: '#3b82f6',
                        backgroundColor: gradient1,
                        borderWidth: 2.5,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHoverRadius: 5,
                    },
                    {
                        label: symbol2,
                        data: norm2,
                        borderColor: '#10b981',
                        backgroundColor: gradient2,
                        borderWidth: 2.5,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHoverRadius: 5,
                    },
                ],
            },
            options: config,
        });

        return this.compareChart;
    }

    /**
     * Destroy all charts.
     */
    destroyAll() {
        this.destroyChart(this.priceChart);
        this.priceChart = null;
        this.destroyChart(this.compareChart);
        this.compareChart = null;
    }
}

// Singleton
const stockCharts = new StockCharts();
