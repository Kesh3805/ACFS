"""
Training script for image detection models (ViT and DeiT)
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from transformers import (
    ViTForImageClassification,
    AutoModelForImageClassification,
    AutoImageProcessor,
    TrainingArguments,
    Trainer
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


class ImageDataset(Dataset):
    """Custom dataset for image classification"""
    
    def __init__(self, image_paths, labels, processor):
        self.image_paths = image_paths
        self.labels = labels
        self.processor = processor
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        from PIL import Image
        image = Image.open(self.image_paths[idx]).convert('RGB')
        encoding = self.processor(images=image, return_tensors="pt")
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


def train_image_model(
    model_type: str = 'vit',
    epochs: int = 10,
    batch_size: int = 32,
    learning_rate: float = 2e-5,
    output_dir: str = None
):
    """
    Train image detection model
    
    Args:
        model_type: Type of model ('vit' or 'deit')
        epochs: Number of training epochs
        batch_size: Training batch size
        learning_rate: Learning rate
        output_dir: Directory to save model
    """
    # Set seed for reproducibility
    set_seed(config.get('reproducibility', {}).get('seed', 42))
    
    # Load model configuration
    model_config = config['models']['image'][model_type]
    model_name = model_config['name']
    
    # Initialize processor
    processor = AutoImageProcessor.from_pretrained(model_name)
    
    # Load model
    if model_type == 'vit':
        model = ViTForImageClassification.from_pretrained(
            model_name,
            num_labels=2,
            ignore_mismatched_sizes=True
        )
    elif model_type == 'deit':
        model = AutoModelForImageClassification.from_pretrained(
            model_name,
            num_labels=2,
            ignore_mismatched_sizes=True
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    print(f"Training {model_type} model...")
    
    # TODO: Load your actual dataset here
    # This is a placeholder - replace with actual data loading
    print("Note: Using placeholder dataset. Replace with actual AI-generated vs human-generated images.")
    
    # Example: Load from HuggingFace datasets or custom data
    # train_dataset = load_dataset('your_dataset', split='train')
    # val_dataset = load_dataset('your_dataset', split='validation')
    
    # For demonstration, create dummy dataset
    # In production, replace this with real data
    train_image_paths = []  # Add your image paths
    train_labels = []  # 0 for human, 1 for AI-generated
    val_image_paths = []
    val_labels = []
    
    if not train_image_paths:
        print("Warning: No training data provided. Please add image paths and labels.")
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
    train_dataset = ImageDataset(train_image_paths, train_labels, processor)
    val_dataset = ImageDataset(val_image_paths, val_labels, processor)
    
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
    parser = argparse.ArgumentParser(description='Train image detection models')
    parser.add_argument('--model', type=str, default='vit', choices=['vit', 'deit'],
                        help='Model type to train')
    parser.add_argument('--epochs', type=int, default=10,
                        help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32,
                        help='Batch size')
    parser.add_argument('--lr', type=float, default=2e-5,
                        help='Learning rate')
    parser.add_argument('--output-dir', type=str, default=None,
                        help='Output directory')
    
    args = parser.parse_args()
    
    train_image_model(
        model_type=args.model,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        output_dir=args.output_dir
    )


if __name__ == '__main__':
    main()
