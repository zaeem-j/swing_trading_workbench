import yfinance as yf
import pandas_ta as ta
import pandas as pd
from market_data import get_nifty_500_symbols
import logging

def scan_symbol_debug(symbol):
    print(f"\n--- Debugging {symbol} ---")
    try:
        data = yf.download(symbol, period="1y", progress=False)
        if data.empty:
            print("Failed: No data found.")
            return
        if len(data) < 50:
            print(f"Failed: Not enough data (found {len(data)} rows, need 50).")
            return
            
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
            print("Failed: Not enough data after dropping NaNs.")
            return
            
        last_rsi = float(data['RSI_14'].iloc[-1])
        last_close = float(close.iloc[-1])
        last_ema20 = float(data['EMA_20'].iloc[-1])
        last_ema50 = float(data['EMA_50'].iloc[-1])
        last_vol = float(volume.iloc[-1])
        last_vol_sma = float(data['VOL_SMA_20'].iloc[-1])

        print(f"RSI(14): {last_rsi:.2f} (Target: 45-65)")
        print(f"Close: {last_close:.2f}, EMA20: {last_ema20:.2f}, EMA50: {last_ema50:.2f}")
        print(f"Volume: {last_vol}, 20-Avg Vol: {last_vol_sma:.0f} (Target: >1.5x)")

        # 1. RSI(14) between 45 and 65
        if not (45 <= last_rsi <= 65):
            print(">>> FAILED: RSI outside range (45-65).")
            return
            
        # 2. Price > 20-day EMA > 50-day EMA
        if not (last_close > last_ema20 > last_ema50):
            print(">>> FAILED: Trend check (Close > EMA20 > EMA50).")
            return
            
        # 3. Volume > 1.5x 20-day average
        if last_vol <= 1.5 * last_vol_sma:
            print(f">>> FAILED: Volume spike ({last_vol/last_vol_sma:.2f}x < 1.5x).")
            return

        # 4. Bullish Flag Setup
        recent_20 = data.iloc[-20:]
        min_20 = float(recent_20['Low'].min())
        max_20 = float(recent_20['High'].max())
        
        flag_pole = (max_20 - min_20) / min_20
        print(f"20-day range: {flag_pole*100:.1f}% (Target: >10%)")
        if max_20 < min_20 * 1.10:
            print(">>> FAILED: No strong move (pole < 10%).")
            return
            
        recent_4 = data.iloc[-4:]
        min_4 = float(recent_4['Low'].min())
        max_4 = float(recent_4['High'].max())
        consolidation = (max_4 - min_4) / min_4
        print(f"4-day consolidation: {consolidation*100:.1f}% (Target: <5%)")
        
        if consolidation >= 0.05:
            print(">>> FAILED: Consolidation too wide (>5%).")
            return
            
        print("!!! PASSED ALL TECHNICAL CRITERIA !!!")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    symbols_to_test = get_nifty_500_symbols()
    for sym in symbols_to_test:
        scan_symbol_debug(sym)
