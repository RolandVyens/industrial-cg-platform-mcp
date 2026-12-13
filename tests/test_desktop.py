# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Configuration retention, idempotency and failure contracts."""
import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse
from blmcp import desktop as d

SPEC = {'command': 'C:/ICP Space/python.exe', 'args': ['-I', 'C:/ICP Space/mcp/launcher.py'],
        'env': {'BLENDER_PATH': 'C:/ICP Space/blender.exe', 'BLENDER_MCP_HOST': 'localhost', 'BLENDER_MCP_PORT': '9876'}}


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def test_create_idempotent_and_preserve_other_entries(self):
        path = self.root / 'mcp.json'
        original = {'mcpServers': {'other': {'command': 'secret tool'}}, 'preferences': {'theme': 'dark'}}
        path.write_text(json.dumps(original), encoding='utf-8')
        self.assertEqual(d.install(path, SPEC, 'claude')['status'], 'configured')
        result = json.loads(path.read_text())
        self.assertEqual(result['mcpServers']['other'], original['mcpServers']['other'])
        self.assertEqual(result['preferences'], original['preferences'])
        files = set(self.root.iterdir())
        self.assertEqual(d.install(path, SPEC, 'claude')['status'], 'unchanged')
        self.assertEqual(set(self.root.iterdir()), files)
        self.assertEqual(d.client_status(path, SPEC)['status'], 'configured')

    def test_conflict_requires_confirmation_and_preserves_policy(self):
        path = self.root / 'mcp.json'
        path.write_text(json.dumps({'mcpServers': {d.SERVER: {'command': 'old', 'disabledTools': ['write'], 'env': {'TOKEN': 'local'}}}}))
        raw = path.read_bytes()
        with self.assertRaises(d.ConfigurationConflict):
            d.install(path, SPEC, 'claude')
        self.assertEqual(path.read_bytes(), raw)
        self.assertEqual(d.client_status(path, SPEC)['status'], 'needs_update')
        d.install(path, SPEC, 'claude', True)
        entry = json.loads(path.read_text())['mcpServers'][d.SERVER]
        self.assertEqual(entry['disabledTools'], ['write'])
        self.assertEqual(entry['env']['TOKEN'], 'local')
        self.assertEqual(next(self.root.glob('*.icp-backup-*')).read_bytes(), raw)

    def test_malformed_commented_duplicate_and_wrong_shapes_preserved(self):
        path = self.root / 'mcp.json'
        for value in ['broken', '{// comment\n}', '{"x":1,"x":2}', '[]', '{"mcpServers":[]}', '{"mcpServers":{"icp-blender-mcp":2}}']:
            path.write_text(value)
            with self.assertRaises((ValueError, RuntimeError)):
                d.install(path, SPEC, 'claude')
            self.assertEqual(path.read_text(), value)

    def test_toml_comments_and_tool_approvals_retained(self):
        path = self.root / 'config.toml'
        raw = '# important\nmodel = "custom" # keep\n[mcp_servers.other]\ncommand="other"\n[mcp_servers.icp-blender-mcp]\ncommand="old" # target note\ndefault_tools_approval_mode="prompt"\n'
        path.write_text(raw)
        d.install(path, SPEC, 'codex', True)
        text = path.read_text()
        for value in ['# important', '# keep', '# target note', 'default_tools_approval_mode="prompt"', 'mcp_servers.other']:
            self.assertIn(value, text)
        self.assertTrue(d.matches(d._load(path)[3], SPEC))

    def test_no_deleting_recovery_on_replace_failure(self):
        path = self.root / 'mcp.json'
        path.write_text('{}')
        with patch.object(d.os, 'replace', side_effect=PermissionError('locked')):
            with self.assertRaises(PermissionError):
                d.install(path, SPEC, 'claude')
        self.assertEqual(path.read_text(), '{}')
        self.assertEqual(len(list(self.root.glob('*.tmp'))), 1)
        self.assertEqual(len(list(self.root.glob('*.icp-backup-*'))), 1)

    def test_concurrent_change_not_overwritten(self):
        path = self.root / 'mcp.json'
        path.write_text('other writer')
        with self.assertRaises(d.ConfigurationConflict):
            d._atomic_write(path, b'{}', b'{"new":1}')
        self.assertEqual(path.read_text(), 'other writer')

    def test_copy_and_native_cursor_link_are_configuration_only(self):
        query = parse_qs(urlparse(d.cursor_url(SPEC)).query)
        self.assertEqual(json.loads(base64.b64decode(query['config'][0])), SPEC)
        self.assertEqual(json.loads(d.exported('claude', SPEC))['mcpServers'][d.SERVER], SPEC)
        self.assertIn('[mcp_servers.icp-blender-mcp]', d.exported('codex', SPEC))


if __name__ == '__main__':
    unittest.main()
