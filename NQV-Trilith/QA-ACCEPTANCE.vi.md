# NQV Trilith — tiêu chí nghiệm thu

Đây là bản thử nghiệm dựa trên Kryvanta/Trilith v0.1.1, hướng tới Vivo X200 Pro 16 GB. **Không được báo “hoàn thành” chỉ vì GitHub Actions báo build thành công.** Build xanh chỉ chứng minh mã nguồn đã biên dịch và các kiểm tra CI đã chạy.

## A. CI bắt buộc trước khi phát hành APK

- [ ] Gradle build thành công; không có fatal error, task failure hoặc lỗi link native.
- [ ] Log build được lưu và rà soát. Các cảnh báo compiler thông thường từ mã upstream (ví dụ sign-compare) phải được liệt kê, phân loại là không nghiêm trọng và không được che giấu. Cảnh báo có nguy cơ bộ nhớ/undefined behavior đã chọn trong quality gate sẽ làm build fail.
- [ ] APK vượt qua `apksigner verify`, `zipalign -c`, `aapt dump badging`; package ID phải là `vn.nongquangvinh.nqvtrilith`, label là `NQV Trilith`.
- [ ] ZIP/APK integrity hợp lệ và có `lib/arm64-v8a/libtrilith.so`, `lib/arm64-v8a/libair2spv.so`.
- [ ] Bản vá áp dụng đúng mặc định cho máy Mac mới: 6 CPU, RAM 6144 MB, 1024×640, 30 Hz.

CI **không thể** chứng minh APK cài/khởi động trên Vivo X200 Pro hoặc GPU/CPU/JIT của máy thật hoạt động đúng. `apksigner`, `zipalign` và `aapt` chỉ xác nhận chữ ký, alignment và cấu trúc package; không thay thế cài đặt thực tế trên thiết bị.

## B. Kiểm thử bắt buộc trên Vivo X200 Pro thật

Trước khi tuyên bố bản phát hành đạt nghiệm thu, cần có bằng chứng từ chính Vivo X200 Pro (Dimensity 9400, RAM 16 GB, OriginOS 5):

- [ ] Cài đặt APK thành công, mở app và vào Settings.
- [ ] CPU instruction self-test đạt, không báo thiếu feature.
- [ ] JIT executable-memory test đạt và engine tự test không crash.
- [ ] GPU probe xác nhận Vulkan 1.3 và `dynamicRendering`; Engine Self-Test không có lỗi Vulkan.
- [ ] Cài máy Mac mới và kiểm tra hồ sơ được lưu đúng 6 CPU / 6144 MB / 1024×640 / 30 Hz.
- [ ] Có thể khởi động macOS và sử dụng đủ lâu để kiểm tra tính ổn định; không crash, ANR, bị Android kill vì thiếu RAM hoặc lỗi đồ họa nghiêm trọng.
- [ ] Nút **Toàn màn hình** trên điện thoại bật immersive: thanh trạng thái/thanh điều hướng ẩn, vuốt cạnh hiện tạm thời; thoát immersive khôi phục thanh hệ thống.
- [ ] Màn hình ngoài được mở bằng Presentation fullscreen, hình macOS không bị thanh hệ thống hoặc cửa sổ khác che.
- [ ] Bàn phím vật lý của Android (kể cả bàn phím laptop chuyển qua tính năng chia sẻ màn hình Vivo và được Android nhận là physical keyboard) gửi được chữ, số, Shift, Backspace, Enter, Tab, Esc, mũi tên và phím bổ trợ vào macOS.
- [ ] Đánh giá nhiệt độ, tốc độ phản hồi và độ mượt trong các tác vụ thực tế. Không hứa “mượt tuyệt đối”; ghi rõ điều kiện test, thời gian test và giới hạn quan sát được.

**Chưa có ảnh/log/kết quả kiểm thử thiết bị thì trạng thái vẫn là “CI build passed — device validation pending”, không phải “hoàn thành”.**

## C. Thành phần macOS

APK không đóng gói sẵn macOS Sequoia hoặc Apple boot ROM. Người dùng mở tab **Tải macOS** để tải IPSW chính thức qua Apple CDN; trình cài đặt dùng gói đó để thực hiện restore và lấy boot ROM cần thiết. Cần mạng ổn định, đủ dung lượng và tuân thủ điều khoản phần mềm của Apple.

## D. Báo cáo nghiệm thu

Báo cáo cuối phải tách riêng:

1. CI/build và log.
2. Kết quả xác minh APK (chữ ký, alignment, package, thư viện, dung lượng, SHA-256).
3. Kết quả CPU/JIT/Vulkan trên Vivo thật.
4. Kết quả khởi động macOS, độ ổn định, nhiệt độ và độ mượt.
5. Kết quả immersive fullscreen và bàn phím vật lý qua Vivo Screen Sharing.
6. Lỗi còn tồn tại hoặc giới hạn đã biết.

Không được suy diễn kết quả phần 3–4 từ kết quả phần 1–2.

## E. Kiểm tra nguồn và cảnh báo build

- [ ] Cảnh báo được phân loại trong [BUILD-WARNINGS.vi.md](BUILD-WARNINGS.vi.md); không tắt hoặc che giấu cảnh báo upstream.
- [ ] Buổi kiểm thử thực tế làm theo [TEST-TONIGHT.vi.md](TEST-TONIGHT.vi.md).
