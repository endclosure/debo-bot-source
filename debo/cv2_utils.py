import json
import os

FILE = './componentsv2-data.json'
CV2_EXCLUDED_COMMANDS = {'help'}


def is_cv2_enabled(guild_id):
    if not guild_id:
        return False
    try:
        data = json.load(open(FILE)) if os.path.exists(FILE) else {}
        return data.get(str(guild_id)) is True
    except Exception:
        return False


def embed_to_container(embed: dict, color=None):

    lines = []
    if embed.get('title'):
        lines.append(f"## {embed['title']}")
    if embed.get('description'):
        lines.append(embed['description'])

    field_lines = [f"**{f['name']}**\n{f['value']}" for f in embed.get('fields', [])]
    footer = embed.get('footer', {}).get('text', '')

    return {
        'type': 'container',
        'accent_color': embed.get('color') or color,
        'content': '\n'.join(lines),
        'fields': '\n\n'.join(field_lines),
        'footer': f'-# {footer}' if footer else '',
    }


def to_cv2_payload(payload: dict):
    if not payload or not isinstance(payload, dict):
        return payload
    embeds = payload.get('embeds')
    if not embeds:
        return payload
    containers = [embed_to_container(e if isinstance(e, dict) else e.to_dict()) for e in embeds]
    result = {'components': containers, 'flags': 1 << 15}
    if payload.get('content'):
        result['content'] = payload['content']
    if payload.get('files'):
        result['files'] = payload['files']
    return result


def patch_message_for_cv2(message, command_name):
    guild_id = message.guild.id if message.guild else None
    if not is_cv2_enabled(guild_id):
        return
    if command_name in CV2_EXCLUDED_COMMANDS:
        return
