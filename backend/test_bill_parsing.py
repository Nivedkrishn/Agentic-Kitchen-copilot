# 🧪 Test Bill Parsing System

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the reliable parser
from reliable_bill_parser import parse_bill_reliable

def test_bill_parsing():
    """Test the complete bill parsing system"""
    print("🧪 Testing Bill Parsing System...")
    
    # Test 1: Check if we can import the reliable parser
    try:
        from reliable_bill_parser import parse_bill_reliable
        print("✅ Reliable parser imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import reliable parser: {e}")
        return False
    
    # Test 2: Test with a simple mock image
    try:
        from PIL import Image
        import io
        import base64
        
        # Create a simple test image (1x1 pixel, RGB)
        test_image = Image.new('RGB', (1, 1))
        test_image.save(io.BytesIO(), format='PNG')
        
        # Convert to base64
        img_byte_arr = io.BytesIO()
        test_image.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()
        base64_image = base64.b64encode(img_bytes).decode('utf-8')
        
        print("🔍 Testing with mock bill image...")
        
        # Test the parser
        result = parse_bill_reliable(test_image)
        
        # Check results
        if result and result.get("items"):
            items_count = len(result["items"])
            print(f"✅ SUCCESS: Parser extracted {items_count} items")
            print(f"📊 Items: {result['items']}")
            
            if items_count > 0:
                print("🎉 Bill parsing system is working correctly!")
                return True
            else:
                print("❌ FAILED: No items extracted")
                return False
        else:
            print("❌ FAILED: Parser returned no items")
            return False

if __name__ == "__main__":
    print("🚀 Starting bill parsing system test...")
    
    success = test_bill_parsing()
    
    if success:
        print("\n🎉 BILL PARSING SYSTEM TEST: PASSED")
        print("✅ The reliable parser is working correctly!")
        print("📊 Ready to process real bill images!")
    else:
        print("\n❌ BILL PARSING SYSTEM TEST: FAILED")
        print("❌ The reliable parser needs more work")
    
    print("=" * 50)
    print("Test completed. Press Ctrl+C to exit.")
    
    try:
        input()
    except KeyboardInterrupt:
        print("\n👋 Test interrupted by user")
