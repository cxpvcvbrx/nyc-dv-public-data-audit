# Security and safety reporting

This project publishes aggregate public data about domestic violence (DV) services. If you think something
here could help someone find a survivor, a household or a confidential shelter, or you found a security
problem in the code, please tell us **privately**.

## How to report
- **Use GitHub's private vulnerability reporting:** on this repository, open the **Security** tab and choose
  **Report a vulnerability**. Only the maintainer can see the report.
- **Please don't open a public issue, pull request or discussion** about a safety problem. Anything posted there
  is visible to everyone and may be copied before it can be removed, which could spread the very detail we are
  trying to protect. (This is a request; GitHub's private reporting exists for exactly this.)
- **Do not include** addresses, names, phone numbers, links to specific records, or step-by-step methods. Describe
  the concern in general terms (for example: "a table in `processed/public/` may show a very small area"). We will
  ask for anything else we need through the private report.

## What happens next
1. **Acknowledgment:** we aim to reply within 7 days to confirm we received the report. This is a one-person
   project, so a reply may take longer; if you hear nothing after 14 days, a short follow-up through the same
   private report is welcome.
2. **Safety first:** if a published file might put someone at risk, we make it private first and fix it second.
3. **History and caches:** if the problem is in git history, we remove it from history and ask GitHub Support to
   purge cached views. Copies made by others before removal cannot be recalled.
4. **Record:** we record the fix in `DEV_LOG.md` in general terms only. Details of the report stay private, and we
   do not name the reporter unless they ask us to.
5. **No bounty:** this is a volunteer project and cannot pay rewards. We will thank reporters who want to be
   thanked.

## Good-faith research
We will not complain about, or ask anyone to act against, people who report in good faith and who stay within
what any visitor can do: reading this repository and public pages, without accessing other people's data,
bypassing access controls, or disrupting any service. This is a statement of how this project will respond, not
legal advice and not permission to test anyone else's systems.

## Scope
This policy covers the code, documentation and published files in **this repository**.

Problems in **another organization's** public records or websites (for example, a government dataset that seems to
show a confidential location) are outside this policy because this project cannot fix them. They are still taken
seriously: they are reported privately to the publisher under
[`docs/RESPONSIBLE_DISCLOSURE.md`](docs/RESPONSIBLE_DISCLOSURE.md), and nothing about them is posted here. If you
find one, you can tell us through the same private report and we will handle it that way.
