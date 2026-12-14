# Creator Automation

A scheduled foundation for two workflows:

1. **Daily UGC:** prepare original brand-focused UGC content briefs for YouTube, Instagram and Facebook.
2. **Content Rewards:** every three days, review a supplied campaign brief, validate its rules, and prepare a compliant publishing task.

## Current state

This repository is initialized and contains scheduled preflight workflows. **It does not yet generate or publish videos.** The workflows deliberately stop when required provider credentials, platform permissions, campaign data, or approved assets are missing.

No campaign earnings, campaign availability, or publishing success is fabricated.

## Required integrations before publishing

- A video-generation/rendering provider and its API credentials.
- YouTube Data API OAuth credentials and channel authorization.
- Meta Graph API credentials, an eligible Instagram professional account, and a Facebook Page with publishing permissions.
- A secure notification destination.
- For Content Rewards, an authenticated supported way to read the live campaign brief. If the service does not provide an authorized API or browser session, the campaign brief must be supplied for review.

Use GitHub repository **Settings → Secrets and variables → Actions** for credentials. Never commit tokens or passwords.

## Workflows

- `.github/workflows/daily-ugc.yml`: scheduled daily preflight.
- `.github/workflows/content-rewards.yml`: scheduled every three days; requires a verified campaign brief input before any campaign task can proceed.

## Local checks

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m automation.preflight ugc
python -m automation.preflight campaign
```

The preflight reports missing configuration. It does not claim to publish content.
