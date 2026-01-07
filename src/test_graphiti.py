"""Test Graphiti layer with FalkorDB and Gemini."""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from graphiti_mcp.graphiti_layer import graphiti_layer


async def test_graphiti():
    """Test Graphiti knowledge graph operations."""
    print("\n=== Testing Graphiti Layer ===")
    
    # Test 1: Add an episode
    print("\n1. Adding episode to Knowledge Graph...")
    content = "The project 'Graphiti MCP' combines Mem0 for short-term memory and Graphiti for long-term knowledge graphs. It uses FalkorDB as the backend database."
    result = await graphiti_layer.add_episode(
        content=content,
        source="test_script",
        group_id="project_docs"
    )
    print(f"   Episode ID: {result.get('episode_id')}")
    print(f"   Status: {result.get('status')}")
    
    # Wait a moment for indexing (if async)
    print("   Waiting for processing...")
    await asyncio.sleep(2)
    
    # Test 2: Search facts
    print("\n2. Searching facts...")
    facts = await graphiti_layer.search_facts("What backend does Graphiti MCP use?", group_id="project_docs")
    print(f"   Found {len(facts)} facts:")
    for f in facts:
        print(f"   - {f.get('fact')}")
        
    # Test 3: Get entities
    print("\n3. Getting entities...")
    entities = await graphiti_layer.get_entities(group_id="project_docs")
    print(f"   Found {len(entities)} entities:")
    for e in entities:
        print(f"   - {e.get('name')}")

    # Test 4: Get relationships
    if entities:
        entity_name = entities[0].get('name')
        print(f"\n4. Getting relationships for '{entity_name}'...")
        rels = await graphiti_layer.get_relationships(entity_name)
        print(f"   Found {len(rels)} relationships")

    print("\n✅ Graphiti tests completed!")


async def main():
    print("=" * 50)
    print("Graphiti Knowledge Graph Test")
    print("=" * 50)
    
    try:
        await test_graphiti()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await graphiti_layer.close()
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
