# Design Scrum Standup Routine

Webhook adapter that receives BuildBetter call notifications and fires a Claude Code Routine to distill the standup and DM Kyle on Slack.

## Secrets

The Routine token is stored in macOS Keychain under the service name `claude-routine-design-scrum`.

To rotate the token:
```bash
security delete-generic-password -s "claude-routine-design-scrum"
security add-generic-password -a "kyle@albertinvent.com" -s "claude-routine-design-scrum" -w "NEW_TOKEN"
```

To verify it's stored:
```bash
security find-generic-password -s "claude-routine-design-scrum" -w
```
