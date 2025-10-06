"""
Training script for text detection models (RoBERTa and DeBERTa)
"""
import torch
from torch.utils.data import Dataset
from transformers import (
    RobertaForSequenceClassification,
    DebertaForSequenceClassification,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding
)
from datasets import load_dataset
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import argparse
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import settings, config
from config.utils import set_seed, compute_model_hash, save_metadata


class TextDataset(Dataset):
    """Custom dataset for text classification"""
    
    def __init__(self, texts, labels, tokenizer, max_length=512):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        encoding = self.tokenizer(
            self.texts[idx],
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        encoding = {k: v.squeeze() for k, v in encoding.items()}
        encoding['labels'] = torch.tensor(self.labels[idx])
        return encoding


def compute_metrics(pred):
    """Compute evaluation metrics"""
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, preds, average='binary'
    )
    acc = accuracy_score(labels, preds)
    
    return {
        'accuracy': acc,
        'f1': f1,
        'precision': precision,
        'recall': recall
    }


def train_text_model(
    model_type: str = 'roberta',
    epochs: int = 5,
    batch_size: int = 16,
    learning_rate: float = 2e-5,
    max_length: int = 512,
    output_dir: str = None
):
    """
    Train text detection model
    
    Args:
        model_type: Type of model ('roberta' or 'deberta')
        epochs: Number of training epochs
        batch_size: Training batch size
        learning_rate: Learning rate
        max_length: Maximum sequence length
        output_dir: Directory to save model
    """
    # Set seed for reproducibility
    set_seed(config.get('reproducibility', {}).get('seed', 42))
    
    # Load model configuration
    model_config = config['models']['text'][model_type]
    model_name = model_config['name']
    
    # Initialize tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    # Load model
    if model_type == 'roberta':
        model = RobertaForSequenceClassification.from_pretrained(
            model_name,
            num_labels=2
        )
    elif model_type == 'deberta':
        model = DebertaForSequenceClassification.from_pretrained(
            model_name,
            num_labels=2
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    print(f"Training {model_type} model...")
    
    # TODO: Load your actual dataset here
    # This is a placeholder - replace with actual data loading
    print("Note: Using placeholder dataset. Replace with actual AI-generated vs human-written text.")
    
    # Example: Load from HuggingFace datasets or custom data
    # train_dataset = load_dataset('your_dataset', split='train')
    # val_dataset = load_dataset('your_dataset', split='validation')
    
    # For demonstration, create dummy dataset
    # In production, replace this with real data
    train_texts = []  # Add your texts
    train_labels = []  # 0 for human, 1 for AI-generated
    val_texts = []
    val_labels = []
    
    if not train_texts:
        print("Warning: No training data provided. Please add texts and labels.")
        print("Creating dummy checkpoint for demonstration...")
        
        # Save model checkpoint
        output_dir = output_dir or str(settings.models_dir)
        checkpoint_path = Path(output_dir) / f"{model_type}_finetuned.pth"
        
        torch.save({
            'model_state_dict': model.state_dict(),
            'model_type': model_type,
            'model_name': model_name,
            'num_labels': 2,
        }, checkpoint_path)
        
        print(f"Model checkpoint saved to {checkpoint_path}")
        return
    
    # Create datasets
    train_dataset = TextDataset(train_texts, train_labels, tokenizer, max_length)
    val_dataset = TextDataset(val_texts, val_labels, tokenizer, max_length)
    
    # Data collator
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=output_dir or str(settings.models_dir / f"{model_type}_output"),
        num_train_epochs=epochs,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size,
        learning_rate=learning_rate,
        warmup_steps=500,
        weight_decay=0.01,
        logging_dir=str(settings.logs_dir),
        logging_steps=100,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        push_to_hub=False,
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )
    
    # Train
    print("Starting training...")
    trainer.train()
    
    # Evaluate
    print("Evaluating model...")
    metrics = trainer.evaluate()
    print(f"Evaluation metrics: {metrics}")
    
    # Save final model
    checkpoint_path = Path(output_dir) / f"{model_type}_finetuned.pth"
    torch.save({
        'model_state_dict': model.state_dict(),
        'model_type': model_type,
        'model_name': model_name,
        'num_labels': 2,
        'metrics': metrics
    }, checkpoint_path)
    
    # Save metadata
    model_hash = compute_model_hash(checkpoint_path)
    save_metadata(
        Path(output_dir) / f"{model_type}_metadata.json",
        {
            'model_type': model_type,
            'model_name': model_name,
            'model_hash': model_hash,
            'metrics': metrics,
            'training_args': training_args.to_dict()
        }
    )
    
    print(f"Training complete! Model saved to {checkpoint_path}")


def main():
    parser = argparse.ArgumentParser(description='Train text detection models')
    parser.add_argument('--model', type=str, default='roberta', 
                        choices=['roberta', 'deberta'],
                        help='Model type to train')
    parser.add_argument('--epochs', type=int, default=5,
                        help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=16,
                        help='Batch size')
    parser.add_argument('--lr', type=float, default=2e-5,
                        help='Learning rate')
    parser.add_argument('--max-length', type=int, default=512,
                        help='Maximum sequence length')
    parser.add_argument('--output-dir', type=str, default=None,
                        help='Output directory')
    
    args = parser.parse_args()
    
    train_text_model(
        model_type=args.model,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        max_length=args.max_length,
        output_dir=args.output_dir
    )


if __name__ == '__main__':
    main()
