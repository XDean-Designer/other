# RTA 双端包体二次瘦身分析报告（含落地进度）

- **分支**：`feature/RTA_5.0.12_app_size_slim2`（Android / iOS）
- **分析日期**：2026-08-06
- **落地日期**：2026-08-07
- **样本（改前）**：
  - Android Debug APK 283MB；iOS AdHoc IPA 200MB / App 268MB（Assets.car 148MB）

---

## 已落地改动（本分支）

### Android（`rtaandroid`）

| 项 | 状态 | 说明 |
| --- | --- | --- |
| `res` 大图 → WebP | 已做 | 约 **272** 个 `src/main/res` PNG 转 WebP（跳过 `.9.png`）；超大图按密度降采样 |
| `.9.png` / SDK 大图 PNG 优化 | 已做 | 邀请海报九宫格等约 **−2MB** |
| mipmap/drawable 重复 | 已做 | 删 `icon_publish_detail_default` drawable；`icon_image_menu` 改 `@mipmap` |
| PK 序列帧 / launch | 已做 | `pkimages` PNG 优化（Lottie 保持 `.png`）；launch 城堡图约 **−1.2MB** |
| 启动/PK 视频 | 已做 | `bg_pk1` / `video_splash_launch`：约 4.9→3.3MB、4.5→2.5MB（备份在 `docs/local/slim2-video-backup-*`） |
| Release R8 + 资源收缩 | 已做 | `minifyEnabled true` + `shrinkResources true` |
| Release 仅 arm64 | 已做 | `ndk.abiFilters "arm64-v8a"`（debug 仍双 ABI） |
| 字体子集 | 未做 | 本机无 fonttools；`aili` 8MB / `dingtalk` 2MB 仍保留 |

脚本：`scripts/slim2_compress_res.py`

### iOS（`rta`）

| 项 | 状态 | 说明 |
| --- | --- | --- |
| Assets.xcassets | 已做 | **122MB → ~81MB（文件合计约 62MB）**；不透明大图转 JPEG + PNG 优化；`broken=0` |
| 相同 1x/2x 去重 | 已做 | 字节相同的冗余 scale 已删 |
| PK bundle / 视频 | 已做 | 序列帧 JPEG 再压；视频与 Android 同源压缩 |
| 图片选择器合并 | 未做 | 需业务改造（P2） |

脚本：`scripts/slim2_compress_assets.py`

---

## 预估收益（相对改前样本）

| 端 | 资源侧（已可见） | 配置侧（需打 Release/IPA 复测） |
| --- | --- | --- |
| Android | common `mipmap-xxxhdpi` 源约 **65MB→17MB** 量级；视频约 **−3.6MB**；pk/launch 数 MB | R8 + 去 v7a：额外 **数十 MB**（以 Release APK 为准） |
| iOS | Assets 约 **−40MB**；视频约 **−3.6MB** | 重打 AdHoc 后 Assets.car / IPA 复测 |

---

## 回归清单（必测）

1. **Android Release**：冷启动、ARouter 跳转、支付/微信、FastJSON 接口、图片加载（WebP）、PK 动画、引导页 launch、地图
2. **Android 32 位机**：正式包仅 arm64，旧 32 位设备无法安装（已接受为瘦身策略）
3. **iOS**：首页/邀请/答题庆祝大图、启动视频、PK 动画、Assets 显示无紫图/缺图
4. 对比包体：打 `commonRelease` APK 与最新 AdHoc IPA，更新本表实测数字

---

## 图1 加码（2026-09-04，Android only）

相对 `21b9b71b` 二次瘦身后，本轮在 worktree 对准 `feature/RTA_5.0.12_app_size_slim2` 后继续：

