module BasedRingCanonicalLRAT

import SHA

export check_lrat_rup

# Independent implementation of the standard LRAT ordered RUP chain.
# scientific-ref: CruzFilipe_Heule_Hunt_Kaufmann_SchneiderKamp_LRAT@arxiv_1612_02353v1
# The native producer/reference tool route is development provenance only.
# scientific-ref: Pollitt_Fleury_Biere_CaDiCaL_LRAT@doi_10.4230_LIPIcs_SAT_2023_21

const UNKNOWN = UInt8(0)
const ACTIVE = UInt8(1)
const DELETED = UInt8(2)
const TAUTOLOGY = :lrat_tautological_original_clause

function positive_decimal(token, what)
    text = String(token)
    !isempty(text) && all('0' <= character <= '9' for character in text) ||
        error("$what is not an unsigned decimal integer")
    length(text) == 1 || first(text) != '0' ||
        error("$what has a noncanonical leading zero")
    value = tryparse(Int, text)
    value !== nothing && value > 0 || error("$what must be positive")
    value
end

function signed_literal(token, variable_count)
    text = String(token)
    negative = startswith(text, "-")
    negative && ncodeunits(text) == 1 &&
        error("LRAT variable index is missing after minus")
    digits = negative ? text[nextind(text, firstindex(text)):end] : text
    variable = positive_decimal(digits, "LRAT variable index")
    variable <= variable_count ||
        error("LRAT literal uses a variable outside the bound challenge")
    negative ? -variable : variable
end

function parse_lrat_line(line, variable_count)
    if isempty(line) || '\r' in line || '\0' in line
        error("LRAT physical line is empty or noncanonical")
    end
    tokens = split(line)
    isempty(tokens) && error("LRAT physical line is empty")
    marker = positive_decimal(tokens[1], "LRAT line identifier")
    if length(tokens) >= 2 && tokens[2] == "d"
        body = tokens[3:end]
        !isempty(body) && last(body) == "0" &&
            all(token != "0" for token in body[1:end-1]) ||
            error("malformed zero-terminated LRAT deletion line")
        deleted = Int[
            positive_decimal(token, "deleted clause identifier")
            for token in body[1:end-1]
        ]
        !isempty(deleted) && length(Set(deleted)) == length(deleted) ||
            error("LRAT deletion line is empty or contains a duplicate")
        return (:delete, marker, deleted, Int[])
    end

    zero_positions = findall(==("0"), tokens[2:end]) .+ 1
    length(zero_positions) == 2 && last(zero_positions) == length(tokens) ||
        error("malformed two-field LRAT addition line")
    clause_end, hint_end = zero_positions
    clause = Int[
        signed_literal(token, variable_count)
        for token in tokens[2:clause_end-1]
    ]
    literal_set = Set(clause)
    length(literal_set) == length(clause) ||
        error("LRAT addition contains a duplicate literal")
    all(-literal ∉ literal_set for literal in clause) ||
        error("LRAT addition is tautological")
    hint_tokens = tokens[clause_end+1:hint_end-1]
    !isempty(hint_tokens) || error("LRAT RUP addition has no antecedent chain")
    all(!startswith(String(token), "-") for token in hint_tokens) ||
        error("negative RAT antecedents are outside the RUP-only profile")
    antecedents = Int[
        positive_decimal(token, "LRAT antecedent identifier")
        for token in hint_tokens
    ]
    (:add, marker, clause, antecedents)
end

function normalize_original(raw_clause, variable_count)
    seen = Set{Int}()
    clause = Int[]
    for raw_literal in raw_clause
        raw_literal isa Integer && !(raw_literal isa Bool) ||
            error("bound challenge contains a non-integer literal")
        literal = Int(raw_literal)
        literal != 0 && abs(literal) <= variable_count ||
            error("bound challenge contains an invalid literal")
        -literal in seen && return TAUTOLOGY
        if !(literal in seen)
            push!(seen, literal)
            push!(clause, literal)
        end
    end
    clause
end

mutable struct LratDatabase
    variable_count::Int
    clauses::Vector{Any}
    status::Vector{UInt8}
    original_clause_count::Int
    last_line_id::Int
    assignment_stamps::Vector{Int}
    assignment_values::Vector{UInt8}
    assignment_epoch::Int
    saw_empty::Bool
    final_clause_id::Int
end

function LratDatabase(initial_clauses, variable_count)
    variable_count isa Integer && !(variable_count isa Bool) &&
        variable_count >= 0 || error("challenge variable count is invalid")
    clauses = Any[nothing]
    status = UInt8[UNKNOWN]
    for raw_clause in initial_clauses
        push!(clauses, normalize_original(raw_clause, Int(variable_count)))
        push!(status, ACTIVE)
    end
    count = length(clauses) - 1
    LratDatabase(
        Int(variable_count), clauses, status, count, count,
        zeros(Int, Int(variable_count) + 1),
        zeros(UInt8, Int(variable_count) + 1), 0, false, 0)
end

function ensure_id!(database, clause_id)
    missing = clause_id + 1 - length(database.clauses)
    if missing > 0
        append!(database.clauses, fill(nothing, missing))
        append!(database.status, fill(UNKNOWN, missing))
    end
