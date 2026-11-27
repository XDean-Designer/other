# 双端阿里云 HTTPDNS 接入说明（给测试）

> 结论先看：**没同意隐私、解析 miss、SDK 异常，都会回到系统 DNS，和接入前一样。不会卡死，也不会因为「没走 HTTPDNS」就把接口全打挂。**  
> 当前实测：dev / 生产主站能稳定 hit；test / uat / sim 以及识别、埋点等非主站域名会 miss，然后自动降级，接口仍按原域名访问。  
> 账号：阿里云 AccountID `150946`。分支：Android / iOS 均为 `feature/RTA_5.0.15_httpdns`。

---

## 1. 功能说明

**HTTPDNS 是什么（白话）**  
平时 App 访问接口，手机会先问运营商/系统 DNS：「这个域名对应哪台机器的 IP？」这条链路容易被劫持或被污染（打开的不是我们的服务器）。  
HTTPDNS 改成通过阿里云的 HTTP 接口去问 IP，不走本机那套 LocalDNS，用来**防域名劫持 / LocalDNS 污染**。

**什么时候才会开**  
用户**同意隐私协议之后**才初始化 SDK。没同意时，业务请求照常走系统 DNS，不拦、不等。

**哪些域名会稳定 hit**  
按**域名**生效，不按接口 path 配。主站域名下所有 path 自动覆盖。  
客户端预解析名单（两端一致）是各环境主站：

| 环境 | 主站域名 |
| --- | --- |
| 开发 | `ndevleague.round-table-union.com` |
| 测试 | `testleague.round-table-union.com` |
| UAT | `uatleague.round-table-union.com` |
| 仿真 | `simleague.round-table-union.com` |
| 生产 | `nrta.jiyong.vip` |

后端说明：控制台目前**只加了主域名**。所以：

- **能稳定 hit**：当前实测 **dev、生产** 主站。
- **会 miss 再降级**：当前实测 **test / uat / sim** 主站，以及识别、聊天、日志、埋点、静态 H5 等**非主站**域名。miss 不是故障，接口应仍通。

---

## 2. 双端涉及模块

**怎么理解「按域名生效」**  
主站域名一旦 hit，登录、开单、联盟、会员卡……所有打这个域名的接口都会走 HTTPDNS，**不用按接口逐个配置**。  
识别、埋点等换了另一套域名，控制台没加就会 miss，自动回系统 DNS。

