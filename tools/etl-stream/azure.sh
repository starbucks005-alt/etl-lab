#!/bin/bash
# Run in Azure Cloud Shell (Bash). Makes one small computer for the ETL broadcast and starts the setup on it.
# Safe to run again: it reuses the computer if it is already there.
set -uo pipefail
G=etl-broadcast; N=etl-broadcast
RAW="https://raw.githubusercontent.com/starbucks005-alt/etl-lab/main/tools/etl-stream"
echo "Using this Azure account: $(az account show --query name -o tsv)"
ip() { az vm show -d -g "$G" -n "$N" --query publicIps -o tsv 2>/dev/null; }
IP="$(ip)"
if [ -z "$IP" ]; then
  az group create -n "$G" -l eastus -o none || { echo "STOP. Send Claude a screenshot of this."; exit 1; }
  for pick in "eastus Standard_D2as_v5" "eastus2 Standard_D2as_v5" "eastus2 Standard_D2as_v6" "centralus Standard_D2as_v5" "westus2 Standard_D2as_v5" "eastus2 Standard_D2s_v5" "centralus Standard_D2s_v5"; do
    set -- $pick
    echo "Making the computer ($2 in $1). This takes 1 to 3 minutes."
    if az vm create -g "$G" -n "$N" -l "$1" --size "$2" --image Ubuntu2404 --admin-username etl \
         --generate-ssh-keys --public-ip-sku Standard --storage-sku StandardSSD_LRS -o none 2>"$HOME/etl-vm.log"; then
      IP="$(ip)"; break
    fi
    if az vm show -g "$G" -n "$N" -o none 2>/dev/null; then echo "STOP. The computer was only partly made. Send Claude a screenshot."; tail -5 "$HOME/etl-vm.log"; exit 1; fi
    echo "Not available there. Trying the next one."
  done
fi
[ -n "$IP" ] || { echo "STOP. Azure would not make the computer. Send Claude a screenshot of this:"; tail -8 "$HOME/etl-vm.log"; exit 1; }
echo "The computer is ready. Connecting."
for _ in $(seq 20); do ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5 -o BatchMode=yes "etl@$IP" true 2>/dev/null && break; sleep 6; done
ssh -t "etl@$IP" "curl -fsSL -o setup.sh $RAW/setup.sh && sudo bash setup.sh"
