#!/usr/bin/env python3
"""Contractor flow: honest copy (audit Dec 10, 2026) and the "Email me new projects" setting.

Copy: no "every day" volume claim, no "verified installers" claims, the install-date column is no longer
labelled "Homeowner budget", "Card verified" becomes "Membership active", website note explains badges.
Alerts: a select under Service areas on the dashboard saves contractors.alert_scope
(areas | region | state | all | off) via SI.saveAlertScope. Emails are sent by notify (project_alert).

Usage: python3 tools/wire-pro.py in.tpl.html out.tpl.html   (idempotent)
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []
js_at = t.find("class Component")
mark, logic = t[:js_at], t[js_at:]


def mrep(old, new, label, count=1):
    global mark
    if new in mark and old not in mark:
        return
    if old not in mark:
        misses.append(label)
        return
    mark = mark.replace(old, new, count)


def lrep(old, new, label):
    global logic
    if new in logic:
        return
    if old not in logic:
        misses.append(label)
        return
    logic = logic.replace(old, new, 1)


# ---- honest copy ----
mrep("Welcome back, Contractors.", "Welcome back.", "login heading")
mrep("Homeowners in your service area post sauna installs every day.", "Homeowners near you post their sauna projects here.", "every day claim")
mrep("We use your site to verify licensing and past sauna work during review.",
     "Want Licensed, Insured or Bonded badges? Upload proof from your dashboard after you sign up.", "website note")
mrep(">Homeowner budget<", ">Install date<", "budget label", 2)
mrep("Card verified", "Membership active", "card verified")
mrep("Unlimited bids for verified installers.", "Unlimited bids for sauna installers.", "footer")
lrep('"They compare your bid against other verified installers."', '"They compare your bid with other installers\' proposals."', "timeline copy")

# ---- alerts setting on the dashboard ----
CARD = '''
                <div id="si-alerts" style="margin-top: 18px; border-top: 1px solid #DBE2EA; padding-top: 16px;">
                  <label style="display: block; font-size: 14px; font-weight: 700; color: #121A26; margin-bottom: 8px;">Email me new projects</label>
                  <sc-raw-select value="{{ alertScopeVal }}" sc-camel-on-change="{{ alertOn }}" style="width: 100%; font-family: inherit; font-size: 15px; color: #121A26; background: #F5F7FA; border: 1px solid #C5D0DC; border-radius: 11px; padding: 11px 12px; cursor: pointer;">
                    <sc-for list="{{ alertOpts }}" as="o" hint-placeholder-count="5">
                      <option value="{{ o.v }}">{{ o.label }}</option>
                    </sc-for>
                  </sc-raw-select>
                  <p style="font-size: 13px; color: #576273; margin: 8px 0 0; line-height: 1.45;">{{ alertMsg }}</p>
                </div>'''
if 'id="si-alerts"' not in mark:
    i = mark.rfind(">Service areas<")
    j = mark.find("</sc-for>\n                </div>", i) if i > 0 else -1
    if j < 0:
        misses.append("dashboard service areas card")
    else:
        j += len("</sc-for>\n                </div>")
        mark = mark[:j] + CARD + mark[j:]

lrep("      err: {},\n      fee: 10\n    };", '      err: {},\n      fee: 10,\n      alertScope: "region", alertMsg: ""\n    };', "state")
lrep("      locs: c.service_areas && c.service_areas.length ? c.service_areas : st.locs\n",
     "      locs: c.service_areas && c.service_areas.length ? c.service_areas : st.locs,\n      alertScope: c.alert_scope || st.alertScope\n", "applyMe")
lrep("      addLoc: this.addLoc,\n", '''      addLoc: this.addLoc,
      alertScopeVal: s.alertScope,
      alertOpts: this.ALERT_OPTS,
      alertMsg: s.alertMsg || (s.alertScope === "off" ? "Alerts are off. Turn them on to hear about new projects first." : "We email you when a project is posted in this area."),
      alertOn: ev => {
        const v = ev.target.value;
        this.setState({ alertScope: v, alertMsg: "Saving…" });
        SI.saveAlertScope(v).then(() => this.setState({ alertMsg: v === "off" ? "Project alerts are off." : "Saved. We'll email you new projects in this area." }))
          .catch(e => this.setState({ alertMsg: SI.friendly(e) }));
      },
''', "renderVals")
lrep("  saveLocs(list) {", '''  ALERT_OPTS = [
    { v: "areas", label: "In my service areas only" },
    { v: "region", label: "Near my service areas (same region)" },
    { v: "state", label: "Anywhere in my state" },
    { v: "all", label: "Anywhere in the US" },
    { v: "off", label: "Off" }
  ];

  saveLocs(list) {''', "options")

open(dst, "w", encoding="utf-8").write(mark + logic)
for m in misses:
    print("MISS:", m)
print("wire-pro: done" + (" with %d miss(es)" % len(misses) if misses else ""))
