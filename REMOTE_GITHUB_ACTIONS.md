# AutoClip Remote Preview

This workflow renders review copies only. It never receives OAuth credentials. Manual runs require a rights confirmation. For scheduled previews, both `AUTOCLIP_DAILY_VIDEO_URL` and `AUTOCLIP_RIGHTS_CONFIRMED_URL` must identify the same approved source. Remove the confirmed URL to pause scheduled previews. Review the MP4s and preview.json in the run artifact. Artifact visibility follows repository access, so never use sensitive footage in a public repository.

YouTube upload, scheduled YouTube publication and Instagram Reels publication are locked in the application. A future reviewed change requires explicit permission, rights evidence, validated OAuth, duplicate checks and supervised end-to-end tests. No platform upload has been tested by this change.
