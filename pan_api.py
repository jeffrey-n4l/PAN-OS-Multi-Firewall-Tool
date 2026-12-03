"""
pan_api.py - Read-only PAN-OS XML API engine for the multi-firewall tool.

Faster than SSH: each question is one HTTPS request, with no login banner, prompt or
paging to wait for. Everything here only READS from the firewall (op "show" commands and
the running config); nothing is changed.

  * Login: username/password -> API key per firewall (keygen, sent in a POST body, never
    in a URL), or one API key you supply that's valid on every firewall.
  * A catalog of ready-made reports (system info, licenses, security/NAT rules with hit
    counts, unused rules, URL filtering profiles, custom URL categories, objects, VPN...)
    each turned into table rows for the CSV.
  * Policies/profiles/objects are read from the firewall's merged config, which includes
    what Panorama/SCM pushed, not only what was configured locally.
"""

from __future__ import annotations

import ipaddress
import re
import shlex
import ssl
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Iterator
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pan_runner as pr

log = pr.log
# Firewalls almost always use self-signed management certificates.
_SSL = ssl.create_default_context()
_SSL.check_hostname = False
_SSL.verify_mode = ssl.CERT_NONE


class ApiError(Exception):
    """The firewall answered, but with an error (bad command, no permission, ...)."""


class AuthError(ApiError):
    """Wrong username/password or API key."""


# --------------------------------------------------------------------------------------
# HTTP
# --------------------------------------------------------------------------------------
def _url(host: str) -> str:
    try:
        is_v6 = ipaddress.ip_address(host).version == 6
    except ValueError:
        is_v6 = False                       # IPv4, hostname, or host:port
    return f"https://{f'[{host}]' if is_v6 else host}/api/"


def _error_text(root: ET.Element) -> str:
    msg = root.find(".//msg")
    node = msg if msg is not None else root
    return " ".join(" ".join(node.itertext()).split())[:300] or "unknown error"


def api_call(host: str, params: dict[str, str], timeout: int, key: str | None = None) -> ET.Element:
    """POST to the XML API and return the <response> element (status=success only)."""
    req = Request(_url(host), data=urlencode(params).encode(), method="POST")
    if key:
        req.add_header("X-PAN-KEY", key)
    try:
        with urlopen(req, context=_SSL, timeout=timeout) as r:
            body = r.read()
    except HTTPError as e:
        body = e.read() or b""
        try:
            text = _error_text(ET.fromstring(body))
        except ET.ParseError:
            text = f"HTTP {e.code}"
        if e.code in (401, 403):
            raise AuthError(text) from None
        raise ApiError(f"HTTP {e.code}: {text}") from None
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        raise ApiError("Firewall returned something that isn't XML") from None
    if root.get("status") != "success":
        text = _error_text(root)
        if re.search(r"(?i)invalid credential|authentication|invalid key|unauthorized", text):
            raise AuthError(text)
        raise ApiError(text)
    return root


def keygen(host: str, username: str, password: str, timeout: int) -> str:
    root = api_call(host, {"type": "keygen", "user": username, "password": password}, timeout)
    key = root.findtext(".//key")
    if not key:
        raise AuthError("No API key returned")
    return key


# --------------------------------------------------------------------------------------
# XML helpers
# --------------------------------------------------------------------------------------
def walk(elem: ET.Element, ancestors: tuple = ()) -> Iterator[tuple[ET.Element, tuple]]:
    """Yield (element, ancestors) for every element (ElementTree has no parent links)."""
    yield elem, ancestors
    for child in elem:
        yield from walk(child, ancestors + (elem,))


def tags(ancestors: tuple, n: int) -> list[str]:
    """Tag names of the last n ancestors, nearest last."""
    return [a.tag for a in ancestors[-n:]]


def members(elem: ET.Element | None, path: str) -> str:
    if elem is None:
        return ""
    node = elem.find(path)
    if node is None:
        return ""
    items = [m.text or "" for m in node.findall("member")]
    return "; ".join(items) if items else (node.text or "").strip()


def text(elem: ET.Element | None, path: str) -> str:
    if elem is None:
        return ""
    return (elem.findtext(path) or "").strip()


def flatten(elem: ET.Element, prefix: str = "") -> dict[str, str]:
    """Turn an element into flat column -> value pairs (nested tags joined with '/')."""
    out: dict[str, str] = {}
    if elem.get("name") is not None and not prefix:
        out["name"] = elem.get("name")
    for child in elem:
        key = f"{prefix}{child.tag}"
        kids = list(child)
        if not kids:
            out[key] = (child.text or "").strip()
        elif all(k.tag == "member" for k in kids):
            out[key] = "; ".join(k.text or "" for k in kids)
        elif all(k.tag == "entry" for k in kids):
            out[key] = "; ".join(k.get("name") or "" for k in kids)
        else:
            out.update(flatten(child, f"{key}/"))
    return out


