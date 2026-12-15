# Security policy

## Reporting a vulnerability
Please report security issues privately through GitHub: **Security → Report a vulnerability** on this repository. Don't open a public issue.

Include what you found, how to reproduce it, and which version you tested. You'll get an answer within a week.

## Scope
- The integration code in `custom_components/eberspaecher`, including the sidebar panel in `www/`.
- How it handles your EasyStart Web email, password, session token, device IMEI and heater commands.

The EasyStart Web service itself (`myeberspaecher.com`) is run by Eberspächer and is out of scope. Report issues with it to them.

## How credentials are handled
- The email and password are stored in Home Assistant's config entry storage (`.storage/core.config_entries`), like other integrations' credentials. Protect your Home Assistant configuration directory and backups accordingly.
- They are sent only to `https://www.myeberspaecher.com`, in request headers over HTTPS with certificate verification, as the EasyStart Web site does. Redirects are never followed, so they cannot be passed on to another host.
- The session token is kept in memory only and is never logged. Device IDs in log messages are cut to their last four characters.
- **Download diagnostics** removes the email, password, token and IMEI.

## Safety
The schedules, learned departure times and "ready by" can start a fuel-burning heater with nobody present. Never let it run in an enclosed space; see the Safety note in the README. Issues that could start the heater when it should not, or keep it running, are treated as security issues: please report them the same way.

See [docs/security-test-plan.md](docs/security-test-plan.md) for how the integration is tested.
