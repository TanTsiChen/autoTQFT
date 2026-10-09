"""Physical charge constraints, independent of a solver or research session.

A charge is the sum of named local operators over the assigned factors. Its
value uses the existing scalar-expression grammar, including instance extents.
This finite diagonal-charge profile covers number, component number, magnetic
and modular charges. It does not project H or establish its conservation.
"""

import math

import sympy as sp

from .expressions import check, constant, evaluate, object_keys, require


def _definitions(model, conditions):
    """Check local definitions once per space, without constructing site tables."""
    object_keys(conditions, ('charges',), where='physical conditions')
    constraints = conditions['charges']
    require(isinstance(constraints, list), 'Physical charges must be a list.')
    if not constraints:
        return
    parameters = {name: constant(value) for name, value in
                  model.document['instance'].get('parameters', {}).items()}
    context = {'parameters': parameters, 'shape': model.geometry.shape}
    used_spaces = set(model.assignment)
    for condition in constraints:
        object_keys(condition, ('sum', 'value'), ('modulus',), 'physical charge')
        operators = condition['sum']
        require(isinstance(operators, dict) and bool(operators),
                'A physical charge needs named local operators.')
        require(set(operators) <= used_spaces, 'Charge references an unassigned local space.')
        modulus = condition.get('modulus', 1)
        require(type(modulus) is int and modulus >= 1, 'Use a positive integer charge modulus.')
        check(condition['value'], parameters=parameters, dimension=model.geometry.dimension)
        value = evaluate(condition['value'], context)
        require(isinstance(value, sp.Expr) and value.is_Rational is True,
                'A fixed charge value must be an exact rational number.')
        local_values = {}
        for name in used_spaces:
            space = model.spaces[name]
            require(space.dimension is not None, 'This charge resolver requires finite local spaces.')
            operator = operators.get(name)
            require(name not in operators or isinstance(operator, str) and operator in space.definitions,
                    'Charge references an undefined local operator.')
            # The charge uses local operators at the original lattice sites.
            # Boundary transport belongs to H; its conservation is checked later.
            winding = (0,) * len(space.cycles)
            diagonal = []
            for state in range(space.dimension):
                action = {} if operator is None else space.action(operator, state, winding)
                require(all(destination == state for destination in action),
                        'This charge resolver requires a diagonal local operator; change the physical basis explicitly.')
                entry = sp.sympify(action.get(state, 0))
                require(entry.is_Rational is True, 'Local charge eigenvalues must be exact rational numbers.')
                diagonal.append(entry)
            local_values[name] = diagonal
        scale = math.lcm(*(int(q.q) for values in local_values.values() for q in values))
        require(modulus == 1 or scale == 1, 'Modular charges require integer local eigenvalues.')
        scaled_target = value*scale
        require(scaled_target.is_Integer is True,
                'This finite size does not give an integral charge in the declared local units; do not round the filling.')
        local_values = {name: [int(q*scale) for q in row] for name, row in local_values.items()}
        target = int(scaled_target) if modulus == 1 else int(scaled_target) % modulus
        yield local_values, target, modulus, value


def validate_conditions(model, conditions):
    """Check references and finite targets, without allocating native site data.

    This checks the finite diagonal-charge profile, not conservation of H or
    the existence of a many-body sector. Those remain numerical operations.
    """
    for _ in _definitions(model, conditions):
        pass


def resolve_charges(model, conditions):
    """Return ordinary ``charges, target, moduli`` data, or None if unrestricted.

    Each ``{'sum': {'space': 'operator'}, 'value': expr, 'modulus': 1}`` sums
    over factors assigned that space; omitted spaces contribute zero. An
    integer modulus>1 selects modular equality; default 1 is additive U(1).
    Rational local values (e.g. Sz) are converted to integer native units by
    their common denominator, never by rounding a target. Hamiltonian.sector
    and MPO construction own conservation checks. No basis is enumerated here.
    """
    definitions = list(_definitions(model, conditions))
    if not definitions:
        return None
    charges = [[[local[name][state] for local, _, _, _ in definitions]
                for state in range(model.spaces[name].dimension)]
               for name in model.assignment]
    return {'charges': charges, 'target': [target for _, target, _, _ in definitions],
            'moduli': [modulus for _, _, modulus, _ in definitions]}


def describe_conditions(model, conditions):
    """Render the supplied identifiers and finite target; no guessed names/phase.

    Call on the transferred model/conditions to obtain the numerical agent's
    physical-scope text. Free-text research questions need not restate it.
    """
    definitions = list(_definitions(model, conditions))
    if not definitions:
        return 'No physical charge restriction is supplied. A computed symmetry block alone does not establish the unrestricted ground state.'
    lines = []
    for condition, (_, _, modulus, value) in zip(conditions['charges'], definitions):
        quantity = ' + '.join(f'sum of {space}.{operator} over factors assigned {space}'
                              for space, operator in condition['sum'].items())
        suffix = '' if modulus == 1 else f' (modulo {modulus})'
        lines.append(f'{quantity} = {value}{suffix}.')
    lines.append('These are physical restrictions, not suggested solver blocks. Reevaluate the same expressions for each selected size; never round their targets.')
    return '\n'.join(lines)
