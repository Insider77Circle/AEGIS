#!/usr/bin/env python3
"""AEGIS Ecosystem Registry validator (stdlib only).

Checks every profile in repo/ecosystem/profiles/ against the contract in
repo/ecosystem/schema/profile.schema.json, as implemented here:

  1. All required top-level and per-block fields are present.
  2. Every factual block carries provenance {source, as_of} with both
     fields non-empty.
  3. No factual field is blank: empty strings, empty arrays where a
     value is required, and nulls fail. The literal string
     "UNSPECIFIED" is valid everywhere a factual value is required.
  4. Fingerprint records each carry type/value/source/retrieved.
  5. ATT&CK technique IDs match the T####[.###] shape.
  6. AEGIS coverage component IDs are within C1-C9.

Usage: python3 tools/validate_registry.py [profiles_dir]
Exit code 0 = all profiles valid; 1 = failures (printed per profile).
"""
import json
import os
import re
import sys

UNSPEC = "UNSPECIFIED"
ATTACK_RE = re.compile(r"^T[0-9]{4}(\.[0-9]{3})?$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
COMPONENT_RE = re.compile(r"^C[1-9]$")

REQUIRED_TOP = ["profile_id", "name", "status", "identity", "versions",
                "architecture", "exposed_surface", "capabilities",
                "fingerprints", "aegis_coverage", "ecosystem"]
PROVENANCED_BLOCKS = ["identity", "versions", "architecture",
                      "exposed_surface", "aegis_coverage", "ecosystem"]


def is_blank(value):
    return value is None or (isinstance(value, str) and value.strip() == "") \
        or (isinstance(value, list) and len(value) == 0)


def check_provenance(block, path, errors):
    prov = block.get("provenance")
    if not isinstance(prov, dict):
        errors.append(f"{path}: missing provenance object")
        return
    if is_blank(prov.get("source")):
        errors.append(f"{path}.provenance.source: blank")
    as_of = prov.get("as_of")
    if is_blank(as_of) or not DATE_RE.match(str(as_of)):
        errors.append(f"{path}.provenance.as_of: missing or not YYYY-MM-DD")


def check_factual(value, path, errors, allow_empty_list=False):
    """A factual field must be a non-blank value or UNSPECIFIED."""
    if value is None:
        errors.append(f"{path}: null factual field")
    elif isinstance(value, str) and value.strip() == "":
        errors.append(f"{path}: blank factual field (use UNSPECIFIED)")
    elif isinstance(value, list) and not value and not allow_empty_list:
        errors.append(f"{path}: empty list where a value or UNSPECIFIED is required")


def validate_profile(prof, path):
    errors = []
    for field in REQUIRED_TOP:
        if field not in prof:
            errors.append(f"{path}: missing required field '{field}'")
    if errors:
        return errors
    if prof["status"] not in ("full", "watchlist"):
        errors.append(f"{path}: status must be 'full' or 'watchlist'")

    for block_name in PROVENANCED_BLOCKS:
        block = prof[block_name]
        if not isinstance(block, dict):
            errors.append(f"{path}.{block_name}: not an object")
            continue
        check_provenance(block, f"{path}.{block_name}", errors)

    ident = prof["identity"]
    for f in ("name", "upstream_repo", "license"):
        check_factual(ident.get(f), f"{path}.identity.{f}", errors)

    arch = prof["architecture"]
    for f in ("planner", "tools", "comms"):
        check_factual(arch.get(f), f"{path}.architecture.{f}", errors)

    surf = prof["exposed_surface"]
    for f in ("default_ports", "headers", "consoles"):
        check_factual(surf.get(f), f"{path}.exposed_surface.{f}", errors)
    ports = surf.get("default_ports")
    if isinstance(ports, list):
        for p in ports:
            if not isinstance(p, int) or not (1 <= p <= 65535):
                errors.append(f"{path}.exposed_surface.default_ports: invalid port {p!r}")

    check_factual(prof["versions"].get("tracked"),
                  f"{path}.versions.tracked", errors)

    caps = prof["capabilities"]
    if not isinstance(caps, list) or not caps:
        errors.append(f"{path}.capabilities: must be a non-empty list")
    else:
        for i, cap in enumerate(caps):
            cp = f"{path}.capabilities[{i}]"
            check_factual(cap.get("name"), f"{cp}.name", errors)
            check_provenance(cap, cp, errors)
            if is_blank(cap.get("mapping_note")):
                errors.append(f"{cp}.mapping_note: blank")
            for t in cap.get("attack_techniques", []):
                if not ATTACK_RE.match(str(t)):
                    errors.append(f"{cp}.attack_techniques: bad technique id {t!r}")
            if not cap.get("attack_techniques") and \
                    "UNMAPPED" not in str(cap.get("mapping_note", "")):
                errors.append(f"{cp}: unmapped capability must say UNMAPPED in mapping_note")

    for i, fp in enumerate(prof["fingerprints"]):
        fp_path = f"{path}.fingerprints[{i}]"
        for f in ("type", "value", "source", "retrieved"):
            if is_blank(fp.get(f)):
                errors.append(f"{fp_path}.{f}: blank")
        if fp.get("retrieved") and not DATE_RE.match(str(fp["retrieved"])):
            errors.append(f"{fp_path}.retrieved: not YYYY-MM-DD")

    cov = prof["aegis_coverage"]
    if cov.get("status") not in ("MAPPED-DESIGN-ONLY", "NONE", "TESTED-LAB", "TESTED-FIELD"):
        errors.append(f"{path}.aegis_coverage.status: invalid value {cov.get('status')!r}")
    for i, chk in enumerate(cov.get("checks", [])):
        if not COMPONENT_RE.match(str(chk.get("component", ""))):
            errors.append(f"{path}.aegis_coverage.checks[{i}]: component must be C1-C9")
    if is_blank(cov.get("notes")):
        errors.append(f"{path}.aegis_coverage.notes: blank")

    eco = prof["ecosystem"]
    for f in ("fork_census", "upstream_stars"):
        check_factual(eco.get(f), f"{path}.ecosystem.{f}", errors,
                      allow_empty_list=False)
    return errors


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_dir = os.path.join(here, "..", "repo", "ecosystem", "profiles")
    profiles_dir = sys.argv[1] if len(sys.argv) > 1 else default_dir
    files = sorted(f for f in os.listdir(profiles_dir) if f.endswith(".json"))
    if not files:
        print(f"No profiles found in {profiles_dir}")
        return 1
    total_errors = 0
    for fname in files:
        fpath = os.path.join(profiles_dir, fname)
        try:
            with open(fpath) as fh:
                prof = json.load(fh)
        except json.JSONDecodeError as exc:
            print(f"FAIL {fname}: invalid JSON: {exc}")
            total_errors += 1
            continue
        errors = validate_profile(prof, fname)
        if errors:
            total_errors += len(errors)
            print(f"FAIL {fname} ({len(errors)} problem(s))")
            for e in errors:
                print(f"  - {e}")
        else:
            n_fp = len(prof.get("fingerprints", []))
            print(f"PASS {fname}: status={prof['status']}, "
                  f"fingerprints={n_fp}, coverage={prof['aegis_coverage']['status']}")
    print(f"\n{len(files)} profiles checked, {total_errors} problem(s)")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
