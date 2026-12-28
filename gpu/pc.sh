#!/bin/bash
# Runs on this PC. Usage: bash gpu/pc.sh push IP | ssh IP "command" | pull IP
# push sends the code and test pages only: never .env, never the website. The Hugging Face token goes over ssh's input, so it is never shown or put in a command.
set -euo pipefail; cd "$(dirname "$0")/.."; S="-i $HOME/.ssh/patram_amd -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -o ServerAliveInterval=15"; H=root@$2
case $1 in
 push) tar czf - --exclude=__pycache__ --exclude='results/*' data poora_haq gpu evaluate.py benchmark.py speed.py copies.py results | ssh $S $H 'mkdir -p /root/haq && tar xzf - -C /root/haq && rm -rf /root/haq/results && mkdir -p /root/haq/results'
   sed -n 's/^HF_TOKEN=//p' .env | tr -d '\r\n" ' | ssh $S $H 'umask 077; cat > /root/hf_token; test -s /root/hf_token && echo token file ready' ;;
 ssh) ssh $S $H "cd /root/haq 2>/dev/null; $3" ;;
 pull) mkdir -p results logs; ssh $S $H 'cd /root/haq && tar czf - results logs' | tar xzf - ;;
esac
