# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MCP ownership, framing and identity contracts with no Blender or AI client."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='mcp-review-', dir=os.environ.get('ICP_TEST_OUTPUT')))
        self.ns = types.SimpleNamespace
        self.rd = self.ns(filepath='original', resolution_x=1920, resolution_y=1080,
                           resolution_percentage=100, use_simplify=False, simplify_subdivision_render=4,
                           engine='BLENDER_EEVEE')
        self.rd.frame_path = lambda: self.rd.filepath + '.png'
        self.scene = self.ns(render=self.rd, eevee=self.ns(taa_render_samples=64))
        self.running = False
        self.timers = []
        self.app = self.ns(tempdir=str(self.root), background=False, driver_namespace={},
                           handlers=self.ns(render_complete=[], render_cancel=[]),
                           timers=self.ns(register=lambda callback, **_kw: self.timers.append(callback)),
                           is_job_running=lambda _job: self.running)
        def render(*_args, **_kwargs):
            self.running = True
            return {'RUNNING_MODAL'}
        self.bpy = self.ns(app=self.app, context=self.ns(scene=self.scene),
                           ops=self.ns(render=self.ns(render=render)))
        self.bpy_patch = patch.dict(sys.modules, bpy=self.bpy)
        self.bpy_patch.start()
        self.addCleanup(self.bpy_patch.stop)
        self.helper = load('_review_render', SOURCE/'mcp/blmcp/tools/_template_render_to_file.py')

    def complete(self):
        Path(self.rd.frame_path()).write_bytes(b'new output')
        for callback in self.app.handlers.render_complete[:]:
            callback(self.scene)
        self.running = False

    def test_disconnect_and_stop_do_not_own_render_cleanup(self):
        package = types.ModuleType('_review_bridge')
        package.__path__ = [str(SOURCE/'addon/blender_mcp_addon')]
        sys.modules[package.__name__] = package
        deferred = load('_review_bridge.deferred_tool', SOURCE/'addon/blender_mcp_addon/deferred_tool.py')
        server = load('_review_bridge.mcp_to_blender_server', SOURCE/'addon/blender_mcp_addon/mcp_to_blender_server.py')
        conn = self.ns(recv=lambda *_a: b'', close=lambda: None)
        for stop in (False, True):
            checker = self.helper._render_to_file('preview.png', [(self.rd, {'resolution_x': 320})])
            deferred.add(conn, checker, True, '', '')
            server.stop() if stop else deferred.poll()
            self.assertFalse(deferred.has_pending())
            self.assertNotEqual(self.rd.filepath, 'original')
            self.complete()
            self.assertIsNone(self.timers[-1]())
            self.assertEqual(self.rd.filepath, 'original')
            self.assertEqual(self.rd.resolution_x, 1920)
            self.assertEqual(checker()['status'], 'ok')
            self.assertFalse(self.app.driver_namespace)
            self.assertFalse(self.app.handlers.render_complete)

    def test_busy_cancel_exception_and_user_edits(self):
        checker = self.helper._render_to_file('preview.png', [])
        self.assertEqual(self.helper._render_to_file('second.png', [])['status'], 'error')
        self.rd.filepath = 'user-edit'
        for callback in self.app.handlers.render_cancel[:]:
            callback(self.scene)
        self.running = False
        self.assertEqual(checker()['status'], 'error')
        self.assertEqual(self.rd.filepath, 'user-edit')
        self.rd.filepath = 'original'
        self.bpy.ops.render.render = lambda *_a, **_kw: {'CANCELLED'}
        self.assertEqual(self.helper._render_to_file('preview.png', [])['status'], 'error')
        self.assertEqual(self.rd.filepath, 'original')
        self.assertEqual(self.helper._render_to_file('preview.png', [(self.rd, {'missing': 1})])['status'], 'error')
        self.assertEqual(self.rd.filepath, 'original')
        self.assertFalse(self.app.driver_namespace)

    def test_background_requires_new_output_and_uses_actual_extension(self):
        self.app.background = True
        self.bpy.ops.render.render = lambda *_a, **_kw: {'FINISHED'}
        self.assertEqual(self.helper._render_to_file('preview.jpg', [])['status'], 'error')
        def render(*_a, **_kw):
            Path(self.rd.frame_path()).write_bytes(b'new')
            return {'FINISHED'}
        self.bpy.ops.render.render = render
        result = self.helper._render_to_file('preview.jpg', [])
        self.assertEqual(result['status'], 'ok')
        self.assertTrue(result['filepath'].endswith('.jpg.png'))
        self.assertEqual(self.rd.filepath, 'original')

    def test_receive_progress_at_maximum_poll_interval(self):
        package = types.ModuleType('_frame_bridge')
        package.__path__ = [str(SOURCE/'addon/blender_mcp_addon')]
        sys.modules[package.__name__] = package
        server = load('_frame_bridge.mcp_to_blender_server', SOURCE/'addon/blender_mcp_addon/mcp_to_blender_server.py')
        class Conn:
            def __init__(self):
                self.payload = b'x' * (1024*1024) + b'\0'
                self.sent = b''
            def recv(self, size):
                if not self.payload:
                    raise BlockingIOError
                data, self.payload = self.payload[:size], self.payload[size:]
                return data
            def send(self, data):
                self.sent += bytes(data)
                return len(data)
            def close(self):
                pass
        conn = Conn()
        clock = [0.0]
        with patch.object(server.time, 'monotonic', side_effect=lambda: clock[0]), patch.object(
                server, '_execute_code_from_request', return_value=(server._ExecResult({'status': 'ok'}), True)):
            server.timer_internal_vars_calc(active=5.0)
            server._state.clients.append(server._Client(conn))
            for _tick in range(6):
                server._service_clients()
                clock[0] += 5.0
                if conn.sent:
                    break
            self.assertEqual(json.loads(conn.sent[:-1])['status'], 'ok')
            idle = Conn()
            idle.payload = b''
            server._state.clients.append(server._Client(idle))
            clock[0] += 11
            server._service_clients()
            self.assertIn(b'timed out', idle.sent)

    def test_cli_path_metadata_uses_requested_file(self):
        original = self.root/'original.blend'
        original.write_bytes(b'original')
        self.bpy.data = self.ns(filepath='temporary-snapshot.blend', is_dirty=False)
        module = load('_path_info_review', SOURCE/'mcp/blmcp/tools/get_blendfile_summary_path_info_toolcode.py')
        result = module.main(dict(filepath=str(original), is_dirty=True, input_source='saved_snapshot'))
        self.assertEqual(result.filepath, str(original))
        self.assertEqual(result.file_size_bytes, 8)
        self.assertTrue(result.is_dirty)
        self.assertEqual(result.input_source, 'saved_snapshot')

    def test_nested_known_error_translated_without_rewriting_system_detail(self):
        module = load('_i18n_review', SOURCE/'addon/blender_mcp_addon/i18n.py')
        lookup = lambda text: module._MESSAGES[text][0] if text in module._MESSAGES else text
        result = module.translate_message('Cannot read configuration: Duplicate configuration key: server', lookup)
        self.assertNotIn('Duplicate configuration key', result)
        result = module.translate_message('Cannot read configuration: OS error C:/raw/path', lookup)
        self.assertIn('OS error C:/raw/path', result)


if __name__ == '__main__':
    unittest.main()
