#!/usr/bin/env bash
# Cron entrypoint on ilc.stanford.edu. Pulls origin/main, then runs the publisher.
# Reads the existing Kerberos keytab and Ruby/gems from SNAP disk (HOME_DIR),
# while keeping all mutable state (lock, krb5 cache, git clone, build) in a
# user-private 0700 WORK_DIR on local /tmp so a full /dfs/scratch0 never stalls deploys.
set -euo pipefail

HOME_DIR="${WWW_SYNC_HOME:-/dfs/scratch0/brando9}"
WORK_DIR="${WWW_SYNC_WORK:-/tmp/brando9-www-sync}"
export HOME="$HOME_DIR"
export GIT_TERMINAL_PROMPT=0
export WWW_SYNC_HOME="$HOME_DIR"
export WWW_SYNC_WORK="$WORK_DIR"
export KRB5CCNAME="$WORK_DIR/krb5/www-sync.cc"
RUBY_PREFIX="$HOME_DIR/ruby-3.4.11/x64"
export LD_LIBRARY_PATH="$RUBY_PREFIX/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export RUBYLIB="$RUBY_PREFIX/lib/ruby/3.4.0:$RUBY_PREFIX/lib/ruby/3.4.0/x86_64-linux:$RUBY_PREFIX/lib/ruby/site_ruby/3.4.0:$RUBY_PREFIX/lib/ruby/site_ruby/3.4.0/x86_64-linux${RUBYLIB:+:$RUBYLIB}"

mkdir -p "$WORK_DIR" && chmod 700 "$WORK_DIR"
mkdir -p "$WORK_DIR/krb5" "$WORK_DIR/locks" "$WORK_DIR/.ssh"
exec 9>"$WORK_DIR/locks/www-sync.lock"
if ! flock -n 9; then
  exit 0
fi
kinit -kt "$HOME_DIR/.keytab" brando9@CS.STANFORD.EDU

REPO="$WORK_DIR/brandomiranda-www"
if [[ ! -d "$REPO/.git" ]]; then
  git clone --depth 1 --branch main https://github.com/brando90/brandomiranda.git "$REPO"
fi
git -C "$REPO" fetch --depth 1 origin main
git -C "$REPO" reset --hard origin/main

# Best-effort atomic self-update on SNAP disk; never fail or truncate if /dfs/scratch0 is full.
tmp_bin="$HOME_DIR/bin/.stanford-www-sync.tmp.$$"
if mkdir -p "$HOME_DIR/bin" 2>/dev/null && install -m 700 "$REPO/scripts/stanford_www_cron.sh" "$tmp_bin" 2>/dev/null; then
  mv -f "$tmp_bin" "$HOME_DIR/bin/stanford-www-sync" 2>/dev/null || rm -f "$tmp_bin"
else
  rm -f "$tmp_bin" 2>/dev/null || true
fi

exec bash "$REPO/scripts/stanford_www_sync.sh"
