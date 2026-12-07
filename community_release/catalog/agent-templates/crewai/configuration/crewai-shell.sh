# Copyright (c) 2026 HP Development Company, L.P.
# SPDX-License-Identifier: MIT
# Sourced from ~/.bashrc by HP Wolf for AI Community Edition's CrewAI template. Keeps CrewAI's telemetry off, keeps its paid
# cloud (CrewAI AMP) out of reach, makes the API keys new-crew and crew-model saved in
# ~/crewai/.env available to every crew, and shows the welcome once, in the agent window's terminal.
export CREWAI_DISABLE_TELEMETRY=true CREWAI_TRACING_ENABLED=false OTEL_SDK_DISABLED=true
# LiteLLM uses its bundled price list instead of downloading one from raw.githubusercontent.com
# at import. A failed download (blocked by an enforced firewall, or offline) crashes LiteLLM
# 1.105.3 while it logs the fallback warning, so no crew could run.
export LITELLM_LOCAL_MODEL_COST_MAP=True
# An address that refuses connections, so cloud features fail at once inside the micro-VM.
export CREWAI_PLUS_URL=http://127.0.0.1:9

# CrewAI reads only one .env per project (its own, or else the nearest one above it), so keys
# saved in ~/crewai/.env are exported instead: when the shell starts and again before each crewai
# command, so a key new-crew or crew-model just saved works at once. Lines are read as NAME=value,
# never run, the same way new-crew reads them (surrounding spaces and quotes removed). Only the
# provider keys new-crew saves (PROVIDERS in new_crew.py) are exported; other lines are ignored.
_sail_crewai_load_keys() {
    [ -f "$HOME/crewai/.env" ] || return 0
    local line name value
    while IFS= read -r line || [ -n "$line" ]; do
        line=${line%$'\r'}
        case "$line" in
            *=*) ;;
            *) continue ;;
        esac
        name=${line%%=*} value=${line#*=}
        name=${name#"${name%%[![:space:]]*}"} name=${name%"${name##*[![:space:]]}"}
        case "$name" in
            OPENAI_API_KEY | ANTHROPIC_API_KEY | GEMINI_API_KEY) ;;
            *) continue ;;
        esac
        value=${value#"${value%%[![:space:]]*}"} value=${value%"${value##*[![:space:]]}"}
        while case "$value" in [\"\']*) true ;; *) false ;; esac do value=${value#?}; done
        while case "$value" in *[\"\']) true ;; *) false ;; esac do value=${value%?}; done
        export "$name=$value"
    done < "$HOME/crewai/.env"
}
_sail_crewai_load_keys

crewai() {
    case "${1:-}" in
        login | logout | deploy | eval | org | enterprise | traces | triggers)
            printf '%s\n' \
                "'crewai $1' uses CrewAI AMP, CrewAI's paid cloud, which HP Wolf for AI Community Edition does not support." \
                "Your crews run here in the micro-VM: cd ~/crewai/<crew> && crewai run" >&2
            return 1
            ;;
    esac
    _sail_crewai_load_keys
    command crewai "$@"
}

# The welcome. `crew-help` prints it again at any time.
crew-help() {
    # Headings in bold and commands in bold cyan after a "$ " prompt, so commands stand out from
    # their descriptions; plain text when the output is not a terminal.
    local h='' c='' r=''
    if [ -t 1 ]; then
        h=$(printf '\033[1m') c=$(printf '\033[1;36m') r=$(printf '\033[0m')
    fi
    printf '%s\n' \
        "CrewAI is ready. A crew is a team of AI agents that work together on a task." \
        "" \
        "${h}Create a crew${r}" \
        "  You choose the AI model, then describe the agents and their tasks." \
        "  ${c}\$ new-crew${r}" \
        "" \
        "${h}Run a crew${r}" \
        "  ${c}\$ cd ~/crewai/<crew name>${r}" \
        "  ${c}\$ crewai run${r}" \
        "" \
        "${h}Use an existing CrewAI project${r}" \
        "  Put it in ~/crewai (git clone, or 'sail copy-to-vm' from Windows). Then, in its folder:" \
        "  ${c}\$ crew-model${r}                       connects your AI model to the project" \
        "  ${c}\$ crewai install && crewai run${r}"
    if [ -s "$HOME/.config/sail-crewai/model" ]; then
        printf '\nAI model: %s\n' "$(head -n 1 "$HOME/.config/sail-crewai/model")"
    fi
    printf '\n%s\n' "Show this again: ${c}crew-help${r}"
}

if [ "${SAIL_CREWAI_WELCOME:-}" = "1" ]; then
    unset SAIL_CREWAI_WELCOME
    crew-help
fi
