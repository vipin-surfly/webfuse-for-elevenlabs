# Webfuse × ElevenLabs starter kit

## What is included
- `agent-prompt.md`: canonical prompt, containing only text to paste into **Agent → System prompt**. The guide embeds this exact file at build time. This revised prompt still needs a fresh live-agent acceptance run; downloading it does not update an existing agent.
- `client-tools/*.json`: eight dashboard-format definitions. Import separately in ElevenLabs Tools. Parameter names are case-sensitive. Dashboard import formats can change; these are the project's existing definitions, not a substitute for API schemas.
- `tool-reference.json`: generated parameter, timeout, example and response reference.
- `practice.html`: fictional delivery-address page with confirmation, DOM replacement and simulated save failure. All state stays in memory; reload resets it. It has no backend or real customer data.
- `walkthrough.json`: reproducible practice-page calls, labelled illustrative rather than a recorded ElevenLabs trace.
- `evidence.json`: redacted observations and outstanding verification.
- `capture-runbook.md` and `trace-template.json`: voice capture instructions and a blank evidence template.

## Extension
Use https://github.com/webfuse-com/extension-elevenlabs-widget . The extension source is linked, not vendored into this ZIP. Install it on an Automation-enabled Webfuse space and set `AGENT_KEY` to your agent ID (not an ElevenLabs API key). Verify its current manifest includes the required ElevenLabs HTTPS and WSS origins.

## Quick start
1. Create an Automation space; install the extension above.
2. Create an ElevenLabs agent and import all eight client-tool definitions.
3. Paste **all of agent-prompt.md**, and only that file, into System prompt.
4. For voice, check **Channels → Widget → Interface**: select Voice only or Voice + text. Chat Mode starts text-only conversations. Verify the agent's voice configuration and browser microphone permission. Follow the current ElevenLabs widget authentication requirements: https://elevenlabs.io/docs/agents-platform/customization/widget .
5. Use the guide's hosted `practice.html` URL as the Webfuse start page. A local file URL is not reachable by the Webfuse proxy. The standalone page itself contains no ElevenLabs widget; the Space extension supplies it inside a session.
6. Start a fresh session and a fresh widget conversation. Ask: "Change my delivery address to 24 Example Lane, Demo City, 12345." Wait for the read-back, then confirm the exact change.
7. Pass only if the displayed Saved address and success notice match the requested values and the agent waited for confirmation. For voice, also verify both microphone input and audible output.

## Optional Session MCP
For a webfu.se space, the project used `https://session-mcp.webfu.se/mcp` with a Bearer space automation key (`ak_…`). Choose the documented endpoint for your deployment domain. Keep the key in the server-side integration configuration, never the prompt, page, recording or URL.

Add the integration, then attach it to the agent through **Tools → MCP → Add server** and start a new conversation. Supply a live, authorized `session_id` per call. In production, associate the authenticated caller with their session in trusted orchestration; do not let callers select arbitrary session IDs. The client-tool prompt names are not MCP names: adapt and verify the prompt against the discovered MCP schema.

## Readiness
Earlier sessions showed navigation and a text-widget interaction. There is no verified voice recording or complete exported agent tool trace in this package. See evidence.json. The practice page is a test fixture, not proof of a production deployment. Tiny default client-tool timeouts (including 1 second) need measurement and tuning for the actual site.
