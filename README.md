# 《幽遊白書》— Yu Yu Hakusho 中文漢化

**幽遊白書**（Yuu Yuu Hakusho，1994，NAMCO / TOSE，Super Famicom）

漫畫《幽遊白書》改編嘅橫版動作 RPG。呢個 repo 提供
**繁體中文 / 简体中文 / 粵語（香港）** 三套中文漢化 IPS 補丁。

> ⚠️ **本 repo 不包含任何 ROM 資料。** 你需要自己擁有正版日版卡帶，
> 再用呢度嘅 IPS 補丁自己打 patch。

---

## 1. 漢化補丁（IPS）

| 語言 | 補丁檔 | 版本 | 大小 | SHA-256 |
|---|---|---|---|---|
| 繁體中文（台港） | `Yu_Yu_Hakusho_ZH-TW_v1.7.ips` | v1.7 | 91,626 B | `de53f5368a24bcc8b9113245a7104ba8cd171ba56d598aebe04c336188f439e3` |
| 简体中文 | `Yu_Yu_Hakusho_ZH-CN_v1.0.ips` | v1.0 | 94,778 B | `8ba4f04acde495f56be0b9e2389b443700dd7558f6c3c6184eacb96dbb330861` |
| 粵語（香港） | `Yu_Yu_Hakusho_ZH-HK_v1.1.ips` | v1.1 | 93,223 B | `6d2785654099822acc2df8a97ce5d963bd3054b8ec9b10f3d2f931f2ba30d512` |

三個補丁都係標準 IPS 格式（`PATCH` … `EOF`），offset 係 **絕對檔案位置**。

| | TW v1.7 | CN v1.0 | HK v1.1 |
|---|---|---|---|
| records | 85（0 條 RLE） | 111（0 條 RLE） | 107（0 條 RLE） |
| 寫入 bytes | 91,193 | 94,215 | 92,680 |
| 最高 offset | `0x400000` | `0x400000` | `0x400000` |

### ⚠️ 一定要由 2 MB 擴容到 4 MB

三隻補丁都會寫入原版 ROM 冇嘅 LoROM bank（`$20` 以上 = 中文字型 blob + 65c816 動態字型引擎），
所以唔可以直接打落原版 cartridge image：

| | |
|---|---|
| 原版 ROM | 2,097,152 B（2 MB，32 banks） |
| **漢化 ROM（輸出）** | **4,194,304 B（4 MB，64 banks）** |
| 字型 + 引擎位置 | file `0x200000–0x23FFFF`（LoROM bank `$20–$23`） |
| 字型點陣圖 | file `0x230000–0x23FFFF`（每語言約 28 KB 非零資料） |

`patches/ips_tool.py` 會自動計最高 offset 再**向上取整到 2 的冪** → 輸出正好 4 MB，唔使手動加 0。

### 打完補丁之後嘅 ROM 校驗

| 語言 | CRC32 | SHA-256 |
|---|---|---|
| TW v1.7 | `2974d781` | `bdf46981a722d22e920038ea7f645314c22d3c4b7cd3cea59c13e29ab58834f3` |
| CN v1.0 | `4e61796a` | `0d2a171f7a0fa2d058381ddec94c7673eddbad099096fa13b25f27e0e5419ff2` |
| HK v1.1 | `fee86ef5` | `a17098c5c7807d41296271cdd885be2912dfeb8e102f93d6727d7cb416cfd150` |

---

## 2. 原版 ROM 校驗（一定要對得上先打補丁）

| | |
|---|---|
| 遊戲 | 幽遊白書（Yuu Yuu Hakusho） |
| 大小 | 2,097,152 bytes (2.00 MB) |
| Mapping | LoROM（map mode `0x30`） |
| Header | file offset `0x7FC0`（CPU `$00:$FFC0`） |
| Title | `YUUYUU HAKUSHO` |
| Reset vector | file `0x7FFC` = `$8000` |
| CRC32 | `ec96d517` |
| MD5 | `7c1b4a78dca0a2cd3acd23b419213601` |
| SHA-1 | `629090e5f085848548dd085de79952249e1fcaec` |
| SHA-256 | `3dd2b90f12cbdc57c8ad82f075a2afde9f5c98ab0dc212d7e2101b605968f311` |

