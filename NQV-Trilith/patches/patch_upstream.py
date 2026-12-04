#!/usr/bin/env python3
"""Apply the small, auditable NQV customisation to a clean Trilith checkout."""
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
            "upstream source may have changed."
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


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

# A conservative first-run profile for the Vivo X200 Pro: two guest CPUs and
# four GB RAM. The in-app settings remain available for later adjustment.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    "private var installRamMb = 3072",
    "private var installRamMb = 4096",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    "private var installCpus = 4",
    "private var installCpus = 2",
)
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    'text = "Trilith ${AppUpdates.version(this@MainActivity)}"',
    'text = "NQV Trilith ${AppUpdates.version(this@MainActivity)}"',
)

# Do not let the derivative app offer the upstream APK as an NQV update.
# Keep the upstream issue URL for voluntary crash reports to the engine author.
updates_path = root / "app/src/main/java/dev/kryvanta/trilith/AppUpdates.kt"
updates = updates_path.read_text(encoding="utf-8")
updates = updates.replace(
    '    fun automatic(context: Context) = prefs(context).getBoolean("auto", true)\n'
    '    fun setAutomatic(context: Context, on: Boolean) = prefs(context).edit().putBoolean("auto", on).apply()',
    '    fun automatic(context: Context) = false\n'
    '    fun setAutomatic(context: Context, on: Boolean) { /* NQV builds are managed through GitHub Actions. */ }',
    1,
)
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

print("Applied NQV Trilith branding, package ID, safe initial profile and update-channel patch.")
