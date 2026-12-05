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
- Giao diện tiếng Việt và nhận diện bản quyền **NQV Trilith © — © Nông Quang Vinh**.
- Nút Toàn màn hình trên điện thoại có immersive system bars; cửa sổ Presentation trên màn hình ngoài dùng theme fullscreen.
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

## Kiểm thử trên Vivo X200 Pro

Hướng dẫn chi tiết cho buổi test nằm tại [TEST-TONIGHT.vi.md](TEST-TONIGHT.vi.md). Tóm tắt:

1. Cài APK từ artifact `NQV-Trilith-APK`. Nếu đang dùng bản thử rất cũ có chữ ký khác, **không gỡ app ngay** nếu còn máy Mac/dữ liệu cần giữ; sao lưu trước.
2. Kiểm tra tiêu đề **NQV Trilith ©**, ký hiệu © nhỏ và dòng **© Nông Quang Vinh** trên màn hình chính và mục Cấu hình.
3. Mở **Cấu hình → Bộ máy ảo & Shader → Chạy tự kiểm tra bộ máy ảo**. Ghi lại kết quả CPU, JIT, Vulkan trước khi cài macOS.
4. Vào **Tải macOS**, chọn **macOS Sequoia**, tạo Mac mới. RAM mặc định là 6144 MB; CPU được profile NQV đặt tự động là 6 (màn hình tạo máy hiện không có nút chọn CPU riêng). Xác nhận sau khi tạo: 6 CPU, 6144 MB, 1024×640 và 30 Hz.
5. Tải IPSW Sequoia qua Apple CDN ngay trong app rồi cài đặt. APK không nhúng macOS hoặc boot ROM; trình cài đặt lấy những thành phần cần thiết trong quy trình tải/restore. Tuân thủ điều khoản phần mềm của Apple.
6. Khởi động macOS, bật **Toàn màn hình** trên điện thoại để thử immersive. Vuốt từ cạnh để hiện tạm thanh hệ thống. Kết nối màn hình ngoài và xác nhận Presentation phủ toàn màn hình.
7. Thử bàn phím laptop qua tính năng chia sẻ màn hình Vivo; Android cần nhận nó là bàn phím vật lý. Kiểm tra chữ, số, Shift, Backspace, Enter, Tab, Esc, mũi tên và phím bổ trợ.

Không bỏ qua cảnh báo CPU/JIT/Vulkan. Nếu ứng dụng báo thiếu tập lệnh CPU hoặc Vulkan feature, dừng kiểm thử và lưu ảnh/log. Không có bảo đảm rằng 6 CPU và 6 GB RAM sẽ chạy mượt tuyệt đối; hãy theo dõi nhiệt độ, bộ nhớ trống, crash/ANR và độ phản hồi trong phiên dùng thật.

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


## Tài liệu nghiệm thu

- [Checklist test Vivo X200 Pro buổi tối](TEST-TONIGHT.vi.md)
- [Phân loại cảnh báo build upstream](BUILD-WARNINGS.vi.md)
- [Tiêu chí nghiệm thu thiết bị](QA-ACCEPTANCE.vi.md)

**Bản quyền phần tuỳ biến NQV: Nông Quang Vinh.**
