import json
import os
import glob
from supabase import create_client

with open('./config.json') as f:
    _cfg = json.load(f)

supabase = create_client(_cfg['supabase_url'], _cfg['supabase_key'])


async def backup_all_jsons():
    files = glob.glob('./json/*.json')
    errors = []
    for path in files:
        filename = os.path.basename(path)
        try:
            with open(path) as f:
                data = json.load(f)
            supabase.table('bot_backups').insert({
                'filename': filename,
                'data': data
            }).execute()
        except Exception as e:
            errors.append(f'{filename}: {e}')
    if errors:
        print(f'[Backup] Errors: {", ".join(errors)}')
    else:
        print(f'[Backup] Uploaded {len(files)} JSON files to Supabase.')