def compact(elem: ET.Element | None) -> str:
    """One-line summary of a small config block, e.g. NAT translation settings."""
    if elem is None:
        return ""
    return "  ".join(f"{k}={v}" if v else k for k, v in flatten(elem).items())


def generic_rows(result: ET.Element) -> list[dict] | dict:
    """Best effort for any op command: a list of <entry> rows when the output IS a list
    (entries directly under <result> or its only child), otherwise one flat record,
    otherwise the plain text. Lists nested deeper (e.g. plugin versions inside system
    info) stay inside the record instead of replacing it."""
    kids = list(result)
    containers = [result] + ([kids[0]] if len(kids) == 1 else [])
    for c in containers:
        entries = c.findall("entry")
        if entries:
            return [flatten(e) for e in entries]
    nested = _wrapped_list(result)
    if nested:
        return [flatten(e) for e in nested]
    flat = flatten(result)
    if flat:
        # A lone wrapper (<result><system>...</system></result>) -> unwrap it
        if len(kids) == 1 and list(kids[0]):
            return flatten(kids[0])
        return flat
    return {"output": " ".join((result.text or "").split())}


def _wrapped_list(el: ET.Element, depth: int = 0) -> list[ET.Element]:
    """Entries behind a chain of wrappers, e.g. <sw-updates><msg/><versions><entry>...
    Follows the only nested child at each level, and gives up when a level also holds
    real data of its own (like <system> with plugin entries beside dozens of fields)."""
    if depth > 4:
        return []
    entries = el.findall("entry")
    if entries and depth:
        return entries
    nested = [c for c in el if list(c)]
    filled = [c for c in el if not list(c) and (c.text or "").strip()]
    if len(nested) != 1 or len(filled) > 2:
        return []
    return _wrapped_list(nested[0], depth + 1)


def epoch(value: str) -> str:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return value or ""
    return "" if n <= 0 else datetime.fromtimestamp(n).strftime("%Y-%m-%d %H:%M")


def location(ancestors: tuple) -> str:
    """Where a config item lives: shared, vsys1, a Panorama device group, ..."""
    parts: list[str] = []
    for i, a in enumerate(ancestors):
        parent = ancestors[i - 1].tag if i else ""
        if a.tag == "panorama":
            parts.append("panorama")
        elif a.tag == "shared":
            parts.append("shared")
        elif a.tag == "entry" and parent == "vsys":
            parts.append(a.get("name", ""))
        elif a.tag == "entry" and parent == "device-group":
            parts.append(f"dg:{a.get('name', '')}")
    # Pushed config has <panorama> twice (our wrapper + the firewall's own): drop repeats
    parts = [p for i, p in enumerate(parts) if i == 0 or p != parts[i - 1]]
    return " / ".join(parts) or "local"


# Sections where tags like <address> or <zone> mean something other than an object
# definition (interface IPv6 addresses, rule fields, system settings...).
NOT_OBJECTS = {"network", "deviceconfig", "rulebase", "pre-rulebase", "post-rulebase",
               "ipv6", "mgt-config", "log-settings", "global-protect", "rules"}


def is_object_container(ancestors: tuple) -> bool:
    """True when a container (address, service, profiles...) holds object definitions:
    anywhere except inside interface/system/rule sections. Deliberately loose about
    the owner (shared, vsys, device group, Panorama-pushed block...) because the
    merged config layout varies with how the firewall is managed."""
    return not any(a.tag in NOT_OBJECTS for a in ancestors)


def as_xml(result: ET.Element) -> ET.Element:
    """Some PAN-OS versions return config as escaped text inside <result>; parse it."""
    body = (result.text or "").strip()
    if not len(result) and body.startswith("<"):
        try:
            return ET.fromstring(body)
        except ET.ParseError:
            pass
    return result


def count(elem: ET.Element) -> int:
    return sum(1 for _ in elem.iter())


def has_policy(cfg: ET.Element) -> bool:
    """Does this config contain any rules, profiles or objects at all?"""
    return any(el.tag in ("rulebase", "pre-rulebase", "post-rulebase", "profiles",
                          "address", "profile-group") and len(el)
               and not any(a.tag == "network" for a in anc)
               for el, anc in walk(cfg))


