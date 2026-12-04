# Kịch bản — "Tự build Cicada: phiên dịch họp ngay trên máy mình"

Phong cách như reel Kỷ Nguyên Công Nghệ (FB reel 1103113746092686): dọc 1080×1920, nền đen, màu nhấn cam, tiêu đề chữ có chân, dòng HUD chữ máy (`0X/05 · NHÃN · đồng hồ`), con số lớn đếm lên/xuống, phụ đề karaoke giữa màn hình. Dài khoảng 85–95 giây. Giọng đọc: VoiceStudio (Dinh Toai).

Mọi số liệu lấy từ lần build thật ngày 2026-12-02 (memory `cicada-build-local`).

---

## 01/05 · HOOK — "Phiên dịch viên 90 MB"
- **Hình:** thẻ "CHI PHÍ PHIÊN DỊCH" với dòng phiên dịch viên thuê ngoài gạch đỏ → bung ra file `Cicada.exe` cùng con số lớn **90 MB**.
- **Dòng dưới:** `Mã nguồn mở · wquguru/cicada v1.11.0`
- **Lời:** "Một cuộc họp có người nói tiếng Anh, người nói tiếng Việt. Thay vì thuê phiên dịch, mình tự build một phiên dịch viên từ mã nguồn mở — gói gọn trong một file 90 MB."

## 02/05 · BUILD — "Từ mã nguồn tới file chạy"
- **Hình:** terminal gõ lần lượt:
  `dotnet build Cicada.Tests` → `223 passed` (đếm 0 → 223, màu xanh)
  `dotnet publish -r win-x64` → `Cicada.exe · 90 MB`
- **Thẻ phụ:** `.NET 10 SDK` · `Android APK 18 MB` · `iPhone: cần Mac`
- **Lời:** "Cài .NET 10, chạy bộ test: 223 bài, qua hết. Publish ra một file exe duy nhất cho Windows, thêm một bản APK cho Android. Riêng iPhone thì chịu, phải có máy Mac."

## 03/05 · TIẾNG VIỆT — "Dạy nó nghe tiếng Việt"
- **Hình:** đoạn code nổi lên, dòng mới tô cam:
  `("Tiếng Việt", "vi")` chèn vào danh sách ngôn ngữ trong `Support.cs`
- **Hai mũi tên:** `vi → en ✓` và `en → vi ✓`; giọng đọc `Microsoft An (vi-VN)`.
- **Lời:** "Bản gốc chưa có tiếng Việt. Mình thêm đúng một dòng vào danh sách ngôn ngữ, mượn giọng đọc Microsoft An của Windows. Thử thật: Việt sang Anh đúng, Anh sang Việt cũng đúng."

## 04/05 · HỌP THỬ — "10 trên 10 câu"
- **Hình:** hai sóng âm (Voice 0, Voice 1) chạy song song, từng câu bật dấu ✓; con số lớn đếm **10/10**.
- **Thẻ biên bản:** `Biên bản tiếng Việt · 2 chủ đề · 3 việc cần làm`
- **Lời:** "Dựng một cuộc họp giả: hai giọng tiếng Anh, một giọng tiếng Việt. Kết quả: 10 trên 10 câu đúng, tự tách được hai người nói, và cuối buổi tự viết biên bản tiếng Việt — hai chủ đề, ba việc cần làm."

## 05/05 · LƯU Ý — "Không phải miễn phí hoàn toàn"
- **Hình:** ba thẻ cảnh báo màu cam:
  `Key AI · Ling / OpenRouter (trả theo lượt dùng)`
  `VB-Cable · để người nghe trong Meet nghe được bản dịch`
  `Tự kết thúc khi cúp máy: chỉ Zoom / Teams / Webex`
- **Lời:** "Nhưng đừng tin chữ miễn phí. Bạn vẫn cần key AI, trả tiền theo lượt dùng. Muốn người bên kia nghe được bản dịch, phải cài thêm cáp âm thanh ảo VB-Cable. Và nó chỉ tự kết thúc khi bạn cúp máy Zoom, Teams hoặc Webex — Google Meet thì phải tự bấm dừng."

## OUTRO
- **Hình:** thẻ kênh (logo + tên kênh) — dòng trên: `CICADA · .NET 10 · VI ⇄ EN · 10/10`
- **Lời:** "Theo dõi để xem thêm những công cụ mã nguồn mở chạy được thật."

---

## Cần duyệt
1. Tên kênh / logo dùng ở thẻ outro (Mitu hay tên khác?).
2. Giọng Dinh Toai hay giọng khác.
3. Có giữ phần 05 (lưu ý chi phí) không — nó làm video trung thực hơn nhưng bớt "giật tít" so với bản gốc.
