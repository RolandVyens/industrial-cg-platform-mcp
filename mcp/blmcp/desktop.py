# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Explicit desktop configuration actions, isolated from Blender's interpreter."""

import argparse
import asyncio
import base64
import copy
import contextlib
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
from urllib.parse import urlencode
import uuid

__all__ = ('SERVER', 'CLIENTS', 'ConfigurationConflict', 'paths', 'specification', 'matches', 'client_status',
           'install', 'exported', 'cursor_url', 'check', 'main')

SERVER = 'icp-blender-mcp'
CLIENTS = ('claude', 'cursor', 'vscode', 'codex')


class ConfigurationConflict(RuntimeError):
    def __init__(self, message, token=None):
        super().__init__(message)
        self.token = token


def paths(home=None, appdata=None):
    home = Path(home) if home is not None else Path.home()
    appdata = Path(appdata or os.environ.get('APPDATA') or home / 'AppData/Roaming')
    claude = appdata / 'Claude/claude_desktop_config.json'
    if sys.platform.startswith('linux'):
        claude = Path(os.environ.get('XDG_CONFIG_HOME') or home / '.config') / 'Claude/claude_desktop_config.json'
    return {
        'claude': claude,
        'cursor': home / '.cursor/mcp.json',
        'vscode': Path(os.environ.get('COPILOT_HOME') or home / '.copilot') / 'mcp-config.json',
        'codex': Path(os.environ.get('CODEX_HOME') or home / '.codex') / 'config.toml',
    }


def specification(directory, manifest, host, port):
    directory = Path(directory).resolve()
    root = directory.parent
    python = root / manifest.get('python_executable', manifest['family'] + '/python/bin/python.exe')
    blender = root / manifest.get('blender_executable', 'blender.exe')
    if not python.is_file() or not blender.is_file():
        raise RuntimeError('The bundled Python or Blender executable is missing')
    return dict(command=str(python), args=['-I', str(directory / 'launcher.py')], env={
        'BLENDER_PATH': str(blender),
        'BLENDER_MCP_HOST': host, 'BLENDER_MCP_PORT': str(port),
    })


def _unique_pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('Duplicate configuration key: ' + key)
        value[key] = item
    return value


def _load(path):
    if path.is_symlink():
        raise RuntimeError('Choose the real configuration file instead of a symbolic link')
    raw = path.read_bytes() if path.exists() else None
    if raw is None:
        text = ''
    else:
        text = raw.decode('utf-8-sig')
    if path.suffix == '.toml':
        import tomlkit
        document = tomlkit.parse(text)
        key = 'mcp_servers'
    else:
        # Refuse unknown/commented syntax rather than lose comments or reset a file.
        document = json.loads(text, object_pairs_hook=_unique_pairs) if text.strip() else {}
        key = 'mcpServers'
    if not isinstance(document, dict):
        raise ValueError('Configuration root must be an object/table')
    servers = document.get(key, {})
    if not isinstance(servers, dict):
        raise ValueError(key + ' must be an object/table')
    entry = servers.get(SERVER)
    if SERVER in servers and not isinstance(entry, dict):
        raise ValueError('Existing ICP server entry must be an object/table')
    if entry is not None:
        _validate_entry(entry)
    return raw, document, key, entry


def _validate_entry(entry):
    if any(k in entry for k in ('url', 'http_headers', 'headers')) or entry.get('type', 'stdio') != 'stdio':
        raise ValueError('Existing ICP entry uses a different transport; copy the configuration to review it')
    if not isinstance(entry.get('env', {}), dict):
        raise ValueError('Existing env must be an object/table')


def matches(entry, spec):
    if not isinstance(entry, dict):
        return False
    try:
        _validate_entry(entry)
    except ValueError:
        return False
    if not entry or entry.get('command') != spec['command'] or entry.get('args') != spec['args']:
        return False
    env = entry.get('env', {})
    return isinstance(env, dict) and all(env.get(k) == v for k, v in spec['env'].items())


def client_status(path, spec):
    try:
        _raw, _document, _key, entry = _load(path)
        status = 'not_configured' if entry is None else ('configured' if matches(entry, spec) else 'needs_update')
        return dict(status=status, message={
            'not_configured': 'Not configured', 'configured': 'Configured; reload the client if needed',
            'needs_update': 'Update the Blender path or bridge address',
        }[status])
    except (OSError, ValueError, RuntimeError) as ex:
        return dict(status='error', message='Cannot read configuration: ' + str(ex))


