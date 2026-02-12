"""
Causal BERT Training Pipeline
Trains BERT model on hedge fund manager explanations with causal estimates
"""

import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer, BertModel, BertForSequenceGeneration, AdamW, get_linear_schedule_with_warmup
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import json
import logging
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import pickle
import os

from config import config
from causal_dag_system import CausalDAGSystem
from neural_explanation_system import CausalBERTExplanationModel, NeuralExplanationSystem
from explanation_training_data_generator import ExplanationTrainingDataGenerator

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExplanationDataset(Dataset):
    """Dataset for explanation training"""
    
    def __init__(self, explanations: List[Dict[str, Any]], tokenizer, max_length: int = 512):
        self.explanations = explanations
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.explanations)
    
    def __getitem__(self, idx):
        explanation = self.explanations[idx]
        
        # Tokenize explanation text
        inputs = self.tokenizer(
            explanation['explanation_text'],
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        # Extract causal features
        scenario = explanation['scenario']
        causal_features = self._extract_causal_features(scenario)
        
        # Extract quantitative features
        quant_features = self._extract_quantitative_features(explanation['quantitative_evidence'])
        
        # Extract labels
        quality_label = explanation['confidence_score']
        alignment_label = explanation['causal_alignment']
        
        return {
            'input_ids': inputs['input_ids'].squeeze(),
            'attention_mask': inputs['attention_mask'].squeeze(),
            'causal_features': torch.tensor(causal_features, dtype=torch.float32),
            'quant_features': torch.tensor(quant_features, dtype=torch.float32),
            'quality_label': torch.tensor(quality_label, dtype=torch.float32),
            'alignment_label': torch.tensor(alignment_label, dtype=torch.float32),
            'explanation_text': explanation['explanation_text']
        }
    
    def _extract_causal_features(self, scenario) -> List[float]:
        """Extract causal features from scenario"""
        features = [
            scenario.causal_strength,
            len(scenario.risk_factors),
            1.0 if scenario.market_regime == 'bull_market' else 0.0,
            1.0 if scenario.market_regime == 'bear_market' else 0.0,
            1.0 if scenario.market_regime == 'volatile' else 0.0,
            1.0 if scenario.time_horizon == 'short_term' else 0.0,
            1.0 if scenario.time_horizon == 'medium_term' else 0.0,
            1.0 if scenario.time_horizon == 'long_term' else 0.0,
        ]
        
        # Add macro factors
        features.extend([
            scenario.macro_factors['fed_funds_rate'],
            scenario.macro_factors['vix'] / 100.0,  # Normalize
            scenario.macro_factors['dxy'] / 100.0,  # Normalize
            scenario.macro_factors['inflation']
        ])
        
        # Add technical factors
        features.extend([
            scenario.technical_factors['rsi'] / 100.0,  # Normalize
            scenario.technical_factors['macd'],
            scenario.technical_factors['bollinger_position'],
            scenario.technical_factors['volume_ratio']
        ])
        
        # Add sentiment factors
        features.extend([
            scenario.sentiment_factors['fear_greed_index'] / 100.0,  # Normalize
            scenario.sentiment_factors['social_sentiment'],
            scenario.sentiment_factors['put_call_ratio']
        ])
        
        # Pad to 128 dimensions
        while len(features) < 128:
            features.append(0.0)
        
        return features[:128]
    
    def _extract_quantitative_features(self, quant_evidence: Dict[str, float]) -> List[float]:
        """Extract quantitative features from evidence"""
        features = [
            quant_evidence.get('price_change', 0.0),
            quant_evidence.get('causal_strength', 0.0),
            quant_evidence.get('vix', 20.0) / 100.0,  # Normalize
            quant_evidence.get('rsi', 50.0) / 100.0,  # Normalize
            quant_evidence.get('fear_greed_index', 50.0) / 100.0,  # Normalize
            quant_evidence.get('volume_ratio', 1.0)
        ]
        
        # Pad to 64 dimensions
        while len(features) < 64:
            features.append(0.0)
        
        return features[:64]

class CausalBERTTrainingPipeline:
    """Main training pipeline for causal BERT model"""
    
    def __init__(self, model_path: str = 'models/causal_bert_explanation'):
        self.model_path = model_path
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Initialize tokenizer
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        
        # Initialize model
        self.model = CausalBERTExplanationModel()
        self.model.to(self.device)
        
        # Training history
        self.training_history = []
        
        logger.info(f"Initialized training pipeline on {self.device}")
    
    def prepare_training_data(self, num_samples: int = 10000) -> Tuple[DataLoader, DataLoader]:
        """Prepare training and validation data"""
        logger.info(f"Generating {num_samples} training samples...")
        
        # Generate training data
        generator = ExplanationTrainingDataGenerator()
        training_data = generator.generate_training_explanations(num_samples)
        
        # Split into train and validation
        train_data, val_data = train_test_split(training_data, test_size=0.2, random_state=42)
        
        # Create datasets
        train_dataset = ExplanationDataset(train_data, self.tokenizer)
        val_dataset = ExplanationDataset(val_data, self.tokenizer)
        
        # Create data loaders
        train_loader = DataLoader(train_dataset, batch_size=8, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=8, shuffle=False)
        
        logger.info(f"Training samples: {len(train_dataset)}")
        logger.info(f"Validation samples: {len(val_dataset)}")
        
        return train_loader, val_loader
    
    def train_model(self, train_loader: DataLoader, val_loader: DataLoader, 
                   epochs: int = 10, learning_rate: float = 2e-5):
        """Train the causal BERT model"""
        logger.info(f"Starting training for {epochs} epochs...")
        
        # Initialize optimizer
        optimizer = AdamW(self.model.parameters(), lr=learning_rate)
        
        # Calculate total training steps
        total_steps = len(train_loader) * epochs
        
        # Initialize scheduler
        scheduler = get_linear_schedule_with_warmup(
            optimizer,
            num_warmup_steps=total_steps // 10,
            num_training_steps=total_steps
        )
        
        # Loss functions
        mse_loss = nn.MSELoss()
        bce_loss = nn.BCELoss()
        
        # Training loop
        self.model.train()
        for epoch in range(epochs):
            total_train_loss = 0
            total_val_loss = 0
            
            # Training phase
            for batch_idx, batch in enumerate(train_loader):
                # Move to device
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                causal_features = batch['causal_features'].to(self.device)
                quant_features = batch['quant_features'].to(self.device)
                quality_labels = batch['quality_label'].to(self.device)
                alignment_labels = batch['alignment_label'].to(self.device)
                
                # Zero gradients
                optimizer.zero_grad()
                
                # Forward pass
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    causal_features=causal_features,
                    quant_features=quant_features
                )
                
                # Calculate losses
                quality_loss = mse_loss(outputs['explanation_quality'], quality_labels.unsqueeze(1))
                alignment_loss = mse_loss(outputs['causal_alignment'], alignment_labels.unsqueeze(1))
                
                # Combined loss
                total_loss = quality_loss + alignment_loss
                
                # Backward pass
                total_loss.backward()
                
                # Gradient clipping
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                # Update parameters
                optimizer.step()
                scheduler.step()
                
                total_train_loss += total_loss.item()
                
                if batch_idx % 100 == 0:
                    logger.info(f"Epoch {epoch+1}/{epochs}, Batch {batch_idx}/{len(train_loader)}, Loss: {total_loss.item():.4f}")
            
            # Validation phase
            self.model.eval()
            with torch.no_grad():
                for batch in val_loader:
                    # Move to device
                    input_ids = batch['input_ids'].to(self.device)
                    attention_mask = batch['attention_mask'].to(self.device)
                    causal_features = batch['causal_features'].to(self.device)
                    quant_features = batch['quant_features'].to(self.device)
                    quality_labels = batch['quality_label'].to(self.device)
                    alignment_labels = batch['alignment_label'].to(self.device)
                    
                    # Forward pass
                    outputs = self.model(
                        input_ids=input_ids,
                        attention_mask=attention_mask,
                        causal_features=causal_features,
                        quant_features=quant_features
                    )
                    
                    # Calculate losses
                    quality_loss = mse_loss(outputs['explanation_quality'], quality_labels.unsqueeze(1))
                    alignment_loss = mse_loss(outputs['causal_alignment'], alignment_labels.unsqueeze(1))
                    total_loss = quality_loss + alignment_loss
                    
                    total_val_loss += total_loss.item()
            
            # Calculate average losses
            avg_train_loss = total_train_loss / len(train_loader)
            avg_val_loss = total_val_loss / len(val_loader)
            
            # Store training history
            self.training_history.append({
                'epoch': epoch + 1,
                'train_loss': avg_train_loss,
                'val_loss': avg_val_loss
            })
            
            logger.info(f"Epoch {epoch+1}/{epochs} - Train Loss: {avg_train_loss:.4f}, Val Loss: {avg_val_loss:.4f}")
            
            # Save checkpoint
            if (epoch + 1) % 5 == 0:
                self.save_checkpoint(epoch + 1)
        
        # Save final model
        self.save_model()
        logger.info("Training completed!")
    
    def evaluate_model(self, val_loader: DataLoader) -> Dict[str, float]:
        """Evaluate the trained model"""
        logger.info("Evaluating model...")
        
        self.model.eval()
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for batch in val_loader:
                # Move to device
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                causal_features = batch['causal_features'].to(self.device)
                quant_features = batch['quant_features'].to(self.device)
                quality_labels = batch['quality_label'].to(self.device)
                alignment_labels = batch['alignment_label'].to(self.device)
                
                # Forward pass
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    causal_features=causal_features,
                    quant_features=quant_features
                )
                
                # Store predictions and labels
                all_predictions.extend(outputs['explanation_quality'].cpu().numpy())
                all_labels.extend(quality_labels.cpu().numpy())
        
        # Calculate metrics
        predictions = np.array(all_predictions).flatten()
        labels = np.array(all_labels)
        
        mse = np.mean((predictions - labels) ** 2)
        mae = np.mean(np.abs(predictions - labels))
        r2 = 1 - (np.sum((labels - predictions) ** 2) / np.sum((labels - np.mean(labels)) ** 2))
        
        metrics = {
            'mse': mse,
            'mae': mae,
            'r2': r2
        }
        
        logger.info(f"Evaluation metrics: {metrics}")
        return metrics
    
    def generate_explanation(self, market_data: pd.DataFrame, 
                           price_change: float) -> str:
        """Generate explanation using trained model"""
        # This would use the trained model to generate explanations
        # For now, return a placeholder
        return f"Generated explanation for {price_change:.2%} price change using trained BERT model"
    
    def save_model(self):
        """Save the trained model"""
        os.makedirs(self.model_path, exist_ok=True)
        
        # Save model state
        torch.save(self.model.state_dict(), os.path.join(self.model_path, 'model.pth'))
        
        # Save tokenizer
        self.tokenizer.save_pretrained(self.model_path)
        
        # Save training history
        with open(os.path.join(self.model_path, 'training_history.json'), 'w') as f:
            json.dump(self.training_history, f, indent=2)
        
        logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load the trained model"""
        # Load model state
        model_path = os.path.join(self.model_path, 'model.pth')
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            logger.info(f"Model loaded from {model_path}")
        else:
            logger.warning(f"No trained model found at {model_path}")
    
    def save_checkpoint(self, epoch: int):
        """Save training checkpoint"""
        checkpoint_path = os.path.join(self.model_path, f'checkpoint_epoch_{epoch}.pth')
        torch.save({
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'training_history': self.training_history
        }, checkpoint_path)
        logger.info(f"Checkpoint saved at epoch {epoch}")

class CausalExplanationTrainer:
    """Main trainer class for causal explanations"""
    
    def __init__(self):
        self.pipeline = CausalBERTTrainingPipeline()
        self.causal_system = CausalDAGSystem()
        
    def train_explanation_model(self, num_samples: int = 10000, epochs: int = 10):
        """Train the explanation model"""
        logger.info("Starting causal explanation model training...")
        
        # Prepare training data
        train_loader, val_loader = self.pipeline.prepare_training_data(num_samples)
        
        # Train model
        self.pipeline.train_model(train_loader, val_loader, epochs)
        
        # Evaluate model
        metrics = self.pipeline.evaluate_model(val_loader)
        
        logger.info("Training completed!")
        return metrics
    
    def generate_explanation(self, market_data: pd.DataFrame, 
                           price_change: float) -> str:
        """Generate explanation using trained model"""
        return self.pipeline.generate_explanation(market_data, price_change)

# Example usage
if __name__ == "__main__":
    # Initialize trainer
    trainer = CausalExplanationTrainer()
    
    # Train model
    print("Training causal explanation model...")
    metrics = trainer.train_explanation_model(num_samples=1000, epochs=5)
    
    print(f"Training completed with metrics: {metrics}")
    
    # Generate sample explanation
    sample_data = pd.DataFrame({
        'close': [50000, 52000],
        'fed_funds_rate': [0.05, 0.05],
        'vix': [20, 18],
        'dxy': [100, 99]
    })
    
    explanation = trainer.generate_explanation(sample_data, 0.04)
    print(f"Generated explanation: {explanation}")







