# 瑞吉豆 / Rijidot 软件需求（公开版）· v0.1 · 2026-12-20

> 面向固件开发贡献者。产品：**46.5 mm 圆形随身记录器**，默认只录音，可切换「录音+照片」「录音+视频」，
> 素材落到用户自己的手机 / 电脑 / NAS，通过 **MCP** 交给用户自己的 Agent。
> 仓库：https://github.com/Rijidot/rijidot （固件 GPL-3.0 / 主机端 MIT / 协议与文档 CC-BY-4.0；硬件图纸不公开）。
> 硬件处于 EVT 阶段，引脚定义待板级验证后补充。

---

## 0. 语言与工具链要求（硬性）

**以 C 为主，使用 ESP-IDF 原生开发（少量 C++ 可接受）；主机端用 Python 3；不含前端。**

| 部分 | 语言 / 工具 | 说明 |
|---|---|---|
| **固件**（`firmware/`，核心） | **C（ESP-IDF，C11）**，允许 **C++17** 配合用 | ESP-IDF 的组件、驱动和例程都以 C 为主；项目用的 `esp_hosted` 与 esp-sr 也是 C |
| 构建 | **ESP-IDF v5.5.1** + CMake（亦可用 PlatformIO + `idf.py`） | 需提交 board json 与分区表 |
| **主机端**（`host/`） | **Python 3.10+，仅标准库** | 已有 `mcp_server.py` 与 `transcribe.py`；whisper.cpp 经 `subprocess` 调用 |
| 网站 | 不涉及 | 前端不在本需求范围内 |
| 通用 | Git、能阅读英文 datasheet | 硬性要求 |

**具体技能点**

- ESP-IDF 组件化开发：编写 `components/hal|board|app|service` 与 CMake，不写成单一工程文件
- 驱动经验：**I2S**（数字麦与功放）、**SPI**（HX5325 六色墨水屏）、**SDMMC 4-bit**、**DVP/MIPI-CSI**（OV5460）、I2C（IMU、电量计）
- **esp-hosted**（P4 主机与 C5 协处理器之间走 SDIO）与 BLE 配网
- 会处理 **OTA**（A/B 分区、整片擦除）、看门狗、PSRAM 缓冲分配、H.264 编码（或至少调用 P4 硬编码 API）
- 功耗调试：能读懂电流表或电流波形（验收项）

**加分项（不强求）**：写过 ESP32 相机（esp32-camera）；用过 esp-sr、AEC、VAD；做过墨水屏驱动；熟悉 PlatformIO board 定义。

> 业务代码用 C 编写，不使用 Arduino 框架：Arduino 会丢失 HAL 分层，也与 esp-hosted、esp-sr 的官方例程不一致。

---

## 1. 硬件平台（目标规格，以 EVT 为准）

| 项 | 型号 / 规格 |
|---|---|
| 主控 | ESP32-P4（板载 PSRAM）+ 32MB flash（A/B 双 app 分区） |
| 无线 | ESP32-C5 模块（8MB flash）走 SDIO 接 P4，`esp-hosted`；EN + RESET 由 P4 控制（默认断电） |
| 存储 | TF 卡（microSD，SDMMC 4-bit，只放数据）+ 32MB flash（系统 + OTA） |
| 相机 | OV5460 2MP，MIPI-CSI，I2C 控制；供电由 P4 控（load switch，默认断电） |
| 麦克风 | 2 路数字麦（I2S/PDM，ES7210 或同等），48kHz/24-bit；供电由 P4 控（红开关拨停 = 真断电） |
| 声音输出 | I2S 功放（如 MAX98357A）+ 喇叭（PH1.25） |
| 屏 | HX5325 六色墨水屏 206×240，1.18"，4bit（一帧 24,720 字节），底部平边 0.913R |
| IMU | ICM-42670（I2C），中断唤醒 |
| 电源 | 3.7V 584mAh + BQ25123（充电+电源路径，NTC 接 TS）+ 电量计（I2C） |
| 接口 | USB-C（充电 + 烧录调试 + 连电脑）；4 触点底座 VBUS/GND/D+/D−（充电 + USB 同步）；测试点 |
| 按键 | 红色录音开关（开/关）+ 2 个按键 + BOOT/EN；板载 LED |
| 不挂 NAND | 系统 + OTA 全在 32MB flash |

---

## 2. 软件架构（按此分层，换板只换 board）