def _serialize(document, path, bom=False):
    if path.suffix == '.toml':
        import tomlkit
        text = tomlkit.dumps(document)
    else:
        text = json.dumps(document, indent=2, ensure_ascii=False) + '\n'
    return (b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8')


def _atomic_write(path, original, payload):
    """Retain original bytes, reject observed changes, then atomically replace.

    Callers serialize ICP writers. An uncooperative external writer can still race
    the final comparison and rename; this is not a filesystem compare-and-swap.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    if original is not None and not (path.stat().st_mode & stat.S_IWRITE):
        raise PermissionError('Configuration is read-only')
    nonce = uuid.uuid4().hex
    temp = path.with_name(path.name + '.icp-' + nonce + '.tmp')
    with temp.open('xb') as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    current = path.read_bytes() if path.exists() else None
    if current != original:
        raise ConfigurationConflict('Configuration changed while preparing the update; retry')
    if original is not None:
        backup = path.with_name(path.name + '.icp-backup-' + time.strftime('%Y%m%d-%H%M%S') + '-' + nonce)
        with backup.open('xb') as stream:
            stream.write(original)
        os.chmod(temp, stat.S_IMODE(path.stat().st_mode))
    if path.is_symlink() or (path.read_bytes() if path.exists() else None) != original:
        raise ConfigurationConflict('Configuration changed while preparing the update; retry')
    # Temp/backup are retained if replacement fails; no cleanup deletes user files.
    os.replace(temp, path)
    if path.read_bytes() != payload:
        raise RuntimeError('Configuration readback did not match; the backup is retained')


@contextlib.contextmanager
def _configuration_lock(path):
    """Non-blocking coordination of ICP workers; no persistent Windows lock file."""
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes
        api = ctypes.WinDLL('kernel32', use_last_error=True)
        api.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
        api.CreateMutexW.restype = wintypes.HANDLE
        api.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        api.WaitForSingleObject.restype = wintypes.DWORD
        api.ReleaseMutex.argtypes = (wintypes.HANDLE,)
        api.CloseHandle.argtypes = (wintypes.HANDLE,)
        name = 'Local\\ICP_MCP_CONFIG_' + hashlib.sha256(os.path.normcase(str(path.absolute())).encode()).hexdigest()
        handle = api.CreateMutexW(None, False, name)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        acquired = False
        try:
            acquired = api.WaitForSingleObject(handle, 0) in (0, 0x80)
            if not acquired:
                raise ConfigurationConflict('Configuration is being updated; retry')
            yield
        finally:
            if acquired:
                api.ReleaseMutex(handle)
            api.CloseHandle(handle)
    else:
        import fcntl
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.with_name(path.name + '.icp-write.lock').open('ab') as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as ex:
                raise ConfigurationConflict('Configuration is being updated; retry') from ex
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def _confirmation_token(path, raw, spec):
    identity = None
    if path.exists():
        info = path.stat()
        identity = (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_size)
    data = [str(path.absolute()), hashlib.sha256(raw or b'').hexdigest(), identity, spec]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _target_description(entry):
    env = entry.get('env', {})
    return (str(entry.get('command', '(unset)')) + '\n' + str(entry.get('args', [])) + '\n' +
            str(env.get('BLENDER_MCP_HOST', 'localhost')) + ':' + str(env.get('BLENDER_MCP_PORT', '9877')))


def install(path, spec, client, confirm=False):
    path = Path(path)
    with _configuration_lock(path):
        return _install_locked(path, spec, client, confirm)


def _install_locked(path, spec, client, confirm):
    original, document, key, entry = _load(path)
    if matches(entry, spec):
        return dict(ok=True, status='unchanged', message='Already configured')
    token = _confirmation_token(path, original, spec)
    if confirm and (not isinstance(confirm, str) or confirm != token):
        raise ConfigurationConflict('Configuration changed since confirmation; retry')
    if entry is not None and not confirm:
        raise ConfigurationConflict('Update this ICP entry?\nCurrent: ' + _target_description(entry) +
                                    '\nNew: ' + _target_description(spec) +
                                    '\nOther MCP entries and tool policies are kept.', token)
    updated = copy.deepcopy(dict(entry or {}))
    updated['command'] = spec['command']
    updated['args'] = spec['args']
    env = updated.get('env', {})
    if not isinstance(env, dict):
        raise ValueError('Existing env must be an object/table')
    updated['env'] = dict(env) | spec['env']
    if client == 'vscode':
        updated.setdefault('type', 'stdio')
        updated.setdefault('tools', ['*'])
    # A previous HTTP configuration cannot silently remain active beside command.
    if any(k in updated for k in ('url', 'http_headers', 'headers')):
        raise ValueError('Existing ICP entry uses a different transport; copy the configuration to review it')
    if key not in document:
        document[key] = {}
    if path.suffix == '.toml' and entry is not None:
        # Update existing TOML items individually to retain comments and policy fields.
        table = document[key][SERVER]
        table['command'] = updated['command']
        table['args'] = updated['args']
        if 'env' not in table:
            table['env'] = {}
        for name, value in spec['env'].items():
            table['env'][name] = value
    else:
        document[key][SERVER] = updated
    payload = _serialize(document, path, bool(original and original.startswith(b'\xef\xbb\xbf')))
    # Parse complete output before touching the destination.
    if path.suffix == '.toml':
        import tomlkit
        tomlkit.parse(payload.decode('utf-8-sig'))
    else:
        json.loads(payload.decode('utf-8-sig'), object_pairs_hook=_unique_pairs)
    _atomic_write(path, original, payload)
    if not matches(_load(path)[3], spec):
        raise RuntimeError('ICP entry failed readback')
    return dict(ok=True, status='configured', message='Configuration saved. Reload the AI client; complete its trust prompts.')


def exported(client, spec):
    if client == 'codex':
        import tomlkit
        return tomlkit.dumps({'mcp_servers': {SERVER: spec}})
    entry = copy.deepcopy(spec)
    if client == 'vscode':
        entry.update(type='stdio', tools=['*'])
    return json.dumps({'mcpServers': {SERVER: entry}}, indent=2, ensure_ascii=False)


def cursor_url(spec):
    config = base64.b64encode(json.dumps(spec, ensure_ascii=False).encode('utf-8')).decode('ascii')
    return 'cursor://anysphere.cursor-deeplink/mcp/install?' + urlencode(dict(name=SERVER, config=config))


async def check(directory, spec, expected_pid):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=spec['command'], args=spec['args'], env=os.environ | spec['env'])
    async with asyncio.timeout(25):
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                identity = await session.initialize()
                if identity.serverInfo.name != SERVER:
                    raise RuntimeError('Unexpected server identity: ' + identity.serverInfo.name)
                tools = await session.list_tools()
                if len(tools.tools) != 28:
                    raise RuntimeError('Expected 28 ICP tools')
                result = await session.call_tool('execute_blender_code', {'code':
                    'import bpy, os\nresult={"pid":os.getpid(),"binary":bpy.app.binary_path}'} )
                if result.isError:
                    raise RuntimeError('The bridge did not complete the read-only identity check')
                data = json.loads(next(item.text for item in result.content if item.type == 'text'))
                value = data.get('result', {})
                if data.get('status') != 'ok' or (expected_pid and value.get('pid') != expected_pid):
                    raise RuntimeError('The bridge does not belong to this Blender process')
                if Path(value['binary']).resolve() != Path(spec['env']['BLENDER_PATH']).resolve():
                    raise RuntimeError('The bridge is connected to another Blender installation')
                return dict(ok=True, status='checked', message='Bundled MCP Server and this Blender bridge passed the check. AI client sessions were not checked.',
                            server_version=identity.serverInfo.version, tool_count=len(tools.tools))


def main(directory, manifest):
    parser = argparse.ArgumentParser()
    parser.add_argument('--action', required=True, choices=['status', 'copy', 'install', 'check'])
    parser.add_argument('--client', choices=CLIENTS)
    parser.add_argument('--host', default='localhost')
    parser.add_argument('--port', type=int, default=9877)
    parser.add_argument('--confirm-token', default='')
    parser.add_argument('--blender-pid', type=int, default=0)
    args = parser.parse_args()
    try:
        if not 1024 <= args.port <= 65535 or not args.host.strip():
            raise ValueError('A host and port 1024..65535 are required')
        spec = specification(directory, manifest, args.host, args.port)
        destinations = paths()
        if args.action == 'status':
            result = dict(ok=True, status='ok', message='', clients={k: client_status(v, spec) for k, v in destinations.items()})
        elif args.action == 'copy':
            if not args.client:
                raise ValueError('Select a client')
            result = dict(ok=True, status='copied', message='Configuration copied', configuration=exported(args.client, spec))
        elif args.action == 'check':
            result = asyncio.run(check(directory, spec, args.blender_pid))
        elif args.client == 'cursor':
            result = dict(ok=True, status='install_confirmation', url=cursor_url(spec), message='Complete the installation confirmation in Cursor, then refresh configuration status.')
        elif args.client:
            result = install(destinations[args.client], spec, args.client, args.confirm_token)
        else:
            raise ValueError('Select a client')
    except ConfigurationConflict as ex:
        result = dict(ok=False, status='conflict', confirmation_required=bool(ex.token),
                      confirmation_token=ex.token, message=str(ex))
    except TimeoutError:
        result = dict(ok=False, status='error', message=(
            'The MCP connection check timed out. Check that the bridge address is available '
            'and belongs to this Blender.'))
    except Exception as ex:
        result = dict(ok=False, status='error', message=str(ex) or type(ex).__name__)
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result['ok'] else 1
