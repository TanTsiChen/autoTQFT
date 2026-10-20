#!/bin/zsh
C=<work>/b905-kill/K14
cd $C
codex exec -m gpt-6-astra -c model_reasoning_effort='"max"' -c sandbox_workspace_write.network_access=true --sandbox workspace-write -C $C --add-dir <work>/b905-kill/K1 --skip-git-repo-check -o $C/final_message.md "$(cat prompt.txt)" < /dev/null 2>&1 | tee -a run.log
echo "CODEX EXIT $?" >> run.log
