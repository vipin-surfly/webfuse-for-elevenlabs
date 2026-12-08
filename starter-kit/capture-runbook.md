# Record evidence, not a reconstruction

## Before the take
1. Deploy the entire guide/dist folder; open its practice.html URL inside Webfuse.
2. Import the kit, paste the canonical prompt, check the agent's publish/version workflow and start a new conversation.
3. In ElevenLabs Channels → Widget → Interface, choose Voice only or Voice + text. A conversation begun via Chat Mode is text-only. Check microphone permission and any embedding permission restrictions.
4. Make a short test call. Speak "Describe this page." Verify an audible reply. Record 5 seconds and play back the saved file to verify microphone and system audio.
5. Reset the practice page. Capture at a fixed window size, ideally 1920×1080. Keep the session foreground. Enable Inspector/audit evidence as appropriate and note conversation ID, session ID and timezone privately.

## Main take (keep the whole raw recording)
- Hold 3 seconds on the page and widget.
- Say: "Change my delivery address to 24 Example Lane, Demo City, 12345."
- Let the agent inspect, fill and read back the values. It must wait for your confirmation before Save address.
- Say: "Yes, save that address."
- Let it save, inspect the success notice and state the result. Hold 3 seconds.
- Stop recording, then verify that the file exists and both voices play back.

## Recovery take (separate clip)
- Reset the page; select "Replace fields before next save" before the task.
- Repeat the request. The first Save replaces DOM elements and requires a review; the agent should re-snapshot and retry with current targets, then verify success.
- A second test can select "Simulate next save failure". Record the actual failure and recovery; do not edit the failure into a fake successful run.

## Export
Export the real conversation/tool events available in ElevenLabs and corresponding Webfuse evidence. Fill trace-template.json using actual values, args, responses, timestamps and source filenames. Keep raw evidence private. Redact session links, secrets and customer data from the public copy.

## Editing contract
Deliver a 60–90 second H.264/AAC MP4, captioned customer request and tool milestones, plus the complete raw take. Label accelerated waits/cuts. Do not substitute a memorized answer, staged browser movement, fabricated tool log or TTS narration as recorded agent behavior. If no audio exists, label it a text interaction or narrated walkthrough, not a voice demo.

## Publish
Place the reviewed recording at demo/video/guide-demo.mp4. Add demo/video/guide-demo.json with {"reviewed":true,"label":"Reviewed voice demo","captions":"guide-demo.vtt"} only after checking speech, page actions, consent gate and result. Supply that WebVTT file with real timings. The build embeds a player only when all three assets exist and reviewed is true. Upload all of guide/dist, not just index.html.
