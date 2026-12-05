# NQV Trilith — phân loại cảnh báo build

Phạm vi rà soát: log GitHub Actions của bản `v0.1.1-nqv.12`, build trên Gradle 9.7.1, Android Gradle Plugin (AGP) 8.7.3 và Kotlin Gradle Plugin 2.0.21. Mục tiêu là phân biệt cảnh báo do NQV/CI gây ra với cảnh báo có sẵn trong mã upstream. Không sửa mã upstream chỉ để làm log sạch.

## 1. Kết quả tổng quan

| Nhóm | Số lần xuất hiện | Nguồn | Xử lý |
|---|---:|---|---|
| `-Wsign-compare` | 10 | `app/src/main/cpp/third_party/lzfse/` của Trilith upstream | Giữ nguyên, ghi nhận và theo dõi |
| Gradle multi-string dependency notation | 2 | Nội bộ AGP 8.7.3, `LintFromMaven.from()` | Không có khai báo dependency NQV tương ứng để sửa |
| Gradle Project object dependency notation | 2 | Nội bộ AGP 8.7.3, `VariantDependenciesBuilder.build()` | Không phải dependency do app NQV khai báo |
| Cảnh báo từ Kotlin/Java do NQV thêm | 0 | Mã NQV | Không có |
| Cảnh báo do script CI NQV gây ra | 0 | `.github/workflows/build-nqv-trilith.yml` | Không có |

CI giữ `--warning-mode all` và báo cáo phân loại. Không tắt warning, không thêm `-Wno-sign-compare`, không lọc bỏ log.

## 2. Mười cảnh báo LZFSE

Tất cả đều thuộc mã vendored upstream tại `app/src/main/cpp/third_party/lzfse/`, không phải mã native do NQV viết.

| Vị trí | Số lần | Biểu thức bị cảnh báo |
|---|---:|---|
| `lzfse_fse.h:564` | 4 | `int i` so sánh với `size_t table_size` |
| `lzvn_decode_base.c:431` | 1 | `size_t D` so sánh với hiệu con trỏ kiểu `ptrdiff_t` |
| `lzfse_decode_base.c:240` | 1 | `size_t i` so sánh với `int32_t M` |
| `lzfse_decode_base.c:256` | 1 | `size_t i` so sánh với `int32_t L` |
| `lzfse_decode_base.c:268` | 1 | `size_t i` so sánh với `ptrdiff_t remaining_bytes` |
| `lzfse_decode_base.c:280` | 1 | `size_t i` so sánh với `int32_t M` |
| `lzfse_decode_base.c:294` | 1 | `size_t i` so sánh với `ptrdiff_t remaining_bytes` |
| **Tổng** | **10** | **6 vị trí mã nguồn** |

Đây là cảnh báo compiler về so sánh signed/unsigned. Trong log hiện có, chúng không làm build thất bại và không xuất hiện fatal error; chúng là cảnh báo mức thấp từ code LZFSE được đóng gói trong upstream. Tuy nhiên, không nên khẳng định rằng mọi phép so sánh signed/unsigned đều an toàn trong mọi đầu vào. Việc đổi kiểu biến hoặc ép kiểu mà không kiểm chứng giới hạn dữ liệu có thể thay đổi hành vi giải mã. Vì vậy NQV không sửa bừa các file third-party. Cách xử lý đúng là giữ nguyên, ghi nhận nguồn và chỉ nhận bản sửa từ upstream hoặc một bản vá có kiểm thử riêng.

## 3. Bốn cảnh báo Gradle

### 3.1 Hai cảnh báo multi-string notation

Thông báo: `Declaring dependencies using multi-string notation has been deprecated`.

Stack trace trỏ tới `com.android.build.gradle.internal.lint.LintFromMaven.from(AndroidLintInputs.kt:2688)`. Đây là code nội bộ của Android Gradle Plugin 8.7.3 khi khởi tạo dependency cho lint. Không phải khai báo `implementation(...)` hoặc `testImplementation(...)` do NQV thêm. `app/build.gradle.kts` upstream tại tag v0.1.1 không có block dependencies do NQV kiểm soát.

### 3.2 Hai cảnh báo Project object notation

Thông báo: `Using a Project object as a dependency notation has been deprecated`.

Stack trace trỏ tới `com.android.build.gradle.internal.dependency.VariantDependenciesBuilder.build(VariantDependenciesBuilder.kt:327)`, cũng nằm trong Android Gradle Plugin. Không phải workflow NQV truyền một đối tượng Project làm dependency.

### 3.3 Quyết định xử lý

CI đang dùng `--warning-mode all` để nhìn thấy đầy đủ cảnh báo. Việc này chỉ làm cảnh báo hiện ra trong log, không tạo ra chúng. NQV không thêm dependency nào gây ra bốn cảnh báo trên, nên không sửa cấu hình dependency giả tạo để lách warning.

Muốn loại bỏ triệt để các cảnh báo nội bộ AGP cần nâng cấp đồng bộ Android Gradle Plugin, Gradle và Kotlin Gradle Plugin. AGP 9 có built-in Kotlin và yêu cầu điều chỉnh cấu hình Kotlin; đây là một đợt nâng cấp build-system riêng, không nên trộn vào bản vá immersive/kiểm thử thiết bị. NQV giữ toolchain upstream hiện tại để tránh gây rủi ro cho bản đang chuẩn bị test trên Vivo.

Tham khảo chính thức:
- [Android Gradle Plugin — built-in Kotlin và nâng cấp AGP 9](https://developer.android.com/build/migrate-to-built-in-kotlin)
- [Bảng tương thích Kotlin Gradle Plugin / Gradle / AGP](https://kotlinlang.org/docs/gradle-configure-project.html)
- [Gradle — các dạng dependency notation đã deprecated](https://docs.gradle.org/current/userguide/dependencies_intermediate.html)

## 4. Quality gate CI

Workflow kiểm tra fatal error, task failure, lỗi resolve dependency và một nhóm cảnh báo C/C++ mức cao. Nó đồng thời in riêng số lượng cảnh báo LZFSE, hai nhóm cảnh báo AGP và cảnh báo compiler chưa phân loại. Cảnh báo upstream đã biết không bị che giấu; cảnh báo mới không thuộc nhóm đã biết cần được rà soát trước khi phát hành.

**Kết luận:** không có warning nào trong nhóm này được xác định là do mã UI NQV hoặc script CI tạo ra. Không sửa LZFSE upstream và không nâng cấp AGP/Kotlin ngoài phạm vi bảo trì an toàn của bản test này.
