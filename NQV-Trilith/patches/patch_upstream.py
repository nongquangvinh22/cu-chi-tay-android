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


# Align the upstream wrapper with AGP 8.7.x's documented Gradle baseline.
# Gradle 9.7.1 was emitting internal AGP deprecation notices while this app still
# pins AGP 8.7.3 / KGP 2.0.21. Gradle 8.9 is the minimum required by AGP 8.7.
replace_once(
    "gradle/wrapper/gradle-wrapper.properties",
    r"distributionUrl=https\://services.gradle.org/distributions/gradle-9.7.1-bin.zip",
    r"distributionUrl=https\://services.gradle.org/distributions/gradle-8.9-bin.zip",
)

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
    'text = "NQV Trilith © ${AppUpdates.version(this@MainActivity)}"',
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


# Visible NQV branding on the main screen and in Config/About.
replace_once(
    "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt",
    "        header.addView(TextView(this).apply {\n            text = \"Trilith\"\n            textSize = 26f\n            typeface = Typeface.DEFAULT_BOLD\n            setTextColor(Desk.TEXT)\n        }, LinearLayout.LayoutParams(0, -2, 1f))",
    "        val brandBlock = LinearLayout(this).apply {\n            orientation = LinearLayout.VERTICAL\n            addView(TextView(this@MainActivity).apply {\n                text = android.text.SpannableString(\"NQV Trilith ©\").apply { val mark = indexOf(\"©\"); setSpan(android.text.style.RelativeSizeSpan(0.55f), mark, mark + 1, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }\n                textSize = 26f\n                typeface = Typeface.DEFAULT_BOLD\n                setTextColor(Desk.TEXT)\n            })\n            addView(TextView(this@MainActivity).apply {\n                text = \"© Nông Quang Vinh\"\n                textSize = 10f\n                setTextColor(Desk.DIM)\n            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(2f) })\n        }\n        header.addView(brandBlock, LinearLayout.LayoutParams(0, -2, 1f))",
)
old_about = """        updateCard.addView(TextView(this).apply {
            text = "NQV Trilith © ${AppUpdates.version(this@MainActivity)}"
            textSize = 15f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Desk.TEXT)
        })"""
new_about = old_about + """
        updateCard.addView(TextView(this).apply {
            text = "© Nông Quang Vinh"
            textSize = 11f
            setTextColor(Desk.DIM)
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4f) })"""
replace_once("app/src/main/java/dev/kryvanta/trilith/MainActivity.kt", old_about, new_about)
replace_once("app/src/main/java/dev/kryvanta/trilith/MainActivity.kt", "text = \"NQV Trilith © ${AppUpdates.version(this@MainActivity)}\"", "text = android.text.SpannableString(\"NQV Trilith © ${AppUpdates.version(this@MainActivity)}\").apply { val mark = indexOf(\"©\"); setSpan(android.text.style.RelativeSizeSpan(0.60f), mark, mark + 1, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }")

# Translate all app-authored interface, status, dialog, notification and error strings.
# Missing optional entries are reported rather than silently assumed to be translated.
def translate_file(relative_path: str, translations: dict[str, str]) -> None:
    path = root / relative_path
    source = path.read_text(encoding="utf-8")
    applied = 0
    for old, new in translations.items():
        if old in source:
            source = source.replace(old, new)
            applied += 1
    path.write_text(source, encoding="utf-8")
    print(f"Vietnamese strings: {relative_path}: {applied}/{len(translations)} entries applied")

main = "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt"
session = "app/src/main/java/dev/kryvanta/trilith/SessionOverlay.kt"
config = "app/src/main/java/dev/kryvanta/trilith/MacConfig.kt"
installer = "app/src/main/java/dev/kryvanta/trilith/MacInstaller.kt"
updates = "app/src/main/java/dev/kryvanta/trilith/AppUpdates.kt"
service = "app/src/main/java/dev/kryvanta/trilith/MacService.kt"

