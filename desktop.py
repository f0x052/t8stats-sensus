"""macOS/Linux binding to the same tracker compiled into the IHU executable."""
import ctypes as c
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


class Sample(c.Structure):
    _fields_ = [("tick", c.c_uint), ("speed", c.c_int), ("fuel", c.c_int), ("watts", c.c_int)]


class Reading(c.Structure):
    _fields_ = Sample._fields_ + [
        ("millivolts", c.c_int), ("milliamps", c.c_int), ("dischargeSign", c.c_int)]


def load_tracker():
    macos = sys.platform == "darwin"
    library = HERE / "build" / ("tracker.dylib" if macos else "tracker.so")
    flags = ["-dynamiclib"] if macos else ["-shared", "-fPIC"]
    source = HERE / "view" / "tracker.cpp"
    library.parent.mkdir(exist_ok=True)
    if not library.exists() or library.stat().st_mtime < max(
            source.stat().st_mtime, source.with_suffix(".h").stat().st_mtime):
        subprocess.run(["clang++", "-std=c++14", *flags, str(source), "-o", str(library)],
                       check=True)
    lib = c.CDLL(str(library))
    lib.sample.argtypes = (c.c_uint, c.POINTER(Sample))
    lib.sample.restype = None
    lib.ingest.argtypes = (c.c_uint, c.POINTER(Reading))
    lib.ingest.restype = None
    lib.publish.argtypes = (c.CFUNCTYPE(None, c.c_char_p, c.c_int),)
    lib.publish.restype = None
    lib.archive.restype = c.c_bool
    lib.browse.restype = None
    lib.snapshot_size.restype = c.c_uint
    lib.snapshot.restype = c.c_void_p
    lib.restore.argtypes = (c.c_char_p, c.c_uint)
    lib.restore.restype = c.c_bool
    return lib


tracker = load_tracker()


def values():
    fields = {}
    tracker.publish(tracker.publish.argtypes[0](lambda key, value: fields.update({key.decode(): value})))
    return fields


def snapshot():
    return c.string_at(tracker.snapshot(), tracker.snapshot_size())


def demo_trip():
    # Seconds, km/h, mL/h, W. Four segments include overlap and incoming power.
    tick = 0
    for seconds, speed, fuel, watts in (
        (1080, 100, 0, 24000), (1800, 100, 8000, 0),
        (720, 100, 10000, 24000), (360, 40, 0, -32000),
    ):
        for _ in range(seconds):
            tracker.sample(tick, Sample(tick, speed * 1000, fuel, watts))
            tick += 1000
    tracker.sample(tick, Sample(tick, 60000, 4500, 9600))
    return tick
