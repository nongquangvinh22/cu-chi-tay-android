# NQV Trilith — checklist test buổi tối trên Vivo X200 Pro

**Thiết bị mục tiêu:** Vivo X200 Pro 16 GB / 512 GB, OriginOS 5, chưa root  
**Bản nền:** `0.1.1-nqv.12`  
**Mục tiêu lượt test:** xác minh giao diện, cấu hình máy mới, Engine Self-Test, cài macOS Sequoia, immersive fullscreen và bàn phím laptop được Android nhận như bàn phím vật lý.

> Đây là checklist kiểm thử thực tế, không phải cam kết trước rằng máy ảo sẽ chạy mượt. CI chỉ xác nhận build/package; CPU/JIT/Vulkan, khả năng cài Sequoia và độ ổn định phải đo trên chính Vivo.

## A. Chuẩn bị và cập nhật app

- [ ] Tải APK từ artifact `NQV-Trilith-APK` của GitHub Actions build mới nhất.
- [ ] Cài đặt/mở app. Bản build #11 tạo signing key ổn định đầu tiên; bản #12 trở đi khôi phục key đó từ GitHub Actions cache.
- [ ] Nếu điện thoại đang cài một APK NQV thử nghiệm cũ hơn build #11, Android có thể báo xung đột chữ ký. **Không gỡ app ngay nếu trong đó đã có máy Mac hoặc dữ liệu cần giữ.** Gỡ ứng dụng có thể xóa vùng dữ liệu riêng của app; cần sao lưu dữ liệu máy ảo trước.
- [ ] Sạc pin, dùng mạng Wi-Fi ổn định và bảo đảm còn đủ dung lượng trống để tải IPSW và tạo ổ đĩa máy Mac.

## B. Kiểm tra thương hiệu và tiếng Việt

- [ ] Ở màn hình chính, thấy tiêu đề **NQV Trilith** với ký hiệu **© nhỏ** bên cạnh.
- [ ] Ngay dưới tiêu đề có dòng **© Nông Quang Vinh**.
- [ ] Mở **Cấu hình** → phần Giới thiệu/Cập nhật, kiểm tra tên và dòng bản quyền.
- [ ] Các tab, nhãn, nút và thông báo hiển thị bằng tiếng Việt. Các tên/thuật ngữ như macOS Sequoia, CPU, RAM, IPSW, Vulkan, JIT và Ethernet được giữ nguyên.

Chụp ảnh màn hình chính và mục Cấu hình để lưu kết quả.

## C. Kiểm tra CPU, JIT và Vulkan

1. Mở **Cấu hình**.
2. Kiểm tra dòng GPU. Trên đường tăng tốc đồ họa mong muốn, trạng thái cần cho biết Vulkan 1.3 và GPU đang được dùng, không phải CPU fallback.
3. Trong mục **Bộ máy ảo & Shader**, nhấn **Chạy tự kiểm tra bộ máy ảo**.
4. Chờ kết quả hoàn tất; chụp ảnh toàn bộ kết quả và ghi lại mọi dòng FAIL, NO, unavailable hoặc lỗi.

- [ ] CPU instruction self-test đạt.
- [ ] JIT/executable-memory test đạt.
- [ ] Vulkan probe đạt và có dynamicRendering.
- [ ] Engine Self-Test kết thúc mà không crash/ANR.

Nếu GPU probe hoặc self-test không đạt, dừng tại đây và lưu kết quả; không cố cài macOS để che khuất lỗi nền tảng.

## D. Tạo Mac mới — xác nhận mặc định

1. Mở tab **Tải macOS**.
2. Trong khu vực **Tạo Mac mới**, kiểm tra RAM mặc định đang chọn **6 GB (6144 MB)**.
3. CPU ảo được đặt tự động thành **6 CPU** trong profile NQV; màn hình tạo máy hiện không có nút chọn CPU riêng. Sau khi tạo, kiểm tra thông tin máy/Config để xác nhận số CPU đã lưu.
4. Xác nhận cấu hình hiển thị mặc định của máy mới là **1024×640, 30 Hz**.
5. Đặt tên máy dễ nhận biết, ví dụ `NQV Sequoia Test`.

- [ ] RAM mặc định 6144 MB.
- [ ] Máy mới có 6 CPU.
- [ ] Màn hình 1024×640, 30 Hz.
- [ ] Máy Mac được tạo thành công và xuất hiện trong danh sách.

Không thay đổi RAM/CPU theo phỏng đoán nếu máy báo thiếu bộ nhớ; chụp thông báo đánh giá RAM trước.

## E. Tải và cài macOS Sequoia

1. Trong danh sách bản macOS, chọn **macOS Sequoia**.
2. Bắt đầu tải IPSW và đợi quá trình tải hoàn tất. Không thoát app, không xóa dữ liệu app trong quá trình cài.
3. Nhấn cài đặt macOS và theo dõi từng giai đoạn. Điện thoại nên được cắm sạc, mạng ổn định.
4. Chờ đến khi trạng thái cài đặt báo hoàn tất và máy Mac mới có ổ đĩa để khởi động.

- [ ] IPSW tải xong, không báo lỗi HTTP/Apple CDN.
- [ ] Quá trình restore/install hoàn tất.
- [ ] Máy mới có Disk và hiện trạng thái sẵn sàng chạy.

APK không nhúng sẵn macOS hay tài sản Apple độc quyền; app lấy bản restore qua Apple CDN và thực hiện quy trình cài đặt. Hãy tuân thủ điều khoản phần mềm của Apple.

## F. Khởi động và kiểm tra fullscreen

