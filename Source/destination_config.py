"""Local-only destination settings shared by the installer and native host."""
import json, os, pathlib, tempfile

APP_REL = 'Library/Application Support/Retroniks/OpenAI-Data-Export-Downloader'

def config_path(home=None):
    return (pathlib.Path.home() if home is None else pathlib.Path(home)) / APP_REL / 'settings.json'

def default_destination(home=None):
    home = pathlib.Path.home() if home is None else pathlib.Path(home)
    return normalize(home / 'Downloads/OpenAI-Exports')

def normalize(value):
    path = pathlib.Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError('DESTINATION_MUST_BE_ABSOLUTE')
    return path.resolve(strict=False)

def configured_destination(home=None):
    path = config_path(home)
    if not os.path.lexists(path):
        return default_destination(home)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
        raise ValueError('INVALID_DESTINATION_CONFIG')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != {'schema', 'destination'} or data['schema'] != 1 or not isinstance(data['destination'], str):
        raise ValueError('INVALID_DESTINATION_CONFIG')
    return normalize(data['destination'])

def configure(home=None, destination=None, *, create_default=True):
    path = config_path(home)
    if os.path.lexists(path):
        current = configured_destination(home)
        if destination is None:
            if not current.is_dir(): raise ValueError('CONFIGURED_DESTINATION_UNAVAILABLE')
            return current
    target = normalize(destination) if destination is not None else default_destination(home)
    if destination is None and create_default:
        target.mkdir(parents=True, exist_ok=True)
    if not target.is_dir() or target.is_symlink():
        raise ValueError('DESTINATION_DIRECTORY_MISSING')
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.settings-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as out:
            json.dump({'schema': 1, 'destination': str(target)}, out, indent=2)
            out.write('\n'); out.flush(); os.fsync(out.fileno())
        os.replace(temp, path)
    finally:
        pathlib.Path(temp).unlink(missing_ok=True)
    return target
