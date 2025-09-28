#!/usr/bin/env python3
"""
Enhanced ContractIQ Model Training Script - Optimized for Better Accuracy
Improved training with better hyperparameters, validation, and metrics
"""

import torch
import pandas as pd
import numpy as np
import argparse
import time
import os
import json
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns

from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments, 
    Trainer, 
    DataCollatorWithPadding,
    EarlyStoppingCallback
)
from datasets import Dataset

class EnhancedContractRiskModel:
    """Enhanced ContractIQ model with improved accuracy"""
    
    def __init__(self, model_name="nlpaueb/legal-bert-base-uncased"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = self.setup_device()
        self.training_history = []
        
    def setup_device(self):
        """Configure optimal device for training"""
        if torch.backends.mps.is_available():
            device = torch.device("mps")
            print("✅ M2 GPU (Metal Performance Shaders) detected!")
        else:
            device = torch.device("cpu")
            print("⚠️  Using CPU (slower training)")
        return device
    
    def load_enhanced_data(self, data_path="data/enhanced_legal_contracts_training.xlsx"):
        """Load enhanced training data"""
        print(f"📚 Loading enhanced training data from {data_path}...")
        
        try:
            df = pd.read_excel(data_path)
            print(f"✅ Loaded {len(df)} samples")
            
            # Data quality checks
            print(f"📊 Data Quality Analysis:")
            print(f"   - Risk score range: {df['risk_score'].min():.3f} to {df['risk_score'].max():.3f}")
            print(f"   - Average clause length: {df['clause_text'].str.len().mean():.0f} chars")
            print(f"   - Categories: {df['category'].nunique()}")
            print(f"   - Risk distribution:")
            
            # Create risk level distribution
            df['risk_level'] = pd.cut(df['risk_score'], 
                                    bins=[0, 0.3, 0.6, 0.8, 1.0], 
                                    labels=['Low', 'Medium', 'High', 'Critical'])
            print(df['risk_level'].value_counts())
            
            return df
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None
    
    def prepare_dataset(self, df, test_size=0.2, validation_size=0.1):
        """Prepare train/validation/test splits"""
        print("🔄 Preparing dataset splits...")
        
        # Stratified split to maintain risk distribution
        train_df, temp_df = train_test_split(
            df, test_size=(test_size + validation_size), 
            random_state=42, stratify=df['risk_level']
        )
        
        val_df, test_df = train_test_split(
            temp_df, test_size=(test_size / (test_size + validation_size)), 
            random_state=42, stratify=temp_df['risk_level']
        )
        
        print(f"📊 Dataset splits:")
        print(f"   - Training: {len(train_df)} samples")
        print(f"   - Validation: {len(val_df)} samples") 
        print(f"   - Test: {len(test_df)} samples")
        
        return train_df, val_df, test_df
    
    def tokenize_data(self, df):
        """Tokenize text data for model training"""
        def tokenize_function(examples):
            return self.tokenizer(
                examples['clause_text'],
                truncation=True,
                padding=True,
                max_length=512,
                return_tensors="pt"
            )
        
        # Create HuggingFace Dataset
        dataset = Dataset.from_pandas(df[['clause_text', 'risk_score']])
        dataset = dataset.map(tokenize_function, batched=True)
        dataset = dataset.rename_column('risk_score', 'labels')
        
        return dataset
    
    def setup_model_and_tokenizer(self):
        """Initialize tokenizer and model"""
        print(f"🤖 Setting up model: {self.model_name}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        # Load model for regression (1 output for risk score)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=1,  # Regression task
            problem_type="regression"
        )
        
        # Move to device
        self.model = self.model.to(self.device)
        print(f"✅ Model loaded on {self.device}")
    
    def create_training_args(self, output_dir="./enhanced_contractiq_model"):
        """Create optimized training arguments"""
        return TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=5,  # Increased epochs
            per_device_train_batch_size=8,  # Larger batch size
            per_device_eval_batch_size=8,
            warmup_steps=100,  # Warmup for better convergence
            weight_decay=0.01,  # Regularization
            logging_dir='./logs',
            logging_steps=10,
            evaluation_strategy="steps",
            eval_steps=50,
            save_strategy="steps",
            save_steps=100,
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            learning_rate=2e-5,  # Optimized learning rate
            adam_epsilon=1e-8,
            max_grad_norm=1.0,
            dataloader_num_workers=0,  # Fix for M2 compatibility
            remove_unused_columns=False,
            push_to_hub=False,
            report_to=None  # Disable wandb/tensorboard
        )
    
    def compute_metrics(self, eval_pred):
        """Compute evaluation metrics"""
        predictions, labels = eval_pred
        predictions = predictions.squeeze()
        
        # Ensure predictions are in valid range [0, 1]
        predictions = np.clip(predictions, 0, 1)
        
        mse = mean_squared_error(labels, predictions)
        mae = mean_absolute_error(labels, predictions)
        r2 = r2_score(labels, predictions)
        
        # Custom accuracy metric (within 0.1 range)
        accuracy = np.mean(np.abs(predictions - labels) < 0.1)
        
        return {
            'mse': mse,
            'mae': mae,
            'r2': r2,
            'accuracy_01': accuracy,
            'rmse': np.sqrt(mse)
        }
    
    def train_model(self, train_dataset, val_dataset):
        """Train the enhanced model"""
        print("🚀 Starting enhanced model training...")
        
        # Setup training arguments
        training_args = self.create_training_args()
        
        # Create trainer with early stopping
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            tokenizer=self.tokenizer,
            data_collator=DataCollatorWithPadding(tokenizer=self.tokenizer),
            compute_metrics=self.compute_metrics,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
        )
        
        # Train model
        start_time = time.time()
        train_result = trainer.train()
        training_time = time.time() - start_time
        
        print(f"✅ Training completed in {training_time:.2f} seconds")
        print(f"📊 Final training loss: {train_result.training_loss:.4f}")
        
        # Save model
        trainer.save_model()
        print(f"💾 Model saved to: {training_args.output_dir}")
        
        return trainer, train_result
    
    def evaluate_model(self, trainer, test_dataset, test_df):
        """Comprehensive model evaluation"""
        print("🔍 Evaluating model performance...")
        
        # Get predictions
        predictions = trainer.predict(test_dataset)
        y_pred = predictions.predictions.squeeze()
        y_true = test_df['risk_score'].values
        
        # Clip predictions to valid range
        y_pred = np.clip(y_pred, 0, 1)
        
        # Calculate metrics
        metrics = {
            'mse': mean_squared_error(y_true, y_pred),
            'mae': mean_absolute_error(y_true, y_pred),
            'r2': r2_score(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'accuracy_01': np.mean(np.abs(y_pred - y_true) < 0.1),
            'accuracy_05': np.mean(np.abs(y_pred - y_true) < 0.05)
        }
        
        print("📊 Model Performance Metrics:")
        for metric, value in metrics.items():
            print(f"   - {metric.upper()}: {value:.4f}")
        
        # Create evaluation plots
        self.create_evaluation_plots(y_true, y_pred, test_df)
        
        # Save evaluation results
        eval_results = {
            'metrics': metrics,
            'predictions': y_pred.tolist(),
            'actual': y_true.tolist(),
            'test_samples': len(test_df),
            'evaluation_date': datetime.now().isoformat()
        }
        
        with open('model_evaluation_results.json', 'w') as f:
            json.dump(eval_results, f, indent=2)
        
        return metrics, y_pred
    
    def create_evaluation_plots(self, y_true, y_pred, test_df):
        """Create evaluation plots"""
        plt.figure(figsize=(15, 5))
        
        # Plot 1: Actual vs Predicted
        plt.subplot(1, 3, 1)
        plt.scatter(y_true, y_pred, alpha=0.6)
        plt.plot([0, 1], [0, 1], 'r--', lw=2)
        plt.xlabel('Actual Risk Score')
        plt.ylabel('Predicted Risk Score')
        plt.title('Actual vs Predicted Risk Scores')
        plt.grid(True, alpha=0.3)
        
        # Plot 2: Residuals
        plt.subplot(1, 3, 2)
        residuals = y_pred - y_true
        plt.scatter(y_true, residuals, alpha=0.6)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('Actual Risk Score')
        plt.ylabel('Residuals')
        plt.title('Residual Plot')
        plt.grid(True, alpha=0.3)
        
        # Plot 3: Error distribution by category
        plt.subplot(1, 3, 3)
        test_df_copy = test_df.copy()
        test_df_copy['error'] = np.abs(y_pred - y_true)
        category_errors = test_df_copy.groupby('category')['error'].mean().sort_values()
        
        plt.barh(range(len(category_errors)), category_errors.values)
        plt.yticks(range(len(category_errors)), category_errors.index)
        plt.xlabel('Mean Absolute Error')
        plt.title('Error by Category')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('model_evaluation_plots.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("📈 Evaluation plots saved to: model_evaluation_plots.png")

def main():
    """Main training function"""
    print("🚀 Enhanced ContractIQ Model Training")
    print("=" * 50)
    
    # Initialize model
    model = EnhancedContractRiskModel()
    
    # Load data
    df = model.load_enhanced_data()
    if df is None:
        print("❌ Failed to load training data")
        return
    
    # Prepare datasets
    train_df, val_df, test_df = model.prepare_dataset(df)
    
    # Setup model and tokenizer
    model.setup_model_and_tokenizer()
    
    # Tokenize datasets
    train_dataset = model.tokenize_data(train_df)
    val_dataset = model.tokenize_data(val_df)
    test_dataset = model.tokenize_data(test_df)
    
    # Train model
    trainer, train_result = model.train_model(train_dataset, val_dataset)
    
    # Evaluate model
    metrics, predictions = model.evaluate_model(trainer, test_dataset, test_df)
    
    print("\n🎉 Enhanced model training completed!")
    print(f"📊 Key Performance Improvements:")
    print(f"   - Training samples: {len(df)} (vs 34 original)")
    print(f"   - Model accuracy (±0.1): {metrics['accuracy_01']:.1%}")
    print(f"   - Model accuracy (±0.05): {metrics['accuracy_05']:.1%}")
    print(f"   - R² Score: {metrics['r2']:.3f}")
    print(f"   - RMSE: {metrics['rmse']:.3f}")
    
    # Copy enhanced model to production location
    import shutil
    production_path = "./contractiq_model"
    enhanced_path = "./enhanced_contractiq_model"
    
    if os.path.exists(production_path):
        backup_path = f"./contractiq_model_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.move(production_path, backup_path)
        print(f"🔒 Original model backed up to: {backup_path}")
    
    shutil.copytree(enhanced_path, production_path)
    print(f"✅ Enhanced model deployed to: {production_path}")

if __name__ == "__main__":
    main()