# --------------------------------------------------------------------------------------
# One firewall's API session (caches the config and hit counts between reports)
# --------------------------------------------------------------------------------------
class Session:
    def __init__(self, host: str, key: str, settings: pr.Settings) -> None:
        self.host, self.key, self.settings = host, key, settings
        self._config: ET.Element | None = None
        self._hits: dict[str, dict[str, dict]] = {}
        self.notes: list[str] = []
        self.described = False

    def op(self, cmd_xml: str) -> ET.Element:
        root = api_call(self.host, {"type": "op", "cmd": cmd_xml},
                        self.settings.read_timeout, self.key)
        result = root.find("result")
        return result if result is not None else root

    def config(self) -> ET.Element:
        """The effective config: local + what Panorama/SCM pushed."""
        if self._config is not None:
            return self._config
        try:
            merged = as_xml(self.op("<show><config><merged></merged></config></show>"))
            if count(merged) < 20:
                raise ApiError(f"merged config looks empty ({count(merged)} elements)")
            self._config, source = merged, "merged"
            if not has_policy(merged):
                # Seen on Panorama-managed firewalls: the merged view only has the
                # network section. Add what Panorama pushed (rules, profiles, objects).
                box = ET.Element("combined")
                box.append(merged)
                try:
                    pushed = as_xml(self.op("<show><config><pushed-shared-policy>"
                                            "</pushed-shared-policy></config></show>"))
                    log.info("[%s] merged config has no policy; pushed-shared-policy: "
                             "%d elements", self.host, count(pushed))
                    ET.SubElement(box, "panorama").append(pushed)
                except ApiError as e:
                    log.info("[%s] merged config has no policy and pushed-shared-policy "
                             "failed: %s", self.host, e)
                self._config, source = box, "merged+pushed"
        except ApiError as e:
            log.info("[%s] merged config unavailable (%s); using running + pushed", self.host, e)
            box = ET.Element("combined")
            box.append(as_xml(self.op("<show><config><running></running></config></show>")))
            try:
                pushed = as_xml(self.op("<show><config><pushed-shared-policy>"
                                        "</pushed-shared-policy></config></show>"))
                wrap = ET.SubElement(box, "panorama")
                wrap.append(pushed)
            except ApiError:
                pass                       # not Panorama-managed: nothing pushed
            self._config, source = box, "running+pushed"
        log.info("[%s] config read (%s): %d elements", self.host, source, count(self._config))
        return self._config

    def describe(self) -> str:
        """Where policy/profile containers sit in the config (tag paths only, no values),
        logged when a report finds nothing, so the layout can be checked."""
        wanted = {"profiles", "url-filtering", "custom-url-category", "address", "rulebase",
                  "pre-rulebase", "post-rulebase", "profile-group"}
        paths: list[str] = []
        top: list[str] = []
        for el, anc in walk(self.config()):
            p = "/".join(a.tag for a in anc) + "/" + el.tag
            if len(anc) <= 5 and el.tag != "entry" and "network" not in p and p not in top:
                top.append(p)                       # overall skeleton, a few levels deep
            if el.tag in wanted and len(el) and "/network/" not in p and p not in paths:
                paths.append(p)
        return ("sections: " + ("; ".join(paths[:25]) or "(no policy/profile sections)")
                + " | outline: " + "; ".join(top[:40]))

    def vsys_names(self) -> list[str]:
        if self.settings.target_vsys:
            return [self.settings.target_vsys]
        names = []
        for el, anc in walk(self.config()):
            if el.tag == "entry" and tags(anc, 3) == ["devices", "entry", "vsys"]:
                if el.get("name") not in names:
                    names.append(el.get("name"))
        return names or ["vsys1"]

    def hits(self, rulebase: str) -> dict[str, dict]:
        """Hit counts by rule name for 'security' or 'nat' (all vsys)."""
        if rulebase in self._hits:
            return self._hits[rulebase]
        out: dict[str, dict] = {}
        for vsys in self.vsys_names():
            cmd = ("<show><rule-hit-count><vsys><vsys-name>"
                   f"<entry name='{vsys}'><rule-base><entry name='{rulebase}'>"
                   "<rules><all/></rules></entry></rule-base></entry>"
                   "</vsys-name></vsys></rule-hit-count></show>")
            try:
                res = self.op(cmd)
            except ApiError as e:
                self.notes.append(f"hit counts unavailable ({vsys}/{rulebase}): {e}")
                continue
            for el, anc in walk(res):
                if el.tag == "entry" and anc and anc[-1].tag == "rules":
                    out[el.get("name", "")] = {
                        "hit_count": text(el, "hit-count"),
                        "last_hit": epoch(text(el, "last-hit-timestamp")),
                        "first_hit": epoch(text(el, "first-hit-timestamp")),
                        "counting_since": epoch(text(el, "last-reset-timestamp")),
                        "rule_created": epoch(text(el, "rule-creation-timestamp")),
                        "rule_modified": epoch(text(el, "rule-modification-timestamp")),
                    }
        self._hits[rulebase] = out
        return out


