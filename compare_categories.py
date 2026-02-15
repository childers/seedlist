#!/usr/bin/env python3
"""Compare old vs new category lists"""
import json

# Load the new data
with open('freeheirloomseeds_org_catalog.json') as f:
    data = json.load(f)

categories = sorted(set(item['category'].strip() for item in data))

print(f'Total seeds: {len(data)}')
print(f'Total categories: {len(categories)}')
print()

# Old categories
old_cats = {
    'Amaranth', 'Anise', 'Arugula', 'Asian Greens', 'Bachelors Buttons',
    'Basil', 'Bean', 'Bean, Lima', 'Bean, Winged', 'Bean, Yard Long', 'Beet',
    'Borage', 'Broccoli', 'Broccoli Raab', 'Brussel Sprouts', 'Buckwheat',
    'Burdock', 'Cabbage', 'Cabbage/Napa', 'Calendula', 'Cardoon', 'Carrot',
    'Celeriac', 'Celery', 'Chard', 'Chaste Tree', 'Chicory', 'Chinese Cabbage',
    'Chives', 'Cilantro', 'Clover', 'Collards', 'Corn', 'Cosmos', 'Cowpeas',
    'Cucumber', 'Daisy', 'Dandelion', 'Eggplant', 'Endive', 'Fava Bean',
    'Garbanzo Bean', 'Gourd', 'Kale', 'Kidney Bean', 'Kohlrabi', 'Leek',
    'Lentil', 'Lettuce', 'Mache', 'Marigold', 'Marjoram', 'Melon',
    'Morning Glory', 'Mugwort', 'Mustard', 'Nasturtium', 'Onion/Green',
    'Onion/Red', 'Onion/White', 'Onion/Yellow', 'Parsley', 'Pea', 'Pea Flower',
    'Pea, Shell', 'Pea, Snow', 'Pea, snow', 'Pea/snap', 'Poppy', 'Pumpkin',
    'Purslane', 'Radicchio', 'Radish', 'Rutabaga', 'Sage', 'Shiso', 'Sorghum',
    'Spinach', 'Squash(Summer)', 'Squash(Winter)', 'Sunflower', 'Tobacco',
    'Tomatillo', 'Tomato', 'Turnip'
}

new_cats = [c for c in categories if c not in old_cats]

print(f'New categories captured: {len(new_cats)}')
for cat in new_cats:
    # Count seeds in this category
    count = sum(1 for item in data if item['category'].strip() == cat)
    print(f'  - {cat} ({count} seeds)')

print()
print('Sample of newly captured seeds:')
for cat in new_cats[:5]:
    seeds = [item for item in data if item['category'].strip() == cat]
    if seeds:
        seed = seeds[0]
        print(f'  {seed["code"]} - {cat}: {seed["variety"][:40]}...')
