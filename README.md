# Creator Automation

A fail-closed foundation for creator workflows.

## What is implemented

- Scheduled daily and every-three-days readiness checks.
- YouTube Data API upload adapter for an already-rendered MP4.
- Instagram Graph API Reels publishing adapter for an already-hosted public HTTPS video.
- Notification webhook after successful publishing.
- A JSON manifest format and validation tests.
- No Facebook integration.

## What is NOT implemented yet

- Automatic discovery/ranking of emerging brands.
- Original UGC script generation and video rendering.
- Automatic discovery/login/session access to Content Rewards campaigns.
- Campaign rule/approved-asset extraction and campaign-specific video creation.
- An end-to-end scheduled job that generates and publishes 10 finished videos per day.

These are explicitly not claimed to work. Content Rewards campaign access must use an authorized supported integration or a verified brief supplied by the user. Never guess campaign requirements or use unapproved assets.

## Publish an already-rendered video

1. Make an MP4 available to the runner as a local file.
2. For Instagram, also host the same MP4 at a publicly reachable HTTPS URL. Meta must be able to fetch it.
3. Copy `examples/publish-manifest.example.json` to a private working path and fill in the video path, public URL, title, caption, description and platforms.
4. Install dependencies with `pip install -r requirements.txt`.
5. Configure environment variables:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
   - `INSTAGRAM_ACCESS_TOKEN`
   - `INSTAGRAM_ACCOUNT_ID`
   - `NOTIFICATION_WEBHOOK_URL`
   - Optional: `META_GRAPH_VERSION` (defaults to `v22.0`)
   - Optional: `YOUTUBE_PRIVACY_STATUS` (defaults to `public`)
6. Run `python -m automation.publishing path/to/manifest.json`.

YouTube OAuth must include the `youtube.upload` scope. Instagram requires a Professional account, a valid Meta access token with publishing permissions, and an Instagram account ID. Keep all credentials in GitHub Actions Secrets, never in the repository or manifest.

## Content Rewards

The every-three-days workflow is currently a readiness check only. It requires a verified campaign brief and does not browse Content Rewards or submit links. Review each campaign's current brief, approved footage, disclosure, platform, and eligibility before preparing a campaign video. The user submits the final published link manually.

## Local checks

```bash
python -m unittest discover -s tests -v
python -m automation.preflight ugc
python -m automation.preflight campaign
```


## Zero-cost daily draft factory

The `Free daily discovery drafts` workflow runs once per day using GitHub Actions, public Google News RSS feeds, Pillow and FFmpeg. It discovers up to 10 current startup/brand/creator-economy stories and renders vertical 1080x1920 MP4 **text-card drafts** as a downloadable Actions artifact. It uses no paid video API and no paid stock assets.

Important limits:
- These are branded text-card explainers, not filmed or AI-avatar UGC.
- RSS discovery can miss stories, repeat stories across days, or return incomplete headlines. Check each source before publishing.
- The workflow creates drafts only. It does not auto-publish them, because Instagram needs a public video URL and valid Meta publishing credentials, and YouTube needs a valid OAuth refresh token.
- GitHub Actions usage is subject to the account's included minutes and repository visibility/plan.
- No Content Rewards campaign is auto-selected or submitted. Campaign terms and approved assets must be verified from the live campaign page before a campaign-specific edit.
