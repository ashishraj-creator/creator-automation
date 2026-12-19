# Creator Automation

Free-first creator workflow tools.

## Implemented
- GitHub Pages dashboard for campaign notes, draft templates, progress and post tracking.
- Public RSS brand/creator-marketing research leads. Leads are not confirmed paid campaigns.
- Campaign brief keyword/evidence extraction from supplied text.
- Offline 30-second, 9:16 script-pack generator and multi-scene text-video renderer.
- Daily text-card discovery video drafts.
- YouTube and Instagram publishing adapters for already-rendered media.
- Post-publication webhook notification when configured.
- Secure publishing readiness check that reports missing secret names only, never secret values.

## Generate a draft
Run **Free script and video drafts** from GitHub Actions. Enter a topic and optional verified summary, then download the **script-and-video-draft** artifact. Or run locally:

```bash
python -m automation.content_factory --title "Your topic" --summary "Verified context" --out out/content-draft
python -m unittest discover -s tests -v
```

The generator outputs a 4-scene, 30-second vertical storyboard-style video and a script JSON. It is deterministic template-based copy, not a hosted AI model, voiceover, filmed UGC or campaign-approved ad.


## OmniRoute AI content agent (local)

A local AI content studio connected to an OmniRoute gateway. On Windows, install Node.js 24 LTS and Python 3.10 or newer, then run the PowerShell file start-content-agent.ps1 from this repository folder. It installs OmniRoute under the user's AppData directory, creates local secrets, binds the gateway and dashboard to loopback, connects the no-key AI Horde provider and opens http://127.0.0.1:8765.

It generates campaign requirements, three hooks, a recommended hook, scene-by-scene script, caption, hashtags, editing plan and compliance checklist. Explicit creator-only codes and campaign URL query parameters are removed before the AI request. Campaign briefs and generated outputs are not sent to GitHub Actions.

Privacy: the default AI Horde route uses volunteer-run shared inference. The sanitized brief is sent to that third-party network. Do not submit highly sensitive material. Free capacity and speed are not guaranteed. Generated content is a draft. Only use approved campaign assets and review every requirement. This does not submit clips or publish to Instagram.

Run the integration tests with Python unittest discovery using the test_omniroute_agent.py pattern.


### On-demand GitHub AI run

The manual workflow `.github/workflows/omniroute-ai-pack.yml` can run OmniRoute on a temporary GitHub-hosted runner. Open the repository Actions tab, choose **Generate AI campaign content pack**, select **Run workflow**, and submit the campaign brief and optional campaign URL. The workflow installs OmniRoute, connects the no-key AI Horde route, generates `out/content-pack.json`, then uploads that JSON for one day. It does not store the raw brief as an artifact, publish any content, or keep a persistent server running.

The workflow input is visible to repository maintainers and GitHub Actions processes. Do not paste passwords, API credentials, or highly sensitive information. The sanitized brief is still sent to the third-party AI Horde volunteer network. Availability and latency are not guaranteed.


## Content Rewards campaign pack (manual review, no publishing credentials)

Open **Actions → Content Rewards campaign content pack → Run workflow**. Paste the full campaign brief into `campaign_brief` and the campaign's HTTPS URL into `campaign_url`. The workflow runs a temporary OmniRoute + AI Horde session and uploads a one-day `content-rewards-review-pack` artifact containing the extracted requirements, hook options, script, caption, hashtags, editing plan and compliance checklist.

This workflow deliberately does **not** require Instagram/YouTube tokens, a video-provider API key, or notification webhooks. It does not publish anything. Review the generated pack against the original campaign page and use only campaign-approved footage/assets. AI Horde is volunteer-run shared inference, so availability and quality are not guaranteed; the sanitized brief is sent to that third-party network. Do not submit passwords, credentials or highly sensitive information.

The old publishing-readiness workflow remains separate and is only relevant if API-based publishing is later enabled. A successful content-pack run does not mean a video file has been rendered, a post has been published, or earnings have been generated.

## Campaign intelligence
The scheduled **Free campaign intelligence** workflow researches public RSS signals. Download the JSON artifact from its run. It cannot access Content Rewards private/login-protected campaigns or verify payouts.

## Publishing and notifications
Run **Publishing readiness check** to see which integrations are configured. Then use **Publish prepared video** with a valid manifest.

Required GitHub Actions secrets / variables:
- YouTube: secrets `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`
- Instagram: secret `INSTAGRAM_ACCESS_TOKEN`, variable `INSTAGRAM_ACCOUNT_ID`
- Notifications: secret `NOTIFICATION_WEBHOOK_URL`
- Optional Meta API version: variable `META_GRAPH_VERSION`

Instagram requires an eligible Professional account, linked Facebook Page, appropriate Meta permissions and a publicly accessible HTTPS video URL. YouTube requires OAuth upload scope. API quotas and GitHub Actions limits apply. No credentials are assumed configured, and live publishing has not been verified.

## Content Rewards safety
Only use approved campaign footage/assets, exact disclosures, and campaign-specific rules. Verify every claim and review each draft before posting. Do not upload a generic discovery video as a paid campaign submission unless the campaign explicitly allows it.

Never paste tokens into chat or commit them to source control.