> SHA-256 同 [super-famicom.org](https://superfamicom.org/info/yuu-yuu-hakusho) 官方資料庫一致。

---

## 3. 打補丁方法

### 玩法 A：內附 Python 工具（跨平台）

需要 Python 3（Windows / macOS / Linux 都得）。

```bash
# 先準備好乾淨原版 ROM，放喺同一個資料夾
cp /path/to/original.sfc .

# 套用（Windows 用 py -3，macOS/Linux 用 python3）
python patches/ips_tool.py apply original.sfc patches/Yu_Yu_Hakusho_ZH-TW_v1.7.ips yuyu_hakusho_tw.sfc
```

出嚟嘅 `yuyu_hakusho_tw.sfc` 就係 4 MB 漢化 ROM。
（Windows 用戶可以直接撳 `patches/打補丁.bat`，佢會問你揀語言。）

其他指令：

```bash
python patches/ips_tool.py info  patches/Yu_Yu_Hakusho_ZH-TW_v1.7.ips   # 睇補丁內容
python patches/ips_tool.py verify patches/Yu_Yu_Hakusho_ZH-TW_v1.7.ips   # 檢查格式
```

### 玩法 B：Rom Patcher JS（網頁版 —— 最簡單，唔使裝任何嘢）⭐ 推薦

1. 開 <https://www.romhacking.net/patch/>
2. 撳上方 **「Apply Patch / 執行補丁」** 分頁
3. **ROM 欄**揀你嘅乾淨日版 `.sfc`（2,097,152 bytes，CRC32 `ec96d517`）
4. **Patch 欄**揀下載咗嘅 `.ips`
5. 撳 **「Apply patch / 執行補丁」**，再撳輸出連結下載
6. 完！

> ✅ **本 repo 嘅三隻 IPS 已實測**：用 Rom Patcher.js 官方模組（v20250430）套落原版 ROM，
> 輸出全部自動擴容到 **4,194,304 bytes（4 MB）**，SHA-256 同 `ips_tool.py` 產出**完全一致**。
>
> | 語言 | Rom Patcher.js 輸出 CRC32 | SHA-256 |
> |---|---|---|
> | TW v1.7 | `2974d781` | `bdf46981a722d22e920038ea7f645314c22d3c4b7cd3cea59c13e29ab58834f3` |
> | CN v1.0 | `4e61796a` | `0d2a171f7a0fa2d058381ddec94c7673eddbad099096fa13b25f27e0e5419ff2` |
> | HK v1.1 | `fee86ef5` | `a17098c5c7807d41296271cdd885be2912dfeb8e102f93d6727d7cb416cfd150` |
>
> 下載後可以核對：
> ```bash
> python3 patches/ips_tool.py verify yuyu_hakusho_tw.sfc
> ```
>
> ⚠️ 網頁版 Rom Patcher.js 會自動擴容（輸出 ROM 比原版大係正常嘅）。
> 如果你用緊**舊版** Rom Patcher.js 唔識擴容，輸出會被切走字型區 → 改用 `ips_tool.py` 或 Flips。

### 玩法 C：通用 IPS 工具

任何支援「絕對 offset + 自動擴容」嘅 IPS 工具都得，例如
[Flips](https://github.com/Alcaro/Flips)、[Lunar IPS]、Mednafen、mGBA。

> ⚠️ **注意**：部分舊版 IPS 工具（尤其早期 Rom Patcher.js）**唔支援自動擴容**，
> 會把 4 MB 補丁壓成 1 MB／2 MB 而丟失字型 blob（結果畫面變方格／爆版）。
> 遇到呢個情況請改用玩法 A，或用新版工具。

---

## 4. 檔案結構

```
.
├── README.md
├── LICENSE                        # PolyForm Noncommercial 1.0.0（其他檔案；翻譯作品見 §7）
├── .gitignore
├── patches/
│   ├── Yu_Yu_Hakusho_ZH-TW_v1.7.ips
│   ├── Yu_Yu_Hakusho_ZH-CN_v1.0.ips
│   ├── Yu_Yu_Hakusho_ZH-HK_v1.1.ips
│   ├── ips_tool.py                # apply / info / verify
│   ├── 打補丁.bat                  # Windows 一鍵打補丁
│   └── IPS格式說明.txt
├── tools/
│   └── ips_tool.py                # 同上（tools 副本，方便 command line 用）
└── translation/
    └── CREDIT.txt                 # 翻譯署名
```

---

## 5. 技術說明

- **漢化方案**：ROM patch 路線（唔係 runtime hook）
- **動態字型引擎**：65c816 ASM 引擎寫入 ROM 擴容 bank，由遊戲執行時即時將中文點陣圖
  寫入 SNES VRAM（16×16 中文 = 4 tiles，2bpp planar）
- **字型 blob**：file `0x230000–0x23FFFF`，每語言約 28 KB 點陣資料
- **引擎 code**：file `0x200000–0x21FFFF`
- 三語在原版區（`0x000000–0x1FFFFF`）嘅改動範圍一致（`0x0025DC–0x067F83`），
  改動 bytes：CN 18,305 / HK 18,023 / TW 16,361

---

## 6. 相關連結

- 同系列漢化：
  [幽遊白書 特別編](https://github.com/PSPNDSGBASP/yuyu-hakusho-tokubetsu-hen-zh)、
  [Battle Dodgeball 1](https://github.com/PSPNDSGBASP/battle-dodgeball-zh)、
  [Battle Dodgeball 2](https://github.com/PSPNDSGBASP/battle-dodgeball-ii-zh)、
  [Motteke Oh! Dorobou](https://github.com/PSPNDSGBASP/motteke-oh-dorobou-zh)

---

## 7. 授權 / License

- **翻譯文字、中文字型（glyph）、65c816 動態字型引擎、IPS 補丁及工具**：
  作者 **Ashley Yan**，授權 **CC BY-NC-SA 4.0**
  （<https://creativecommons.org/licenses/by-nc-sa/4.0/>）
  - CC = Creative Commons 授權；BY = 需要署名；NC = 不可商用；SA = 相同方式共享
- **本 repo 內其他檔案**：PolyForm Noncommercial License 1.0.0（見 `LICENSE`）

遊戲本體《幽遊白書》版權屬原版權方（NAMCO / TOSE / 集英社），
本翻譯與其無任何關聯，亦無任何官方認可。

## 8. Credits

- 原作：NAMCO / TOSE — *幽遊白書*(1994, Super Famicom)
- 中文翻譯 / 字型 / 補丁：**Ashley Yan**
- 技術：標準 IPS 補丁格式 + 65c816 動態中文字型引擎
