# Creator Automation

A free-first foundation for creator workflows.

## Implemented

- Live GitHub Pages dashboard for campaign notes, draft templates, progress and post tracking.
- Scheduled public RSS research for brand launches and creator-marketing signals. The workflow creates a downloadable JSON artifact of ranked research leads.
- Campaign brief keyword/evidence extraction into a structured checklist using the supplied text.
- Daily text-card video draft factory using public news RSS, Pillow and FFmpeg.
- YouTube Data API upload adapter and Instagram Graph API Reels publishing adapter for already-rendered videos, subject to valid credentials and platform permissions.
- Readiness checks and automated unit tests.

## Important boundaries

Public news signals are research leads, **not confirmed paid Content Rewards campaigns**. The automation does not log in to Content Rewards, join campaigns, verify payout terms, or access private campaign briefs. Supply the full brief text for extraction and verify every rule against the live campaign page.

The brief analyzer is keyword-based, not an AI model and not campaign approval. It marks missing evidence for manual review. The text-card video factory is not filmed or AI-avatar UGC.

## Run campaign intelligence

```bash
python -m automation.campaign_intelligence discover --out artifacts/opportunity-leads.json
python -m automation.campaign_intelligence analyze --brief campaign-brief.txt --out artifacts/brief-analysis.json
python -m unittest discover -s tests -v
```

The scheduled GitHub Actions workflow runs public-source discovery daily. Open the repository Actions tab, select **Free campaign intelligence**, then download the **campaign-opportunity-leads** artifact.

## Publishing prerequisites

Publishing is only for a video that already exists. Configure credentials as GitHub Actions Secrets, never in the repository:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`
- `INSTAGRAM_ACCESS_TOKEN`
- `INSTAGRAM_ACCOUNT_ID`
- `NOTIFICATION_WEBHOOK_URL`

Instagram publishing requires an eligible Professional account, linked Facebook Page, valid Meta permissions and public video hosting. YouTube requires OAuth with the upload scope. Platform quotas and GitHub Actions limits apply.

No credentials are currently assumed to be configured. No posts are published automatically by the campaign intelligence workflow.
