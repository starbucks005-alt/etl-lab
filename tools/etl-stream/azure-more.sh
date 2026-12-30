#!/bin/bash
# Run in Azure Cloud Shell (Bash). Adds two Azure products beside the broadcast computer:
#   1. Container Registry (Standard, about $20 a month): keeps packaged copies of the streaming program.
#   2. Azure Backup (about $5 to $10 a month): a daily backup of the broadcast computer, kept 30 days.
# Safe to run again: it reuses whatever is already there. It never deletes, stops or restarts anything.
set -uo pipefail
G=etl-broadcast; VM=etl-broadcast; VAULT=etl-backup
RAW="https://raw.githubusercontent.com/starbucks005-alt/etl-lab/main/tools/etl-stream"
LOG="$HOME/etl-more.log"; : > "$LOG"
stop() { echo; echo "STOP. $1"; echo "Send Claude a screenshot of this:"; tail -8 "$LOG"; exit 1; }
echo "Using this Azure account: $(az account show --query name -o tsv)"
LOC="$(az vm show -g "$G" -n "$VM" --query location -o tsv 2>>"$LOG")"
[ -n "$LOC" ] || stop "I could not find the broadcast computer in this account. Nothing was made."

echo "Step 1 of 4. Turning on the two products. This can take a few minutes."
az provider register -n Microsoft.ContainerRegistry --wait -o none 2>>"$LOG" || stop "Azure would not turn on Container Registry."
az provider register -n Microsoft.RecoveryServices --wait -o none 2>>"$LOG" || stop "Azure would not turn on Backup."

echo "Step 2 of 4. Container Registry."
REG="$(az acr list -g "$G" --query '[0].name' -o tsv 2>>"$LOG")"
if [ -z "$REG" ]; then
  REG="etlbroadcast$(az account show --query id -o tsv | sha256sum | cut -c1-8)"
  az acr create -g "$G" -n "$REG" -l "$LOC" --sku Standard -o none 2>>"$LOG" || stop "Azure would not make the Container Registry."
fi

echo "Step 3 of 4. Storing a packaged copy of the streaming program."
STORED=no
W="$(mktemp -d)"
if ( cd "$W" && curl -fsSLO "$RAW/run.sh" && curl -fsSLO "$RAW/setup.sh" && curl -fsSLO "$RAW/azure.sh" &&
     curl -fsSL -o oras.tgz https://github.com/oras-project/oras/releases/download/v1.2.0/oras_1.2.0_linux_amd64.tar.gz &&
     echo "5b3f1cbb86d869eee68120b9b45b9be983f3738442f87ee5f06b00edd0bab336  oras.tgz" | sha256sum -c - && tar xzf oras.tgz oras &&
     az acr login -n "$REG" --expose-token --query accessToken -o tsv |
       ./oras login "$REG.azurecr.io" -u 00000000-0000-0000-0000-000000000000 --password-stdin --registry-config ./auth.json &&
     ./oras push --registry-config ./auth.json --artifact-type application/vnd.etl.stream "$REG.azurecr.io/etl-stream:$(date -u +%Y-%m-%d)" run.sh setup.sh azure.sh
   ) >>"$LOG" 2>&1; then STORED=yes; fi
rm -rf "$W"

echo "Step 4 of 4. Daily backup of the broadcast computer. This takes a few minutes."
if ! az backup vault show -g "$G" -n "$VAULT" -o none 2>/dev/null; then
  az backup vault create -g "$G" -n "$VAULT" -l "$LOC" -o none 2>>"$LOG" || stop "The registry is made, but Azure would not make the backup vault."
  az backup vault backup-properties set -g "$G" -n "$VAULT" --backup-storage-redundancy LocallyRedundant -o none 2>>"$LOG" || true
fi
item() { az backup item list -g "$G" -v "$VAULT" --backup-management-type AzureIaasVM --query "[?properties.friendlyName=='$VM'] | [0].name" -o tsv 2>/dev/null; }
if [ -z "$(item)" ]; then
  az backup protection enable-for-vm -g "$G" -v "$VAULT" --vm "$VM" -p DefaultPolicy -o none 2>>"$LOG" ||
  az backup protection enable-for-vm -g "$G" -v "$VAULT" --vm "$VM" -p EnhancedPolicy -o none 2>>"$LOG" ||
  stop "The registry is made, but Azure would not turn on the backup."
  FIRST=started
  az backup protection backup-now -g "$G" -v "$VAULT" -c "$VM" -i "$VM" --backup-management-type AzureIaasVM --retain-until "$(date -u -d '+30 days' +%d-%m-%Y)" -o none 2>>"$LOG" || FIRST="not started yet, the daily one will do it"
else FIRST="already set up"; fi

echo
echo "=============================================="
echo "DONE."
echo "Container Registry: $REG"
echo "Packaged copy stored: $STORED"
echo "Daily backup: on"
echo "First backup: $FIRST"
echo "=============================================="
[ "$STORED" = yes ] || { echo "The copy was not stored. Send Claude a screenshot of this:"; tail -6 "$LOG"; }
echo "Send Claude a screenshot of this screen."
