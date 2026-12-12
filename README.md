# RallyReply

An independent tennis replay experiment inspired by [OpenAI’s Astra demonstration](https://openai.com/index/introducing-gpt-6-3-astra/). One video, a yellow trail, a rotatable perspective projection, an overhead bounce map and six sound lanes.

## Replay your own rally

1. Download the repository ZIP, extract it and open index.html in a modern browser. No install, server or API key. Choose a short MP4 with audio, ideally 10–20 seconds from a stationary camera showing both baselines.
2. Choose **Get Astra prompt**. Copy the highlighted text and attach the exact clip in a video-capable Astra chat. Only upload footage you have permission to share. Keep private recordings out of this public repo.
3. Paste the JSON response without code fences into the lower box and click **Apply changes**, or save it as a .json file and use **Load analysis**. The browser itself sends nothing. Changes live in memory only.
4. Scrub to each contact. Compare the yellow dot with the ball, click sounds to listen and check orange bounce marks against court lines. Correct the JSON if necessary. Record the replay with your screen recorder.

## How it works

Astra is asked to estimate positions and identify sounds. This HTML, JavaScript and Canvas player uses video time to interpolate samples up to 350 ms apart and project metre coordinates onto a regulation court. It cannot infer positions from a video alone. A single camera leaves depth ambiguous. Treat heights and bounces as estimates, unsuitable for line calls. Missing detections, blur and camera movement can invalidate a track.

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
