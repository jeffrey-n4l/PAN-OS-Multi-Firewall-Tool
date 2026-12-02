# PAN-OS REST API reference (v11.2)

Generated from the OpenAPI definition served by the firewall at
`https://<firewall>/restapi-doc/` (PAN-OS 11.2).
The full definition is in `panos-rest-api-11.2.openapi.json` next to this file (not
committed); use it when exact schemas are needed.

## Basics

- **Base URL:** `https://<firewall>/restapi/v11.2/<Group>/<Resource>`
- **Auth:** API key in the `X-PAN-KEY` header (same key as the XML API; get one with
  `type=keygen`). The spec also lists HTTP basic auth.
- **Methods:** `GET` list/read, `POST` create, `PUT` edit (replaces the entry),
  `DELETE` delete. Special actions: `:rename` (`newname`), `:move`
  (`where`=top/bottom/before/after, `dst`), `System/Configuration:commit`.
- **Common query parameters:**
  - `location` — where the entry lives. Values depend on the resource (listed below):
    `shared`, `vsys`, `predefined`, `panorama-pushed` (pushed from Panorama into a vsys),
    `panorama-pushed-shared` (pushed to shared). Writes only allow `shared`/`vsys`.
  - `vsys` — vsys name when `location=vsys` (e.g. `vsys1`).
  - `name` — one entry; omit on GET to list all.
  - `output-format` / `input-format` — `json` (default) or `xml`.
- **Response:** `{"@status": "success", "@code": "19", "result": {"@count": "N",
  "entry": [ ... ]}}`. Each entry has `@name`, plus read-only `@location` and `@vsys`.
- **List fields** are objects with a `member` array, e.g. `"source": {"member": ["any"]}`.
- **Scope:** configuration only (objects, policies, network, some device settings).
  No operational data (hit counts, sessions, licenses, system info, routes, VPN state):
  those stay on the XML API (`type=op`), as the multi-firewall tool already does.
- Network/Device resources take no `location` on writes and only `panorama-pushed` on
  reads (template config pushed from Panorama).

## Contents

