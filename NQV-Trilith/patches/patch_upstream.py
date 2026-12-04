#!/usr/bin/env python3
"""Apply the auditable NQV Trilith device profile to a clean upstream checkout."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: patch_upstream.py /path/to/Trilith")

root = Path(sys.argv[1]).resolve()
if not (root / "app/build.gradle.kts").is_file():
    raise SystemExit(f"Not a Trilith source tree: {root}")


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = root / relative_path
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"Expected exactly one match in {relative_path}, found {count}; "
            "upstream source may have changed. Refusing a partial patch."
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def replace_block_once(relative_path: str, old: str, new: str) -> None:
    replace_once(relative_path, old, new)


# Keep the Kotlin/NDK namespace intact for JNI symbols; only give the installed
# Android package its own ID so it can coexist with the upstream Trilith APK.
replace_once(
    "app/build.gradle.kts",
    'applicationId = "dev.kryvanta.trilith"',
    'applicationId = "vn.nongquangvinh.nqvtrilith"',
)
replace_once(
    "app/src/main/AndroidManifest.xml",
    'android:label="Trilith"',
    'android:label="NQV Trilith"',
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    'text = "Trilith ${AppUpdates.version(this@MainActivity)}"',
    'text = "NQV Trilith ${AppUpdates.version(this@MainActivity)}"',
)

# Apply the requested profile to the new-Mac installation screen. MacInstaller
# persists the CPU/RAM values received from this screen into each VM directory.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    "private var installRamMb = 3072",
    "private var installRamMb = 6144",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    "private var installCpus = 4",
    "private var installCpus = 6",
)

# Persist display size and guest vblank cadence for each newly installed Mac.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacInstaller.kt",
    'File(macDir, "display-size").writeText("1280 720\\n")',
    'File(macDir, "display-size").writeText("1024 640\\n")',
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacInstaller.kt",
    'File(macDir, "refresh-hz").writeText("24\\n")',
    'File(macDir, "refresh-hz").writeText("30\\n")',
)

# Make the built-in fallback profile match the same device defaults as well.
# This covers a fresh/empty VM config instead of relying only on installer UI.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacConfig.kt",
    "        return if (totalMb <= 8500) 3072 else 4096",
    "        return 6144",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacConfig.kt",
    "fun cpus(): Int = (readInt(\"cpus\") ?: 2).coerceIn(1, 8)",
    "fun cpus(): Int = (readInt(\"cpus\") ?: 6).coerceIn(1, 8)",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacConfig.kt",
    "        return 1280 to 720",
    "        return 1024 to 640",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacConfig.kt",
    "fun refreshHz(): Int = (readInt(\"refresh-hz\") ?: 24).coerceIn(15, 120)",
    "fun refreshHz(): Int = (readInt(\"refresh-hz\") ?: 30).coerceIn(15, 120)",
)

# Make service fallback values consistent if a start request lacks extras.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacService.kt",
    "intent.getIntExtra(EXTRA_RAM, 4096)",
    "intent.getIntExtra(EXTRA_RAM, 6144)",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MacService.kt",
    "intent.getIntExtra(EXTRA_CPUS, 4)",
    "intent.getIntExtra(EXTRA_CPUS, 6)",
)

# Do not let the derivative app offer the upstream APK as an NQV update.
# Keep voluntary crash reports directed to the upstream engine issue tracker.
updates_path = root / "app/src/main/java/dev/kryvanta/trilith/AppUpdates.kt"
updates = updates_path.read_text(encoding="utf-8")
old_auto = (
    '    fun automatic(context: Context) = prefs(context).getBoolean("auto", true)\n'
    '    fun setAutomatic(context: Context, on: Boolean) = prefs(context).edit().putBoolean("auto", on).apply()'
)
new_auto = (
    "    fun automatic(context: Context) = false\n"
    "    fun setAutomatic(context: Context, on: Boolean) { /* NQV builds are managed through GitHub Actions. */ }"
)
if updates.count(old_auto) != 1:
    raise SystemExit("Could not uniquely locate upstream automatic-update setting.")
updates = updates.replace(old_auto, new_auto, 1)

start_marker = "    fun checkIfDue(context: Context) {"
end_marker = "    /** Opens the release APK (or the release page) in the browser. */"
start = updates.find(start_marker)
end = updates.find(end_marker, start + len(start_marker))
if start < 0 or end < 0:
    raise SystemExit("Could not locate the upstream update-check block; refusing a partial patch.")
updates = (
    updates[:start]
    + """    fun checkIfDue(context: Context) {
        // NQV builds are updated deliberately through this repository's Actions workflow.
    }

    fun check(context: Context, userAsked: Boolean) {
        if (!userAsked) return
        val message = "NQV updates are published from the GitHub Actions workflow."
        lastResult = message
        onChange?.invoke()
        toast(context.applicationContext, message)
    }

"""
    + updates[end:]
)
updates_path.write_text(updates, encoding="utf-8")

print(
    "Applied NQV Trilith profile: 6 guest CPUs, 6144 MB RAM, "
    "1024x640 display, 30 Hz guest refresh; app ID and diagnostics retained."
)
