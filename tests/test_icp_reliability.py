# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Failure-injection regressions; no running Blender instance is required."""

import ast
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcp"))

from blmcp.tools_helpers import blender_cli, connection
from blmcp.tools import get_icp_environment_info_toolcode as environment
from blmcp.tools import execute_blender_code, get_icp_environment_info


class CliTests(unittest.TestCase):
    def run_cli(self, returncode=0, stdout='', stderr=''):
        proc = subprocess.CompletedProcess([], returncode, stdout, stderr)
        with mock.patch.object(blender_cli.subprocess, 'run', return_value=proc):
            return blender_cli.run_blender_cli('scene.blend', 'result = {}')

    def test_normal_result(self):
        self.assertEqual(self.run_cli(stdout='__BLMCP_RESULT__{"value": 4}\n'), {'value': 4})

    def test_nonzero_with_success_marker_fails_and_bounds_diagnostics(self):
        with self.assertRaisesRegex(RuntimeError, 'exited with code 7') as caught:
            self.run_cli(7, '__BLMCP_RESULT__{}\n' + 'x' * 20000, 'failure' + 'y' * 20000)
        self.assertLess(len(str(caught.exception)), 8400)

    def test_no_marker(self):
        with self.assertRaisesRegex(RuntimeError, 'No result marker'):
            self.run_cli(stdout='x' * 20000, stderr='bad')

    def test_script_error(self):
        with self.assertRaisesRegex(RuntimeError, 'Blender error: bad script'):
            self.run_cli(stdout='__BLMCP_ERROR__"bad script"')
        with self.assertRaises(RuntimeError) as caught:
            self.run_cli(stdout='__BLMCP_ERROR__' + json.dumps('x' * 20000))
        self.assertLess(len(str(caught.exception)), 4200)

    def test_timeout(self):
        error = subprocess.TimeoutExpired('blender', 2, output=b'partial', stderr=b'error')
        with mock.patch.object(blender_cli.subprocess, 'run', side_effect=error):
            with self.assertRaisesRegex(RuntimeError, 'timed out.*') as caught:
                blender_cli.run_blender_cli('scene.blend', '', timeout=2)
        self.assertIn('partial', str(caught.exception))


