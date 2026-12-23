"""Rebind selected substrate pairs on an exported SSE static. No global material state."""
from pathlib import Path
import re
import struct

SHARED = 'Gideon'


def policy(namespace, surfaces):
    if (not re.fullmatch(r'[a-z][a-z0-9-]{0,31}', namespace)
            or namespace.capitalize() == SHARED):
        raise ValueError('Expected a distinct lower-case site namespace')
    if isinstance(surfaces, str):
        raise ValueError('Supply an iterable of substrate names')
    keys = tuple(surfaces)
    if not keys or len(set(keys)) != len(keys) or any(
            not re.fullmatch(r'[a-z][a-z0-9_]{0,63}', k) or k.endswith('_n') for k in keys):
        raise ValueError('Expected distinct substrate stems')
    return namespace.capitalize(), frozenset(keys)


def pair(folder, stem):
    return [f'textures/Argonia/{folder}/{stem}{suffix}' for suffix in ('.dds','_n.dds')]


def _patch(n, folder, keys):
    """Rewrite only canonical nine-slot texture blocks and their block lengths.

    The shared SSE writer has a Latin-1 string table followed by zero groups.
    Validate that layout against the project's parsed block sizes before use.
    """
    if (n.version,n.user,n.bsver,n.types[0]) != (0x14020007,12,100,'BSFadeNode'):
        raise ValueError('Expected an SSE writer static')
    first = n.offsets[0]
    count = len(n.sizes)
    table = first - 12 - sum(4+len(s) for s in n.strings) - 4*count
    if (table < 0 or n.u32(first-4) or n.u32(table+4*count) != len(n.strings)
            or struct.unpack_from(f'<{count}I',n.b,table) != tuple(n.sizes)):
        raise ValueError('Unsupported NIF size table')
    head = bytearray(n.b[:first])
    blocks = []
    for i,(typ,pos,size) in enumerate(zip(n.types,n.offsets,n.sizes,strict=True)):
        block = n.b[pos:pos+size]
        if len(block)!=size:
            raise ValueError('Truncated block')
        if typ=='BSShaderTextureSet':
            if n.u32(pos)!=9:
                raise ValueError('Unexpected texture slot count')
            length = n.u32(pos+4)
            diffuse = block[8:8+length].decode('ascii')
            stem = Path(diffuse.replace('\\','/')).stem
            def encode(dirname):
                slots = [k.replace('/','\\').encode('ascii') for k in pair(dirname,stem)]
                return struct.pack('<I',9)+b''.join(struct.pack('<I',len(s))+s for s in slots)+bytes(28)
            if block!=encode(SHARED):
                raise ValueError('Expected an unmodified diffuse/normal pair')
            if stem in keys:
                block = encode(folder)
                struct.pack_into('<I',head,table+4*i,len(block))
        blocks.append(block)
    return bytes(head)+b''.join(blocks)+n.b[n.offsets[-1]+n.sizes[-1]:]


def bind(source, namespace, surfaces):
    """Return a copy with local texture paths. Validate stock inputs before changing slots."""
    import finish
    import packcheck
    import sse_readback
    from tools.navmesh.nif import Nif, collision
    if not __debug__:
        raise RuntimeError('Enable SE readback assertions')
    folder, keys = policy(namespace,surfaces)
    path = Path(source)
    raw = path.read_bytes()
    packcheck.decode(path)
    original = Nif(raw)
    updated = _patch(original,folder,keys)
    rebound = Nif(updated)
    if original.types!=rebound.types or original.strings!=rebound.strings:
        raise ValueError('Changed object inventory')
    for i,t in enumerate(original.types):
        if t!='BSShaderTextureSet':
            a,b = original.offsets[i],rebound.offsets[i]
            if raw[a:a+original.sizes[i]]!=updated[b:b+rebound.sizes[i]]:
                raise ValueError('Changed non-texture block '+t)
    before = list(sse_readback.shapes(raw))
    after = list(sse_readback.shapes(updated))
    for a,b in zip(before,after,strict=True):
        stem = finish.substrate(a['mat'])
        if (a['paths'] != pair(SHARED,stem)
                or b['paths'] != pair(folder if stem in keys else SHARED,stem)):
            raise ValueError('Unexpected material binding')
        if any(a[k]!=b[k] for k in ('mat','painted','vertices','tris','geometryBytes')):
            raise ValueError('Changed geometry')
    x,y = collision(raw),collision(updated)
    if (x.skipped or y.skipped or list(x.layers)!=list(y.layers)
            or x.tris.tobytes()!=y.tris.tobytes()):
        raise ValueError('Changed collision')
    return updated


def stage(meshes, namespace, surfaces, palette, shared, destination):
    """Build a fresh Data overlay from stock NIFs and two directories of checked DDS pairs.

    The caller selects only meshes that use this palette and resolves any placement
    names separately. Identically named borrowed maps must be byte-identical.
    """
    from tempfile import TemporaryDirectory
    from hashlib import sha256
    import sse_readback
    folder, keys = policy(namespace, surfaces)
    palette, shared, out = Path(palette),Path(shared),Path(destination)
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    def digest(p):
        return sha256(p.read_bytes()).hexdigest()
    names, bindings = set(), {}
    with TemporaryDirectory(dir=out.parent) as tmp:
        data = Path(tmp)/'Data'
        root = data/'meshes/Argonia'/folder
        root.mkdir(parents=True)
        for source in map(Path,meshes):
            name = source.name
            if not re.fullmatch(r'[a-zA-Z0-9_-]+\.nif',name) or name.casefold() in names:
                raise ValueError('Invalid or repeated mesh name')
            names.add(name.casefold())
            file = root/name
            file.write_bytes(bind(source,namespace,keys))
            for shape in sse_readback.shapes(file.read_bytes()):
                for path in shape['paths']:
                    if path in bindings:
                        continue
                    leaf = Path(path).name
                    src = palette/leaf
                    local = Path(path).parent.name==folder
                    dst = data/path if local else shared/leaf
                    if local:
                        dst.parent.mkdir(parents=True,exist_ok=True)
                        with dst.open('xb') as stream:
                            stream.write(src.read_bytes())
                    if digest(src)!=digest(dst):
                        raise ValueError('Conflicting shared texture '+path)
                    meta = sse_readback.texture(dst)
                    if path==shape['paths'][1] and meta['codec']!='DXT5':
                        raise ValueError('Expected BC3 normal and mask')
                    bindings[path] = dict(sha256=digest(dst),local=local,codec=meta['codec'],
                                          bytes=sum(meta['mipBytes']))
        if {path for path,b in bindings.items() if b['local']}!={p for k in keys for p in pair(folder,k)}:
            raise ValueError('Unreferenced local pair')
        data.rename(out)
    return bindings
