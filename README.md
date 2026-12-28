ES Assignment Notifications for Splunk

**Download:** [es-assignment-notifications-for-splunk_110.tgz](https://github.com/zmour/es_assignment_notifications_for_splunk/releases/latest)
======================================

Analysts miss findings assigned to them because Enterprise Security does not tell them. This app does: every
assignment or reassignment of a finding (notable) sends one message to the new owner, and findings left untriaged
beyond their SLA are escalated. Splunk Enterprise Security 7 and 8, Splunk Enterprise and Splunk Cloud Platform.

- New assignments: `esn_new_assignments(15m)` reads the incident review history (`incident_review` macro of ES),
  keeps owner changes made by someone else, and labels them assigned / reassigned from X.
- | esnotify resolves the owner's e-mail and real name from their Splunk account, adds a link to incident review,
  and drops changes already notified (esnotify_sent KV Store collection, 30 days), so every change is sent once.
- Alert "ES - notify new assignments" (disabled): standard e-mail action to $result.owner_email$, one e-mail per
  change. Needs the Splunk mail server settings. Add Microsoft Teams or ServiceNow actions if you use them.
- SLA: acknowledgement targets per urgency in the esn_sla_targets lookup; alert "ES - untriaged findings past SLA"
  escalates at 1x, 2x and 4x the target.
- Dashboard: assignments, notifications, owners without an e-mail address, findings past SLA.

Notes
- Uses the ES macros `incident_review` and `notable`; change `esn_review_history` if your ES differs.
- Owners need an e-mail address on their Splunk account (SAML users get it from the identity provider attributes).

Support: ali.zemour@gmail.com


Dashboards and 3D map
---------------------
Dashboards are built with Dashboard Studio (dark theme). The "3D map" view uses the flowmap custom
visualization shipped in this app (three.js, MIT License, see LICENSES). It accepts any search returning
source, target, weight, source_tier, target_tier, flag. Click a tile to list its links.

RELEASE NOTES
1.1.0
- Fixed: the untriaged findings search was invalid.
- Fixed: searches that filtered after a macro ending in a calculation were invalid and returned an error.
- Changed: the 3D map page is now a Dashboard Studio page.
- New: Guide page.
- New: tab bar with icons on every page.
- Fixed: a link to a page that no longer exists was removed.
- New: 3D flow map with stacked layers, icons, animated flows and incident badges (replaces the rotating graph).
- New icons.

## License

Apache-2.0. Bundled libraries keep their own license.
