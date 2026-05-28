#!/usr/bin/env python3
"""
Health check script for Splunk Log Onboarding AI Agent.
Verifies Ollama connectivity and model availability.
"""
import sys
import requests
from llm_integration.config import OLLAMA_HOST, OLLAMA_MODEL

def check_ollama_connection():
    """Check if Ollama is running and accessible."""
    print("🔍 Checking Ollama connectivity...")
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        response.raise_for_status()
        print(f"✓ Connected to Ollama at {OLLAMA_HOST}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to Ollama at {OLLAMA_HOST}")
        print("  Make sure Ollama is running: ollama serve")
        return False
    except Exception as e:
        print(f"✗ Error connecting to Ollama: {e}")
        return False

def check_model_available():
    """Check if the specified model is available."""
    print(f"\\n🔍 Checking for model: {OLLAMA_MODEL}...")
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        data = response.json()
        models = [m['name'].split(':')[0] for m in data.get('models', [])]
        
        if any(OLLAMA_MODEL in m for m in models):
            print(f"✓ Model {OLLAMA_MODEL} is available")
            return True
        else:
            print(f"✗ Model {OLLAMA_MODEL} not found")
            print(f"  Available models: {', '.join(models) if models else 'none'}")
            print(f"  Download with: ollama pull {OLLAMA_MODEL}")
            return False
    except Exception as e:
        print(f"✗ Error checking models: {e}")
        return False

def test_llm_call():
    """Test a simple LLM call."""
    print(f"\\n🔍 Testing LLM call...")
    try:
        from llm_integration.llm import LLMIntegration
        llm = LLMIntegration()
        test_prompt = "Summarize the following in one sentence: Splunk is a data platform for searching, monitoring and analyzing machine data."
        print(f"  Testing with prompt: '{test_prompt[:50]}...'")
        response = llm._call_ollama(test_prompt)
        if response:
            print(f"✓ LLM call successful")
            print(f"  Response: {response[:100]}...")
            return True
    except Exception as e:
        print(f"✗ LLM call failed: {e}")
        return False

def main():
    """Run all health checks."""
    print("\\n" + "="*60)
    print("Splunk Log Onboarding AI Agent - Health Check")
    print("="*60 + "\\n")
    
    checks = [
        ("Ollama Connection", check_ollama_connection),
        ("Model Availability", check_model_available),
        ("LLM Call Test", test_llm_call),
    ]
    
    results = []
    for name, check_func in checks:
        results.append(check_func())
    
    print("\\n" + "="*60)
    print("Health Check Summary")
    print("="*60)
    
    if all(results):
        print("✅ All checks passed! Ready to run the agent.")
        return 0
    else:
        print("⚠️  Some checks failed. Please fix issues above and try again.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
