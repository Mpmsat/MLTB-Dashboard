# Security policy

- Never commit secrets, bot configuration, environment files, API tokens, backups, or database credentials.
- Keep the MLTB bridge private and protect it with a long random bearer token.
- Expose browser access through HTTPS. The default compose binding is loopback-only.
- Restrict access to the existing MLTB web server/API with firewall rules.
- Treat task cancellation as a privileged destructive action and test only with disposable tasks first.
- Report security issues privately to the repository owner rather than publishing credentials or exploit details in an issue.
