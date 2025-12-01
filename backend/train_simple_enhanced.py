#!/usr/bin/env python3
"""
Simplified Enhanced ContractIQ Model Training - No plotting dependencies
Focus on training with improved hyperparameters and validation
"""

import torch
import pandas as pd
import numpy as np
import os
import json
import time
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments, 
    Trainer, 
    DataCollatorWithPadding,
    EarlyStoppingCallback
)
from datasets import Dataset

class SimplifiedEnhancedModel:
    """Simplified enhanced model training without plotting"""
    
    def __init__(self, model_name="nlpaueb/legal-bert-base-uncased"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = self.setup_device()
        
    def setup_device(self):
        """Configure optimal device"""
        if torch.backends.mps.is_available():
            device = torch.device("mps")
            print("✅ M2 GPU detected and ready!")
        else:
            device = torch.device("cpu")
            print("⚠️  Using CPU")
        return device
    
    def load_data(self, data_path="data/enhanced_legal_contracts_training.xlsx"):
        """Load enhanced training data"""
        print(f"📚 Loading data from {data_path}...")
        
        try:
            df = pd.read_excel(data_path)
            print(f"✅ Loaded {len(df)} samples")
            
            # Quick data analysis
            print(f"📊 Risk score range: {df['risk_score'].min():.3f} to {df['risk_score'].max():.3f}")
            print(f"📋 Categories: {df['category'].nunique()}")
            
            # Create risk levels for stratification
            df['risk_level'] = pd.cut(df['risk_score'], 
                                    bins=[0, 0.3, 0.6, 0.8, 1.0], 
                                    labels=['Low', 'Medium', 'High', 'Critical'])
            
            return df
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None
    
    def prepare_splits(self, df, test_size=0.2, val_size=0.1):
        """Create train/val/test splits"""
        print("🔄 Creating dataset splits...")
        
        # Stratified splits
        train_df, temp_df = train_test_split(
            df, test_size=(test_size + val_size), 
            random_state=42, stratify=df['risk_level']
        )
        
        val_df, test_df = train_test_split(
            temp_df, test_size=(test_size / (test_size + val_size)), 
            random_state=42, stratify=temp_df['risk_level']
        )
        
        print(f"📊 Training: {len(train_df)}, Validation: {len(val_df)}, Test: {len(test_df)}")
        return train_df, val_df, test_df
    
    def setup_model(self):
        """Initialize model and tokenizer"""
        print(f"🤖 Loading {self.model_name}...")
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=1,
            problem_type="regression"
        )
        self.model = self.model.to(self.device)
        print(f"✅ Model ready on {self.device}")
    
    def tokenize_dataset(self, df):
        """Convert dataframe to tokenized dataset"""
        def tokenize_function(examples):
            return self.tokenizer(
                examples['clause_text'],
                truncation=True,
                padding=True,
                max_length=512,
                return_tensors=None  # Don't return tensors here
            )
        
        dataset = Dataset.from_pandas(df[['clause_text', 'risk_score']])
        dataset = dataset.map(tokenize_function, batched=True, remove_columns=['clause_text'])
        dataset = dataset.rename_column('risk_score', 'labels')
        return dataset
    
    def compute_metrics(self, eval_pred):
        """Calculate evaluation metrics"""
        predictions, labels = eval_pred
        predictions = predictions.squeeze()
        predictions = np.clip(predictions, 0, 1)
        
        mse = mean_squared_error(labels, predictions)
        mae = mean_absolute_error(labels, predictions)
        r2 = r2_score(labels, predictions)
        accuracy_01 = np.mean(np.abs(predictions - labels) < 0.1)
        accuracy_05 = np.mean(np.abs(predictions - labels) < 0.05)
        
        return {
            'mse': mse,
            'mae': mae,
            'r2': r2,
            'rmse': np.sqrt(mse),
            'accuracy_01': accuracy_01,
            'accuracy_05': accuracy_05
        }
    
    def train(self, train_dataset, val_dataset, output_dir="./enhanced_contractiq_model"):
        """Train the model"""
        print("🚀 Starting training...")
        
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=4,
            per_device_train_batch_size=8,
            per_device_eval_batch_size=8,
            warmup_steps=50,
            weight_decay=0.01,
            logging_steps=10,
            eval_strategy="steps",  # Fixed parameter name
            eval_steps=25,
            save_strategy="steps",
            save_steps=50,
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            learning_rate=2e-5,
            dataloader_num_workers=0,  # M2 compatibility
            remove_unused_columns=False,
            report_to=None
        )
        
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            tokenizer=self.tokenizer,
            data_collator=DataCollatorWithPadding(tokenizer=self.tokenizer),
            compute_metrics=self.compute_metrics,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]
        )
        
        start_time = time.time()
        result = trainer.train()
        training_time = time.time() - start_time
        
        print(f"✅ Training completed in {training_time:.1f}s")
        print(f"📊 Final loss: {result.training_loss:.4f}")
        
        trainer.save_model()
        return trainer, result
    
    def evaluate(self, trainer, test_dataset, test_df):
        """Evaluate the trained model"""
        print("🔍 Evaluating model...")
        
        predictions = trainer.predict(test_dataset)
        y_pred = np.clip(predictions.predictions.squeeze(), 0, 1)
        y_true = test_df['risk_score'].values
        
        metrics = {
            'mse': mean_squared_error(y_true, y_pred),
            'mae': mean_absolute_error(y_true, y_pred),
            'r2': r2_score(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'accuracy_01': np.mean(np.abs(y_pred - y_true) < 0.1),
            'accuracy_05': np.mean(np.abs(y_pred - y_true) < 0.05)
        }
        
        print("📊 Evaluation Results:")
        for name, value in metrics.items():
            print(f"   - {name.upper()}: {value:.4f}")
        
        # Save results
        results = {
            'metrics': metrics,
            'test_samples': len(test_df),
            'timestamp': datetime.now().isoformat()
        }
        
        with open('evaluation_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return metrics

def main():
    """Main training function"""
    print("🚀 Enhanced ContractIQ Training (Simplified)")
    print("=" * 50)
    
    # Initialize
    model = SimplifiedEnhancedModel()
    
    # Load and prepare data
    df = model.load_data()
    if df is None:
        return
    
    train_df, val_df, test_df = model.prepare_splits(df)
    
    # Setup model
    model.setup_model()
    
    # Create datasets
    train_dataset = model.tokenize_dataset(train_df)
    val_dataset = model.tokenize_dataset(val_df)
    test_dataset = model.tokenize_dataset(test_df)
    
    # Train
    trainer, result = model.train(train_dataset, val_dataset)
    
    # Evaluate
    metrics = model.evaluate(trainer, test_dataset, test_df)
    
    print("\n🎉 Training Complete!")
    print(f"📈 Key Improvements:")
    print(f"   - Training samples: {len(df)} (vs 34 original)")
    print(f"   - Accuracy (±0.1): {metrics['accuracy_01']:.1%}")
    print(f"   - Accuracy (±0.05): {metrics['accuracy_05']:.1%}")
    print(f"   - R² Score: {metrics['r2']:.3f}")
    print(f"   - RMSE: {metrics['rmse']:.3f}")
    
    # Deploy to production
    import shutil
    production_path = "./contractiq_model"
    enhanced_path = "./enhanced_contractiq_model"
    
    if os.path.exists(production_path):
        backup_path = f"./contractiq_model_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.move(production_path, backup_path)
        print(f"🔒 Backed up original to: {backup_path}")
    
    shutil.copytree(enhanced_path, production_path)
    print(f"✅ Enhanced model deployed!")
    
    return metrics

if __name__ == "__main__":
    main()