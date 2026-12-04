# Cicada reel — tự build phiên dịch viên họp

Video dọc 1080×1920, 55,6 giây, kể lại việc tự build [Cicada](https://github.com/wquguru/cicada) (v1.11.0) từ mã nguồn trên Windows, thêm tiếng Việt và thử trong một cuộc họp giả. Mọi con số trong video lấy từ lần chạy thật.

**Xem video:** [`cicada_reel_mitu.mp4`](cicada_reel_mitu.mp4)

**Mã nguồn Cicada đã thêm tiếng Việt:** [mitutransg/cicada · nhánh `vietnamese-hear-translate`](https://github.com/mitutransg/cicada/tree/vietnamese-hear-translate)

## Cách làm

| Bước | Công cụ | File |
|---|---|---|
| Kịch bản 5 phần | — | [`kich_ban.md`](kich_ban.md) |
| Giọng đọc nam, trầm | VoiceStudio (voice design) + Whisper kiểm tra từng câu | [`voice/make_vo.py`](voice/make_vo.py) |
| Nhạc nền tự tổng hợp (không dùng sample) | NumPy, 100 BPM, Am–F–C–G, tự nhỏ khi có lời | [`music/make_bed.py`](music/make_bed.py) |
| Hình, chữ, phụ đề karaoke | HyperFrames (HTML + GSAP) | [`index.tpl.html`](index.tpl.html) → [`film/build.py`](film/build.py) |

## Dựng lại

```bash
py -3.10 voice/make_vo.py            # cần VoiceStudio chạy ở :3900 (đã có sẵn voice/takes + timing.json)
python music/make_bed.py 55.566      # tạo music/bed.wav
cp music/bed.wav film/assets/audio/  # (tạo thư mục nếu chưa có)
cd film && python build.py           # ghép template + thời gian giọng → index.html
npx hyperframes render --output ../cicada_reel_mitu.mp4
```

Font: Playfair Display, Be Vietnam Pro (SIL OFL), Ubuntu Mono (Ubuntu Font Licence).

— Mitu · [Portfolio](https://mitutransg.github.io/portfolio/)
