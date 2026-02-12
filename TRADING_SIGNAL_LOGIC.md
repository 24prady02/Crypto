# Trading Signal Generation Logic

## Overview
The system generates trading signals based on causal predictions using standard financial formulas.

## Signal Generation Formula

### 1. Direction Decision
```python
direction = 'BUY' if predicted_return > 0 else 'SELL'
```

### 2. Entry and Exit Prices

#### For BUY (Long) Signals:
- **Buy Rate (Entry)**: Current market price
- **Sell Rate (Exit)**: Predicted future price
- **Stop Loss**: `current_price * (1 - abs(predicted_return) * 0.5)`
  - Set 50% below expected move (conservative stop loss)

#### For SELL (Short) Signals:
- **Buy Rate (Entry)**: Current market price (short entry)
- **Sell Rate (Exit)**: Predicted future price (short exit/cover)
- **Stop Loss**: `current_price * (1 + abs(predicted_return) * 0.5)`
  - Set 50% above entry price (prevents unlimited losses)

### 3. Expected Profit Calculation

#### For BUY (Long):
```
Expected Profit % = ((Sell Rate - Buy Rate) / Buy Rate)
```

**Example:**
- Buy at $3,826.32
- Predicted sell at $3,840.61
- Profit = (3,840.61 - 3,826.32) / 3,826.32 = 0.13% (or 13 basis points)

#### For SELL (Short):
```
Expected Profit % = ((Entry Price - Exit Price) / Entry Price)
```

**Example:**
- Short at $109,685.50 (entry)
- Predicted cover at $109,518.30 (exit)
- Profit = (109,685.50 - 109,518.30) / 109,685.50 = 0.15%

### 4. Risk/Reward Ratio

```
Risk/Reward = Reward / Risk

Where:
- For BUY: Reward = |Sell - Buy|, Risk = |Buy - Stop Loss|
- For SELL: Reward = |Entry - Exit|, Risk = |Stop Loss - Entry|
```

**Formula aims for minimum 2:1 ratio**

### 5. Position Sizing

```
Position Size = min(|Predicted Return| * Confidence * 10, 0.20)

Where:
- Predicted Return = absolute value of expected return
- Confidence = model confidence (0 to 1)
- Maximum position = 20% of portfolio
```

### 6. Stop Loss Logic

- **BUY**: `current_price * (1 - predicted_return * 0.5)`
  - Limits downside to 50% of expected gain
  
- **SELL**: `current_price * (1 + predicted_return * 0.5)`
  - Limits upside risk to 50% of expected gain

### 7. Signal Filtering

Only signals meeting these criteria are generated:
```python
confidence >= 0.5  # At least 50% confidence
abs(predicted_return) >= 0.0005  # At least 0.05% expected return
```

## Financial Concepts Applied

1. **Long (Buy)**: Buy low, sell high
2. **Short (Sell)**: Sell high, buy low (profit from price drops)
3. **Stop Loss**: Automatic exit to limit losses
4. **Risk/Reward**: Ensures potential reward is at least 2x the risk
5. **Position Sizing**: Allocates portfolio based on confidence and expected return
6. **Time Horizon**: Signals valid for 1h, 4h, or 24h periods

## Example Signals

### Long Signal (BUY)
```
Symbol: BTC
Action: BUY
Entry: $109,685.50
Exit: $110,019.90
Stop Loss: $109,518.30
Expected Profit: 0.30%
Risk/Reward: 2.0
Position: 2.90%
```

### Short Signal (SELL)
```
Symbol: ETH
Action: SELL
Entry: $3,826.32
Exit: $3,821.12
Stop Loss: $3,828.93
Expected Profit: 0.14%
Risk/Reward: 2.0
Position: 1.29%
```

## Key Points

- **Stop Loss**: Always included to manage risk
- **Risk/Reward**: Minimum 2:1 ratio to ensure favorable risk
- **Position Sizing**: Based on Kelly Criterion approximation
- **Confidence**: Uses Bayesian model confidence
- **Time-Based**: Explicit entry/exit timestamps

These formulas are standard in algorithmic trading systems.

