#!/usr/bin/env python3
"""AIDL transaction codes plus method signatures, from the device's jars. Read-only.
Usage: python3 aidl_codes2.py JAR [JAR ...] [SUBSTRING ...]
Output: interface<TAB>method<TAB>code<TAB>signature<TAB>jar
Signature is the JVM descriptor of the interface method, e.g. (I)V.
"""
import sys
import struct
import zipfile


class Dex:
    def __init__(self, data):
        if data[:4] != b"dex\n":
            raise ValueError("not a dex file")
        self.d = data
        u4 = lambda off: struct.unpack_from("<I", data, off)[0]
        self.stroff = u4(60)
        self.typeoff = u4(68)
        self.protooff = u4(76)
        self.fieldoff = u4(84)
        self.methodoff = u4(92)
        self.nclass, self.classoff = u4(96), u4(100)
        self.nmethod = u4(88)

    def uleb(self, off):
        result = shift = 0
        while True:
            b = self.d[off]
            off += 1
            result |= (b & 0x7F) << shift
            shift += 7
            if not b & 0x80:
                return result, off

    def string(self, idx):
        off = struct.unpack_from("<I", self.d, self.stroff + 4 * idx)[0]
        _, p = self.uleb(off)
        end = self.d.index(b"\0", p)
        return self.d[p:end].decode("utf-8", "replace")

    def type_desc(self, tidx):
        sidx = struct.unpack_from("<I", self.d, self.typeoff + 4 * tidx)[0]
        return self.string(sidx)

    def proto_sig(self, pidx):
        """(params)return from a proto_id_item (shorty, return type, params offset)."""
        _shorty, ret, params_off = struct.unpack_from("<III", self.d, self.protooff + 12 * pidx)
        params = []
        if params_off:
            n = struct.unpack_from("<I", self.d, params_off)[0]
            for i in range(n):
                t = struct.unpack_from("<H", self.d, params_off + 4 + 2 * i)[0]
                params.append(self.type_desc(t))
        return "(" + "".join(params) + ")" + self.type_desc(ret)

    def method_index(self):
        """(class descriptor, method name) -> list of signatures, for this dex."""
        idx = {}
        for i in range(self.nmethod):
            cls, proto, name = struct.unpack_from("<HHI", self.d, self.methodoff + 8 * i)
            key = (self.type_desc(cls), self.string(name))
            idx.setdefault(key, []).append(self.proto_sig(proto))
        return idx

    def value(self, off):
        b = self.d[off]
        off += 1
        arg, vtype = b >> 5, b & 0x1F
        if vtype in (0x1E, 0x1F):
            return None, off
        if vtype == 0x1C:
            n, off = self.uleb(off)
            items = []
            for _ in range(n):
                v, off = self.value(off)
                items.append(v)
            return items, off
        if vtype == 0x1D:
            _, off = self.uleb(off)
            n, off = self.uleb(off)
            for _ in range(n):
                _, off = self.uleb(off)
                _, off = self.value(off)
            return None, off
        size = arg + 1
        raw = self.d[off:off + size]
        off += size
        if vtype == 0x04:
            return int.from_bytes(raw, "little", signed=True), off
        return raw, off

    def stub_codes(self):
        """Yield (stub descriptor, method name, code) for TRANSACTION_* constants."""
        for i in range(self.nclass):
            cidx, _acc, _sup, _ifs, _src, _ann, cdata, sval = struct.unpack_from(
                "<8I", self.d, self.classoff + 32 * i)
            desc = self.type_desc(cidx)
            if not desc.endswith("$Stub;") or cdata == 0:
                continue
            p = cdata
            nsf, p = self.uleb(p)
            _, p = self.uleb(p)
            _, p = self.uleb(p)
            _, p = self.uleb(p)
            static_idx = []
            fidx = 0
            for _ in range(nsf):
                diff, p = self.uleb(p)
                _, p = self.uleb(p)
                fidx += diff
                static_idx.append(fidx)
            values = []
            if sval:
                n, q = self.uleb(sval)
                for _ in range(n):
                    v, q = self.value(q)
                    values.append(v)
            for k, fi in enumerate(static_idx):
                if k >= len(values):
                    break
                _cls, _typ, name_idx = struct.unpack_from("<HHI", self.d, self.fieldoff + 8 * fi)
                name = self.string(name_idx)
                if name.startswith("TRANSACTION_") and isinstance(values[k], int):
                    yield desc, name[len("TRANSACTION_"):], values[k]


def main():
    args = sys.argv[1:]
    jars = [a for a in args if a.endswith(".jar")]
    filters = [a for a in args if not a.endswith(".jar")]
    if not jars:
        sys.exit(__doc__)
    for jar in jars:
        jar_name = jar.rsplit("/", 1)[-1]
        dexes = []
        with zipfile.ZipFile(jar) as z:
            for entry in sorted(z.namelist()):
                if entry.startswith("classes") and entry.endswith(".dex"):
                    dexes.append(Dex(z.read(entry)))
        # Interface methods may sit in a different dex than the Stub, so index all of them.
        sigs = {}
        for dex in dexes:
            for key, val in dex.method_index().items():
                sigs.setdefault(key, []).extend(val)
        for dex in dexes:
            for stub, method, code in dex.stub_codes():
                iface_desc = stub[:-len("$Stub;")] + ";"
                iface = iface_desc[1:-1].replace("/", ".")
                if filters and not any(f in iface for f in filters):
                    continue
                found = sigs.get((iface_desc, method), [])
                sig = " | ".join(sorted(set(found))) if found else "?"
                print(f"{iface}\t{method}\t{code}\t{sig}\t{jar_name}")


if __name__ == "__main__":
    main()
