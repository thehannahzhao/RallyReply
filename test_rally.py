from contextlib import chdir
import unittest, tempfile, os
from analyze import cost, validate, render, json, Path

class Tests(unittest.TestCase):
    def test_price(self):
        self.assertAlmostEqual(cost(dict(input_tokens=1656,output_tokens=0)),.013248)
    def test_bad_order(self):
        with self.assertRaises(ValueError):
            validate(dict(points=[[1,0,0,0,0,0,'']]*2))
    def test_render(self):
        old=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            try:
                os.chdir(d)
                text=json.dumps(dict(sounds=[[.25,.5,'hit']],points=[[0,.2,.2,0,1,1,'hit'],[.1,.3,.3,0,0,2,'net']],notes='</script>'))
                render(dict(status='completed',usage=dict(input_tokens=500,output_tokens=50),
                    output=[dict(content=[dict(type='output_text',text=text)])]),'abc')
                manual=json.loads(Path('rally.json').read_text())
                self.assertEqual(manual['points'][0],[0,.2,.2,0,-1,1])
                self.assertEqual(manual['events'],[[.25,'hit',.25]])
                self.assertEqual(Path('replay.html').read_text().count('</script>'),1)
            finally:
                os.chdir(old)
    def test_sounds(self):
        sample=dict(points=[[0,.2,.2,0,1,1,'hit'],[.1,.3,.3,0,0,2,'net']],
                    sounds=[[0,.1,'hit']],chapters=[[0,'Serve']])
        validate(sample)
        sample['sounds']=[[1,.5,'hit']]
        with self.assertRaises(ValueError):
            validate(sample)

    def test_key(self):
        from unittest.mock import patch
        from analyze import api_key
        with patch.dict(os.environ, OPENAI_API_KEY=''), patch('getpass.getpass',return_value=' local ') as prompt:
            self.assertEqual(api_key(),'local')
            prompt.return_value=''
            with self.assertRaises(SystemExit):
                api_key()
        with patch.dict(os.environ,OPENAI_API_KEY='configured'):
            self.assertEqual(api_key(),'configured')

    def test_invalid_key(self):
        from unittest.mock import Mock
        from analyze import check_response
        response=Mock(ok=False,status_code=401)
        response.json.return_value={'error':{'code':'invalid_api_key'}}
        with self.assertRaisesRegex(SystemExit,'401'):
            check_response(response)

    def test_paid_flow_and_cache_with_mock_api(self):
        from unittest.mock import patch, Mock
        from analyze import main
        clip=Path('sample.mp4')
        result=dict(status='completed',usage=dict(input_tokens=20,output_tokens=30),
            output=[dict(content=[dict(type='output_text',text=json.dumps(
                dict(points=[[0,.2,.2,0,1,1,'hit'],[.1,.3,.3,0,0,2,'net']])))])])
        with tempfile.TemporaryDirectory() as folder, chdir(folder), patch('analyze.requests') as http, patch('getpass.getpass',return_value='test-only') as prompt, patch.dict(os.environ,OPENAI_API_KEY=''):
            clip.write_bytes(b'test')
            http.post.side_effect=[Mock(json=lambda:dict(id='file-test')),Mock(json=lambda:result)]
            main(clip)
            main(clip)
            prompt.assert_called_once()
            self.assertEqual(http.post.call_count,2)
            http.delete.assert_called_once()
            self.assertTrue(Path('replay.html').exists())
