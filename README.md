# 晨霧純平（Mist Flat）免費開源圖示包

> 基於 **Xiaomi HyperOS / Vela 官方系統圖示幾何輪廓** 重塑的明亮粉彩純平免費圖示包，適配 Xiaomi Smart Band 10 Pro（`xmb10p`）與 Band 11 / 11 NFC（`xmb11`、`xmb11nfc`），依賴 **Canopus Manager + Corona 模組**。

## 設計理念
- **忠於官方**：全部 36 顆系統啟動器圖示均自 Xiaomi 官方系統圖資提取真實幾何形狀，零憑空猜測重畫。
- **明亮・潔淨・純平・舒暢**：柔亮粉彩純平底盤搭配飽和鮮明品牌色前景，無繁複 3D 球面反光與暗沉陰影，在 AMOLED 黑色手環螢幕上清爽通透。
- **工程化與完全免費開源**：透過 Python（Pillow / NumPy 進行 256 色優化量化）＋ 官方 Rust `corona-core v0.2.5` 產出與原機 `112×112` `LVGL v9 I8 / I8-RLE` 完全相容的 `.crpack`。

## 目錄結構
- `assets/official/`：源自 Xiaomi Vela 官方系統映像之參考輪廓清單
- `src/`：圖示產圖生成器與官方 `corona-core` `.crpack` 打包器（Rust CLI）
- `tests/`：產圖覆蓋率、尺寸、色盤上限與 `.crpack` 包結構自動化測試
- `docs/`：實作規劃、`docs/store/` 商店圖資與驗證紀錄

## 本地測試與建置
```powershell
# 1. 執行測試
uv run --with pillow --with numpy pytest
# 2. 生成全套 112x112 雙機種圖示、Canopus 圖示並打包為 dist/*.crpack
uv run --with pillow --with numpy python src\generate_icons.py
cargo run --manifest-path src\packer\Cargo.toml --release
corona inspect dist\mist_flat-xmb10p.crpack --json
corona inspect dist\mist_flat-xmb11.crpack --json
```
