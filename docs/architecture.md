# Architecture

**Project:** SOAR-Driven Incident Response Pipeline: Automated Triage & Evidence Collection

```mermaid
flowchart TD
    subgraph ATT["attacker 172.31.34.38"]
        A["nmap scan"]
    end
    subgraph VIC["victim-sensor 172.31.34.59"]
        S["Suricata + Zeek"]
        F["alert-forwarder<br/>score 70 HIGH, T1046"]
        AG["Velociraptor agent"]
    end
    subgraph SOC["soc-core 172.31.40.118"]
        SH["Shuffle: Network Alert Triage"]
        IR["DFIR-IRIS"]
        W["collect-wrapper :9100"]
        V["Velociraptor server"]
        N["iris-note :9101"]
    end
    A -->|"nmap -sV -sC"| S
    S -->|"sid 2024364, eve.json"| F
    F -->|"webhook"| SH
    SH -->|"Http 1: create case, High"| IR
    SH -->|"User Input 1: manual approval"| SH
    SH -->|"Http 2: POST /collect"| W
    W --> V
    V -->|"Netstat, Pslist, LastUserLogin"| AG
    SH -->|"Http 3: POST /note"| N
    N -->|"flow ID note"| IR
```

