"""
ACFS Comprehensive Demo
Demonstrates all system components and features
"""
import sys
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent))

from PIL import Image
import numpy as np

# Import all ACFS components
from backend.preprocessing.image_preprocessor import AdvancedImagePreprocessor
from backend.preprocessing.text_preprocessor import AdvancedTextPreprocessor
from backend.reproducibility.version_manager import VersionManager
from backend.reproducibility.audit_logger import AuditLogger
from backend.reproducibility.hash_service import HashService
from backend.adversarial.adversarial_tester import AdversarialImageTester, AdversarialTextTester
from backend.adversarial.robustness_evaluator import RobustnessEvaluator


def demo_preprocessing():
    """Demonstrate preprocessing capabilities"""
    print("\n" + "=" * 60)
    print("PREPROCESSING LAYER DEMONSTRATION")
    print("=" * 60)
    
    # Image preprocessing
    print("\n1. Image Preprocessing:")
    img_preprocessor = AdvancedImagePreprocessor()
    
    # Create test image
    test_image = Image.new('RGB', (800, 600), color='red')
    
    # Assess quality
    quality = img_preprocessor.assess_quality(test_image)
    print(f"   Quality Metrics: {quality}")
    
    # Validate
    is_valid = img_preprocessor.validate_image(test_image)
    print(f"   Valid: {is_valid}")
    
    # Preprocess for model
    tensor = img_preprocessor.preprocess_for_model(test_image)
    print(f"   Tensor shape: {tensor.shape}")
    
    # Text preprocessing
    print("\n2. Text Preprocessing:")
    text_preprocessor = AdvancedTextPreprocessor()
    
    test_text = """
    <html>
    This is a test text with HTML tags and http://example.com URLs.
    It also has    extra   whitespace.
    </html>
    """
    
    cleaned = text_preprocessor.preprocess(test_text)
    print(f"   Original length: {len(test_text)}")
    print(f"   Cleaned length: {len(cleaned)}")
    print(f"   Cleaned: {cleaned[:100]}...")
    
    stats = text_preprocessor.get_text_stats(cleaned)
    print(f"   Statistics: {stats}")


def demo_reproducibility():
    """Demonstrate reproducibility features"""
    print("\n" + "=" * 60)
    print("REPRODUCIBILITY LAYER DEMONSTRATION")
    print("=" * 60)
    
    # Version Manager
    print("\n1. Version Manager:")
    version_mgr = VersionManager(version_file="logs/demo_versions.json")
    
    git_commit = version_mgr.get_git_commit_hash()
    print(f"   Git commit: {git_commit}")
    
    snapshot = version_mgr.snapshot_current_state()
    print(f"   Snapshot created: {snapshot['timestamp']}")
    
    # Hash Service
    print("\n2. Hash Service:")
    
    test_string = "Hello, ACFS!"
    string_hash = HashService.hash_string(test_string)
    print(f"   String hash: {string_hash}")
    
    test_image = Image.new('RGB', (100, 100))
    image_hash = HashService.hash_image(test_image)
    print(f"   Image hash: {image_hash}")
    
    # Create fingerprint
    fingerprint = HashService.create_fingerprint(
        input_data=test_string,
        model_name="working_detector",
        model_version="1.0",
        timestamp="2025-10-12T10:00:00"
    )
    print(f"   Fingerprint: {fingerprint}")
    
    # Audit Logger
    print("\n3. Audit Logger:")
    audit_logger = AuditLogger(log_dir="logs/demo_audit")
    
    audit_logger.log_analysis_request(
        request_id="demo-001",
        content_type="image",
        user_id="demo_user",
        metadata={"demo": True}
    )
    print("   ✅ Analysis request logged")
    
    audit_logger.log_model_prediction(
        request_id="demo-001",
        model_name="working_detector",
        prediction={"label": "ai_generated", "confidence": 95.5},
        input_hash=string_hash
    )
    print("   ✅ Model prediction logged")
    
    # Retrieve audit trail
    trail = audit_logger.get_audit_trail(request_id="demo-001")
    print(f"   Audit trail entries: {len(trail)}")


