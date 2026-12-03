import os
import tempfile
import unittest

os.environ['TASKS_DATABASE'] = os.path.join(tempfile.mkdtemp(), 'test.db')

import app as app_module  # noqa: E402
import database_connector as db  # noqa: E402


class CrudTest(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()

    def test_crud(self):
        new_id = db.insert_item({'title': "Лаба O'Neil", 'description': 'x',
                                 'status': 'new', 'priority': 'high'})
        self.assertEqual(db.get_item_by_id(new_id)['title'], "Лаба O'Neil")
        self.assertTrue(db.update_item(new_id, {'title': 'Лаба', 'description': '',
                                                'status': 'done', 'priority': 'low'}))
        self.assertEqual(db.get_item_by_id(new_id)['status'], 'done')
        self.assertTrue(db.delete_item(new_id))
        self.assertIsNone(db.get_item_by_id(new_id))

    def test_routes(self):
        r = self.client.post('/add', data={'title': 'Test', 'description': '',
                                           'status': 'new', 'priority': 'normal'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.post('/add', data={'title': ' '}).status_code, 400)
        self.assertEqual(self.client.get('/delete/1').status_code, 405)
        self.assertEqual(self.client.get('/edit/9999').status_code, 404)


if __name__ == '__main__':
    unittest.main()
