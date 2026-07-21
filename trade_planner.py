def calculate_position(entry, stop_loss, capital=100000, risk_pct=0.01):
    """
    Calculate position size based on risk parameters.
    Default: 1 Lakh INR capital, 1% risk per trade.
    Target: Minimum 2:1 Reward to Risk
    """
    risk_amount = capital * risk_pct
    risk_per_share = entry - stop_loss
    
    if risk_per_share <= 0:
        return 0, 0
        
    quantity = int(risk_amount // risk_per_share)
    target = entry + (2 * risk_per_share) 
    
    return quantity, target
