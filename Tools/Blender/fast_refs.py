"""Short-lived index for Blender's stock glTF accessor & buffer-view references.

After scene creation, surround only bpy.ops.export_scene.gltf(...) with
'with fast_refs():'. The installed add-on and all stored data remain unchanged.
"""
from contextlib import contextmanager


@contextmanager
def fast_refs(module=None):
    lookup = '_GlTF2Exporter__childOfRootPropertyTypeLookup'
    method = '_GlTF2Exporter__to_reference'
    try:
        if module is None:
            from io_scene_gltf2.blender.exp import exporter as module
        exporter = module.GlTF2Exporter
        original = getattr(exporter, method)
        types = (module.gltf2_io.Accessor, module.gltf2_io.BufferView)
    except (AttributeError, ImportError):
        yield {}
        return
    # The original uses "obj in list" then list.index. Identity is equivalent
    # precisely for these stock types, whose equality & hashing are inherited.
    if any(t.__eq__ is not object.__eq__ or t.__hash__ is not object.__hash__ for t in types):
        yield {}
        return
    tables = {}
    stats = {'calls': 0, 'hits': 0}

    def ref(self, property):
        cls = type(property)
        if cls not in types or not hasattr(self, lookup):
            return original(self, property)
        target = getattr(self, lookup)[cls]
        entry = tables.get(id(target))
        if entry is None:
            if target:
                raise RuntimeError('glTF index must start with empty accessor and buffer-view lists')
            entry = tables[id(target)] = (target, {})
        index = entry[1]
        if len(index) != len(target):
            raise RuntimeError('glTF root array modified externally')
        stats['calls'] += 1
        pos = index.get(property)
        if pos is None:
            pos = len(target)
            target.append(property)
            index[property] = pos
        else:
            stats['hits'] += 1
        return pos

    setattr(exporter, method, ref)
    try:
        yield stats
        for target, index in tables.values():
            if len(target) != len(index) or any(target[i] is not obj for obj, i in index.items()):
                raise RuntimeError('glTF identity or insertion order changed')
        stats['unique'] = sum(len(t) for t, _ in tables.values())
    finally:
        setattr(exporter, method, original)
        tables.clear()
