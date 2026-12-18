# Integration Points: Wiring put_commands_x(target=2) into t27b Pipeline

## Current State

`specs/tri/t27b/macho.t27` contains all necessary functions for iOS Mach-O generation:

| Function | Purpose | Status |
|----------|---------|--------|
| `platform_for_target(target)` | Returns PLATFORM_IOS (7) for target=2, PLATFORM_MACOS (1) otherwise | ✅ Implemented |
| `minos_for_target(target)` | Returns MINOS_IOS_17_0 for target=2, MINOS_11_0 otherwise | ✅ Implemented |
| `file_type_for_target(target)` | Returns MH_EXECUTE (2) for target=2, MH_OBJECT (1) otherwise | ✅ Implemented |
| `put_commands_x(out, target, ...)` | Generates Mach-O load commands with target-specific platform, file type, LC_LOAD_DYLIB for UIKit, LC_CODE_SIGNATURE | ✅ Implemented |
| `sizeofcmds_for_target(const_size, target)` | Returns larger cmd size for iOS (adds LC_LOAD_DYLIB + LC_CODE_SIGNATURE = 72 bytes) | ✅ Implemented |
| `emit_info_plist(...)` | Generates binary plist v0 Info.plist for iOS app | ✅ Implemented |
| `emit_code_signature(out, at)` | Writes CS_MAGIC code signature super-blob | ✅ Implemented |
| `emit_petal_geometry(out, at)` | Writes petal C/CHAT vertex data (4 vertices + realm color gold) into __const section | ✅ Implemented |

## Missing Wiring in t27c Compiler

The following changes are needed in `t27c` (Rust compiler, `bootstrap/src/compiler.rs` or equivalent) to actually use these functions:

### 1. Mach-O emission for iOS target

In the codegen/macho emission module, `put_commands` currently calls:
```rust
put_commands(out, text_size, const_size, 2 * nrefs, nlocal, nextdef, 0, strsize);
```

This needs to become:
```rust
let target = if is_ipad_target { 2 } else { 0 };
put_commands_x(out, target, text_size, const_size, 2 * nrefs, nlocal, nextdef, nundef, strsize);
```

Where `is_ipad_target` is determined by the target triple (e.g., `arm64-apple-ios` vs `arm64-apple-macosx`).

### 2. LC_LOAD_DYLIB for UIKit

When target == 2, `put_commands_x` already emits `LC_LOAD_DYLIB` with path `/System/Library/Frameworks/UIKit.framework/UIKit`. This is correct for iOS.

### 3. LC_CODE_SIGNATURE for iOS

When target == 2, `put_commands_x` already emits `LC_CODE_SIGNATURE` placeholder. The actual code signature data needs to be filled in during code signing (separate step using `codesign` tool).

### 4. Info.plist generation

`emit_info_plist()` generates binary plist with:
- CFBundleIdentifier: ai.t27.os.ipad
- CFBundleName: T27OSiPad
- CFBundleDisplayName: T27 OS iPad
- CFBundleExecutable: trinity-ios
- CFBundlePackageType: APPL
- CFBundleShortVersionString: 0.3.0
- CFBundleVersion: 1
- LSRequiresIPhoneOS: true
- UISupportedInterfaceOrientations: portrait, landscapeLeft, landscapeRight
- UISupportedInterfaceOrientations~ipad: all orientations

This needs to be written as `Info.plist` inside the `.app` bundle.

### 5. Petal geometry embedding

`emit_petal_geometry()` writes 35 bytes into __const section:
- 4 vertices × 2 coords × 4 bytes (u32 LE each) = 32 bytes
- Realm color: R=255, G=215, B=0 (3 bytes)

This matches `chat_petal.t27` constants exactly.

## Tests in macho.t27

| Test | Purpose |
|------|---------|
| `platform_for_target_returns_ios_for_ipad` | Verifies target=2 → PLATFORM_IOS |
| `minos_for_target_returns_ios_17_for_ipad` | Verifies target=2 → MINOS_IOS_17_0 |
| `file_type_for_target_returns_execute_for_ipad` | Verifies target=2 → MH_EXECUTE |
| `uikit_framework_path_is_set` | Verifies UIKit framework path |
| `info_plist_bundle_id_is_t27_os_ipad` | Verifies bundle ID |
| `info_plist_short_version_is_0_3_0` | Verifies version string |
| `entitlements_get_task_allow_is_true` | Verifies entitlement |
| `sizeofcmds_for_target_includes_ios_load_commands` | Verifies iOS adds 72 bytes |
| `put_commands_x_uses_mh_execute_for_ipad` | Verifies file type |
| `emit_info_plist_writes_magic` | Verifies plist magic "bplist00" |
| `emit_petal_geometry_returns_35_bytes` | Verifies geometry size |
| `emit_petal_geometry_vertex_0` | Verifies LE byte order of V0_X |

## Build Pipeline

The t27c compiler needs to:
1. Parse `.t27` specs (including `specs/tri/t27b/macho.t27` and `specs/os/petals/chat_petal.t27`)
2. Lower Mach-O emission to `put_commands_x(out, target, ...)` with target determined by target triple
3. Emit `Info.plist` using `emit_info_plist()` 
4. Emit code signature placeholder using `emit_code_signature()`
5. Emit petal geometry into __const section using `emit_petal_geometry()`
6. Package into `.app` bundle with `embedded.mobileprovision`
7. Code sign with Apple Development certificate (TEAM_ID=5EM4M85VSQ)
8. Install via `devicectl device install app --device <UDID> <path>.app`

## Blockers

- **t27c not installed locally**: Cannot compile .t27 specs or verify the pipeline. The compiler source exists as `bootstrap/src/compiler.rs.bak` (1.9MB backup) but is not built.
- **No CI/lab access**: Builds normally run on the lab machine, not on a laptop (per CLAUDE.md in t27os-repo).
