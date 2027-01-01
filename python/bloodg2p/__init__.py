"""Python bindings for the BloodG2P C ABI with explicit character offsets.

The C ABI reports UTF-8 byte spans. Python callers receive both byte spans and
Unicode scalar character offsets; conversion is explicit in this module and
never mixes character counts, graphemes, or byte offsets.
"""
from __future__ import annotations

import ctypes
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

__all__ = [
    "Engine",
    "EngineError",
    "PhonemizeResult",
    "TokenResult",
    "Diagnostic",
    "phonemize_prepared",
]

CAPI_OK = 0
CAPI_INVALID_HANDLE = -1
CAPI_BUFFER_TOO_SMALL = -2


class EngineError(RuntimeError):
    def __init__(self, message: str, code: int = 0):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class TokenResult:
    text: str
    start_byte: int
    end_byte: int
    start_char: int
    end_char: int
    kind: str
    language: str
    status: str
    source: str
    symbols: str


@dataclass(frozen=True)
class Diagnostic:
    code: str
    message: str
    start_byte: int
    end_byte: int
    start_char: int
    end_char: int


@dataclass(frozen=True)
class PhonemizeResult:
    text: str
    symbols: str
    tokens: tuple[TokenResult, ...]
    diagnostics: tuple[Diagnostic, ...]


def _load_library(path: str | os.PathLike[str] | None = None) -> ctypes.CDLL:
    candidate = path or os.environ.get("BLOODG2P_LIB")
    if candidate is None:
        package_dir = Path(__file__).resolve().parent
        for name in ("libbloodg2p.so", "libbloodg2p.dylib", "bloodg2p.dll"):
            found = package_dir / name
            if found.exists():
                candidate = found
                break
    if candidate is None:
        raise EngineError("set BLOODG2P_LIB to the built BloodG2P shared library")
    lib = ctypes.CDLL(str(candidate))
    u8p = ctypes.POINTER(ctypes.c_uint8)
    lib.bg2p_abi_version.argtypes = []
    lib.bg2p_abi_version.restype = ctypes.c_uint32
    lib.bg2p_engine_new.argtypes = [u8p, ctypes.c_size_t]
    lib.bg2p_engine_new.restype = ctypes.c_uint64
    lib.bg2p_engine_free.argtypes = [ctypes.c_uint64]
    lib.bg2p_engine_free.restype = ctypes.c_int32
    lib.bg2p_phonemize.argtypes = [
        ctypes.c_uint64, u8p, ctypes.c_size_t, u8p, ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_uint64),
    ]
    lib.bg2p_phonemize.restype = ctypes.c_int32
    lib.bg2p_analyze_json.argtypes = [
        ctypes.c_uint64, u8p, ctypes.c_size_t, u8p, ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_uint64),
    ]
    lib.bg2p_analyze_json.restype = ctypes.c_int32
    lib.bg2p_last_error_message.argtypes = [
        ctypes.c_uint64, u8p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_uint64),
    ]
    lib.bg2p_last_error_message.restype = ctypes.c_int32
    if lib.bg2p_abi_version() != 1:
        raise EngineError("unsupported BloodG2P C ABI version")
    return lib


def _input_array(data: bytes) -> tuple[Any, int]:
    if not data:
        return None, 0
    array = (ctypes.c_uint8 * len(data)).from_buffer_copy(data)
    return array, len(data)


def _output_array(data: bytes, capacity: int) -> tuple[Any, int]:
    if capacity <= 0:
        return None, 0
    array = (ctypes.c_uint8 * capacity)()
    for index, byte in enumerate(data):
        array[index] = byte
    return array, len(data)


