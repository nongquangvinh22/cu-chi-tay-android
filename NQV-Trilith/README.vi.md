# NQV Trilith — Vivo X200 Pro 16 GB

Bản build tuỳ biến dựa trên **Kryvanta/Trilith v0.1.1**, nhắm tới Vivo X200 Pro (Dimensity 9400, RAM 16 GB, bộ nhớ 512 GB, OriginOS 5).

> **THỬ NGHIỆM:** chưa có kiểm thử chạy macOS thực tế trên Vivo X200 Pro. Build thành công chỉ xác nhận APK được biên dịch và đóng gói, không chứng minh máy ảo sẽ khởi động ổn định.

## Cấu hình được áp dụng ngay trong APK

Bản vá `patches/patch_upstream.py` thay đổi các giá trị mặc định trong mã nguồn upstream trước khi biên dịch:

| Thành phần | Mặc định NQV |
| --- | ---: |
| CPU ảo | **6 lõi** |
| RAM máy Mac | **6144 MB (6 GB)** |
| Kích thước màn hình macOS | **1024 × 640** |
| Nhịp làm mới/vblank guest | **30 Hz** |

Các giá trị này được ghi vào cấu hình khi cài đặt một máy Mac mới. Những fallback trong `MacConfig` và giá trị dự phòng trong `MacService` cũng được đồng bộ. Máy Mac đã tạo trước đó giữ các giá trị được lưu riêng trong thư mục máy ảo; thay đổi mặc định không tự ghi đè cấu hình đã lưu của máy cũ.

**Lưu ý về 30 Hz:** đây là nhịp vblank mà máy Mac ảo báo cho macOS, không phải thay đổi tần số vật lý của màn hình điện thoại. Trilith dùng riêng cấu hình độ phân giải màn hình ngoài khi được kết nối.

**Lưu ý về 6 GB:** RAM chạy máy Mac sau khi khởi động được lưu là 6144 MB. Mã upstream vẫn giới hạn bộ nhớ của công đoạn Apple DFU restore ở tối đa 4096 MB; đây là giới hạn riêng của tiến trình cài đặt/khôi phục, không thay đổi giá trị RAM runtime đã lưu cho máy ảo. Phần đánh giá RAM của Trilith vẫn cảnh báo khi bộ nhớ khả dụng thấp.

## Những gì được giữ nguyên

- Tên ứng dụng **NQV Trilith**.
- Application ID riêng: `vn.nongquangvinh.nqvtrilith`; có thể cài cạnh Trilith gốc.
- Engine máy ảo ARM64 JIT, bộ nhớ ảo và thiết bị Mac ảo của Trilith.
- Bộ kiểm tra tập lệnh CPU, JIT executable memory, Vulkan 1.3/dynamic rendering và Engine Self-Test.
- Backend đồ hoạ Vulkan và thư viện dịch shader Metal → SPIR-V.
- Tự động kiểm tra cập nhật upstream được tắt để app không đề xuất cài APK gốc thay cho bản NQV.

Bản NQV không bỏ qua các kiểm tra CPU/JIT/Vulkan và không ép tiếp tục khi phần cứng không đáp ứng điều kiện.

## Build APK trên GitHub

1. Mở tab **Actions** của repository.
2. Chọn workflow **Build NQV Trilith — Vivo X200 Pro**.
3. Chọn **Run workflow** hoặc push thay đổi trong thư mục dự án.
4. Mở lần chạy mới nhất có kết quả xanh.
5. Tải artifact **NQV-Trilith-APK**. Artifact được cấu hình chỉ chứa APK; workflow cũng xác minh ZIP APK có `lib/arm64-v8a/libtrilith.so` và `lib/arm64-v8a/libair2spv.so`.

GitHub Actions lấy mã nguồn upstream tại tag `v0.1.1`, tải gói LLVM/SPIR-V ARM64, kiểm tra SHA-256 rồi áp dụng bản vá NQV và build. Không cần Android Studio trên PC cá nhân.

## Cài đặt và kiểm thử trên Vivo X200 Pro

1. Tải APK từ artifact `NQV-Trilith-APK` và cài đặt. Nếu Android hỏi, cho phép trình duyệt/Files cài ứng dụng không rõ nguồn gốc.
2. Mở **NQV Trilith**. Trước khi cài một máy Mac mới, kiểm tra màn hình cài đặt đang chọn 6 GB RAM và 6 CPU.
3. Chuẩn bị ảnh khôi phục **macOS Sequoia** (IPSW) tương thích với luồng cài đặt của Trilith và boot ROM Apple được cung cấp/giải nén theo hướng dẫn của dự án. Các thành phần này **không được đóng gói trong APK**; người dùng tự chuẩn bị và cần tuân thủ điều khoản phần mềm của Apple.
4. Cài macOS. Quá trình restore có thể sử dụng tối đa 4 GB RAM cho riêng tiến trình restore; sau khi tạo xong, cấu hình VM được lưu là 6144 MB, 6 CPU, 1024×640 và 30 Hz.
5. Vào **Settings → Engine & Shaders → Run Engine Self-Test**. Ghi lại toàn bộ kết quả CPU features, JIT, Vulkan và self-test trước khi thử khởi động macOS.
6. Khởi động máy Mac. Thử trước trên màn hình điện thoại; chỉ sau đó mới kết nối màn hình ngoài. Theo dõi nhiệt độ, bộ nhớ trống, lỗi engine và Android có tự đóng app hay không.

Không bỏ qua cảnh báo CPU/JIT/Vulkan. Nếu ứng dụng báo thiếu tập lệnh CPU hoặc Vulkan feature, dừng kiểm thử và gửi lại ảnh/log. Không có bảo đảm rằng 6 CPU và 6 GB RAM sẽ chạy mượt hơn; cấu hình cao hơn có thể tăng tải/nhiệt và Android vẫn cần RAM cho hệ thống.

## Giới hạn và giấy phép

- Trilith là dự án thử nghiệm; upstream ghi nhận đăng nhập macOS có thể chậm và một số nội dung cửa sổ có thể render sai.
- Không có macOS, Apple boot ROM hay tài sản độc quyền Apple nào được kèm theo APK.
- NQV không liên kết hoặc được Apple bảo trợ.
- Trilith được cấp phép theo **AGPL-3.0**. Bản vá NQV được công khai tại `NQV-Trilith/patches/patch_upstream.py`; tuân thủ giấy phép khi phân phối bản sửa đổi.

## Nguồn

- Mã nguồn upstream: https://github.com/Kryvanta/Trilith
- Tag upstream: https://github.com/Kryvanta/Trilith/tree/v0.1.1
- Giấy phép upstream: https://github.com/Kryvanta/Trilith/blob/v0.1.1/LICENSE
- GitHub Actions workflow: https://github.com/nongquangvinh22/cu-chi-tay-android/actions/workflows/build-nqv-trilith.yml

**Bản quyền phần tuỳ biến NQV: Nông Quang Vinh.**
