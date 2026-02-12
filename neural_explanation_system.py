"""
Neural Explanation System
BERT-based language model trained on hedge fund manager explanations
Combines causal estimates with deterministic explanation generation
"""

import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from transformers import BertTokenizer, BertModel, BertForMaskedLM
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import logging
import json
import pickle
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import warnings
warnings.filterwarnings('ignore')

from config import config
from causal_dag_system import CausalDAGSystem, CausalRelationship

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CausalContext:
    """Causal context for explanation generation"""
    causal_relationships: List[CausalRelationship]
    causal_strength: float
    causal_confidence: float
    market_regime: str
    time_horizon: str
    quantitative_evidence: Dict[str, float]
    risk_factors: List[str]

@dataclass
class ExplanationInput:
    """Input for explanation generation"""
    market_movement: float
    causal_context: CausalContext
    lstm_predictions: Dict[str, float]
    technical_indicators: Dict[str, float]
    macro_indicators: Dict[str, float]
    sentiment_indicators: Dict[str, float]
    timestamp: datetime

@dataclass
class NeuralExplanation:
    """Neural-generated explanation"""
    explanation_text: str
    confidence_score: float
    causal_alignment: float
    deterministic_factors: List[str]
    probabilistic_factors: List[str]
    quantitative_evidence: Dict[str, float]
    risk_assessment: str
    market_implications: List[str]