- **General**: [key-generation](#key-generation)
- **Objects**: [objects-addresses](#objects-addresses), [objects-address-groups](#objects-address-groups), [objects-regions](#objects-regions), [objects-dynamic-user-groups](#objects-dynamic-user-groups), [objects-applications](#objects-applications), [objects-application-groups](#objects-application-groups), [objects-application-filters](#objects-application-filters), [objects-services](#objects-services), [objects-service-groups](#objects-service-groups), [objects-tags](#objects-tags), [objects-global-protect-hip-objects](#objects-global-protect-hip-objects), [objects-global-protect-hip-profiles](#objects-global-protect-hip-profiles), [objects-external-dynamic-lists](#objects-external-dynamic-lists), [objects-custom-data-patterns](#objects-custom-data-patterns), [objects-custom-spyware-signatures](#objects-custom-spyware-signatures), [objects-custom-vulnerability-signatures](#objects-custom-vulnerability-signatures), [objects-custom-url-categories](#objects-custom-url-categories), [objects-antivirus-security-profiles](#objects-antivirus-security-profiles), [objects-anti-spyware-security-profiles](#objects-anti-spyware-security-profiles), [objects-vulnerability-protection-security-profiles](#objects-vulnerability-protection-security-profiles), [objects-url-filtering-security-profiles](#objects-url-filtering-security-profiles), [objects-file-blocking-security-profiles](#objects-file-blocking-security-profiles), [objects-wildfire-analysis-security-profiles](#objects-wildfire-analysis-security-profiles), [objects-data-filtering-security-profiles](#objects-data-filtering-security-profiles), [objects-dos-protection-security-profiles](#objects-dos-protection-security-profiles), [objects-gtp-protection-security-profiles](#objects-gtp-protection-security-profiles), [objects-sctp-protection-security-profiles](#objects-sctp-protection-security-profiles), [objects-security-profile-groups](#objects-security-profile-groups), [objects-log-forwarding-profiles](#objects-log-forwarding-profiles), [objects-authentications](#objects-authentications), [objects-decryption-profiles](#objects-decryption-profiles), [objects-packet-broker-profiles](#objects-packet-broker-profiles), [objects-sdwan-path-quality-profiles](#objects-sdwan-path-quality-profiles), [objects-sdwan-saas-quality-profiles](#objects-sdwan-saas-quality-profiles), [objects-sdwan-traffic-distribution-profiles](#objects-sdwan-traffic-distribution-profiles), [objects-sdwan-error-correction-profiles](#objects-sdwan-error-correction-profiles), [objects-schedules](#objects-schedules)
- **Policies**: [policies-security-rules](#policies-security-rules), [policies-nat-rules](#policies-nat-rules), [policies-qos-rules](#policies-qos-rules), [policies-policy-based-forwarding-rules](#policies-policy-based-forwarding-rules), [policies-decryption-rules](#policies-decryption-rules), [policies-network-packet-broker-rules](#policies-network-packet-broker-rules), [policies-tunnel-inspection-rules](#policies-tunnel-inspection-rules), [policies-application-override-rules](#policies-application-override-rules), [policies-authentication-rules](#policies-authentication-rules), [policies-dos-rules](#policies-dos-rules), [policies-sdwan-rules](#policies-sdwan-rules)
- **Network**: [network-ethernet-interfaces](#network-ethernet-interfaces), [network-aggregate-ethernet-interfaces](#network-aggregate-ethernet-interfaces), [network-vlan-interfaces](#network-vlan-interfaces), [network-loopback-interfaces](#network-loopback-interfaces), [network-tunnel-interfaces](#network-tunnel-interfaces), [network-sdwan-interfaces](#network-sdwan-interfaces), [network-vlans](#network-vlans), [network-virtual-wires](#network-virtual-wires), [network-virtual-routers](#network-virtual-routers), [network-ipsec-tunnels](#network-ipsec-tunnels), [network-gre-tunnels](#network-gre-tunnels), [network-dhcp-servers](#network-dhcp-servers), [network-dhcp-relays](#network-dhcp-relays), [network-dns-proxies](#network-dns-proxies), [network-gp-portals](#network-gp-portals), [network-gp-gateways](#network-gp-gateways), [network-gp-gateway-agent-tunnels](#network-gp-gateway-agent-tunnels), [network-gp-gateway-satellite-tunnels](#network-gp-gateway-satellite-tunnels), [network-gp-mdm-servers](#network-gp-mdm-servers), [network-gp-clientless-apps](#network-gp-clientless-apps), [network-gp-clientless-app-groups](#network-gp-clientless-app-groups), [network-gp-dhcp-profiles](#network-gp-dhcp-profiles), [network-qos-interfaces](#network-qos-interfaces), [network-lldp](#network-lldp), [network-gp-ipsec-crypto-network-profiles](#network-gp-ipsec-crypto-network-profiles), [network-ike-gateway-network-profiles](#network-ike-gateway-network-profiles), [network-ike-crypto-network-profiles](#network-ike-crypto-network-profiles), [network-ipsec-crypto-network-profiles](#network-ipsec-crypto-network-profiles), [network-tunnel-monitor-network-profiles](#network-tunnel-monitor-network-profiles), [network-interface-management-network-profiles](#network-interface-management-network-profiles), [network-zone-protection-network-profiles](#network-zone-protection-network-profiles), [network-qos-network-profiles](#network-qos-network-profiles), [network-lldp-network-profiles](#network-lldp-network-profiles), [network-bfd-network-profiles](#network-bfd-network-profiles), [network-sdwan-interface-profiles](#network-sdwan-interface-profiles)
- **Device**: [device-snmp-trap-server-profiles](#device-snmp-trap-server-profiles), [device-syslog-server-profiles](#device-syslog-server-profiles), [device-email-server-profiles](#device-email-server-profiles), [device-http-server-profiles](#device-http-server-profiles), [device-ldap-server-profiles](#device-ldap-server-profiles), [device-log-interface-setting](#device-log-interface-setting), [device-virtual-systems](#device-virtual-systems)
- **System**: [system-configuration](#system-configuration)

## General

### key-generation

To use the API, generate the API key required for authenticating API calls.

- `/api/?type=keygen` — GET
  - GET: Generate API Key — params: type, user, password

## Objects

### objects-addresses

Manages address objects that allow you to reuse the same object as a source or destination address across all the policy rulebases without having to add the address manually each time.

- `/restapi/v11.2/Objects/Addresses` — GET, POST, PUT, DELETE
  - GET: List addresses — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an address — params: name, location=shared|vsys, vsys?
  - PUT: Edit an address — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an address — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/Addresses:rename` — POST
  - POST: Rename an address — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - *variant `ip-netmask`*: `ip-netmask` (string (ip)), `tag` (member list)
  - *variant `ip-range`*: `ip-range` (string (ip-range)), `tag` (member list)
  - *variant `ip-wildcard`*: `ip-wildcard` (string (ip-wildcard-mask (ipv4/ipv4))), `tag` (member list)
  - *variant `fqdn`*: `fqdn` (string), `tag` (member list)

### objects-address-groups

Manages address groups that simplify the creation of policy rules.

- `/restapi/v11.2/Objects/AddressGroups` — GET, POST, PUT, DELETE
  - GET: List address groups — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an address group — params: name, location=shared|vsys, vsys?
  - PUT: Edit an address group — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an address group — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/AddressGroups:rename` — POST
  - POST: Rename an address group — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `dynamic` — object: `filter`
  - *variant `static`*: `static` (member list), `tag` (member list)
  - *variant `dynamic`*: `tag` (member list)

### objects-regions

Manages policy rules that are specific to countries or regions.

- `/restapi/v11.2/Objects/Regions` — GET, POST, PUT, DELETE
  - GET: List regions — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a region — params: name, location=vsys, vsys?
  - PUT: Edit a region — params: name, location=vsys, vsys?
  - DELETE: Delete a region — params: name, location=vsys, vsys?
- `/restapi/v11.2/Objects/Regions:rename` — POST
  - POST: Rename a region — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `geo-location` — object: `latitude`, `longitude`
  - `address` — member list

### objects-dynamic-user-groups

Manages dynamic user groups.

- `/restapi/v11.2/Objects/DynamicUserGroups` — GET, POST, PUT, DELETE
  - GET: List dynamic user groups — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a dynamic user group — params: name, location=shared|vsys, vsys?
  - PUT: Edit a dynamic user group — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a dynamic user group — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/DynamicUserGroups:rename` — POST
  - POST: Rename a dynamic user group — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `filter` — string — tag-based filter
  - `tag` — member list — Tags for dynamic user group object

### objects-applications

Manages application definitions.

- `/restapi/v11.2/Objects/Applications` — GET, POST, PUT, DELETE
  - GET: List applications — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an application — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an application — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an application — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/Applications:rename` — POST
  - POST: Rename an application — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `default` — choice of: `port`, `ident-by-ip-protocol`, `ident-by-icmp-type`, `ident-by-icmp6-type`
  - `category` — string
  - `subcategory` — string
  - `technology` — string
  - `description` — string
  - `timeout` — integer 0–604800 — timeout in seconds
  - `tcp-timeout` — integer 0–604800 — timeout in seconds
  - `udp-timeout` — integer 0–604800 — timeout in seconds
  - `tcp-half-closed-timeout` — integer 1–604800 — timeout for half-close session in seconds
  - `tcp-time-wait-timeout` — integer 1–600 — timeout for session in time_wait state in seconds
  - `risk` — integer 1–5
  - `evasive-behavior` — one of: `yes`, `no`
  - `consume-big-bandwidth` — one of: `yes`, `no`
  - `used-by-malware` — one of: `yes`, `no`
  - `able-to-transfer-file` — one of: `yes`, `no`
  - `has-known-vulnerability` — one of: `yes`, `no`
  - `tunnel-other-application` — one of: `yes`, `no`
  - `tunnel-applications` — one of: `yes`, `no`
  - `prone-to-misuse` — one of: `yes`, `no`
  - `pervasive-use` — one of: `yes`, `no`
  - `file-type-ident` — one of: `yes`, `no`
  - `virus-ident` — one of: `yes`, `no`
  - `data-ident` — one of: `yes`, `no`
  - `no-appid-caching` — one of: `yes`, `no`
  - `alg-disable-capability` — string
  - `parent-app` — string
  - `signature` — object: `entry`

### objects-application-groups

Manages application groups.

- `/restapi/v11.2/Objects/ApplicationGroups` — GET, POST, PUT, DELETE
  - GET: List application groups — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an application group — params: name, location=shared|vsys, vsys?
  - PUT: Edit an application group — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an application group — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/ApplicationGroups:rename` — POST
  - POST: Rename an application group — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `members` — member list

### objects-application-filters

Manages application filters, which are used to create security policies based on application characteristics.

- `/restapi/v11.2/Objects/ApplicationFilters` — GET, POST, PUT, DELETE
  - GET: List application filters — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an application filter — params: name, location=shared|vsys, vsys?
  - PUT: Edit an application filter — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an application filter — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/ApplicationFilters:rename` — POST
  - POST: Rename an application filter — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `category` — member list
  - `subcategory` — member list
  - `technology` — member list
  - `evasive` — one of: `yes`
  - `excessive-bandwidth-use` — one of: `yes`
  - `used-by-malware` — one of: `yes`
  - `transfers-files` — one of: `yes`
  - `has-known-vulnerabilities` — one of: `yes`
  - `tunnels-other-apps` — one of: `yes`
  - `prone-to-misuse` — one of: `yes`
  - `pervasive` — one of: `yes`
  - `is-saas` — one of: `yes`
  - `new-appid` — one of: `yes`
  - `risk` — member list
  - `saas-certifications` — member list
  - `saas-risk` — member list
  - `tagging` — choice of: `no-tag`, `tag`
  - `exclude` — member list

### objects-services

Manages service objects, which are used to identify network services that applications can or can not use.

- `/restapi/v11.2/Objects/Services` — GET, POST, PUT, DELETE
  - GET: List services — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a service — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a service — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a service — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/Services:rename` — POST
  - POST: Rename a service — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `protocol` — choice of: `tcp`, `udp`
  - `tag` — member list — Tags for service object

### objects-service-groups

Manages service groups.

- `/restapi/v11.2/Objects/ServiceGroups` — GET, POST, PUT, DELETE
  - GET: List service groups — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a service group — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a service group — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a service group — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/ServiceGroups:rename` — POST
  - POST: Rename a service group — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `members` — member list
  - `tag` — member list — Tags for service group object

### objects-tags

Manages tags, which are keywords and colors that can be assigned to address objects, address groups (static and dynamic), zones, services, service groups, and policy rules.

- `/restapi/v11.2/Objects/Tags` — GET, POST, PUT, DELETE
  - GET: List tags — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a tag — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a tag — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a tag — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/Tags:rename` — POST
  - POST: Rename a tag — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `color` — one of: `color1`, `color2`, `color3`, `color4`, `color5`, `color6`, `color7`, `color8`, `color9`, `color10` …
  - `comments` — string

### objects-global-protect-hip-objects

Manages HIP objects that serve as the building blocks for creating HIP profiles which you can attach to Security policy rules.

- `/restapi/v11.2/Objects/GlobalProtectHIPObjects` — GET, POST, PUT, DELETE
  - GET: List HIP objects — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a HIP object — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a HIP object — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a HIP object — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/GlobalProtectHIPObjects:rename` — POST
  - POST: Rename a HIP object — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `host-info` — object: `criteria`
  - `network-info` — object: `criteria`
  - `patch-management` — object: `criteria`, `vendor`, `exclude-vendor`
  - `data-loss-prevention` — object: `criteria`, `vendor`, `exclude-vendor`
  - `firewall` — object: `criteria`, `vendor`, `exclude-vendor`
  - `anti-malware` — object: `criteria`, `vendor`, `exclude-vendor`
  - `disk-backup` — object: `criteria`, `vendor`, `exclude-vendor`
  - `disk-encryption` — object: `criteria`, `vendor`, `exclude-vendor`
  - `custom-checks` — object: `criteria`
  - `mobile-device` — object: `criteria`
  - `certificate` — object: `criteria`

### objects-global-protect-hip-profiles

Manages HIP profiles which are a collection of HIP objects.

- `/restapi/v11.2/Objects/GlobalProtectHIPProfiles` — GET, POST, PUT, DELETE
  - GET: List HIP profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a HIP profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a HIP profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a HIP profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/GlobalProtectHIPProfiles:rename` — POST
  - POST: Rename a HIP profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `match` — string

### objects-external-dynamic-lists

Manages external dynamic lists.

- `/restapi/v11.2/Objects/ExternalDynamicLists` — GET, POST, PUT, DELETE
  - GET: List external dynamic lists — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an external dynamic list — params: name, location=shared|vsys, vsys?
  - PUT: Edit an external dynamic list — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an external dynamic list — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/ExternalDynamicLists:rename` — POST
  - POST: Rename an external dynamic list — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `type` — choice of: `predefined-ip`, `predefined-url`, `ip`, `domain`, `url`

### objects-custom-data-patterns

Manages custom data patterns that enable you to filter for sensitive information.

- `/restapi/v11.2/Objects/CustomDataPatterns` — GET, POST, PUT, DELETE
  - GET: List custom data patterns — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a custom data pattern — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a custom data pattern — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a custom data pattern — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/CustomDataPatterns:rename` — POST
  - POST: Rename a custom data pattern — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `pattern-type` — choice of: `predefined`, `regex`, `file-properties`

### objects-custom-spyware-signatures

Manages <a href="https://docs.paloaltonetworks.com/pan-os/10-0/pan-os-web-interface-help/objects/objects-custom-objects-spywarevulnerability.html">custom spyware signatures</a> used to identify spywa…

- `/restapi/v11.2/Objects/CustomSpywareSignatures` — GET, POST, PUT, DELETE
  - GET: List custom spyware signatures — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a custom spyware signature — params: name, location=shared|vsys, vsys?
  - PUT: Edit a custom spyware signature — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a custom spyware signature — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/CustomSpywareSignatures:rename` — POST
  - POST: Rename a custom spyware signature — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `threatname` — string (object-name) — alphanumeric string [ 0-9a-zA-Z._-]
  - `comment` — string
  - `severity` — string
  - `direction` — string
  - `default-action` — choice of: `alert`, `drop`, `reset-client`, `reset-server`, `reset-both`, `block-ip`, `allow`
  - `cve` — member list
  - `bugtraq` — member list
  - `vendor` — member list
  - `reference` — member list
  - `signature` — choice of: `standard`, `combination`

### objects-custom-vulnerability-signatures

Manages <a href="https://docs.paloaltonetworks.com/pan-os/10-0/pan-os-web-interface-help/objects/objects-custom-objects-spywarevulnerability.html">custom vulnerability signatures</a> used to identify…

- `/restapi/v11.2/Objects/CustomVulnerabilitySignatures` — GET, POST, PUT, DELETE
  - GET: List custom vulnerability signatures — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a custom vulnerability signature — params: name, location=shared|vsys, vsys?
  - PUT: Edit a custom vulnerability signature — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a custom vulnerability signature — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/CustomVulnerabilitySignatures:rename` — POST
  - POST: Rename a custom vulnerability signature — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `threatname` — string (object-name) — alphanumeric string [ 0-9a-zA-Z._-]
  - `affected-host` — object: `client`, `server`
  - `comment` — string
  - `severity` — string
  - `direction` — string
  - `default-action` — choice of: `alert`, `drop`, `reset-client`, `reset-server`, `reset-both`, `block-ip`, `allow`
  - `cve` — member list
  - `bugtraq` — member list
  - `vendor` — member list
  - `reference` — member list
  - `signature` — choice of: `standard`, `combination`

### objects-custom-url-categories

Manages custom URL categories.

- `/restapi/v11.2/Objects/CustomURLCategories` — GET, POST, PUT, DELETE
  - GET: List custom url categories — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a custom url category — params: name, location=shared|vsys, vsys?
  - PUT: Edit a custom url category — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a custom url category — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/CustomURLCategories:rename` — POST
  - POST: Rename a custom url category — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `list` — member list
  - `type` — string

### objects-antivirus-security-profiles

Manages Antivirus security profiles used to block known malicious files (malware, ransomware bots, and viruses) as they are coming into the network.

- `/restapi/v11.2/Objects/AntivirusSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List antivirus security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an antivirus security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an antivirus security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an antivirus security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/AntivirusSecurityProfiles:rename` — POST
  - POST: Rename an antivirus security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `packet-capture` — one of: `yes`, `no`
  - `wfrt-hold-mode` — one of: `yes`, `no`
  - `mlav-engine-filebased-enabled` — object: `entry`
  - `decoder` — object: `entry`
  - `application` — object: `entry`
  - `threat-exception` — object: `entry`
  - `mlav-exception` — object: `entry`

### objects-anti-spyware-security-profiles

Manages Anti-Spyware security profiles used to detect command-and-control traffic (C2) initiated from malicious code running on a server or endpoint and prevent compromised systems from establishing …

- `/restapi/v11.2/Objects/AntiSpywareSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List anti-spyware security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an anti-spyware security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an anti-spyware security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an anti-spyware security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/AntiSpywareSecurityProfiles:rename` — POST
  - POST: Rename an anti-spyware security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `botnet-domains` — object: `lists`, `dns-security-categories`, `advanced-dns-security-categories`, `misconfig-zone`, `whitelist`, `sinkhole`, `rtype-action`, `threat-exception`
  - `rules` — object: `entry`
  - `threat-exception` — object: `entry`
  - `cloud-inline-analysis` — one of: `yes`, `no` — Enable cloud inline analysis
  - `mica-engine-spyware-enabled` — object: `entry`
  - `inline-exception-edl-url` — member list
  - `inline-exception-ip-address` — member list

### objects-vulnerability-protection-security-profiles

Manages Vulnerability Protection security profiles used to protect against buffer overflows, illegal code execution, and other attempts to exploit client- and server-side vulnerabilities.

- `/restapi/v11.2/Objects/VulnerabilityProtectionSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List vulnerability protection security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a vulnerability protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a vulnerability protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a vulnerability protection security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/VulnerabilityProtectionSecurityProfiles:rename` — POST
  - POST: Rename a vulnerability protection security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `rules` — object: `entry`
  - `threat-exception` — object: `entry`
  - `cloud-inline-analysis` — one of: `yes`, `no` — Enable cloud inline analysis
  - `mica-engine-vulnerability-enabled` — object: `entry`
  - `inline-exception-edl-url` — member list
  - `inline-exception-ip-address` — member list

### objects-url-filtering-security-profiles

Manages URL Filtering security profiles used to control access to web content based on URL category as well as to detect and prevent users from submitting credentials to web sites.

- `/restapi/v11.2/Objects/URLFilteringSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List url filtering security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an url filtering security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an url filtering security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an url filtering security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/URLFilteringSecurityProfiles:rename` — POST
  - POST: Rename an url filtering security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `allow` — member list — Categories to allow
  - `alert` — member list — Categories to alert on
  - `block` — member list — Categories to block
  - `continue` — member list — Categories to block/continue
  - `override` — member list — Categories to admin override
  - `isolate` — member list — Categories to remote-browser-isolate
  - `block-reply` — member list — Reply a simple page with specified response code
  - `credential-enforcement` — object: `mode`, `log-severity`, `allow`, `alert`, `block`, `continue`
  - `enable-container-page` — one of: `yes`, `no` — Track container page
  - `log-container-page-only` — one of: `yes`, `no` — Log container page only
  - `safe-search-enforcement` — one of: `yes`, `no` — Safe-Search will be enforced if it is set
  - `log-http-hdr-xff` — one of: `yes`, `no` — Log HTTP Header X-Forwarded-For field
  - `log-http-hdr-user-agent` — one of: `yes`, `no` — Log HTTP Header User-Agent field
  - `log-http-hdr-referer` — one of: `yes`, `no` — Log HTTP Header Referer field
  - `http-header-insertion` — object: `entry`
  - `local-inline-cat` — one of: `yes`, `no` — Enable local inline categorization
  - `cloud-inline-cat` — one of: `yes`, `no` — Enable cloud inline categorization
  - `mlav-category-exception` — member list

### objects-file-blocking-security-profiles

Manages File Blocking security profiles used to block users from uploading or downloading specified file types or to generate an alert when a user attempts to upload or download specified file types.

- `/restapi/v11.2/Objects/FileBlockingSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List file blocking security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a file blocking security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a file blocking security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a file blocking security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/FileBlockingSecurityProfiles:rename` — POST
  - POST: Rename a file blocking security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `rules` — object: `entry`

### objects-wildfire-analysis-security-profiles

Manages WildFire Analysis security profiles used to specify what files the firewall should forward to WildFire for analysis based on application, file type, and transmission direction (upload or down…

- `/restapi/v11.2/Objects/WildFireAnalysisSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List WildFire analysis security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a WildFire analysis security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a WildFire analysis security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a WildFire analysis security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/WildFireAnalysisSecurityProfiles:rename` — POST
  - POST: Rename a WildFire analysis security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `cloud-inline-analysis` — one of: `yes`, `no` — Enable cloud inline analysis
  - `mica-engine-wildfire-rules` — object: `entry`
  - `description` — string
  - `rules` — object: `entry`

### objects-data-filtering-security-profiles

Manages Data Filtering security profiles used to prevent sensitive information—such as credit card or social security numbers—from leaving the protected network.

- `/restapi/v11.2/Objects/DataFilteringSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List data filtering security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a data filtering security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a data filtering security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a data filtering security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/DataFilteringSecurityProfiles:rename` — POST
  - POST: Rename a data filtering security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `data-capture` — one of: `yes`, `no`
  - `rules` — object: `entry`

### objects-dos-protection-security-profiles

Manages DoS Protection security profiles used to protect against new session IP flood attacks and provide resource protection (maximum concurrent session limits for specified endpoints and resources).

- `/restapi/v11.2/Objects/DoSProtectionSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List DoS protection security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a DoS protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a DoS protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a DoS protection security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/DoSProtectionSecurityProfiles:rename` — POST
  - POST: Rename a DoS protection security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `type` — one of: `aggregate`, `classified`
  - `description` — string
  - `flood` — object: `tcp-syn`, `udp`, `icmp`, `icmpv6`, `other-ip`
  - `resource` — object: `sessions`

### objects-gtp-protection-security-profiles

Manages GTP Protection security profiles used to inspect GTP traffic on firewalls with GTP Security enabled.

- `/restapi/v11.2/Objects/GTPProtectionSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List GTP protection security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a GTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a GTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a GTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/GTPProtectionSecurityProfiles:rename` — POST
  - POST: Rename a GTP protection security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `gtp-inspection` — object: `gtp-c`, `gtp-u`, `gtp-5g-c`, `pfcp`
  - `correlation` — object: `ueip-correlation`, `mode`, `source`, `log-at-ueip-start`, `log-at-ueip-end`, `up-gtpu`
  - `filtering` — object: `imsi-prefix`, `apn`, `rat`
  - `tunnel-limit` — object: `gtp-u`, `log-frequency`
  - `overbilling` — object: `vsys`
  - `gtp-log` — object: `gtpv1c-allowed-messages`, `gtpv2c-allowed-messages`, `gtpu-allowed-messages`, `gtp-5g-allowed-messages`, `pfcp-allowed-messages`, `user-location`, `packet-capture`

### objects-sctp-protection-security-profiles

Manages SCTP Protection security profiles used to validate and filter SCTP chunks on firewalls with SCTP Security enabled.

- `/restapi/v11.2/Objects/SCTPProtectionSecurityProfiles` — GET, POST, PUT, DELETE
  - GET: List SCTP protection security profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a SCTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a SCTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a SCTP protection security profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/SCTPProtectionSecurityProfiles:rename` — POST
  - POST: Rename a SCTP protection security profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `sctp-inspection` — object: `validity-checks`, `multihoming`, `log-setting`
  - `sctp-filtering` — object: `sctp-ppid`, `sctp-ss7`, `sctp-diameter`

### objects-security-profile-groups

Manages Security Profile groups, which is a set of security profiles that can be treated as a unit and then easily added to security policy rules.

- `/restapi/v11.2/Objects/SecurityProfileGroups` — GET, POST, PUT, DELETE
  - GET: List security profile groups — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a security profile group — params: name, location=shared|vsys, vsys?
  - PUT: Edit a security profile group — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a security profile group — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/SecurityProfileGroups:rename` — POST
  - POST: Rename a security profile group — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `virus` — member list
  - `spyware` — member list
  - `vulnerability` — member list
  - `gtp` — member list
  - `sctp` — member list
  - `url-filtering` — member list
  - `file-blocking` — member list
  - `wildfire-analysis` — member list
  - `data-filtering` — member list

### objects-log-forwarding-profiles

Manages the log forwarding options available to you.

- `/restapi/v11.2/Objects/LogForwardingProfiles` — GET, POST, PUT, DELETE
  - GET: List log forwarding profiles — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a log forwarding profile — params: name, location=shared|vsys, vsys?
  - PUT: Edit a log forwarding profile — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a log forwarding profile — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/LogForwardingProfiles:rename` — POST
  - POST: Rename a log forwarding profile — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `enhanced-application-logging` — one of: `yes`, `no` — Enabling enhanced-application-logging
  - `match-list` — object: `entry`

### objects-authentications

Manages authentication enforcement objects that specifies the method and service to use for authenticating end users who access your network resources.

- `/restapi/v11.2/Objects/AuthenticationEnforcements` — GET, POST, PUT, DELETE
  - GET: List authentication enforcements — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an authentication enforcement — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an authentication enforcement — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an authentication enforcement — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/AuthenticationEnforcements:rename` — POST
  - POST: Rename an authentication enforcement — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `authentication-method` — one of: `web-form`, `no-captive-portal`, `browser-challenge`
  - `authentication-profile` — string — Authentication profile to use for authentication.
  - `message` — string — Customizable message

### objects-decryption-profiles

Manages Decryption profiles which enable you to block and control specific aspects of SSL and SSH traffic that you have specified for decryption, as well as traffic that you have explicitly excluded …

- `/restapi/v11.2/Objects/DecryptionProfiles` — GET, POST, PUT, DELETE
  - GET: List decryption profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a decryption profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a decryption profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a decryption profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/DecryptionProfiles:rename` — POST
  - POST: Rename a decryption profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `interface` — string — decrypt mirror port
  - `forwarded-only` — one of: `yes`, `no` — mirror after security policy allow
  - `ssl-forward-proxy` — object: `block-expired-certificate`, `block-untrusted-issuer`, `block-tls13-downgrade-no-resource`, `restrict-cert-exts`, `block-unsupported-version`, `block-unsupported-cipher`, `block-client-cert`, `block-if-no-resource`, `block-if-hsm-unavailable`, `block-unknown-cert`, `block-if-sni-mismatch`, `block-timeout-cert` …
  - `ssl-inbound-proxy` — object: `block-unsupported-version`, `block-unsupported-cipher`, `block-if-no-resource`, `block-tls13-downgrade-no-resource`, `block-if-hsm-unavailable`
  - `ssl-protocol-settings` — object: `min-version`, `max-version`, `keyxchg-algo-rsa`, `keyxchg-algo-dhe`, `keyxchg-algo-ecdhe`, `enc-algo-3des`, `enc-algo-rc4`, `enc-algo-aes-128-cbc`, `enc-algo-aes-256-cbc`, `enc-algo-aes-128-gcm`, `enc-algo-aes-256-gcm`, `enc-algo-chacha20-poly1305` …
  - `ssl-no-proxy` — object: `block-expired-certificate`, `block-untrusted-issuer`
  - `ssh-proxy` — object: `block-unsupported-version`, `block-unsupported-alg`, `block-ssh-errors`, `block-if-no-resource`

### objects-packet-broker-profiles

Manages Packet Broker profiles that enable the firewall to act as a Network Packet Broker.

- `/restapi/v11.2/Objects/PacketBrokerProfiles` — GET, POST, PUT, DELETE
  - GET: List packet broker profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a packet broker profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit a packet broker profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete a packet broker profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/PacketBrokerProfiles:rename` — POST
  - POST: Rename a packet broker profile — params: name, location=predefined|shared|vsys, vsys?, newname

  Entry fields:
  - `description` — string
  - `interface-primary` — string — primary interface (Interface #1)
  - `interface-secondary` — string — secondary interface (Interface #2)
  - `flow` — one of: `unidirectional`, `bidirectional`
  - *variant `transparent`*: `transparent` (object), `health-check` (object)
  - *variant `routed`*: `routed` (object), `health-check` (object)

### objects-sdwan-path-quality-profiles

Manages Path Quality profiles, which define the maximum path health thresholds an application can withstand before it is necessary to fail over to a healthier path.

- `/restapi/v11.2/Objects/SDWANPathQualityProfiles` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Path Quality Profiles — params: name?, location=predefined|shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an SD-WAN Path Quality Profile — params: name, location=predefined|shared|vsys, vsys?
  - PUT: Edit an SD-WAN Path Quality Profile — params: name, location=predefined|shared|vsys, vsys?
  - DELETE: Delete an SD-WAN Path Quality Profile — params: name, location=predefined|shared|vsys, vsys?
- `/restapi/v11.2/Objects/SDWANPathQualityProfiles:rename` — POST
  - POST: Rename an SD-WAN Path Quality Profile — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `metric` — object: `latency`, `pkt-loss`, `jitter`

### objects-sdwan-saas-quality-profiles

Manages SaaS quality profile in either Adaptive, Static IP Address, or HTTP/HTTPS mode.

- `/restapi/v11.2/Objects/SDWANSaasQualityProfiles` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Saas Quality Profiles — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an SD-WAN Saas Quality Profile — params: name, location=shared|vsys, vsys?
  - PUT: Edit an SD-WAN Saas Quality Profile — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an SD-WAN Saas Quality Profile — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/SDWANSaasQualityProfiles:rename` — POST
  - POST: Rename an SD-WAN Saas Quality Profile — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `monitor-mode` — choice of: `adaptive`, `static-ip`, `http-https`
  - `ipv6-monitor-mode` — choice of: `adaptive`, `static-ip`, `http-https`

### objects-sdwan-traffic-distribution-profiles

Manages SD-WAN Traffic Distribution profiles, which specify how the firewall determines a new best path if the current preferred path fails a path quality requirement.

- `/restapi/v11.2/Objects/SDWANTrafficDistributionProfiles` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Traffic Distribution Profiles — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an SD-WAN Traffic Distribution Profile — params: name, location=shared|vsys, vsys?
  - PUT: Edit an SD-WAN Traffic Distribution Profile — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an SD-WAN Traffic Distribution Profile — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/SDWANTrafficDistributionProfiles:rename` — POST
  - POST: Rename an SD-WAN Traffic Distribution Profile — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `traffic-distribution` — one of: `Best Available Path`, `Top Down Priority`, `Weighted Session Distribution` — Enable Session Distribution across Links
  - `link-tags` — object: `entry` — Link-Tags for Interfaces identified by defined tags

### objects-sdwan-error-correction-profiles

Manages Error Creation profiles using either Forward Error Connection or Packet Duplication.

- `/restapi/v11.2/Objects/SDWANErrorCorrectionProfiles` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Error Correction Profiles — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create an SD-WAN Error Correction Profile — params: name, location=shared|vsys, vsys?
  - PUT: Edit an SD-WAN Error Correction Profile — params: name, location=shared|vsys, vsys?
  - DELETE: Delete an SD-WAN Error Correction Profile — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/SDWANErrorCorrectionProfiles:rename` — POST
  - POST: Rename an SD-WAN Error Correction Profile — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `activation-threshold` — integer 1–99 — Activate when pkt loss exceeds this threshold percentage
  - `mode` — choice of: `forward-error-correction`, `packet-duplication`

### objects-schedules

Manages the time period for which a rule is active.

- `/restapi/v11.2/Objects/Schedules` — GET, POST, PUT, DELETE
  - GET: List schedules — params: name?, location=shared|vsys|panorama-pushed|panorama-pushed-shared, vsys?
  - POST: Create a schedule — params: name, location=shared|vsys, vsys?
  - PUT: Edit a schedule — params: name, location=shared|vsys, vsys?
  - DELETE: Delete a schedule — params: name, location=shared|vsys, vsys?
- `/restapi/v11.2/Objects/Schedules:rename` — POST
  - POST: Rename a schedule — params: name, location=shared|vsys, vsys?, newname

  Entry fields:
  - `schedule-type` — choice of: `recurring`, `non-recurring`

## Policies

### policies-security-rules

Security policy rules reference security zones and enable you to allow, restrict, and track traffic on your network based on the application, user or user group, and service (port and protocol).

- `/restapi/v11.2/Policies/SecurityRules` — GET, POST, PUT, DELETE
  - GET: List security rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a security rule — params: name, location=vsys, vsys?
  - PUT: Edit a security rule — params: name, location=vsys, vsys?
  - DELETE: Delete a security rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/SecurityRules:rename` — POST
  - POST: Rename a security rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/SecurityRules:move` — POST
  - POST: Move a security rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `service` — member list
  - `category` — member list
  - `application` — member list
  - `source-hip` — member list
  - `destination-hip` — member list
  - `schedule` — string
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `saas-user-list` — member list
  - `saas-tenant-list` — member list
  - `action` — one of: `deny`, `allow`, `drop`, `reset-client`, `reset-server`, `reset-both`
  - `icmp-unreachable` — one of: `yes`, `no` — Send ICMP unreachable error when action is drop or reset
  - `disable-inspect` — one of: `yes`, `no`
  - `rule-type` — one of: `universal`, `intrazone`, `interzone`
  - `option` — object: `disable-server-response-inspection`
  - `log-setting` — string — Name of a Log Forwarding object
  - `log-start` — one of: `yes`, `no` — Log at session start
  - `log-end` — one of: `yes`, `no` — Log at session end (required for certain ACC tables)
  - `profile-setting` — choice of: `profiles`, `group`
  - `qos` — object: `marking`

### policies-nat-rules

Manages Network Address Translation (NAT) policy rules.

- `/restapi/v11.2/Policies/NatRules` — GET, POST, PUT, DELETE
  - GET: List NAT rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a NAT rule — params: name, location=vsys, vsys?
  - PUT: Edit a NAT rule — params: name, location=vsys, vsys?
  - DELETE: Delete a NAT rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/NatRules:rename` — POST
  - POST: Rename a NAT rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/NatRules:move` — POST
  - POST: Move a NAT rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `destination` — member list
  - `service` — string
  - `nat-type` — one of: `ipv4`, `nat64`, `nptv6` — type of nat
  - `to-interface` — string — Egress interface from route lookup
  - `source-translation` — choice of: `dynamic-ip-and-port`, `persistent-dynamic-ip-and-port`, `dynamic-ip`, `static-ip`
  - *variant `destination-translation`*: `destination-translation` (object), `active-active-device-binding` (one of: `primary`, `both`, `0`, `1`), `tag` (member list), `disabled` (one of: `yes`, `no`), `description` (string), `group-tag` (string)
  - *variant `dynamic-destination-translation`*: `dynamic-destination-translation` (object), `active-active-device-binding` (one of: `primary`, `both`, `0`, `1`), `tag` (member list), `disabled` (one of: `yes`, `no`), `description` (string), `group-tag` (string)

### policies-qos-rules

Manages Quality of Service (QoS) rules.

- `/restapi/v11.2/Policies/QoSRules` — GET, POST, PUT, DELETE
  - GET: List QoS rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a QoS rule — params: name, location=vsys, vsys?
  - PUT: Edit a QoS rule — params: name, location=vsys, vsys?
  - DELETE: Delete a QoS rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/QoSRules:rename` — POST
  - POST: Rename a QoS rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/QoSRules:move` — POST
  - POST: Move a QoS rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `service` — member list
  - `category` — member list
  - `application` — member list
  - `source-hip` — member list
  - `destination-hip` — member list
  - `schedule` — string
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `dscp-tos` — choice of: `any`, `codepoints`
  - `action` — object: `class`

### policies-policy-based-forwarding-rules

Manages Policy-Based Forwarding (PBF) rules.

- `/restapi/v11.2/Policies/PolicyBasedForwardingRules` — GET, POST, PUT, DELETE
  - GET: List policy based forwarding rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a policy based forwarding rule — params: name, location=vsys, vsys?
  - PUT: Edit a policy based forwarding rule — params: name, location=vsys, vsys?
  - DELETE: Delete a policy based forwarding rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/PolicyBasedForwardingRules:rename` — POST
  - POST: Rename a policy based forwarding rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/PolicyBasedForwardingRules:move` — POST
  - POST: Move a policy based forwarding rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — choice of: `zone`, `interface`
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `service` — member list
  - `schedule` — string
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `application` — member list
  - `action` — choice of: `forward`, `discard`, `no-pbf`
  - `enforce-symmetric-return` — object: `enabled`, `nexthop-address-list`
  - `active-active-device-binding` — one of: `both`, `0`, `1` — Device binding configuration in HA Active-Active mode

### policies-decryption-rules

Manages Decryption rules that allow the firewall to decrypt, inspect, and control inbound and outbound SSL and SSH connections.

- `/restapi/v11.2/Policies/DecryptionRules` — GET, POST, PUT, DELETE
  - GET: List decryption rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a decryption rule — params: name, location=vsys, vsys?
  - PUT: Edit a decryption rule — params: name, location=vsys, vsys?
  - DELETE: Delete a decryption rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/DecryptionRules:rename` — POST
  - POST: Rename a decryption rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/DecryptionRules:move` — POST
  - POST: Move a decryption rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `source-hip` — member list
  - `destination-hip` — member list
  - `service` — member list
  - `category` — member list
  - `action` — one of: `no-decrypt`, `decrypt`
  - `type` — choice of: `ssl-forward-proxy`, `ssh-proxy`, `ssl-inbound-inspection`
  - `profile` — string — decryption profile
  - `log-success` — one of: `yes`, `no` — Log successful TLS handshakes
  - `log-fail` — one of: `yes`, `no` — Log unsuccessful TLS handshakes
  - `log-setting` — string

### policies-network-packet-broker-rules

Manages policy rules that allow the firewall to decrypt, inspect, and control inbound and outbound SSL and SSH connections as well as plain text traffic.

- `/restapi/v11.2/Policies/NetworkPacketBrokerRules` — GET, POST, PUT, DELETE
  - GET: List Network Packet Broker rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a Network Packet Broker rule — params: name, location=vsys, vsys?
  - PUT: Edit a Network Packet Broker rule — params: name, location=vsys, vsys?
  - DELETE: Delete a Network Packet Broker rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/NetworkPacketBrokerRules:rename` — POST
  - POST: Rename a Network Packet Broker rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/NetworkPacketBrokerRules:move` — POST
  - POST: Move a Network Packet Broker rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `application` — member list
  - `service` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `source-hip` — member list
  - `destination-hip` — member list
  - `traffic-type` — object: `tls-decrypted`, `tls-encrypted`, `non-tls`
  - `action` — object: `packet-broker-profile`

### policies-tunnel-inspection-rules

Manages Tunnel Inspection rules.

- `/restapi/v11.2/Policies/TunnelInspectionRules` — GET, POST, PUT, DELETE
  - GET: List tunnel inspection rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a tunnel inspection rule — params: name, location=vsys, vsys?
  - PUT: Edit a tunnel inspection rule — params: name, location=vsys, vsys?
  - DELETE: Delete a tunnel inspection rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/TunnelInspectionRules:rename` — POST
  - POST: Rename a tunnel inspection rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/TunnelInspectionRules:move` — POST
  - POST: Move a tunnel inspection rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `application` — member list
  - `tunnel-id` — object: `vni`
  - `inspect-options` — object: `max-level-inspection`, `drop-over-max`, `drop-unknown-protocol`, `drop-strict-checking`, `return-vxlan-to-source`
  - `zone-assign` — object: `source`, `destination`
  - `monitor-options` — object: `monitor-name`, `monitor-id`, `log-setting-override`

### policies-application-override-rules

Manages application override rules.

- `/restapi/v11.2/Policies/ApplicationOverrideRules` — GET, POST, PUT, DELETE
  - GET: List application override rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create an application override rule — params: name, location=vsys, vsys?
  - PUT: Edit an application override rule — params: name, location=vsys, vsys?
  - DELETE: Delete an application override rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/ApplicationOverrideRules:rename` — POST
  - POST: Rename an application override rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/ApplicationOverrideRules:move` — POST
  - POST: Move an application override rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `protocol` — one of: `tcp`, `udp`
  - `port` — string (range-list)
  - `application` — string

### policies-authentication-rules

Manages Authentication rules that enable you to successfully authenticate an end user before he/she can access services and applications.

- `/restapi/v11.2/Policies/AuthenticationRules` — GET, POST, PUT, DELETE
  - GET: List authentication rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create an authentication rule — params: name, location=vsys, vsys?
  - PUT: Edit an authentication rule — params: name, location=vsys, vsys?
  - DELETE: Delete an authentication rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/AuthenticationRules:rename` — POST
  - POST: Rename an authentication rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/AuthenticationRules:move` — POST
  - POST: Move an authentication rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `source-hip` — member list
  - `destination-hip` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `service` — member list
  - `category` — member list
  - `authentication-enforcement` — string — Authentication enforcement object to use for authentication.
  - `log-setting` — string — Log setting for forwarding authentication logs
  - `timeout` — integer 1–1440 — expiration timer (minutes)
  - `log-authentication-timeout` — one of: `yes`, `no`
  - `bypass-web-proxy-authentication` — one of: `yes`, `no` — To bypass authentication for secure web gateway based on source address, destination url …

### policies-dos-rules

Manages Denial of Service (DoS) rules.

- `/restapi/v11.2/Policies/DoSRules` — GET, POST, PUT, DELETE
  - GET: List DoS rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a DoS rule — params: name, location=vsys, vsys?
  - PUT: Edit a DoS rule — params: name, location=vsys, vsys?
  - DELETE: Delete a DoS rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/DoSRules:rename` — POST
  - POST: Rename a DoS rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/DoSRules:move` — POST
  - POST: Move a DoS rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — choice of: `zone`, `interface`
  - `to` — choice of: `zone`, `interface`
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `service` — member list
  - `schedule` — string
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `protection` — object: `aggregate`, `classified`
  - `action` — choice of: `deny`, `allow`, `protect`
  - `log-setting` — string

### policies-sdwan-rules

Manages SD-WAN policy rules.

- `/restapi/v11.2/Policies/SDWANRules` — GET, POST, PUT, DELETE
  - GET: List SD-WAN rules — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create an SD-WAN rule — params: name, location=vsys, vsys?
  - PUT: Edit an SD-WAN rule — params: name, location=vsys, vsys?
  - DELETE: Delete an SD-WAN rule — params: name, location=vsys, vsys?
- `/restapi/v11.2/Policies/SDWANRules:rename` — POST
  - POST: Rename an SD-WAN rule — params: name, location=vsys, vsys?, newname
- `/restapi/v11.2/Policies/SDWANRules:move` — POST
  - POST: Move an SD-WAN rule — params: name, location=vsys, vsys?, where, dst?

  Entry fields:
  - `from` — member list
  - `to` — member list
  - `source` — member list
  - `source-user` — member list
  - `destination` — member list
  - `application` — member list
  - `service` — member list
  - `tag` — member list
  - `negate-source` — one of: `yes`, `no`
  - `negate-destination` — one of: `yes`, `no`
  - `disabled` — one of: `yes`, `no` — Disable the rule
  - `description` — string
  - `group-tag` — string
  - `path-quality-profile` — string — attach sdwan path quality profile associated with this rule
  - `saas-quality-profile` — string — attach sdwan saas quality profile associated with this rule
  - `error-correction-profile` — string — attach sdwan error correction profile associated with this rule
  - `action` — object: `traffic-distribution-profile`, `app-failover-for-nat-sessions`

## Network

### network-ethernet-interfaces

Manages Ethernet interfaces.

- `/restapi/v11.2/Network/EthernetInterfaces` — GET, POST, PUT, DELETE
  - GET: List Ethernet Interfaces — params: name?, location=panorama-pushed
  - POST: Create a Ethernet Interface — params: name
  - PUT: Edit a Ethernet Interface — params: name
  - DELETE: Delete a Ethernet Interface — params: name

  Entry fields:
  - *variant `Parent Interface`*: `@name` (string), `link-speed` (string), `link-duplex` (string), `poe` (object), `link-state` (one of: `auto`, `up`, `down`)
  - *variant `Layer 2 Subinterface`*: `@name` (string), `tag` (integer 1–4094), `netflow-profile` (string (object-name)), `comment` (string)
  - *variant `Layer 3 Subinterface`*: `@name` (string), `sdwan-link-settings` (object), `decrypt-forward` (one of: `yes`, `no`), `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `bonjour` (object), `adjust-tcp-mss` (object), `ip` (object), `ipv6` (object), `arp` (object)
  - *variant `Virtual Wire Subinterface`*: `@name` (string), `tag` (integer 0–4094), `netflow-profile` (string (object-name)), `comment` (string), `ip-classifier` (member list)

### network-aggregate-ethernet-interfaces

Manages Aggregate Ethernet interface groups, which use IEEE 802.1AX link aggregation to combine multiple Ethernet interfaces into a single virtual interface that connects the firewall to another netw…

- `/restapi/v11.2/Network/AggregateEthernetInterfaces` — GET, POST, PUT, DELETE
  - GET: List Aggregate Ethernet Interfaces — params: name?, location=panorama-pushed
  - POST: Create a Aggregate Ethernet Interface — params: name
  - PUT: Edit a Aggregate Ethernet Interface — params: name
  - DELETE: Delete a Aggregate Ethernet Interface — params: name

  Entry fields:
  - *variant `ha`*: `ha` (object), `comment` (string)
  - *variant `decrypt-mirror`*: `decrypt-mirror` (object), `comment` (string)
  - *variant `virtual-wire`*: `virtual-wire` (object), `comment` (string)
  - *variant `layer2`*: `layer2` (object), `comment` (string)
  - *variant `layer3`*: `layer3` (object), `comment` (string)

### network-vlan-interfaces

Manages VLAN interfaces, which can provide routing into a Layer 3 network (IPv4 and IPv6).

- `/restapi/v11.2/Network/VLANInterfaces` — GET, POST, PUT, DELETE
  - GET: List VLAN Interfaces — params: name?, location=panorama-pushed
  - POST: Create a VLAN Interface — params: name
  - PUT: Edit a VLAN Interface — params: name
  - DELETE: Delete a VLAN Interface — params: name

  Entry fields:
  - *variant `Base Interface`*: `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `bonjour` (object), `adjust-tcp-mss` (object), `ip` (object), `ipv6` (object), `arp` (object), `ndp-proxy` (object), `interface-management-profile` (string), `dhcp-client` (object)
  - *variant `Subinterface`*: `@name` (string), `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `bonjour` (object), `adjust-tcp-mss` (object), `ip` (object), `ipv6` (object), `arp` (object), `ndp-proxy` (object), `interface-management-profile` (string)

### network-loopback-interfaces

Manages loopback interfaces on the firewall.

- `/restapi/v11.2/Network/LoopbackInterfaces` — GET, POST, PUT, DELETE
  - GET: List Loopback Interfaces — params: name?, location=panorama-pushed
  - POST: Create a Loopback Interface — params: name
  - PUT: Edit a Loopback Interface — params: name
  - DELETE: Delete a Loopback Interface — params: name

  Entry fields:
  - *variant `Base Interface`*: `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `adjust-tcp-mss` (object), `ip` (object), `ipv6` (object), `interface-management-profile` (string), `netflow-profile` (string (object-name)), `comment` (string)
  - *variant `Subinterface`*: `@name` (string), `mtu` (integer 576–9216), `adjust-tcp-mss` (object), `ip` (object), `ipv6` (object), `interface-management-profile` (string), `netflow-profile` (string (object-name)), `comment` (string)

### network-tunnel-interfaces

Manages tunnel interfaces.

- `/restapi/v11.2/Network/TunnelInterfaces` — GET, POST, PUT, DELETE
  - GET: List Tunnel Interfaces — params: name?, location=panorama-pushed
  - POST: Create a Tunnel Interface — params: name
  - PUT: Edit a Tunnel Interface — params: name
  - DELETE: Delete a Tunnel Interface — params: name

  Entry fields:
  - *variant `Base Interface`*: `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `ip` (object), `ipv6` (object), `bonjour` (object), `interface-management-profile` (string), `netflow-profile` (string (object-name)), `comment` (string)
  - *variant `Subinterface`*: `@name` (string), `df-ignore` (one of: `yes`, `no`), `mtu` (integer 576–9216), `ip` (object), `ipv6` (object), `bonjour` (object), `interface-management-profile` (string), `netflow-profile` (string (object-name)), `comment` (string), `link-tag` (string)

### network-sdwan-interfaces

Manages virtual SD-WAN interfaces.

- `/restapi/v11.2/Network/SDWANInterfaces` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Interfaces — params: name?, location=panorama-pushed
  - POST: Create an SD-WAN Interface — params: name
  - PUT: Edit an SD-WAN Interface — params: name
  - DELETE: Delete an SD-WAN Interface — params: name

  Entry fields:
  - *variant `Subinterface`*: `@name` (string), `comment` (string), `cluster-name` (string), `link-tag` (string), `allow-saas-monitor` (one of: `yes`, `no`), `metric` (integer 1–65535), `interface` (member list), `protocol` (one of: `ipv4`, `ipv6`, `none`, `internal`, `branch-sase-vif`)

### network-vlans

Manages VLANs.

- `/restapi/v11.2/Network/VLANs` — GET, POST, PUT, DELETE
  - GET: List VLANs — params: name?, location=panorama-pushed
  - POST: Create a VLAN — params: name
  - PUT: Edit a VLAN — params: name
  - DELETE: Delete a VLAN — params: name
- `/restapi/v11.2/Network/VLANs:rename` — POST
  - POST: Rename a VLAN — params: name, newname

  Entry fields:
  - `interface` — member list — Interface(s) within this VLAN
  - `mac` — object: `entry` — Static MAC configuration
  - `virtual-interface` — object: `interface`

### network-virtual-wires

Manages virtual wires.

- `/restapi/v11.2/Network/VirtualWires` — GET, POST, PUT, DELETE
  - GET: List Virtual Wires — params: name?, location=panorama-pushed
  - POST: Create a Virtual Wire — params: name
  - PUT: Edit a Virtual Wire — params: name
  - DELETE: Delete a Virtual Wire — params: name
- `/restapi/v11.2/Network/VirtualWires:rename` — POST
  - POST: Rename a Virtual Wire — params: name, newname

  Entry fields:
  - `interface1` — string — Interface 1
  - `interface2` — string — Interface 2
  - `tag-allowed` — string (range-list) — Allowed 802.1q VLAN tags
  - `multicast-firewalling` — object: `enable`
  - `link-state-pass-through` — object: `enable`

### network-virtual-routers

Manages virtual routers.

- `/restapi/v11.2/Network/VirtualRouters` — GET, POST, PUT, DELETE
  - GET: List Virtal Routers — params: name?, location=panorama-pushed
  - POST: Create a Virtal Router — params: name
  - PUT: Edit a Virtal Router — params: name
  - DELETE: Delete a Virtal Router — params: name
- `/restapi/v11.2/Network/VirtualRouters:rename` — POST
  - POST: Rename a Virtal Router — params: name, newname

  Entry fields:
  - `interface` — member list — Interface(s) within this virtual router
  - `global-vrid` — integer 1–4294967295 — Global ID for this virtual router
  - `zone-name` — string — Branch multivr zonename
  - `routing-table` — object: `ip`, `ipv6`
  - `multicast` — object: `enable`, `route-ageout-time`, `interface-group`, `ssm-address-space`, `spt-threshold`, `rp`
  - `protocol` — object: `redist-profile`, `redist-profile-ipv6`, `rip`, `ospf`, `ospfv3`, `bgp`
  - `admin-dists` — object: `static`, `static-ipv6`, `ospf-int`, `ospf-ext`, `ospfv3-int`, `ospfv3-ext`, `ibgp`, `ebgp`, `rip`
  - `ecmp` — object: `enable`, `algorithm`, `max-path`, `symmetric-return`, `strict-source-path`

### network-ipsec-tunnels

Manages IPSec tunnel configurations, which allow you to authenticate and/or encrypt the data (IP packets) as they traverse across the tunnel.

- `/restapi/v11.2/Network/IPSecTunnels` — GET, POST, PUT, DELETE
  - GET: List IPSec Tunnels — params: name?, location=panorama-pushed
  - POST: Create a IPSec Tunnel — params: name
  - PUT: Edit a IPSec Tunnel — params: name
  - DELETE: Delete a IPSec Tunnel — params: name
- `/restapi/v11.2/Network/IPSecTunnels:rename` — POST
  - POST: Rename a IPSec Tunnel — params: name, newname

  Entry fields:
  - `ipsec-mode` — one of: `tunnel`, `transport`
  - `disabled` — one of: `yes`, `no` — Disable the IPSec tunnel
  - `ipv6` — one of: `yes`, `no` — use IPv6 for the IPSec tunnel
  - `proxy-id-strict-matching` — one of: `yes`, `no` — Tunnel matches Proxy IDs strictly
  - `comment` — string
  - `tunnel-interface` — string — to apply IPSec VPN tunnels to tunnel interface
  - `anti-replay` — one of: `yes`, `no` — Enable Anti-Replay check on this tunnel
  - `anti-replay-window` — one of: `64`, `128`, `256`, `512`, `1024`, `2048`, `4096` — 64,128,256,512,1024,2048,4096
  - `copy-tos` — one of: `yes`, `no` — Copy IP TOS bits from inner packet to IPSec packet (not recommended)
  - `copy-flow-label` — one of: `yes`, `no` — Copy IPv6 flow label for 6in6 tunnel from inner packet to IPSec packet (not recommended)
  - `enable-gre-encapsulation` — one of: `yes`, `no` — allow GRE over IPSec
  - `geneve-encapsulation` — object: `enable`
  - `tunnel-monitor` — object: `enable`, `destination-ip`, `proxy-id`, `tunnel-monitor-profile`
  - *variant `auto-key`*: `auto-key` (object)
  - *variant `manual-key`*: `manual-key` (object)
  - *variant `global-protect-satellite`*: `global-protect-satellite` (object)

### network-gre-tunnels

Manages Generic Routing Encapsulation (GRE) tunnels.

- `/restapi/v11.2/Network/GRETunnels` — GET, POST, PUT, DELETE
  - GET: List GRE Tunnels — params: name?, location=panorama-pushed
  - POST: Create a GRE Tunnel — params: name
  - PUT: Edit a GRE Tunnel — params: name
  - DELETE: Delete a GRE Tunnel — params: name
- `/restapi/v11.2/Network/GRETunnels:rename` — POST
  - POST: Rename a GRE Tunnel — params: name, newname

  Entry fields:
  - `disabled` — one of: `yes`, `no` — Disable the GRE tunnel
  - `copy-tos` — one of: `yes`, `no` — Copy IP TOS bits from inner packet to GRE packet
  - `erspan` — one of: `yes`, `no` — tap mode for ERSPAN
  - `ttl` — integer 1–255 — TTL
  - `tunnel-interface` — string — to apply GRE tunnels to tunnel interface
  - `local-address` — object: `interface`, `[ip]`, `[floating-ip]`
  - `peer-address` — choice of: `ip`, `fqdn`
  - `keep-alive` — object: `enable`, `interval`, `retry`, `hold-timer`

### network-dhcp-servers

Manages interfaces acting as DHCP servers.

- `/restapi/v11.2/Network/DHCPServers` — GET, POST, PUT, DELETE
  - GET: List DHCP Servers — params: name?, location=panorama-pushed
  - POST: Create a DHCP Server — params: name
  - PUT: Edit a DHCP Server — params: name
  - DELETE: Delete a DHCP Server — params: name

  Entry fields:
  - `mode` — one of: `enabled`, `disabled`, `auto`
  - `probe-ip` — one of: `yes`, `no` — Ping IP when allocating a new IP
  - `option` — object: `lease`, `inheritance`, `gateway`, `subnet-mask`, `dns`, `wins`, `nis`, `ntp`, `pop3-server`, `smtp-server`, `dns-suffix`, `user-defined`
  - `ip-pool` — member list — Ip subnets or ranges
  - `reserved` — object: `entry` — Reserved ip

### network-dhcp-relays

Manages interfaces acting as DHCP relay agents.

- `/restapi/v11.2/Network/DHCPRelays` — GET, POST, PUT, DELETE
  - GET: List DHCP Relays — params: name?, location=panorama-pushed
  - POST: Create a DHCP Relay — params: name
  - PUT: Edit a DHCP Relay — params: name
  - DELETE: Delete a DHCP Relay — params: name

  Entry fields:
  - `ip` — object: `enabled`, `server`
  - `ipv6` — object: `enabled`, `server`

### network-dns-proxies

Manages the DNS proxy objects, which enable you to configure settings that determine how a firewall functions as a DNS proxy.

- `/restapi/v11.2/Network/DNSProxies` — GET, POST, PUT, DELETE
  - GET: List DNS Proxies — params: name?, location=panorama-pushed
  - POST: Create a DNS Proxy — params: name
  - PUT: Edit a DNS Proxy — params: name
  - DELETE: Delete a DNS Proxy — params: name
- `/restapi/v11.2/Network/DNSProxies:rename` — POST
  - POST: Rename a DNS Proxy — params: name, newname

  Entry fields:
  - `enabled` — one of: `yes`, `no` — Enable or disable processing of DNS requests on interface(s) on this object
  - `interface` — member list — Interface(s) enabled for DNS Proxy
  - `default` — object: `inheritance`, `primary`, `secondary`
  - `domain-servers` — object: `entry` — Specify domain name to name server mappings
  - `cache` — object: `enabled`, `cache-edns`, `max-ttl`
  - `static-entries` — object: `entry` — Specify static domain name to IP mapping
  - `tcp-queries` — object: `enabled`, `max-pending-requests`
  - `udp-queries` — object: `retries`
  - `encrypted-dns` — object: `enabled`, `server-side-config`, `client-side-config`

### network-gp-portals

Sets up and manages a GlobalProtect portal.

- `/restapi/v11.2/Network/GlobalProtectPortals` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Portals — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect Portal — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect Portal — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect Portal — params: name, location=vsys, vsys?

  Entry fields:
  - `portal-config` — object: `local-address`, `ssl-tls-service-profile`, `client-auth`, `certificate-profile`, `custom-login-page`, `custom-home-page`, `custom-help-page`, `log-success`, `log-fail`, `log-setting`, `config-selection`
  - `clientless-vpn` — object: `hostname`, `security-zone`, `login-lifetime`, `inactivity-logout`, `max-user`, `dns-proxy`, `crypto-settings`, `rewrite-exclude-domain-list`, `apps-to-user-mapping`, `proxy-server-setting`
  - `client-config` — object: `root-ca`, `agent-user-override-key`, `configs`
  - `satellite-config` — object: `root-ca`, `client-certificate`, `configs`

### network-gp-gateways

Manages GlobalProtect gateways, which provide security enforcement for traffic from GlobalProtect apps.

- `/restapi/v11.2/Network/GlobalProtectGateways` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Gateways — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect Gateway — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect Gateway — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect Gateway — params: name, location=vsys, vsys?

  Entry fields:
  - `remote-user-tunnel` — string — GlobalProtect user tunnel
  - `remote-user-tunnel-configs` — object: `entry` — GlobalProtect gateway remote user tunnel configurations
  - `ssl-tls-service-profile` — string — SSL TLS service profile
  - `client-auth` — object: `entry` — GlobalProtect portal client authentication
  - `certificate-profile` — string — Profile for authenticating client certificates
  - `satellite-tunnel` — string — GlobalProtect satellite tunnel
  - `tunnel-mode` — one of: `yes`, `no` — Tunnel mode
  - `local-address` — object: `ip-address-family`, `interface`, `[ip]`, `[floating-ip]`
  - `security-restrictions` — object: `disallow-automatic-restoration`, `source-ip-enforcement`
  - `block-quarantined-devices` — one of: `yes`, `no` — Block login for quarantined devices
  - `roles` — object: `entry` — Role based user management for GlobalProtect gateway users
  - `gp-gw-dhcp` — object: `enable-dhcp`, `dhcp-timeout`, `retry-times`, `gp-dhcp-server`
  - `hip-notification` — object: `entry` — Host PC health evaluate
  - `log-success` — one of: `yes`, `no` — Log successful TLS handshakes
  - `log-fail` — one of: `yes`, `no` — Log unsuccessful TLS handshakes
  - `log-setting` — string

### network-gp-gateway-agent-tunnels

Enables tunneling and configures GlobalProtect agent tunnel parameters.

- `/restapi/v11.2/Network/GlobalProtectGatewayAgentTunnels` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Gateway Agent Tunnels — params: name?, location=panorama-pushed
  - POST: Create a GlobalProtect Gateway Agent Tunnel — params: name
  - PUT: Edit a GlobalProtect Gateway Agent Tunnel — params: name
  - DELETE: Delete a GlobalProtect Gateway Agent Tunnel — params: name

  Entry fields:
  - `tunnel-interface` — string — to apply GlobalProtect gateway tunnels to tunnel interface
  - `local-address` — object: `ip-address-family`, `interface`, `[ip]`, `[floating-ip]`
  - `ipsec` — object: `enable`, `third-party-client`, `ipsec-crypto-profile`
  - `max-user` — integer — max number of concurrent logined users
  - `ip-pool` — member list — Ip subnets or ranges
  - `client` — object: `inheritance`, `dns-server`, `wins-server`, `dns-suffix-inherited`, `dns-suffix`, `exclude-video-traffic`

### network-gp-gateway-satellite-tunnels

Manages GlobalProtect satellite tunnel configuration.

- `/restapi/v11.2/Network/GlobalProtectGatewaySatelliteTunnels` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Gateway Satellite Tunnels — params: name?, location=panorama-pushed
  - POST: Create a GlobalProtect Gateway Satellite Tunnel — params: name
  - PUT: Edit a GlobalProtect Gateway Satellite Tunnel — params: name
  - DELETE: Delete a GlobalProtect Gateway Satellite Tunnel — params: name

  Entry fields:
  - `tunnel-interface` — string — to apply GlobalProtect site to site tunnels to tunnel interface
  - `local-address` — object: `ip-address-family`, `interface`, `[ip]`, `[floating-ip]`
  - `client` — object: `config-refresh-interval`, `ip-pool`, `inheritance`, `dns-server`, `dns-suffix-inherited`, `dns-suffix`, `split-tunneling`, `tunnel-monitor`, `ipsec-crypto-profile`, `accept-published-routes`, `valid-networks`, `anti-replay` …

### network-gp-mdm-servers

Manages the MDM integration service that performs a full HIP query to the AirWatch MDM server to retrieve the complete host information for a mobile device.

- `/restapi/v11.2/Network/GlobalProtectMDMServers` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect MDM Servers — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect MDM Server — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect MDM Server — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect MDM Server — params: name, location=vsys, vsys?
- `/restapi/v11.2/Network/GlobalProtectMDMServers:rename` — POST
  - POST: Rename a GlobalProtect MDM Server — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `disabled` — one of: `yes`, `no`
  - `host` — string — IP address or hostname for GlobalProtect MDM server
  - `port` — integer 1–65535 — GlobalProtect MDM server listening port
  - `root-ca` — member list — Trusted CAs of MDM servers
  - `client-certificate` — string — SSL client certificate

### network-gp-clientless-apps

Manages a list applications that are accessible through the GlobalProtect Clientless VPN.

- `/restapi/v11.2/Network/GlobalProtectClientlessApps` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Clientless Apps — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect Clientless App — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect Clientless App — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect Clientless App — params: name, location=vsys, vsys?
- `/restapi/v11.2/Network/GlobalProtectClientlessApps:rename` — POST
  - POST: Rename an GlobalProtect Clientless App — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `application-home-url` — string — Home URL of application
  - `description` — string — Description for application
  - `app-icon` — string — application icon

### network-gp-clientless-app-groups

Enables you to group applications that are accessible through the GlobalProtect Clientless VPN.

- `/restapi/v11.2/Network/GlobalProtectClientlessAppGroups` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect Clientless App Groups — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect Clientless App Group — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect Clientless App Group — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect Clientless App Group — params: name, location=vsys, vsys?
- `/restapi/v11.2/Network/GlobalProtectClientlessAppGroups:rename` — POST
  - POST: Rename a GlobalProtect Clientless App Group — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `members` — member list — List of clientless applications

### network-gp-dhcp-profiles

Some Text

- `/restapi/v11.1/Network/GlobalProtectDHCPProfiles` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect DHCP Profiles — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create a GlobalProtect DHCP Profile — params: name, location=vsys, vsys?
  - PUT: Edit a GlobalProtect DHCP Profile — params: name, location=vsys, vsys?
  - DELETE: Delete a GlobalProtect DHCP Profile — params: name, location=vsys, vsys?
- `/restapi/v11.1/Network/GlobalProtectDHCPProfiles:rename` — POST
  - POST: Rename a GlobalProtect DHCP Profile — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `ip-address` — string — The IP address of the DHCP server
  - `description` — string — Description for this server
  - `ip-pool` — member list — Ip subnets or ranges

### network-qos-interfaces

Manages Quality of Service (QoS) interface settings.

- `/restapi/v11.2/Network/QoSInterfaces` — GET, POST, PUT, DELETE
  - GET: List QoS Interfaces — params: name?, location=panorama-pushed
  - POST: Create a QoS Interface — params: name
  - PUT: Edit a QoS Interface — params: name
  - DELETE: Delete a QoS Interface — params: name

  Entry fields:
  - `enabled` — one of: `yes`, `no` — Turn on QoS feature on this interface
  - `interface-bandwidth` — object: `egress-max`
  - `tunnel-traffic` — object: `groups`, `default-group`, `bandwidth`
  - `regular-traffic` — object: `groups`, `default-group`, `bandwidth`

### network-lldp

Manages the firewall Link Layer Discovery Protocol (LLDP), which provides an automatic method of discovering neighboring devices and their capabilities at the Link Layer.

- `/restapi/v11.2/Network/LLDP` — GET, PUT
  - GET: Get a LLDP — params: name?, location=panorama-pushed
  - PUT: Edit a LLDP — params: name

  Entry fields:
  - `enable` — one of: `yes`, `no`
  - `transmit-interval` — integer 1–3600
  - `transmit-delay` — integer 1–600
  - `hold-time-multiple` — integer 1–100
  - `notification-interval` — integer 1–3600
  - `tx-credit-max` — integer 1–10
  - `tx-fast-init` — integer 1–8
  - `reinit-delay` — integer 1–10
  - `msg-fast-tx` — integer 1–3600

### network-gp-ipsec-crypto-network-profiles

Manages GlobalProtect IPSec Crypto Profiles, which have algorithms for authentication and encryption in VPN tunnels between a GlobalProtect gateway and clients.

- `/restapi/v11.2/Network/GlobalProtectIPSecCryptoNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List GlobalProtect IPSec Crypto Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a GlobalProtect IPSec Crypto Network Profile — params: name
  - PUT: Edit a GlobalProtect IPSec Crypto Network Profile — params: name
  - DELETE: Delete a GlobalProtect IPSec Crypto Network Profile — params: name
- `/restapi/v11.2/Network/GlobalProtectIPSecCryptoNetworkProfiles:rename` — POST
  - POST: Rename a GlobalProtect IPSec Crypto Network Profile — params: name, newname

  Entry fields:
  - `encryption` — member list — Encryption algorithm
  - `authentication` — member list — Authentication algorithm

### network-ike-gateway-network-profiles

Manages Internet Key Exchange (IKE) Gateway network profiles, which specify the configuration information necessary to perform IKE protocol negotiation with a peer gateway.

- `/restapi/v11.2/Network/IKEGatewayNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List IKE Gateway Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a IKE Gateway Network Profile — params: name
  - PUT: Edit a IKE Gateway Network Profile — params: name
  - DELETE: Delete a IKE Gateway Network Profile — params: name
- `/restapi/v11.2/Network/IKEGatewayNetworkProfiles:rename` — POST
  - POST: Rename a IKE Gateway Network Profile — params: name, newname

  Entry fields:
  - `disabled` — one of: `yes`, `no` — Disable the IKE gateway
  - `ipv6` — one of: `yes`, `no` — use IPv6 for the IKE gateway
  - `comment` — string
  - `peer-address` — choice of: `ip`, `fqdn`, `dynamic`
  - `local-address` — object: `interface`, `[ip]`, `[floating-ip]`
  - `peer-id` — object: `type`, `id`, `matching`
  - `local-id` — object: `type`, `id`
  - `pq-ppk` — object: `enabled`, `negotiation-mode`, `keys`
  - `authentication` — choice of: `pre-shared-key`, `certificate`
  - `protocol` — object: `version`, `ikev1`, `ikev2`
  - `protocol-common` — object: `nat-traversal`, `passive-mode`, `fragmentation`

### network-ike-crypto-network-profiles

Manages Internet Key Exchange (IKE) Crypto Profiles, which specify protocols and algorithms for identification, authentication, and encryption (IKEv1 or IKEv2, Phase 1).

- `/restapi/v11.2/Network/IKECryptoNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List IKE Crypto Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a IKE Crypto Network Profile — params: name
  - PUT: Edit a IKE Crypto Network Profile — params: name
  - DELETE: Delete a IKE Crypto Network Profile — params: name
- `/restapi/v11.2/Network/IKECryptoNetworkProfiles:rename` — POST
  - POST: Rename a IKE Crypto Network Profile — params: name, newname

  Entry fields:
  - `encryption` — member list — Encryption algorithm
  - `hash` — member list — Hashing algorithm
  - `dh-group` — member list — Phase-1 DH group
  - `ake` — object: `ake-1`, `ake-2`, `ake-3`, `ake-4`, `ake-5`, `ake-6`, `ake-7`, `enabled`
  - `lifetime` — choice of: `seconds`, `minutes`, `hours`, `days`
  - `authentication-multiple` — integer — IKEv2 SA reauthentication interval equals authetication-multiple * rekey-lifetime; 0 mean…

### network-ipsec-crypto-network-profiles

Manages IPSec Network Cryptography profiles that specify protocols and algorithms for authentication and encryption in VPN tunnels based on IPSec SA negotiation.

- `/restapi/v11.2/Network/IPSecCryptoNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List IPSec Crypto Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a IPSec Crypto Network Profile — params: name
  - PUT: Edit a IPSec Crypto Network Profile — params: name
  - DELETE: Delete a IPSec Crypto Network Profile — params: name
- `/restapi/v11.2/Network/IPSecCryptoNetworkProfiles:rename` — POST
  - POST: Rename a IPSec Crypto Network Profile — params: name, newname

  Entry fields:
  - *variant `esp`*: `esp` (object), `dh-group` (one of: `no-pfs`, `group1`, `group2`, `group5`, `group14`, `group15`, `group16`, `group19`, `group20`, `group21` …), `ake` (object), `lifetime` (choice of: `seconds`, `minutes`, `hours`, `days`), `lifesize` (choice of: `kb`, `mb`, `gb`, `tb`)
  - *variant `ah`*: `ah` (object), `dh-group` (one of: `no-pfs`, `group1`, `group2`, `group5`, `group14`, `group15`, `group16`, `group19`, `group20`, `group21` …), `ake` (object), `lifetime` (choice of: `seconds`, `minutes`, `hours`, `days`), `lifesize` (choice of: `kb`, `mb`, `gb`, `tb`)

### network-tunnel-monitor-network-profiles

Manages tunnel monitoring profiles.

- `/restapi/v11.2/Network/TunnelMonitorNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List Tunnel Monitor Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a Tunnel Monitor Network Profile — params: name
  - PUT: Edit a Tunnel Monitor Network Profile — params: name
  - DELETE: Delete a Tunnel Monitor Network Profile — params: name
- `/restapi/v11.2/Network/TunnelMonitorNetworkProfiles:rename` — POST
  - POST: Rename a Tunnel Monitor Network Profile — params: name, newname

  Entry fields:
  - `interval` — integer 2–100 — probing interval in seconds
  - `threshold` — integer 2–10 — number of failed probe to determine tunnel is down
  - `action` — one of: `wait-recover`, `fail-over` — configure action triggered when tunnel status change

### network-interface-management-network-profiles

Managers Interface Management profiles, which protect the firewall from unauthorized access by defining the services and IP addresses that a firewall interface permits.

- `/restapi/v11.2/Network/InterfaceManagementNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List Interface Management Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a Interface Management Network Profile — params: name
  - PUT: Edit a Interface Management Network Profile — params: name
  - DELETE: Delete a Interface Management Network Profile — params: name
- `/restapi/v11.2/Network/InterfaceManagementNetworkProfiles:rename` — POST
  - POST: Rename a Interface Management Network Profile — params: name, newname

  Entry fields:
  - `http` — one of: `yes`, `no`
  - `https` — one of: `yes`, `no`
  - `ping` — one of: `yes`, `no`
  - `response-pages` — one of: `yes`, `no`
  - `userid-service` — one of: `yes`, `no`
  - `userid-syslog-listener-ssl` — one of: `yes`, `no`
  - `userid-syslog-listener-udp` — one of: `yes`, `no`
  - `ssh` — one of: `yes`, `no`
  - `telnet` — one of: `yes`, `no`
  - `snmp` — one of: `yes`, `no`
  - `http-ocsp` — one of: `yes`, `no`
  - `permitted-ip` — object: `entry`

### network-zone-protection-network-profiles

Manages Zone Protection network profiles.

- `/restapi/v11.2/Network/ZoneProtectionNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List Zone Protection Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a Zone Protection Network Profile — params: name
  - PUT: Edit a Zone Protection Network Profile — params: name
  - DELETE: Delete a Zone Protection Network Profile — params: name
- `/restapi/v11.2/Network/ZoneProtectionNetworkProfiles:rename` — POST
  - POST: Rename a Zone Protection Network Profile — params: name, newname

  Entry fields:
  - `description` — string
  - `scan` — object: `entry` — Scan protection
  - `scan-white-list` — object: `entry` — Scan protection allow list
  - `flood` — object: `tcp-syn`, `udp`, `icmp`, `icmpv6`, `other-ip`, `sctp-init`
  - `ipv6` — object: `routing-header-0`, `routing-header-1`, `routing-header-3`, `routing-header-4-252`, `routing-header-253`, `routing-header-254`, `routing-header-255`, `ipv4-compatible-address`, `multicast-source`, `anycast-source`, `filter-ext-hdr`, `ignore-inv-pkt` …
  - `tcp-reject-non-syn` — one of: `global`, `yes`, `no` — reject non-SYN TCP packet for session setup
  - `strip-mptcp-option` — one of: `global`, `yes`, `no` — strip mptcp option
  - `asymmetric-path` — one of: `global`, `drop`, `bypass` — actions for TCP sliding window tracking errors, also control enable/disable TCP sequence …
  - `discard-ip-spoof` — one of: `yes`, `no` — Discard spoofed IP packet
  - `discard-ip-frag` — one of: `yes`, `no` — Discard IP fragment
  - `discard-icmp-ping-zero-id` — one of: `yes`, `no` — Discard ICMP Ping with zero ID
  - `discard-icmp-frag` — one of: `yes`, `no` — Discard ICMP fragment
  - `discard-icmp-large-packet` — one of: `yes`, `no` — Discard Large ICMP packet (IP length > 1024B)
  - `discard-icmp-error` — one of: `yes`, `no` — Discard ICMP embedded with error message
  - `suppress-icmp-timeexceeded` — one of: `yes`, `no` — Do not reply ICMP TTL expired error (layer3 only)
  - `suppress-icmp-needfrag` — one of: `yes`, `no` — Do not reply ICMP NEEDFRAG (layer3 only)
  - `discard-strict-source-routing` — one of: `yes`, `no` — Discard packets with strict source routing IP option
  - `discard-loose-source-routing` — one of: `yes`, `no` — Discard packets with loose source routing IP option
  - `discard-timestamp` — one of: `yes`, `no` — Discard packets with Timestmp IP option
  - `discard-record-route` — one of: `yes`, `no` — Discard packets with Record Route IP option
  - `discard-security` — one of: `yes`, `no` — Discard packets with Security IP option
  - `discard-stream-id` — one of: `yes`, `no` — Discard packets with Stream ID IP option
  - `discard-unknown-option` — one of: `yes`, `no` — Discard packets with unknown IP option
  - `discard-malformed-option` — one of: `yes`, `no` — Discard packets with malformed IP option
  - `discard-overlapping-tcp-segment-mismatch` — one of: `yes`, `no` — Discard sessions with mismatch tcp overlapping segment
  - `strict-ip-check` — one of: `yes`, `no` — Perform strict IP address check
  - `remove-tcp-timestamp` — one of: `yes`, `no` — Remove TCP Timestamp
  - `discard-tcp-split-handshake` — one of: `yes`, `no` — Discard tcp split handshake packet
  - `discard-tcp-syn-with-data` — one of: `yes`, `no` — Discard tcp syn packet with data payload
  - `discard-tcp-synack-with-data` — one of: `yes`, `no` — Discard tcp syn ack packet with data payload
  - `strip-tcp-fast-open-and-data` — one of: `yes`, `no` — Strip tcp fast option and data payload
  - `non-ip-protocol` — object: `list-type`, `protocol`
  - `l2-sec-group-tag-protection` — object: `tags`
  - `net-inspection` — choice of: `predefined-rule`, `rule`

### network-qos-network-profiles

Manages Quality of Service (QoS) profiles, each of which defines the bandwidth limits and priority for up to eight classes of service.

- `/restapi/v11.2/Network/QoSNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List QoS Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a QoS Network Profile — params: name
  - PUT: Edit a QoS Network Profile — params: name
  - DELETE: Delete a QoS Network Profile — params: name
- `/restapi/v11.2/Network/QoSNetworkProfiles:rename` — POST
  - POST: Rename a QoS Network Profile — params: name, newname

  Entry fields:
  - `aggregate-bandwidth` — object: `egress-max`, `egress-guaranteed`
  - `class-bandwidth-type` — choice of: `mbps`, `percentage`

### network-lldp-network-profiles

Manages Linked Layer Discovery Protocol (LLDP) profiles, which allow you to configure the LLDP mode of a firewall, enable syslog and SNMP notifications, and configure the optional Type-Length-Values …

- `/restapi/v11.2/Network/LLDPNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List LLDP Network Profiles — params: name?, location=panorama-pushed
  - POST: Create a LLDP Network Profile — params: name
  - PUT: Edit a LLDP Network Profile — params: name
  - DELETE: Delete a LLDP Network Profile — params: name
- `/restapi/v11.2/Network/LLDPNetworkProfiles:rename` — POST
  - POST: Rename a LLDP Network Profile — params: name, newname

  Entry fields:
  - `mode` — one of: `transmit-receive`, `transmit-only`, `receive-only` — lldp operation mode
  - `snmp-syslog-notification` — one of: `yes`, `no`
  - `option-tlvs` — object: `port-description`, `system-name`, `system-description`, `system-capabilities`, `management-address`

### network-bfd-network-profiles

Manages Bidirectional Forwarding Detection (BFD).

- `/restapi/v11.2/Network/BFDNetworkProfiles` — GET, POST, PUT, DELETE
  - GET: List BFD Network Proiles — params: name?, location=panorama-pushed
  - POST: Create a BFD Network Profile — params: name
  - PUT: Edit a BFD Network Profile — params: name
  - DELETE: Delete a BFD Network Profile — params: name
- `/restapi/v11.2/Network/BFDNetworkProfiles:rename` — POST
  - POST: Rename a BFD Network Profile — params: name, newname

  Entry fields:
  - `mode` — one of: `active`, `passive` — BFD operation mode
  - `min-tx-interval` — integer 50–10000 — desired minimum tx interval in ms
  - `min-rx-interval` — integer 50–10000 — required minimum rx interval in ms
  - `detection-multiplier` — integer 2–255 — multiplier sent to remote system
  - `hold-time` — integer 0–120000 — delay transmission and reception of control packets in ms
  - `multihop` — object: `min-received-ttl`

### network-sdwan-interface-profiles

Manages SD-WAN Interface profiles.

- `/restapi/v11.2/Network/SDWANInterfaceProfiles` — GET, POST, PUT, DELETE
  - GET: List SD-WAN Interface Profiles — params: name?, location=vsys|panorama-pushed, vsys?
  - POST: Create an SD-WAN Interface Profile — params: name, location=vsys, vsys?
  - PUT: Edit an SD-WAN Interface Profile — params: name, location=vsys, vsys?
  - DELETE: Delete an SD-WAN Interface Profile — params: name, location=vsys, vsys?
- `/restapi/v11.2/Network/SDWANInterfaceProfiles:rename` — POST
  - POST: Rename an SD-WAN Interface Profile — params: name, location=vsys, vsys?, newname

  Entry fields:
  - `link-tag` — string
  - `link-type` — one of: `ADSL/DSL`, `Cablemodem`, `Ethernet`, `Fiber`, `LTE/3G/4G/5G`, `MPLS`, `Microwave/Radio`, `Satellite`, `WiFi`, `Private1` … — Type of link
  - `vpn-data-tunnel-support` — one of: `yes`, `no` — Enable data traffic over VPN
  - `maximum-download` — number — Maximum Capacity in Mbps
  - `maximum-upload` — number — Maximum Capacity in Mbps
  - `error-correction` — one of: `yes`, `no` — Allow this interface for FEC / Packet Duplication
  - `path-monitoring` — one of: `Aggressive`, `Relaxed` — Path Monitoring Profile
  - `vpn-failover-metric` — integer 1–65535 — Metric for vpn tunnels on this interface
  - `probe-frequency` — integer 1–5 — Number of probes sent per second
  - `probe-idle-time` — integer 1–86400 — Idle time in seconds when no probes are sent
  - `failback-hold-time` — integer 20–120 — Failback hold time in seconds before reverting session to original path
  - `comment` — string

## Device

### device-snmp-trap-server-profiles

Manages Simple Network Management Protocol (SNMP) trap sever profiles To alert you to system events or threats on your network.

- `/restapi/v11.2/Device/SNMPTrapServerProfiles` — GET, POST, PUT, DELETE
  - GET: List SNMP Trap Server Profiles — params: name?, location=shared|panorama-pushed
  - POST: Create a SNMP Trap Server Profile — params: name, location=shared
  - PUT: Edit a SNMP Trap Server Profile — params: name, location=shared
  - DELETE: Delete a SNMP Trap Server Profile — params: name, location=shared
- `/restapi/v11.2/Device/SNMPTrapServerProfiles:rename` — POST
  - POST: Rename a SNMP Trap Server Profile — params: name, location=shared, newname

  Entry fields:
  - `version` — choice of: `v2c`, `v3`

### device-syslog-server-profiles

Manages Syslog server profiles that enable you to aggregate log data from different network devices such as routers, firewalls, and printers from different vendors into a central repository for archi…

- `/restapi/v11.2/Device/SyslogServerProfiles` — GET, POST, PUT, DELETE
  - GET: List Syslog Server Profiles — params: name?, location=shared|panorama-pushed
  - POST: Create a Syslog Server Profile — params: name, location=shared
  - PUT: Edit a Syslog Server Profile — params: name, location=shared
  - DELETE: Delete a Syslog Server Profile — params: name, location=shared
- `/restapi/v11.2/Device/SyslogServerProfiles:rename` — POST
  - POST: Rename a Syslog Server Profile — params: name, location=shared, newname

  Entry fields:
  - `server` — object: `entry` — Server address
  - `format` — object: `traffic`, `threat`, `wildfire`, `url`, `data`, `gtp`, `sctp`, `tunnel`, `auth`, `userid`, `iptag`, `decryption` …

### device-email-server-profiles

Manages profiles to configure email alerts for System, Config, HIP Match, Correlation, Threat, WildFire Submission, and Traffic logs.

- `/restapi/v11.2/Devices/EmailServerProfiles` — GET, POST, PUT, DELETE
  - GET: List Email Server Profiles — params: name?, location=shared|panorama-pushed
  - POST: Create a Email Server Profile — params: name, location=shared
  - PUT: Edit a Email Server Profile — params: name, location=shared
  - DELETE: Delete a Email Server Profile — params: name, location=shared
- `/restapi/v11.2/Devices/EmailServerProfiles:rename` — POST
  - POST: Rename a Email Server Profile — params: name, location=shared, newname

  Entry fields:
  - `server` — object: `entry` — Server address
  - `format` — object: `traffic`, `threat`, `wildfire`, `url`, `data`, `gtp`, `sctp`, `tunnel`, `auth`, `userid`, `iptag`, `decryption` …

### device-http-server-profiles

Manages profiles to forward logs to an HTTP(S) destination or integrates with HTTP-based services that expose an API.

- `/restapi/v11.2/Device/HTTPServerProfiles` — GET, POST, PUT, DELETE
  - GET: List HTTP Server Profiles — params: name?, location=shared|panorama-pushed
  - POST: Create a HTTP Server Profile — params: name, location=shared
  - PUT: Edit a HTTP Server Profile — params: name, location=shared
  - DELETE: Delete a HTTP Server Profile — params: name, location=shared
- `/restapi/v11.2/Device/HTTPServerProfiles:rename` — POST
  - POST: Rename a HTTP Server Profile — params: name, location=shared, newname

  Entry fields:
  - `tag-registration` — one of: `yes`, `no` — The server(s) should have User-ID agent running in order for tag registration to work
  - `server` — object: `entry` — Server configuration
  - `format` — object: `config`, `system`, `traffic`, `threat`, `wildfire`, `url`, `data`, `tunnel`, `auth`, `userid`, `iptag`, `decryption` …

### device-ldap-server-profiles

Manages an LDAP Server Profile to configure settings for the Lightweight Directory Access Protocol (LDAP) servers that authentication profiles reference.

- `/restapi/v11.2/Device/LDAPServerProfiles` — GET, POST, PUT, DELETE
  - GET: List LDAP Server Profiles — params: name?, location=shared|panorama-pushed
  - POST: Create a LDAP Server Profile — params: name, location=shared
  - PUT: Edit a LDAP Server Profile — params: name, location=shared
  - DELETE: Delete a LDAP Server Profile — params: name, location=shared
- `/restapi/v11.2/Device/LDAPServerProfiles:rename` — POST
  - POST: Rename a LDAP Server Profile — params: name, location=shared, newname

  Entry fields:
  - `admin-use-only` — one of: `yes`, `no` — Can only be used for administrative purposes
  - `ldap-type` — one of: `active-directory`, `e-directory`, `sun`, `other`
  - `server` — object: `entry` — Server address
  - `ssl` — one of: `yes`
  - `verify-server-certificate` — one of: `yes`, `no` — Verify server certificate for SSL sessions
  - `disabled` — one of: `yes`, `no`
  - `base` — string — Default base distinguished name (DN) to use for searches
  - `bind-dn` — string — bind distinguished name
  - `bind-password` — string — bind password
  - `timelimit` — integer 1–30 — number of seconds to wait for performing searches
  - `bind-timelimit` — integer 1–60 — number of seconds to use for connecting to servers
  - `retry-interval` — integer 60–3600 — Interval (seconds) for reconnecting LDAP server

### device-log-interface-setting

Manages configuration of IP addresses, netmasks, and LACP for log interfaces.

- `/restapi/v11.2/Device/LogInterfaceSetting` — GET, PUT
  - GET: Get a log interface setting — params: name?, location=panorama-pushed
  - PUT: Edit a log interface setting — params: name

  Entry fields:
  - `ip-address` — string (ip:unicast-only) — IP address for the log interface
  - `netmask` — string (ip-address) — IP netmask for the log interface
  - `default-gateway` — string (ip:unicast-only) — log interface default gateway
  - `ipv6-address` — string (ip:ipv6-only,unicast-with-mask) — IPv6 address for the log interface
  - `ipv6-default-gateway` — string (ip:unicast-only) — log interface IPv6 default gateway
  - `link-speed` — one of: `auto` — Interface link speed
  - `link-duplex` — one of: `auto` — Interface link duplex
  - `link-state` — one of: `auto`, `up`, `down` — Interface link state

### device-virtual-systems

Manages virtual systems.

- `/restapi/v11.2/Device/VirtualSystems` — GET, POST, PUT, DELETE
  - GET: List virtual systems — params: name?, location=panorama-pushed
  - POST: Create a virtual system — params: name
  - PUT: Edit a virtual system — params: name
  - DELETE: Delete a virtual system — params: name

  Entry fields:
  - `display-name` — string (object-name) — alphanumeric string [ 0-9a-zA-Z._-]
  - `setting` — object: `nat`, `ssl-decrypt`
  - `import` — object: `dns-proxy`, `network`, `resource`

## System

### system-configuration

Manages configuration changes to the firewall including committing pending changes.

- `/restapi/v11.2/System/Configuration:commit` — POST
  - POST: Commit changes

