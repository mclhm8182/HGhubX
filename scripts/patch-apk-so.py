#!/usr/bin/env python3
"""Patch the Tauri IPC bootstrap inside libhghubx_lib.so *inside the APK*."""
import sys, zipfile, os
OLD = b"          ...options,\n          customProtocolIpcBlocked: customProtocolIpcFailed"
_BODY = b"          customProtocolIpcBlocked: customProtocolIpcFailed"
NEW = _BODY + b" " * (len(OLD) - len(_BODY))
assert len(OLD) == len(NEW)
for apk in sys.argv[1:]:
    if not os.path.exists(apk): continue
    tmp = apk + '.patched'
    total = 0
    with zipfile.ZipFile(apk) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith('libhghubx_lib.so'):
                n = data.count(OLD)
                if n:
                    data = data.replace(OLD, NEW)
                    total += n
                    print(f'[apk-so] patched {item.filename} ({n})')
            zout.writestr(item, data)
    os.replace(tmp, apk)
    print(f'[apk-so] {apk}: total {total}')
    if total == 0:
        print('[apk-so] WARNING: nothing patched')
