export PATH="$HOME/.local/bin:$PATH"
export EDITOR=nano
export HISTSIZE=50000
export HISTCONTROL=ignoredups:erasedups
alias ll='ls -lah'
alias ..='cd ..'
alias gs='git status'
alias gl='git log --oneline --graph --decorate -20'
alias ports='ss -tulpn'
mkcd() { mkdir -p -- "$1" && cd -- "$1"; }
