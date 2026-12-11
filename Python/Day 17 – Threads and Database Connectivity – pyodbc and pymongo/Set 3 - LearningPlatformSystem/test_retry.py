import unittest
from unittest.mock import patch, Mock
from pymongo.errors import ConnectionFailure
from connections import retry, DatabaseUnavailable

class RetryTests(unittest.TestCase):
    @patch('connections.time.sleep')
    def test_recovery(self, sleep):
        action = Mock(side_effect=[ConnectionFailure('secret'),42])
        self.assertEqual(retry(action),42)
        self.assertEqual(action.call_count,2)

    @patch('connections.time.sleep')
    def test_exhaustion(self, sleep):
        action = Mock(side_effect=ConnectionFailure('secret'))
        with self.assertRaises(DatabaseUnavailable) as error:
            retry(action)
        self.assertNotIn('secret',str(error.exception))
        self.assertEqual(action.call_count,3)

if __name__ == '__main__':
    unittest.main()