```
firmware/
├── main/                 app_main、启动顺序、模式状态机、OTA
└── components/
    ├── hal/              只放接口：display / storage / camera / audio_in / audio_out / power / input
    ├── board/            板级：引脚、屏型号、相机、麦、IMU、电源轨（相机/麦/C5 的 EN）
    ├── app/              模式机、屏页、录音机、拍照/录像、同步客户端
    └── service/          BLE 配网、Wi-Fi(AP+STA)、上传/断点续传/校验、HA 推送、低电守护
firmware/coprocessor-c5/  C5 侧 esp-hosted slave（Wi-Fi + BLE）
host/                     主机端（Python）：mcp_server.py、transcribe.py …
```
**规矩**：业务代码不直接碰寄存器；HAL 之外的层不认识引脚号。ESP-IDF **v5.5.1**。

---

## 3. 功能需求

### F1 录音（核心，默认模式）
- 48kHz / 24-bit，单声道（两路麦克风可做 AEC，最终输出一路），WAV，**10 分钟切段**（WAV 头定期回填）
- 文件名 `YYYYMMDD_HHMMSS.wav`，存 TF 卡当天目录 `YYYYMMDD/`
- **红色开关拨到「录」= 开始录**；拨到「停」= 停止 + **切断麦克风供电**（不是软件静音）
- App 的「开始/停止」与红开关等效
- 录音不因拍照/录像/传文件而中断
- 看门狗：不写卡超时要恢复；TF 拔出要检测

### F2 三种模式（在手机上选，点「开始」按它跑）
| 模式 | 值 | 行为 | 相机 |
|---|---|---|---|
| **1 录音**（出厂默认） | `audio` | 只录音 | **断电** |
| **2 录音 + 照片** | `audio_photo` | 录音 + 按 `photo_per_hour` 自动抓拍（2/6/12 张/小时）+ 按键补拍 | 抓拍时上电 |
| **3 录音 + 视频** | `audio_video` | 录音 + 1080p H.264 短片（**默认 10s/段**） | 片段时上电 |
- 模式存 NVS，断电保持；运行中切模式：先停再按新模式起
- 任何模式都不断录音

### F3 拍照
- OV5460 2MP JPEG → TF 卡；连拍 3 帧选最锐（清晰度评分 + IMU 姿态）；按键手动补拍
- 抓拍时**短提示音**（可静音）+ LED 闪；平时相机不上电

### F4 录像（模式 3）
- 1080p、24–30fps、**H.264 硬编码**（P4），片段 10s（可配），≈2Mbps

### F5 屏幕 UI（六色 206×240）
- 字体 **Fusion Pixel 12px**，尺寸只用 12 / 24 / 48
- 页：`ice`（应急卡）/ `recap`（今日回顾）/ `morning`（早晨）/ `status`（三行状态）/ `ha_status` / 同步进度
- 状态行常显：`● REC` / `MUTED`，模式 2/3 时显示相机在工作的标志
- **一屏一件事；一天最多刷 3 次**（传输时可刷新进度，例外）
- 低电（<15%）自动切 ICE 卡

### F6 输入 / 指示
- 红色开关：录音开/关（硬件级）
- 2 键：开始/停止、补拍（长按可定义）
- LED：在录 / 相机工作 / 充电

### F7 无线与配网（见第 4 节传输）
- **BLE**：配对、**下发 Wi-Fi 凭据**、开始/停止、电量、状态、小指令、断网兜底小消息
- **Wi-Fi**：**AP + STA 都要支持**（设备入手机热点/家里路由，或设备自开 AP 让手机连）
- 用户无需感知热点还是家里网——自动拉起

### F8 同步（设备侧客户端 + 协议）
- 分块上传（建议 64KB 块）、**断点续传**、**SHA256 校验**、失败重试
- 传完由主机 ack 后才删卡（保留 N 天可配置）
- 手机 / 电脑 / NAS 三个落点（WorkBuddy 云模式或本地）

### F9 电源与唤醒
- 电量计 I2C 读 %（误差 <±5%）；充电状态；充电 LED
- 低电策略：<15% 切 ICE、<5% 关相机/关 C5、安全关机
- 唤醒源：IMU 中断、**RTC timer（定时同步/低电检查）**、按键、VBUS 插入（底座在位）
- **C5 默认断电**（P4 控 EN），只在需要收发时上电；记录唤起到连上的时间（目标 <300ms，待实测）
- 相机/麦/喇叭电源都由 P4 控（power HAL 统一管）

### F10 OTA
- A/B 双 app 分区（各 ≤6–8MB）；**整片 erase 再写**；保留 NVS 里的模式/配置
- C5 固件随主机 OTA 一起升级（esp-hosted 版本要匹配）
- 升级失败要能回滚/进 recovery

