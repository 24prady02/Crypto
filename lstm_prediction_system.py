"""
Advanced LSTM Prediction System with Multi-Timeframe Support
Integrates with causal DAG for intelligent feature selection
"""

import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input, Concatenate, Attention
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.regularizers import l2
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, accuracy_score
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import joblib
import os
from dataclasses import dataclass

from config import config
from causal_dag_system import CausalDAGSystem

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set random seeds for reproducibility
tf.random.set_seed(42)
np.random.seed(42)

@dataclass
class PredictionResult:
    """Container for LSTM prediction results"""
    prediction: float
    confidence: float
    direction: str
    probability_distribution: np.ndarray
    timestamp: datetime
    model_type: str
    features_used: List[str]

@dataclass
class ModelPerformance:
    """Container for model performance metrics"""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    mse: float
    mae: float
    sharpe_ratio: float
    max_drawdown: float

class LSTMPredictionSystem:
    """Main LSTM prediction system with multi-timeframe support"""
    
    def __init__(self, causal_system: CausalDAGSystem = None):
        self.causal_system = causal_system
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        self.performance_history = []
        
        # Model configurations
        self.model_configs = {
            'short_term': {
                'lookback': config.lstm.short_term_lookback,
                'units': config.lstm.short_term_lstm_units,
                'target_col': 'close',
                'prediction_horizon': 1,  # 1 hour ahead
                'interval': '1h'
            },
            'medium_term': {
                'lookback': config.lstm.medium_term_lookback,
                'units': config.lstm.medium_term_lstm_units,
                'target_col': 'close',
                'prediction_horizon': 4,  # 4 hours ahead
                'interval': '4h'
            },
            'long_term': {
                'lookback': config.lstm.long_term_lookback,
                'units': config.lstm.long_term_lstm_units,
                'target_col': 'close',
                'prediction_horizon': 24,  # 24 hours ahead
                'interval': '1d'
            }
        }
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
    
    def prepare_data(self, data: pd.DataFrame, model_type: str) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Prepare data for LSTM training"""
        logger.info(f"Preparing data for {model_type} model")
        
        config = self.model_configs[model_type]
        
        # Get causal features if causal system is available
        if self.causal_system and self.causal_system.graph:
            causal_features = self.causal_system.get_causal_features('close')
            logger.info(f"Using {len(causal_features)} causal features")
        else:
            # Use default features
            causal_features = self._get_default_features(data)
        
        # Select features
        feature_cols = causal_features + ['close', 'volume']
        available_cols = [col for col in feature_cols if col in data.columns]
        
        if len(available_cols) < 2:
            logger.warning("Insufficient features, using default set")
            available_cols = ['close', 'volume', 'rsi_14', 'ma_20', 'ma_50']
            available_cols = [col for col in available_cols if col in data.columns]
        
        # Prepare feature data
        feature_data = data[available_cols].copy()
        
        # Handle missing values
        feature_data = feature_data.fillna(method='ffill').fillna(method='bfill')
        
        # Remove infinite values
        feature_data = feature_data.replace([np.inf, -np.inf], np.nan)
        feature_data = feature_data.fillna(method='ffill').fillna(method='bfill')
        
        # Normalize features
        scaler = MinMaxScaler()
        scaled_data = scaler.fit_transform(feature_data)
        
        # Store scaler
        self.scalers[model_type] = scaler
        
        # Create sequences
        X, y = self._create_sequences(scaled_data, config['lookback'], config['prediction_horizon'])
        
        logger.info(f"Created {len(X)} sequences for {model_type} model")
        
        return X, y, available_cols
    
    def _get_default_features(self, data: pd.DataFrame) -> List[str]:
        """Get default features when causal system is not available"""
        default_features = [
            'rsi_14', 'macd', 'bb_position', 'ma_20', 'ma_50', 'ma_200',
            'volume_ratio', 'fear_greed', 'vix', 'dxy'
        ]
        
        available_features = [col for col in default_features if col in data.columns]
        return available_features[:10]  # Limit to 10 features
    
    def _create_sequences(self, data: np.ndarray, lookback: int, prediction_horizon: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM training"""
        X, y = [], []
        
        for i in range(lookback, len(data) - prediction_horizon + 1):
            X.append(data[i-lookback:i])
            y.append(data[i+prediction_horizon-1, 0])  # Use first column (close price) as target
        
        return np.array(X), np.array(y)
    
    def build_model(self, model_type: str, input_shape: Tuple[int, int], 
                   num_features: int) -> Model:
        """Build LSTM model architecture"""
        config = self.model_configs[model_type]
        
        # Input layer
        inputs = Input(shape=input_shape)
        
        # LSTM layers
        x = inputs
        for i, units in enumerate(config['units']):
            return_sequences = i < len(config['units']) - 1
            x = LSTM(units, 
                    return_sequences=return_sequences,
                    dropout=config.lstm.dropout_rate,
                    recurrent_dropout=config.lstm.dropout_rate,
                    kernel_regularizer=l2(0.001))(x)
        
        # Attention mechanism for medium and long term models
        if model_type in ['medium_term', 'long_term']:
            attention = Attention()([x, x])
            x = Concatenate()([x, attention])
        
        # Dense layers
        x = Dense(64, activation='relu', kernel_regularizer=l2(0.001))(x)
        x = Dropout(config.lstm.dropout_rate)(x)
        x = Dense(32, activation='relu', kernel_regularizer=l2(0.001))(x)
        x = Dropout(config.lstm.dropout_rate)(x)
        
        # Output layers
        if model_type == 'short_term':
            # Binary classification for short term
            direction_output = Dense(1, activation='sigmoid', name='direction')(x)
            confidence_output = Dense(1, activation='sigmoid', name='confidence')(x)
            outputs = [direction_output, confidence_output]
            loss = {'direction': 'binary_crossentropy', 'confidence': 'mse'}
            metrics = {'direction': 'accuracy', 'confidence': 'mse'}
        else:
            # Regression for medium and long term
            price_output = Dense(1, activation='linear', name='price')(x)
            confidence_output = Dense(1, activation='sigmoid', name='confidence')(x)
            outputs = [price_output, confidence_output]
            loss = {'price': 'mse', 'confidence': 'mse'}
            metrics = {'price': 'mse', 'confidence': 'mse'}
        
        # Create model
        model = Model(inputs=inputs, outputs=outputs)
        
        # Compile model
        optimizer = Adam(learning_rate=config.lstm.learning_rate)
        model.compile(optimizer=optimizer, loss=loss, metrics=metrics)
        
        return model
    
    def train_model(self, model_type: str, X: np.ndarray, y: np.ndarray, 
                   features: List[str]) -> Model:
        """Train LSTM model"""
        logger.info(f"Training {model_type} model")
        
        # Split data
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Build model
        input_shape = (X.shape[1], X.shape[2])
        model = self.build_model(model_type, input_shape, X.shape[2])
        
        # Prepare targets for multi-output model
        if model_type == 'short_term':
            # For short term: direction (0/1) and confidence
            y_direction = (y > 0).astype(int)
            y_confidence = np.abs(y) / np.std(y)  # Normalized confidence
            y_train_targets = {'direction': y_direction[:split_idx], 'confidence': y_confidence[:split_idx]}
            y_val_targets = {'direction': y_direction[split_idx:], 'confidence': y_confidence[split_idx:]}
        else:
            # For medium/long term: price and confidence
            y_confidence = np.ones_like(y)  # Placeholder confidence
            y_train_targets = {'price': y_train, 'confidence': y_confidence[:split_idx]}
            y_val_targets = {'price': y_val, 'confidence': y_confidence[split_idx:]}
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=20, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=10),
            ModelCheckpoint(f'models/{model_type}_best.h5', save_best_only=True)
        ]
        
        # Train model
        history = model.fit(
            X_train, y_train_targets,
            validation_data=(X_val, y_val_targets),
            epochs=config.lstm.epochs,
            batch_size=config.lstm.batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Store model and features
        self.models[model_type] = model
        self.feature_importance[model_type] = features
        
        # Calculate performance
        performance = self._calculate_performance(model, X_val, y_val, model_type)
        self.performance_history.append({
            'model_type': model_type,
            'timestamp': datetime.now(),
            'performance': performance
        })
        
        logger.info(f"{model_type} model training complete")
        return model
    
    def _calculate_performance(self, model: Model, X: np.ndarray, y: np.ndarray, 
                             model_type: str) -> ModelPerformance:
        """Calculate model performance metrics"""
        predictions = model.predict(X)
        
        if model_type == 'short_term':
            y_pred_direction = predictions[0].flatten()
            y_pred_confidence = predictions[1].flatten()
            
            # Convert to binary predictions
            y_pred_binary = (y_pred_direction > 0.5).astype(int)
            y_true_binary = (y > 0).astype(int)
            
            accuracy = accuracy_score(y_true_binary, y_pred_binary)
            precision = self._calculate_precision(y_true_binary, y_pred_binary)
            recall = self._calculate_recall(y_true_binary, y_pred_binary)
            f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            # Calculate returns
            returns = np.diff(y)
            returns_pred = np.diff(y_pred_direction)
            
            mse = mean_squared_error(y, y_pred_direction)
            mae = mean_absolute_error(y, y_pred_direction)
            
        else:
            y_pred_price = predictions[0].flatten()
            y_pred_confidence = predictions[1].flatten()
            
            # Calculate accuracy for direction
            y_true_direction = (y > 0).astype(int)
            y_pred_direction = (y_pred_price > 0).astype(int)
            
            accuracy = accuracy_score(y_true_direction, y_pred_direction)
            precision = self._calculate_precision(y_true_direction, y_pred_direction)
            recall = self._calculate_recall(y_true_direction, y_pred_direction)
            f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            mse = mean_squared_error(y, y_pred_price)
            mae = mean_absolute_error(y, y_pred_price)
            
            returns = np.diff(y)
            returns_pred = np.diff(y_pred_price)
        
        # Calculate Sharpe ratio
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252)
        else:
            sharpe_ratio = 0.0
        
        # Calculate maximum drawdown
        cumulative_returns = np.cumprod(1 + returns)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = np.min(drawdown)
        
        return ModelPerformance(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            mse=mse,
            mae=mae,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown
        )
    
    def _calculate_precision(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate precision score"""
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        return tp / (tp + fp) if (tp + fp) > 0 else 0.0
    
    def _calculate_recall(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate recall score"""
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fn = np.sum((y_true == 1) & (y_pred == 0))
        return tp / (tp + fn) if (tp + fn) > 0 else 0.0
    
    def predict(self, data: pd.DataFrame, model_type: str) -> PredictionResult:
        """Make prediction using trained model"""
        if model_type not in self.models:
            raise ValueError(f"Model {model_type} not trained")
        
        model = self.models[model_type]
        scaler = self.scalers[model_type]
        features = self.feature_importance[model_type]
        
        # Prepare input data
        feature_data = data[features].copy()
        feature_data = feature_data.fillna(method='ffill').fillna(method='bfill')
        feature_data = feature_data.replace([np.inf, -np.inf], np.nan)
        feature_data = feature_data.fillna(method='ffill').fillna(method='bfill')
        
        # Scale data
        scaled_data = scaler.transform(feature_data)
        
        # Create sequence
        config = self.model_configs[model_type]
        lookback = config['lookback']
        
        if len(scaled_data) < lookback:
            raise ValueError(f"Insufficient data for prediction. Need {lookback} samples")
        
        sequence = scaled_data[-lookback:].reshape(1, lookback, -1)
        
        # Make prediction
        predictions = model.predict(sequence)
        
        if model_type == 'short_term':
            direction_prob = predictions[0][0, 0]
            confidence = predictions[1][0, 0]
            direction = 'up' if direction_prob > 0.5 else 'down'
            prediction = direction_prob
            prob_dist = np.array([1 - direction_prob, direction_prob])
        else:
            price_pred = predictions[0][0, 0]
            confidence = predictions[1][0, 0]
            direction = 'up' if price_pred > 0 else 'down'
            prediction = price_pred
            prob_dist = np.array([1 - confidence, confidence])
        
        return PredictionResult(
            prediction=prediction,
            confidence=confidence,
            direction=direction,
            probability_distribution=prob_dist,
            timestamp=datetime.now(),
            model_type=model_type,
            features_used=features
        )
    
    def predict_ensemble(self, data: pd.DataFrame) -> Dict[str, PredictionResult]:
        """Make predictions using all trained models"""
        predictions = {}
        
        for model_type in self.models.keys():
            try:
                pred = self.predict(data, model_type)
                predictions[model_type] = pred
            except Exception as e:
                logger.warning(f"Prediction failed for {model_type}: {e}")
        
        return predictions
    
    def get_feature_importance(self, model_type: str) -> Dict[str, float]:
        """Get feature importance for a specific model"""
        if model_type not in self.models:
            return {}
        
        model = self.models[model_type]
        features = self.feature_importance[model_type]
        
        # Calculate feature importance using permutation
        importance_scores = {}
        
        # Get baseline prediction
        baseline_pred = model.predict(np.random.random((1, model.input_shape[1], model.input_shape[2])))
        baseline_score = np.mean([np.mean(pred) for pred in baseline_pred])
        
        for i, feature in enumerate(features):
            # Create modified data with shuffled feature
            test_data = np.random.random((1, model.input_shape[1], model.input_shape[2]))
            test_data[0, :, i] = np.random.random(model.input_shape[1])
            
            # Get prediction with shuffled feature
            shuffled_pred = model.predict(test_data)
            shuffled_score = np.mean([np.mean(pred) for pred in shuffled_pred])
            
            # Calculate importance as difference from baseline
            importance_scores[feature] = abs(baseline_score - shuffled_score)
        
        # Normalize importance scores
        total_importance = sum(importance_scores.values())
        if total_importance > 0:
            importance_scores = {k: v / total_importance for k, v in importance_scores.items()}
        
        return importance_scores
    
    def save_models(self, model_type: str = None):
        """Save trained models"""
        if model_type:
            if model_type in self.models:
                self.models[model_type].save(f'models/{model_type}_model.h5')
                joblib.dump(self.scalers[model_type], f'models/{model_type}_scaler.pkl')
                joblib.dump(self.feature_importance[model_type], f'models/{model_type}_features.pkl')
        else:
            for mt in self.models.keys():
                self.save_models(mt)
    
    def load_models(self, model_type: str = None):
        """Load trained models"""
        if model_type:
            try:
                self.models[model_type] = tf.keras.models.load_model(f'models/{model_type}_model.h5')
                self.scalers[model_type] = joblib.load(f'models/{model_type}_scaler.pkl')
                self.feature_importance[model_type] = joblib.load(f'models/{model_type}_features.pkl')
            except Exception as e:
                logger.warning(f"Failed to load {model_type} model: {e}")
        else:
            for mt in ['short_term', 'medium_term', 'long_term']:
                self.load_models(mt)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary for all models"""
        summary = {}
        
        for perf_data in self.performance_history:
            model_type = perf_data['model_type']
            performance = perf_data['performance']
            
            summary[model_type] = {
                'accuracy': performance.accuracy,
                'precision': performance.precision,
                'recall': performance.recall,
                'f1_score': performance.f1_score,
                'mse': performance.mse,
                'mae': performance.mae,
                'sharpe_ratio': performance.sharpe_ratio,
                'max_drawdown': performance.max_drawdown,
                'timestamp': perf_data['timestamp']
            }
        
        return summary

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    n_samples = 2000
    
    data = pd.DataFrame({
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='H'),
        'close': np.cumsum(np.random.randn(n_samples) * 0.01) + 50000,
        'volume': np.random.exponential(1000000, n_samples),
        'rsi_14': np.random.uniform(0, 100, n_samples),
        'macd': np.random.normal(0, 1, n_samples),
        'ma_20': np.random.uniform(45000, 55000, n_samples),
        'ma_50': np.random.uniform(45000, 55000, n_samples),
        'vix': np.random.exponential(20, n_samples),
        'dxy': np.random.normal(100, 5, n_samples)
    })
    
    # Initialize LSTM system
    lstm_system = LSTMPredictionSystem()
    
    # Train models
    for model_type in ['short_term', 'medium_term', 'long_term']:
        try:
            X, y, features = lstm_system.prepare_data(data, model_type)
            model = lstm_system.train_model(model_type, X, y, features)
            print(f"{model_type} model trained successfully")
        except Exception as e:
            print(f"Failed to train {model_type} model: {e}")
    
    # Make predictions
    recent_data = data.tail(200)
    predictions = lstm_system.predict_ensemble(recent_data)
    
    for model_type, pred in predictions.items():
        print(f"{model_type}: {pred.direction} (confidence: {pred.confidence:.2f})")
    
    # Get performance summary
    performance = lstm_system.get_performance_summary()
    print("\nPerformance Summary:")
    for model_type, perf in performance.items():
        print(f"{model_type}: Accuracy={perf['accuracy']:.2f}, F1={perf['f1_score']:.2f}")







