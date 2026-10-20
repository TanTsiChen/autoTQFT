"""Small solver-independent reverse-unit-propagation certificate checker.

Deletion lines may be ignored: every accepted addition is a consequence of
the original CNF, so retaining previously proved clauses is sound.  No SAT
solver or search is used.  The final empty clause must itself pass RUP.
"""
from pathlib import Path
import argparse
import os


class Checker:
    def __init__(self, variables):
        self.variables = variables
        self.clauses = []
        self.watch = [[] for _ in range(2*variables+2)]
        self.units = []
        self.assignment = [0]*(variables+1)
        self.empty = False

    @staticmethod
    def index(literal):
        return 2*abs(literal)+int(literal < 0)

    def add(self, literals):
        clause = list(dict.fromkeys(literals))
        assert all(0 < abs(x) <= self.variables for x in clause)
        if any(-x in clause for x in clause):
            return
        if not clause:
            self.empty = True
        elif len(clause) == 1:
            self.units.append(clause[0])
        else:
            index = len(self.clauses)
            self.clauses.append(clause)
            self.watch[self.index(clause[0])].append(index)
            self.watch[self.index(clause[1])].append(index)

    def rup(self, clause):
        if self.empty:
            return True
        queue = []
        assignment = self.assignment
        def value(literal):
            return assignment[abs(literal)]*(1 if literal > 0 else -1)
        def push(literal):
            if value(literal) < 0:
                return False
            if value(literal) == 0:
                assignment[abs(literal)] = 1 if literal > 0 else -1
                queue.append(literal)
            return True
        try:
            for literal in self.units+[-x for x in clause]:
                if not push(literal):
                    return True
            head = 0
            while head < len(queue):
                false = -queue[head]
                head += 1
                bucket = self.watch[self.index(false)]
                cursor = 0
                while cursor < len(bucket):
                    index = bucket[cursor]
                    row = self.clauses[index]
                    if row[1] == false:
                        row[0], row[1] = row[1], row[0]
                    assert row[0] == false
                    if value(row[1]) > 0:
                        cursor += 1
                        continue
                    alternative = next((k for k in range(2,len(row)) if value(row[k]) >= 0), None)
                    if alternative is not None:
                        row[0], row[alternative] = row[alternative], row[0]
                        bucket[cursor] = bucket[-1]
                        bucket.pop()
                        self.watch[self.index(row[0])].append(index)
                    else:
                        if not push(row[1]):
                            return True
                        cursor += 1
            return False
        finally:
            for literal in queue:
                assignment[abs(literal)] = 0


def verify(cnf, proof):
    checker = None
    expected = 0
    read = 0
    for line in Path(cnf).read_text().splitlines():
        if not line or line.startswith('c'):
            continue
        if line.startswith('p '):
            _, kind, variables, expected = line.split()
            assert kind == 'cnf'
            checker = Checker(int(variables))
            expected = int(expected)
        else:
            values = list(map(int,line.split()))
            assert values[-1] == 0 and 0 not in values[:-1]
            checker.add(values[:-1])
            read += 1
    assert read == expected
    additions = deletions = 0
    ended = False
    for number, line in enumerate(Path(proof).read_text().splitlines(),1):
        if not line:
            continue
        if line.startswith('d '):
            deletions += 1
            continue
        values = list(map(int,line.split()))
        assert values[-1] == 0 and 0 not in values[:-1]
        clause = values[:-1]
        assert checker.rup(clause), ('not RUP',number,clause)
        checker.add(clause)
        additions += 1
        if not clause:
            ended = True
    assert ended, 'No verified empty clause'
    return dict(rup_additions_verified=additions, deletion_lines_ignored=deletions,
                empty_clause_verified=ended, verifier='independent Python watched-literal unit propagation')


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('cnf')
    parser.add_argument('proof')
    args = parser.parse_args()
    print(verify(args.cnf,args.proof))


if __name__ == '__main__':
    main()
