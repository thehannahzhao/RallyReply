# RallyReply

An independent tennis replay experiment inspired by [OpenAI’s Astra demonstration](https://openai.com/index/introducing-gpt-6-3-astra/). One video, a yellow trail, a rotatable perspective projection, an overhead bounce map and six sound lanes.

[Run automatic analysis with the Astra API](#astra-api) · Requires paid API access.

## Quick start · manual tracing for US$0 in API fees

Download [the ZIP](https://github.com/thehannahzhao/RallyReply/archive/refs/heads/main.zip), extract and double-click index.html in Chrome. Or run these commands with Git and Python 3 installed and visit http://127.0.0.1:8000

```sh
git clone https://github.com/thehannahzhao/RallyReply.git
cd RallyReply
python3 -m http.server 8000 --bind 127.0.0.1
```

1. Choose a short video (maximum 60 seconds, 150 MB). Use a fixed centred camera behind the baseline with all four doubles corners in view.
2. Pause on a clear frame. Under the player click **Mark court**, then click far left, far right, near right and near left in the video.
3. Enter camera height and distance behind the baseline in metres. Seek to the first contact and choose **Trace ball**. Set the estimated ball height below camera height, then click the ball on the original video. Each click advances 0.1 seconds. Set height to zero for a bounce. Use **Undo point** for mistakes.
4. Choose **Finish tracing**, scrub back and play. **Full path** shows the entire rally with a bright moving trail. **Short trail** shows only recent motion. Gaps over 0.35 seconds are left disconnected. Use **Save JSON** to reuse with **Load analysis** and the same video.
5. Drag the 3D court horizontally to rotate or vertically to tilt, even during playback. Use **Reset** to restore the camera. Keyboard users can focus the court and use arrows and Home.

Manual tracing uses your height estimates and camera measurements. No AI or upload is required.

## Optional automatic scan

After marking the court, expand **Optional automatic scan** and choose **Analyse locally**. This replaces the current path. Save manual edits first.
Review the overlay before sharing. Repeat with a clearer clip if it follows clothing or court signs.

Local mode samples at 20 Hz and scores moving yellow pixels. It projects through a calibrated court plane using the camera position. Vertical reversals suggest possible bounces. Height assumes a 4.9 m/s vertical launch, capped at 1.225 m even when no bounce is detected. Treat 3D as illustrative only. Audio peaks mark sudden changes, including background noise. Use the optional workflow below for semantic sound labels and chapters. No footage leaves the browser in local mode.

## Optional Astra workflow

1. Download the repository ZIP, extract it and open index.html in a modern browser. No install, server or API key. Choose a short MP4 with audio, ideally 10–20 seconds from a stationary camera showing both baselines.
2. Choose **Get Astra prompt**. Copy the highlighted text and attach the exact clip in a video-capable Astra chat. Only upload footage you have permission to share. Keep private recordings out of this public repo.
3. Paste the JSON response without code fences into the lower box and click **Apply changes**, or save it as a .json file and use **Load analysis**. The browser itself sends nothing. Changes live in memory only.
4. Scrub to each contact. Compare the yellow dot with the ball, click sounds to listen and check orange bounce marks against court lines. Correct the JSON if necessary. Record the replay with your screen recorder.

## How it works

In the optional workflow Astra is asked to estimate positions and identify sounds. This HTML, JavaScript and Canvas player uses video time to interpolate samples up to 350 ms apart and project metre coordinates onto a regulation court. A single camera leaves depth ambiguous. Treat heights and bounces as estimates, unsuitable for line calls. Missing detections, blur and camera movement can invalidate a track.

Example format for testing only (use a clip longer than one second)

~~~json
{
  "points": [[0,0.5,0.5,0,0,1],[0.1,0.52,0.55,0.3,1,0]],
  "events": [[0.1,"bounce",0.08]],
  "chapters": [[0,"Start"]]
}
~~~

Points contain seconds, normalised image u and v from top left, then x right, y toward far baseline, z above ground in metres from court centre. Events contain seconds, type and duration in seconds. See the built-in prompt for all labels.

## Cost per usable rally

Local playback has zero API spend. A ChatGPT plan may cost money. For an API experiment log actual input, cached input, output, retries and any separate media charges. At launch rates, 10,000 uncached input and 5,000 output tokens would cost US$0.28 before extras. This is illustrative. The published US$0.26 LVBench figure is per benchmark answer. Divide total spend plus valued review time by the number of replays passing review.

## Astra API

1. Install Python 3.11+ and download or clone this repository. Open a terminal inside the folder containing analyze.py. Use python3 on Mac or py on Windows if needed.
2. Run `python -m pip install requests` then `python -m unittest`.
3. Copy one short, fixed, landscape H.264 MP4 with clear audio to this folder as hannah.mp4. Keep court lines visible. Only use footage you have permission to upload. The recording goes to OpenAI. The script requests file deletion afterward and sets store=false. Storage policies may still apply.
4. Use an API account with GPT-6.3 Astra video access and billing. Set OPENAI_API_KEY in the same shell. In bash use `read -rs -p "Key: " OPENAI_API_KEY; export OPENAI_API_KEY`. In PowerShell 7 use `$env:OPENAI_API_KEY = Read-Host -MaskInput "Key"`. Never commit keys.
5. Run `python analyze.py hannah.mp4`. This can incur charges. Keep the terminal open. If interrupted after upload, check Files in your OpenAI dashboard. A timeout can still incur costs.
6. Open replay.html in Chrome and select that same MP4. Press play. Click event buttons to seek. Compare hits to the soundtrack and bounces to court contact. If local file playback is restricted, serve only replay.html from a separate folder with python -m http.server 8000 --bind 127.0.0.1 and visit http://127.0.0.1:8000/replay.html.
7. receipt.json contains the raw response, usage and elapsed seconds. Keep it private. Repeating the command in this directory with the same clip reuses the receipt. For another clip run the script from another working directory using its full path. Invalid JSON or missing estimates may require inspecting the receipt. Moving it aside and rerunning incurs another request.

### Verification and cost
Synthetic tests cover rate arithmetic, invalid timestamps and HTML escaping. Live API and real footage accuracy remain unverified. Check notes, compare visible bounces and hits manually, count misses and log review time. The center strap reference subtracts 0.914 m from ball center height and ignores net curvature and ball radius. Never use for line calls.

[Standard pricing](https://developers.openai.com/api/docs/models/gpt-6.3-astra) assumed in USD per million tokens for input / cached input / output is 8 / 0.40 / 40, or 16 / 0.80 / 60 above 272k input. Verify rates and reconcile all attempts with billing. Reads can repeat. Separate storage, taxes, retries, local compute and review time are outside the script estimate.


The script also writes `rally.json` for import into the original `index.html` player. It converts the court direction and sound durations automatically. Keep generated files private.