# --------------------------------------------------------------------------------------
# Reports
# --------------------------------------------------------------------------------------
RULEBASE_LABEL = {"pre-rulebase": "pre (Panorama)", "post-rulebase": "post (Panorama)",
                  "rulebase": "local"}
PROFILE_ABBR = {"virus": "av", "spyware": "anti-spyware", "vulnerability": "vuln",
                "url-filtering": "url", "file-blocking": "file", "wildfire-analysis": "wildfire",
                "data-filtering": "data"}
PROFILE_TYPES = ["virus", "spyware", "vulnerability", "url-filtering", "file-blocking",
                 "wildfire-analysis", "data-filtering", "dns-security"]


def _rules(s: Session, kind: str) -> Iterator[tuple[ET.Element, tuple, int]]:
    """Rules of one kind ('security', 'nat') in pre -> local -> post order."""
    found = []
    for el, anc in walk(s.config()):
        if el.tag == "entry" and len(anc) >= 3 and anc[-1].tag == "rules" \
                and anc[-2].tag == kind and anc[-3].tag in RULEBASE_LABEL:
            found.append((el, anc))
    order = {"pre-rulebase": 0, "rulebase": 1, "post-rulebase": 2}
    found.sort(key=lambda t: order[t[1][-3].tag])          # stable: keeps rule order
    for i, (el, anc) in enumerate(found, 1):
        yield el, anc, i


def _profile_setting(rule: ET.Element) -> str:
    ps = rule.find("profile-setting")
    if ps is None:
        return ""
    group = members(ps, "group")
    if group:
        return f"group: {group}"
    prof = ps.find("profiles")
    if prof is None:
        return ""
    return "; ".join(f"{PROFILE_ABBR.get(p.tag, p.tag)}={members(prof, p.tag)}" for p in prof)


def security_rules(s: Session, unused_only: bool = False) -> list[dict]:
    hits = s.hits("security")
    rows = []
    for el, anc, pos in _rules(s, "security"):
        name = el.get("name", "")
        h = hits.get(name, {})
        if unused_only and (h.get("hit_count") not in ("0",)):
            continue
        rows.append({
            "position": pos, "rule": name, "rulebase": RULEBASE_LABEL[anc[-3].tag],
            "location": location(anc), "disabled": text(el, "disabled") or "no",
            "action": text(el, "action"),
            "from": members(el, "from"), "to": members(el, "to"),
            "source": members(el, "source"), "source_user": members(el, "source-user"),
            "destination": members(el, "destination"),
            "application": members(el, "application"), "service": members(el, "service"),
            "url_category": members(el, "category"),
            "profiles": _profile_setting(el), "log_setting": text(el, "log-setting"),
            "log_end": text(el, "log-end") or "yes", "tag": members(el, "tag"),
            "description": text(el, "description"),
            "hit_count": h.get("hit_count", ""), "last_hit": h.get("last_hit", ""),
            "first_hit": h.get("first_hit", ""), "counting_since": h.get("counting_since", ""),
            "rule_modified": h.get("rule_modified", ""),
        })
    return rows


def nat_rules(s: Session) -> list[dict]:
    hits = s.hits("nat")
    rows = []
    for el, anc, pos in _rules(s, "nat"):
        name = el.get("name", "")
        h = hits.get(name, {})
        rows.append({
            "position": pos, "rule": name, "rulebase": RULEBASE_LABEL[anc[-3].tag],
            "location": location(anc), "disabled": text(el, "disabled") or "no",
            "nat_type": text(el, "nat-type") or "ipv4",
            "from": members(el, "from"), "to": members(el, "to"),
            "to_interface": text(el, "to-interface"),
            "source": members(el, "source"), "destination": members(el, "destination"),
            "service": text(el, "service"),
            "source_translation": compact(el.find("source-translation")),
            "destination_translation": compact(el.find("destination-translation"))
            or compact(el.find("dynamic-destination-translation")),
            "description": text(el, "description"),
            "hit_count": h.get("hit_count", ""), "last_hit": h.get("last_hit", ""),
        })
    return rows


