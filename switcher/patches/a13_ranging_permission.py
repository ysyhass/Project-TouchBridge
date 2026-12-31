"""Define android.permission.RANGING on Android 13 (oneos-oneui51).

Samsung's PermissionController asks for android.permission.RANGING, which
Samsung's framework defines and AOSP's platform (the GSI the guest runs) does
not. The guest's runtime-permission dialogs crash without it. This patch adds
one normal-protection platform permission to the registry, once, at the start
of PermissionManagerServiceImpl.onSystemReady(), and only when no permission of
that name is already registered. Nothing is re-signed; the APK is untouched.

Anchors are checked and the patcher exits non-zero if any is missing or not
unique (fail closed): the onSystemReady header and its .locals line, the first
instruction of its body, and the getPermissionTEMP and addPermission
signatures it calls. The name must not already appear in the file.

Usage: a13_ranging_permission.py <smali root dir>
Prints the smali_* directory it changed. Exits non-zero on any mismatch.
"""
import os
import re
import sys

CLS = "Lcom/android/server/pm/permission/PermissionManagerServiceImpl;"
PERM = "Lcom/android/server/pm/permission/Permission;"
PINFO = "Landroid/content/pm/PermissionInfo;"
NAME = "android.permission.RANGING"
HEADER = ".method public onSystemReady()V"
FIRST = "const-class v0, Lcom/android/server/policy/PermissionPolicyInternal;"
LOCALS = re.compile(r"^    \.(locals|registers) (\d+)$")
GET_DEF = f".method public getPermissionTEMP(Ljava/lang/String;){PERM}"
ADD_DEF = f".method public addPermission({PINFO}Z)Z"
DONE = ":oneos_ranging_done"

BLOCK = [
    "    # OneOS (Android 13): android.permission.RANGING is not defined by the platform, and",
    "    # Samsung's PermissionController asks for it (its runtime dialogs crash without it).",
    "    # Define it once as a normal platform permission, if nothing registered it yet",
    "    # (patches/a13_ranging_permission.py). Nothing else is changed.",
    "",
    f'    const-string v0, "{NAME}"',
    "",
    f"    invoke-virtual {{p0, v0}}, {CLS}->getPermissionTEMP(Ljava/lang/String;){PERM}",
    "",
    "    move-result-object v1",
    "",
    f"    if-nez v1, {DONE}",
    "",
    f"    new-instance v1, {PINFO}",
    "",
    f"    invoke-direct {{v1}}, {PINFO}-><init>()V",
    "",
    f"    iput-object v0, v1, {PINFO}->name:Ljava/lang/String;",
    "",
    '    const-string v2, "android"',
    "",
    f"    iput-object v2, v1, {PINFO}->packageName:Ljava/lang/String;",
    "",
    "    const/4 v2, 0x0",
    "",
    f"    iput v2, v1, {PINFO}->protectionLevel:I",
    "",
    "    # addPermission refuses a permission with no label (SecurityException); v2 holds the",
    "    # boolean argument, so the label goes in v3.",
    '    const-string v3, "Ranging"',
    "",
    f"    iput-object v3, v1, {PINFO}->nonLocalizedLabel:Ljava/lang/CharSequence;",
    "",
    # OneOS: build the permission and register it directly. addPermission checks permission trees, and
    # no tree covers this name, so the platform refuses it. The registry takes the permission as it is.
    "    new-instance v2, Lcom/android/server/pm/permission/Permission;",
    "",
    "    const/4 v3, 0x0",
    "",
    "    invoke-direct {v2, v1, v3}, Lcom/android/server/pm/permission/Permission;-><init>(Landroid/content/pm/PermissionInfo;I)V",
    "",
    "    iget-object v3, p0, Lcom/android/server/pm/permission/PermissionManagerServiceImpl;->mRegistry:Lcom/android/server/pm/permission/PermissionRegistry;",
    "",
    "    invoke-virtual {v3, v2}, Lcom/android/server/pm/permission/PermissionRegistry;->addPermission(Lcom/android/server/pm/permission/Permission;)V",
    "",
    f"    {DONE}",
    "",
]


def find_file(root):
    hits = []
    for dirpath, _, names in os.walk(root):
        for n in names:
            if n == "PermissionManagerServiceImpl.smali":
                hits.append(os.path.join(dirpath, n))
    if len(hits) != 1:
        sys.exit(f"expected one PermissionManagerServiceImpl.smali, found {len(hits)}")
    return hits[0]


def main(root):
    path = find_file(root)
    with open(path) as f:
        text = f.read()
    lines = text.split("\n")
    if NAME in text:
        sys.exit(f"{path}: {NAME} already present, already patched or unexpected build")
    for sig in (GET_DEF, ADD_DEF):
        n = sum(1 for l in lines if l == sig)
        if n != 1:
            sys.exit(f"{path}: {sig} found {n} times, expected once")
    heads = [i for i, l in enumerate(lines) if l == HEADER]
    if len(heads) != 1:
        sys.exit(f"{path}: {HEADER} found {len(heads)} times, expected once")
    i = heads[0]
    end = next((k for k in range(i + 1, len(lines)) if lines[k] == ".end method"), None)
    if end is None:
        sys.exit(f"{path}: onSystemReady has no .end method")
    m = LOCALS.match(lines[i + 1])
    if not m:
        sys.exit(f"{path}: unexpected onSystemReady header (line {lines[i + 1]!r})")
    # .locals N: N usable registers. .registers N (baksmali): N includes p0 (this), so N - 1 usable.
    usable = int(m.group(2)) if m.group(1) == "locals" else int(m.group(2)) - 1
    if usable < 3:
        sys.exit(f"{path}: unexpected onSystemReady header (line {lines[i + 1]!r})")
    if sum(1 for l in lines[i:end] if l.strip() == FIRST) != 1:
        sys.exit(f"{path}: onSystemReady first body instruction not found exactly once")
    if sum(1 for l in lines if l.strip() == DONE) != 0:
        sys.exit(f"{path}: label {DONE} already used")
    lines[i + 2:i + 2] = BLOCK
    with open(path, "w") as f:
        f.write("\n".join(lines))
    print(f"{os.path.relpath(path, root)}: RANGING defined at the start of onSystemReady",
          file=sys.stderr)
    print(os.path.relpath(path, root).split(os.sep)[0])


if __name__ == "__main__":
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit("usage: a13_ranging_permission.py <smali root dir>")
    main(sys.argv[1])
