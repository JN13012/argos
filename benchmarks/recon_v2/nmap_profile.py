"""Profile one offline Nmap projection by exclusive stage, using synthetic input."""

import argparse
import cProfile
import inspect
import json
import platform
from dataclasses import is_dataclass
from types import CodeType

from argos.backend.attack.pentest import (
    nmap_extended,
    nmap_model,
    nmap_reader,
    nmap_xml_input,
)
from argos.backend.attack.pentest.nmap_extended import project_fixture, projection_bytes
from argos.backend.attack.pentest.nmap_model import ReadPlan

from .nmap_archive import archive_inputs

_TARGET = "192.0.2.15"


def profile(case: str, repeats: int) -> dict:
    xml, ports = archive_inputs()[case]
    plan = ReadPlan(_TARGET, _TARGET, ports)
    objects = {
        init.__code__
        for cls in vars(nmap_model).values()
        if isinstance(cls, type)
        and is_dataclass(cls)
        and inspect.isfunction(init := cls.__init__)
    }
    prof = cProfile.Profile()
    for _ in range(5):
        projection_bytes(project_fixture(xml, plan=plan))
    with prof:
        for _ in range(repeats):
            projection_bytes(project_fixture(xml, plan=plan))
    stats = prof.getstats()

    def total(*codes: CodeType) -> float:
        return sum(entry.totaltime for entry in stats if entry.code in codes)

    read = total(nmap_reader.read_nmap.__code__)
    bounded = total(nmap_xml_input.read_xml.__code__)
    preflight = total(nmap_xml_input._xml_text.__code__)
    callbacks = sum(
        entry.totaltime
        for entry in stats
        if isinstance(entry.code, CodeType)
        and entry.code.co_filename == nmap_xml_input.__file__
        and entry.code.co_name in {"start", "end", "data", "close"}
    )
    builder = sum(
        entry.totaltime
        for entry in stats
        if isinstance(entry.code, str) and "TreeBuilder" in entry.code
    )
    typed = sum(entry.totaltime for entry in stats if entry.code in objects)
    encoding = total(projection_bytes.__code__)
    pipeline = total(project_fixture.__code__)
    # Remove nested calls so the stages in the output do not double count.
    cap_encoding = sum(
        call.totaltime
        for entry in stats
        if entry.code == nmap_extended._read_projection.__code__
        for call in entry.calls or ()
        if call.code == projection_bytes.__code__
    )
    internal_encoding = cap_encoding + sum(
        entry.totaltime
        for entry in stats
        if isinstance(entry.code, CodeType) and entry.code.co_name == "_projection_size"
    )
    return {
        "python": platform.python_version(),
        "case": case,
        "input_bytes": len(xml),
        "repeats": repeats,
        "profiled_ms_per_read": {
            name: round(1000 * duration / repeats, 4)
            for name, duration in {
                "preflight": preflight,
                "xml_native_and_parser_setup": bounded - preflight - callbacks,
                "structural_callbacks": callbacks - builder,
                "tree_builder": builder,
                "normalization": read - bounded - typed,
                "typed_construction": typed,
                "projection_and_envelope": pipeline - read - internal_encoding,
                "size_check_serialization": internal_encoding,
                "final_serialization": encoding - cap_encoding,
            }.items()
        },
        "typed_allocations_per_read": sum(
            entry.callcount for entry in stats if entry.code in objects
        )
        / repeats,
        "tree_starts_per_read": sum(
            entry.callcount
            for entry in stats
            if isinstance(entry.code, str)
            and "TreeBuilder" in entry.code
            and "start" in entry.code
        )
        / repeats,
        "top": [
            {
                "function": f"{code.co_filename.rsplit('/', 1)[-1]}:{code.co_name}"
                if isinstance(code := entry.code, CodeType)
                else code,
                "self_ms_per_read": round(1000 * entry.inlinetime / repeats, 4),
            }
            for entry in sorted(stats, key=lambda item: item.inlinetime, reverse=True)[
                :12
            ]
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=30)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("Provide at least one repeat")
    print(
        json.dumps([profile(case, args.repeats) for case in archive_inputs()], indent=2)
    )


if __name__ == "__main__":
    main()
