/**
 * API Client — handles all HTTP requests to the FastAPI backend.
 */

const API_BASE = '/api';

class StockAPI {
    /**
     * Generic fetch wrapper with error handling.
     */
    static async request(endpoint) {
        try {
            const response = await fetch(`${API_BASE}${endpoint}`);
            if (!response.ok) {
                const error = await response.json().catch(() => ({}));
                throw new Error(error.detail || `HTTP ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error.message);
            throw error;
        }
    }

    /**
     * GET /companies — List all companies
     */
    static async getCompanies() {
        return this.request('/companies');
    }

    /**
     * GET /data/{symbol} — Get stock data
     * @param {string} symbol - Stock symbol
     * @param {number} days - Number of days (30, 90, 365)
     */
    static async getStockData(symbol, days = 30) {
        return this.request(`/data/${symbol}?days=${days}`);
    }

    /**
     * GET /summary/{symbol} — Get stock summary
     */
    static async getSummary(symbol) {
        return this.request(`/summary/${symbol}`);
    }

    /**
     * GET /compare — Compare two stocks
     * @param {string} symbol1 
     * @param {string} symbol2 
     * @param {number} days 
     */
    static async compareStocks(symbol1, symbol2, days = 90) {
        return this.request(`/compare?symbol1=${symbol1}&symbol2=${symbol2}&days=${days}`);
    }

    /**
     * GET /predict/{symbol} — Get ML predictions
     */
    static async getPrediction(symbol) {
        return this.request(`/predict/${symbol}`);
    }

    /**
     * GET /insights/gainers-losers
     */
    static async getGainersLosers() {
        return this.request('/insights/gainers-losers');
    }

    /**
     * GET /insights/most-volatile
     */
    static async getMostVolatile() {
        return this.request('/insights/most-volatile');
    }
}
