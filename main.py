from market_data import check_market_trend, get_nifty_500_symbols
from technical_scanner import scan_symbol
from trade_planner import calculate_position
from news_agent import check_catalyst
from datetime import datetime
import logging
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def generate_report(picks):
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"Report_{date_str}.md"
    
    lines = [
        f"# Swing Trading Pick Report - {date_str}",
        "",
        f"**Generated at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}",
        "",
        "## Top Picks",
        ""
    ]
    
    if not picks:
        lines.append("*No stocks met the criteria today.*")
    else:
        for idx, pick in enumerate(picks[:3], 1): # Top 3 picks
            lines.append(f"### {idx}. {pick['Symbol']}")
            lines.append(f"- **Entry Price:** ₹{pick['Entry']:.2f}")
            lines.append(f"- **Stop Loss:** ₹{pick['StopLoss']:.2f}")
            lines.append(f"- **Target (2:1):** ₹{pick['Target']:.2f}")
            lines.append(f"- **Quantity (1% risk on 1L):** {pick['Quantity']} shares")
            lines.append(f"- **RSI(14):** {pick['RSI']:.2f}")
            lines.append(f"- **Volume Spike:** {pick['Vol_Spike']:.1f}x of 20-day avg")
            lines.append(f"- **News Catalyst:** {pick['News']['summary']}")
            lines.append("")
            
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
        
    return filename

def run_daily_scan():
    logging.info("Starting Daily Swing Trading Scan...")
    
    if not check_market_trend():
        logging.warning("Market is not in an uptrend (Close < 200 SMA). Proceeding with scan as requested.")
        
    symbols = get_nifty_500_symbols()
    
    picks = []
    for sym in symbols:
        logging.info(f"Scanning {sym}...")
        result = scan_symbol(sym)
        if result:
            logging.info(f"*** Setup found for {sym} ***")
            
            # Use a try-except block to gracefully handle news fetch failures
            # and still include the stock in the report if technicals pass
            try:
                news = check_catalyst(sym, mock=False)
            except Exception as e:
                logging.error(f"Error checking catalyst for {sym}: {e}")
                news = {
                    "has_catalyst": False,
                    "catalyst_type": "Error",
                    "summary": f"Failed to fetch news: {e}"
                }
                
            result['News'] = news
            
            quantity, target = calculate_position(result['Entry'], result['StopLoss'])
            result['Quantity'] = quantity
            result['Target'] = target
            picks.append(result)
        
        time.sleep(0.1)

    picks = sorted(picks, key=lambda x: x['Vol_Spike'], reverse=True)
    
    report_file = generate_report(picks)
    logging.info(f"Scan complete. Report generated: {report_file}")

if __name__ == "__main__":
    run_daily_scan()
