"""
Demo script to showcase highlight/explainability features in ACFS
"""
import requests
from PIL import Image
import io
import json

API_URL = "http://localhost:8000"

def test_image_highlights():
    """Test image heatmap generation"""
    print("\n" + "="*60)
    print("🖼️  IMAGE HEATMAP DEMO")
    print("="*60)
    
    # Create a simple test image
    test_image = Image.new('RGB', (400, 400), color='blue')
    
    # Save to bytes
    img_bytes = io.BytesIO()
    test_image.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    try:
        # Send to API
        response = requests.post(
            f"{API_URL}/api/analyze/image",
            files={'file': ('test.png', img_bytes, 'image/png')}
        )
        
        if response.status_code == 200:
            results = response.json()
            
            print(f"\n✅ Analysis Complete!")
            print(f"Classification: {results['classification']}")
            print(f"Confidence: {results['confidence']:.2%}")
            
            # Check for explainability
            if 'explainability' in results:
                expl = results['explainability']
                print(f"\n🔥 HEATMAP GENERATED:")
                print(f"   Method: {expl.get('method', 'N/A')}")
                print(f"   Status: {expl.get('status', 'success')}")
                
                if expl.get('heatmap') is not None:
                    print("   ✅ Heatmap data available")
                    print("   📍 Shows AI-suspicious regions in the image")
                else:
                    print("   ⚠️  Heatmap data not available")
                
                if expl.get('error'):
                    print(f"   ❌ Error: {expl['error']}")
            else:
                print("\n⚠️  No explainability data in response")
        else:
            print(f"❌ API Error: {response.status_code}")
            print(response.text)
    
    except Exception as e:
        print(f"❌ Error: {e}")


def test_text_highlights():
    """Test text token highlighting"""
    print("\n" + "="*60)
    print("📝 TEXT HIGHLIGHTS DEMO")
    print("="*60)
    
    # Test texts
    test_texts = [
        "This is a simple human-written sentence.",
        "The synergistic paradigm shift leverages holistic methodologies to optimize strategic initiatives.",
        "In conclusion, the aforementioned data suggests a correlation between variables.",
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n🧪 Test {i}: \"{text[:50]}...\"")
        
        try:
            response = requests.post(
                f"{API_URL}/api/analyze/text",
                params={'text': text}
            )
            
            if response.status_code == 200:
                results = response.json()
                
                print(f"   Classification: {results['classification']}")
                print(f"   Confidence: {results['confidence']:.2%}")
                
                # Check for explainability
                if 'explainability' in results:
                    expl = results['explainability']
                    print(f"\n   🎯 TOKEN ATTRIBUTIONS:")
                    print(f"   Method: {expl.get('method', 'N/A')}")
                    print(f"   Status: {expl.get('status', 'success')}")
                    
                    if expl.get('token_attributions'):
                        print(f"\n   Top influential tokens:")
                        for j, token_data in enumerate(expl['token_attributions'][:5], 1):
                            token = token_data.get('token', 'N/A')
                            score = token_data.get('attribution', token_data.get('shap_value', 0))
                            
                            # Color indicator
                            if score > 0.1:
                                indicator = "🔴 HIGH"
                            elif score > 0.05:
                                indicator = "🟡 MED"
                            else:
                                indicator = "🟢 LOW"
                            
                            print(f"      {j}. {indicator} '{token}' (score: {score:.4f})")
                    else:
                        print("   ⚠️  No token attributions available")
                    
                    if expl.get('error'):
                        print(f"   ❌ Error: {expl['error']}")
                else:
                    print("\n   ⚠️  No explainability data in response")
            else:
                print(f"   ❌ API Error: {response.status_code}")
        
        except Exception as e:
            print(f"   ❌ Error: {e}")


def check_api_status():
    """Check if API is running"""
    print("\n" + "="*60)
    print("🔍 CHECKING API STATUS")
    print("="*60)
    
    try:
        response = requests.get(f"{API_URL}/api/models/status")
        if response.status_code == 200:
            status = response.json()
            print("✅ API is running")
            print(f"\nImage Models: {status.get('image_models', {})}")
            print(f"Text Models: {status.get('text_models', {})}")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print(f"\nPlease start the backend:")
        print("  cd backend")
        print("  python main.py")
        return False


def main():
    """Run all highlight demos"""
    print("\n" + "="*60)
    print("🎨 ACFS HIGHLIGHT FEATURES DEMO")
    print("="*60)
    print("\nThis demo showcases the explainability features:")
    print("  📷 Image Heatmaps (Grad-CAM)")
    print("  📝 Text Token Highlights (Integrated Gradients)")
    print("="*60)
    
    # Check API
    if not check_api_status():
        return
    
    # Run demos
    test_image_highlights()
    test_text_highlights()
    
    print("\n" + "="*60)
    print("✅ DEMO COMPLETE!")
    print("="*60)
    print("\n💡 To see these highlights in the web UI:")
    print("   1. Open http://localhost:8502")
    print("   2. Upload an image or enter text")
    print("   3. Click 'Analyze'")
    print("   4. Expand '🔥 AI Detection Heatmap' (images)")
    print("   5. Expand '🎯 Important Words & Phrases' (text)")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
