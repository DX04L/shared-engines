import io,unittest,hashlib
from PIL import Image
from preview import app
from repertoire import MOE,repertoire
from check_release import BASE
from pathlib import Path

class PreviewTests(unittest.TestCase):
    def test_sources(self):
        for font in [BASE,BASE.replace('Sans','Serif'),BASE.replace('Sans','Serif').replace('Regular','Bold')]:
            self.assertTrue(Path(font).exists())
        self.assertEqual(hashlib.sha256((MOE+'\n').encode()).hexdigest(),'a721a1a5ccf5a04d62dd3c7c62e1c7ccb2b9df341b8e38a06afe881669bfeb53')
        self.assertEqual(len(set(repertoire('extended'))),13000)

    def test_private_jobs(self):
        client=app.test_client()
        self.assertEqual(client.get('/job').status_code,404)
        self.assertEqual(client.get('/job?font=1').status_code,404)
        self.assertEqual(client.post('/job?scope=proof').status_code,403)
        self.assertEqual(client.get('/').headers['Cache-Control'],'no-store')
        headers={'X-Studio':'confirm','Content-Type':'image/png'}
        self.assertEqual(client.post('/job?scope=moe',data=b'broken',headers=headers).status_code,400)
        buf=io.BytesIO()
        Image.new('L',(2401,30)).save(buf,'PNG')
        self.assertEqual(client.post('/job?scope=moe',data=buf.getvalue(),headers=headers).status_code,413)
