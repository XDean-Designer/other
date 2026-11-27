# 剑琅管家（RTA Android）产品能力地图

> **基线**：`jenkins_release` @ `5.0.23`（`VERSION_CODE=500023`，提交 `c629a33b5`）  
> **用途**：产品经理抛需求/假设时，用代码事实做评估的统一真相源  
> **维护**：版本迭代后说「刷新地图」做增量更新；未在代码中核实的条目标为「待核实」

---

## 0. 评估约定

| 项 | 约定 |
|----|------|
| 产品真相分支 | `jenkins_release`（次选 `develop`） |
| 勿用基线 | `master`（仍停在 1.3.0 时代） |
| Debug 默认 API | `https://ndevleague.round-table-union.com/api` |
| Release API | `https://nrta.jiyong.vip/api` |
| LLM/识别 | `*_RECOGNIZE_SERVER_HOST`（ndev / nrta-llm） |
| 宿主 applicationId | **`com.jiyong.rta.next`**（再加 buildType 后缀，如 `.debug`） |
| 对外显示名 | **剑琅联盟**（debug：**剑琅联盟开发版**） |

评估任何需求时：**先核对本地图与相关代码路径**，再给方案；禁止仅凭历史会话记忆下结论。

---

## 1. 产品身份与多端命名

本仓库是 **剑琅管家 Android 客户端**（美业门店经营：开单、客户、业绩、开店、联盟、AI 助手等）。

代码里常见缩写（产品沟通时建议统一）：

| 缩写 | 代码落点 | 产品含义（据代码与 host 注释） |
|------|----------|--------------------------------|
| **RTA** | module `:rta`；路由 `/rta/...`、`/new/...` | App 主体：首页、工作台、订单流水、券、预约、门店管控、IAP、AI 助手等（语境常称「剑琅联盟」） |
| **RTB** | module `:rtb`；路由 `/rtb/...`；侧栏 `MyRtbFragment` | **门店收银经营**：开单结账、快速消费、会员卡、顾客、预约、流水；`rtbServiceVersion` 表示收费版本 |
| **RTS** | module `:rts`；路由 `/rts/...`、`/rose/...`；联盟/商城 | **营销/联盟/商城**：推广联盟（原生 + H5）、玫瑰/一口价、项目商城、门店认领、登录壳等 |
| **RTP** | `rts/.../rtp`、`common/.../rtp`、H5；路由 `/rtp/...` | **店主端 / 自助收银 / 供应商 / 开通收款**（`RtpBossH5Launcher`、`RTP_SUPPLIER_H5` 等） |
| **百搭通** | `AppConfig.channelTypeMenu=2` | Platform 端菜单类型（相对 shop=1 / 新版联盟=3） |
| **UniApp** | `:uniapp`、`:XInstall`（历史名，实为 uniMP SDK） | 小程序/Uni 运行时嵌入 |

**重要**：后端 API **高度集中在** `v2/rts/*` 同一套 league 域名；RTA/RTB/RTS/RTP 主要是 **App 产品面 / 模块 / H5 壳**，不是多套独立 API Host。

---

## 2. 工程模块地图

| 模块 | 职责（产品视角） |
|------|------------------|
| `:app` | 壳工程、打包 flavor/buildType、启动 Application、渠道 |
| `:rta` | **主框架 UI**：`MainActivity`、底栏、首页变体、工作台、客户 Tab、业绩、AI 助手入口、账号/钱包/连锁等大量 C 端页面 |
| `:rts` | **业务与容器**：启动/登录、店铺与员工、联盟/商城、WebView/H5、支付辅助、开店认领、RTP、统计等 |
| `:rtb` | **开单收银域**：订单、水单、会员卡、预约、项目、报表等 |
| `:common` | 网络（`APIService`/`DeepAgentApi`）、公共 bean、工具、引导、部分 RTP 收款 API |
| `:uniapp` / `:XInstall` | Uni 小程序容器 |
| `:sdk:*` | 相机、百度地图、视频、客服 EaseUI、日历、支付宝等 |
| 其它 aar 模块 | 支付宝、百度 LBS、OAID、日志、拼音等基础能力 |

`settings.gradle` 以 include 列表为准；部分 `business:*` / `function:*` 已注释下线。

