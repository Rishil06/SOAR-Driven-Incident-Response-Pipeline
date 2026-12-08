# Incident Report: Network Scan Detected (Case 13)

**Project:** SOAR-Driven Incident Response Pipeline: Automated Triage & Evidence Collection

## Summary
Suricata detected a possible nmap scan from the attacker host against the victim-sensor. The pipeline scored the alert HIGH, opened an IRIS case, and after analyst approval collected forensic evidence from the victim-sensor and attached the collection ID to the case.

## Details
- Case: #13 in DFIR-IRIS (customer: IrisInitialClient, SOC ID: NET-AUTO)
- Date: 2026-12-07
- Source: 172.31.34.38 (attacker)
- Target: 172.31.34.59 (victim-sensor), ports 22 and 80
- Detection: Suricata sid 2024364, ET SCAN Possible Nmap User-Agent Observed
- Category: Web Application Attack
- Score: 70 (HIGH)
- MITRE ATT&CK: T1046 Network Service Discovery
- Severity in IRIS: High

## Timeline (all UTC, 2026-12-07)
- 18:39:14 Suricata alert received by the forwarder and sent to Shuffle
- Shuffle workflow "Network Alert Triage" created case #13
- Analyst approved evidence collection in the User Input step
- 18:43:25 Velociraptor flow started (Netstat, Pslist, LastUserLogin), creator: shuffle-api
- 18:43:27 Collection finished (206 rows)
- Pipeline wrote the flow ID and client ID into case #13 as the note "Velociraptor Collection" (folder "Evidence Collection")

## Evidence collected
- Linux.Network.Netstat: active network connections
- Linux.Sys.Pslist: running processes
- Linux.Sys.LastUserLogin: login history from /var/log/wtmp

## Analysis
The alert came from a lab nmap run, so this is a true positive by design. The evidence set is built to answer: what was listening on the host, what was running, and who had logged in around the time of the scan.

## Actions taken
- Case created automatically
- Evidence collected after manual approval
- Flow ID recorded in the case for the analyst

## Not done
- No containment (no blocking, no host isolation)
- No threat intelligence enrichment
- Evidence was not analysed automatically; the analyst reviews it in Velociraptor

## Lessons and next steps
- Add automatic Velociraptor client selection
- Add more detection patterns beyond sid 2024364
- Set case severity from the alert score instead of a fixed High
- Add a containment step with approval