def _objects(s: Session, container: str, under_profiles: bool = False):
    """Object definitions such as address/entry, or profiles/url-filtering/entry."""
    for el, anc in walk(s.config()):
        if el.tag != "entry" or len(anc) < 2 or anc[-1].tag != container:
            continue
        if under_profiles:
            if anc[-2].tag == "profiles" and is_object_container(anc[:-2]):
                yield el, anc
        elif is_object_container(anc[:-1]):
            yield el, anc


def url_profiles(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "url-filtering", under_profiles=True):
        cred = el.find("credential-enforcement")
        mode = cred.find("mode") if cred is not None else None
        rows.append({
            "profile": el.get("name", ""), "location": location(anc),
            "block": members(el, "block"), "alert": members(el, "alert"),
            "continue": members(el, "continue"), "override": members(el, "override"),
            "allow": members(el, "allow"),
            "credential_mode": (list(mode)[0].tag if mode is not None and len(mode) else ""),
            "credential_block": members(cred, "block"),
            "safe_search": text(el, "safe-search-enforcement") or "no",
            "log_container_page_only": text(el, "log-container-page-only") or "yes",
            "description": text(el, "description"),
        })
    return rows


def url_category_actions(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "url-filtering", under_profiles=True):
        cred = el.find("credential-enforcement")
        cred_action = {}
        if cred is not None:
            for act in ("allow", "alert", "block", "continue"):
                for m in cred.findall(f"{act}/member"):
                    cred_action[m.text] = act
        for act in ("block", "alert", "continue", "override", "allow"):
            for m in el.findall(f"{act}/member"):
                rows.append({"profile": el.get("name", ""), "location": location(anc),
                             "category": m.text or "", "action": act,
                             "credential_action": cred_action.get(m.text, "")})
    return rows


def custom_url_categories(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "custom-url-category", under_profiles=True):
        items = [m.text or "" for m in el.findall("list/member")]
        rows.append({"category": el.get("name", ""), "location": location(anc),
                     "type": text(el, "type") or "URL List", "count": len(items),
                     "entries": "; ".join(items), "description": text(el, "description")})
    return rows


def external_lists(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "external-list"):
        t = el.find("type")
        kind = list(t)[0] if t is not None and len(t) else None
        rec = kind.find("recurring") if kind is not None else None
        rows.append({"name": el.get("name", ""), "location": location(anc),
                     "type": kind.tag if kind is not None else "",
                     "url": text(kind, "url"),
                     "refresh": list(rec)[0].tag if rec is not None and len(rec) else "",
                     "description": text(kind, "description")})
    return rows


def profile_groups(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "profile-group"):
        row = {"group": el.get("name", ""), "location": location(anc)}
        for p in PROFILE_TYPES:
            row[PROFILE_ABBR.get(p, p)] = members(el, p)
        rows.append(row)
    return rows


def security_profiles(s: Session) -> list[dict]:
    rows = []
    for ptype in PROFILE_TYPES:
        for el, anc in _objects(s, ptype, under_profiles=True):
            rules = el.findall("rules/entry")
            rows.append({"type": ptype, "profile": el.get("name", ""),
                         "location": location(anc), "rules": len(rules) or "",
                         "description": text(el, "description")})
    return rows


def address_objects(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "address"):
        kind = next((c for c in el if c.tag in ("ip-netmask", "ip-range", "fqdn",
                                                  "ip-wildcard")), None)
        rows.append({"name": el.get("name", ""), "location": location(anc),
                     "type": kind.tag if kind is not None else "",
                     "value": (kind.text or "").strip() if kind is not None else "",
                     "tag": members(el, "tag"), "description": text(el, "description")})
    return rows


def address_groups(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "address-group"):
        static = members(el, "static")
        rows.append({"name": el.get("name", ""), "location": location(anc),
                     "type": "static" if el.find("static") is not None else "dynamic",
                     "members_or_filter": static or text(el, "dynamic/filter"),
                     "tag": members(el, "tag"), "description": text(el, "description")})
    return rows


def service_objects(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "service"):
        proto = el.find("protocol")
        p = list(proto)[0] if proto is not None and len(proto) else None
        rows.append({"name": el.get("name", ""), "location": location(anc),
                     "protocol": p.tag if p is not None else "",
                     "port": text(p, "port"), "source_port": text(p, "source-port"),
                     "description": text(el, "description")})
    return rows


def service_groups(s: Session) -> list[dict]:
    return [{"name": el.get("name", ""), "location": location(anc),
             "members": members(el, "members")}
            for el, anc in _objects(s, "service-group")]


