import unittest
from .test_study_review import ACCOUNT, T, prepared, quotes, consume
from .study_review import assess, CRASH


def sample(d, parent=None, ok=True):
    results = consume(ACCOUNT,"A",T,prepared(),quotes(1000),{}, {})["results"]
    for row in results.values():
        row.update(flat=True, ready=True)
    return dict(day=d, parent=parent, id=d, verified=ok, results=results)


class Lanes(unittest.TestCase):
    def test_limit_and_retry(self):
        from unittest.mock import Mock
        from .study_lab import schedule
        pool = Mock()
        active, retry = {}, {}
        queue = [("trend",("a",)),("trend",("b",)),("paired",("c",))]
        schedule(pool,active,retry,queue,1,1)
        self.assertFalse(active)
        schedule(pool,active,retry,queue,1,20*1024**3)
        self.assertEqual(len(active),2)
        pool.submit.return_value.done.return_value = True
        pool.submit.return_value.exception.return_value = ValueError()
        schedule(pool,active,retry,queue,2,20*1024**3)
        self.assertEqual(active["trend"][0],("b",))
        self.assertEqual(len(retry),2)


class Credit(unittest.TestCase):
    def report(self, *rows):
        return assess({(ACCOUNT,"A"):list(rows)}, {})[ACCOUNT+"/A"]

    def test_start(self):
        bad = sample(T,ok=False)
        self.assertEqual(self.report(bad,sample(T+1,T))["development"],0)
        self.assertEqual(self.report(bad,sample(T+1))["development"],1)
        self.assertEqual(self.report(sample(CRASH),sample(T),sample(T+1,T))["development"],2)
        self.assertEqual(self.report(sample(T),sample(T+2))["development"],1)
        self.assertEqual(self.report(sample(T),sample(T+1,T,False),sample(T+2))["development"],1)