def _byte_to_char(text: str, byte_offset: int) -> int:
    raw = text.encode("utf-8")
    if byte_offset < 0 or byte_offset > len(raw):
        raise EngineError(f"byte offset {byte_offset} outside UTF-8 text")
    prefix = raw[:byte_offset]
    try:
        return len(prefix.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise EngineError(f"byte offset {byte_offset} is not a UTF-8 boundary") from exc


class Engine:
    def __init__(self, default_language: str = "en-US", *, library_path: str | os.PathLike[str] | None = None):
        self._lib = _load_library(library_path)
        language_bytes = default_language.encode("utf-8")
        arr, length = _input_array(language_bytes)
        self._handle = int(self._lib.bg2p_engine_new(arr, length))
        if self._handle == 0:
            raise EngineError(f"unsupported default language or engine allocation failed: {default_language!r}")
        self.default_language = default_language
        self._closed = False

    def _ensure_open(self) -> None:
        if self._closed or self._handle == 0:
            raise EngineError("engine is closed")

    def _last_error(self) -> tuple[int, str]:
        needed = ctypes.c_uint64(0)
        rc = self._lib.bg2p_last_error_message(self._handle, None, 0, ctypes.byref(needed))
        if rc != CAPI_BUFFER_TOO_SMALL or needed.value == 0:
            return rc, ""
        array = (ctypes.c_uint8 * needed.value)()
        rc = self._lib.bg2p_last_error_message(self._handle, array, needed.value, ctypes.byref(needed))
        return rc, bytes(array[: needed.value]).decode("utf-8", errors="replace")

    def _call_buffer(self, function: str, text: bytes) -> bytes:
        arr, length = _input_array(text)
        needed = ctypes.c_uint64(0)
        fn = getattr(self._lib, function)
        rc = fn(self._handle, arr, length, None, 0, ctypes.byref(needed))
        if rc == CAPI_INVALID_HANDLE:
            raise EngineError("invalid engine handle", rc)
        if rc != CAPI_BUFFER_TOO_SMALL:
            code, message = self._last_error()
            raise EngineError(message or f"BloodG2P error {rc}", code or rc)
        capacity = needed.value
        if capacity == 0:
            return b""
        out = (ctypes.c_uint8 * capacity)()
        rc = fn(self._handle, arr, length, out, capacity, ctypes.byref(needed))
        if rc != CAPI_OK:
            code, message = self._last_error()
            raise EngineError(message or f"BloodG2P error {rc}", code or rc)
        return bytes(out[: needed.value])

    def phonemize(self, text: str) -> str:
        self._ensure_open()
        return self._call_buffer("bg2p_phonemize", text.encode("utf-8")).decode("utf-8")

    def phonemize_prepared(self, text: str) -> PhonemizeResult:
        self._ensure_open()
        payload = json.loads(self._call_buffer("bg2p_analyze_json", text.encode("utf-8")).decode("utf-8"))
        tokens: list[TokenResult] = []
        for item in payload["tokens"]:
            start_byte = int(item["start_byte"])
            end_byte = int(item["end_byte"])
            tokens.append(
                TokenResult(
                    text=item["text"],
                    start_byte=start_byte,
                    end_byte=end_byte,
                    start_char=_byte_to_char(text, start_byte),
                    end_char=_byte_to_char(text, end_byte),
                    kind=item["kind"],
                    language=item["language"],
                    status=item["status"],
                    source=item["source"],
                    symbols=item["symbols"],
                )
            )
        diagnostics: list[Diagnostic] = []
        for item in payload["diagnostics"]:
            start_byte = int(item["start_byte"])
            end_byte = int(item["end_byte"])
            diagnostics.append(
                Diagnostic(
                    code=item["code"],
                    message=item["message"],
                    start_byte=start_byte,
                    end_byte=end_byte,
                    start_char=_byte_to_char(text, start_byte),
                    end_char=_byte_to_char(text, end_byte),
                )
            )
        return PhonemizeResult(text=payload["text"], symbols=payload["symbols"], tokens=tuple(tokens), diagnostics=tuple(diagnostics))

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            rc = self._lib.bg2p_engine_free(self._handle)
            self._handle = 0
            if rc != CAPI_OK:
                raise EngineError("failed to free engine handle", rc)

    def __enter__(self) -> "Engine":
        self._ensure_open()
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def __del__(self) -> None:
        if getattr(self, "_handle", 0) and not getattr(self, "_closed", True):
            try:
                self.close()
            except Exception:
                pass


def phonemize_prepared(text: str, language: str = "en-US", *, library_path: str | os.PathLike[str] | None = None) -> PhonemizeResult:
    with Engine(language, library_path=library_path) as engine:
        return engine.phonemize_prepared(text)