class ConnectionTests(unittest.TestCase):
    def send(self, chunks=(), connect_error=None, receive_error=None):
        sock = mock.MagicMock()
        sock.__enter__.return_value = sock
        sock.connect.side_effect = connect_error
        sock.recv.side_effect = receive_error or list(chunks)
        with mock.patch.object(connection.socket, 'socket', return_value=sock):
            return connection.send_code('result = {}', True)

    def test_only_connect_refusal_is_offline(self):
        with self.assertRaises(connection.BlenderUnavailableError) as caught:
            self.send(connect_error=ConnectionRefusedError())
        self.assertIsInstance(caught.exception, ConnectionError)
        for error in (socket.timeout(), OSError('network'), ConnectionResetError()):
            with self.subTest(error=error), self.assertRaises(ConnectionError) as caught:
                self.send(connect_error=error)
            self.assertNotIsInstance(caught.exception, connection.BlenderUnavailableError)
        with self.assertRaises(ConnectionError) as caught:
            self.send(receive_error=ConnectionRefusedError())
        self.assertNotIsInstance(caught.exception, connection.BlenderUnavailableError)

    def test_invalid_or_truncated_response(self):
        cases = (b'', b'{"status":"ok","result":{}}', b'bad\0', b'\xff\0',
                 b'[]\0', b'null\0', b'{}\0', b'{"status":"ok"}\0',
                 b'{"status":"error"}\0', b'{"status":"other"}\0')
        for data in cases:
            with self.subTest(data=data), self.assertRaises(ConnectionError):
                self.send([data, b''])

    def test_chunked_response_and_error_response(self):
        self.assertEqual(self.send([b'{"status":"ok",', b'"result":{}}\0']),
                         {'status': 'ok', 'result': {}})
        response = {'status': 'error', 'message': 'script failed'}
        self.assertEqual(self.send([json.dumps(response).encode() + b'\0']), response)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.original = Path(self.directory.name, 'scene.blend')
        self.original.write_bytes(b'original')
        self.other = Path(self.directory.name, 'scene_mcp_0001.blend')
        self.other.write_bytes(b'belongs to someone else')

    def state(self, dirty=True, filepath=None):
        return {'status': 'ok', 'result': {
            'is_dirty': dirty, 'filepath': str(self.original) if filepath is None else filepath}}

    def test_offline_fallback_only_for_refusal(self):
        with mock.patch.object(blender_cli, 'send_code', side_effect=connection.BlenderUnavailableError()):
            with blender_cli.synced_blend_for_cli(str(self.original)) as path:
                self.assertEqual(path, str(self.original))
        for error in (ConnectionError('timeout'), ConnectionError('truncated')):
            with mock.patch.object(blender_cli, 'send_code', side_effect=error):
                with self.assertRaises(ConnectionError):
                    with blender_cli.synced_blend_for_cli(str(self.original)):
                        self.fail('must not run old file')

    def test_clean_or_other_file_uses_disk(self):
        for state in (self.state(False), self.state(True, 'other.blend'), self.state(True, '')):
            with mock.patch.object(blender_cli, 'send_code', return_value=state) as send:
                with blender_cli.synced_blend_for_cli(str(self.original)) as path:
                    self.assertEqual(path, str(self.original))
                self.assertEqual(send.call_count, 1)

    def snapshot_send(self, outcome, write=True):
        calls = 0
        def send(code, strict_json):
            nonlocal calls
            calls += 1
            if calls == 1:
                return self.state()
            self.snapshot_code = code
            tree = ast.parse(code)
            save = next(node for node in ast.walk(tree)
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr == 'save_as_mainfile')
            path = next(kw.value.value for kw in save.keywords if kw.arg == 'filepath')
            self.snapshot = Path(path)
            self.assertEqual(self.snapshot.parent, self.original.parent)
            self.assertNotEqual(self.snapshot, self.original)
            if write:
                self.snapshot.write_bytes(b'dirty snapshot')
            if isinstance(outcome, Exception):
                raise outcome
            return outcome
        return send

    def assert_originals_intact(self):
        self.assertEqual(self.original.read_bytes(), b'original')
        self.assertEqual(self.other.read_bytes(), b'belongs to someone else')
        self.assertFalse(self.snapshot.exists())
        self.assertEqual(sorted(path.name for path in self.original.parent.iterdir()),
                         ['scene.blend', 'scene_mcp_0001.blend'])

    def test_snapshot_success_cleanup_even_when_caller_fails(self):
        for caller_fails in (False, True):
            with self.subTest(caller_fails=caller_fails):
                send = self.snapshot_send({'status': 'ok', 'result': {'saved': True}})
                with mock.patch.object(blender_cli, 'send_code', side_effect=send):
                    try:
                        with blender_cli.synced_blend_for_cli(str(self.original)) as path:
                            self.assertEqual(Path(path).read_bytes(), b'dirty snapshot')
                            if caller_fails:
                                raise ValueError('caller')
                    except ValueError:
                        self.assertTrue(caller_fails)
                self.assert_originals_intact()

    def test_snapshot_cancel_failure_or_empty_never_yields_old_file(self):
        cases = (({'status': 'ok', 'result': {'saved': False}}, True),
                 ({'status': 'error', 'message': 'save failed'}, True),
                 ({'status': 'ok', 'result': {'saved': True}}, False),
                 (ConnectionError('save timeout'), True))
        for outcome, write in cases:
            with self.subTest(outcome=outcome, write=write):
                with mock.patch.object(blender_cli, 'send_code', side_effect=self.snapshot_send(outcome, write)):
                    with self.assertRaises((RuntimeError, ConnectionError)):
                        with blender_cli.synced_blend_for_cli(str(self.original)):
                            self.fail('must not run old file')
                self.assert_originals_intact()

    def test_deferred_snapshot_rejects_changed_file_and_expired_reservation(self):
        queued = []

        def delayed(code, strict_json):
            if 'save_as_mainfile' not in code:
                return self.state()
            queued.append(code)
            raise ConnectionError('timeout')

        with mock.patch.object(blender_cli, 'send_code', side_effect=delayed):
            with self.assertRaises(ConnectionError):
                with blender_cli.synced_blend_for_cli(str(self.original)):
                    self.fail('unexpected fallback')
        bpy = types.SimpleNamespace(ops=mock.MagicMock(), data=types.SimpleNamespace())
        for path, error in ((self.other, 'changed'), (self.original, 'expired')):
            bpy.data.filepath = str(path)
            with mock.patch.dict(sys.modules, {'bpy': bpy}):
                with self.assertRaisesRegex(RuntimeError, error):
                    exec(queued[0], {})
        bpy.ops.wm.save_as_mainfile.assert_not_called()

    def test_snapshot_collision_preserves_others_file(self):
        def send(code, strict_json):
            if 'save_as_mainfile' not in code:
                return self.state()
            tree = ast.parse(code)
            save = next(node for node in ast.walk(tree)
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr == 'save_as_mainfile')
            path = next(kw.value.value for kw in save.keywords if kw.arg == 'filepath')
            conflict = Path(path)
            conflict.write_bytes(b'other writer')
            self.addCleanup(conflict.unlink)
            bpy = types.SimpleNamespace(ops=mock.MagicMock())
            namespace = {}
            with mock.patch.dict(sys.modules, {'bpy': bpy}):
                exec(code, namespace)
            bpy.ops.wm.save_as_mainfile.assert_not_called()
            return {'status': 'ok', 'result': namespace['result']}
        with mock.patch.object(blender_cli, 'send_code', side_effect=send):
            with self.assertRaisesRegex(RuntimeError, 'already exists'):
                with blender_cli.synced_blend_for_cli(str(self.original)):
                    self.fail('collision must not yield')
        conflicts = list(self.original.parent.glob('*_mcp_*.blend'))
        self.assertEqual(len(conflicts), 2)
        self.assertTrue(any(path.read_bytes() == b'other writer' for path in conflicts))

    def test_malformed_scene_state(self):
        for result in ({}, {'is_dirty': False}, {'is_dirty': 'false', 'filepath': ''}, []):
            with mock.patch.object(blender_cli, 'send_code', return_value={'status': 'ok', 'result': result}):
                with self.assertRaises(RuntimeError):
                    with blender_cli.synced_blend_for_cli(str(self.original)):
                        self.fail('must not run old file')


