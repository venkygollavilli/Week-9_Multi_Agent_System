import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Retrieve stock data for NVIDIA (NVDA) and Tesla (TSLA) for the year to date period
nvda_data = yf.download('NVDA', start='2022-01-01', end=pd.to_datetime('today'))
tsla_data = yf.download('TSLA', start='2022-01-01', end=pd.to_datetime('today'))

# Reset index to create separate columns for date
nvda_data.reset_index(inplace=True)
tsla_data.reset_index(inplace=True)

# Calculate Year to Date (YTD) percentage change
nvda_data['YTD_change'] = nvda_data['Close'] / nvda_data['Close'].iloc[0] - 1
tsla_data['YTD_change'] = tsla_data['Close'] / tsla_data['Close'].iloc[0] - 1

# Plot the Year To Date (YTD) price chart
plt.figure(figsize=(10, 6))
plt.plot(nvda_data['Date'], nvda_data['YTD_change'], label='NVDA')
plt.plot(tsla_data['Date'], tsla_data['YTD_change'], label='TSLA')
plt.title('Year to Date (YTD) Price Chart of NVDA and TSLA')
plt.xlabel('Date')
plt.ylabel('Year to Date Percentage Change')
plt.grid(True)
plt.legend(loc='upper left')
plt.savefig("stock_plot.png")