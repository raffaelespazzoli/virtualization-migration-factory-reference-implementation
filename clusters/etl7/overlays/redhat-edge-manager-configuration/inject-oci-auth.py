#!/usr/bin/env python3
"""Inject ociAuth into a FlightCTL OCI Repository YAML from a dockerconfigjson file."""
import base64
import json
import pathlib
import sys


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(
            f"usage: {sys.argv[0]} <dockerconfigjson> <registry-host> <repository-yaml>"
        )
    dockerconfig_path, registry_host, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    cfg = json.loads(pathlib.Path(dockerconfig_path).read_text())
    auths = cfg.get("auths") or {}

    entry = (
        auths.get(registry_host)
        or auths.get(f"https://{registry_host}")
        or auths.get(f"https://{registry_host}/")
    )
    if not entry:
        for key, value in auths.items():
            if registry_host in key:
                entry = value
                break
    if not entry:
        raise SystemExit(
            f"no auth entry for {registry_host} in dockerconfigjson; keys={list(auths)}"
        )

    user = entry.get("username")
    password = entry.get("password")
    if (not user or not password) and entry.get("auth"):
        raw = base64.b64decode(entry["auth"]).decode("utf-8")
        user, password = raw.split(":", 1)
    if not user or not password:
        raise SystemExit(f"could not derive username/password for {registry_host}")

    text = pathlib.Path(out_path).read_text()
    if "ociAuth:" in text:
        raise SystemExit(
            "repository-registry.yaml must not contain ociAuth; Job injects it"
        )
    if not text.endswith("\n"):
        text += "\n"
    text += (
        "  ociAuth:\n"
        "    authType: docker\n"
        f'    username: "{esc(user)}"\n'
        f'    password: "{esc(password)}"\n'
    )
    pathlib.Path(out_path).write_text(text)
    print(f"ociAuth injected for user={user!r} (password redacted)")


if __name__ == "__main__":
    main()
