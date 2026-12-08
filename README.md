# SOAR-Driven Incident Response Pipeline: Automated Triage & Evidence Collection

A small SOAR lab on AWS EC2 (Mumbai), built with open-source tools and run on AWS free tier credits. A network scan is detected, scored, turned into a case, and after analyst approval the pipeline collects forensic evidence and writes a note back into the case.

## Stack
Suricata, Zeek, Shuffle, DFIR-IRIS, Velociraptor v0.77.4, AWS EC2 (ap-south-1a), systemd, logrotate.

## Flow
1. nmap -sV -sC -p 22,80 runs from the attacker against the victim-sensor.
2. Suricata fires sid 2024364 (ET SCAN Possible Nmap User-Agent Observed).
3. alert-forwarder scores it 70 (HIGH), maps it to MITRE T1046, and sends it to Shuffle.
4. Shuffle workflow "Network Alert Triage" creates a DFIR-IRIS case (Http 1).
5. An analyst approves in the Shuffle User Input step.
6. Http 2 calls collect-wrapper (:9100), which starts a Velociraptor collection: Netstat, Pslist, LastUserLogin.
7. Http 3 calls iris-note (:9101), which writes the Velociraptor flow ID into the IRIS case as a note (folder "Evidence Collection").

See docs/architecture.md for the diagram and screenshots/ for a real run (case 13).

![Architecture](docs/architecture.png)

## Hosts
- soc-core: Shuffle, DFIR-IRIS, Velociraptor server, collect-wrapper, iris-note
- victim-sensor: Suricata, Zeek, DVWA, alert-forwarder, Velociraptor agent
- attacker: nmap, fake C2 on port 8080

## How to run
This is a lab setup, not a one-click install. Run it only on machines you own.

The servers run Linux (AWS EC2). `startup/start-soc.bat` is an optional Windows helper that opens the SSH sessions and web consoles. To use it, save `startup/ssh-config.sample` as `~/.ssh/config.template` and fill in your key and private IPs (keep `SOCIP`). The sample already forwards the web console ports (3443, 8443 and 8889). The script overwrites `~/.ssh/config`, so back that up first.

1. Create three Ubuntu hosts in one security group: soc-core, victim-sensor and attacker. Allow internal traffic within the group, and limit SSH to your own IP. Do not expose DVWA to the internet.
2. Install the tools listed under Hosts, following their official documentation. The forwarder also needs `jq` and `curl`.
3. Create your own IRIS API key, wrapper token and Velociraptor API config. Never commit them.
4. On soc-core, put `collect_wrapper.py`, `iris_note.py`, `wrapper.token` and `api.config.yaml` in `/home/ubuntu/velociraptor/`. Create a Python virtual environment there named `venv` with `grpcio`, `pyyaml` and `pyvelociraptor`. Set your Velociraptor client ID in `collect_wrapper.py`, and put `IRIS_KEY=<your key>` in `/etc/iris-note.env`.
5. On victim-sensor, copy `alert-forwarder.sh` to `/usr/local/bin/`, make it executable, and set the `WEBHOOK` address in it. Copy `logrotate/soc-sensor` to `/etc/logrotate.d/`.
6. Import `shuffle/network_alert_triage.json` into Shuffle. Replace the placeholders (IRIS API key, wrapper token, webhook ID) and update the addresses.
7. Copy each file from `systemd/` to `/etc/systemd/system/` on its host, then run `sudo systemctl daemon-reload` and `sudo systemctl enable --now <service-name>`.
8. From the attacker, run `nmap -sV -sC -p 22,80 <victim-ip>`.
9. Approve the request using the api_continue URL with curl, then check the IRIS case for the evidence note.

## Reliability
- All services run as systemd units and start on boot (reboot-tested).
- Log rotation for Suricata eve.json and stats.log.
- The forwarder uses tail -F, so it survives log rotation.
- start-soc.bat opens all SSH sessions and web consoles in one click.

## Repo layout
- shuffle/ : scrubbed workflow export
- scripts/ : alert-forwarder.sh, collect_wrapper.py, iris_note.py
- systemd/ : service files
- logrotate/ : log rotation config
- startup/ : start-soc.bat and a sample SSH config
- screenshots/ : proof of a full run
- docs/ : architecture, incident report

## Limitations
- Velociraptor client ID is fixed (no automatic client selection).
- Approval is manual (no automatic approval).
- The Shuffle approval form link fails; approval is done through the api_continue URL with curl.
- Case severity is hardcoded to High.
- No containment or response actions.
- Zeek is installed but does not feed the automation; detection comes from Suricata only.
- Only the nmap scan (sid 2024364) was tested end to end. T1071 and T1190 mappings exist in the forwarder but were not tested.
- collect-wrapper and iris-note listen on 0.0.0.0. This is safe only because the security group allows traffic from inside the group.
- Secrets (IRIS API key, wrapper token, Velociraptor configs) are kept off the repo and loaded from files or environment on the server.