---

## 3. 构建变体（评估时必须问清「打的是哪包」）

### 3.1 productFlavors

| Flavor | `MY_TYPE` | 已证实产品差异 |
|--------|-----------|----------------|
| `common` | common | 无 token → `NewLoginActivity`；退出也回新登录 |
| `shop` | shop | 无 token / 退出 → `WellComeActivity`（旧欢迎登录流） |

**注意**：flavor **不改** applicationId / 显示名；未见独立业务功能裁剪，差异主要在登录入口。

### 3.2 buildTypes（`app/build.gradle`）

Base id：`com.jiyong.rta.next`

| Type | applicationId 后缀 | 显示名 | 典型用途 |
|------|-------------------|--------|----------|
| debug | `.debug` | 剑琅联盟开发版 | 开发 |
| preview | `.preview` | 剑琅联盟 | 测试 |
| uat | `.uat` | 剑琅联盟 | UAT |
| sim | `.sim` | 剑琅联盟 | 仿真 |
| release | （无后缀） | 剑琅联盟 | 正式 |

环境 host 见 `gradle.properties`（`DEBUG_*` / `PREVIEW_*` / `UAT_*` / `SIM_*` / `RELEASE_*`）。

### 3.3 环境 Host 速查（Release / Debug）

| BuildConfig | Release | Debug |
|-------------|---------|-------|
| `SERVER_HOST` | `https://nrta.jiyong.vip/api` | `https://ndevleague.round-table-union.com/api` |
| `SERVER_HOST_RECOGNIZE` | `https://nrta-llm.jiyong.vip/api` | `https://rta-llm-ndev.round-table-union.com/api` |
| `WEB_JL_MANAGER_HOST` | `https://nrta-web-jlmanager.jiyong.vip` | `https://web-jlmanager-ndev.round-table-union.com` |
| `RTS_EMBED_H5_HOST` | `https://nrta-rts-embed-h5.jiyong.vip` | `https://rts-embed-h5-ndev.round-table-union.com` |
| `RTP_EMBED_H5_HOST` | `https://nrta-rtp-embed-h5.jiyong.vip` | `https://rtp-embed-h5-ndev.round-table-union.com` |
| `RTP_SUPPLIER_H5_HOST` | `https://nrta-rtp-supplier-h5.jiyong.vip` | `https://rtp-supplier-h5-ndev.round-table-union.com` |
| `STATIC_HOST` | `https://nrta-static.jiyong.vip` | `https://static-ndev.round-table-union.com` |

Preview / UAT / SIM 分别对应 `testleague` / `uatleague` / `simleague`（详见 `gradle.properties`）。

**H5 配置坑**：`Rts2AllianceH5Launcher` 注释写 RTS embed，实际有路径拼 **`RTP_EMBED_H5_HOST` + `#/rts3/home`** 的情况，与 `RTS_EMBED_H5_HOST` 并存——评估联盟/首页 embed 时必须点进 launcher 核对。

### 3.4 小程序 / 渠道

- 默认小程序「剑琅美遇」原始 ID：全环境 `gh_1200ce8c2de1`（trial/release 由 `BUILD_TYPE` 区分）
- 魔发小程序：非 release `gh_4e730500661c`；release `gh_130d41748d0c`
- 微信 AppId 按 buildType 不同（见 `sdk/thirdps`）
- 应用市场渠道：`app/channel.txt`（huawei/xiaomi/oppo/vivo/officialsite/tuoke 等）
- UTM：`UTM_CHANNEL_CODE=OFFICAL`（拼写如此）

---

## 4. 启动与主框架

```
LAUNCHER → SplashActivity (rts)
  ├─ token 空 + MY_TYPE=common → NewLoginActivity → MainActivity (rta)
  ├─ token 空 + MY_TYPE=shop   → WellComeActivity → MainActivity
  └─ token 有 → openShopGuide 等 → MainActivity
```

| 步骤 | 类 | 路径 |
|------|----|------|
| 启动 | `SplashActivity` | `rts/.../login/ui/SplashActivity.kt` |
| 新登录 | `NewLoginActivity` | `rts/.../newlogin/view/NewLoginActivity.kt` |
| 旧欢迎登录 | `WellComeActivity` | `rts/.../login/ui/WellComeActivity.kt` |
| 主壳 | `MainActivity` | `rta/.../MainActivity.kt`（ARouter `NEW_HOME_ROUTER_HOME`） |
| 默认首页 | `HomeNewFragment` | `rta/.../home/HomeNewFragment.kt` |