end

function literal_value(database, literal)
    variable = abs(literal)
    database.assignment_stamps[variable + 1] == database.assignment_epoch ||
        return nothing
    value = database.assignment_values[variable + 1] == UInt8(1)
    value == (literal > 0)
end

function assign_literal!(database, literal)
    variable = abs(literal)
    index = variable + 1
    value = literal > 0
    if database.assignment_stamps[index] == database.assignment_epoch
        return (database.assignment_values[index] == UInt8(1)) == value
    end
    database.assignment_stamps[index] = database.assignment_epoch
    database.assignment_values[index] = value ? UInt8(1) : UInt8(0)
    nothing
end

function delete_clauses!(database, marker, deleted)
    !database.saw_empty || error("LRAT contains a record after the empty clause")
    marker >= database.last_line_id ||
        error("LRAT deletion identifier moved backwards")
    for clause_id in deleted
        clause_id <= marker ||
            error("LRAT deletion names a clause above its line identifier")
        clause_id < length(database.status) &&
            database.status[clause_id + 1] == ACTIVE ||
            error("LRAT deletion names a missing or already deleted clause")
    end
    for clause_id in deleted
        database.status[clause_id + 1] = DELETED
        database.clauses[clause_id + 1] = nothing
    end
    database.last_line_id = marker
end

function add_clause!(database, clause_id, clause, antecedents)
    clause_id > database.last_line_id ||
        error("LRAT addition identifier did not increase")
    !database.saw_empty || error("LRAT contains a record after the empty clause")
    ensure_id!(database, clause_id)
    database.status[clause_id + 1] == UNKNOWN ||
        error("LRAT addition reuses a clause identifier")

    database.assignment_epoch += 1
    for literal in clause
        consistent = assign_literal!(database, -literal)
        consistent === false &&
            error("LRAT clause negation is internally contradictory")
    end

    conflict_index = nothing
    for (index, antecedent_id) in enumerate(antecedents)
        antecedent_id < clause_id ||
            error("LRAT antecedent does not precede the derived clause")
        antecedent_id < length(database.status) &&
            database.status[antecedent_id + 1] == ACTIVE ||
            error("LRAT antecedent is missing or has been deleted")
        antecedent = database.clauses[antecedent_id + 1]
        antecedent !== nothing || error("active LRAT clause lacks content")
        antecedent != TAUTOLOGY ||
            error("LRAT antecedent names a tautological clause")

        unit = nothing
        satisfied = false
        for literal in antecedent
            value = literal_value(database, literal)
            value === false && continue
            if value === true
                satisfied = true
                break
            end
            unit === nothing ||
                error("LRAT antecedent is not unit under the ordered chain")
            unit = literal
        end
        !satisfied || error(
            "LRAT antecedent is already satisfied under the ordered chain")
        if unit === nothing
            conflict_index = index
            break
        end
        consistent = assign_literal!(database, unit)
        consistent === nothing ||
            error("fresh LRAT unit was already assigned")
    end
    conflict_index !== nothing ||
        error("LRAT RUP antecedents do not derive a conflict")
    conflict_index == length(antecedents) ||
        error("LRAT RUP chain contains records after its conflict")

    database.clauses[clause_id + 1] = Int.(clause)
    database.status[clause_id + 1] = ACTIVE
    database.last_line_id = clause_id
    if isempty(clause)
        database.saw_empty = true
        database.final_clause_id = clause_id
    end
end

"""Stream and independently replay one ASCII LRAT RUP-only refutation."""
function check_lrat_rup(initial_clauses, variable_count, proof_path)
    database = LratDatabase(initial_clauses, variable_count)
    context = SHA.SHA2_256_CTX()
    byte_count = 0
    line_count = 0
    addition_count = 0
    deletion_line_count = 0
    deleted_clause_count = 0
    open(proof_path, "r") do handle
        while !eof(handle)
            line_number = line_count + 1
            raw = readline(handle; keep = true)
            bytes = codeunits(raw)
            all(byte <= 0x7f for byte in bytes) ||
                error("LRAT proof is not ASCII text")
            SHA.update!(context, bytes)
            byte_count += ncodeunits(raw)
            line_count += 1
            endswith(raw, "\n") ||
                error("LRAT line $line_number is not LF-terminated")
            physical = chop(raw; tail = 1)
            !isempty(physical) ||
                error("LRAT line $line_number is an empty physical line")
            record, marker, first_field, second_field =
                parse_lrat_line(physical, Int(variable_count))
            if record == :delete
                delete_clauses!(database, marker, first_field)
                deletion_line_count += 1
                deleted_clause_count += length(first_field)
            else
                add_clause!(database, marker, first_field, second_field)
                addition_count += 1
            end
        end
    end
    line_count > 0 || error("LRAT proof is empty")
    database.saw_empty || error("LRAT proof does not derive the empty clause")
    Dict{String,Any}(
        "sha256" => bytes2hex(SHA.digest!(context)),
        "byte_count" => byte_count,
        "line_count" => line_count,
        "addition_count" => addition_count,
        "deletion_line_count" => deletion_line_count,
        "deleted_clause_count" => deleted_clause_count,
        "final_clause_id" => database.final_clause_id,
    )
end

end
