# Creator Automation

A scheduled foundation for two workflows:

1. **Daily UGC:** prepare original brand-focused UGC content for YouTube and Instagram.
2. **Content Rewards:** every three days, review a verified live campaign brief, validate its rules, and prepare a compliant task. The user manually submits the published link to the campaign.

## Current state

The repository contains scheduled preflight workflows. **It does not yet generate or publish videos.** Workflows stop when required provider credentials, platform permissions, campaign data, or approved assets are missing.

Facebook publishing is intentionally out of scope. The selected publishing platforms are YouTube and Instagram.

## Required integrations before publishing

- A video-generation/rendering provider and API credentials.
- YouTube Data API OAuth credentials and channel authorization.
- Instagram professional account authorization through Meta Graph API with publishing permissions.
- A secure notification destination.
- For Content Rewards, an authenticated supported way to read the live campaign brief. If no authorized API/browser integration is available, the verified brief must be supplied.

Store credentials in GitHub **Settings → Secrets and variables → Actions**. Never commit tokens or passwords.

## Workflows

- `.github/workflows/daily-ugc.yml`: daily preflight.
- `.github/workflows/content-rewards.yml`: preflight every three days.

## Local checks

```bash
python -m unittest discover -s tests -v
python -m automation.preflight ugc
python -m automation.preflight campaign
```

These checks report readiness only. They do not claim to generate or publish content.
