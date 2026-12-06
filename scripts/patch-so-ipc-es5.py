#!/usr/bin/env python3
"""Patch the Tauri IPC bootstrap string embedded in libhghubx_lib.so.

Tauri injects an inline IPC script from a Rust string constant. It uses object
spread `{ ...options, customProtocolIpcBlocked }` which Chrome 52 (Android 7.1's
WebView) cannot parse, so __TAURI_INTERNALS__.postMessage is never defined.
Replace with an ES5 object literal of the SAME BYTE LENGTH (trailing spaces).
"""
import sys, os

OLD = b"          ...options,\n          customProtocolIpcBlocked: customProtocolIpcFailed"
# Remove object spread; pad with spaces to keep byte length identical.
_BODY = b"          customProtocolIpcBlocked: customProtocolIpcFailed"
NEW = _BODY + b" " * (len(OLD) - len(_BODY))
assert len(OLD) == len(NEW)
assert b"..." not in NEW


patched = 0
for path in sys.argv[1:]:
    if not os.path.exists(path): continue
    data = open(path, 'rb').read()
    n = data.count(OLD)
    if n == 0: continue
    data = data.replace(OLD, NEW)
    open(path, 'wb').write(data)
    print(f'[so-ipc] patched {path} ({n} occurrence(s))')
    patched += n
print(f'[so-ipc] total {patched} patched')
