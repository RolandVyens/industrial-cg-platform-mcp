# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real loopback socket ownership and actionable worker failure contracts."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import socket
import sys
import types
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('_collision_desktop', SOURCE / 'mcp/blmcp/desktop.py')
desktop = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(desktop)


class PortCollisionTests(unittest.TestCase):
    def setUp(self):
        package = types.ModuleType('_collision_bridge')
        package.__path__ = [str(SOURCE / 'addon/blender_mcp_addon')]
        sys.modules[package.__name__] = package
        name = package.__name__ + '.mcp_to_blender_server'
        spec = importlib.util.spec_from_file_location(name, Path(package.__path__[0]) / 'mcp_to_blender_server.py')
        self.server = importlib.util.module_from_spec(spec)
        sys.modules[name] = self.server
        spec.loader.exec_module(self.server)
        self.addCleanup(self.server.stop)

    def test_existing_reusable_listener_is_not_shared(self):
        with socket.socket() as other:
            other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            other.bind(('127.0.0.1', 0))
            other.listen(1)
            port = other.getsockname()[1]
            with self.assertRaises((OSError, RuntimeError)):
                self.server.start('127.0.0.1', port)
            self.assertFalse(self.server.is_running())
            # The pre-existing listener remains usable and belongs to its owner.
            with socket.create_connection(('127.0.0.1', port), 2):
                connection, _ = other.accept()
                connection.close()

    def test_worker_default_uses_icp_port(self):
        output = io.StringIO()
        with patch.object(desktop, 'specification', return_value={}) as specification, \
             patch.object(desktop, 'paths', return_value={}), \
             patch.object(sys, 'argv', ['worker', '--action', 'status']), \
             contextlib.redirect_stdout(output):
            self.assertEqual(desktop.main(Path('.'), {}), 0)
        self.assertEqual(specification.call_args.args[3], 9877)
        self.assertEqual(self.server.DEFAULT_PORT, 9877)

    def test_own_listener_cannot_be_taken_and_restarts(self):
        self.server.start('127.0.0.1', 0)
        port = self.server._state.sock.getsockname()[1]
        with socket.socket() as other:
            other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            with self.assertRaises(OSError):
                other.bind(('127.0.0.1', port))
                other.listen(1)
        self.server.stop()
        self.server.start('127.0.0.1', port)
        self.assertTrue(self.server.is_running())

    def test_check_timeout_has_nonempty_actionable_message(self):
        async def timeout(*_args):
            raise TimeoutError
        output = io.StringIO()
        with patch.object(desktop, 'specification', return_value={}), \
             patch.object(desktop, 'paths', return_value={}), \
             patch.object(desktop, 'check', timeout), \
             patch.object(sys, 'argv', ['worker', '--action', 'check']), \
             contextlib.redirect_stdout(output):
            self.assertEqual(desktop.main(Path('.'), {}), 1)
        result = json.loads(output.getvalue())
        self.assertFalse(result['ok'])
        self.assertIn('timed out', result['message'])
        self.assertIn('bridge', result['message'])


if __name__ == '__main__':
    unittest.main()