translate_file(main, {
    '"Configure VM"': '"Cấu hình máy ảo"',
    '"Unavailable"': '"Không khả dụng"',
    '"CPUs"': '"CPU"',
    '"Disk"': '"Ổ đĩa"',
    '"Guest OS"': '"Hệ điều hành khách"',
    '"Network"': '"Mạng"',
    '"Last run"': '"Lần chạy gần nhất"',
    '"Machines"': '"Máy Mac"',
    '"Get OS"': '"Tải macOS"',
    '"Config"': '"Cấu hình"',
    '"Memory"': '"Bộ nhớ RAM"',
    '"Number of virtual ARM64 cores given to macOS."': '"Số lõi CPU ARM64 ảo cấp cho macOS."',
    '"Display"': '"Màn hình"',
    '"Screen resolution"': '"Độ phân giải màn hình"',
    '"1280×800 renders fewer pixels for noticeably smoother responsiveness on mobile."': '"Độ phân giải 1280×800 giảm số điểm ảnh, giúp thao tác trên điện thoại mượt hơn."',
    '"Refresh rate"': '"Tần số làm mới"',
    '"Target vblank cadence reported to macOS WindowServer (applies on next boot)."': '"Nhịp vblank báo cho WindowServer của macOS (áp dụng sau khi khởi động lại)."',
    '"macOS virtual sound card"': '"Card âm thanh ảo cho macOS"',
    '"On"': '"Bật"',
    '"Off"': '"Tắt"',
    '"Pause Mac in background"': '"Tạm dừng Mac khi chạy nền"',
    '"Pauses virtual CPUs 3 s after leaving Trilith to save battery and RAM, and resumes on return."': '"Tự tạm dừng CPU ảo sau 3 giây khi rời ứng dụng để tiết kiệm pin và RAM; tự tiếp tục khi quay lại."',
    '"Engine & Shaders"': '"Bộ máy ảo & Shader"',
    '"GPU: CPU fallback ($vkDesc)"': '"GPU: dùng CPU thay thế ($vkDesc)"',
    '"Shader compiler: On-device Metal → SPIR-V ($shaders cached)"': '"Trình biên dịch Shader: Metal → SPIR-V trên thiết bị ($shaders mục đã lưu đệm)"',
    '"Vulkan shader cache: $shaders translated libraries"': '"Bộ đệm Shader Vulkan: $shaders thư viện đã chuyển đổi"',
    '"Run Engine Self-Test"': '"Chạy tự kiểm tra bộ máy ảo"',
    '"Updates"': '"Giới thiệu & cập nhật"',
    '"NQV Trilith © ${AppUpdates.version(this@MainActivity)}"': '"NQV Trilith © ${AppUpdates.version(this@MainActivity)}"',
    '"Update to ${r.version}"': '"Cập nhật lên ${r.version}"',
    '"Check for updates"': '"Kiểm tra bản cập nhật"',
    '"Check automatically"': '"Tự động kiểm tra"',
    '"Installing"': '"Đang cài đặt"',
    '"Step ${installer.installStep}: $pct%"': '"Bước ${installer.installStep}: $pct%"',
    '"Cancel"': '"Hủy"',
    '"Done"': '"Xong"',
    '"Downloaded · ${installer.formatGb(rel.bytes)}"': '"Đã tải · ${installer.formatGb(rel.bytes)}"',
    '"Partial download · ${installer.formatGb(part)} of ${installer.formatGb(rel.bytes)}"': '"Đã tải một phần · ${installer.formatGb(part)} / ${installer.formatGb(rel.bytes)}"',
    '"${installer.formatGb(rel.bytes)} download"': '"Tệp tải xuống ${installer.formatGb(rel.bytes)}"',
    '"Delete"': '"Xóa"',
    '"New Mac"': '"Tạo Mac mới"',
    '"Mac name"': '"Tên Mac"',
    '"Delete download after install"': '"Xóa IPSW sau khi cài đặt"',
    '"Install macOS"': '"Cài đặt macOS"',
    '"Stop the running Mac first to install a new Mac."': '"Hãy tắt máy Mac đang chạy trước khi tạo máy mới."',
    '"Needs about ${installer.formatGb(needed)} free (${installer.formatGb(avail)} available). Keep Trilith open on charger."': '"Cần khoảng ${installer.formatGb(needed)} dung lượng trống (${installer.formatGb(avail)} hiện có). Hãy giữ NQV Trilith mở và cắm sạc."',
    '"NO DISK"': '"CHƯA CÓ Ổ ĐĨA"',
    '"RUNNING"': '"ĐANG CHẠY"',
    '"PAUSED"': '"TẠM DỪNG"',
    '"VULKAN READY"': '"VULKAN SẴN SÀNG"',
    '"VULKAN · NO SHADERS"': '"VULKAN · CHƯA CÓ SHADER"',
    '"CPU ONLY"': '"CHỈ DÙNG CPU"',
    '"Ethernet (en0)"': '"Ethernet (en0)"',
    '"Open Display"': '"Mở màn hình"',
    '"Resume macOS"': '"Tiếp tục macOS"',
    '"Starting…"': '"Đang khởi động…"',
    '"Launch macOS"': '"Khởi chạy macOS"',
    '"No disk.img at ${macConfig.dir.path}"': '"Không tìm thấy disk.img tại ${macConfig.dir.path}"',
    '"${ramCheck.summary}. ${ramCheck.detail} Tap to adjust memory."': '"${ramCheck.summary}. ${ramCheck.detail} Chạm để điều chỉnh RAM."',
    '"Workstations"': '"Các máy ảo"',
    '"Running engine self-test…"': '"Đang tự kiểm tra bộ máy ảo…"',
    '"Self-test failed: ${e.message}"': '"Tự kiểm tra thất bại: ${e.message}"',
    '"Booting macOS…"': '"Đang khởi động macOS…"',
    '"One finger"': '"Một ngón tay"',
    '"Move"': '"Di chuyển"',
    '"Tap"': '"Chạm"',
    '"Click"': '"Nhấp"',
    '"Two fingers"': '"Hai ngón tay"',
    '"Scroll"': '"Cuộn"',
    '"Two-finger tap"': '"Chạm bằng hai ngón"',
    '"Right-click"': '"Nhấp chuột phải"',
    '"Trackpad"': '"Bàn di chuột"',
    '"Hide HUD"': '"Ẩn thanh điều khiển"',
    '"Keyboard"': '"Bàn phím"',
    '"Fullscreen"': '"Toàn màn hình"',
    '"Details"': '"Chi tiết"',
    '"Shut down"': '"Tắt máy"',
    '"Resuming Mac..."': '"Đang tiếp tục Mac..."',
    '"Starting Mac…"': '"Đang khởi động Mac…"',
    '"Mac display"': '"Màn hình Mac"',
    '"Mac on ${external?.name}\\nTouch here to control it"': '"Mac trên ${external?.name}\\nChạm vào đây để điều khiển"',
})