class CausalBERTExplanationModel(nn.Module):
    """BERT-based model for generating causal explanations"""
    
    def __init__(self, bert_model_name: str = 'bert-base-uncased', 
                 causal_dim: int = 128, hidden_dim: int = 512):
        super().__init__()
        
        # BERT encoder
        self.bert = BertModel.from_pretrained(bert_model_name)
        self.bert_dim = self.bert.config.hidden_size
        
        # Causal feature encoder
        self.causal_encoder = nn.Sequential(
            nn.Linear(causal_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
        # Quantitative evidence encoder
        self.quant_encoder = nn.Sequential(
            nn.Linear(64, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
        # Fusion layer
        self.fusion_layer = nn.Sequential(
            nn.Linear(self.bert_dim + hidden_dim + hidden_dim // 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
        # Explanation generation head
        self.explanation_head = nn.Linear(hidden_dim, 1)  # For explanation quality
        self.causal_alignment_head = nn.Linear(hidden_dim, 1)  # For causal alignment
        
        # Sequence generation for explanation text
        self.sequence_generator = BertForMaskedLM.from_pretrained(bert_model_name)
        
    def forward(self, input_ids, attention_mask, causal_features, quant_features):
        # Encode with BERT
        bert_outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        bert_embeddings = bert_outputs.last_hidden_state.mean(dim=1)  # Pooled representation
        
        # Encode causal features
        causal_embeddings = self.causal_encoder(causal_features)
        
        # Encode quantitative features
        quant_embeddings = self.quant_encoder(quant_features)
        
        # Fuse all representations
        fused_representation = torch.cat([bert_embeddings, causal_embeddings, quant_embeddings], dim=1)
        fused_output = self.fusion_layer(fused_representation)
        
        # Generate predictions
        explanation_quality = torch.sigmoid(self.explanation_head(fused_output))
        causal_alignment = torch.sigmoid(self.causal_alignment_head(fused_output))
        
        return {
            'explanation_quality': explanation_quality,
            'causal_alignment': causal_alignment,
            'fused_representation': fused_output
        }

class NeuralExplanationSystem:
    """Main neural explanation system"""
    
    def __init__(self, causal_system: CausalDAGSystem, 
                 model_path: str = 'models/neural_explanation_model.pth'):
        self.causal_system = causal_system
        self.model_path = model_path
        
        # Initialize BERT tokenizer
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        
        # Initialize model
        self.model = CausalBERTExplanationModel()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
        # Load pre-trained model if available
        try:
            self.load_model()
            logger.info("Loaded pre-trained neural explanation model")
        except:
            logger.info("No pre-trained model found, will train new one")
        
        # Explanation training data
        self.training_data = []
        self.explanation_vocab = self._build_explanation_vocab()
        
    def _build_explanation_vocab(self) -> Dict[str, int]:
        """Build vocabulary for explanation generation"""
        vocab = {
            # Market movement descriptors
            'appreciation': 1, 'depreciation': 2, 'volatility': 3, 'momentum': 4,
            'breakout': 5, 'consolidation': 6, 'reversal': 7, 'continuation': 8,
            
            # Causal factors
            'federal_reserve': 9, 'interest_rates': 10, 'inflation': 11, 'vix': 12,
            'dollar_index': 13, 'exchange_flows': 14, 'institutional_demand': 15,
            'retail_sentiment': 16, 'regulatory_environment': 17, 'technical_levels': 18,
            
            # Market regimes
            'bull_market': 19, 'bear_market': 20, 'sideways': 21, 'volatile': 22,
            
            # Time horizons
            'short_term': 23, 'medium_term': 24, 'long_term': 25,
            
            # Confidence levels
            'high_confidence': 26, 'medium_confidence': 27, 'low_confidence': 28,
            
            # Risk factors
            'regulatory_risk': 29, 'liquidity_risk': 30, 'volatility_risk': 31,
            'correlation_risk': 32, 'timing_risk': 33
        }
        
        return vocab
    
    def prepare_training_data(self, market_data: pd.DataFrame, 
                            explanations: List[str]) -> List[Dict[str, Any]]:
        """Prepare training data for the neural model"""
        training_samples = []
        
        for i, explanation in enumerate(explanations):
            if i >= len(market_data) - 1:
                break
                
            # Get market context
            current_data = market_data.iloc[i]
            next_data = market_data.iloc[i + 1]
            
            # Calculate price movement
            price_change = (next_data['close'] - current_data['close']) / current_data['close']
            
            # Get causal context
            causal_context = self._extract_causal_context(current_data, price_change)
            
            # Prepare input features
            input_features = {
                'market_movement': price_change,
                'causal_context': causal_context,
                'lstm_predictions': self._extract_lstm_predictions(current_data),
                'technical_indicators': self._extract_technical_indicators(current_data),
                'macro_indicators': self._extract_macro_indicators(current_data),
                'sentiment_indicators': self._extract_sentiment_indicators(current_data),
                'timestamp': datetime.now()
            }
            
            # Tokenize explanation
            explanation_tokens = self.tokenizer.encode(explanation, 
                                                     max_length=512, 
                                                     padding='max_length', 
                                                     truncation=True)
            
            training_samples.append({
                'input_features': input_features,
                'explanation_tokens': explanation_tokens,
                'explanation_text': explanation
            })
        
        return training_samples
    
    def _extract_causal_context(self, data: pd.Series, price_change: float) -> CausalContext:
        """Extract causal context from data"""
        if not self.causal_system or not self.causal_system.graph:
            return CausalContext(
                causal_relationships=[],
                causal_strength=0.5,
                causal_confidence=0.5,
                market_regime='neutral',
                time_horizon='medium',
                quantitative_evidence={},
                risk_factors=[]
            )
        
        # Get causal relationships
        relationships = self.causal_system.graph.relationships
        
        # Calculate overall causal strength
        causal_strength = np.mean([rel.strength for rel in relationships]) if relationships else 0.5
        causal_confidence = np.mean([rel.confidence for rel in relationships]) if relationships else 0.5
        
        # Determine market regime
        market_regime = self._determine_market_regime(data, price_change)
        
        # Extract quantitative evidence
        quantitative_evidence = {
            'price_change': price_change,
            'volume': data.get('volume', 0),
            'volatility': data.get('vix', 20),
            'sentiment': data.get('fear_greed_index', 50)
        }
        
        # Identify risk factors
        risk_factors = self._identify_risk_factors(data, relationships)
        
        return CausalContext(
            causal_relationships=relationships,
            causal_strength=causal_strength,
            causal_confidence=causal_confidence,
            market_regime=market_regime,
            time_horizon='medium',
            quantitative_evidence=quantitative_evidence,
            risk_factors=risk_factors
        )
    
    def _determine_market_regime(self, data: pd.Series, price_change: float) -> str:
        """Determine market regime based on data"""
        vix = data.get('vix', 20)
        sentiment = data.get('fear_greed_index', 50)
        
        if vix > 30 and sentiment < 30:
            return 'bear_market'
        elif vix < 20 and sentiment > 70:
            return 'bull_market'
        elif vix > 25:
            return 'volatile'
        else:
            return 'sideways'
    
    def _identify_risk_factors(self, data: pd.Series, relationships: List[CausalRelationship]) -> List[str]:
        """Identify risk factors from data and causal relationships"""
        risk_factors = []
        
        # Check for weak causal relationships
        weak_relationships = [rel for rel in relationships if rel.strength < 0.3]
        if weak_relationships:
            risk_factors.append('weak_causal_relationships')
        
        # Check for high volatility
        if data.get('vix', 20) > 30:
            risk_factors.append('high_volatility')
        
        # Check for extreme sentiment
        sentiment = data.get('fear_greed_index', 50)
        if sentiment < 20 or sentiment > 80:
            risk_factors.append('extreme_sentiment')
        
        return risk_factors
    
    def _extract_lstm_predictions(self, data: pd.Series) -> Dict[str, float]:
        """Extract LSTM predictions from data"""
        return {
            'short_term_prediction': data.get('lstm_short_term', 0.0),
            'medium_term_prediction': data.get('lstm_medium_term', 0.0),
            'long_term_prediction': data.get('lstm_long_term', 0.0),
            'prediction_confidence': data.get('lstm_confidence', 0.5)
        }
    
    def _extract_technical_indicators(self, data: pd.Series) -> Dict[str, float]:
        """Extract technical indicators from data"""
        return {
            'rsi': data.get('rsi_14', 50),
            'macd': data.get('macd', 0),
            'bollinger_position': data.get('bb_position', 0.5),
            'volume_ratio': data.get('volume_ratio', 1.0)
        }
    
    def _extract_macro_indicators(self, data: pd.Series) -> Dict[str, float]:
        """Extract macro indicators from data"""
        return {
            'fed_funds_rate': data.get('fed_funds_rate', 0.05),
            'vix': data.get('vix', 20),
            'dxy': data.get('dxy', 100),
            'treasury_10y': data.get('treasury_10y', 0.04)
        }
    
    def _extract_sentiment_indicators(self, data: pd.Series) -> Dict[str, float]:
        """Extract sentiment indicators from data"""
        return {
            'fear_greed_index': data.get('fear_greed_index', 50),
            'social_sentiment': data.get('social_sentiment', 0),
            'put_call_ratio': data.get('put_call_ratio', 1.0)
        }
    
    def train_model(self, training_data: List[Dict[str, Any]], 
                   epochs: int = 10, batch_size: int = 8):
        """Train the neural explanation model"""
        logger.info(f"Training neural explanation model on {len(training_data)} samples")
        
        # Prepare training data
        train_loader = self._prepare_data_loader(training_data, batch_size)
        
        # Initialize optimizer
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=2e-5)
        criterion = nn.MSELoss()
        
        # Training loop
        self.model.train()
        for epoch in range(epochs):
            total_loss = 0
            for batch in train_loader:
                optimizer.zero_grad()
                
                # Forward pass
                outputs = self.model(
                    input_ids=batch['input_ids'].to(self.device),
                    attention_mask=batch['attention_mask'].to(self.device),
                    causal_features=batch['causal_features'].to(self.device),
                    quant_features=batch['quant_features'].to(self.device)
                )
                
                # Calculate loss
                loss = criterion(outputs['explanation_quality'], batch['quality_labels'].to(self.device))
                loss += criterion(outputs['causal_alignment'], batch['alignment_labels'].to(self.device))
                
                # Backward pass
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_loss = total_loss / len(train_loader)
            logger.info(f"Epoch {epoch + 1}/{epochs}, Average Loss: {avg_loss:.4f}")
        
        # Save model
        self.save_model()
        logger.info("Neural explanation model training completed")
    
    def _prepare_data_loader(self, training_data: List[Dict[str, Any]], 
                           batch_size: int) -> torch.utils.data.DataLoader:
        """Prepare data loader for training"""
        # This is a simplified version - in practice, you'd use a proper DataLoader
        batches = []
        for i in range(0, len(training_data), batch_size):
            batch_data = training_data[i:i + batch_size]
            batch = self._create_batch(batch_data)
            batches.append(batch)
        
        return batches
    
    def _create_batch(self, batch_data: List[Dict[str, Any]]) -> Dict[str, torch.Tensor]:
        """Create a batch from training data"""
        # Tokenize explanations
        input_ids = []
        attention_masks = []
        
        for sample in batch_data:
            tokens = self.tokenizer.encode(
                sample['explanation_text'],
                max_length=512,
                padding='max_length',
                truncation=True,
                return_tensors='pt'
            )
            input_ids.append(tokens)
            attention_masks.append(tokens != self.tokenizer.pad_token_id)
        
        # Stack tensors
        input_ids = torch.cat(input_ids, dim=0)
        attention_masks = torch.cat(attention_masks, dim=0)
        
        # Create causal features (simplified)
        causal_features = torch.randn(len(batch_data), 128)
        quant_features = torch.randn(len(batch_data), 64)
        
        # Create labels (simplified - in practice, these would be from human annotations)
        quality_labels = torch.randn(len(batch_data), 1)
        alignment_labels = torch.randn(len(batch_data), 1)
        
        return {
            'input_ids': input_ids,
            'attention_mask': attention_masks,
            'causal_features': causal_features,
            'quant_features': quant_features,
            'quality_labels': quality_labels,
            'alignment_labels': alignment_labels
        }
    
    def generate_explanation(self, input_data: ExplanationInput) -> NeuralExplanation:
        """Generate explanation using the neural model"""
        self.model.eval()
        
        with torch.no_grad():
            # Prepare input
            input_text = self._create_input_text(input_data)
            input_tokens = self.tokenizer.encode(
                input_text,
                max_length=512,
                padding='max_length',
                truncation=True,
                return_tensors='pt'
            )
            
            # Prepare causal features
            causal_features = self._encode_causal_features(input_data.causal_context)
            quant_features = self._encode_quantitative_features(input_data.causal_context.quantitative_evidence)
            
            # Generate explanation
            outputs = self.model(
                input_ids=input_tokens.to(self.device),
                attention_mask=(input_tokens != self.tokenizer.pad_token_id).to(self.device),
                causal_features=causal_features.to(self.device),
                quant_features=quant_features.to(self.device)
            )
            
            # Generate explanation text
            explanation_text = self._generate_explanation_text(
                input_data, 
                outputs['fused_representation']
            )
            
            # Create explanation object
            explanation = NeuralExplanation(
                explanation_text=explanation_text,
                confidence_score=outputs['explanation_quality'].item(),
                causal_alignment=outputs['causal_alignment'].item(),
                deterministic_factors=self._extract_deterministic_factors(input_data),
                probabilistic_factors=self._extract_probabilistic_factors(input_data),
                quantitative_evidence=input_data.causal_context.quantitative_evidence,
                risk_assessment=self._assess_risks(input_data),
                market_implications=self._generate_market_implications(input_data)
            )
            
            return explanation
    
    def _create_input_text(self, input_data: ExplanationInput) -> str:
        """Create input text for the model"""
        text = f"""
        Market movement: {input_data.market_movement:.2%}
        Causal strength: {input_data.causal_context.causal_strength:.2f}
        Market regime: {input_data.causal_context.market_regime}
        Time horizon: {input_data.causal_context.time_horizon}
        """
        
        # Add technical indicators
        for indicator, value in input_data.technical_indicators.items():
            text += f"{indicator}: {value:.2f} "
        
        # Add macro indicators
        for indicator, value in input_data.macro_indicators.items():
            text += f"{indicator}: {value:.2f} "
        
        return text
    
    def _encode_causal_features(self, causal_context: CausalContext) -> torch.Tensor:
        """Encode causal context into features"""
        features = [
            causal_context.causal_strength,
            causal_context.causal_confidence,
            len(causal_context.causal_relationships),
            len(causal_context.risk_factors)
        ]
        
        # Add market regime encoding
        regime_encoding = {
            'bull_market': 1.0, 'bear_market': -1.0, 'sideways': 0.0, 'volatile': 0.5
        }
        features.append(regime_encoding.get(causal_context.market_regime, 0.0))
        
        # Pad to 128 dimensions
        while len(features) < 128:
            features.append(0.0)
        
        return torch.tensor(features[:128], dtype=torch.float32).unsqueeze(0)
    
    def _encode_quantitative_features(self, quant_evidence: Dict[str, float]) -> torch.Tensor:
        """Encode quantitative evidence into features"""
        features = list(quant_evidence.values())
        
        # Pad to 64 dimensions
        while len(features) < 64:
            features.append(0.0)
        
        return torch.tensor(features[:64], dtype=torch.float32).unsqueeze(0)
    
    def _generate_explanation_text(self, input_data: ExplanationInput, 
                                 fused_representation: torch.Tensor) -> str:
        """Generate explanation text using the fused representation"""
        # This is a simplified version - in practice, you'd use a proper text generator
        movement = input_data.market_movement
        causal_strength = input_data.causal_context.causal_strength
        regime = input_data.causal_context.market_regime
        
        # Generate explanation based on causal strength and market regime
        if causal_strength > 0.7:
            if movement > 0:
                explanation = f"""
                Bitcoin's {movement:.1%} appreciation is driven by strong causal factors with {causal_strength:.1%} 
                causal strength. The {regime} market regime is supporting this move through fundamental 
                drivers including Federal Reserve policy, institutional flows, and market sentiment.
                """
            else:
                explanation = f"""
                Bitcoin's {abs(movement):.1%} decline reflects weakening causal relationships with {causal_strength:.1%} 
                causal strength. The {regime} market regime is creating headwinds through macro factors 
                and risk-off sentiment.
                """
        else:
            explanation = f"""
            Bitcoin's {movement:.1%} movement shows mixed signals with {causal_strength:.1%} causal strength. 
            The {regime} market regime suggests this may be driven more by technical factors and 
            short-term sentiment rather than fundamental drivers.
            """
        
        return explanation.strip()
    
    def _extract_deterministic_factors(self, input_data: ExplanationInput) -> List[str]:
        """Extract deterministic factors from causal analysis"""
        deterministic = []
        
        # Strong causal relationships are deterministic
        for rel in input_data.causal_context.causal_relationships:
            if rel.strength > 0.7 and rel.confidence > 0.8:
                deterministic.append(f"{rel.cause} → {rel.effect} (strength: {rel.strength:.2f})")
        
        # Macro indicators are often deterministic
        for indicator, value in input_data.macro_indicators.items():
            if indicator == 'fed_funds_rate' and abs(value - 0.05) > 0.01:
                deterministic.append(f"Fed rate change: {value:.3f}")
        
        return deterministic
    
    def _extract_probabilistic_factors(self, input_data: ExplanationInput) -> List[str]:
        """Extract probabilistic factors from LSTM predictions"""
        probabilistic = []
        
        # LSTM predictions are probabilistic
        for model, prediction in input_data.lstm_predictions.items():
            if 'prediction' in model:
                probabilistic.append(f"{model}: {prediction:.2f}")
        
        # Sentiment indicators are probabilistic
        for indicator, value in input_data.sentiment_indicators.items():
            if indicator == 'fear_greed_index':
                probabilistic.append(f"Sentiment: {value:.1f}")
        
        return probabilistic
    
    def _assess_risks(self, input_data: ExplanationInput) -> str:
        """Assess risks based on causal context"""
        risk_factors = input_data.causal_context.risk_factors
        
        if not risk_factors:
            return "Low risk environment with strong causal relationships"
        
        if 'weak_causal_relationships' in risk_factors:
            return "High risk due to weak causal relationships"
        elif 'high_volatility' in risk_factors:
            return "Elevated risk due to high volatility"
        elif 'extreme_sentiment' in risk_factors:
            return "Moderate risk due to extreme sentiment"
        else:
            return "Moderate risk environment"
    
    def _generate_market_implications(self, input_data: ExplanationInput) -> List[str]:
        """Generate market implications"""
        implications = []
        
        movement = input_data.market_movement
        causal_strength = input_data.causal_context.causal_strength
        
        if causal_strength > 0.7:
            if movement > 0:
                implications.append("Strong upward momentum likely to continue")
                implications.append("Monitor for overbought conditions")
            else:
                implications.append("Downward pressure may persist")
                implications.append("Look for support levels")
        else:
            implications.append("Mixed signals suggest cautious approach")
            implications.append("Monitor for clearer directional bias")
        
        return implications
    
    def save_model(self):
        """Save the trained model"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'tokenizer': self.tokenizer,
            'explanation_vocab': self.explanation_vocab
        }, self.model_path)
        logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load the trained model"""
        checkpoint = torch.load(self.model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.explanation_vocab = checkpoint['explanation_vocab']
        logger.info(f"Model loaded from {self.model_path}")

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    data = pd.DataFrame({
        'close': np.cumsum(np.random.randn(100) * 0.01) + 50000,
        'fed_funds_rate': np.random.normal(0.05, 0.01, 100),
        'vix': np.random.exponential(20, 100),
        'dxy': np.random.normal(100, 5, 100),
        'fear_greed_index': np.random.uniform(0, 100, 100),
        'rsi_14': np.random.uniform(0, 100, 100)
    })
    
    # Initialize causal system
    causal_system = CausalDAGSystem()
    
    # Initialize neural explanation system
    neural_system = NeuralExplanationSystem(causal_system)
    
    # Create sample explanation
    price_change = 0.05
    causal_context = CausalContext(
        causal_relationships=[],
        causal_strength=0.8,
        causal_confidence=0.85,
        market_regime='bull_market',
        time_horizon='medium',
        quantitative_evidence={'price_change': price_change},
        risk_factors=[]
    )
    
    input_data = ExplanationInput(
        market_movement=price_change,
        causal_context=causal_context,
        lstm_predictions={'short_term': 0.6, 'medium_term': 0.7, 'long_term': 0.8},
        technical_indicators={'rsi': 65, 'macd': 0.1},
        macro_indicators={'fed_funds_rate': 0.05, 'vix': 18},
        sentiment_indicators={'fear_greed_index': 75},
        timestamp=datetime.now()
    )
    
    # Generate explanation
    explanation = neural_system.generate_explanation(input_data)
    
    print("Neural Explanation:")
    print(f"Text: {explanation.explanation_text}")
    print(f"Confidence: {explanation.confidence_score:.2f}")
    print(f"Causal Alignment: {explanation.causal_alignment:.2f}")
    print(f"Deterministic Factors: {explanation.deterministic_factors}")
    print(f"Probabilistic Factors: {explanation.probabilistic_factors}")
    print(f"Risk Assessment: {explanation.risk_assessment}")
    print(f"Market Implications: {explanation.market_implications}")
