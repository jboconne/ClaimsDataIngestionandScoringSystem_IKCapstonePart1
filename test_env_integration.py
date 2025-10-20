#!/usr/bin/env python3
"""
Environment Variables Integration Test
Tests that all API keys are properly loaded from .env file
"""

import os
from dotenv import load_dotenv

def test_environment_integration():
    """Test that environment variables are properly loaded"""
    
    print("=" * 60)
    print("ENVIRONMENT VARIABLES INTEGRATION TEST")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Test API keys
    api_keys = {
        'OpenAI': os.getenv('OPENAI_API_KEY'),
        'Anthropic': os.getenv('ANTHROPIC_API_KEY'),
        'Pinecone': os.getenv('PINECONE_API_KEY')
    }
    
    print("\nAPI Key Status:")
    print("-" * 30)
    
    all_keys_found = True
    for service, key in api_keys.items():
        if key:
            print(f"{service:12}: FOUND (starts with: {key[:10]}...)")
        else:
            print(f"{service:12}: NOT FOUND")
            all_keys_found = False
    
    print("\nModule Import Test:")
    print("-" * 30)
    
    # Test module imports
    modules_to_test = [
        'lib.vector_database',
        'agentic_claims_pipeline',
        'agentic_web_app',
        'start_agentic_system'
    ]
    
    for module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"{module_name:25}: SUCCESS")
        except Exception as e:
            print(f"{module_name:25}: ERROR - {e}")
    
    print("\nPinecone Client Test:")
    print("-" * 30)
    
    # Test Pinecone client with new API
    try:
        from lib.vector_database import PineconeVectorDB
        db = PineconeVectorDB()
        print(f"{'Pinecone Client':25}: SUCCESS (New API)")
        print(f"{'Client Type':25}: {type(db.client).__name__}")
    except Exception as e:
        print(f"{'Pinecone Client':25}: ERROR - {e}")
    
    print("\n" + "=" * 60)
    
    if all_keys_found:
        print("SUCCESS: All API keys are properly loaded!")
        print("Your application is ready to use with Pinecone, OpenAI, and Anthropic APIs.")
    else:
        print("WARNING: Some API keys are missing.")
        print("Please check your .env file configuration.")
    
    print("=" * 60)

if __name__ == "__main__":
    test_environment_integration()