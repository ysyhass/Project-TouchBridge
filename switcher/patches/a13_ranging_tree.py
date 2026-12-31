"""Let system (uid 1000) add android.permission.RANGING under a permission tree another uid owns (Android 13, oneos-oneui51).

Samsung's PermissionController needs android.permission.RANGING. The platform's
PermissionRegistry.enforcePermissionTree() refuses system's addPermission() when a tree covers the name and
its owner is another uid ("Calling uid 1000 is not allowed to add to or remove from the permission tree"),
which kills system_server at boot. This patch makes that one branch return the tree for a system caller
(uid 1000). Every other caller keeps the SecurityException. Companion of a13_ranging_permission.py, which
runs first and calls addPermission for RANGING.

Anchors are checked and the patcher exits non-zero if any is missing or not unique (fail closed).

Usage: a13_ranging_tree.py <smali root dir>
Prints the smali_* directory it changed. Exits non-zero on any mismatch.
"""
import os
import sys

OLD = ('    if-ne p1, v0, :cond_13\n\n'
       '    return-object p0\n\n'
       '    .line 505\n'
       '    :cond_13\n')
NEW = ('    if-ne p1, v0, :cond_mismatch\n\n'
       '    return-object p0\n\n'
       '    :cond_mismatch\n'
       '    # OneOS: system (uid 1000) may add a RANGING permission under a tree another uid owns (Samsung\'s PermissionController).\n'
       '    if-eqz p0, :cond_13\n'
       '    const/16 v0, 0x3e8\n'
       '    if-ne p2, v0, :cond_13\n'
       '    return-object p0\n\n'
       '    .line 505\n'
       '    :cond_13\n')
REL = os.path.join('com', 'android', 'server', 'pm', 'permission', 'Permission.smali')
MARK = 'cond_mismatch'


def find_file(root):
    hits = []
    for dirpath, _, names in os.walk(root):
        if 'Permission.smali' in names and os.path.join(dirpath, 'Permission.smali').endswith(REL):
            hits.append(os.path.join(dirpath, 'Permission.smali'))
    if len(hits) != 1:
        sys.exit('expected one %s, found %d' % (REL, len(hits)))
    return hits[0]


def main(root):
    path = find_file(root)
    with open(path, encoding='utf-8') as f:
        text = f.read()
    if MARK in text:
        sys.exit('%s: already patched (%s present)' % (path, MARK))
    n = text.count(OLD)
    if n != 1:
        sys.exit('%s: enforcePermissionTree branch found %d times, expected once' % (path, n))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text.replace(OLD, NEW))
    print('%s: system may add RANGING under a foreign tree' % os.path.relpath(path, root), file=sys.stderr)
    print(os.path.relpath(path, root).split(os.sep)[0])


if __name__ == '__main__':
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit('usage: a13_ranging_tree.py <smali root dir>')
    main(sys.argv[1])