### Trên màn hình điện thoại

1. Chọn Mac vừa cài và nhấn khởi chạy macOS.
2. Đợi màn hình macOS xuất hiện và ổn định.
3. Nhấn nút **Toàn màn hình** trên thanh điều khiển.

- [ ] Thanh trạng thái Android và thanh điều hướng ẩn khi bật Toàn màn hình.
- [ ] Vuốt từ mép trên/dưới có thể hiện thanh hệ thống tạm thời; sau đó hệ thống tự ẩn lại.
- [ ] Nhấn nút Toàn màn hình lần nữa để thoát immersive.
- [ ] Xoay dọc/ngang và kiểm tra hình macOS không bị cắt hoặc méo.

### Trên màn hình ngoài USB-C/HDMI/DisplayPort

1. Kết nối màn hình ngoài trước hoặc trong khi Mac đang chạy.
2. Đợi NQV Trilith mở cửa sổ Presentation trên màn hình ngoài.
3. Dùng điện thoại làm bàn điều khiển/trackpad nếu màn hình ngoài đã nhận hình.

- [ ] Hình macOS phủ toàn màn hình ngoài (Presentation dùng theme NoActionBar_Fullscreen).
- [ ] Không bị viền cửa sổ Android che hình.
- [ ] Khi rút/cắm lại màn hình ngoài, hình ảnh được khôi phục hoặc quay về màn hình điện thoại mà không làm app crash.

## G. Kiểm tra bàn phím laptop qua tính năng chia sẻ màn hình Vivo

Đường nhận phím trong mã nguồn hiện tại: Android `KeyEvent` từ thiết bị không phải virtual → `MainActivity.dispatchKeyEvent()` → `Keys.fromEvent()` (ưu tiên Linux scan code) → `TrilithCore.key()` → USB keyboard ảo mà macOS nhìn thấy. Không sửa engine vì đường truyền hiện có đã được thể hiện đầy đủ trong mã.

1. Bật tính năng chia sẻ màn hình/điều khiển Vivo với laptop theo cách anh vẫn sử dụng.
2. Kiểm tra trong Android rằng bàn phím laptop xuất hiện như bàn phím vật lý.
3. Khởi động macOS và chạm vào một ô nhập văn bản trong macOS để đặt con trỏ.
4. Gõ lần lượt các nhóm phím sau:

| Nhóm kiểm tra | Nội dung |
|---|---|
| Chữ | `nqvtest` |
| Chữ hoa | giữ Shift + gõ `NQV` |
| Số/ký tự | `1234567890`, dấu chấm và dấu gạch |
| Điều khiển | Backspace, Enter, Tab, Esc |
| Điều hướng | phím mũi tên trái/phải/lên/xuống |
| Phím bổ trợ | Ctrl, Alt/Option, Meta/Command |
| Giữ phím | giữ một phím chữ trong chốc lát để quan sát auto-repeat của macOS |

- [ ] macOS nhận chữ và số một lần, đúng thứ tự.
- [ ] Shift, Backspace, Enter, Tab, Esc và mũi tên hoạt động.
- [ ] Phím bổ trợ không bị kẹt sau khi nhả.
- [ ] Giữ phím không làm ứng dụng mất phản hồi.
- [ ] Thử trên màn hình ngoài nếu thiết lập màn hình laptop/Vivo đang sử dụng cửa sổ Presentation.

**Lưu ý bố cục:** đường map scan code gửi mã phím Linux trực tiếp; macOS VM đang dùng bố cục US. Ký tự tiếng Việt có dấu/IME tiếng Việt không được bảo đảm bởi đường map scan code này. Để nghiệm thu bàn phím vật lý, trước hết kiểm tra A–Z, số, dấu câu US và các phím điều khiển.

Nếu không nhận phím: xác nhận Mac đang ở trạng thái Running, con trỏ đang ở ô nhập trong macOS, Android thật sự liệt kê laptop keyboard là thiết bị vật lý, rồi thử rời/ghép lại phiên chia sẻ. Ghi rõ phím nào không nhận và chụp/ghi lại trạng thái; không thay đổi native engine khi chưa có log tái hiện.

## H. Độ ổn định trong phiên dùng thử

- [ ] Dùng macOS liên tục tối thiểu 15–20 phút.
- [ ] Thử chuyển giữa cửa sổ, mở menu, nhập văn bản, cuộn và thao tác trackpad.
- [ ] Thử chuyển app ra nền rồi quay lại, kiểm tra resume/pause.
- [ ] Quan sát nhiệt độ, tốc độ phản hồi, lỗi hình ảnh, crash hoặc ANR.
- [ ] Tắt macOS bằng thao tác Shut Down trong app trước khi kết thúc phiên.

## I. Gửi lại kết quả

Khi test xong, gửi lại:
1. Ảnh tiêu đề/bản quyền và màn hình Cấu hình.
2. Ảnh lựa chọn 6144 MB và thông tin Mac mới (6 CPU).
3. Ảnh kết quả Engine Self-Test và GPU Vulkan.
4. Ảnh/video tải IPSW, cài Sequoia và khởi động thành công hoặc thông báo lỗi.
5. Video kiểm tra immersive trên điện thoại/màn hình ngoài.
6. Video nhập văn bản bằng bàn phím laptop qua chia sẻ màn hình Vivo.
7. Mô tả thời gian chạy, nhiệt độ cảm nhận và lỗi/crash/ANR nếu có.

**Chỉ kết luận “đạt trên Vivo X200 Pro” khi có kết quả thực tế của các phần C–H.** Build xanh không thay thế được bài test trên thiết bị.
