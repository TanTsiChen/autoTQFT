"""Exact algebraic recoupling through the maintained native category substrate.

This operation checks supplied positive metrics and derives selected B3 matrices.
It does not check complete category coherence; no returned JSON has that authority.
"""
import os
from pathlib import Path

from autotqft.backends import julia_process
from autotqft.evidence import exact_json as JSON
from autotqft.verification.environment import scrub_source_blind


def derive(raw, request, *, environment=None, deadline=None, progress=None, new_session=False):
    if not isinstance(raw, bytes):
        raise TypeError('original complete category bytes required')
    root = Path(__file__).resolve().parents[3]
    env = scrub_source_blind(os.environ if environment is None else environment)
    def observe(line):
        if progress is not None:
            progress(JSON.loads_source_json(line, allow_float=True))
    with julia_process.staged_julia_inputs({'spec.json':raw, 'request.json':JSON.source_bytes(request)},
                                          prefix='autotqft-category-braid-') as directory:
        command = julia_process.configured_julia_command(env, root/'prototype/jl/category_braid.jl',
            Path(directory)/'spec.json',Path(directory)/'request.json',repo=root,deadline=deadline,
            new_session=new_session)
        result = julia_process.capture_process(command,repo=root,environment=env,deadline=deadline,
                                               observe_stderr_line=observe,new_session=new_session)
    if result.returncode:
        raise RuntimeError(julia_process.process_failure_detail(result.returncode,result.stderr[-4096:]))
    return JSON.loads_source_json(result.stdout,allow_float=True)
