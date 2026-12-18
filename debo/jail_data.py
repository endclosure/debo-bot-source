import json
import os

PATH = './json/jails.json'


def load():
    return json.load(open(PATH)) if os.path.exists(PATH) else {}


def save(data):
    with open(PATH, 'w') as f:
        json.dump(data, f, indent=2)


def guild(data, guild_id):
    gid = str(guild_id)
    if gid not in data:
        data[gid] = {'roleId': None, 'jailed': {}}
    return data[gid]
