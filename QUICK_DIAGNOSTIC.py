# Quick System Diagnostic Test

import requests
import json

def test_backend_health():
    """Test if backend is responding"""
    try:
        response = requests.get("http://localhost:8006/health", timeout=5)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, f"Health check failed: {response.status_code}"
    except Exception as e:
        return False, f"Connection error: {str(e)}"

def test_conversation_memory():
    """Test if conversation memory is working"""
    try:
        response = requests.get("http://localhost:8006/conversation-history?user_id=anonymous", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return True, f"Conversation history working: {len(data.get('history', []))} conversations"
        else:
            return False, f"Conversation history failed: {response.status_code}"
    except Exception as e:
        return False, f"Connection error: {str(e)}"

def test_substitution_system():
    """Test if substitution system is working"""
    try:
        response = requests.post("http://localhost:8006/query", 
                               json={"query": "substitution for eggs in cake", 
                                     "user_id": "test_user",
                                     "session_id": "test_session"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            response_text = data.get("response", "")
            
            # Check if it's a substitution response
            if "substitutions" in response_text.lower() or "substitution" in response_text.lower():
                return True, "Substitution system working correctly"
            else:
                return False, f"Unexpected response: {response_text[:100]}..."
        else:
            return False, f"Substitution test failed: {response.status_code}"
    except Exception as e:
        return False, f"Connection error: {str(e)}"

def main():
    print("🔍 Running System Diagnostic Tests...")
    print("=" * 50)
    
    tests = [
        ("Backend Health", test_backend_health),
        ("Conversation Memory", test_conversation_memory),
        ("Substitution System", test_substitution_system)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Testing {test_name}...")
        success, message = test_func()
        results.append((test_name, success, message))
        
        if success:
            print(f"✅ {test_name}: PASSED")
        else:
            print(f"❌ {test_name}: FAILED - {message}")
    
    print("=" * 50)
    print("\n📊 Test Results:")
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    print(f"Passed: {passed}/{total} tests")
    
    if passed == total:
        print("🎉 ALL SYSTEMS WORKING!")
        print("\n💡 If you're still experiencing issues:")
        print("   1. Restart your backend server")
        print("   2. Check browser console for errors")
        print("   3. Test each system individually")
    else:
        print(f"⚠️ {total-passed}/{total} tests passed")
        
        failed_tests = [name for name, success, msg in results if not success]
        print("\n❌ Failed Tests:")
        for name, success, msg in failed_tests:
            print(f"   - {name}: {msg}")
        
        print("\n🔧 Troubleshooting:")
        print("   - Check if backend server is running on port 8006")
        print("   - Verify all API endpoints are accessible")
        print("   - Test with simple queries first, then complex ones")

if __name__ == "__main__":
    main()
