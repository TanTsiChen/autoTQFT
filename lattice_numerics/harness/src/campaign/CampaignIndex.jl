module CampaignIndex

export CampaignEntry, CampaignIndexData, build_campaign_index, campaign_entries,
       select_campaign_entries

struct CampaignEntry
    artifact_id::String
    size::Tuple{Int,Int}
    shape_family::String
    roles::Vector{Symbol}
    artifact_path::String
    artifact_sha256::String
    complete::Bool
    geometry_metric::Float64

    function CampaignEntry(
        artifact_id::AbstractString,
        size::Tuple{<:Integer,<:Integer};
        shape_family::AbstractString,
        roles,
        artifact_path::AbstractString = "",
        artifact_sha256::AbstractString = "",
        complete::Bool = true,
        geometry_metric::Real = 1.0,
    )
        isempty(artifact_id) && throw(ArgumentError("artifact_id must be nonempty"))
        all(>(0), size) || throw(ArgumentError("size components must be positive"))
        role_list = sort!(unique!(Symbol.(collect(roles))); by = string)
        isempty(role_list) && throw(ArgumentError("at least one role is required"))
        isfinite(geometry_metric) || throw(ArgumentError("geometry_metric must be finite"))
        new(
            String(artifact_id),
            (Int(size[1]), Int(size[2])),
            String(shape_family),
            role_list,
            String(artifact_path),
            lowercase(String(artifact_sha256)),
            complete,
            Float64(geometry_metric),
        )
    end
end

struct CampaignIndexData
    campaign_id::String
    entries::Vector{CampaignEntry}
end

_entry_key(entry::CampaignEntry) =
    (entry.size[1] * entry.size[2], entry.size[1], entry.size[2], entry.shape_family, entry.artifact_id)

"""Create a deterministic, duplicate-free campaign index."""
function build_campaign_index(entries::AbstractVector{CampaignEntry}; campaign_id::AbstractString)
    isempty(campaign_id) && throw(ArgumentError("campaign_id must be nonempty"))
    ids = [entry.artifact_id for entry in entries]
    length(ids) == length(unique(ids)) || throw(ArgumentError("campaign artifact identifiers must be unique"))
    return CampaignIndexData(String(campaign_id), sort!(collect(entries); by = _entry_key))
end

campaign_entries(index::CampaignIndexData) = copy(index.entries)

"""Select a role/shape branch and retain an explicit reason for every exclusion."""
function select_campaign_entries(
    index::CampaignIndexData;
    role::Symbol,
    accepted_shape_families = String[],
    require_complete::Bool = true,
    maximum_geometry_metric = nothing,
)
    shapes = sort!(unique!(String.(collect(accepted_shape_families))))
    maximum_geometry_metric === nothing ||
        (isfinite(maximum_geometry_metric) || throw(ArgumentError("maximum_geometry_metric must be finite")))
    selected = CampaignEntry[]
    decisions = NamedTuple[]
    for entry in index.entries
        reasons = Symbol[]
        role in entry.roles || push!(reasons, :role_not_declared)
        isempty(shapes) || entry.shape_family in shapes || push!(reasons, :shape_family_rejected)
        !require_complete || entry.complete || push!(reasons, :incomplete_artifact)
        maximum_geometry_metric === nothing || entry.geometry_metric <= maximum_geometry_metric ||
            push!(reasons, :geometry_metric_exceeded)
        accepted = isempty(reasons)
        accepted && push!(selected, entry)
        push!(decisions, (artifact_id = entry.artifact_id, accepted = accepted, reasons = reasons))
    end
    return (
        campaign_id = index.campaign_id,
        role = role,
        policy = (
            accepted_shape_families = shapes,
            require_complete = require_complete,
            maximum_geometry_metric = maximum_geometry_metric,
        ),
        selected = selected,
        selected_ids = [entry.artifact_id for entry in selected],
        decisions = decisions,
        complete = !isempty(selected),
    )
end

end # module
