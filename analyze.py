"""One paid analysis per invocation. Reopen replay.html for free."""
import hashlib, json, math, os, sys, time
from pathlib import Path
import requests

API = "https://api.openai.com/v1/"
PROMPT = """Reconstruct this single fixed-camera tennis rally. Use video_read for both
sound and vision. Reinspect impacts at higher fps. Use court lines, player swings,
racket sounds and bounces, allowing for sound delay. Return ONLY JSON like
{"points":[[0.25,0.51,0.65,0.2,8,1.1,"hit"]],"notes":"limitations"}.
Each row is [seconds, image u, image v, court x, court y, ball center z, event].
u,v are fractions from top left of the original image. Court metres from net
center, x positive camera right, y positive toward camera, z above ground.
Baselines +/-11.885, doubles sidelines +/-5.485, singles +/-4.115.
Sample about every 0.08 seconds, including precise hit, bounce and net crossing
times with event "hit", "bounce" or "net" respectively, otherwise "". At net y=0.
Use strict increasing times. Estimate physically plausible arcs. Omit uncertain
intervals, report limitations in notes. If unusable return empty points.
Include two more keys in the same JSON object:
"sounds": array of [start_seconds,end_seconds,kind] for each audible event.
Use exact kinds hit, bounce, squeak, grunt, crowd, commentary. Time the audio
independently of visual contact. Listen to the full soundtrack. Use [] for silence.
"chapters": up to three [seconds,short_title] pairs starting at 0, in order.
Describe actual play. Never fabricate missing sounds or chapters."""
def cost(u):
    n, out = u['input_tokens'], u['output_tokens']
    cached = u.get('input_tokens_details', {}).get('cached_tokens', 0)
    a,b,c = (16,.8,60) if n > 272000 else (8,.4,40)
    return ((n-cached)*a + cached*b + out*c)/1e6

def validate(data):
    for start,end,kind in data.get("sounds", []):
        if not (0 <= start <= end and math.isfinite(end) and kind in
                ("hit","bounce","squeak","grunt","crowd","commentary")):
            raise ValueError("Invalid sound")
    for t,title in data.get("chapters", []):
        if not (math.isfinite(t) and t >= 0 and isinstance(title,str)):
            raise ValueError("Invalid chapter")
    last = -1
    for t,u,v,x,y,z,event in data['points']:
        if not (all(math.isfinite(i) for i in (t,u,v,x,y,z)) and
                0 <= t > last and 0 <= u <= 1 and 0 <= v <= 1 and z >= 0
                and event in ('','hit','bounce','net')):
            raise ValueError("Invalid trajectory row at " + str(t))
        last = t
    if len(data['points']) < 2:
        raise ValueError(data.get('notes','Too few points'))

def render(response, digest):
    if response['status'] != 'completed':
        raise ValueError('Incomplete response. Inspect receipt.json')
    content = ''.join(part['text'] for item in response['output']
                      for part in item.get('content',[]) if part['type']=='output_text')
    data = json.loads(content.strip().removeprefix('```json').strip('`'))
    validate(data)
    # The existing manual viewer uses positive y toward the far baseline.
    manual = dict(points=[[t,u,v,x,-y,z] for t,u,v,x,y,z,_ in data['points']],
                  events=[[t,k,end-t] for t,end,k in data.get('sounds',[])],
                  chapters=data.get('chapters',[]))
    Path('rally.json').write_text(json.dumps(manual),encoding='utf8')
    data.update(digest=digest, usd=cost(response['usage']))
    template = Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
    Path('replay.html').write_text(template.replace('/*DATA*/null',
        json.dumps(data,allow_nan=False).replace('<',r'\u003c')),encoding='utf8')

def main(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    receipt = Path('receipt.json')
    if receipt.exists():
        saved = json.loads(receipt.read_text(encoding='utf8'))
        if saved['digest'] != digest:
            sys.exit('Use a separate working directory for each clip.')
        return render(saved['response'],digest)
    headers = {'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']}
    start = time.monotonic()
    with path.open('rb') as f:
        upload = requests.post(API+'files',headers=headers,data={'purpose':'user_data'},
            files={'file':('rally.mp4',f,'video/mp4')},timeout=180)
    upload.raise_for_status()
    fid = upload.json()['id']
    print('Uploaded',fid,flush=True)
    try:
        res = requests.post(API+'responses',headers=headers,timeout=1200,json={
            'model':'gpt-6.3-astra','store':False,'service_tier':'default',
            'tools':[{'type':'video_read','execution':'server'}],
            'input':[{'role':'user','content':[
                {'type':'input_video_reference','execution':'server','file_id':fid},
                {'type':'input_text','text':PROMPT}]}]})
        if not res.ok:
            sys.exit(res.text[:800])
        response = res.json()
        receipt.write_text(json.dumps(dict(response=response,digest=digest,
            seconds=time.monotonic()-start),indent=2),encoding='utf8')
        print('Estimated USD',round(cost(response['usage']),5))
        render(response,digest)
    finally:
        try:
            requests.delete(API+'files/'+fid,headers=headers,timeout=30).raise_for_status()
        except requests.RequestException:
            print('Check file deletion in OpenAI dashboard:',fid)

if __name__ == '__main__':
    main(Path(sys.argv[1]))
