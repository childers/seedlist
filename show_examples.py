#!/usr/bin/env python3
"""Show examples of newly captured seeds"""
import json

with open('freeheirloomseeds_org_catalog.json') as f:
    data = json.load(f)

print("=" * 80)
print("EXAMPLES OF PREVIOUSLY MISSED SEEDS NOW CAPTURED")
print("=" * 80)
print()

# Show some examples from important categories
categories_to_show = {
    'Pepper/Hot': 5,
    'Pepper/Sweet': 3,
    'Cauliflower': 3,
    'Asparagus': 2,
    'Okra': 3,
    'Wheat': 2,
    'Dill': 2
}

for category, count in categories_to_show.items():
    seeds = [s for s in data if s['category'].strip() == category]
    print(f"\n{category} ({len(seeds)} total):")
    print("-" * 80)
    for seed in seeds[:count]:
        print(f"  Code: {seed['code']}")
        print(f"  Variety: {seed['variety']}")
        print(f"  Days: {seed['days_to_maturity']}")
        print(f"  Description: {seed['description'][:100]}...")
        print()

print("=" * 80)
print(f"Total Seeds Now Captured: {len(data)}")
print(f"Previously Captured: 454")
print(f"Newly Captured: {len(data) - 454}")
print("=" * 80)
