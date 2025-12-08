import yfinance as yf
import matplotlib.pyplot as plt

# Download stock data for NVDA and TSLA
nvda_stock = yf.Ticker("NVDA")
tsla_stock = yf.Ticker("TSLA")

# Get historical market data for NVDA and TSLA
nvda_data = nvda_stock.history(period="max")
tsla_data = tsla_stock.history(period="max")

# Plot YTD price chart for NVDA and TSLA
plt.figure(figsize=(12,6))
plt.plot(nvda_data.index, nvda_data['Close'], label='NVDA')
plt.plot(tsla_data.index, tsla_data['Close'], label='TSLA')
plt.xlabel('Date')
plt.ylabel('Price (USD)')
plt.title('YTD Price Chart of NVDA and TSLA')
plt.legend()
plt.savefig("stock_plot.png")