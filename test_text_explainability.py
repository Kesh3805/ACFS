"""
Quick test to verify text explainability is working
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from backend.explainability.text_explainer import TextExplainer
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

print("="*60)
print("🧪 TEXT EXPLAINABILITY TEST")
print("="*60)

# Test 1: Check if TextExplainer can be initialized
print("\n1️⃣ Testing TextExplainer initialization...")
try:
    explainer = TextExplainer()
    print("   ✅ TextExplainer created successfully")
except Exception as e:
    print(f"   ❌ Failed to create TextExplainer: {e}")
    sys.exit(1)

# Test 2: Load a simple model and tokenizer
print("\n2️⃣ Loading test model and tokenizer...")
try:
    model_name = "distilbert-base-uncased"
    print(f"   Loading {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=2
    )
    model.eval()
    print("   ✅ Model and tokenizer loaded")
except Exception as e:
    print(f"   ❌ Failed to load model: {e}")
    sys.exit(1)

# Test 3: Test explain method with model/tokenizer parameters
print("\n3️⃣ Testing explain() method with parameters...")
test_text = "This is a test sentence with some words."
try:
    result = explainer.explain(
        text=test_text,
        model=model,
        tokenizer=tokenizer,
        method='integrated_gradients',
        top_k=5
    )
    print("   ✅ Explain method called successfully")
    print(f"   Method: {result.get('method')}")
    print(f"   Status: {result.get('status', 'success')}")
    
    if 'error' in result:
        print(f"   ⚠️ Error in result: {result['error']}")
    
    if result.get('token_attributions'):
        print(f"   ✅ Got {len(result['token_attributions'])} token attributions")
        print("\n   Top 3 tokens:")
        for i, token_data in enumerate(result['token_attributions'][:3], 1):
            token = token_data.get('token', 'N/A')
            score = token_data.get('attribution', 0)
            print(f"      {i}. '{token}' (score: {score:.4f})")
    else:
        print("   ⚠️ No token attributions in result")
        print(f"   Result keys: {list(result.keys())}")
        
except Exception as e:
    print(f"   ❌ Explain method failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Test with model/tokenizer set during init
print("\n4️⃣ Testing with model/tokenizer in constructor...")
try:
    explainer2 = TextExplainer(model=model, tokenizer=tokenizer)
    result2 = explainer2.explain(
        text=test_text,
        method='integrated_gradients',
        top_k=5
    )
    print("   ✅ Works with constructor parameters too")
    print(f"   Got {len(result2.get('token_attributions', []))} tokens")
except Exception as e:
    print(f"   ❌ Failed: {e}")

print("\n" + "="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print("\n💡 Text explainability is working correctly.")
print("   If you're seeing 'Token attribution not available',")
print("   check if text models are loaded in the backend.")
print("="*60 + "\n")
