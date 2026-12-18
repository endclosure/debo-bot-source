
import json
import os
from supabase import create_client

with open('./config.json') as f:
    cfg = json.load(f)

supabase = create_client(cfg['supabase_url'], cfg['supabase_key'])

rows = supabase.table('bot_backups').select('filename, data, created_at').order('created_at', desc=True).execute().data

seen = set()
restored = []
os.makedirs('./json', exist_ok=True)

for row in rows:
    filename = row['filename']
    if filename in seen:
        continue
    seen.add(filename)
    path = f'./json/{filename}'
    with open(path, 'w') as f:
        json.dump(row['data'], f, indent=2)
    restored.append(filename)

print(f'Restored {len(restored)} files:')
for name in restored:
    print(f'  - {name}')
