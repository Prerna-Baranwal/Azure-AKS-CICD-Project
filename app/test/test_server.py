import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import Handler, TASKS

class TaskBoardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.httpd.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        TASKS.clear()

    def test_health(self):
        self.assertEqual(urllib.request.urlopen(self.url+'/healthz').status, 200)

    def test_create_and_read_task(self):
        data=json.dumps({'title':'Learn AKS'}).encode()
        req=urllib.request.Request(self.url+'/api/tasks', data=data, headers={'Content-Type':'application/json'})
        self.assertEqual(urllib.request.urlopen(req).status,201)
        tasks=json.load(urllib.request.urlopen(self.url+'/api/tasks'))
        self.assertEqual(tasks[0]['title'],'Learn AKS')

    def test_bad_task(self):
        req=urllib.request.Request(self.url+'/api/tasks',data=b'{"title":""}',headers={'Content-Type':'application/json'})
        with self.assertRaises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req)
        self.assertEqual(exc.exception.code, 400)

if __name__=='__main__': unittest.main()
