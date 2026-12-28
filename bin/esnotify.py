"""... | esnotify [mode=assignment|sla] [dryrun=false]

Adds owner_email, owner_realname, notify_key and link to each row, and keeps only rows not notified before
(KV Store collection esnotify_sent), so a scheduled alert e-mails every change exactly once."""
import hashlib
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from splunklib.searchcommands import Configuration, Option, StreamingCommand, dispatch, validators  # noqa: E402

import splunkrest as sr  # noqa: E402

APP, SENT = "es_assignment_notifications_for_splunk", "esnotify_sent"
OUT = ("owner_email", "owner_realname", "notify_key", "link", "notify_status")
KEEP_DAYS = 30


def notify_key(row, mode):
    parts = [mode, row.get("rule_id") or row.get("event_id") or "", row.get("owner") or "", str(row.get("_time") or row.get("time") or "")]
    if mode == "sla":
        parts = parts[:3] + [str(row.get("sla_stage") or "")]
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()


def es_link(row, base=""):
    rid = row.get("rule_id") or row.get("event_id") or ""
    return "{}/app/SplunkEnterpriseSecuritySuite/incident_review?search=rule_id%3D{}".format(base, rid) if rid else ""


def web_base(rest):
    """Splunk Web URL used in e-mails (alert_actions.conf [email] hostname), or '' when not set."""
    try:
        host = (rest.entries("/services/configs/conf-alert_actions/email")[0]["content"].get("hostname") or "").rstrip("/")
    except Exception:
        return ""
    return host if host.startswith("http") else ("https://" + host if host else "")


@Configuration(distributed=False)
class EsNotifyCommand(StreamingCommand):
    mode = Option(require=False, default="assignment", validate=validators.Set("assignment", "sla"))
    dryrun = Option(require=False, default=False, validate=validators.Boolean())

    def stream(self, records):
        rest, now = sr.Rest(self.service), time.time()
        sent = {d["_key"]: d for d in rest.kv_list(APP, SENT)}
        base = web_base(rest)
        users, new = {}, []
        for row in records:
            for k in OUT:
                row.setdefault(k, None)
            owner = row.get("owner") or ""
            key = notify_key(row, self.mode)
            row["notify_key"], row["link"] = key, es_link(row, base)
            if key in sent:
                continue  # already notified
            if owner and owner not in users:
                try:
                    c = rest.entries("/services/authentication/users/" + sr.q(owner))[0]["content"]
                    users[owner] = (c.get("email") or "", c.get("realname") or owner)
                except Exception:
                    users[owner] = ("", owner)
            row["owner_email"], row["owner_realname"] = users.get(owner, ("", ""))
            row["notify_status"] = "no e-mail on the Splunk account" if owner and not row["owner_email"] else "to notify"
            new.append({"_key": key, "mode": self.mode, "rule_id": row.get("rule_id") or "", "owner": owner, "sent_at": int(now)})
            yield row
        if new and not self.dryrun:
            rest.kv_batch(APP, SENT, new)
        for k, d in sent.items():  # housekeeping
            if now - float(d.get("sent_at") or 0) > KEEP_DAYS * 86400:
                try:
                    rest.kv_delete(APP, SENT, k)
                except Exception:
                    pass


if __name__ == "__main__":
    dispatch(EsNotifyCommand, sys.argv, sys.stdin, sys.stdout, __name__)
