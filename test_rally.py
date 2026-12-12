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
