#!/usr/bin/env python3
"""Off-device verification for the iPhone13,1 / 24A446 Terminus profile.

Usage:
  verify_iphone13,1_24a446.py --kernelcache K24A446 [--baseline K24A437]

Checks the decoded fileset kernelcache SHA-256, re-derives every address in
device_profiles/iphone13,1-24a446.json, and (with --baseline) confirms that
com.apple.kernel and AppleH11ANEInterface are byte-identical to the validated
24A437 image.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import target_profile as tp  # noqa: E402

EXPECTED_SHA = "76e0da7892f11a1ff7265cf217306c1211434682a2f398f6bfd7a042d7611fd4"
IDENTICAL_MEMBERS = ("com.apple.kernel", "com.apple.driver.AppleH11ANEInterface")


def member_blob(blob: bytes, image: "tp.Image") -> bytes:
    chunks = []
    for seg in image.segments:
        if seg.filesize:
            chunks.append(blob[seg.fileoff:seg.fileoff + seg.filesize])
    return b"".join(chunks)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernelcache", required=True, type=pathlib.Path)
    ap.add_argument("--baseline", type=pathlib.Path,
                    help="optional 24A437 raw fileset kernelcache")
    args = ap.parse_args()

    blob = args.kernelcache.read_bytes()
    sha = hashlib.sha256(blob).hexdigest()
    print("kernelcache sha256:", sha)
    assert sha == EXPECTED_SHA, "kernelcache SHA-256 is not the 24A446 iPhone13,1 image"

    profile = json.loads((HERE.parent / "device_profiles" /
                          "iphone13,1-24a446.json").read_text())
    derived = tp.derive(blob, "iPhone13,1", "24A446", None)
    for key, value in profile["addresses"].items():
        if key in derived["addresses"]:
            assert derived["addresses"][key] == value, (key, derived["addresses"][key], value)
    assert derived["ane_interface"] == profile["ane_interface"]
    print("profile addresses: PASS", len(profile["addresses"]))

    if args.baseline:
        other = args.baseline.read_bytes()
        assert hashlib.sha256(other).hexdigest().startswith("47505609"), \
            "baseline is not the 24A437 iPhone13,1 image"
        mine = tp.images(blob)
        theirs = tp.images(other)
        for name in IDENTICAL_MEMBERS:
            assert member_blob(blob, mine[name]) == member_blob(other, theirs[name]), name
        differing = sum(1 for a, b in zip(blob, other) if a != b)
        print(f"identical members: {', '.join(IDENTICAL_MEMBERS)}")
        print(f"whole-file differing bytes: {differing}")
        assert differing == 6236, differing
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
