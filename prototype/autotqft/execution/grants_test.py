"""Transport changes cannot enlarge or silently replace scientific grants."""
import copy
import unittest

from autotqft.execution.grants import continuation, time_allocation, time_continuation


class GrantContinuationTest(unittest.TestCase):
    def setUp(self):
        self.before = dict(workspace='/received/science', python='/control/python',
            read_paths=['/selected/input'], runtime_paths=['/control/runtime'],
            remote=dict(workspace='/shared/science', read_paths=['/shared/input'],
                        command=['/usr/bin/ssh', 'first.example.invalid', 'file-owner']))
        self.after = copy.deepcopy(self.before)
        self.after['remote'].update(command=['/usr/bin/ssh', 'second.example.invalid', 'file-owner'],
                                   previous_commands=[self.before['remote']['command']])

    def test_explicit_transport_handoff_retains_all_permission_fields_and_origins(self):
        original = copy.deepcopy(self.before)
        self.assertTrue(continuation(self.before, self.before))
        self.assertTrue(continuation(self.before, self.after))
        third = copy.deepcopy(self.after)
        third['remote']['previous_commands'].append(third['remote']['command'])
        third['remote']['command'] = ['/usr/bin/ssh', 'third.example.invalid', 'file-owner']
        self.assertTrue(continuation(self.before, third))
        self.assertTrue(continuation(self.after, third))
        self.assertFalse(continuation(third, self.before))
        self.assertEqual(self.before, original)

    def test_unapproved_or_malformed_transport_change_is_refused(self):
        for origins in (None, [], [['/usr/bin/ssh', 'wrong.example.invalid']], ['not-an-argv'],
                        [['relative-program']], [['/control/program', '\0']]):
            with self.subTest(origins=origins):
                value = copy.deepcopy(self.after)
                value['remote']['previous_commands'] = origins
                self.assertFalse(continuation(self.before, value))
        for command in (None, [], ['relative-program'], ['/control/program', '\0']):
            value = copy.deepcopy(self.after)
            value['remote']['command'] = command
            self.assertFalse(continuation(self.before, value))

    def test_transport_authorization_cannot_change_other_grants(self):
        changes = [
            ('workspace', '/other/science'), ('python', '/other/python'),
            ('read_paths', ['/other/input']), ('runtime_paths', ['/other/runtime']),
            ('environment', {'EXTRA': 'changed'}), ('pbs', {'work_root': '/other/jobs'}),
        ]
        for key, value in changes:
            with self.subTest(key=key):
                changed = copy.deepcopy(self.after)
                changed[key] = value
                self.assertFalse(continuation(self.before, changed))
        for key, value in [('workspace', '/other/science'), ('read_paths', ['/other/input']),
                           ('unrecognized_permission', True)]:
            changed = copy.deepcopy(self.after)
            changed['remote'][key] = value
            self.assertFalse(continuation(self.before, changed))
        self.assertFalse(continuation({k:v for k,v in self.before.items() if k != 'remote'}, self.after))
        self.assertFalse(continuation(dict(self.before, execution_limit=1),
                                      dict(self.before, execution_limit=True)))
        self.assertFalse(continuation(dict(self.before, execution_limit=1),
                                      dict(self.after, execution_limit=True)))

    def test_time_renewal_preserves_origin_history_and_all_other_permissions(self):
        original = dict(started_at=10, deadline=20, previous_deadlines=[])
        renewed = dict(started_at=10, deadline=30, previous_deadlines=[20])
        before = dict(self.before, time_allocation=original)
        self.assertTrue(continuation(self.before, before))
        self.assertTrue(continuation(before, dict(self.before, time_allocation=renewed)))
        self.assertTrue(continuation(before, dict(self.after, time_allocation=renewed)))
        for value in (None, original | {'started_at': 11}, renewed | {'previous_deadlines': []}):
            self.assertFalse(continuation(before, dict(self.before, time_allocation=value)))
        self.assertFalse(time_continuation(renewed, original))
        self.assertFalse(continuation(before, dict(self.before, workspace='/changed', time_allocation=renewed)))
        copy_of_allocation = time_allocation(renewed)
        copy_of_allocation['previous_deadlines'].append(40)
        self.assertEqual(renewed['previous_deadlines'], [20])

    def test_invalid_time_selection_is_not_accepted_even_when_unchanged(self):
        valid = dict(started_at=10, deadline=20, previous_deadlines=[])
        for allocation in ([20], {}, valid | {'extra': 1}, valid | {'previous_deadlines': '10'},
                           valid | {'previous_deadlines': [30]}, valid | {'deadline': 10},
                           *(valid | {'deadline': x} for x in (True, '20', -1, float('nan'), float('inf'), 10**400))):
            with self.subTest(allocation=allocation):
                with self.assertRaises(ValueError): time_allocation(allocation)
                grants = dict(self.before, time_allocation=allocation)
                with self.assertRaises(ValueError): continuation(grants, grants)


if __name__ == '__main__':
    unittest.main()