translate_file(config, {
    '"Not installed"': '"Chưa cài đặt"',
    '"Never"': '"Chưa từng"',
    '"Today"': '"Hôm nay"',
    '"Yesterday"': '"Hôm qua"',
    '"MMM d"': '"d MMM"',
    '"$osTitle · $ramLabel · ${cpus()} CPUs · ${w}×${h}"': '"$osTitle · $ramLabel · ${cpus()} CPU · ${w}×${h}"',
    '"Low RAM: $guestGb GB Mac on $totalGb phone ($availGb free)"': '"Thiếu RAM: Mac dùng $guestGb GB trên thiết bị $totalGb ($availGb còn trống)"',
    '"High risk of heavy swapping, stalled boot, or Android killing Trilith. Recommended max: $recGb GB."': '"Có nguy cơ dùng bộ nhớ hoán đổi nhiều, khởi động bị treo hoặc Android đóng NQV Trilith. Mức khuyến nghị tối đa: $recGb GB."',
    '"Tight RAM: $guestGb GB Mac on $totalGb phone ($availGb free)"': '"RAM hạn chế: Mac dùng $guestGb GB trên thiết bị $totalGb ($availGb còn trống)"',
    '"May swap heavily during boot or graphics work. Recommended: $recGb GB, or close background apps."': '"Có thể dùng bộ nhớ hoán đổi nhiều khi khởi động hoặc xử lý đồ họa. Khuyến nghị: $recGb GB hoặc đóng ứng dụng chạy nền."',
    '"Device RAM: $totalGb total, $availGb available"': '"RAM thiết bị: tổng $totalGb, còn trống $availGb"',
    '"Memory headroom looks healthy for $guestGb GB."': '"Dung lượng bộ nhớ hiện có phù hợp với cấu hình $guestGb GB."',
})