| 模块 / 页面 | 作用 | 测试时会碰到的路径 |
| --- | --- | --- |
| **Android 启动隐私** `SplashActivity` → `PrivacyAgreementDialogFragment` | 首次启动弹隐私；点同意后 `ThirdServiceConfig.init` → `initHttpDns` | 清数据后冷启动，点「同意」 |
| **Android 进程入口** `AppInit` | 已同意过：启动就 `ThirdServiceConfig.init`；未同意：打日志 `skip init: privacy not agreed`，`OkHttpDns` 降级系统 DNS | 第二次及以后冷启动 |
| **Android 欢迎页兜底** `WellComePageFragments` | 另一条隐私弹窗路径，同意后同样 `ThirdServiceConfig.init` | 走欢迎页未同意过隐私时 |
| **Android 登录 / 免登试用** `NewLoginActivity` | 登录、免登试用打的是主站 API（`HttpManager`）。隐私已在启动页同意过，这里一般不再 init | 验证码登录、一键登录、免登试用 |
| **Android 主站业务 API** `HttpManager` + `OkHttpDns` | 所有走 `HttpManager` 的主站请求，DNS 统一问 HTTPDNS，失败回系统 DNS | 登录后任意业务页（开单、联盟、会员卡等） |
| **Android 识别 API** `HttpManager.createRecognizeService`（`SERVER_HOST_RECOGNIZE`，如 `rta-llm-ndev...` / `nrta-llm.jiyong.vip`） | 同样挂 `OkHttpDns`，但域名不在控制台主站名单 → 预期 miss 降级 | 工牌 / 价目表 / 会员卡识别、AI Agent |
| **Android 日志 / 埋点** `HttpTraceManager`、`HttpLogManager`、`MonitorLogReporter`、`OkHttpUtils` | 同样挂 `OkHttpDns`；日志域（如 `trace.round-table-union.com`）预期 miss | 看埋点、崩溃上报是否仍上报成功即可 |
| **Android WebView 资源** `RtsWebView` / `RtsRoundWebView` | 仅拦截子资源 GET（页面主框架不拦截，避免白屏）；hit 则换 IP 并带原 Host | 打开 App 内 H5；主框架仍走系统 DNS |
| **iOS 启动** `AppDelegate` → `startHttpDnsIfPrivacyAgreed` | 本地已记过同意才 init；老用户闪屏结束有缓存登录，会 `markHttpDnsPrivacyAgreedAndStart` | 已登录用户冷启动；未同意过则 `skip init` |
| **iOS 登录隐私勾选** `JYNewLoginViewController` | 勾选协议、点登录、一键登录成功 / 勾选协议时 `markHttpDnsPrivacyAgreedAndStart` | 新安装：勾选协议再登录；一键登录勾选协议 |
| **iOS 免登试用** 同上登录页 | 试用接口走 `JYRequestManager`；**未勾选协议则不会 init HTTPDNS**（仍系统 DNS） | 未勾选直接点免登试用 |
| **iOS 主站业务 API** `JYRequestManager.resolveHttpDnsUrl` / `getHttpDnsUrl` | Alamofire 主链路：命中则 URL 换成 IP + 带 Host；miss 用原 URL | 登录后任意业务接口 |
| **iOS HTTPS / SNI** `JYHttpDnsURLProtocol` + `handleHttpDnsChallenge` | 直连 IP 时证书要按**原域名**校验，并补 SNI（已修） | 主站 hit 后看 `sni` + `tls ... result=ok` |
| **iOS 非 Alamofire 请求** `JYHttpDnsSession` | 价目表会员卡、证件上传、识别辅助等独立 `URLSession` 同样 apply HTTPDNS | 认领店铺、证件、部分识别 |
| **iOS AI SSE** `JYAiAgentSSEClient` | 流式对话同样 `applyHttpDns` + SNI；识别域预期 miss 降级 | AI 助手对话 |

---

## 3. 解析失败会怎样（测试最关心）

### 三条明确结论

1. **会回原链路**  
   未同意隐私 / 未初始化 / miss / SDK 抛错 → 走系统 DNS，和接入 HTTPDNS **之前**一样。

2. **不会卡死**  
   用的是 SDK **异步、非阻塞**解析（`getIpByHostAsync`）。缓存里没有结果时**立刻 miss 并降级**，不会一直等 HTTPDNS 返回才发请求。

3. **不会导致接口全部不可用**  
   降级后仍按**原域名**访问。  
   只有「解析已经成功、但 HTTPS / SNI 按 IP 校验证书」才会把这一次请求打失败——**iOS 已按原域名做 SNI + 证书校验**。  
   Android 的 OkHttp 只替换 DNS 查询，**URL 日志仍是「域名 + path」是正常的**，不要据此判断没走 HTTPDNS；看 `hit` / `okhttp use httpdns`。

### 场景对照

| 场景 | 日志上大概会看到 | 接口还能不能用 |
| --- | --- | --- |
| **未同意隐私** | Android：`skip init: privacy not agreed, fallback=system_dns`，之后 `skip resolve ... reason=not_ready`，再 `okhttp fallback system_dns`。iOS：`skip init: privacy not agreed`，请求 `skip resolve ... ready=false fallback=system_dns` | **能用**（系统 DNS） |
| **已同意，主站 hit** | `init success accountId=150946`；Android：`hit host=... by=okhttp` + `okhttp use httpdns`。iOS：`hit host=... ip=...`，再 `sni host=...`、`tls host=... result=ok` | **能用**（走 HTTPDNS IP） |
| **miss（控制台没加该域名，或缓存还没结果）** | `miss host=... fallback=system_dns`；Android 接着 `okhttp fallback system_dns`。iOS 继续用原 URL | **能用**（系统 DNS）。test/uat/sim、识别、埋点当前预期就是这个 |
| **SDK 异常 / init 失败** | Android：`error host=... fallback=system_dns`。iOS：`init failed: HttpDnsService is nil, fallback=system_dns` | **能用**（系统 DNS） |
| **断网** | 解析也会 miss/失败并降级；真正发请求仍会失败（和接入前一样，是没网，不是 HTTPDNS 卡死） | **不可用**（没网）。恢复网络后应恢复，主站可能先 miss 一次再 hit |
| **解析成功但证书 / SNI 做错** | iOS 可能 `tls ... result=fail`，该次 HTTPS 失败。当前代码已按原域名处理 SNI | **这一条可能失败**。若主站 hit 后接口全挂、日志有 tls fail，再提单（优先 iOS） |

