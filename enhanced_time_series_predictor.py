"""
Enhanced Time Series Predictor
Provides detailed multi-timeframe predictions with confidence intervals
"""

import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class EnhancedLSTM(nn.Module):
    """Enhanced LSTM model with attention mechanism"""
    
    def __init__(self, input_size: int, hidden_size: int = 64, num_layers: int = 2, 
                 output_size: int = 1, dropout: float = 0.2):
        super(EnhancedLSTM, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, 
                           batch_first=True, dropout=dropout)
        
        # Attention mechanism
        self.attention = nn.MultiheadAttention(hidden_size, num_heads=8, dropout=dropout)
        
        # Output layers
        self.fc1 = nn.Linear(hidden_size, hidden_size // 2)
        self.fc2 = nn.Linear(hidden_size // 2, output_size)
        self.dropout = nn.Dropout(dropout)
        self.relu = nn.ReLU()
        
    def forward(self, x):
        # LSTM forward pass
        lstm_out, (hidden, cell) = self.lstm(x)
        
        # Apply attention
        attn_out, _ = self.attention(lstm_out, lstm_out, lstm_out)
        
        # Global average pooling
        pooled = torch.mean(attn_out, dim=1)
        
        # Fully connected layers
        out = self.relu(self.fc1(pooled))
        out = self.dropout(out)
        out = self.fc2(out)
        
        return out

class EnhancedTimeSeriesPredictor:
    """Enhanced time series prediction system"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        
    def prepare_data(self, data: pd.DataFrame, symbol: str, 
                    sequence_length: int = 24, prediction_horizon: int = 24) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Prepare data for training"""
        
        # Select relevant features
        feature_columns = ['Close', 'Volume', 'returns', 'volatility']
        if 'High' in data.columns:
            feature_columns.extend(['High', 'Low', 'Open'])
        
        # Add technical indicators
        data = self._add_technical_indicators(data)
        feature_columns.extend(['rsi', 'macd', 'bb_upper', 'bb_lower', 'ema_12', 'ema_26'])
        
        # Filter available columns
        available_features = [col for col in feature_columns if col in data.columns]
        
        # Prepare features
        features = data[available_features].fillna(method='ffill').fillna(0)
        
        # Scale features
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(features)
        
        # Create sequences
        X, y = [], []
        for i in range(sequence_length, len(scaled_features) - prediction_horizon + 1):
            X.append(scaled_features[i-sequence_length:i])
            y.append(scaled_features[i+prediction_horizon-1, 0])  # Close price
        
        X = np.array(X)
        y = np.array(y)
        
        self.scalers[symbol] = scaler
        
        logger.info(f"Prepared data for {symbol}: {X.shape[0]} sequences, {X.shape[2]} features")
        
        return X, y, available_features
    
    def _add_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators"""
        df = data.copy()
        
        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = df['Close'].ewm(span=12).mean()
        ema_26 = df['Close'].ewm(span=26).mean()
        df['macd'] = ema_12 - ema_26
        df['ema_12'] = ema_12
        df['ema_26'] = ema_26
        
        # Bollinger Bands
        bb_period = 20
        bb_std = 2
        bb_middle = df['Close'].rolling(window=bb_period).mean()
        bb_std_val = df['Close'].rolling(window=bb_period).std()
        df['bb_upper'] = bb_middle + (bb_std_val * bb_std)
        df['bb_lower'] = bb_middle - (bb_std_val * bb_std)
        
        return df
    
    def train_model(self, symbol: str, X: np.ndarray, y: np.ndarray, 
                   features: List[str], model_type: str = 'enhanced') -> Dict:
        """Train enhanced LSTM model"""
        
        if len(X) < 100:
            logger.warning(f"Insufficient data for {symbol}: {len(X)} samples")
            return None
        
        # Split data
        split_idx = int(0.8 * len(X))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Convert to tensors
        X_train_tensor = torch.FloatTensor(X_train)
        y_train_tensor = torch.FloatTensor(y_train)
        X_test_tensor = torch.FloatTensor(X_test)
        y_test_tensor = torch.FloatTensor(y_test)
        
        # Create model
        input_size = X.shape[2]
        model = EnhancedLSTM(input_size=input_size, hidden_size=64, num_layers=2)
        
        # Training setup
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=10)
        
        # Training loop
        model.train()
        best_loss = float('inf')
        patience = 20
        patience_counter = 0
        
        for epoch in range(100):
            optimizer.zero_grad()
            outputs = model(X_train_tensor)
            loss = criterion(outputs.squeeze(), y_train_tensor)
            loss.backward()
            optimizer.step()
            scheduler.step(loss)
            
            # Validation
            model.eval()
            with torch.no_grad():
                val_outputs = model(X_test_tensor)
                val_loss = criterion(val_outputs.squeeze(), y_test_tensor)
            
            model.train()
            
            if val_loss < best_loss:
                best_loss = val_loss
                patience_counter = 0
            else:
                patience_counter += 1
            
            if patience_counter >= patience:
                break
            
            if epoch % 20 == 0:
                logger.info(f"Epoch {epoch}, Loss: {loss.item():.6f}, Val Loss: {val_loss.item():.6f}")
        
        # Final evaluation
        model.eval()
        with torch.no_grad():
            train_pred = model(X_train_tensor).squeeze().numpy()
            test_pred = model(X_test_tensor).squeeze().numpy()
        
        # Calculate metrics
        train_mae = mean_absolute_error(y_train, train_pred)
        test_mae = mean_absolute_error(y_test, test_pred)
        train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
        test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
        
        logger.info(f"Training completed for {symbol}: MAE={test_mae:.4f}, RMSE={test_rmse:.4f}")
        
        return {
            'model': model,
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'features': features,
            'input_size': input_size
        }
    
    def predict_future(self, model_info: Dict, data: pd.DataFrame, 
                      symbol: str, days: int = 7) -> Dict:
        """Generate future predictions with confidence intervals"""
        
        if model_info is None:
            return None
        
        model = model_info['model']
        scaler = self.scalers[symbol]
        features = model_info['features']
        
        # Prepare latest data
        latest_data = data[features].fillna(method='ffill').fillna(0)
        scaled_data = scaler.transform(latest_data)
        
        # Generate predictions
        predictions = []
        confidence_intervals = []
        current_sequence = scaled_data[-24:].reshape(1, 24, -1)  # Last 24 hours
        
        model.eval()
        with torch.no_grad():
            for day in range(days):
                # Predict next hour
                pred = model(torch.FloatTensor(current_sequence))
                pred_value = pred.item()
                predictions.append(pred_value)
                
                # Calculate confidence interval (simplified)
                confidence = 0.95
                std_error = model_info['test_rmse']
                margin = 1.96 * std_error  # 95% confidence
                confidence_intervals.append((pred_value - margin, pred_value + margin))
                
                # Update sequence for next prediction
                new_row = current_sequence[0, -1:].copy()
                new_row[0, 0] = pred_value  # Update close price
                current_sequence = np.concatenate([current_sequence[0, 1:], new_row]).reshape(1, 24, -1)
        
        # Convert back to original scale
        predictions = scaler.inverse_transform(np.array(predictions).reshape(-1, 1))[:, 0]
        confidence_intervals = [
            (scaler.inverse_transform(np.array([ci[0]]).reshape(-1, 1))[0, 0],
             scaler.inverse_transform(np.array([ci[1]]).reshape(-1, 1))[0, 0])
            for ci in confidence_intervals
        ]
        
        # Generate timestamps
        last_timestamp = data.index[-1]
        timestamps = [last_timestamp + timedelta(hours=i+1) for i in range(days)]
        
        return {
            'symbol': symbol,
            'predictions': predictions,
            'confidence_intervals': confidence_intervals,
            'timestamps': timestamps,
            'current_price': data['Close'].iloc[-1],
            'predicted_change': (predictions[-1] - data['Close'].iloc[-1]) / data['Close'].iloc[-1] * 100,
            'model_accuracy': {
                'mae': model_info['test_mae'],
                'rmse': model_info['test_rmse']
            }
        }
    
    def generate_trading_signals(self, prediction_data: Dict) -> Dict:
        """Generate trading signals based on predictions"""
        
        if prediction_data is None:
            return None
        
        predictions = prediction_data['predictions']
        current_price = prediction_data['current_price']
        confidence_intervals = prediction_data['confidence_intervals']
        
        # Calculate signal strength
        price_change = prediction_data['predicted_change']
        volatility = np.std(predictions) / current_price * 100
        
        # Generate signals
        signals = []
        for i, (pred, ci) in enumerate(zip(predictions, confidence_intervals)):
            signal_strength = 0
            signal_type = 'HOLD'
            
            # Buy signal if prediction is significantly higher
            if pred > ci[1] * 1.02:  # Above upper confidence interval
                signal_strength = min(abs(price_change) * 10, 100)
                signal_type = 'BUY'
            # Sell signal if prediction is significantly lower
            elif pred < ci[0] * 0.98:  # Below lower confidence interval
                signal_strength = min(abs(price_change) * 10, 100)
                signal_type = 'SELL'
            
            signals.append({
                'timestamp': prediction_data['timestamps'][i],
                'predicted_price': pred,
                'confidence_interval': ci,
                'signal_type': signal_type,
                'signal_strength': signal_strength
            })
        
        return {
            'symbol': prediction_data['symbol'],
            'signals': signals,
            'overall_sentiment': 'BULLISH' if price_change > 2 else 'BEARISH' if price_change < -2 else 'NEUTRAL',
            'confidence': min(100, max(0, 100 - volatility * 2)),
            'recommended_action': 'BUY' if price_change > 5 else 'SELL' if price_change < -5 else 'HOLD'
        }