登录成功还可能进开店引导 / `ClaimStoreActivity` 等分支。

### 4.1 底部主导航（当前 menu）

`bottom_nav_menu.xml` + `mobile_navigation.xml`（业绩/工作台已非底栏，仅二级跳转）：

| Nav ID | 文案 | 实际实现 | 产品含义 |
|--------|------|----------|----------|
| `navigation_home` | 首页 | `HomeNewFragment` | 经营首页 |
| `navigation_consumer` | 客户 | `CustomerManagerFragment` | 客户 Tab |
| `navigation_ai_agent` | （仅图标） | `AiAgentFragment` | AI 助手 |
| `navigation_xiaodian` | 小店 | `HomeEmbedH5Fragment` → RTP `#/workbench` | **店主端工作台 H5**（名「小店」） |
| `navigation_huoke` | 获客 | `HomeEmbedH5Fragment` → 联盟 `#/rts3/home` | **推广联盟 H5**（launcher 可能用 `RTP_EMBED_H5_HOST`） |

仍可二级跳转：`PerformanceFragment`（业绩）、`WorkbenchFragment`（工作台）。

其它一级：侧滑抽屉（`sidebar:*` 权限）、消息中心（`rts/.../home/message`）、体验浮球（业态/角色切换）。

---

## 5. 功能域索引（按代码包）

### 5.1 `rta`（主 App 页面域）

| 包 | 能力方向 |
|----|----------|
| `home` | 首页 |
| `consumer` / `consume` | 客户 / 消耗相关 |
| `workbench` / `bench` | 工作台 |
| `performance` / `performan` / `achievement` | 业绩 |
| `order` / `restingorder` / `bill` | 订单 / 挂单 / 账单 |
| `card` / `coupon` | 卡项 / 券 |
| `shop` / `store` / `chainstore` | 店铺 / 门店 / 连锁 |
| `wallet` / `withdrawal` / `paymanage` / `iap` | 钱包 / 提现 / 支付管理 / 内购 |
| `reservationmodule` | 预约 |
| `printer` / `codescanning` | 打印 / 扫码 |
| `magichair` / `skin` | 魔发 / 皮肤检测等垂直能力 |
| `padhousekeep` | Pad 管家 |
| `accountmanage` / `accountsettings` | 账号 |
| `poster` / `publish` / `worksshow` | 物料 / 作品 |
| `nps` / `sms` / `generalcontrol` | NPS / 短信 / 总控类 |

AI 助手文案与交互大量在 `rta` strings + 对应 Fragment（建议问法含：查业绩、看员工、店内项目、会员客户、开单收银）。

### 5.2 `rts`（业务与容器域）

| 包 | 能力方向 |
|----|----------|
| `login` / `newlogin` | 登录注册 |
| `home` | RTS 侧首页片段（含百搭通等变体） |
| `shop` / `shopcenter` / `claimstore` | 店铺资料、装修作品、商城订单、开店认领 |
| `employee` | 员工 |
| `customer` / `coupon` | 客户 / 券 |
| `cash` / `payment` / `bank` | 收银辅助 / 支付 / 银行 |
| `newmall` / `newrts` / `rose` / `pk` | 新商城 / 新 RTS（联盟等）/ 活动玩法 |
| `rtp` | 店主端相关原生页 |
| `web` | **H5 容器**（分享、相册、RTB 支付辅助等） |
| `datastatistics` / `statistics` | 数据统计 |
| `asr` | 语音识别相关 |
| `album` / `camera` / `video` | 媒体 |
| `third` | 入驻/企业信息/财务管理等第三方进件流 |

### 5.3 `rtb`（交易域）

| 包 | 能力方向 |
|----|----------|
| `order` / `bill` / `water` | 订单 / 账单 / 流水水单 |
| `card` / `customers` / `project` | 卡、客、项目 |
| `appointment` | 预约 |
| `turnovers` / `report` | 流水 / 报表 |
| `shop` | 门店交易侧 |

