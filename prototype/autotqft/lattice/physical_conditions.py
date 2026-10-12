"""Exact diagonal physical conditions, independent of solvers and sessions.

Global sums and a sum on each geometry occurrence describe the same kind of
simultaneous charge equation. This module resolves those equations; it neither
enumerates a many-body basis nor projects H or establishes its conservation.
"""

import math

import sympy as sp

from .expressions import check, constant, evaluate, object_keys, require


def _definitions(model, conditions):
    """Yield sparse site diagonals in exact integer units for each equation.

    Diagonal actions are read once per distinct local operator. Site tables
    for all simultaneous charges are allocated only by resolve_charges.
    """
    object_keys(conditions, ('charges',), where='physical conditions')
    constraints = conditions['charges']
    require(isinstance(constraints, list), 'Physical charges must be a list.')
    if not constraints:
        return
    parameters = {name: constant(value) for name, value in
                  model.document['instance'].get('parameters', {}).items()}
    used_spaces = set(model.assignment)
    require(all(model.spaces[name].dimension is not None for name in used_spaces),
            'This charge resolver requires finite local spaces.')
    cache = {}

    def diagonal(name, operator):
        require(isinstance(name, str) and name in used_spaces,
                'Charge references an unassigned local space.')
        space = model.spaces[name]
        require(isinstance(operator, str) and operator in space.definitions,
                'Charge references an undefined local operator.')
        key = name, operator
        if key not in cache:
            # Boundary transport belongs to H, not the physical site charge.
            winding = (0,) * len(space.cycles)
            values = []
            for state in range(space.dimension):
                action = space.action(operator, state, winding)
                require(all(destination == state for destination in action),
                        'This charge resolver requires a diagonal local operator; change the physical basis explicitly.')
                entry = sp.sympify(action.get(state, 0))
                require(entry.is_Rational is True, 'Local charge eigenvalues must be exact rational numbers.')
                values.append(entry)
            cache[key] = tuple(values)
        return cache[key]

    for ordinal, condition in enumerate(constraints):
        object_keys(condition, ('sum', 'value'), ('modulus', 'domain'), 'physical charge')
        modulus = condition.get('modulus', 1)
        require(type(modulus) is int and modulus >= 1, 'Use a positive integer charge modulus.')
        domain_name = condition.get('domain')
        if 'domain' in condition:
            require(isinstance(domain_name, str) and domain_name in model.domains,
                    'Charge references an undefined support domain.')
            domain = model.domains[domain_name]
            operands = condition['sum']
            require(isinstance(operands, list) and bool(operands),
                    'A domain charge sum needs local operator bindings.')
            for operand in operands:
                require(isinstance(operand, list) and len(operand) == 3 and
                        all(isinstance(x, str) and x for x in operand),
                        'A charge binding needs space, operator, member.')
                space, operator, member = operand
                require(member in domain['members'], 'Charge references an undefined domain member.')
                diagonal(space, operator)
            kind = check(condition['value'], parameters=parameters, members=domain['members'],
                  values=domain['values'], fields=model.fields, dimension=model.geometry.dimension,
                  anchored=domain['anchored'], domain=domain_name)
            records = domain['records']
        else:
            operators = condition['sum']
            require(isinstance(operators, dict) and bool(operators),
                    'A global physical charge needs named local operators.')
            local = {name: diagonal(name, operator) for name, operator in operators.items()}
            kind = check(condition['value'], parameters=parameters, dimension=model.geometry.dimension)
            records = [None]
        require(kind == 'scalar', 'A physical charge target must be a scalar expression.')

        for record in records:
            context = {'parameters': parameters, 'shape': model.geometry.shape}
            if record is None:
                rows = {i: local[name] for i, name in enumerate(model.assignment) if name in local}
            else:
                context.update(record=record, domain=domain_name, fields=model.fields)
                rows = {}
                for space, operator, member in operands:
                    site = model.geometry.index[record['members'][member]['factor']]
                    require(model.assignment[site] == space,
                            'Charge operator space differs from the assigned factor space.')
                    values = diagonal(space, operator)
                    # Periodic aliases are repeated summands, not distinct sites
                    # or an implicit set. Preserve their declared multiplicity.
                    rows[site] = tuple(a+b for a, b in zip(rows[site], values)) if site in rows else values
            value = evaluate(condition['value'], context)
            require(isinstance(value, sp.Expr) and value.is_Rational is True,
                    'A fixed charge value must be an exact rational number.')
            scale = math.lcm(*(int(q.q) for values in rows.values() for q in values))
            require(modulus == 1 or scale == 1, 'Modular charges require integer local eigenvalues.')
            scaled_target = value*scale
            require(scaled_target.is_Integer is True,
                    'This finite size does not give an integral charge in the declared local units; do not round the filling.')
            rows = {site: tuple(int(q*scale) for q in values) for site, values in rows.items()}
            target = int(scaled_target) if modulus == 1 else int(scaled_target) % modulus
            yield ordinal, rows, target, modulus, value


def validate_conditions(model, conditions):
    """Check references and finite targets; conservation and support are separate."""
    for _ in _definitions(model, conditions):
        pass


def resolve_charges(model, conditions):
    """Return ordinary charges, target, moduli data, or None if unrestricted.

    Global sums and each retained local-domain occurrence become simultaneous
    columns in the existing numerical charge tables. Unlisted sites contribute
    zero. Native charge units are exact; neither H nor site coordinates change.
    """
    charges = None
    targets, moduli = [], []
    for _, rows, target, modulus, _ in _definitions(model, conditions):
        if charges is None:
            charges = [[[] for _ in range(model.spaces[name].dimension)] for name in model.assignment]
        for site, table in enumerate(charges):
            values = rows.get(site)
            for state, row in enumerate(table):
                row.append(0 if values is None else values[state])
        targets.append(target)
        moduli.append(modulus)
    return None if charges is None else {'charges': charges, 'target': targets, 'moduli': moduli}


def describe_conditions(model, conditions):
    """Render scope without guessing names, conservation, phase or solver blocks."""
    values = {}
    for ordinal, _, _, _, value in _definitions(model, conditions):
        values.setdefault(ordinal, set()).add(value)
    if not conditions['charges']:
        return 'No physical charge restriction is supplied. A computed symmetry block alone does not establish the unrestricted ground state.'
    lines = []
    for ordinal, condition in enumerate(conditions['charges']):
        if 'domain' in condition:
            domain = model.domains[condition['domain']]
            quantity = ' + '.join(f'{space}.{operator}@{member}' for space, operator, member in condition['sum'])
            targets = ', '.join(str(x) for x in sorted(values.get(ordinal, ())))
            lines.append(f"Each occurrence of domain {condition['domain']}: {quantity}; "
                         f"{len(domain['records'])} retained equations, {len(domain['omitted'])} omitted by its boundary policy; "
                         f"finite target values: {targets or 'none (no equations)'}. "
                         'The declared expression binds each target to its occurrence.')
        else:
            quantity = ' + '.join(f'sum of {space}.{operator} over factors assigned {space}'
                                  for space, operator in condition['sum'].items())
            lines.append(f'{quantity} = {next(iter(values[ordinal]))}.')
        if condition.get('modulus', 1) != 1:
            lines[-1] += f" Equality is modulo {condition['modulus']}."
    lines.append('These are physical restrictions, not suggested solver blocks. Reevaluate the same expressions for each selected size; never round their targets.')
    return '\n'.join(lines)
