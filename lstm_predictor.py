"""
LSTM Deep Learning Model for Crypto Price Prediction
Advanced time series prediction using neural networks

This gives you an EDGE over basic ML models!
"""

import numpy as np
import pandas as pd
import logging
from typing import Dict, Tuple, List
import warnings
warnings.filterwarnings('ignore')

try:
    from tensorflow import keras
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional, Attention
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    from sklearn.preprocessing import MinMaxScaler
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logging.warning("TensorFlow not available. Install with: pip install tensorflow")

class LSTMCryptoPredictor:
    """
    Advanced LSTM model for crypto prediction
    
    Advantages over traditional ML:
    - Captures temporal dependencies (yesterday affects today)
    - Remembers long-term patterns
    - Better for time series than RandomForest
    """
    
    def __init__(self, lookback_period: int = 60, prediction_horizon: int = 5):
        """
        Args:
            lookback_period: How many days to look back (default 60)
            prediction_horizon: Predict N days ahead (default 5)
        """
        self.lookback_period = lookback_period
        self.prediction_horizon = prediction_horizon
        self.model = None
        self.scaler = MinMaxScaler()
        self.feature_columns = []
        
        if not TENSORFLOW_AVAILABLE:
            logging.error("TensorFlow not installed! LSTM predictions unavailable.")
    
    def build_model(self, n_features: int) -> Sequential:
        """
        Build LSTM architecture
        
        Architecture:
        - Bidirectional LSTM: Looks forward AND backward in time
        - Dropout: Prevents overfitting
        - Dense layers: Final prediction
        """
        if not TENSORFLOW_AVAILABLE:
            return None
        
        model = Sequential([
            # Layer 1: Bidirectional LSTM (looks both ways in time)
            Bidirectional(LSTM(128, return_sequences=True, input_shape=(self.lookback_period, n_features))),
            Dropout(0.2),
            
            # Layer 2: Regular LSTM
            LSTM(64, return_sequences=False),
            Dropout(0.2),
            
            # Layer 3: Dense layers for prediction
            Dense(32, activation='relu'),
            Dropout(0.1),
            Dense(1, activation='linear')  # Predict return
        ])
        
        # Compile with Adam optimizer
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def prepare_sequences(self, df: pd.DataFrame, feature_cols: List[str]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training
        
        Example:
        Day 1-60 → Predict day 65
        Day 2-61 → Predict day 66
        etc.
        """
        
        if not TENSORFLOW_AVAILABLE:
            return np.array([]), np.array([])
        
        # Store feature columns
        self.feature_columns = feature_cols
        
        # Extract features
        X_data = df[feature_cols].values
        
        # Create target (future returns)
        y_data = df['Close'].pct_change(self.prediction_horizon).shift(-self.prediction_horizon).values
        
        # Normalize features
        X_scaled = self.scaler.fit_transform(X_data)
        
        # Create sequences
        X_sequences = []
        y_targets = []
        
        for i in range(self.lookback_period, len(X_scaled) - self.prediction_horizon):
            X_sequences.append(X_scaled[i-self.lookback_period:i])
            y_targets.append(y_data[i])
        
        return np.array(X_sequences), np.array(y_targets)
    
    def train(self, df: pd.DataFrame, feature_cols: List[str]) -> Dict:
        """
        Train LSTM model
        
        Returns training metrics
        """
        
        if not TENSORFLOW_AVAILABLE:
            return {'error': 'TensorFlow not available'}
        
        # Prepare data
        X, y = self.prepare_sequences(df, feature_cols)
        
        # Remove NaN targets
        valid_idx = ~np.isnan(y)
        X = X[valid_idx]
        y = y[valid_idx]
        
        if len(X) < 100:
            logging.warning(f"Insufficient data for LSTM training ({len(X)} samples)")
            return {'error': 'Insufficient data'}
        
        # Train/test split (80/20)
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Build model
        self.model = self.build_model(n_features=X.shape[2])
        
        # Callbacks
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=0.00001)
        
        # Train
        logging.info(f"Training LSTM model on {len(X_train)} samples...")
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=50,
            batch_size=32,
            callbacks=[early_stop, reduce_lr],
            verbose=0
        )
        
        # Evaluate
        train_loss = history.history['loss'][-1]
        val_loss = history.history['val_loss'][-1]
        
        # Make predictions on test set
        y_pred = self.model.predict(X_test, verbose=0).flatten()
        
        # Calculate metrics
        from sklearn.metrics import mean_squared_error, r2_score
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Direction accuracy (more important than exact values)
        direction_correct = np.sum((y_test > 0) == (y_pred > 0)) / len(y_test)
        
        logging.info(f"✅ LSTM trained - Val Loss: {val_loss:.6f}, R²: {r2:.4f}, Direction Accuracy: {direction_correct:.1%}")
        
        return {
            'train_loss': train_loss,
            'val_loss': val_loss,
            'mse': mse,
            'r2': r2,
            'direction_accuracy': direction_correct,
            'n_samples': len(X_train)
        }
    
    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions using trained LSTM
        
        Returns DataFrame with predictions
        """
        
        if not TENSORFLOW_AVAILABLE or self.model is None:
            logging.warning("LSTM model not available or not trained")
            return pd.DataFrame()
        
        # Prepare sequences
        X, _ = self.prepare_sequences(df, self.feature_columns)
        
        if len(X) == 0:
            return pd.DataFrame()
        
        # Predict
        predictions = self.model.predict(X, verbose=0).flatten()
        
        # Create DataFrame with predictions
        # Align with original dates (offset by lookback period)
        pred_dates = df.index[self.lookback_period:self.lookback_period + len(predictions)]
        
        pred_df = pd.DataFrame({
            'lstm_prediction': predictions,
            'lstm_signal': np.where(predictions > 0, 1, -1),  # Buy/sell signal
            'lstm_confidence': np.abs(predictions) * 100  # Confidence score
        }, index=pred_dates)
        
        return pred_df
    
    def get_latest_prediction(self, df: pd.DataFrame) -> Dict:
        """
        Get the latest prediction with explanation
        """
        
        pred_df = self.predict(df)
        
        if pred_df.empty:
            return {'available': False}
        
        latest = pred_df.iloc[-1]
        
        return {
            'available': True,
            'predicted_return': latest['lstm_prediction'],
            'signal': 'BUY' if latest['lstm_signal'] > 0 else 'SELL',
            'confidence': latest['lstm_confidence'],
            'explanation': f"LSTM predicts {latest['lstm_prediction']:+.2%} return in {self.prediction_horizon} days"
        }


# Example usage
if __name__ == "__main__":
    print("LSTM Crypto Predictor - Advanced Deep Learning")
    print("="*70)
    
    if not TENSORFLOW_AVAILABLE:
        print("❌ TensorFlow not installed!")
        print("Install with: pip install tensorflow")
    else:
        print("✅ TensorFlow available!")
        print("Ready to use deep learning for crypto prediction")