def zones(s: Session) -> list[dict]:
    rows = []
    for el, anc in _objects(s, "zone"):
        net = el.find("network")
        kind = next((c for c in net if c.tag in ("layer3", "layer2", "virtual-wire", "tap",
                                                    "tunnel", "external")), None) \
            if net is not None else None
        rows.append({"zone": el.get("name", ""), "location": location(anc),
                     "type": kind.tag if kind is not None else "",
                     "interfaces": members(net, kind.tag) if kind is not None else "",
                     "zone_protection": text(net, "zone-protection-profile"),
                     "log_setting": text(net, "log-setting"),
                     "user_id": text(el, "enable-user-identification") or "no"})
    return rows


def interfaces(s: Session) -> list[dict]:
    res = s.op("<show><interface>all</interface></show>")
    hw = {e.get("name") or text(e, "name"): e for e in res.findall("hw/entry")}
    rows, seen = [], set()
    for e in res.findall("ifnet/entry"):
        name = text(e, "name") or e.get("name", "")
        seen.add(name)
        h = hw.get(name) or hw.get(name.split(".")[0])
        rows.append({"interface": name, "zone": text(e, "zone"), "vsys": text(e, "vsys"),
                     "ip": text(e, "ip"), "virtual_router": text(e, "fwd"),
                     "tag": text(e, "tag"), "state": text(h, "state"),
                     "speed": text(h, "speed"), "duplex": text(h, "duplex"),
                     "mac": text(h, "mac")})
    for name, h in hw.items():
        if name not in seen:
            rows.append({"interface": name, "state": text(h, "state"),
                         "speed": text(h, "speed"), "duplex": text(h, "duplex"),
                         "mac": text(h, "mac")})
    return rows


def system_info(s: Session) -> dict:
    res = s.op("<show><system><info></info></system></show>")
    system = res.find("system")
    if system is None:
        system = res
    row: dict[str, str] = {}
    for child in system:
        kids = list(child)
        if not kids:
            row[child.tag] = (child.text or "").strip()
        elif child.tag == "plugin_versions":
            # <entry name="dlp"><pkginfo>dlp-5.0.3</pkginfo></entry> -> "dlp-5.0.3; ..."
            row["plugins"] = "; ".join(text(e, "pkginfo") or e.get("name", "") for e in kids)
        else:
            row.update(flatten(child, f"{child.tag}/"))
    return row


def licenses(s: Session) -> list[dict]:
    res = s.op("<request><license><info></info></license></request>")
    return [{"feature": text(e, "feature"), "description": text(e, "description"),
             "issued": text(e, "issued"), "expires": text(e, "expires"),
             "expired": text(e, "expired")}
            for e in res.iter("entry")]


def software_check(s: Session, versions: list[str] | None = None) -> list[dict]:
    """PAN-OS images on the firewall. With versions: one row per version saying whether
    it's downloaded. Without: every image that's downloaded or running.

    Uses 'request system software info', which only reads the firewall's own list (it
    doesn't contact the update server, unlike 'request system software check')."""
    res = s.op("<request><system><software><info></info></software></system></request>")
    images = {text(e, "version"): e for e in res.iter("entry") if text(e, "version")}
    running = next((v for v, e in images.items() if text(e, "current") == "yes"), "")
    if not running:
        info = s.op("<show><system><info></info></system></show>")
        running = text(info.find("system") if info.find("system") is not None else info,
                       "sw-version")

    def row(version: str, e: ET.Element | None) -> dict:
        downloaded = e is not None and text(e, "downloaded") == "yes"
        return {"running": running, "version": version,
                "downloaded": "yes" if downloaded else "no",
                "is running": "yes" if version == running else "no",
                "file": text(e, "filename") if e is not None else "",
                "released": text(e, "released-on") if e is not None else ""}

    if versions:
        return [row(v, images.get(v)) for v in versions]
    rows = [row(v, e) for v, e in images.items()
            if text(e, "downloaded") == "yes" or v == running]
    return rows or [row(running, None)]


def software_report(versions_text: str) -> "Report":
    """The software check for the versions typed in the GUI (comma/space separated)."""
    versions = [v for v in re.split(r"[,\s]+", versions_text.strip()) if v]
    label = ("Software check: " + ", ".join(versions)) if versions else \
        "Software check: downloaded images"
    return Report("software", "Device", label, lambda s: software_check(s, versions))


def op_report(cmd_xml: str) -> Callable[[Session], Any]:
    return lambda s: generic_rows(s.op(cmd_xml))


