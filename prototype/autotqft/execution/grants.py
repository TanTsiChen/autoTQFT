"""Continuity of operator file grants across an explicit transport handoff."""


def _command(value):
    return (isinstance(value, list) and bool(value)
            and all(isinstance(part, str) and part and '\0' not in part for part in value)
            and value[0].startswith('/'))


def _same(left, right):
    """Compare JSON permissions without treating a Boolean as a numeric grant."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_same(value, right[key]) for key, value in left.items())
    if isinstance(left, list):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


def continuation(previous, current):
    """Keep permissions fixed; an operator may explicitly replace their route.

    This does not move files or jobs or establish their identity/availability.
    The operator must qualify the same file owner, or finish an explicit idle
    owner handoff, before authorizing a new transport. Historical grants stay
    immutable. Origins may include earlier transports for episode-level checks.
    """
    if _same(previous, current):
        return True
    if not isinstance(previous, dict) or not isinstance(current, dict):
        return False
    before, after = previous.get('remote'), current.get('remote')
    if not isinstance(before, dict) or not isinstance(after, dict):
        return False
    origins = after.get('previous_commands')
    if (not _command(before.get('command')) or not _command(after.get('command'))
            or not isinstance(origins, list) or not origins
            or not all(_command(command) for command in origins)
            or before['command'] not in origins):
        return False

    def permissions(grants):
        return {**grants, 'remote': {key: value for key, value in grants['remote'].items()
                                   if key not in ('command', 'previous_commands')}}
    return _same(permissions(previous), permissions(current))


if __name__ == '__main__':
    import json
    import sys
    before, after = json.load(sys.stdin)
    print(json.dumps(continuation(before, after)))
