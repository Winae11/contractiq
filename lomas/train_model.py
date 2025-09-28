#!/usr/bin/env python3
"""
ContractIQ Model Training Script - Optimized for MacBook M2
Trains LegalBERT on CUAD dataset + custom contract data
"""

import torch
import pandas as pd
import numpy as np
import argparse
import time
import os
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error

from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments, 
    Trainer, 
    DataCollatorWithPadding
)
from datasets import Dataset, load_dataset

class M2ContractRiskModel:
    """MacBook M2 optimized contract risk assessment model"""
    
    def __init__(self):
        self.model_name = "nlpaueb/legal-bert-base-uncased"
        self.tokenizer = None
        self.model = None
        self.device = self.setup_m2_device()
        
    def setup_m2_device(self):
        """Configure optimal device for M2 training"""
        if torch.backends.mps.is_available():
            device = torch.device("mps")
            print("✅ M2 GPU (Metal Performance Shaders) detected and ready!")
            print(f"🚀 Training will be accelerated on M2 chip")
        else:
            device = torch.device("cpu")
            print("⚠️  M2 GPU not available, using CPU (slower)")
        
        return device
    
    def load_cuad_dataset(self, max_examples=500):
        """Load and process CUAD dataset"""
        print(f"📚 Loading CUAD dataset (max {max_examples} examples)...")
        
        try:
            # Load CUAD dataset from Hugging Face
            dataset = load_dataset("cuad")
            train_data = dataset['train']
            
            texts = []
            labels = []
            
            # Process CUAD examples
            count = 0
            for example in train_data:
                if count >= max_examples:
                    break
                    
                context = example['context']
                
                # Calculate risk score based on content analysis
                risk_score = self.calculate_risk_from_context(context)
                
                texts.append(context)
                labels.append(risk_score)
                count += 1
                
                if count % 100 == 0:
                    print(f"  Processed {count}/{max_examples} CUAD examples...")
            
            print(f"✅ Loaded {len(texts)} CUAD examples")
            return texts, labels
            
        except Exception as e:
            print(f"⚠️  Error loading CUAD dataset: {e}")
            print("🔄 Continuing with custom data only...")
            return [], []
    
    def calculate_risk_from_context(self, context):
        """Calculate risk score based on contract context"""
        context_lower = context.lower()
        risk_score = 0.3  # Base score
        
        # High risk indicators
        high_risk_terms = [
            'unlimited liability', 'immediate termination', 'punitive damages',
            'consequential damages', 'liquidated damages', 'penalty',
            'indemnify', 'hold harmless', 'breach', 'default'
        ]
        
        # Medium risk indicators  
        medium_risk_terms = [
            'liability', 'terminate', 'confidential', 'intellectual property',
            'assign', 'modify', 'dispute', 'arbitration'
        ]
        
        # Low risk indicators (actually reduce risk)
        low_risk_terms = [
            'good faith', 'reasonable', 'mutual', 'standard', 'customary'
        ]
        
        # Calculate risk based on term presence
        for term in high_risk_terms:
            if term in context_lower:
                risk_score += 0.15
        
        for term in medium_risk_terms:
            if term in context_lower:
                risk_score += 0.05
        
        for term in low_risk_terms:
            if term in context_lower:
                risk_score -= 0.02
        
        # Normalize to 0-1 range
        return min(max(risk_score, 0.0), 1.0)
    
    def load_custom_data(self, file_path):
        """Load custom training data from Excel file"""
        print(f"📊 Loading custom data from {file_path}...")
        
        try:
            df = pd.read_excel(file_path)
            
            # Check required columns
            required_cols = ['clause_text', 'risk_score']
            if not all(col in df.columns for col in required_cols):
                raise ValueError(f"Excel must contain columns: {required_cols}")
            
            texts = df['clause_text'].tolist()
            labels = df['risk_score'].tolist()
            
            # Normalize risk scores to 0-1 if needed
            max_score = max(labels)
            if max_score > 1:
                labels = [score/max_score for score in labels]
                print(f"📈 Normalized risk scores (max was {max_score})")
            
            print(f"✅ Loaded {len(texts)} custom examples")
            return texts, labels
            
        except Exception as e:
            print(f"❌ Error loading custom data: {e}")
            return [], []
    
    def tokenize_function(self, examples):
        """Tokenize text for model training"""
        return self.tokenizer(
            examples['text'],
            truncation=True,
            max_length=512
        )
    
    def create_training_args(self, output_dir, num_examples):
        """Create M2-optimized training arguments"""
        
        # Adjust batch size based on M2 memory and dataset size
        if str(self.device) == "mps":
            if num_examples < 100:
                batch_size = 8
            elif num_examples < 500:
                batch_size = 12
            else:
                batch_size = 16
        else:
            batch_size = 4  # Conservative for CPU
        
        # Adjust epochs based on dataset size
        if num_examples < 100:
            epochs = 5
        elif num_examples < 500:
            epochs = 4
        else:
            epochs = 3
        
        return TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            gradient_accumulation_steps=2,
            warmup_steps=min(500, num_examples // 10),
            weight_decay=0.01,
            logging_dir='./logs',
            logging_steps=max(10, num_examples // 50),
            eval_strategy="steps",
            eval_steps=max(50, num_examples // 10),
            save_strategy="steps", 
            save_steps=max(100, num_examples // 5),
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            # M2 specific optimizations
            dataloader_num_workers=0,  # M2 works best with 0
            fp16=False,  # M2 doesn't support fp16
            dataloader_pin_memory=False,
            remove_unused_columns=False,
            report_to=None,  # Disable wandb/tensorboard for simplicity
            save_total_limit=3,
        )
    
    def train_model(self, texts, labels, output_dir="./contractiq_model"):
        """Train the contract risk model on M2"""
        
        print(f"\n🚀 Starting M2-optimized training...")
        print(f"📊 Dataset: {len(texts)} examples")
        print(f"🖥️  Device: {self.device}")
        print(f"⏱️  Estimated time: {self.estimate_training_time(len(texts))} hours")
        
        # Load tokenizer and model
        print("📝 Loading LegalBERT tokenizer and model...")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=1,
            problem_type="regression"
        )
        
        # Move model to M2 GPU if available
        if str(self.device) == "mps":
            self.model = self.model.to(self.device)
            print("✅ Model moved to M2 GPU")
        
        # Split data
        train_texts, val_texts, train_labels, val_labels = train_test_split(
            texts, labels, test_size=0.2, random_state=42, stratify=None
        )
        
        print(f"📚 Training set: {len(train_texts)} examples")
        print(f"🧪 Validation set: {len(val_texts)} examples")
        
        # Create datasets
        train_dataset = Dataset.from_dict({
            'text': train_texts,
            'labels': train_labels
        })
        
        val_dataset = Dataset.from_dict({
            'text': val_texts,  
            'labels': val_labels
        })
        
        # Tokenize datasets
        print("🔤 Tokenizing datasets...")
        train_dataset = train_dataset.map(self.tokenize_function, batched=True)
        val_dataset = val_dataset.map(self.tokenize_function, batched=True)
        
        # Remove text column and rename labels column for Trainer
        train_dataset = train_dataset.remove_columns(['text'])
        val_dataset = val_dataset.remove_columns(['text'])
        
        # Data collator
        data_collator = DataCollatorWithPadding(tokenizer=self.tokenizer)
        
        # Training arguments
        training_args = self.create_training_args(output_dir, len(texts))
        
        # Create trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            tokenizer=self.tokenizer,
            data_collator=data_collator,
        )
        
        # Start training
        print(f"\n🎯 Training started at {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 60)
        
        start_time = time.time()
        
        # Train the model
        trainer.train()
        
        # Calculate training time
        end_time = time.time()
        training_duration = (end_time - start_time) / 3600
        
        print("=" * 60)
        print(f"✅ Training completed in {training_duration:.2f} hours!")
        
        # Save model
        trainer.save_model(output_dir)
        self.tokenizer.save_pretrained(output_dir)
        
        print(f"💾 Model saved to {output_dir}")
        
        # Test model performance
        self.test_model_performance(val_texts[:5], val_labels[:5], output_dir)
        
        return training_duration
    
    def estimate_training_time(self, num_examples):
        """Estimate training time based on dataset size and device"""
        if str(self.device) == "mps":
            # M2 estimates (hours)
            if num_examples < 100:
                return 0.5
            elif num_examples < 500:
                return 1.5
            elif num_examples < 1000:
                return 3.0
            else:
                return 5.0
        else:
            # CPU estimates (much slower)
            if num_examples < 100:
                return 2.0
            elif num_examples < 500:
                return 6.0
            else:
                return 12.0
    
    def test_model_performance(self, test_texts, test_labels, model_path):
        """Test the trained model and show performance metrics"""
        print(f"\n🧪 Testing model performance...")
        
        # Load the saved model for testing
        test_model = AutoModelForSequenceClassification.from_pretrained(model_path)
        test_tokenizer = AutoTokenizer.from_pretrained(model_path)
        
        if str(self.device) == "mps":
            test_model = test_model.to(self.device)
        
        predictions = []
        
        for text in test_texts:
            # Tokenize input
            inputs = test_tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=512
            )
            
            if str(self.device) == "mps":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get prediction
            with torch.no_grad():
                outputs = test_model(**inputs)
                # Apply sigmoid to get probability
                prediction = torch.sigmoid(outputs.logits).cpu().item()
                predictions.append(prediction)
        
        # Calculate metrics
        mse = mean_squared_error(test_labels, predictions)
        mae = mean_absolute_error(test_labels, predictions)
        
        print(f"📊 Model Performance Metrics:")
        print(f"  - Mean Squared Error: {mse:.4f}")
        print(f"  - Mean Absolute Error: {mae:.4f}")
        
        # Show individual predictions
        print(f"\n📋 Sample Predictions:")
        for i, (actual, pred) in enumerate(zip(test_labels, predictions)):
            risk_level = "High" if pred > 0.7 else "Medium" if pred > 0.4 else "Low"
            print(f"  {i+1}. Actual: {actual:.3f}, Predicted: {pred:.3f} ({risk_level})")
        
        return mse, mae

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train ContractIQ Risk Assessment Model on M2')
    parser.add_argument('--custom_data_path', type=str,
                       help='Path to custom Excel training data')
    parser.add_argument('--output_dir', type=str, default='./contractiq_model',
                       help='Directory to save trained model')
    parser.add_argument('--max_cuad_examples', type=int, default=500,
                       help='Maximum CUAD examples to use (0 to skip CUAD)')
    parser.add_argument('--skip_cuad', action='store_true',
                       help='Skip CUAD dataset and use only custom data')
    
    args = parser.parse_args()
    
    print("🍎 ContractIQ Model Training for MacBook M2")
    print("=" * 50)
    
    # Initialize model trainer
    trainer = M2ContractRiskModel()
    
    # Collect training data
    all_texts = []
    all_labels = []
    
    # Load CUAD data if requested
    if not args.skip_cuad and args.max_cuad_examples > 0:
        cuad_texts, cuad_labels = trainer.load_cuad_dataset(args.max_cuad_examples)
        all_texts.extend(cuad_texts)
        all_labels.extend(cuad_labels)
    
    # Load custom data if provided
    if args.custom_data_path:
        custom_texts, custom_labels = trainer.load_custom_data(args.custom_data_path)
        all_texts.extend(custom_texts)
        all_labels.extend(custom_labels)
    
    # Check if we have training data
    if not all_texts:
        print("❌ No training data available!")
        print("💡 Please provide custom data with --custom_data_path or enable CUAD dataset")
        return
    
    print(f"\n📊 Total Training Data Summary:")
    print(f"  - Total examples: {len(all_texts)}")
    print(f"  - Average risk score: {np.mean(all_labels):.3f}")
    print(f"  - Risk score range: {min(all_labels):.3f} - {max(all_labels):.3f}")
    
    # Show risk distribution
    high_risk = len([x for x in all_labels if x >= 0.7])
    medium_risk = len([x for x in all_labels if 0.4 <= x < 0.7])
    low_risk = len([x for x in all_labels if x < 0.4])
    
    print(f"  - High risk (≥0.7): {high_risk} ({high_risk/len(all_labels)*100:.1f}%)")
    print(f"  - Medium risk (0.4-0.7): {medium_risk} ({medium_risk/len(all_labels)*100:.1f}%)")
    print(f"  - Low risk (<0.4): {low_risk} ({low_risk/len(all_labels)*100:.1f}%)")
    
    # Confirm training
    print(f"\n🚀 Ready to start training on M2!")
    print(f"📁 Model will be saved to: {args.output_dir}")
    
    proceed = input("Continue with training? (y/n): ").lower().strip()
    if proceed != 'y':
        print("Training cancelled.")
        return
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    # Train model
    training_time = trainer.train_model(all_texts, all_labels, args.output_dir)
    
    # Final summary
    print(f"\n🎉 Training Summary:")
    print(f"  - Total training time: {training_time:.2f} hours")
    print(f"  - Examples processed: {len(all_texts)}")
    print(f"  - Model saved to: {args.output_dir}")
    print(f"  - Device used: {trainer.device}")
    
    print(f"\n✅ Your ContractIQ model is ready!")
    print(f"🚀 Next steps:")
    print(f"  1. python app.py  (start backend)")
    print(f"  2. streamlit run streamlit_app.py  (start frontend)")

if __name__ == "__main__":
    main()