| 项 | 状态 | 说明 |
| --- | --- | --- |
| 密度裁剪 mdpi/hdpi/xhdpi | **已做** | 仅删在 **同类型** xxhdpi/xxxhdpi 已有同名资源的低密副本；约 **2763** 文件 / 源侧 **~9.8MB**；独有低密约 60 文件保留（含 `shadow_left`/`shadow_right`） |
| 剩余大图 WebP | **已做** | 再转约 **54** 个 `res` PNG（min 50KB）；源侧约 **5.4→0.9MB**；开屏 `splash_screen_pic` 等 WebP 不更小则保留 PNG |
| R8 + shrinkResources | 已确认 | `release`：`minifyEnabled true` + `shrinkResources true` |
| 仅 arm64 | **加固** | release `abiFilters` + defaultConfig 改为仅 arm64；`merge*ReleaseNativeLibs` 后再删 v7a/x86（防 AAR 漏入） |
| 百度 Map `.so` | **跳过** | `BaiduMapActivity` 仍在用；室内图等附属 so 不贸然删 |
| 环信 AV | **跳过** | 需产品确认后再拆 AAR 内 AV |
| 非开屏视频外置 | **未做** | `bg_pk1.mp4` 仍包内；开屏 `video_splash_launch.mp4` **必须留包内** |
| 字体子集 | **未做** | 本机无 `fonttools`（`aili` ~8MB / `dingtalk` ~2MB） |

### 验收口径（图1）

| 基线 | 目标 |
| --- | --- |
| 正式 APK **246MB** | 保守 **≤146**（−100）；加强 **≤109** |

### 构建（2026-09-04 实测）

- 命令：JDK17 + `gradle :app:assembleCommonRelease`（需约 `-Xmx8g`，否则 R8 可能把 daemon 打挂）
- 产物：`app/build/outputs/apk/common/release/app-release-5.0.16.apk`
- **正式包体积：118.0MB**（123,696,200 bytes）；APK 内仅 `arm64-v8a`
- 相对图1基线 **246MB**：约 **−128MB** → 已达保守 **≤146**，距加强 **≤109** 约还差 **~9MB**
- 中间曾打出 139MB 包：因 `defaultConfig` 仍含 `armeabi-v7a`，AAR 的 v7a（~44MB 未压缩）漏进正式包；已改为 default 仅 arm64，并在 `merge*ReleaseNativeLibs` 后二次剔除
- 开屏 `video_splash_launch.mp4` 仍在包内
- APK 内构成（未压缩条目）：native ~63MB / res ~64MB / dex ~45MB / assets ~35MB

---

## 保护名单（禁止再压缩）

以下资源**不得**再经 slim 脚本 / 手工有损压缩（已写入 `scripts/slim2_compress_res.py` 的 `PROTECT_*` / `should_skip`，及 Cursor 规则 `app-size-slim-protect-assets.mdc`）：

- Android 开屏/启动/展示：`video_splash_launch.mp4`、`logo.mp4`、`bg_app_splash`、`splash_*`、`icon_launch_bg`、`launch_img`、`assets/launch/**`（含 `bg-castle`）
- 双端 Agent：`icon_image_menu`、`icon_agent_topbg1`、`icon_ai_agent_mascot`、`icon_agent_logo1`
- iOS：`Splash/**`、`launchScreenBgImage`、`video_splash_launch`、`Resource/launch/**`

---

## 后续可选（未做）

- 字体子集（`aili_2_65medium` / `dingtalk_jinbuti`）
- 非开屏视频 / PK 序列帧 / 活动大图 **OSS 外置**（开屏视频与开屏图仍留包内）
- 地图 skybox / 多语言 POI JSON 裁剪
- 合并 HXPHPicker 与 TZImagePicker
- 评估室内地图等百度附属 `.so`（需真机地图回归）

---

## 样本路径（改前对照）

- Android：`app/build/outputs/apk/common/debug/app-debug-5.0.12.apk`
- iOS：`AdhocBuild/rta_adhoc_5.0.12_236_*/ipa/nrta-release.ipa`
- 视频原片备份：`NEW RTA/docs/local/slim2-video-backup-*`
