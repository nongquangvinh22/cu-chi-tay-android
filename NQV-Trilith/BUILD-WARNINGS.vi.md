# NQV Trilith — phân loại cảnh báo build

Phạm vi rà soát: log GitHub Actions của bản `v0.1.1-nqv.12`, build trên Gradle 9.7.1, Android Gradle Plugin (AGP) 8.7.3 và Kotlin Gradle Plugin 2.0.21. Mục tiêu là phân biệt cảnh báo do NQV/CI gây ra với cảnh báo có sẵn trong mã upstream. Không sửa mã upstream chỉ để làm log sạch.

## 1. Kết quả tổng quan

| Nhóm | Số lần xuất hiện | Nguồn | Xử lý |
|---|---:|---|---|
| `-Wsign-compare` | 10 | `app/src/main/cpp/third_party/lzfse/` của Trilith upstream | Giữ nguyên, ghi nhận và theo dõi |
| Gradle multi-string dependency notation | 2 ở log dùng Gradle 9.7.1 | Nội bộ AGP 8.7.3, `LintFromMaven.from()` | Đã căn Gradle wrapper về 8.9; kiểm tra lại ở build mới |
| Gradle Project object dependency notation | 2 ở log dùng Gradle 9.7.1 | Nội bộ AGP 8.7.3, `VariantDependenciesBuilder.build()` | Đã căn Gradle wrapper về 8.9; kiểm tra lại ở build mới |
| Java Bean boolean-property notation | 3 ở log dùng Gradle 9.7.1 | Nội bộ AGP 8.7.3: `crunchPngs`, `useProguard`, `wearAppUnbundled` | Đã căn Gradle wrapper về 8.9; kiểm tra lại ở build mới |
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

## 3. Bảy cảnh báo Gradle đã thấy trong log Gradle 9.7.1

### 3.1 Hai cảnh báo multi-string notation

Thông báo: `Declaring dependencies using multi-string notation has been deprecated`.

Stack trace trỏ tới `com.android.build.gradle.internal.lint.LintFromMaven.from(AndroidLintInputs.kt:2688)`. Đây là code nội bộ của Android Gradle Plugin 8.7.3 khi khởi tạo dependency cho lint. Không phải khai báo `implementation(...)` hoặc `testImplementation(...)` do NQV thêm. `app/build.gradle.kts` upstream tại tag v0.1.1 không có block dependencies do NQV kiểm soát.

### 3.2 Hai cảnh báo Project object notation

Thông báo: `Using a Project object as a dependency notation has been deprecated`.

Stack trace trỏ tới `com.android.build.gradle.internal.dependency.VariantDependenciesBuilder.build(VariantDependenciesBuilder.kt:327)`, cũng nằm trong Android Gradle Plugin. Không phải workflow NQV truyền một đối tượng Project làm dependency.

### 3.3 Ba cảnh báo Java Bean boolean-property

Gradle 9.7.1 cũng báo deprecation cho ba thuộc tính boolean mà AGP 8.7.3 công bố bằng getter dạng `is-`:
- `crunchPngs` trên `BuildType`
- `useProguard` trên `BuildType`
- `wearAppUnbundled` trên `ApplicationVariantImpl`

Stack trace cho thấy các lớp nội bộ `com.android.build.gradle.internal.dsl.BuildType` và `com.android.build.api.variant.impl.ApplicationVariantImpl`; không phải thuộc tính hay dependency do NQV khai báo.

### 3.4 Phần CI do NQV kiểm soát và biện pháp căn chỉnh

Nguồn gốc của cả bảy thông báo là API nội bộ AGP bị Gradle 9.7.1 báo deprecation, không phải dependency do NQV thêm. Tuy vậy, NQV có quyền chọn wrapper Gradle trong CI. AGP 8.7 yêu cầu tối thiểu Gradle 8.9; wrapper upstream v0.1.1 lại trỏ tới Gradle 9.7.1. Đây là điểm lệch phiên bản trong build pipeline cần căn chỉnh.

Bản vá NQV ghi đè URL wrapper của checkout CI sang **Gradle 8.9**, tương ứng baseline AGP 8.7.3. KGP 2.0.21 hỗ trợ Gradle 8.7–8.10 với một ngoại lệ liên quan Kotlin Multiplatform; dự án này không dùng Kotlin Multiplatform nên ngoại lệ `withJava()` ở KMP không áp dụng. Build sau khi căn chỉnh sẽ cho biết các thông báo AGP có biến mất hay không.

- Nếu Gradle 8.9 không còn các warning này, ghi nhận chúng đã được giải quyết bằng căn phiên bản CI.
- Nếu vẫn còn, tiếp tục phân loại chúng là cảnh báo API nội bộ AGP; không giả vờ chúng đã biến mất và không thêm dependency giả tạo.
- Không chuyển sang AGP 9 trong bản vá này: AGP 9 bật built-in Kotlin và yêu cầu chuyển đổi plugin Kotlin, là một đợt migration riêng.

Workflow vẫn giữ `--warning-mode all`; không tắt warning hay lọc log.

Tham khảo chính thức:
- [Android Gradle Plugin — built-in Kotlin và nâng cấp AGP 9](https://developer.android.com/build/migrate-to-built-in-kotlin)
- [Bảng tương thích Kotlin Gradle Plugin / Gradle / AGP](https://kotlinlang.org/docs/gradle-configure-project.html)
- [Gradle — các dạng dependency notation đã deprecated](https://docs.gradle.org/current/userguide/dependencies_intermediate.html)

## 4. Quality gate CI

Workflow kiểm tra fatal error, task failure, lỗi resolve dependency và một nhóm cảnh báo C/C++ mức cao. Nó đồng thời in riêng số lượng cảnh báo LZFSE, hai nhóm cảnh báo AGP và cảnh báo compiler chưa phân loại. Cảnh báo upstream đã biết không bị che giấu; cảnh báo mới không thuộc nhóm đã biết cần được rà soát trước khi phát hành.

## 4. Kết quả xác minh sau khi căn wrapper — GitHub Actions build #24

Bản vá NQV đổi URL Gradle wrapper của checkout CI từ 9.7.1 về **8.9**, là baseline tối thiểu được Android công bố cho AGP 8.7.3. Build #24 (commit `b28586dff5c01598727429244537770405d303ae`) chạy thành công và quality gate in ra:

| Nhóm cảnh báo | Số lượng sau căn chỉnh |
|---|---:|
| LZFSE upstream `-Wsign-compare` | **10** |
| AGP multi-string dependency notation | **0** |
| AGP Project-object dependency notation | **0** |
| AGP Groovy boolean-property notation | **0** |
| Gradle deprecation notices khác | **0** |
| Compiler warning chưa phân loại | **0** |

Log không còn dòng `has been deprecated` từ AGP/Gradle. Có một thông báo `##[notice]` do action `gradle/actions/setup-gradle@v6` phát ra, nhắc rằng Gradle 8.9 không phải phiên bản mới nhất. Đây là advisory từ action, không phải compiler warning, không làm build thất bại và không phải cảnh báo dependency. Giữ Gradle 8.9 ở bản này để khớp với AGP 8.7.3 / KGP 2.0.21 thay vì nâng cấp build-system ngoài phạm vi.

**Kết luận:** đã xử lý được nhóm cảnh báo cấu hình Gradle thuộc pipeline NQV bằng cách căn wrapper tương thích; chỉ còn 10 `-Wsign-compare` từ mã LZFSE upstream. Các file LZFSE vẫn nguyên vẹn, không có suppress flag, và CI không bỏ qua warning.
