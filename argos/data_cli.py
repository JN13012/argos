"""Local inventory and simulation commands."""

import argparse
import json
import sys
from pathlib import Path
from uuid import UUID

from argos.backend.attack.web.report_files import decode_json_object
from argos.backend.core.lifecycle.inventory import inspect
from argos.backend.core.lifecycle.policy import (
    Authority,
    instant,
    simulate,
    verify_plan,
)
from argos.backend.lifecycle import read_file, read_inventory
from argos.data_paths import data_home

_MAX_INPUT = 8 * 1024**2


def add_commands(commands: argparse._SubParsersAction) -> None:
    for action in ("inventory", "simulate"):
        parser = commands.add_parser(action, help=f"Read-only lifecycle {action}")
        parser.set_defaults(action=f"data_{action}")
        parser.add_argument(
            "--root", type=Path, help="Explicit private root (default: Argos data home)"
        )
        parser.add_argument(
            "--db",
            type=Path,
            action="append",
            default=[],
            help="Database relative to the authorized root",
        )
        parser.add_argument(
            "--journal",
            type=Path,
            action="append",
            default=[],
            help="Operator journal relative to the authorized root",
        )
        parser.add_argument(
            "--artifact",
            type=Path,
            action="append",
            default=[],
            help="Versioned JSON artifact relative to the authorized root",
        )
        parser.add_argument(
            "--mission-id", type=UUID, help="Restrict the projection to this mission"
        )
        if action == "simulate":
            parser.add_argument(
                "--as-of", required=True, help="Timezone-aware reference instant"
            )
            parser.add_argument(
                "--policy-stdin",
                action="store_true",
                help="Read operator metadata JSON from stdin",
            )
    verify = commands.add_parser(
        "verify-plan", help="Check the fingerprint of a simulation on stdin"
    )
    verify.set_defaults(action="data_verify_plan")


def _stdin(limit: int | None = None) -> dict:
    content = (
        sys.stdin.buffer.read() if limit is None else sys.stdin.buffer.read(limit + 1)
    )
    if limit is not None and len(content) > limit:
        raise ValueError("input_limit")
    return decode_json_object(content)


def execute(args: argparse.Namespace) -> int:
    try:
        if args.action == "data_verify_plan":
            valid = verify_plan(_stdin())
            print(json.dumps({"valid": valid}))
            return int(not valid)
        root = args.root.expanduser().absolute() if args.root else data_home()
        selected = tuple(args.db + args.journal)
        if args.mission_id and not selected and not args.artifact:
            if args.root:
                raise ValueError("a_scoped_explicit_root_requires_source")
            selected = (Path("missions/missions.sqlite3"),)
        snapshot = inspect(
            root,
            read_inventory,
            selected=selected,
            artifacts=tuple(args.artifact),
            mission=args.mission_id,
            data_layout=args.root is None,
            memory_default=args.root is None,
            file_reader=read_file,
        )
        if args.action == "data_inventory":
            value = snapshot.document()
        else:
            authority = (
                Authority.parse(_stdin(_MAX_INPUT))
                if args.policy_stdin
                else Authority()
            )
            value = simulate(snapshot, instant(args.as_of), authority)
        print(json.dumps(value, ensure_ascii=True, sort_keys=True, allow_nan=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        print(
            "Error: lifecycle source or input unavailable, invalid or unsafe",
            file=sys.stderr,
        )
        return 1
