"""Explicit local capture, verification and isolated restore commands."""

import argparse
import json
import sqlite3
import sys
import zlib
from pathlib import Path
from uuid import UUID

from argos.backend.attack.web.report_files import decode_json_object
from argos.backend.core.lifecycle.archive import (
    MAX_MANIFEST,
    Request,
    capture,
    export_inventory,
    reconcile,
    verify,
)
from argos.backend.core.lifecycle.inventory import inspect
from argos.backend.lifecycle import read_file, read_inventory
from argos.data_paths import data_home


def add_archive_commands(commands: argparse._SubParsersAction) -> None:
    for action in ("capture", "export", "verify", "restore", "reconcile"):
        parser = commands.add_parser(
            f"archive-{action}", help=f"Local lifecycle archive {action}"
        )
        parser.set_defaults(action=f"data_archive_{action}")
        parser.add_argument(
            "--workspace",
            required=True,
            type=Path,
            help="Existing private workspace for packages and isolated copies",
        )
        if action in ("verify", "restore", "reconcile"):
            parser.add_argument(
                "--id", required=True, help="Expected SHA-256 identity of the package"
            )
        else:
            parser.add_argument(
                "--encoding", choices=("plain", "gzip"), default="plain"
            )
        if action in ("restore", "reconcile"):
            parser.add_argument(
                "--into", required=action == "restore", help="Isolated directory label"
            )
        elif action == "capture":
            parser.add_argument(
                "--source",
                action="append",
                required=True,
                help="Source root ALIAS=PATH. Read the declaration from stdin.",
            )
        elif action == "export":
            parser.add_argument(
                "--revision", required=True, help="Full origin Git revision"
            )
            parser.add_argument("--root", type=Path)
            parser.add_argument("--db", action="append", type=Path, default=[])
            parser.add_argument("--mission-id", type=UUID)


def _absolute(path: Path) -> Path:
    return path.expanduser().absolute()


def _sources(options: list[str]) -> dict[str, Path]:
    roots = {}
    for option in options:
        alias, separator, value = option.partition("=")
        if not separator or not value or alias in roots:
            raise ValueError("invalid_archive_root")
        roots[alias] = _absolute(Path(value))
    return roots


def execute_archive(args: argparse.Namespace) -> int:
    try:
        workspace = _absolute(args.workspace)
        if args.action == "data_archive_capture":
            raw = sys.stdin.buffer.read(MAX_MANIFEST + 1)
            if len(raw) > MAX_MANIFEST:
                raise ValueError("archive_input_limit")
            outcome = capture(
                workspace,
                _sources(args.source),
                Request.parse(decode_json_object(raw)),
                encoding=args.encoding,
            )
        elif args.action == "data_archive_export":
            root = _absolute(args.root) if args.root else data_home()
            if root.is_relative_to(workspace) or workspace.is_relative_to(root):
                raise ValueError("archive_roots_overlap")
            selected = tuple(args.db)
            if args.mission_id and not selected and not args.root:
                selected = (Path("missions/missions.sqlite3"),)
            snapshot = inspect(
                root,
                read_inventory,
                selected=selected,
                mission=args.mission_id,
                data_layout=args.root is None,
                memory_default=args.root is None,
                file_reader=read_file,
            )
            outcome = export_inventory(
                workspace,
                args.revision,
                snapshot.document(),
                encoding=args.encoding,
            )
        elif args.action == "data_archive_reconcile":
            outcome = reconcile(workspace, args.id, restore_into=args.into)
        else:
            outcome = verify(
                workspace, args.id, restore_into=getattr(args, "into", None)
            )
        print(json.dumps(outcome, sort_keys=True))
        return 0
    except (
        OSError,
        AttributeError,
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
        RecursionError,
        sqlite3.Error,
        EOFError,
        zlib.error,
    ):
        print(
            "Error: archive input or destination unavailable, invalid or unsafe",
            file=sys.stderr,
        )
        return 1
