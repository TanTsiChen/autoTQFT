"""Import in each check. Darwin time -l sometimes cannot read kern.clockrate."""
import atexit, resource, signal, sys
signal.alarm(850)
@atexit.register
def memory():
    ru = resource.getrusage(resource.RUSAGE_SELF)
    print('getrusage peak RSS (bytes):', ru.ru_maxrss * (1 if sys.platform == 'darwin' else 1024),file=sys.stderr)
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    if child.ru_maxrss:
        print('child peak RSS (native units):',child.ru_maxrss,file=sys.stderr)
