# 0003 — No wifi; badges are personalised on the laptop

**Status:** accepted

## Context

The badge could join a network at startup and download its text from a URL.
That put a wifi password in plain text on every badge, readable by anyone with
a USB cable, and could delay startup by 15 seconds. Sync, the only feature that
used the connection, was switched off.

## Decision

The firmware has no networking. `tools/provision.py` looks up a GitHub username
on the laptop, builds a complete copy of `firmware/` for that person, and
installs it over USB. The username is the only input: no personal data is
committed, and settings shared by every badge live in `badger/config.py`.

## Consequences

- No credentials on any badge.
- Stats are a snapshot from the day the badge was made. Updating them means
  plugging it in and running `just provision` again.
- Provisioning wipes the Pico first, which also clears the password from badges
  made before this change.