translate_file(installer, {
    '"Finding the Mac…"': '"Đang tìm Mac…"',
    '"Starting the installer…"': '"Đang khởi chạy trình cài đặt…"',
    '"Writing macOS system image…"': '"Đang ghi ảnh hệ thống macOS…"',
    '"Verifying macOS…"': '"Đang xác minh macOS…"',
    '"Installing firmware…"': '"Đang cài đặt firmware…"',
    '"Installing system files…"': '"Đang cài đặt tệp hệ thống…"',
    '"macOS installed"': '"Đã cài đặt macOS"',
    '"Installing macOS…"': '"Đang cài đặt macOS…"',
    '"Connecting to Apple CDN…"': '"Đang kết nối CDN của Apple…"',
    '"Cancelled."': '"Đã hủy."',
    '"Preparing virtual Mac…"': '"Đang chuẩn bị máy Mac ảo…"',
    '"Could not create auxiliary storage."': '"Không thể tạo bộ nhớ phụ."',
    '"Starting DFU restore…"': '"Đang bắt đầu khôi phục DFU…"',
    '"macOS restore failed."': '"Khôi phục macOS thất bại."',
    '"unknown error"': '"lỗi không xác định"',
    '"Restore cancelled."': '"Đã hủy khôi phục."',
    '"$targetName is ready to boot."': '"$targetName đã sẵn sàng khởi động."',
    '"Installation failed."': '"Cài đặt thất bại."',
    '"Apple CDN returned HTTP $code"': '"Apple CDN trả về mã HTTP $code"',
    '"Downloading ${r.name}…"': '"Đang tải ${r.name}…"',
    '"Connection interrupted, resuming (attempt $attempt)…"': '"Kết nối bị gián đoạn, đang tiếp tục (lần thử $attempt)…"',
    '"Could not save downloaded IPSW."': '"Không thể lưu tệp IPSW đã tải."',
    '"Fetching the boot ROM…"': '"Đang tải boot ROM…"',
    '"The boot ROM download failed (HTTP ${conn.responseCode})."': '"Tải boot ROM thất bại (HTTP ${conn.responseCode})."',
    '"The boot ROM download is incomplete."': '"Tệp boot ROM tải về chưa đầy đủ."',
    '"Could not unpack the boot ROM."': '"Không thể giải nén boot ROM."',
    '"The boot ROM does not match the one the engine expects."': '"Boot ROM không khớp với phiên bản mà bộ máy ảo yêu cầu."',
    '"Could not download the boot ROM: ${e.message}"': '"Không thể tải boot ROM: ${e.message}"',
    '"Recommended: verified on Trilith for Android."': '"Đề xuất: đã được kiểm chứng với NQV Trilith trên Android."',
    '"Smaller download for devices short on storage."': '"Bản tải xuống nhỏ hơn, phù hợp với thiết bị còn ít dung lượng."',
    '"Experimental: slower first-time setup on mobile."': '"Thử nghiệm: lần thiết lập đầu tiên trên điện thoại có thể chậm hơn."',
})

