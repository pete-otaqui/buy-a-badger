"""Delete everything on the device filesystem. Run via `just wipe`.

`just push` copies files but never removes them, so a file you deleted locally
lingers on the badge and can keep being imported. This is the reset button.
"""

import os

KEEP = ("boot.py",)


def rm(path):
    try:
        entries = os.listdir(path)
    except OSError:
        os.remove(path)
        return
    for entry in entries:
        rm(path + "/" + entry if path != "/" else "/" + entry)
    if path != "/":
        os.rmdir(path)


for entry in os.listdir("/"):
    if entry in KEEP:
        continue
    print("removing", entry)
    rm("/" + entry)
print("done")
