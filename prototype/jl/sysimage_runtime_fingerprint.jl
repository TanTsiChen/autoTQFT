#!/usr/bin/env julia
# Machine-local compatibility identity for a package-only Julia sysimage.
#
# A Manifest hash is necessary but not sufficient: Julia package caches and
# sysimages may embed the depot and Julia installation paths. Moving an
# external workspace must therefore make a copied image ineligible until it is
# rebuilt at the new location.
using SHA

const RUNTIME_FINGERPRINT_SCHEMA = "autotqft-sysimage-runtime@v1"

function runtime_fingerprint(manifest::AbstractString)
    manifest = realpath(manifest)
    depot = realpath(first(DEPOT_PATH))
    executable = realpath(joinpath(Sys.BINDIR, Base.julia_exename()))
    manifest_sha = bytes2hex(open(io -> SHA.sha256(io), manifest))
    payload = join((
        RUNTIME_FINGERPRINT_SCHEMA,
        manifest_sha,
        depot,
        executable,
        string(VERSION),
        string(Sys.KERNEL),
        string(Sys.ARCH),
    ), "\n") * "\n"
    bytes2hex(SHA.sha256(codeunits(payload)))
end

function write_runtime_fingerprint(manifest::AbstractString, image::AbstractString)
    isfile(image) || error("sysimage does not exist: $image")
    destination = image * ".runtime-sha256"
    temporary = destination * ".tmp.$(getpid())"
    open(temporary, "w") do io
        println(io, runtime_fingerprint(manifest))
    end
    mv(temporary, destination; force = true)
    destination
end

if abspath(PROGRAM_FILE) == @__FILE__
    if length(ARGS) == 1
        println(runtime_fingerprint(ARGS[1]))
    elseif length(ARGS) == 3 && ARGS[1] == "--write"
        println(write_runtime_fingerprint(ARGS[2], ARGS[3]))
    else
        error(
            "usage: sysimage_runtime_fingerprint.jl <Manifest.toml> | " *
            "--write <Manifest.toml> <sysimage>")
    end
end
