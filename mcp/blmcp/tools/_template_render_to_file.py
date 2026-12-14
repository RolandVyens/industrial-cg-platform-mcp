# SPDX-FileCopyrightText: 2026 Industrial CG Platform Contributors
# SPDX-License-Identifier: GPL-3.0-or-later

"""Render ownership outlives the RPC connection and its deferred checker."""

__all__ = ()


def _render_to_file(filename, overrides):
    import os
    import uuid
    import bpy

    namespace = bpy.app.driver_namespace
    key = '_icp_mcp_render_output'
    if key in namespace or bpy.app.is_job_running('RENDER'):
        return {'status': 'error', 'message': 'A render is already running'}
    name = os.path.basename(filename)
    if not name or name in ('.', '..'):
        return {'status': 'error', 'message': 'An output filename is required'}
    directory = os.path.join(bpy.app.tempdir, 'blender_mcp', uuid.uuid4().hex)
    os.makedirs(directory, exist_ok=False)
    scene = bpy.context.scene
    rd = scene.render
    output = os.path.join(directory, name)
    state = {'done': False, 'complete': False, 'cancelled': False, 'result': None}
    owned = []
    namespace[key] = state

    def completed(render_scene, *_args):
        if render_scene == scene:
            state['complete'] = True

    def cancelled(render_scene, *_args):
        if render_scene == scene:
            state['cancelled'] = True

    def finish(error=None):
        if state['done']:
            return state['result']
        state['done'] = True
        try:
            # frame_path() adds animation frame digits; write_still does not.
            # Let Blender resolve extensions/views and consume this job's unique directory.
            products = sorted(os.path.join(directory, name) for name in os.listdir(directory)
                              if os.path.isfile(os.path.join(directory, name)) and
                              os.path.getsize(os.path.join(directory, name)) > 0)
            if error or state['cancelled'] or not state['complete']:
                result = {'status': 'error', 'message': error or 'Render canceled or did not complete'}
            elif not products:
                result = {'status': 'error', 'message': 'Render completed but output file was not created'}
            else:
                result = {'status': 'ok', 'filepath': output if output in products else products[0],
                          'filepaths': products}
        except Exception as ex:
            result = {'status': 'error', 'message': str(ex)}
        finally:
            # Do not overwrite edits made by the user while the render was running.
            for obj, attr, previous, assigned in reversed(owned):
                try:
                    if getattr(obj, attr) == assigned:
                        setattr(obj, attr, previous)
                except Exception as ex:
                    result = {'status': 'error', 'message': 'Could not restore render settings: ' + str(ex)}
            for handlers, callback in ((bpy.app.handlers.render_complete, completed),
                                       (bpy.app.handlers.render_cancel, cancelled)):
                if callback in handlers:
                    handlers.remove(callback)
            if namespace.get(key) is state:
                namespace.pop(key)
        state['result'] = result
        return result

    def check():
        if state['done']:
            return state['result']
        if bpy.app.is_job_running('RENDER'):
            return None
        return finish()

    def cleanup_tick():
        # This Blender timer remains registered when the bridge drops its checker.
        return 0.1 if check() is None else None

    try:
        for obj, attributes in [(rd, {'filepath': output}), *overrides]:
            for attr, value in attributes.items():
                previous = getattr(obj, attr)
                owned.append((obj, attr, previous, value))
                setattr(obj, attr, value)
        bpy.app.handlers.render_complete.append(completed)
        bpy.app.handlers.render_cancel.append(cancelled)
        deferred = not bpy.app.background
        if deferred:
            bpy.app.timers.register(cleanup_tick, first_interval=0.1)
        outcome = bpy.ops.render.render(*(('INVOKE_DEFAULT',) if deferred else ()), write_still=True)
        if 'CANCELLED' in outcome or not outcome.intersection({'FINISHED', 'RUNNING_MODAL'}):
            return finish('Render was not started')
        if not deferred or 'FINISHED' in outcome:
            state['complete'] = True
            return finish()
        return check
    except Exception as ex:
        return finish(str(ex))
