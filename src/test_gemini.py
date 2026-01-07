"""End-to-end test for Graphiti MCP Server with Gemini."""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from graphiti_mcp.config import settings
from graphiti_mcp.mem0_layer import mem0_layer


async def test_mem0():
    """Test Mem0 layer with Gemini."""
    print("\n=== Testing Mem0 Layer ===")
    
    # Test 1: Add a memory
    print("\n1. Adding memory...")
    messages = [
        {"role": "user", "content": "My name is Alex and I love Python programming."},
        {"role": "assistant", "content": "Nice to meet you Alex! Python is a great language."},
    ]
    result = mem0_layer.add_memory(messages, user_id="test_user")
    print(f"   Result: {result}")
    
    # Test 2: Search memories
    print("\n2. Searching memories...")
    memories = mem0_layer.search_memories("What is my name?", user_id="test_user", limit=3)
    print(f"   Found {len(memories)} memories:")
    for m in memories:
        print(f"   - {m.get('memory', 'N/A')}")
    
    # Test 3: Get all memories
    print("\n3. Getting all memories for user...")
    all_memories = mem0_layer.get_memories(user_id="test_user")
    print(f"   Total memories: {len(all_memories)}")
    
    print("\n✅ Mem0 tests completed!")
    return True


async def test_gemini_connection():
    """Test Gemini API connection."""
    print("\n=== Testing Gemini Connection ===")
    print(f"API Key: {settings.gemini_api_key[:15]}...")
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content("Say 'Hello from Graphiti MCP!' in one line.")
        print(f"Gemini Response: {response.text.strip()}")
        print("✅ Gemini connection successful!")
        return True
    except Exception as e:
        print(f"❌ Gemini error: {e}")
        return False


async def main():
    """Run all tests."""
    print("=" * 50)
    print("Graphiti MCP Server - End-to-End Test")
    print("=" * 50)
    
    # Test Gemini
    gemini_ok = await test_gemini_connection()
    
    if gemini_ok:
        # Test Mem0
        try:
            await test_mem0()
        except Exception as e:
            print(f"❌ Mem0 test failed: {e}")
    
    print("\n" + "=" * 50)
    print("Tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
