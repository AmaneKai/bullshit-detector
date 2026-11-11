from __future__ import annotations


class PipelineError(Exception):
    pass


class InvalidAudioError(PipelineError):
    pass


class TranscriptionError(PipelineError):
    pass


class CacheError(PipelineError):
    pass


class InvalidKeyError(PipelineError):
    pass