translate_file(session, {
    '"Hide keyboard"': '"Ẩn bàn phím"',
    '"Mac stopped"': '"Mac đã dừng"',
    '"You can start this Mac again or return to Machines."': '"Bạn có thể khởi động lại Mac này hoặc quay về danh sách máy Mac."',
    '"Ended: $reason"': '"Đã kết thúc: $reason"',
    '"Launch macOS"': '"Khởi chạy macOS"',
    '"Close"': '"Đóng"',
    '"macOS is running"': '"macOS đang chạy"',
    '"Booting"': '"Đang khởi động"',
    '"Starting or stopping…"': '"Đang khởi động hoặc tắt…"',
    '"Paused"': '"Tạm dừng"',
    '"Stopped"': '"Đã dừng"',
    '"Details"': '"Chi tiết"',
    '"Status"': '"Trạng thái"',
    '"CPUs"': '"CPU"',
    '"${if (stats.size > 1) stats[1] else config.cpus()} active"': '"${if (stats.size > 1) stats[1] else config.cpus()} đang hoạt động"',
    '"Translated blocks"': '"Khối mã đã biên dịch"',
    '"Ethernet (en0)"': '"Ethernet (en0)"',
    '"${net[0]} TX · ${net[1]} RX · ${net[2]} DNS"': '"${net[0]} TX gửi · ${net[1]} RX nhận · ${net[2]} DNS"',
    '"Display"': '"Màn hình"',
    '"Up"': '"Thời gian chạy"',
    '"${uptimeSec} s"': '"${uptimeSec} giây"',
    '"External display"': '"Màn hình ngoài"',
    '"Session"': '"Phiên chạy"',
    '"macOS uses virtual Ethernet over the Android connection. Pair Bluetooth keyboards and mice in Android to use them in the Mac session."': '"macOS dùng Ethernet ảo qua kết nối Android. Hãy ghép nối bàn phím và chuột Bluetooth trong Android để sử dụng trong phiên Mac."',
    '"Bluetooth settings"': '"Cài đặt Bluetooth"',
    '"Pair a keyboard or mouse with Android."': '"Ghép nối bàn phím hoặc chuột với Android."',
    '"Bluetooth settings are unavailable"': '"Không thể mở cài đặt Bluetooth"',
    '"Paste clipboard into Mac"': '"Dán bảng nhớ tạm vào Mac"',
    '"Types the current Android clipboard text into macOS (US layout)."': '"Gõ văn bản hiện có trong bảng nhớ tạm Android vào macOS (bố cục bàn phím US)."',
    '"Clipboard is empty"': '"Bảng nhớ tạm đang trống"',
    '"Type Lighter macOS command"': '"Chạy lệnh giúp macOS nhẹ hơn"',
    '"Focus Terminal on macOS first; swaps the video wallpaper for a still one and turns off animations and the screen saver. Cuts lag and heat."': '"Trước tiên hãy mở Terminal trong macOS; lệnh này thay hình nền video bằng ảnh tĩnh và tắt hiệu ứng chuyển động cùng trình bảo vệ màn hình. Có thể giảm độ trễ và nhiệt độ."',
    '"Gestures: tap to click · 2-finger tap to right-click · hold to drag · 4-finger tap shows hidden controls · volume keys click."': '"Thao tác: chạm để nhấp · chạm hai ngón để nhấp phải · giữ để kéo · chạm bốn ngón để hiện thanh điều khiển · phím âm lượng dùng để nhấp."',
    '"Done"': '"Xong"',
    '"Shut down Mac?"': '"Tắt Mac?"',
    '"This turns the virtual Mac off at once. Any unsaved work inside macOS will be lost."': '"Thao tác này sẽ tắt máy Mac ảo ngay lập tức. Mọi công việc chưa lưu trong macOS sẽ bị mất."',
    '"Cancel"': '"Hủy"',
    '"Shut Down"': '"Tắt máy"',
    '"Low device memory"': '"Thiết bị thiếu bộ nhớ"',
    '"Tight device memory"': '"Bộ nhớ thiết bị gần cạn"',
    '"Use ${assessment.recommendedMb / 1024} GB & Launch"': '"Dùng ${assessment.recommendedMb / 1024} GB & khởi chạy"',
    '"Launch anyway"': '"Vẫn khởi chạy"',
})