### F11 设备 HTTP API（手机 `/device` 页已在调用，**接口名不能改**）
| 接口 | 方法 | 说明 |
|---|---|---|
| `/state` | GET | 返回 `mode`、`photoPerHour`、`rec`、`photos`、`audios`、`battPct` |
| `/config?mode=audio\|audio_photo\|audio_video` | POST | 选模式（NVS 保存） |
| `/config?photo_per_hour=2\|6\|12` | POST | 模式 2 抓拍频率 |
| `/rec/start` · `/rec/stop` | POST | 按当前模式开始 / 全部停止（含视频收尾封包） |
| `/capture` | GET | 手动补拍一张（模式 2） |

### F12 Home Assistant（服务层）
- 局域网页 webhook：`POST /ha {"title","text","level"}` 推红字提醒；`{"title","lines":[…]}` 推三行状态
- 设备离线时进队列、上线补推（主机侧已有 `ha_hook.py` 逻辑，固件侧给接收端）

### F13 主机端（Python，已有原型，可改）
- `host/mcp_server.py`（stdio MCP，4 个工具）：`rijidot_search` / `rijidot_day` / `rijidot_todos` / `rijidot_screen`
- `host/transcribe.py`：whisper.cpp 本地转写 → `transcript.json`
- 数据目录 `~/rijidot-data/YYYYMMDD/`（wav / jpg / mp4 / transcript.json / summary.md）
- 待补：接收端分块上传 + 校验；日记/纪要生成

---

## 4. 传输架构（硬性）
```
BLE 牵线（配对 / 配网 / 控制 / 状态 / 短消息）
   ↓ 下发 Wi-Fi 凭据
Wi-Fi 搬货（手机热点 or 家里路由 or 设备自开 AP）→ 分块 + 断点续传 + SHA256
   ↓
4 触点 USB 底座兜底（VBUS/GND/D+/D−）→ 充电 + 高速归档（USB HS）
```
- **禁止**用 BLE 传整场录音（48k/24bit ≈ 518MB/小时，BLE 搬不动）
- 短句/语音问答（V2）可走 BLE

---

## 5. 非功能要求与已知问题

| 事项 | 要求 |
|---|---|
| 主循环 | **loop 里禁止阻塞 IO**；长任务先回 HTTP 响应再干；大文件读用 32KB 块 |
| HTTP | `HTTPClient POST` 全 `-3` 错误时改手写 `WiFiClient` |
| OTA | 双 app 分区 + 整片 erase |
| 测试 | 写设备前**备份用户数据**；测试文件统一 `test_*` 前缀 |
| 内存 | 跑 H.264 时注意 PSRAM 分配；JPEG/帧缓冲都在 PSRAM |
| 字库 | Fusion12 只上子集（常用 3500 字），省 flash |
| 稳定性 | 看门狗、掉电不坏文件（WAV/mp4 封包）、TF 拔出处理 |
| 功耗 | 目标是"纯录音设备水平"（C5/相机/麦断电后的待机要实测） |

---

## 6. 验收（EVT 必须全过）
- [ ] 模式 1 跑 24h：**相机轨无上电**（看电流波形）；只出 wav 不出 jpg/mp4
- [ ] 红开关拨停：**麦供电实测 0**；屏变 MUTED
- [ ] 模式 2：按 2/6/12 张/小时出 jpg；按键补拍；不打断录音
- [ ] 模式 3：出可播放 mp4 + 同时有 wav；停止后 mp4 完整
- [ ] 断电重启后模式/配置保持
- [ ] 同步：断点续传 + 校验通过；同步成功率 ≥95%（连续 50 次）
- [ ] 底座 4 触点：充电 + USB HS 能跑（实测速度）
- [ ] IMU 中断唤醒；RTC timer 唤醒
- [ ] 电量误差 <±5%
- [ ] 24h 待机电流 = 纯录音设备水平

---

## 7. 交付物与里程碑
1. `firmware/` 可编译（以 ESP-IDF v5.5.1 + CMake 为主，PlatformIO 可选；交 board json 和分区表）
2. 三个 example：点屏 / 拍照 / 录 10s → 发主机
3. EVT 五项：录音→TF / Wi-Fi 同步 / 转写出字 / 六色屏页 / 底座同步
4. 文档：引脚表、HTTP API、OTA 说明、功耗实测数据

**当前可先行开展的工作（无需 EVT 板）**：把 `hal/` 接口定下来、把 `app/` 的模式机和屏页写出来（屏、页渲染、录音分段可以先在开发板上跑）；主机端补齐接收端。

## 8. 不要做的
- ❌ 设备端跑 LLM / ASR 大模型（ASR 走主机）
- ❌ 相机常开、默认拍照
- ❌ 依赖厂商云服务（本项目不运营云，无账号体系）
- ❌ 用 BLE 传大文件
- ❌ 隐蔽录音相关功能（屏上必须有 REC/MUTED 状态）
