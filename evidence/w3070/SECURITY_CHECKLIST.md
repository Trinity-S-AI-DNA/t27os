# Security Baseline — w3070 Access

**Host:** `t27ssh@win11-3070` via `pangolin.reactotron.ru:22022`
**Date:** 2026-11-21
**Status:** DOCUMENTED — enforce on every connection

---

## Authentication

| Control | Implementation | Verified |
|---------|----------------|----------|
| SSH key only | `BatchMode yes`, `IdentitiesOnly yes` in SSH config | [ ] |
| Key path only | `~/.ssh/id_ed25519` — bytes never printed | [ ] |
| No password auth | Password auth disabled server-side; stale cred file ignored | [ ] |
| Host key verify | ED25519 SHA256:HOwu7XiRFj51f9R6OSJBH+MRz8uPXCEjUMpQVmneQM0 | [ ] |

---

## Network Exposure

| Control | Rule | Verified |
|---------|------|----------|
| Server bind | `127.0.0.1` ONLY (`bind_allowed` in spec) | [ ] |
| Forbidden binds | `0.0.0.0`, `127.0.0.10`, LAN IPs | [ ] |
| Public ports | No port forwarding without owner approval | [ ] |
| Admin LAN | `192.168.1.75:2222` — collides with home subnet, unused | [ ] |

---

## Command Hygiene

| Control | Rule | Verified |
|---------|------|----------|
| Max length | ≤110 chars per SSH call (`MAX_CMD` in spec) | [ ] |
| Long output | Write to file on host, `cat` back | [ ] |
| No secrets in cmd | Never embed passwords, tokens, keys | [ ] |
| Stale cred file | `~/.dsh/provider-notes/win11-gpu-ssh.cred` — deprecated, never read | [ ] |

---

## Agent Brief Requirements

Every agent connecting to w3070 must include this paragraph verbatim:

> Connect via `ssh -o BatchMode=yes w3070 '...'`. Host: `pangolin.reactotron.ru:22022`, user `t27ssh`, key `~/.ssh/id_ed25519`. Servers bind `127.0.0.1` only. Max command 110 chars. No passwords. Zig 0.16.0 required. PTX emits for sm_86. Qwen llama.cpp OOM at current config — do not run model server until quant/context chosen. DSH GPU provider OFF. IGLA GF16 blocked by missing `ptx-run` support (M5/#10933).

---

## Evidence of Compliance

| Check | Evidence Location | Date |
|-------|-------------------|------|
| SSH config generated | `~/t27os/evidence/w3070/ssh_config.txt` | [ ] |
| Host key verified | `~/t27os/evidence/w3070/host_key_verify.txt` | [ ] |
| Smoke probe output | `~/t27os/evidence/w3070/gpu_probe.csv` | [ ] |
| No password in logs | Grep audit | [ ] |
| Bind address audit | Server config review | [ ] |

---

## Incident Response

If any control fails:
1. **Immediate:** Stop all GPU workloads on host
2. **Investigate:** Check SSH auth logs, server bind addresses
3. **Report:** Document in issue with `Closes #N`
4. **Remediate:** Rotate key if compromised, fix bind config
5. **Verify:** Re-run security checklist before resuming

---

## Related Specs

- `specs/godmode/w3070_access.t27` — authoritative (tests: `bind_allowed`, password forbid, ASCII)
- `~/.claude/skills/w3070-access/SKILL.md` — operational skill
- `~/.claude/skills/win11-gpu-pangolin-ssh/SKILL.md` — deprecated, points to new

---

**φ² + 1/φ² = 3 | TRINITY**