translate_file(updates, {
    '"OK"': '"Đóng"',
    '"Check for updates"': '"Kiểm tra bản cập nhật"',
    '"Send report"': '"Gửi báo cáo"',
    '"Could not reach GitHub. Try again later."': '"Không thể kết nối GitHub. Hãy thử lại sau."',
    '"Trilith ${release.version} is available."': '"Đã có bản NQV Trilith ${release.version}."',
    '"${lastResult} Config → Update."': '"${lastResult} Vào Cấu hình → Cập nhật."',
    '"Trilith $current is the latest version."': '"NQV Trilith $current đang là phiên bản mới nhất."',
    '"Native crash (engine)"': '"Lỗi native (bộ máy ảo)"',
    '"Not responding (ANR)"': '"Ứng dụng không phản hồi (ANR)"',
    '"Closed by Android: low memory"': '"Android đã đóng ứng dụng do thiếu bộ nhớ"',
    '.setTitle("Trilith")': '.setTitle("NQV Trilith")',
    '"Trilith closed unexpectedly last time. Send the report on GitHub so it can be fixed? You can read it before submitting."': '"NQV Trilith đã đóng bất thường ở lần chạy trước. Bạn có muốn gửi báo cáo lên GitHub để nhóm phát triển kiểm tra không? Bạn có thể đọc báo cáo trước khi gửi."',
    '"Copy error"': '"Sao chép lỗi"',
    '"Trilith crash"': '"Lỗi NQV Trilith"',
    '"NQV updates are published from the GitHub Actions workflow."': '"Bản cập nhật NQV được phát hành qua GitHub Actions của dự án."',
    '"**Thiết bị / Device:** $device"': '"**Thiết bị:** $device"',
    '"**Lúc đó đang làm gì? / What were you doing?**"': '"**Bạn đang làm gì khi lỗi xảy ra?**"',
    '"[Crash] Trilith $v"': '"[Lỗi] NQV Trilith $v"',
})

translate_file(service, {
    '"Running Mac"': '"Mac đang chạy"',
    '"Mac paused in background"': '"Mac đã tạm dừng khi chạy nền"',
    '"A Mac is running"': '"Mac đang hoạt động"',
    '"CPUs paused to save battery and RAM. Tap to resume."': '"CPU ảo đã tạm dừng để tiết kiệm pin và RAM. Chạm để tiếp tục."',
    '"Tap to open display"': '"Chạm để mở màn hình"',
})

# Use Vietnamese month names in the Mac activity date label.
replace_once(
    config,
    'SimpleDateFormat("d MMM", Locale.US)',
    'SimpleDateFormat("d MMM", Locale("vi", "VN"))',
)


# Make the phone's explicit Fullscreen control enter real immersive mode.
# The external Presentation already uses Theme_DeviceDefault_NoActionBar_Fullscreen.
main_activity = "app/src/main/java/dev/kryvanta/trilith/MainActivity.kt"
old_bar_block = """    @Suppress("DEPRECATION")
    private fun setBarColors(status: Int, navigation: Int) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.VANILLA_ICE_CREAM) return
        window.statusBarColor = status
        window.navigationBarColor = navigation
    }
"""
new_bar_block = old_bar_block + """
    private var immersiveBarsRequested = false

    /**
     * The explicit Fullscreen control hides status/navigation bars on the phone.
     * Android can temporarily reveal them with an edge swipe, then hides them again.
     */
    private fun setImmersiveSystemBars(hide: Boolean, force: Boolean = false) {
        if (!force && immersiveBarsRequested == hide) return
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val controller = window.insetsController ?: return
            val bars = WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars()
            if (hide) {
                controller.systemBarsBehavior =
                    android.view.WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                controller.hide(bars)
            } else {
                controller.show(bars)
            }
        } else {
            @Suppress("DEPRECATION")
            window.decorView.systemUiVisibility = if (hide) (
                View.SYSTEM_UI_FLAG_FULLSCREEN or
                    View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
                    View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
                    View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                ) else View.SYSTEM_UI_FLAG_VISIBLE
        }
        immersiveBarsRequested = hide
    }
"""
replace_once(main_activity, old_bar_block, new_bar_block)

replace_once(
    main_activity,
    """    private fun switchToScreen(next: Screen) {
        currentScreen = next
""",
    """    private fun switchToScreen(next: Screen) {
        currentScreen = next
        if (next == Screen.HUB) setImmersiveSystemBars(false)
""",
)