def demo_adversarial_testing():
    """Demonstrate adversarial testing"""
    print("\n" + "=" * 60)
    print("ADVERSARIAL TESTING DEMONSTRATION")
    print("=" * 60)
    
    # Image attacks
    print("\n1. Image Adversarial Attacks:")
    image_tester = AdversarialImageTester()
    
    test_image = Image.new('RGB', (224, 224), color='blue')
    attacks = image_tester.run_attack_suite(test_image)
    
    print(f"   Total attacks generated: {len(attacks)}")
    print(f"   Attack types: {list(attacks.keys())}")
    
    # Text attacks
    print("\n2. Text Adversarial Attacks:")
    text_tester = AdversarialTextTester()
    
    test_text = "This is a sample text for adversarial testing."
    text_attacks = text_tester.run_attack_suite(test_text)
    
    print(f"   Total attacks generated: {len(text_attacks)}")
    print(f"   Attack types: {list(text_attacks.keys())}")
    
    # Show example attack
    print(f"\n   Original: {test_text}")
    print(f"   Homoglyph: {text_attacks['homoglyph_light']}")
    print(f"   Filler words: {text_attacks['filler_words']}")
    
    # Robustness Evaluation
    print("\n3. Robustness Evaluation:")
    
    # Dummy predictor for demo
    def dummy_predictor(input_data):
        # Simulated prediction
        return {
            'label': 'ai_generated',
            'confidence': np.random.uniform(80, 95)
        }
    
    evaluator = RobustnessEvaluator()
    results = evaluator.evaluate_attack_suite(dummy_predictor, attacks)
    
    report = evaluator.generate_robustness_report(results)
    print(f"   Robustness score: {report['overall_robustness_score']:.2f}")
    print(f"   Prediction consistency: {report['prediction_consistency_rate']:.2f}%")
    print(f"   Avg confidence drop: {report['average_confidence_drop']:.2f}%")
    print(f"   Most effective attack: {report['most_effective_attack']['name']}")


def demo_complete_pipeline():
    """Demonstrate complete analysis pipeline"""
    print("\n" + "=" * 60)
    print("COMPLETE PIPELINE DEMONSTRATION")
    print("=" * 60)
    
    # Create test data
    test_image = Image.new('RGB', (400, 400), color='green')
    test_text = "The quick brown fox jumps over the lazy dog."
    
    # Pipeline components
    img_preprocessor = AdvancedImagePreprocessor()
    text_preprocessor = AdvancedTextPreprocessor()
    version_mgr = VersionManager()
    audit_logger = AuditLogger()
    hash_service = HashService()
    
    request_id = "pipeline-demo-001"
    
    print(f"\n1. Request ID: {request_id}")
    
    # Step 1: Preprocessing
    print("\n2. Preprocessing...")
    quality = img_preprocessor.assess_quality(test_image)
    tensor = img_preprocessor.preprocess_for_model(test_image)
    print(f"   Image quality: {quality['sharpness']:.2f}")
    print(f"   Tensor ready: {tensor.shape}")
    
    # Step 2: Hashing
    print("\n3. Generating hashes...")
    input_hash = hash_service.hash_image(test_image)
    print(f"   Input hash: {input_hash[:16]}...")
    
    # Step 3: Audit logging
    print("\n4. Logging to audit trail...")
    audit_logger.log_analysis_request(
        request_id=request_id,
        content_type="image",
        metadata={"pipeline_demo": True}
    )
    print("   ✅ Request logged")
    
    # Step 4: Simulate detection
    print("\n5. Running detection (simulated)...")
    prediction = {
        'label': 'human_generated',
        'confidence': 92.5
    }
    print(f"   Prediction: {prediction['label']}")
    print(f"   Confidence: {prediction['confidence']}%")
    
    # Step 5: Log prediction
    audit_logger.log_model_prediction(
        request_id=request_id,
        model_name="working_detector",
        prediction=prediction,
        input_hash=input_hash
    )
    print("   ✅ Prediction logged")
    
    # Step 6: Create fingerprint
    print("\n6. Creating reproducibility fingerprint...")
    fingerprint = hash_service.create_fingerprint(
        input_data=test_image,
        model_name="working_detector",
        model_version="1.0",
        timestamp="2025-10-12T10:30:00"
    )
    print(f"   Fingerprint hash: {fingerprint['fingerprint_hash'][:16]}...")
    
    print("\n7. Pipeline complete!")
    print(f"   Request ID: {request_id}")
    print(f"   Input hash: {input_hash[:16]}...")
    print(f"   Prediction: {prediction['label']}")
    print(f"   Fingerprint: {fingerprint['fingerprint_hash'][:16]}...")


def main():
    """Run all demonstrations"""
    print("\n" + "=" * 60)
    print("ACFS COMPREHENSIVE FEATURE DEMONSTRATION")
    print("=" * 60)
    print("\nThis demo showcases all new ACFS components:")
    print("  1. Preprocessing Layer")
    print("  2. Reproducibility Layer")
    print("  3. Adversarial Testing")
    print("  4. Complete Pipeline Integration")
    
    try:
        demo_preprocessing()
        demo_reproducibility()
        demo_adversarial_testing()
        demo_complete_pipeline()
        
        print("\n" + "=" * 60)
        print("✅ ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("\nAll ACFS components are working correctly:")
        print("  ✅ Preprocessing (image + text)")
        print("  ✅ Version management")
        print("  ✅ Audit logging")
        print("  ✅ Hash service")
        print("  ✅ Adversarial testing")
        print("  ✅ Robustness evaluation")
        print("  ✅ Complete pipeline integration")
        
        print("\nYour ACFS system is fully operational! 🚀")
        
    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
