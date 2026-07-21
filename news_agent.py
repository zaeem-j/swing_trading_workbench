import logging
try:
    from ddgs import DDGS
except ImportError:
    DDGS = None

def check_catalyst(symbol, mock=True):
    """
    Check if there are 'Earnings', 'Dividends', or 'Order Wins' for the stock.
    Mocked for test run by default.
    """
    logging.debug(f"Checking news catalysts for {symbol}...")
    if mock:
        # Mock some positive news for testing
        return {
            "has_catalyst": True,
            "catalyst_type": "Earnings / Order Win (Mock)",
            "summary": f"Strong quarterly results and a new order won by {symbol} recently."
        }
    else:
        if DDGS is None:
            logging.error("ddgs library is not installed. Run pip install ddgs to use real news fetching.")
            return {
                "has_catalyst": False,
                "catalyst_type": "None",
                "summary": "ddgs not installed."
            }
            
        try:
            results = []
            with DDGS() as ddgs:
                try:
                    # Primary attempt: News search for financial context
                    results = list(ddgs.news(f"{symbol} stock", max_results=3))
                except Exception as news_err:
                    logging.warning(f"DDGS news search failed for {symbol}: {news_err}. Falling back to text search.")
                    # Fallback attempt: Standard text search
                    text_results = list(ddgs.text(f"{symbol} stock news catalysts", max_results=3))
                    # Map text results to news format for consistent processing
                    results = [{'title': r.get('title', ''), 'body': r.get('body', '')} for r in text_results]
            
            if not results:
                return {
                    "has_catalyst": False,
                    "catalyst_type": "None",
                    "summary": "No recent news found for catalyst check."
                }
                
            combined_text = " ".join([f"{r.get('title', '')} {r.get('body', '')}" for r in results]).lower()
            
            has_catalyst = False
            catalyst_type = "None"
            
            # Refined keyword matching
            if any(k in combined_text for k in ["earning", "result", "q3", "q4", "profit"]):
                catalyst_type = "Earnings"
                has_catalyst = True
            elif "dividend" in combined_text:
                catalyst_type = "Dividends"
                has_catalyst = True
            elif any(k in combined_text for k in ["order", "contract", "deal", "won"]):
                catalyst_type = "Order Wins"
                has_catalyst = True
                
            summary_text = results[0].get('title', 'Recent news found.')
            if has_catalyst:
                summary_text = f"Possible {catalyst_type} catalyst: {summary_text}"
            else:
                summary_text = f"No major catalyst identified in recent news: {summary_text[:60]}..."
                
            return {
                "has_catalyst": has_catalyst,
                "catalyst_type": catalyst_type,
                "summary": summary_text
            }
            
        except Exception as e:
            logging.error(f"Critical error fetching news for {symbol}: {e}")
            return {
                "has_catalyst": False,
                "catalyst_type": "Service Unavailable",
                "summary": "Could not fetch news due to technical issues."
            }