---

## 4. 怎么测

### 抓日志

**Android**

```bash
adb logcat -s HttpDns
```

关注：`init start` / `init success` / `hit` / `miss` / `okhttp use httpdns` / `okhttp fallback system_dns` / `skip init`。

**iOS**  
Xcode / Console 搜索 `[HttpDns]`。  
关注：`init success` / `hit` / `miss` / `sni host=` / `tls host=... result=ok`（或 `fail`）/ `skip init`。

### 通过标准（短）

| 项 | 通过标准 |
| --- | --- |
| 初始化 | 同意隐私后出现 `init success accountId=150946 enable=true` |
| 主站 hit | 当前用 **dev 或生产** 包：主站请求有 `hit`；Android 还有 `okhttp use httpdns`。iOS 还要有 `sni` + `tls ... result=ok` |
| 非主站 miss 降级 | 识别 / 埋点 / 日志，以及当前 **test/uat/sim** 主站：允许 `miss` + `fallback=system_dns`，页面功能仍通 |
| 接口仍通 | 登录、进首页、随便走几条主站业务；识别/AI 失败只按原功能判，不要因为 miss 报 HTTPDNS 故障 |
| 未同意隐私 | 新装未点同意：只有 skip / fallback，App 不卡死；同意后才 init |
| Android URL | Charles / httpLog 里 URL 仍是域名不是 IP → **正常**，以 `HttpDns` 的 hit 为准 |

### 建议操作顺序

1. 卸装或清数据 → 冷启动 → **先不点同意**：确认 skip、业务不卡死（此时可能还进不了登录后页，以启动页为准）。  
2. 点同意 → 立刻应有 `init success`。  
3. 登录或免登试用，走几条主站接口：dev/生产看 hit；test/uat/sim 允许 miss。  
4. 打开识别或 AI：允许 miss，功能按原需求验收。  
5. 断网再恢复：不应卡死；恢复后接口能恢复即可。

---

## 5. 优缺点（方便评估风险）

**优点**

- 主站解析不走本机 LocalDNS，降低劫持 / 污染导致「域名对、IP 错」的情况。  
- 解析结果可缓存，命中后后续请求不再现查。  
- 失败、未同意、miss 都可降级，**默认不放大故障面**。  
- 主站全接口按域名自动覆盖，不用按接口配。

**缺点 / 测试时注意**

- **依赖控制台域名名单**。名单没加的域名（当前 test/uat/sim、识别、埋点等）只会 miss 降级，防不了这些域名的劫持。  
- **首请求可能 miss 一次**：异步解析，缓存空时先降级，稍后才可能 hit。  
- iOS 把 URL 换成 IP 后，必须自己处理证书 / SNI（**已处理**）；若回归看到 `tls ... fail` 再报。  
- 非主站仍走系统 DNS。  
- 会多一次解析请求（有缓存后很少）。  
- **服务端日志看不出「走了 IP」**：请求 Host 仍是域名，和接入前一样。判断是否走 HTTPDNS **只看客户端日志**，不要问后端「有没有打到 IP」。

---

## 6. 不要当作故障的现象

- test / uat / sim 主站 `miss`。  
- 识别域 `rta-llm-ndev.round-table-union.com` / `nrta-llm.jiyong.vip` miss。  
- 埋点 / 日志域 miss。  
- Android 抓包或 httpLog 仍是域名，不是 IP。  
- 未勾选 iOS 登录协议就免登试用：没有 `init success`（此时本就不该初始化）。  
- 同一域名第一次 miss、马上再请求 hit（预解析/缓存刚写上）。

以上按 `rtaandroid` / `rta` 分支 `feature/RTA_5.0.15_httpdns` 磁盘代码整理，供测试对照日志验收。
