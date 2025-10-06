"""
Setup script for ACFS
"""
import subprocess
import sys
from pathlib import Path


def create_directories():
    """Create necessary directories"""
    directories = [
        'models',
        'data/images/train/ai_generated',
        'data/images/train/human_created',
        'data/images/val/ai_generated',
        'data/images/val/human_created',
        'data/text',
        'reports',
        'uploads',
        'logs'
    ]
    
    base_dir = Path(__file__).parent
    
    for directory in directories:
        dir_path = base_dir / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing dependencies...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
    ])
    print("✓ Dependencies installed")


def initialize_dvc():
    """Initialize DVC"""
    print("\n📊 Initializing DVC...")
    try:
        subprocess.check_call(["dvc", "init"])
        print("✓ DVC initialized")
    except subprocess.CalledProcessError:
        print("⚠ DVC already initialized or not installed")
    except FileNotFoundError:
        print("⚠ DVC not found. Install with: pip install dvc")


def download_sample_models():
    """Download or create sample model checkpoints"""
    print("\n🤖 Setting up models...")
    print("Note: This will create placeholder model checkpoints.")
    print("You should replace these with your fine-tuned models.")
    
    import torch
    from transformers import (
        ViTForImageClassification,
        AutoModelForImageClassification,
        RobertaForSequenceClassification,
        DebertaForSequenceClassification
    )
    
    models_dir = Path(__file__).parent / 'models'
    
    # ViT
    print("  - Creating ViT checkpoint...")
    vit_model = ViTForImageClassification.from_pretrained(
        'google/vit-base-patch16-224',
        num_labels=2
    )
    torch.save({
        'model_state_dict': vit_model.state_dict(),
        'model_type': 'vit',
        'model_name': 'google/vit-base-patch16-224',
        'num_labels': 2
    }, models_dir / 'vit_finetuned.pth')
    
    # DeiT
    print("  - Creating DeiT checkpoint...")
    deit_model = AutoModelForImageClassification.from_pretrained(
        'facebook/deit-small-patch16-224',
        num_labels=2
    )
    torch.save({
        'model_state_dict': deit_model.state_dict(),
        'model_type': 'deit',
        'model_name': 'facebook/deit-small-patch16-224',
        'num_labels': 2
    }, models_dir / 'deit_finetuned.pth')
    
    # RoBERTa
    print("  - Creating RoBERTa checkpoint...")
    roberta_model = RobertaForSequenceClassification.from_pretrained(
        'roberta-base',
        num_labels=2
    )
    torch.save({
        'model_state_dict': roberta_model.state_dict(),
        'model_type': 'roberta',
        'model_name': 'roberta-base',
        'num_labels': 2
    }, models_dir / 'roberta_finetuned.pth')
    
    # DeBERTa
    print("  - Creating DeBERTa checkpoint...")
    deberta_model = DebertaForSequenceClassification.from_pretrained(
        'microsoft/deberta-base',
        num_labels=2
    )
    torch.save({
        'model_state_dict': deberta_model.state_dict(),
        'model_type': 'deberta',
        'model_name': 'microsoft/deberta-base',
        'num_labels': 2
    }, models_dir / 'deberta_finetuned.pth')
    
    print("✓ Model checkpoints created")


def main():
    """Main setup function"""
    print("=" * 60)
    print("  AI Content Forensics Suite - Setup")
    print("=" * 60)
    
    try:
        # Create directories
        print("\n📁 Creating directories...")
        create_directories()
        
        # Install dependencies
        install_dependencies()
        
        # Initialize DVC
        initialize_dvc()
        
        # Download/create models
        response = input("\n📥 Download sample models? (y/n): ")
        if response.lower() == 'y':
            download_sample_models()
        
        print("\n" + "=" * 60)
        print("✅ Setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Activate virtual environment:")
        print("   Windows: .\\venv\\Scripts\\activate")
        print("   Unix: source venv/bin/activate")
        print("\n2. Start backend:")
        print("   cd backend && python main.py")
        print("\n3. Start frontend (in new terminal):")
        print("   streamlit run frontend/app.py")
        print("\n4. Access the app:")
        print("   Frontend: http://localhost:8501")
        print("   Backend API: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
        print("\nFor more information, see QUICKSTART.md")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
