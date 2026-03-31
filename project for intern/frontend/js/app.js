/**
 * Main Application — orchestrates the dashboard UI, state, and interactions.
 */

class DashboardApp {
    constructor() {
        // State
        this.companies = [];
        this.activeSymbol = null;
        this.activeDays = 30;
        this.activeView = 'stock'; // 'stock', 'compare', 'insights'
        this.showPrediction = false;
        this.predictionData = null;

        // Init
        this.init();
    }

    async init() {
        this.bindEvents();
        await this.loadCompanies();
        await this.loadInsightsView(); // Show insights by default
        this.setActiveView('insights');
    }

    // ─── Event Binding ──────────────────────────────────────────
    bindEvents() {
        // Search
        const searchInput = document.getElementById('company-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => this.filterCompanies(e.target.value));
        }

        // View tabs
        document.querySelectorAll('.view-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                const view = tab.dataset.view;
                this.setActiveView(view);
            });
        });

        // Time filter buttons
        document.querySelectorAll('.time-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                this.activeDays = parseInt(btn.dataset.days);
                document.querySelectorAll('.time-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                if (this.activeSymbol) {
                    this.loadStockView(this.activeSymbol);
                }
            });
        });

        // Prediction toggle
        const predToggle = document.getElementById('prediction-toggle');
        if (predToggle) {
            predToggle.addEventListener('click', () => {
                this.showPrediction = !this.showPrediction;
                predToggle.classList.toggle('active', this.showPrediction);
                if (this.activeSymbol) {
                    this.loadStockView(this.activeSymbol);
                }
            });
        }

        // Compare button
        const compareBtn = document.getElementById('compare-btn');
        if (compareBtn) {
            compareBtn.addEventListener('click', () => this.executeComparison());
        }

        // Mobile toggle
        const mobileToggle = document.getElementById('mobile-toggle');
        const sidebar = document.querySelector('.sidebar');
        const overlay = document.querySelector('.sidebar-overlay');

        if (mobileToggle) {
            mobileToggle.addEventListener('click', () => {
                sidebar.classList.toggle('open');
                overlay.classList.toggle('active');
            });
        }
        if (overlay) {
            overlay.addEventListener('click', () => {
                sidebar.classList.remove('open');
                overlay.classList.remove('active');
            });
        }
    }

    // ─── Company List ───────────────────────────────────────────
    async loadCompanies() {
        try {
            const response = await StockAPI.getCompanies();
            this.companies = response.companies;
            this.renderCompanyList(this.companies);
            this.populateCompareDropdowns();
        } catch (error) {
            console.error('Failed to load companies:', error);
        }
    }

    renderCompanyList(companies) {
        const list = document.getElementById('company-list');
        if (!list) return;

        list.innerHTML = companies.map(c => `
            <div class="company-item ${this.activeSymbol === c.symbol ? 'active' : ''}" 
                 data-symbol="${c.symbol}" 
                 onclick="app.selectCompany('${c.symbol}')">
                <span class="company-symbol">${c.symbol}</span>
                <span class="company-name">${c.name}</span>
                <span class="company-sector sector-${c.sector}">${c.sector}</span>
            </div>
        `).join('');
    }

    filterCompanies(query) {
        const filtered = this.companies.filter(c =>
            c.symbol.toLowerCase().includes(query.toLowerCase()) ||
            c.name.toLowerCase().includes(query.toLowerCase()) ||
            c.sector.toLowerCase().includes(query.toLowerCase())
        );
        this.renderCompanyList(filtered);
    }

    selectCompany(symbol) {
        this.activeSymbol = symbol;
        this.setActiveView('stock');
        this.loadStockView(symbol);
        this.renderCompanyList(this.companies);

        // Close mobile sidebar
        document.querySelector('.sidebar')?.classList.remove('open');
        document.querySelector('.sidebar-overlay')?.classList.remove('active');
    }

    populateCompareDropdowns() {
        const select1 = document.getElementById('compare-symbol1');
        const select2 = document.getElementById('compare-symbol2');
        if (!select1 || !select2) return;

        const options = this.companies.map(c =>
            `<option value="${c.symbol}">${c.symbol} — ${c.name}</option>`
        ).join('');

        select1.innerHTML = options;
        select2.innerHTML = options;

        // Set defaults
        if (this.companies.length >= 2) {
            select1.value = this.companies[0].symbol;
            select2.value = this.companies[1].symbol;
        }
    }

    // ─── View Management ────────────────────────────────────────
    setActiveView(view) {
        this.activeView = view;

        // Update tabs
        document.querySelectorAll('.view-tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.view === view);
        });

        // Show/hide sections
        document.getElementById('stock-view').style.display = view === 'stock' ? 'flex' : 'none';
        document.getElementById('compare-view').style.display = view === 'compare' ? 'flex' : 'none';
        document.getElementById('insights-view').style.display = view === 'insights' ? 'flex' : 'none';
        document.getElementById('welcome-view').style.display = 'none';

        // Show time filters only in stock view
        const timeFilters = document.querySelector('.time-filters');
        if (timeFilters) {
            timeFilters.style.display = view === 'stock' ? 'flex' : 'none';
        }

        // Show prediction toggle only in stock view
        const predToggle = document.getElementById('prediction-toggle');
        if (predToggle) {
            predToggle.style.display = view === 'stock' ? 'flex' : 'none';
        }

        if (view === 'insights') {
            this.loadInsightsView();
        }
    }

    // ─── Stock View ─────────────────────────────────────────────
    async loadStockView(symbol) {
        const stockView = document.getElementById('stock-view');
        if (!stockView) return;

        // Show loading
        this.showStockLoading();

        try {
            // Fetch data in parallel
            const [dataRes, summaryRes] = await Promise.all([
                StockAPI.getStockData(symbol, this.activeDays),
                StockAPI.getSummary(symbol),
            ]);

            // Fetch prediction if toggle is on
            let predictionRes = null;
            if (this.showPrediction) {
                try {
                    predictionRes = await StockAPI.getPrediction(symbol);
                    this.predictionData = predictionRes;
                } catch (e) {
                    console.warn('Prediction unavailable:', e);
                }
            }

            // Render stats cards
            this.renderStatsCards(summaryRes, predictionRes);

            // Render chart
            const chartTitle = document.getElementById('chart-title');
            if (chartTitle) {
                chartTitle.innerHTML = `${symbol} <span>— ${summaryRes.company_name}</span>`;
            }

            stockCharts.renderPriceChart(
                'price-chart',
                dataRes.data,
                symbol,
                this.showPrediction && predictionRes ? predictionRes.predictions : null,
                true
            );

            // Update confidence badge
            const confBadge = document.getElementById('confidence-badge');
            if (confBadge && predictionRes) {
                confBadge.textContent = `${predictionRes.model_confidence}% confidence`;
                confBadge.style.display = this.showPrediction ? 'inline-block' : 'none';
            } else if (confBadge) {
                confBadge.style.display = 'none';
            }

        } catch (error) {
            console.error('Failed to load stock data:', error);
            this.showError('Failed to load data for ' + symbol);
        }
    }

    renderStatsCards(summary, prediction) {
        const formatPrice = (val) => val != null ? `₹${val.toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : '—';
        const formatPercent = (val) => val != null ? `${val >= 0 ? '+' : ''}${val.toFixed(2)}%` : '—';
        const formatVol = (val) => val != null ? val.toFixed(1) : '—';

        const isPositive = summary.latest_daily_return >= 0;

        document.getElementById('stat-price').textContent = formatPrice(summary.current_price);
        document.getElementById('stat-return').textContent = formatPercent(summary.latest_daily_return);
        document.getElementById('stat-return').className = `stat-value ${isPositive ? 'positive' : 'negative'}`;

        document.getElementById('stat-52h').textContent = formatPrice(summary.high_52w);
        document.getElementById('stat-52l').textContent = formatPrice(summary.low_52w);
        document.getElementById('stat-vol').textContent = formatVol(summary.volatility);

        // Add change indicator
        const returnChange = document.getElementById('stat-return-change');
        if (returnChange) {
            returnChange.innerHTML = `${isPositive ? '▲' : '▼'} ${isPositive ? 'Gaining' : 'Declining'}`;
            returnChange.className = `stat-change ${isPositive ? 'positive' : 'negative'}`;
        }
    }

    showStockLoading() {
        // re-trigger stat card animations
        document.querySelectorAll('.stat-card').forEach(card => {
            card.style.animation = 'none';
            card.offsetHeight; // trigger reflow
            card.style.animation = '';
        });
    }

    showError(message) {
        const chartWrapper = document.querySelector('#stock-view .chart-wrapper');
        if (chartWrapper) {
            chartWrapper.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">⚠️</div>
                    <p>${message}</p>
                </div>
            `;
        }
    }

    // ─── Compare View ───────────────────────────────────────────
    async executeComparison() {
        const symbol1 = document.getElementById('compare-symbol1')?.value;
        const symbol2 = document.getElementById('compare-symbol2')?.value;

        if (!symbol1 || !symbol2 || symbol1 === symbol2) {
            alert('Please select two different stocks to compare.');
            return;
        }

        const compareContent = document.getElementById('compare-content');
        if (compareContent) {
            compareContent.innerHTML = `
                <div class="loading-container">
                    <div class="loading-spinner"></div>
                    <span class="loading-text">Comparing ${symbol1} vs ${symbol2}...</span>
                </div>
            `;
        }

        try {
            const result = await StockAPI.compareStocks(symbol1, symbol2, this.activeDays || 90);

            this.renderComparisonResults(result);
        } catch (error) {
            console.error('Comparison failed:', error);
            if (compareContent) {
                compareContent.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-state-icon">⚠️</div>
                        <p>Comparison failed: ${error.message}</p>
                    </div>
                `;
            }
        }
    }

    renderComparisonResults(result) {
        const compareContent = document.getElementById('compare-content');
        if (!compareContent) return;

        const formatPrice = (val) => val != null ? `₹${val.toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : '—';
        const formatPercent = (val) => val != null ? `${val >= 0 ? '+' : ''}${val.toFixed(2)}%` : '—';
        const formatVol = (val) => val != null ? val.toFixed(1) : '—';
        const formatCorr = (val) => val != null ? val.toFixed(4) : '—';

        const s1 = result.symbol1;
        const s2 = result.symbol2;

        compareContent.innerHTML = `
            <div class="compare-stats">
                <div class="compare-stock-card">
                    <div class="compare-stock-name" style="color: #3b82f6;">
                        ${s1.symbol} — ${s1.company_name}
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Current Price</span>
                        <span class="compare-metric-value">${formatPrice(s1.current_price)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Period Return</span>
                        <span class="compare-metric-value ${s1.period_return >= 0 ? 'positive' : 'negative'}">${formatPercent(s1.period_return)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Avg Daily Return</span>
                        <span class="compare-metric-value">${formatPercent(s1.avg_daily_return)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Volatility</span>
                        <span class="compare-metric-value">${formatVol(s1.volatility)}</span>
                    </div>
                </div>

                <div class="compare-vs">
                    <div>
                        <div style="font-size: 1.5rem;">⚡</div>
                        <div>VS</div>
                        <div class="correlation-badge">
                            📊 Correlation: ${formatCorr(result.correlation)}
                        </div>
                    </div>
                </div>

                <div class="compare-stock-card">
                    <div class="compare-stock-name" style="color: #10b981;">
                        ${s2.symbol} — ${s2.company_name}
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Current Price</span>
                        <span class="compare-metric-value">${formatPrice(s2.current_price)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Period Return</span>
                        <span class="compare-metric-value ${s2.period_return >= 0 ? 'positive' : 'negative'}">${formatPercent(s2.period_return)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Avg Daily Return</span>
                        <span class="compare-metric-value">${formatPercent(s2.avg_daily_return)}</span>
                    </div>
                    <div class="compare-metric">
                        <span class="compare-metric-label">Volatility</span>
                        <span class="compare-metric-value">${formatVol(s2.volatility)}</span>
                    </div>
                </div>
            </div>

            <div class="chart-container" style="margin-top: 20px; opacity: 1; animation: none;">
                <div class="chart-header">
                    <h3 class="chart-title">Normalized Price Comparison <span>— % change from start</span></h3>
                </div>
                <div class="chart-wrapper">
                    <canvas id="compare-chart"></canvas>
                </div>
            </div>
        `;

        // Render chart
        stockCharts.renderCompareChart(
            'compare-chart',
            s1.data,
            s2.data,
            s1.symbol,
            s2.symbol
        );
    }

    // ─── Insights View ──────────────────────────────────────────
    async loadInsightsView() {
        try {
            const [gainersLosers, volatile] = await Promise.all([
                StockAPI.getGainersLosers(),
                StockAPI.getMostVolatile(),
            ]);

            this.renderInsights(gainersLosers, volatile);
        } catch (error) {
            console.error('Failed to load insights:', error);
        }
    }

    renderInsights(gainersLosers, volatile) {
        // Top Gainers
        const gainersEl = document.getElementById('top-gainers');
        if (gainersEl) {
            gainersEl.innerHTML = gainersLosers.top_gainers.map((g, i) => `
                <div class="insight-row" onclick="app.selectCompany('${g.symbol}')">
                    <span class="insight-rank">#${i + 1}</span>
                    <span class="insight-symbol">${g.symbol}</span>
                    <span class="insight-name">${g.name}</span>
                    <span class="insight-value positive">+${g.daily_return.toFixed(2)}%</span>
                </div>
            `).join('');
        }

        // Top Losers
        const losersEl = document.getElementById('top-losers');
        if (losersEl) {
            losersEl.innerHTML = gainersLosers.top_losers.map((g, i) => `
                <div class="insight-row" onclick="app.selectCompany('${g.symbol}')">
                    <span class="insight-rank">#${i + 1}</span>
                    <span class="insight-symbol">${g.symbol}</span>
                    <span class="insight-name">${g.name}</span>
                    <span class="insight-value negative">${g.daily_return.toFixed(2)}%</span>
                </div>
            `).join('');
        }

        // Most Volatile
        const volatileEl = document.getElementById('most-volatile');
        if (volatileEl) {
            volatileEl.innerHTML = volatile.most_volatile.map((v, i) => `
                <div class="insight-row" onclick="app.selectCompany('${v.symbol}')">
                    <span class="insight-rank">#${i + 1}</span>
                    <span class="insight-symbol">${v.symbol}</span>
                    <span class="insight-name">${v.name}</span>
                    <span class="insight-value" style="color: var(--accent-amber);">${v.volatility_score.toFixed(1)}</span>
                </div>
            `).join('');
        }
    }
}

// ─── Initialize App ─────────────────────────────────────────────
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new DashboardApp();
});
