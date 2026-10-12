"""Bounded in-process traversal of independent exact equation blocks.

No scientific data, equation list or process is copied per block. A worker owns
its scratch and progress counter; only iterator admission and coarse progress
publication are synchronized. The caller owns all mathematical predicates.
"""
module EquationBlocks

using ..SpecIO
using Nemo

# Hecke relative elements are deliberately excluded: iszero/== call reduce!
# on their operands. Preserve that arithmetic route serially, without copying
# the complete input per worker or changing its mathematical domain.
readonly_arithmetic(field) = field isa Union{QQBarField,AbsSimpleNumField,QQField}

function _worker_progress(parent, publication_lock, worker, workers)
    parent === nothing && return (nothing, () -> nothing)
    published = Ref(0)
    local_tracker = SpecIO._EquationProgressTracker(
        nothing, parent.phase, parent.total, 0, parent.check_stride,
        parent.check_stride, parent.started_ns, parent.started_ns)
    function publish(event=nothing)
        lock(publication_lock) do
            parent.completed += local_tracker.completed - published[]
            published[] = local_tracker.completed
            if event !== nothing
                # Recompute aggregate counters/time, but keep the actual
                # coordinate, mathematical diagnostics and pacing hint.
                details = Base.structdiff(event, (;
                    phase="", state="", completed=0, total=0,
                    elapsed_nanoseconds=0, scientific_authority=false,
                    execution_authority=false, resume_authority=false,
                    standalone_authority=false))
                SpecIO._emit_equation_progress(parent, event.state;
                    details..., worker=worker, workers=workers)
            end
        end
        nothing
    end
    local_tracker.callback = publish
    local_tracker, publish
end

"""Visit every block, or return a concrete non-proof from a checked block.

`check(scratch, block, progress)` returns nothing on success. Any exception,
including one concurrent with a counterexample, propagates as an operational
failure after all started workers are joined. No partial positive is returned.
"""
function check_blocks(check, blocks; initialize=()->nothing, progress=nothing,
        threads=Threads.nthreads(:default), parallel_safe=true)
    threads isa Int && 1 <= threads <= Threads.nthreads(:default) ||
        throw(ArgumentError("equation threads must fit the Julia default thread pool"))
    workers = parallel_safe ? threads : 1
    if progress !== nothing
        SpecIO._emit_equation_progress(progress, "OBSERVED";
            orientation="equation-blocks", workers=workers,
            requested_workers=threads, observation_paced=true)
    end
    if workers == 1
        scratch = initialize()
        for block in blocks
            verdict = check(scratch, block, progress)
            verdict === nothing || return verdict
        end
        return nothing
    end
    pending = Iterators.Stateful(blocks)
    admission_lock, publication_lock = ReentrantLock(), ReentrantLock()
    stopped, failure, ordinal = Ref(false), Ref{Any}(nothing), Ref(0)
    @sync for worker in 1:workers
        Threads.@spawn begin
            local scratch,block,verdict,index,value
            local_progress, publish = _worker_progress(
                progress, publication_lock, worker, workers)
            try
                scratch = initialize()
                while true
                    block = lock(admission_lock) do
                        (stopped[] || isempty(pending)) && return nothing
                        ordinal[] += 1
                        (ordinal[], popfirst!(pending))
                    end
                    block === nothing && break
                    index, value = block
                    verdict = check(scratch, value, local_progress)
                    publish()
                    if verdict !== nothing
                        lock(admission_lock) do
                            stopped[] = true
                            # Earlier admitted blocks finish before the join;
                            # retain the first counterexample in input order.
                            if failure[] === nothing || index < first(failure[])
                                failure[] = (index, verdict)
                            end
                        end
                        break
                    end
                end
            catch
                lock(admission_lock) do
                    stopped[] = true
                end
                rethrow()
            finally
                publish()
            end
        end
    end
    failure[] === nothing ? nothing : last(failure[])
end

end