### 5.4 网络层

- 主 API：`common/.../http/APIService.kt`（约 **890+** 注解方法，路径几乎全是 `v2/rts/...`）
- 封装：`HttpManager` / `RxMainHttp`（业务大量走 Rx 封装）
- AI Agent：`common/.../http/DeepAgentApi.kt`（消息、快捷按钮、声纹、OCR、识别会话/票券等）
- 其它独立接口文件：`AllianceApi`、`NewLoginApi`、`ClaimStoreApi`、`RecognizeApi`、`PaymentCollectionApi`、`LogService`/`TraceService`

#### `APIService` 域前缀体量（约数，便于估改动面）

| 前缀 | 约数量 | 产品域 |
|------|--------|--------|
| `v2/rts/base` | ~295 | 登录、店铺、员工、权限、首页、feature-open |
| `v2/rts/trade` | ~137 | 账单/订单利润等 |
| `v2/rts/member` | ~107 | 会员、皮肤检测等 |
| `v2/rts/activity` | ~95 | 活动/玫瑰/一口价等 |
| `v2/rts/operate` | ~59 | 协议、帮助文档、运营配置 |
| `v2/rts/pay` | ~33 | 银行/进件支付 |
| `v2/rts/book`+`booking` | ~60 | 预约 |
| `v2/rts/report` | ~29 | 业绩/流水报表 |
| `v2/rts/assistant` | ~13 | AI 助手配置/开关 |

### 5.5 路由总表

- **ARouter 常量总表**：`common/.../base/router/RouterConfig.kt`（约 400+ path）
- 评估「从哪进」时优先搜此文件，再跟到 Activity/Fragment

### 5.6 开关 / 灰度（非 Firebase 式远程配置）

| 机制 | 证据 | 说明 |
|------|------|------|
| 权限菜单 | `permission/list/V175` | 登录后拉权限，驱动菜单/营销入口 |
| 版本强更 | `upgradingControl` | 勿误用已废弃 V156 路径（后端硬编码 type） |
| RTP 开通 | `feature-open/*/V210` | 开通收款步骤态 |
| AI 助手店级开关 | `assistant/config/switch/V194` | |
| 联盟相关开关 | `setUnionSwitch` 等 | 业务开关 |
| 本地预览 | `RtpPreviewConfig.ENABLED`（当前 false） | 开发强制入口 |
| 热修 | Bugly Tinker | 补丁能力，非业务 feature flag |

线上小店 RTP 入口注释写明：**不再走角色/开关/灰度**（以 `RtpHomeEntryFlags` 等现码为准）。

---

## 6. 混合技术面（改需求常影响「谁改」）

| 面 | 证据 | 评估含义 |
|----|------|----------|
| Native Kotlin | `rta`/`rts`/`rtb` | 主路径交互、底栏、开单等 |
| H5 WebView | `rts/.../web/*` + 多套 `*_H5_HOST` | 很多经营/联盟/供应商页在 H5；改 UI 可能是前端仓库 |
| Uni 小程序容器 | `:uniapp`、`:XInstall` | 嵌入小程序能力；与微信小程序分享 ID 不同概念 |
| 微信小程序 | `MINI_PROGRAM_ID` / 魔发 ID | 分享与活动跳转 |
| AI / LLM | `DeepAgentApi` + `RECOGNIZE_SERVER_HOST` | 助手、声纹、票据识别等依赖独立识别服务 |

**不确定是否 H5 时**：先搜路由/`WebActivity`/embed host，再下「只改 App」结论。

---

## 7. 影响产品行为的第三方（摘要）

推送（友盟等）、支付（微信/支付宝）、地图（百度）、客服（环信 EaseUI）、崩溃/统计（Bugly/友盟等）、华为市场相关依赖（`settings.gradle` HMS 仓库）。具体能力以对应 `sdk` 与初始化代码为准。

---

## 8. 角色与权限

### 8.1 roleId（`EmployeeInfo` / `RtpBossH5Launcher`）

| roleId | 名称 |
|--------|------|
| 1 | 店主 |
| 2 | 合伙人 |
| 3 | 店长 |
| 4 | 高级店员 |
| 5 | 店员 |

