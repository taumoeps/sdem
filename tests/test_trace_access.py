"""FT-16: an application element and the data it uses. The full trace walks ACCESSED_BY both ways — an element reaches its data
(ACCESSES) — but a path that takes the new hop takes no other access link, so no trace runs from one application to another through
their data; every path there was is still there; --direct-only is the approved links alone (FT-03). On SDEM's own clinic example (no
sdem-bian needed), and on a banking design (sdem-bian's)."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'tests'))
from needs import bian as _needs_bian, EXAMPLES  # noqa: E402

CLINIC = ROOT / 'examples' / '0.20' / 'clinic-appointments'
ACCESS = ('ACCESSES', 'ACCESSED_BY')


def graph(ws):
    from sdem import profile, store as _store
    profile.activate_from(ws)
    return _store.GraphReader.from_store(str(Path(ws) / 'graph')).fg


def paths(node, path=()):
    for c in node.get('children') or []:
        p = path + ((c['via']['relationship'], c['node']['id']),)
        yield p
        yield from paths(c['node'], p)


class Clinic(unittest.TestCase):
    def setUp(self):
        from sdem import profile
        self.kept = profile.kept(); self.kept.__enter__()
        self.fg = graph(CLINIC)

    def tearDown(self): self.kept.__exit__(None, None, None)

    def test_an_application_reaches_the_data_it_uses(self):
        first = {(r, i) for p in paths(self.fg.trace('APP-SCHED', 'down', ('approved',), True)) for r, i in p[:1]}
        self.assertIn(('ACCESSES', 'DE-APPT'), first); self.assertIn(('ACCESSES', 'DE-SLOT'), first)

    def test_no_path_takes_another_access_link_after_the_new_hop(self):
        for start in ('APP-SCHED', 'APP-NOTIFY', 'APP-REGISTRY', 'APP-PORTAL', 'BSV-BOOKING', 'BO-APPT'):
            for d in ('down', 'up'):
                for p in paths(self.fg.trace(start, d, ('approved',), True)):
                    rels = [r for r, _ in p]
                    if 'ACCESSES' in rels:
                        after = rels[rels.index('ACCESSES') + 1:]
                        self.assertFalse(any(r in ACCESS for r in after), f'{start} {d}: {p}')

    def test_direct_only_is_the_approved_links_alone(self):
        ids = {i for p in paths(self.fg.trace('APP-SCHED', 'down', ('approved',), False)) for _, i in p}
        self.assertNotIn('DE-APPT', ids)   # ACCESSED_BY points from the data: not a direct link down from the application

    def test_every_record_reaches_every_layer(self):   # MID-05, with FT-16
        from sdem.model_health import integrity_check
        v = {r['id']: r for r in integrity_check(CLINIC)['rules']}
        self.assertEqual(v['MID-05']['status'], 'met', v['MID-05']['evidence'])


@_needs_bian
class BankingKeepsItsPaths(unittest.TestCase):   # a design whose module reached its parts by a path FT-16 first crossed
    def test_the_ledger_keeps_its_parts_and_gains_its_data(self):
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp, True)
        ws = tmp / 'ws'; shutil.copytree(EXAMPLES / '0.20' / 'legacy-core-ledger', ws, ignore=shutil.ignore_patterns('graph'))
        subprocess.run([sys.executable, '-m', 'sdem', 'build', '--workspace', str(ws), '--out', str(ws / 'graph')], check=True, capture_output=True)
        from sdem import profile
        with profile.kept():
            fg = graph(ws)
            ids = {i for p in paths(fg.trace('APP-LEDGER', 'down', ('approved',), True)) for _, i in p}
        self.assertTrue({'IFC-ACCT', 'OP-GetAccount'} <= ids)   # what it reached before
        self.assertIn('ENT-ACCOUNT', ids)                       # the data it uses, now


if __name__ == '__main__':
    unittest.main()
