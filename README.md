# Mirai Cursors

Mirai Cursors 是一組基於 Mirai 創作之二創滑鼠游標的 Linux 滑鼠游標主題，採用 Xcursor 格式，可用於 KDE Plasma 等支援 Xcursor 的桌面環境。每個主題資料夾都包含 `index.theme` 和 `cursors/`。

**請支持原作者！**[米拉的 Linktree](https://linktr.ee/miraisosad)

## 效果預覽

![](assets/preview.png)

## 主題列表

| 資料夾 | 主題名稱 | 原始項目 |
| --- | --- | --- |
| `Hoshihana_Runana` | Hoshihana Runana | [Google Drive](https://drive.google.com/file/d/1xv_M5UFphPqguT8oz_ejt6lFfpFIPCFW/view) |
| `Lami` | Lami - A Cup of Code and Coffee | [Google Drive](https://drive.google.com/file/d/1olv8dUHuAZTMPkBepP66ZPOxFc92GryF/view) |
| `NTE_Lacrimosa` | NTE - Lacrimosa | [Google Drive](https://drive.google.com/file/d/1LKlROG_XPdGl6BwvaPWqtFZO3GnkWfGn/view) |
| `Onizuka_NatsumiDay` | Onizuka Natsumi (Day) | [Google Drive](https://drive.google.com/file/d/19FHMME8nh-t9xwrNc86LqjdBXoeVxIRT/view) |
| `Onizuka_NatsumiNight` | Onizuka Natsumi (Night) | [Google Drive](https://drive.google.com/file/d/1J1WkHrLXkTOcAnw2xRThS35OsVGkPSG-/view) |
| `Rika_Beo` | Rika Beo | [Google Drive](https://drive.google.com/file/d/1ORIgHJ8lpg4OGqseonWz_mKVCcw7yV88/view) |
| `Rika_Lilith` | Rika Lilith | [Google Drive](https://drive.google.com/file/d/1BKtHPTwop3AH6fLHpSRjpg2r6apsK4GY/view) |
| `Rubinite` | Rubinite | [Google Drive](https://drive.google.com/file/d/1-81LvIUaapgrADoIBQcpwhDW-iXzjDBO/view) |

## 安裝

### 安裝到目前使用者

在專案根目錄執行以下指令，將游標主題複製到使用者的圖示目錄：

```sh
mkdir -p ~/.local/share/icons
cp -r Lami NTE_Lacrimosa Onizuka_NatsumiDay Onizuka_NatsumiNight \
    Hoshihana_Runana Rika_Beo Rika_Lilith Rubinite ~/.local/share/icons/
```

也可以只複製想使用的主題資料夾。若桌面環境只搜尋 `~/.icons`，可改為安裝至該目錄。

部份桌面環境支援「從檔案安裝」。可在 [Releases](https://github.com/Niugnep65535/mirai-cursors/releases) 中選擇想使用的主題之 `.tar.gz` 文件安裝。

### 選擇主題

- **KDE Plasma**：開啟「系統設定 → 顏色與主題 → 游標」，選擇安裝的主題並套用。
- **GNOME**：可使用 GNOME Tweaks 的「外觀 → 游標」選擇主題；若清單尚未更新，重新登入桌面工作階段。

不同桌面環境的設定名稱可能略有不同。

## ANI 轉換工具

`convert_to_xcursor.py` 可將 Windows ANI 動畫游標轉為 KDE/Xcursor 主題。工具只使用 Python 標準函式庫，不需安裝額外套件。輸入的 `install.inf` 必須在 `[Strings]` 區段提供游標角色與檔名，並與對應的 ANI 檔案放在同一目錄。

```sh
python3 convert_to_xcursor.py --inf /path/to/install.inf --output ./dist
```

預設使用目前目錄的 `install.inf`，並將輸出寫入 `dist/`。轉換後會產生主題資料夾及同名 `.tar.gz` 壓縮檔。工具支援包含 BMP/DIB 影格的 ANI/CUR；含 PNG 影格的 CUR 不支援。此儲存庫目前提供的是已轉換好的主題，沒有附上轉檔所需的 ANI 原始檔與 `install.inf`。

轉換工具的環境為 Python 3.14.10（Arch 官方倉庫在 2026/11/29 的版本），不保證更新或更舊的版本可以使用。

## 授權與來源

游標素材與轉換工具採用不同條款。游標素材目前為保留所有權利，僅允許私人下載與安裝；不可修改、散布、重新發布或營利使用。素材相關授權說明及原作者同意紀錄請見 [LICENSE.md](LICENSE.md)。

`convert_to_xcursor.py` 採用 MIT License。使用或散布前請先閱讀 [LICENSE.md](LICENSE.md)，並遵守各自適用的條款。
