# NQV Trilith — bản chẩn đoán cho Vivo X200 Pro

Bản dựng tuỳ biến dựa trên **Kryvanta/Trilith v0.1.1**, hướng tới Vivo X200 Pro (Dimensity 9400, RAM 16 GB, bộ nhớ 512 GB, OriginOS 5).

> **Trạng thái:** bản thử nghiệm dành cho kiểm tra tương thích. Chưa có kết quả kiểm thử thực tế trên Vivo X200 Pro. Việc điện thoại đạt yêu cầu Android/ARM64 không bảo đảm macOS sẽ khởi động ổn định.

## Những thay đổi của NQV

- Đổi tên ứng dụng thành **NQV Trilith** và dùng application ID riêng để không ghi đè APK Trilith gốc.
- Thiết lập mặc định khi tạo máy Mac mới: **2 lõi CPU và 4 GB RAM** nhằm ưu tiên nhiệt độ và độ ổn định trên điện thoại.
- Giữ bài kiểm tra CPU, JIT, Vulkan và bộ tự kiểm tra engine có sẵn từ Trilith.
- Tắt kiểm tra cập nhật tự động của bản gốc để tránh cài nhầm APK của nhà phát triển upstream. Bản NQV được build qua GitHub Actions.
- Giữ nguyên lõi máy ảo, engine ARM64 JIT và backend đồ hoạ Vulkan của dự án gốc.

## Build APK

1. Mở tab **Actions** của repository.
2. Chọn workflow **Build NQV Trilith — Vivo X200 Pro**.
3. Chọn **Run workflow** (hoặc chờ workflow tự chạy sau khi có thay đổi trong thư mục này).
4. Mở lần chạy thành công và tải artifact **NQV-Trilith-APK**.

GitHub Actions tự lấy mã nguồn upstream tại tag `v0.1.1`, tải gói LLVM/SPIR-V ARM64 có kiểm tra SHA-256, áp dụng các thay đổi NQV và biên dịch APK. Không cần Android Studio trên máy tính cá nhân.

## Kiểm tra trên điện thoại

Sau khi cài APK, vào phần **Settings → Engine & Shaders → Run Engine Self-Test**. Ghi lại toàn bộ kết quả, đặc biệt là:

- CPU instruction features
- JIT executable memory
- Vulkan GPU probe / dynamic rendering
- Kết quả engine self-test
- Thông báo lỗi hoặc việc Android tự đóng ứng dụng

Không bỏ qua cảnh báo CPU/JIT và không sửa để ép vượt qua kiểm tra. Nếu CPU thiếu tập lệnh mà macOS cần, máy ảo có thể crash.

## Cấu hình khởi đầu khuyến nghị

- **CPU ảo:** 2 cores.
- **RAM máy Mac:** 4 GB; chỉ tăng khi phần đánh giá RAM của ứng dụng báo còn đủ bộ nhớ khả dụng.
- **Độ phân giải trên điện thoại:** 1280 × 720.
- **Màn hình ngoài:** kết nối trước khi khởi động máy ảo; bắt đầu ở 1920 × 1080 nếu màn hình hỗ trợ.
- Dùng sạc và theo dõi nhiệt độ khi thử nghiệm dài; dừng phiên nếu máy quá nóng hoặc Android báo thiếu bộ nhớ.

Các thiết lập này là cấu hình khởi đầu thận trọng, không phải cam kết về FPS hay hiệu năng macOS.

## Giới hạn và giấy phép

- Trilith là dự án thử nghiệm; upstream ghi nhận đăng nhập macOS có thể chậm và một số nội dung cửa sổ có thể render sai.
- APK không chứa macOS, Apple boot ROM hay tài sản độc quyền của Apple. Người dùng tự chuẩn bị các thành phần cần thiết và phải tuân thủ điều khoản phần mềm của Apple.
- NQV không tuyên bố liên kết hoặc được Apple bảo trợ.
- Trilith được cấp phép theo **AGPL-3.0**. Các sửa đổi NQV nằm trong `NQV-Trilith/patches/patch_upstream.py`; xem giấy phép và mã nguồn gốc tại các liên kết bên dưới.

## Nguồn

- Mã nguồn gốc: https://github.com/Kryvanta/Trilith
- Tag được dùng: https://github.com/Kryvanta/Trilith/tree/v0.1.1
- Giấy phép: https://github.com/Kryvanta/Trilith/blob/v0.1.1/LICENSE
- Gói build LLVM/SPIR-V: GitHub Release `build-deps` của repository gốc

**Bản quyền phần tuỳ biến NQV: Nông Quang Vinh.**