class ExecuteCodeCompatibilityTests(unittest.TestCase):
    def test_generic_script_return_shapes_remain_unchanged(self):
        registered = {}
        def tool(**kwargs):
            def register(function):
                registered[function.__name__] = function
                return function
            return register
        execute_blender_code.register(types.SimpleNamespace(tool=tool))
        get_icp_environment_info.register(types.SimpleNamespace(tool=tool))
        for actual, expected in [('scene.blend', 'disk'), ('scene_mcp_x.blend', 'live_snapshot')]:
            with mock.patch.object(get_icp_environment_info, 'synced_blend_for_cli') as synced, \
                    mock.patch.object(get_icp_environment_info, 'run_blender_cli', return_value={'status': 'ok'}):
                synced.return_value.__enter__.return_value = actual
                info = registered['get_icp_environment_info_for_cli']('scene.blend')
                self.assertEqual(info, {'status': 'ok', 'input_source': expected})
        response = {'status': 'ok', 'result': {'answer': 42}, 'stdout': 'hello'}
        with mock.patch.object(execute_blender_code, 'send_code', return_value=response):
            self.assertEqual(registered['execute_blender_code']('result = {}'), response)
        with mock.patch.object(execute_blender_code, 'synced_blend_for_cli') as synced, \
                mock.patch.object(execute_blender_code, 'run_blender_cli', return_value={'answer': 42}):
            synced.return_value.__enter__.return_value = 'copy.blend'
            self.assertEqual(registered['execute_blender_code_for_cli']('scene.blend', 'result = {}'),
                             {'answer': 42})


class LightMotionBlurTests(unittest.TestCase):
    def probe(self, poll=None, deep=False, version=(5, 3, 1), unavailable=False):
        ns = types.SimpleNamespace
        cycles = ns(deep_simple_mode=True) if deep else ns()
        vl = ns(name='ViewLayer', cycles=ns(), lightgroups=[])
        if deep:
            vl.use_deep = True
        scene = ns(name='Scene', cycles=cycles, world=None,
                   render=ns(engine='CYCLES', image_settings=ns(file_format='OPEN_EXR')))
        bpy = ns(context=ns(scene=scene, view_layer=vl),
                 types=ns(PointLight=ns(bl_rna=ns(properties={})),
                          Object=ns(cycles=ns(use_motion_blur=True)),
                          CyclesObjectSettings=ns(use_motion_blur=True)),
                 app=ns(version=version, version_string='.'.join(map(str, version))))
        module = types.ModuleType('cycles')
        if not unavailable:
            module.ui = ns(CYCLES_OBJECT_PT_motion_blur=ns(poll=poll)) if poll else ns()
        with mock.patch.dict(sys.modules, {'bpy': bpy, 'cycles': module}), \
                mock.patch('importlib.util.find_spec', return_value=None):
            return environment.main(None).capabilities

    def test_deep_and_generic_object_property_do_not_imply_light_support(self):
        result = self.probe(deep=True)
        self.assertTrue(result['deep_exr'])
        self.assertFalse(result['light_motion_blur'])
        self.assertFalse(self.probe()['light_motion_blur'])

    def test_rejected_unavailable_and_raising_panel(self):
        self.assertFalse(self.probe(lambda context: False)['light_motion_blur'])
        self.assertFalse(self.probe(unavailable=True)['light_motion_blur'])
        def raising(context):
            raise RuntimeError('panel unavailable')
        self.assertFalse(self.probe(raising)['light_motion_blur'])

    def test_target_versions_accept_actual_light_panel_context(self):
        def poll(context):
            return context.engine == 'CYCLES' and context.object.type == 'LIGHT'
        for version in ((5, 2, 5), (5, 3, 1)):
            with self.subTest(version=version):
                self.assertTrue(self.probe(poll, version=version)['light_motion_blur'])


if __name__ == '__main__':
    unittest.main()
