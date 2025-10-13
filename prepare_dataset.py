"""
Quick Dataset Preparation for Fine-Tuning ACFS Models
This script helps you quickly prepare training data from online sources
"""

import requests
import os
from pathlib import Path
import time

def download_ai_generated_images():
    """
    Download AI-generated images from public datasets
    """
    print("=" * 60)
    print("AI-GENERATED IMAGE DATASET SOURCES")
    print("=" * 60)
    print("\n📥 Recommended Sources for AI-Generated Images:\n")
    
    print("1. **CIFAKE Dataset** (BEST)")
    print("   - 60,000 real + 60,000 AI images")
    print("   - https://www.kaggle.com/datasets/birdy654/cifake-real-and-ai-generated-synthetic-images")
    print("   - Download and extract to: data/images/")
    
    print("\n2. **Stable Diffusion Images**")
    print("   - https://huggingface.co/datasets/poloclub/diffusiondb")
    print("   - Large dataset of SD-generated images")
    
    print("\n3. **DALLE-2 Images**")
    print("   - Search on Lexica.art: https://lexica.art/")
    print("   - Download ~500-1000 images")
    
    print("\n4. **Midjourney Images**")
    print("   - r/midjourney on Reddit")
    print("   - Download using gallery-dl or manual")
    
    print("\n" + "=" * 60)
    print("REAL IMAGE DATASET SOURCES")
    print("=" * 60)
    print("\n📷 Recommended Sources for Real Images:\n")
    
    print("1. **ImageNet Subset** (BEST)")
    print("   - https://www.image-net.org/")
    print("   - Use ILSVRC2012 validation set")
    
    print("\n2. **COCO Dataset**")
    print("   - https://cocodataset.org/")
    print("   - Real photographs with labels")
    
    print("\n3. **Unsplash Dataset**")
    print("   - https://unsplash.com/data")
    print("   - High-quality real photos")
    
    print("\n" + "=" * 60)
    print("QUICK SETUP INSTRUCTIONS")
    print("=" * 60)
    
    print("\n1. Create directories:")
    print("   mkdir data/images/train/ai_generated")
    print("   mkdir data/images/train/human_created")
    print("   mkdir data/images/val/ai_generated")
    print("   mkdir data/images/val/human_created")
    
    print("\n2. Download CIFAKE (easiest option):")
    print("   - Go to Kaggle link above")
    print("   - Download ZIP file (~3GB)")
    print("   - Extract 'FAKE' folder to data/images/train/ai_generated/")
    print("   - Extract 'REAL' folder to data/images/train/human_created/")
    print("   - Split 10% to validation folders")
    
    print("\n3. Or use this quick download script:")
    print("   pip install kaggle")
    print("   kaggle datasets download -d birdy654/cifake-real-and-ai-generated-synthetic-images")
    print("   unzip cifake-real-and-ai-generated-synthetic-images.zip -d data/")
    
    print("\n" + "=" * 60)
    print("TEXT DATASET SOURCES")
    print("=" * 60)
    print("\n📝 For Text Detection:\n")
    
    print("1. **GPT-2 Output Dataset**")
    print("   - https://github.com/openai/gpt-2-output-dataset")
    print("   - Real vs GPT-2 generated text")
    
    print("2. **HC3 Dataset**")
    print("   - https://huggingface.co/datasets/Hello-SimpleAI/HC3")
    print("   - Human vs ChatGPT comparisons")
    
    print("3. **TruthfulQA**")
    print("   - https://github.com/sylinrl/TruthfulQA")
    print("   - Real human answers")
    
    print("\n4. Quick setup:")
    print("   Create files:")
    print("   - data/text/train/ai_generated.txt")
    print("   - data/text/train/human_written.txt")
    print("   - data/text/val/ai_generated.txt")
    print("   - data/text/val/human_written.txt")
    
    print("\n" + "=" * 60)
    print("MINIMUM DATASET SIZES")
    print("=" * 60)
    print("\n📊 For decent accuracy:\n")
    print("  - Images: 1,000+ per class (AI/Real)")
    print("  - Text: 500+ samples per class")
    print("\n📈 For production accuracy:")
    print("  - Images: 10,000+ per class")
    print("  - Text: 5,000+ samples per class")
    
    print("\n" + "=" * 60)
    print("READY TO TRAIN?")
    print("=" * 60)
    print("\nOnce you have data in the folders, run:")
    print("\n  python training/train_image_models.py --model vit --epochs 10")
    print("  python training/train_text_models.py --model roberta --epochs 5")
    
    print("\n" + "=" * 60)


def create_directory_structure():
    """Create the required directory structure"""
    dirs = [
        "data/images/train/ai_generated",
        "data/images/train/human_created",
        "data/images/val/ai_generated",
        "data/images/val/human_created",
        "data/text/train",
        "data/text/val"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {dir_path}")
    
    # Create placeholder text files
    text_files = [
        "data/text/train/ai_generated.txt",
        "data/text/train/human_written.txt",
        "data/text/val/ai_generated.txt",
        "data/text/val/human_written.txt"
    ]
    
    for file_path in text_files:
        Path(file_path).touch()
        print(f"✅ Created: {file_path}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("ACFS DATASET PREPARATION GUIDE")
    print("=" * 60)
    
    print("\n🔧 Creating directory structure...")
    create_directory_structure()
    
    print("\n" + "=" * 60)
    download_ai_generated_images()
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("\n1. Download datasets from sources above")
    print("2. Organize into train/val folders")
    print("3. Run training scripts")
    print("4. Restart backend to use fine-tuned models")
    print("\n" + "=" * 60)
