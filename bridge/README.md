# MLTB bridge adapter

The dashboard container cannot inspect Python task objects held inside the MLTB process. The adapter must be imported by the existing MLTB FastAPI app in web/wserver.py.

Security:
- Bind bridge only to loopback/private networking. Never expose port 8787 publicly.
- Set DASHBOARD_API_TOKEN to a long random secret in the MLTB container environment.
- Dashboard backend sends the bearer token; never expose it to browser JavaScript.
- Put dashboard behind HTTPS/reverse proxy before internet exposure.
- Initial cancellation policy should be owner-only until MLTB sudo authorization has been reviewed.

Compatibility target: upstream commit 7cd30a4d8a4ea0661e3d26753d162cce7a38f97d. Review before applying to another revision.