体验切换弹窗常见选项注释：店主(1) / 店员(5)；行业美发/美甲/美容。  
**「加盟」**：无独立角色枚举；勿与联盟/推广 H5 混为一谈。

### 8.2 权限体系

- 工具：`common/.../tools/PermissionTools.kt`；模型 `bean/permission/PermissionData.kt`
- 两套码：数字旧码（如开单 `12001`）+ 字符串新码（`home` / `customer` / `desk` / `sidebar` / `receipt:add` …）
- 运行时：`permissionList`；`channelTypeMenu=="1"` 时校验，否则默认放行
- 工作台：服务端下发 `desk`/`common` 权限树，本地再补挂单、AI 图库、供应商/线上小店等（`WorkbenchViewModel`）
- **工作台完整菜单以服务端为准**；本地仅有部分 `menuId` 硬编码（见下）+ 补丁项

### 8.3 工作台硬编码 menuId（节选，`onJumpFun`）

| menuId | 产品名 | 去向 |
|--------|--------|------|
| 37 | 开单记账 | `BillingFirstActivity` |
| 38 | 流水订单 | 流水 |
| 39 | 预约管理 | 预约 |
| 42 | 经营分析 | 经营分析 |
| 43 | 客户管理 | 客户 Tab |
| 44 | 自助收银 | 移动收款 |
| 45 | 优惠券 | 券列表 |
| 53 | 业绩排行 | PK |
| 58 | 作品管理 | 作品 |
| 59 | 支出管理 | 支出 |
| 60 | 物料商城 | 物料 |
| 61 | 魔法秀 | Magic Hair |
| 62 | 营销短信 | UniApp |
| 63 | 仓储管理 | UniApp |

---

## 9. PM 评估时的推荐检索入口

1. 底栏/主框架 → `MainActivity` + `bottom_nav_menu.xml` + `mobile_navigation.xml`
2. 启动登录 → `SplashActivity` / `NewLoginActivity` / `WellComeActivity`（分 flavor）
3. 开单收银 → `BillingFirstActivity` + `rtb/...` + 权限 `receipt:*`
4. 客户 → `CustomerManagerFragment` / `rta/consumer`
5. 店铺/开店 → `claimstore`、`shop`、`third`
6. AI → `AiAgentFragment` + `DeepAgentApi` + `rts/asr`
7. H5 底栏 → `HomeEmbedH5Fragment`、`RtpBossH5Launcher`、`Rts2AllianceH5Launcher`
8. 工作台入口 → `WorkbenchFragment` + `RouterConfig.startPage` / `onJumpFun`
9. 接口/路由 → `APIService.kt`、`RouterConfig.kt`
10. 权限 → `PermissionTools` + `permission/list/V175`

---

## 10. 评估常踩坑（caveats）

1. **「小店」≠ 字面小店**：底栏加载 RTP workbench H5；**「获客」**加载联盟 `rts3/home`。
2. **UAT/SIM 的 embed H5** 在 `gradle.properties` 中多数仍指向 ndev，可能与主 API 环境不一致。
3. **地图**：对外能力偏 HMS；`sdk:baidumap` 路径名仍在。
4. **common vs shop** 主要差登录壳，不要默认当成两套产品功能集。
5. **工作台菜单全集在服务端**，本地地图不能当全量功能目录。

---

## 11. 修订记录

| 日期 | 基线 | 说明 |
|------|------|------|
| 2026-11-17 | jenkins_release 5.0.23 | 首版能力地图（模块/导航/环境/域索引） |
| 2026-11-17 | jenkins_release 5.0.23 | 并入配置/API/路由/开关梳理 |
| 2026-11-17 | jenkins_release 5.0.23 | 并入模块/启动流/roleId/底栏 H5 实义/工作台 menuId/权限与 caveats |
| 2026-11-17 | jenkins_release 5.0.23 | 同模板多卡需求基线见 `docs/会员持卡规则修改方案/multi-card-per-template.md`（规则已锁定；含跨模块影响与 BE/AN/H5/QA 任务拆分） |
| 2026-11-18 | jenkins_release 5.0.23 | 同模板多卡：上线风险消歧已拍板；文档目录 `docs/会员持卡规则修改方案/`（技术版 / 评审版 HTML） |