replace_once(
    main_activity,
    """        val availW = (rw - insetLeft - insetRight).coerceAtLeast(1)
        val availH = (rh - insetTop - insetBottom).coerceAtLeast(1)
""",
    """        setImmersiveSystemBars(fullscreenZoom && !keyboardOpen)
        val availW = (rw - insetLeft - insetRight).coerceAtLeast(1)
        val availH = (rh - insetTop - insetBottom).coerceAtLeast(1)
""",
)

replace_once(
    main_activity,
    """    override fun onStop() {
        visible = false
""",
    """    override fun onStop() {
        setImmersiveSystemBars(false)
        visible = false
""",
)

replace_once(
    main_activity,
    """    override fun onResume() {
        super.onResume()
        AppUpdates.checkIfDue(this)
    }
""",
    """    override fun onResume() {
        super.onResume()
        setImmersiveSystemBars(
            currentScreen == Screen.SESSION && fullscreenZoom && !keyboardOpen,
            force = true
        )
        AppUpdates.checkIfDue(this)
    }
""",
)


# Explicit Fullscreen uses center-crop scaling to fill the phone viewport; normal workspace fits.
replace_once(
    main_activity,
    """    private fun updateSurfaceChildSize(containerW: Int, containerH: Int, aspect: Float) {
        if (containerW <= 0 || containerH <= 0) return
        val gw = if (guestW > 0) guestW.toFloat() else aspect * 1000f
        val gh = if (guestH > 0) guestH.toFloat() else 1000f
        val scale = min(containerW / gw, containerH / gh)
        val tw = (gw * scale).roundToInt().coerceAtLeast(1)
        val th = (gh * scale).roundToInt().coerceAtLeast(1)
        val lp = screen.layoutParams
        if (lp == null || lp.width != tw || lp.height != th) {
            screen.layoutParams = FrameLayout.LayoutParams(tw, th, Gravity.CENTER)
        }
    }
""",
    """    private fun updateSurfaceChildSize(containerW: Int, containerH: Int, aspect: Float, fill: Boolean) {
        if (containerW <= 0 || containerH <= 0) return
        val gw = if (guestW > 0) guestW.toFloat() else aspect * 1000f
        val gh = if (guestH > 0) guestH.toFloat() else 1000f
        // Fit preserves the whole desktop; explicit Fullscreen fills the phone viewport by
        // center-cropping guest edges instead of leaving black bars.
        val scale = if (fill) maxOf(containerW / gw, containerH / gh)
            else min(containerW / gw, containerH / gh)
        val tw = (gw * scale).roundToInt().coerceAtLeast(1)
        val th = (gh * scale).roundToInt().coerceAtLeast(1)
        val lp = screen.layoutParams
        if (lp == null || lp.width != tw || lp.height != th) {
            screen.layoutParams = FrameLayout.LayoutParams(tw, th, Gravity.CENTER)
        }
    }
""",
)
replace_once(main_activity, "updateSurfaceChildSize(availW, dispH, aspect)", "updateSurfaceChildSize(availW, dispH, aspect, fullscreenZoom)")
replace_once(main_activity, "updateSurfaceChildSize(colW, desiredScreenH, aspect)", "updateSurfaceChildSize(colW, desiredScreenH, aspect, false)")

# Android may suppress the soft IME while a physical keyboard is connected.
replace_once(
    main_activity,
    "            imm.showSoftInput(typing, InputMethodManager.SHOW_IMPLICIT)",
    """            typing.setShowSoftInputOnFocus(true)
            // Force the phone IME even when Vivo's screen-sharing session exposes a hardware keyboard.
            imm.showSoftInput(typing, InputMethodManager.SHOW_FORCED)""",
)
replace_once(
    main_activity,
    'addTool(DeskIcons.Kind.KEYBOARD, "Bàn phím")',
    'addTool(DeskIcons.Kind.KEYBOARD, "Show on-screen keyboard")',
)

