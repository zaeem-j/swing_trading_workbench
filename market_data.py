import yfinance as yf
import pandas as pd
import requests
from io import StringIO
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def check_market_trend():
    """Fetch ^CRSLDX (Nifty 500). Proceed if Close > 200-day SMA."""
    logging.info("Checking Nifty 500 Trend (^CRSLDX)...")
    try:
        nifty = yf.download("^CRSLDX", period="1y", progress=False)
        if nifty.empty:
            logging.error("Failed to fetch Nifty 500 data.")
            return False
            
        nifty['SMA_200'] = nifty['Close'].rolling(window=200).mean()
        # Handle single ticker DataFrame format
        last_close = float(nifty['Close'].iloc[-1].iloc[0] if isinstance(nifty['Close'], pd.DataFrame) else nifty['Close'].iloc[-1])
        last_sma = float(nifty['SMA_200'].iloc[-1].iloc[0] if isinstance(nifty['SMA_200'], pd.DataFrame) else nifty['SMA_200'].iloc[-1])
        
        is_uptrend = last_close > last_sma
        logging.info(f"Nifty 500 Close: {last_close:.2f}, 200-SMA: {last_sma:.2f}. Uptrend: {is_uptrend}")
        return is_uptrend
    except Exception as e:
        logging.error(f"Error checking market trend: {e}")
        return False

def get_nifty_500_symbols():
    """Pull Nifty 500 list from NSE or fallback."""
    logging.info("Fetching Nifty 500 symbols...")
    fallback_list = [
        'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS', 'SBIN.NS', 
        'LT.NS', 'HINDUNILVR.NS', 'ITC.NS', 'KOTAKBANK.NS', 'AXISBANK.NS', 'BAJFINANCE.NS', 
        'ASIANPAINT.NS', 'MARUTI.NS', 'SUNPHARMA.NS', 'TITAN.NS', 'TATASTEEL.NS', 'BAJAJFINSV.NS',
        'M&M.NS', 'WIPRO.NS', 'BHARTIARTL.NS', 'HCLTECH.NS', 'TECHM.NS', 'ULTRACEMCO.NS', 'ONGC.NS',
        'NTPC.NS', 'POWERGRID.NS', 'COALINDIA.NS', 'TATAMOTORS.NS', 'JSWSTEEL.NS'
    ]
    try:
        url = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5'
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            df = pd.read_csv(StringIO(response.text))
            symbols = [f"{s}.NS" for s in df['Symbol'].tolist()]
            logging.info(f"Successfully fetched {len(symbols)} symbols from NSE.")
            return symbols
        else:
            logging.warning(f"NSE request failed with status code {response.status_code}. Using fallback list.")
    except Exception as e:
        logging.warning(f"Error fetching Nifty 500 list: {e}. Using fallback list.")
        
    return fallback_list

if __name__ == "__main__":
    check_market_trend()