@dataclass
class Report:
    id: str
    group: str
    label: str
    run: Callable[[Session], Any]
    uses_config: bool = False


CATALOG: list[Report] = [
    # Device health
    Report("sysinfo", "Device", "System info", system_info),
    Report("licenses", "Device", "Licenses", licenses),
    Report("software", "Device", "Software check", software_check),
    Report("interfaces", "Device", "Interfaces", interfaces),
    Report("sessions", "Device", "Session table summary",
           op_report("<show><session><info></info></session></show>")),
    Report("ntp", "Device", "NTP status", op_report("<show><ntp></ntp></show>")),
    Report("urlcloud", "Device", "URL filtering cloud status",
           op_report("<show><url-cloud><status></status></url-cloud></show>")),
    # Policies
    Report("secrules", "Policies", "Security rules + hit counts", security_rules, True),
    Report("unused", "Policies", "Unused rules (0 hits)",
           lambda s: security_rules(s, unused_only=True), True),
    Report("natrules", "Policies", "NAT rules + hit counts", nat_rules, True),
    Report("zones", "Policies", "Zones", zones, True),
    # URL filtering
    Report("urlprof", "URL filtering", "URL filtering profiles", url_profiles, True),
    Report("urlcat", "URL filtering", "URL actions per category",
           url_category_actions, True),
    Report("customurl", "URL filtering", "Custom URL categories", custom_url_categories, True),
    Report("edl", "URL filtering", "External dynamic lists", external_lists, True),
    # Profiles and objects
    Report("profgroups", "Profiles & objects", "Security profile groups", profile_groups, True),
    Report("profiles", "Profiles & objects", "Security profiles",
           security_profiles, True),
    Report("addr", "Profiles & objects", "Address objects", address_objects, True),
    Report("addrgrp", "Profiles & objects", "Address groups", address_groups, True),
    Report("svc", "Profiles & objects", "Service objects", service_objects, True),
    Report("svcgrp", "Profiles & objects", "Service groups", service_groups, True),
    # VPN
    Report("ipsec", "VPN", "IPsec tunnels", op_report("<show><vpn><flow></flow></vpn></show>")),
    Report("ike", "VPN", "IKE SAs", op_report("<show><vpn><ike-sa></ike-sa></vpn></show>")),
    Report("gpusers", "VPN", "GlobalProtect users",
           op_report("<show><global-protect-gateway><current-user></current-user>"
                     "</global-protect-gateway></show>")),
]
BY_ID = {r.id: r for r in CATALOG}
BY_LABEL = {r.label: r for r in CATALOG}


# --------------------------------------------------------------------------------------
# Custom commands typed by the user
# --------------------------------------------------------------------------------------
def _is_value(tok: str) -> bool:
    return bool(re.search(r"[0-9/.:@]", tok)) or tok in ("all",)


def cli_to_xml(cmd: str) -> str:
    """'show system info' -> <show><system><info></info></system></show>.

    Keywords become nested tags; a token that looks like a value (has digits, '/', '.',
    ':' or is 'all', or was quoted) becomes the text of the tag before it. Covers simple
    commands; for anything else paste the XML from the firewall's API browser."""
    cmd = cmd.strip()
    if cmd.startswith("<"):
        return cmd
    if "|" in cmd:
        raise ValueError("'| match' filters only work over SSH. Pick the fields from the "
                         "CSV instead, or use the SSH tab.")
    toks = shlex.split(cmd)
    if not toks or toks[0] != "show":
        raise ValueError("Only 'show …' commands can be typed here (the API tab is "
                         "read-only). Use the SSH tab for anything else.")
    quoted = set(re.findall(r"""["']([^"']*)["']""", cmd))
    opened: list[str] = []
    out = ""
    last_was_tag = False
    for tok in toks:
        if last_was_tag and (tok in quoted or _is_value(tok)):
            out += f"{_esc(tok)}</{opened.pop()}>"      # value closes the tag before it
            last_was_tag = False
        else:
            if not re.fullmatch(r"[A-Za-z][\w-]*", tok):
                raise ValueError(f"Can't turn '{tok}' into XML; paste the XML instead.")
            out += f"<{tok}>"
            opened.append(tok)
            last_was_tag = True
    for tag in reversed(opened):
        out += f"</{tag}>"
    return out


def _esc(v: str) -> str:
    return v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def custom_report(cmd: str) -> Report:
    xml = cli_to_xml(cmd)
    return Report(f"custom:{cmd}", "Custom", cmd, op_report(xml))