# Show persisted VM configuration and active vCPU count in Details, including older Macs.
session = "app/src/main/java/dev/kryvanta/trilith/SessionOverlay.kt"
replace_once(
    session,
    """            "Trạng thái" to phase,
            "CPU" to "${if (stats.size > 1) stats[1] else config.cpus()} đang hoạt động",
            "Khối mã đã biên dịch" to "${if (stats.isNotEmpty()) stats[0] else 0}",""",
    """            "Trạng thái" to phase,
            "CPU yêu cầu" to "${config.cpus()} vCPU",
            "CPU đang hoạt động" to "${if (stats.size > 1) stats[1] else "unknown"}",
            "RAM yêu cầu" to "${config.ramMb()} MB",
            "Khối mã đã biên dịch" to "${if (stats.isNotEmpty()) stats[0] else 0}",""",
)

# Source-level acceptance checks: guest RAM is 6144 MB; restore RAM is a separate DFU-only cap.
config_source = (root / config).read_text(encoding="utf-8")
main_source = (root / main).read_text(encoding="utf-8")
installer_source = (root / installer).read_text(encoding="utf-8")
service_source = (root / service).read_text(encoding="utf-8")
keys_source = (root / "app/src/main/java/dev/kryvanta/trilith/Keys.kt").read_text(encoding="utf-8")
core_source = (root / "app/src/main/java/dev/kryvanta/trilith/TrilithCore.kt").read_text(encoding="utf-8")
presentation_source = (root / "app/src/main/java/dev/kryvanta/trilith/MacPresentation.kt").read_text(encoding="utf-8")
gradle_wrapper_source = (root / "gradle/wrapper/gradle-wrapper.properties").read_text(encoding="utf-8")
checks = {
    "Gradle wrapper matches AGP 8.7 baseline": "gradle-8.9-bin.zip" in gradle_wrapper_source,
    "new-Mac selector default": "private var installRamMb = 6144" in main_source,
    "missing-config RAM fallback": "return 6144" in config_source,
    "new-Mac RAM is saved": 'File(macDir, "ram-mb").writeText("$ramMb\\n")' in installer_source,
    "service RAM fallback": "intent.getIntExtra(EXTRA_RAM, 6144)" in service_source,
    "main title and small © mark": 'android.text.SpannableString("NQV Trilith ©")' in main_source,
    "main and Config/About copyright": main_source.count('text = "© Nông Quang Vinh"') >= 2,
    "localized tab names": all(x in main_source for x in ['"Máy Mac"', '"Tải macOS"', '"Cấu hình"']),
    "localized NO DISK status": '"CHƯA CÓ Ổ ĐĨA"' in main_source,
    "phone immersive bars controller": "private fun setImmersiveSystemBars" in main_source,
    "Fullscreen updates Android system bars": "setImmersiveSystemBars(fullscreenZoom && !keyboardOpen)" in main_source,
    "fullscreen fill/crop rendering": "maxOf(containerW / gw, containerH / gh)" in main_source,
    "soft keyboard forced with hardware keyboard attached": "InputMethodManager.SHOW_FORCED" in main_source,
    "explicit on-screen keyboard control": '"Show on-screen keyboard"' in main_source,
    "VM CPU/RAM visible in Details": '"RAM yêu cầu" to "${config.ramMb()} MB"' in (root / "app/src/main/java/dev/kryvanta/trilith/SessionOverlay.kt").read_text(encoding="utf-8"),
    "external display fullscreen Presentation": "Theme_DeviceDefault_NoActionBar_Fullscreen" in presentation_source,
    "physical Android keyboard reaches Activity": "e.device?.isVirtual == false" in main_source and "Keys.fromEvent(e)" in main_source,
    "hardware keyboard scan-code mapping": "if (e.scanCode in 1..255) return e.scanCode" in keys_source,
    "hardware keyboard reaches native VM key API": "external fun key(code: Int, down: Boolean)" in core_source,
}
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit("NQV source acceptance checks failed: " + ", ".join(failed))
print("NQV source acceptance checks: " + ", ".join(checks.keys()))

print(
    "Applied NQV Trilith profile: 6 guest CPUs, 6144 MB RAM, "
    "1024x640 display, 30 Hz; Vietnamese UI, NQV copyright and device profile applied."
)
