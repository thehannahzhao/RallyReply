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

Use Python 3.11+ in the cloned repository. The browser alone cannot start API analysis. Get a [project key](https://platform.openai.com/api-keys) with billing and Astra access. This workflow sends the clip to OpenAI and can incur charges. Only use authorized footage.

```sh
python -m pip install requests
python analyze.py --demo
```

The demo downloads [OpenAI’s original sample](https://developers.openai.com/api/docs/guides/tools-video-understanding) as openai-tennis.mp4. For your own clip run `python analyze.py hannah.mp4`. Use python3 on Mac or py on Windows if needed.

Paste your key in the hidden terminal prompt and press Enter. Nothing appears as you paste. The script uses OPENAI_API_KEY automatically if set. Never share or commit keys. The script requests file deletion after processing. Check the OpenAI dashboard if interrupted.

Open replay.html in the printed runs folder and select the same MP4. Alternatively open index.html and load that MP4 and rally.json. Each clip has its own folder. Repeat runs reuse receipt.json without another upload. Older receipts in the repository root are not detected automatically. For those, open your existing replay directly to avoid another charge.

### Verification and cost
Synthetic tests cover rate arithmetic, invalid timestamps and HTML escaping. Live API and real footage accuracy remain unverified. Check notes, compare visible bounces and hits manually, count misses and log review time. The center strap reference subtracts 0.914 m from ball center height and ignores net curvature and ball radius. Never use for line calls.

[Standard pricing](https://developers.openai.com/api/docs/models/gpt-6.3-astra) assumed in USD per million tokens for input / cached input / output is 8 / 0.40 / 40, or 16 / 0.80 / 60 above 272k input. Verify rates and reconcile all attempts with billing. Reads can repeat. Separate storage, taxes, retries, local compute and review time are outside the script estimate.


The script also writes `rally.json` for import into the original `index.html` player. It converts the court direction and sound durations automatically. Keep generated files private.