# --------------------------------------------------------------------------------------
# Per-firewall run
# --------------------------------------------------------------------------------------
def shared_key(hosts: list[str], username: str, password: str, timeout: int,
               max_tries: int = 5) -> tuple[str, str]:
    """Generate one API key from the first firewall that answers (tries up to max_tries).
    Returns (key, host). Raises AuthError at once on bad credentials, so a wrong password
    isn't tried on hundreds of firewalls (account lockout); raises OSError/ApiError if
    none of the firewalls answered."""
    last: Exception | None = None
    for host in hosts[:max_tries]:
        try:
            log.info("Getting shared API key from %s", host)
            return keygen(host, username, password, timeout), host
        except AuthError:
            raise
        except Exception as e:
            log.warning("Could not get API key from %s: %s", host,
                        getattr(e, "reason", None) or e)
            last = e
    raise last or ApiError("no firewalls to get an API key from")


def _collect(host: str, key: str, reports: list[Report], settings: pr.Settings,
             dr: pr.DeviceResult) -> Session:
    """Run every report on one firewall with the given key, filling dr.results."""
    dr.results = []
    s = Session(host, key, settings)
    for rep in reports:
        cr = pr.CommandResult(command=rep.label, parser="api")
        try:
            log.info("[%s] report: %s", host, rep.label)
            cr.parsed = rep.run(s)
            if isinstance(cr.parsed, list):
                cr.raw = f"{len(cr.parsed)} rows"
                if not cr.parsed and rep.uses_config and not s.described:
                    s.described = True
                    log.info("[%s] '%s' found nothing. Config layout: %s",
                             host, rep.label, s.describe())
        except AuthError:
            raise
        except ApiError as e:
            cr.error = str(e)
        except (URLError, TimeoutError, ConnectionError, OSError):
            raise                       # network problem -> retry the firewall
        except Exception as e:          # parsing surprise: keep the other reports
            cr.error = f"{type(e).__name__}: {e}"
            log.exception("[%s] %s failed", host, rep.label)
        dr.results.append(cr)
    return s


def _hostname(s: Session, dr: pr.DeviceResult) -> str:
    """The firewall's hostname: from System info if that report ran, else one small
    extra request. Never fails the firewall."""
    for cr in dr.results:
        if isinstance(cr.parsed, dict) and cr.parsed.get("hostname"):
            return cr.parsed["hostname"]
    try:
        return s.op("<show><system><info></info></system></show>").findtext(
            "system/hostname", "").strip()
    except Exception as e:
        log.info("[%s] could not read hostname: %s", s.host, e)
        return ""


def run_on_device_api(host: str, reports: list[Report], username: str, password: str,
                      api_key: str, settings: pr.Settings) -> pr.DeviceResult:
    dr = pr.DeviceResult(host=host, started=datetime.now().isoformat(timespec="seconds"))
    t0 = time.time()
    for attempt in range(1, settings.retries + 2):
        dr.attempts, dr.results = attempt, []
        try:
            log.info("[%s] API attempt %d/%d", host, attempt, settings.retries + 1)
            if api_key:
                try:
                    s = _collect(host, api_key, reports, settings, dr)
                except AuthError:
                    if not (username and password):
                        raise
                    # This firewall doesn't accept the shared key: log in to it directly
                    log.info("[%s] shared API key rejected; generating this firewall's own",
                             host)
                    s = _collect(host, keygen(host, username, password, settings.conn_timeout),
                                 reports, settings, dr)
            else:
                s = _collect(host, keygen(host, username, password, settings.conn_timeout),
                             reports, settings, dr)
            dr.hostname = _hostname(s, dr)
            errors = [r for r in dr.results if r.error]
            dr.status = ("success" if not errors else
                         "partial" if len(errors) < len(dr.results) else "failed")
            dr.error = "; ".join([f"{r.command}: {r.error}" for r in errors] + s.notes)[:1000]
            break
        except AuthError as e:
            dr.status, dr.error = "auth_failed", f"Authentication failed: {e}"
            log.error("[%s] %s", host, dr.error)
            break
        except Exception as e:
            dr.status = "failed"
            reason = getattr(e, "reason", None) or e
            dr.error = f"{type(e).__name__}: {reason}"
            log.warning("[%s] attempt %d failed: %s", host, attempt, dr.error)
            if attempt <= settings.retries:
                time.sleep(min(2 ** attempt, 15))
    dr.duration_s = round(time.time() - t0, 1)
    dr.finished = datetime.now().isoformat(timespec="seconds")
    log.info("[%s] finished: %s in %.1fs", host, dr.status, dr.duration_s)
    return dr
