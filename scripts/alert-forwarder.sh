#!/bin/bash
WEBHOOK="https://SOC_CORE_PRIVATE_IP:PORT/api/v1/hooks/WEBHOOK_ID"
declare -A last
tail -F -n0 /var/log/suricata/eve.json | jq --unbuffered -r '
select(.event_type=="alert")
| select(.alert.signature | test("^SURICATA|APT User-Agent") | not)
| .alert.signature as $s
| ($s | test("Cisco|ColdFusion|WordPress|Joomla|Drupal|Tomcat|Citrix|Fortinet|Exchange";"i")) as $notdeployed
| ( (if .alert.severity==1 then 60 elif .alert.severity==2 then 40 else 20 end)
  + (if ($s|test("ET SCAN")) then 10 else 0 end)
  + (if ($s|test("EXPLOIT")) then 15 else 0 end)
  + (if ($s|test("WEB_SERVER|WEB_SPECIFIC_APPS")) then 10 else 0 end)
  + (if ($s|test("MALWARE|CnC|TROJAN";"i")) then 30 else 0 end)
  + (if ($s|test("ATTACK_RESPONSE")) then 20 else 0 end)
  + (if $notdeployed then -40 else 0 end) ) as $score
| (if ($s|test("SCAN|Nmap";"i")) then "T1046 Network Service Discovery (Discovery)"
   elif ($s|test("CnC|MALWARE|TROJAN|beacon";"i")) then "T1071 Application Layer Protocol (Command and Control)"
   elif ($s|test("EXPLOIT|WEB_SERVER|WEB_SPECIFIC_APPS|ATTACK_RESPONSE")) then "T1190 Exploit Public-Facing Application (Initial Access)"
   else "Unmapped" end) as $tech
| "\(.alert.signature_id)-\(.src_ip)-\(.dest_ip)\t" + ({timestamp, src_ip, dest_ip, dest_port, proto, signature: $s, category: .alert.category, severity: .alert.severity, sid: .alert.signature_id, score: $score, technique: $tech, priority: (if $score>=50 then "HIGH" elif $score>=30 then "MEDIUM" else "LOW" end), reason: (if $notdeployed then "targets a product not deployed on this host" else "relevant to deployed services" end)} | tojson)
' | while IFS=$'\t' read -r key json; do
  now=$(date +%s)
  if [ -z "${last[$key]}" ] || [ $((now - last[$key])) -ge 60 ]; then
    last[$key]=$now
    curl -sk -m 10 -X POST "$WEBHOOK" -H "Content-Type: application/json" -d "$json" >/dev/null
  fi
done
