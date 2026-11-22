import asyncio
from engines.deepseek_engine import deepseek_engine

async def test_diversity():
    print("Testing Multi-Niche Script Generation...")
    scripts = await deepseek_engine.generate_five_scripts()
    print(f"Generated {len(scripts)} scripts:\n")
    for s in scripts:
        print(f"[{s.category.upper()}] Title: {s.title}")
        print(f"  Duration: {s.estimated_duration_seconds}s | Virality: {s.virality_score}")
        print(f"  Hook: {s.hook[:60]}...")
        print()

if __name__ == "__main__":
    asyncio.run(test_diversity())
