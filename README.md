# Kindle 中文檔名（Calibre 外掛）

## 用途

Calibre 用 USB 傳書到 Kindle 時，會把檔名轉成拼音。
例如「三體 - 劉慈欣.epub」變成「San Ti - Liu Ci Xin.epub」。
這個外掛讓 Kindle 上的檔名保留中文。
外掛只改檔名的處理方式。書的內容不變。

## 原理

Calibre 的 USB 驅動用 `sanitize_callback()` 決定檔名怎麼清理。
預設做法是轉成 ASCII（拼音）。
Kindle 驅動沒有覆寫這個方法。
外掛在啟動時替 `KINDLE` 類別換掉它，改用 Calibre 的 `sanitize_file_name()`。
這個函式只移除系統不允許的字元，中文會保留。
外掛不改 Calibre 的全域函式。

## 安裝

1. 執行 `build.ps1`，產生 `dist\kindle_unicode_names.zip`。（儲存庫裡已有一份。）
2. 開啟 Calibre。
3. 到「偏好設定」→「外掛程式」。
4. 按「從檔案載入外掛」。
5. 選 `dist\kindle_unicode_names.zip`。
6. 重新啟動 Calibre。

## 驗證

1. 用 USB 接上 Kindle。
2. 傳一本中文書到 Kindle。
3. 在 Kindle 的 `documents` 資料夾，檢查檔名是中文。
4. 在 Calibre 書庫，檢查這本書顯示「在裝置上」。

## 測試

在專案資料夾執行：

```
& 'C:\Program Files\Calibre2\calibre-debug.exe' tests\test_patch.py
```

測試只用暫存資料夾。它不碰 Kindle，也不改 Calibre 設定。

## 停用與移除

- 停用：在「偏好設定」→「外掛程式」選這個外掛，按「停用」。重新啟動後，檔名回到拼音。
- 移除：在同一個畫面按「移除外掛」，再重新啟動 Calibre。

## 限制

- 外掛只影響 Kindle 的 USB 驅動。
- 已在裝置上的書不會改名。
- Kindle 的 FAT32 長檔名支援 Unicode。
  Calibre 作者認為部分裝置有問題，所以預設全部轉成 ASCII。
  這個外掛只套用到 Kindle。
- 檔名含中文時，部分舊型號 Kindle 的顯示或搜尋行為未驗證。
- 外掛依賴 Calibre 9.x 的內部方法。Calibre 改了這個方法，外掛會失效。
  失效時，傳書仍會成功，只是檔名回到拼音。

## 授權

GPL-3.0。見 `LICENSE`。
