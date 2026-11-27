# 门店新用户领券 · Android 冒烟（V215 真接口）

对照：`docs/V215-门店新用户领券-App接口文档.md`、PRD §5.1 APP（不含小程序/收银 UI/PDM）。对齐 iOS `docs/smoke-coupon-claim-activity-v215.md`。

## 接口

| Path | 用途 |
|---|---|
| `POST rts/member/mpCouponActivity/candidates/V215` | 创建页选券候选 |
| `POST rts/member/mpCouponActivity/create/V215` | 创建活动 |
| `POST rts/member/mpCouponActivity/list/V215` | 发券活动列表 / 营销看板活动记录（`page` + `size=50`，滚到底加载更多） |
| `POST rts/member/mpCouponActivity/detail/V215` | 活动详情 + 统计四宫格 |
| `POST rts/member/mpCouponActivity/void/V215` | 作废（未开始/进行中） |
| `POST rts/member/coupon/grant/list/V182` | 详情领券明细（`bizType=9` + `bizId=activityId`，`size=100`）；营销看板发券/核销补 `activityName` |
| `POST rts/member/coupon/availableCoupons/V182` | 可用券补 `deductAmount` / `recommendYn` / `deductItemId` |

`activityId` 一律按 **String** 解析（雪花）。

## 状态

`1` 未开始 · `2` 进行中 · `3` 已结束 · `4` 已作废

## 手工冒烟清单

1. **发券活动 Tab**：进列表调 `list/V215`（size=50）；空列表见缺省页；滚到底加载更多；点「创建活动」进创建页。
2. **创建**：活动门店只读；活动名 `maxLength=50`；点添加优惠券拉 `candidates/V215`；选券 sheet 展示门槛（`ruleAmount`）、「全场通用」、有效期「领取后N天内有效」（无双重「有效期：」）；最多 10 种；数量 ≥1；结束须晚于开始；说明 ≤100。本地 Toast 对齐文档：`请输入活动名称` / `请选择优惠券` / `优惠券发放数量须为正整数`。保存调 `create/V215` 成功后回列表并刷新。
3. **详情**：`detail/V215` 展示名称/状态/门店/时间/人群/券包/说明；四宫格用 `claimUserCount` / `consumeUserCount` / `grantCouponCount` / `consumeCouponCount`；领券明细 `grant/list` + `bizType=9` + `size=100`；姓名只用 `membershipName`（不拼活动名）；空渠道兜底「小程序新用户专享」。
4. **作废**：未开始/进行中可见；确认后 `void/V215`，状态变已作废，列表/记录同步刷新。
5. **营销看板 · 活动记录**：同 `list/V215`（size=50 + 加载更多）；无数据「暂无活动记录」；搜索无匹配「暂无匹配活动」；点进详情。
6. **发券/核销记录**：有 `activityName` 时只展示 `姓名（活动名）`，不再拼 ` - channel`。
7. **收银可用券**：`recommendYn=1` 默认勾选；展示优先 `deductAmount`；抵用券可用 `deductItemId`。

## JVM 单测

```bash
cd /Users/aa/Desktop/newRTA-worktrees/rtaandroid-RTA_5.0.22_coupon_claim_activity
GRADLE_USER_HOME=$HOME/.gradle ./gradlew :rta:testCommonDebugUnitTest --tests '*CouponClaim*'
```

覆盖：雪花 ID、状态码、营销看板姓名（活动名）拼接、券文案（全场通用/门槛/有效期）、create/grant/list 请求参数、详情领券明细仅会员名与空渠道兜底。
