import yfinance as yf
import pandas_ta as ta
import pandas as pd
import logging

def scan_symbol(symbol):
    """Scan a single symbol for the specified technical setup."""
    try:
        data = yf.download(symbol, period="1y", progress=False)
        if data.empty or len(data) < 50:
            return None
            
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.droplevel(1)
            
        close = data['Close']
        high = data['High']
        low = data['Low']
        volume = data['Volume']

        data['RSI_14'] = ta.rsi(close, length=14)
        data['EMA_20'] = ta.ema(close, length=20)
        data['EMA_50'] = ta.ema(close, length=50)
        data['VOL_SMA_20'] = ta.sma(volume, length=20)
        
        data = data.dropna()
        if len(data) < 20: 
            return None
            
        last_rsi = float(data['RSI_14'].iloc[-1])
        last_close = float(close.iloc[-1])
        last_ema20 = float(data['EMA_20'].iloc[-1])
        last_ema50 = float(data['EMA_50'].iloc[-1])
        last_vol = float(volume.iloc[-1])
        last_vol_sma = float(data['VOL_SMA_20'].iloc[-1])

        # 1. RSI(14) between 45 and 65
        if not (45 <= last_rsi <= 65):
            return None
            
        # 2. Price > 20-day EMA > 50-day EMA
        if not (last_close > last_ema20 > last_ema50):
            return None
            
        # 3. Volume > 1.5x 20-day average
        if last_vol <= 1.5 * last_vol_sma:
            return None

        # 4. Bullish Flag Setup
        recent_20 = data.iloc[-20:]
        min_20 = float(recent_20['Low'].min())
        max_20 = float(recent_20['High'].max())
        
        if max_20 < min_20 * 1.10:
            return None
            
        recent_4 = data.iloc[-4:]
        min_4 = float(recent_4['Low'].min())
        max_4 = float(recent_4['High'].max())
        
        if (max_4 - min_4) / min_4 >= 0.05:
            return None
            
        recent_5 = data.iloc[-5:]
        sl = float(recent_5['Low'].min())
        
        entry = float(max_4 * 1.005)

        return {
            'Symbol': symbol,
            'Entry': entry,
            'StopLoss': sl,
            'RSI': last_rsi,
            'Close': last_close,
            'Vol_Spike': last_vol / last_vol_sma
        }

    except Exception as e:
        logging.debug(f"Error scanning {symbol}: {e}")
        return None
