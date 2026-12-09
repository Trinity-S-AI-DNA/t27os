# Post-Zig Validation Checklist

**Trigger:** Zig 0.16.0 finishes copying to host (`~/t27os`)

**Host:** `w3070` (pangolin.reactotron.ru:22022, t27ssh@win11-3070)

---

## Phase 1: Zig Verification

```bash
# On host
ssh -o BatchMode=yes w3070 'zig version'
# Expected: 0.16.0
```

- [ ] Zig version is exactly 0.16.0
- [ ] No error output

---

## Phase 2: t27c Test Reports

Run `t27c test-report` on each spec (from host repo root `~/t27os/src`):

### 2a. w3070_access.t27
```bash
ssh -o BatchMode=yes w3070 'cd ~/t27os/src && ~/t27os/src/target/release/t27c test-report specs/godmode/w3070_access.t27'
```
- [ ] All 6 tests pass
- [ ] 1 invariant passes
- [ ] 0 vacuous passes

### 2b. ptx_emit.t27
```bash
ssh -o BatchMode=yes w3070 'cd ~/t27os/src && ~/t27os/src/target/release/t27c test-report specs/igla/coder/ptx_emit.t27'
```
- [ ] All tests pass (15+ tests)
- [ ] 0 vacuous passes

### 2c. gf16_dot4_ptx.t27
```bash
ssh -o BatchMode=yes w3070 'cd ~/t27os/src && ~/t27os/src/target/release/t27c test-report specs/igla/coder/gf16_dot4_ptx.t27'
```
- [ ] All tests pass (12+ tests)
- [ ] 1 invariant passes (block_is_eight_warps)
- [ ] 0 vacuous passes

**Evidence:** Save full output to `~/t27os/evidence/w3070/test-reports/`

---

## Phase 3: PTX Emission

### 3a. Emit PTX for gf16_dot4
```bash
ssh -o BatchMode=yes w3070 'cd ~/t27os/src && ~/t27os/src/target/release/t27c gen-rust specs/igla/coder/gf16_dot4_ptx.t27 --fn emit_ptx -o ~/t27os/evidence/ptx/gf16_dot4.ptx'
```

### 3b. Verify PTX content
```bash
ssh -o BatchMode=yes w3070 'cat ~/t27os/evidence/ptx/gf16_dot4.ptx'
```
- [ ] PTX header present (`.version 7.1`, `.target sm_86`, `.address_size 64`)
- [ ] Kernel entry `gf16_dot4` visible
- [ ] 4 lanes × decode + fma visible
- [ ] 1 guarded store per thread
- [ ] No `dp4a` instructions (GF16 path)

**Evidence:** Save PTX to `~/t27os/evidence/ptx/gf16_dot4.ptx`

---

## Phase 4: ptxas Validation (sm_86)

```bash
ssh -o BatchMode=yes w3070 'ptxas -arch=sm_86 ~/t27os/evidence/ptx/gf16_dot4.ptx -o ~/t27os/evidence/ptx/gf16_dot4.o 2>&1'
```
- [ ] Exit code 0
- [ ] No errors/warnings about register pressure or unsupported features
- [ ] Output binary created

**Evidence:** Save ptxas output to `~/t27os/evidence/ptx/ptxas_sm86.log`

---

## Phase 5: File Hashes (SHA256)

```bash
ssh -o BatchMode=yes w3070 'sha256sum ~/t27os/evidence/ptx/gf16_dot4.ptx ~/t27os/evidence/ptx/gf16_dot4.o'
```

Record hashes in `~/t27os/evidence/ptx/hashes.txt`:
```
<sha256>  gf16_dot4.ptx
<sha256>  gf16_dot4.o
```

Also hash golden vectors:
```bash
ssh -o BatchMode=yes w3070 'sha256sum ~/t27os/src/conformance/vectors/gf16_conformance_v0.json'
```

---

## Phase 6: GPU Smoke Probe (re-verify)

```bash
ssh -o BatchMode=yes w3070 '/usr/lib/wsl/lib/nvidia-smi --query-gpu=name,memory.free,memory.total --format=csv'
```
- [ ] Both RTX 3070 GPUs visible
- [ ] Free memory reported
- [ ] Command fits ≤110 chars

---

## Phase 7: Evidence Collection Summary

| Artifact | Path | Verified |
|----------|------|----------|
| Zig version | (stdout) | [ ] |
| w3070_access test report | evidence/w3070/test-reports/ | [ ] |
| ptx_emit test report | evidence/w3070/test-reports/ | [ ] |
| gf16_dot4_ptx test report | evidence/w3070/test-reports/ | [ ] |
| Emitted PTX | evidence/ptx/gf16_dot4.ptx | [ ] |
| ptxas log | evidence/ptx/ptxas_sm86.log | [ ] |
| PTX SHA256 | evidence/ptx/hashes.txt | [ ] |
| Binary SHA256 | evidence/ptx/hashes.txt | [ ] |
| Golden vectors SHA256 | evidence/ptx/hashes.txt | [ ] |
| GPU probe | evidence/w3070/gpu_probe.csv | [ ] |

---

## Go/No-Go for Next Steps

### ✅ GO if:
- All test reports pass (0 vacuous)
- ptxas succeeds on sm_86
- Hashes recorded
- GPU probe shows both GPUs healthy

### ❌ NO-GO if:
- Any test fails or is vacuous
- ptxas errors (register pressure, unsupported ISA)
- Zig version mismatch
- GPU probe fails

---

## What NOT to Do (Blocked Items)

| Item | Reason |
|------|--------|
| Run IGLA GF16 kernel on GPU | `ptx-run` lacks GF16 support (M5/#10933) |
| Start llama.cpp/vllm model server | Qwen OOM at current config; DSH provider OFF |
| Enable DSH GPU provider | No working quant/context validated |
| Claim IGLA deployed | PTX emits but no GPU execution path |

---

## Next Steps After GO

1. Record evidence in T27L (if logger available)
2. Update skill status to `VERIFIED`
3. Plan model quantization/context selection (separate issue)
4. Track M5/#10933 for GF16 `ptx-run` support

---

**φ² + 1/φ² = 3 | TRINITY**