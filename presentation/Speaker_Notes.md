# 三人排练与逐页英文讲稿

建议试排 15 分钟，每人 5 分钟，含停顿和交接。A 为 OuDaisong（第 1–7 页），B 为 WangYiming（第 8–12 页），C 为 Guoyuhong（第 13–18 页）。时间为排练预算，正式时长以课程通知为准。

## 1 · A · 25 秒 · Mean and Covariance Uncertainty in Robust Portfolio Optimization

开场只问一个问题。预测风险超限时，等比例缩仓能否替代重新优化？

Suppose a portfolio exceeds its risk budget. We could shrink every position by the same fraction, or choose the weights again. Would those two portfolios behave alike?

## 2 · A · 30 秒 · What does a 10% risk limit buy?

先指 10% 的事前上限，再读 14.47% 与 9.03% 的实现波动率。

Ten percent is the forecast limit. The basic portfolio realized fourteen point four seven percent volatility. Protecting both means and covariances brought it down to nine point zero three. Which adjustment did most of the work?

## 3 · A · 45 秒 · Choosing weights under a volatility limit

指椭圆内的可行权重和紫色切点。论文原式要求股票满仓，代码允许现金。沿式（1）到（2）解释方向与规模。

The ellipse contains feasible stock weights. As we move the purple line outward, its last point of contact gives the highest feasible forecast return. The paper starts with a fully invested portfolio. We allow cash, as in the code. Cauchy–Schwarz fixes the optimal direction. The risk limit fixes the scale.

## 4 · A · 40 秒 · Mean uncertainty penalizes exposure

先指盒子左上角。第一只股票做多，第二只做空，最坏误差恰好反向。再解释式（3）的杠杆惩罚。

For a long position, the worst error is negative. For a short, it is positive. The box lets both happen at once. Add up the losses and we get Equation three. With the same radius for every stock, the penalty is proportional to gross exposure.

## 5 · A · 55 秒 · A sharp bound on worst-case variance

从一多一空看外积矩阵的正负号。说明式（4）各项上界可同时达到，最后代入式（5）。

Equation four bounds the extra variance one term at a time. Can all those terms reach their bounds together? Give each stock’s volatility the sign of its weight. Take the outer product of that vector and multiply by eta. This matrix is positive semidefinite and meets every entrywise limit. It attains the bound. Adding nominal variance and taking the square root gives Equation five.

## 6 · A · 45 秒 · One second-order cone program

指图中 8%、6%、10% 直角三角形。两个分量按平方和开方合成。说明辅助变量收紧条件，第 19 页有 KKT 证明。

Think of a right triangle. Eight percent nominal risk and a six percent uncertainty component give ten percent stressed risk by the Pythagorean theorem. Equation six stacks the components in one cone. Reducing the auxiliary variables to the absolute weights preserves feasibility. With unrestricted cash and a positive optimum, the risk budget binds.

## 7 · A · 60 秒 · Can we scale down the basic portfolio?

先指 60% 和 40% 两段，等比例缩仓后各减半，剩下 50% 进入现金。说明这是两只股票的示例。交给 B。

Suppose stressed volatility is twenty percent and our limit is ten. Halving each position puts us right on budget. Why? Both variance terms scale with the square of k, so volatility scales with k. Each day, Equation seven keeps as much as possible of the original portfolio, up to one hundred percent. Cash takes the balance. Reoptimization can also change relative weights. Let’s compare the two.

## 8 · B · 55 秒 · A controlled simulation with synthetic forecasts

沿时间轴指出同一收盘时点 t，协方差使用左侧历史，预测使用右侧未来五期。4,436 个调仓日中有 157 行行情重复。

We have seventy-four stocks and four thousand four hundred and thirty-six rebalances. On one hundred and fifty-seven dates, all prices and volumes repeat. The code estimates centered covariance through the same close used for trading. The signal uses five future returns and a full-sample variance estimate. Within each seed, every rule sees the same noise. We include spreads, interest and short financing. Look-ahead and survivorship limit this to a simulation.

## 9 · B · 45 秒 · 39 of 48 estimates match at published precision

指矩阵中的勾和叉。联合保护只在换手上有差异。然后指换手受限行最右端的回撤差异，九项明细见报告附录 C。

Thirty-nine of forty-eight entries match at the paper’s printed precision. For joint protection, only turnover differs. The biggest drawdown gap is under the turnover limit. We get twenty-four point four five percent against twenty-five in the paper. Tighter tolerances barely change it. Using second moments widens the gap. Appendix C lists all nine differences.

## 10 · B · 55 秒 · Separating mean and covariance protection

从上向下打开均值保护，从左向右打开协方差保护。左列两个策略分别缩仓，与右侧同一行组合比较。

Here we switch each protection on or off. For mean protection, we use the twentieth percentile of absolute forecasts. For covariance protection, we set eta to zero point zero two. All four rules have the same ten percent annual risk budget. We then add two controls. We scale the basic portfolio and the mean-only portfolio separately, so each comparison keeps the same mean penalty.

## 11 · B · 60 秒 · Covariance protection drives the decline

从左至右读图。5.70 与 4.90 相差 0.80 个百分点。交互项用未舍入值计算。

Read the lines from left to right. Without mean protection, adding covariance protection lowers volatility by five point seven percentage points. With mean protection, it lowers volatility by four point nine. That difference of zero point eight is the interaction. Notice where the lines cross. Mean protection lowers volatility on the left and raises it on the right. Could a simple proportional cut do as well?

## 12 · B · 85 秒 · Scaling undershoots the target

先看紫线与蓝线的最大回撤，再看表中上面一对的波动率、回撤和超标率。回撤按全程历史高点计算，每月取最深一天。交给 C。

Both portfolios face the same stressed risk limit. The purple line shows the scaled portfolio, which kept about forty-two percent of each basic position on average. Its volatility was only five point nine five percent. No rolling window exceeded ten percent. Yet by May twenty twelve it had lost almost half its peak value. The blue line reached its worst drawdown earlier, in January two thousand eight, at about twenty-seven percent. In both pairs and across ten seeds, reoptimization reduced drawdowns and tracked the target more closely. It also exceeded the target more often. How did it use its risk budget?

## 13 · C · 65 秒 · How can less leverage allow more risk?

指紫色部分，种子 1 压力方差中不确定性占比从 51.19% 降至 46.99%。式（9）要求相互可行，式（10）要求风险预算都取等。

Compare covariance protection alone, C, with joint protection, J. Each can choose the other’s weights. C maximizes forecast return, so J can sacrifice return only if the penalty savings cover the difference. Gross exposure cannot rise. Equation ten weights positions by stock volatility. When that exposure falls, a binding risk budget leaves room for more nominal risk. Gross exposure fell in every comparison. Nominal risk rose in all but one, in December twenty ten.

## 14 · C · 45 秒 · Why does joint protection track more closely?

读蓝色的风险不足与紫色的超标幅度，分母均为 4,184 个窗口。再对照超标频率，注意相邻窗口共享 251 期。

With joint protection, more windows exceed ten percent. Yet it gets closer to target in nearly seventy-eight percent of windows. Here’s why. Across all windows, including zeros, average undershooting falls by about sixteen hundredths of a percentage point. Overshooting rises by about nine hundredths. The net gain is small.

## 15 · C · 50 秒 · When does the preferred rule change?

指式（12）的截距和斜率，再指式（13）的交点 1.834。只比较两条已经算好的路径。

Suppose one point below target costs one unit and one point above costs lambda units. Each line starts at average undershooting. Its slope is average overshooting. Joint protection starts lower but rises faster. The lines meet near one point eight three. At equal cost, J wins. At double cost, C wins for this seed.

## 16 · C · 45 秒 · How stable is the break-even cost?

每根柱是一个噪声种子的交点。252 期下范围 1.799–4.452，等权时 J 胜 10 次，双倍时胜 6 次。种子 1 的 504 期交点为 2.499。

Each bar shows the break-even cost for one noise seed, using windows of 252 returns. It ranges from 1.799 to 4.452. Joint protection wins all ten at equal cost and six at double cost. With 504 returns, the seed-one crossing rises to 2.499, reversing the double-cost choice.

## 17 · C · 55 秒 · What if we skip trades on repeated rows?

上方示意图是重复行不交易的情景。表中固定种子 1、252 期，正数对联合保护有利。双倍成本下协方差保护最小优势只有 0.00247 个百分点。

We keep seed one and windows of 252 returns. We compare centered covariance with uncentered second moments. For each, we either rebalance every row or hold share counts fixed on the 157 rows with repeated prices and volumes. Financing continues. At double cost, covariance protection alone wins all four comparisons. Its smallest lead is only 0.00247 percentage points.

## 18 · C · 40 秒 · Is 10% a ceiling or a target?

左分支避免超标，右分支追踪目标。下方每个圆点代表一个种子，紫色为联合保护胜出。总结局限后停在本页。第 19 页证明，第 20 页文献。

Is ten percent a ceiling or a target? Scaling the basic portfolio avoided all rolling exceedances. Reoptimization tracked the target more closely and reduced drawdowns. Adding mean protection improved tracking further at equal cost. Look-ahead, survivorship and omitted market impact limit our conclusions to this simulation. Thank you.

# 附页索引

第 19 页给出 KKT 条件和风险预算取等的证明，第 20 页列出文献。公式沿用[报告](../report/Report.pdf)编号。式（11）的软约束模型与式（14）的交互项见报告，九项复现差异见附录 C。

# 答辩准备

## 1　为什么基础模型满足约束，波动率还会超过 10%？

The constraint acts on the forecast covariance at each decision. Realized returns can depart from that estimate. The basic portfolio reached 9.33 times gross leverage, making those errors costly.

报告式（1）、表 3 与表 4。表 3 给出峰值杠杆与实现波动率，表 4 给出事前风险与滚动超标率。

## 2　最坏协方差能达到上界吗？

Yes. Set each component of v equal to the asset volatility times the sign of its position. The outer product ηvvᵀ is positive semidefinite, respects every entrywise bound and attains the upper bound.

报告式（4）至（5）。先证明逐项上界，再给出达到上界的矩阵。

## 3　绝对值和根号为什么还能做凸优化？

Introduce u above both w and its negative. Stack the nominal factor exposures and the extra linear risk exposure in one norm. The bound is a second-order cone and u can always be reduced to the absolute weights.

报告式（6）。关键是非负系数与二阶锥。

## 4　均值保护为何可能完全不起作用？

With equal radii, no cash and a fully invested long-only mandate, gross exposure is fixed at one. The mean penalty is then a constant. Cash and shorts make it relevant here.

报告式（3）。不要漏掉等半径条件。

## 5　单独保护协方差表现最好吗？

It produces the lowest volatility among the four, at 8.77%. Both protections give 9.03%, a smaller average rolling distance to target and a lower maximum drawdown. The preferred rule depends on the loss function.

第 11、12、14 页及报告表 3–5。只在四个优化组内，协方差保护的波动率最低。

## 6　有没有必要直接限制杠杆？

It is a credible alternative. The leverage cap gives a 14.93% drawdown and a Sharpe of 1.86, but volatility reaches 11.85%. We retain it as a separate benchmark.

报告表 2。固定杠杆上限和当天按比例缩仓是两个不同的对照。

## 7　39/48 能否算完整复现？

Thirty-nine of forty-eight entries match at the printed precision. Nine still differ. For the turnover-limited rule, maximum drawdown was 24.45% locally and 25.0% in the paper. Tighter solver tolerances left the gap in place.

第 9 页和报告附录 C。按印刷精度核对，九项差异均保留。若追问协方差的估计方法，可引用[同样本对照](../docs/replication-audit.md)。只换成论文的未中心化二阶矩后，换手受限组合的回撤变为 23.41%，离原文 25.0% 更远。

## 8　为什么换手惩罚差一倍？

The paper and fixed-parameter script give different coefficients. Keeping the same turnover units, halving the penalty lifts annual turnover from 28.03 to 88.88. A unit conversion is possible, but the historical reason is unverified.

报告式（11）与表 7。换手惩罚的单位差异只是可能的解释。

## 9　为何独立调参和回放不同？

At trial three, the saved training score rose but our candidate scored lower. The CVXPY run selects trial 26 and stops at trial 34. The test score is 4.516, compared with 5.985 for the replay. Tuning uses the annualized ratio of mean portfolio return to its standard deviation. The full-period Sharpe ratio uses excess returns.

报告表 7 后的调参分析。单窗口调参分数使用组合收益，未扣无风险利率。全期夏普比率使用超额收益，独立年度调参为 4.826，年度参数回放为 4.646。

## 10　这些收益能用来实盘吗？

No. The signal uses future returns, the stock universe has survivorship bias and the cost model omits impact. The exercise compares optimizers conditional on common artificial inputs.

报告方法与局限小节。必须主动披露合成信号。

## 11　为何有 252 和 260.95 两种年化口径？

The four hard risk budgets and full-period results use the observed number of rows per year. The soft model converts its risk and turnover targets using 252. The hard turnover cap is also 25 divided by 252 per row. Our rolling comparison uses 252 returns per window and the observed factor for annualization.

报告方法小节与附录 D。首日建仓受换手上限约束并支付价差，统计换手时首日记零，分母仍为 4,436。按实际频率年化，计划换手为 25.882 倍，计息与融券扣费后为 26.148 倍，价差后为 26.150 倍。见[换手分解](../evidence/turnover.csv)。

## 12　滚动窗口这么多，能说差异显著吗？

Adjacent windows share 251 returns. We use the frequencies descriptively. Ten noise draws share the same historical returns. Statistical inference would also need to account for dependence.

第 14–16 页及报告表 4–6。滚动统计和配对种子均不提供独立市场样本。

## 13　为什么 1.834 不是通用阈值？

Subtract the two losses and set the difference to zero. The intercept advantage divided by the extra slope is 1.834 at seed one with 252 returns. The same calculation gives 2.499 with 504 returns.

式（12）和（13），第 15、16 页。交点只回答 C 和 J 在固定路径上的比较。种子 1 不变，仅换风险估计方法和重复行下单规则，四种设定的交点已在 1.834 至 1.971 之间变化。见[执行对照](../docs/replication-audit.md)。

## 14　风险预算一定用满吗？

Positive homogeneity gives f equal to the multiplier times risk at an optimum. If the optimal value is positive, complementary slackness forces the risk limit to bind. Zero exposure can be optimal when every forecast lies inside its mean radius.

报告附录 B，第 19 页。

## 15　交互效应为正意味着什么？

Adding mean protection reduces volatility less, or raises it more, with covariance protection active. This statement concerns a difference of effects and does not determine which rule has lower tracking loss.

第 11 页及报告式（14）。交互项衡量条件效应之差。

## 16　新增实验后究竟有多少条路径？

Ten seeds times four optimized rules give forty baseline paths. The radius grid adds twelve distinct paths, bringing the count to fifty-two. Two daily scaling controls per seed add twenty paths without new optimizer solves. The scaling table reuses the forty baseline paths, so the combined study has seventy-two distinct paths.

第 10、12 页及报告附录 A。52 + 20 = 72，缩仓明细的 60 行中有 40 行复用基准。第 17 页是补充复算，单列于主实验之外。

## 17　为什么十个种子仍不能证明统计显著？

They resample artificial forecast noise while all policies face the same market history. The experiment checks simulation sensitivity. It does not identify uncertainty across independent market histories.

第 16 页，区分噪声与市场路径。

## 18　压力风险 24.13% 与实际波动率 14.47% 有何区别？

The first averages daily worst-case risk forecasts for the basic holdings under a specified uncertainty set. The second is the annualized standard deviation of realized daily portfolio returns.

报告表 3 与表 4。表 3 中 14.47% 来自实际收益序列，表 4 中 24.13% 是指定扰动集合下逐日最坏风险预测的均值。

## 19　为什么每天乘一个系数就能满足压力风险约束？

For nonnegative k both variance terms scale by k squared, so volatility scales by k. We keep the largest feasible fraction up to one. If the original portfolio is already within budget, including at zero risk, the rule leaves the weights unchanged. Cash takes the residual.

第 7 页，式（7）。同一天所有股票共用一个系数，第二天重新计算。

## 20　怎样保证缩仓对照与重新优化之间的比较公平？

We pair the scaled basic rule with covariance-only optimization, and the scaled mean-only rule with joint optimization. Each pair shares forecasts, the mean penalty, a stressed risk limit and execution assumptions. Leverage, trading costs and nominal risk can differ. The results compare complete allocation policies.

第 12 页与报告表 5。没有固定杠杆，无法把全部差异归因于持仓方向。

## 21　能不能直接把原有收益乘以缩仓系数？

Changing the target weights changes trades, cash balances and financing. We recover pre-spread weights and replay each account from its own previous positions, charging the half-spread, cash interest and short fees. Replaying the forty original accounts also lets us check the calculation.

报告方法及附录 A。重放原账户的净值最大相对误差小于 2 × 10⁻¹³。

## 22　更低的波动率为什么伴随更大的最大回撤？

Volatility measures dispersion. Maximum drawdown measures the largest cumulative fall from a running peak. A long sequence of small losses can have low dispersion and still produce a large drawdown. The comparison establishes the difference in this sample. It does not identify a single cause for the losses.

第 12 页。基准种子下，缩仓组和协方差保护组的最大回撤分别为 49.70% 和 26.68%。

## 23　均值保护降低总杠杆需要哪些条件？

Both portfolios must be feasible alternatives for each other, with the same forecast and a common positive scalar penalty on absolute weights. C maximizes forecast return. J can give up some return only if the penalty saving covers it. That gives Equation nine. Binding trade limits tied to different starting positions may invalidate this comparison.

第 13 页，式（9）。若各资产半径不同，比较的是加权惩罚。

## 24　为什么总杠杆下降不能推出名义风险必然上升？

The covariance adjustment uses stock volatilities as weights. Gross exposure can fall even if the portfolio shifts toward more volatile stocks. With both risk budgets binding, Equation ten relates nominal variance to that weighted exposure. At seed two on December twenty-seventh, 2010, nominal volatility fell slightly despite lower gross exposure.

第 13 页。44,360 次总杠杆下降，44,359 次名义风险上升。后一个数字是样本观察。

## 25　157 行重复行情能直接删掉吗？

Dropping rows would also change the return windows and the input to the risk estimator. We keep every row and skip orders only when prices and volumes repeat for all 74 stocks. The account keeps the same number of shares and still pays financing costs. The data alone cannot establish whether the exchange was closed.

第 8、17 页与[执行重放表](../evidence/execution.csv)。持股数不动，权重可变。下次交易按各自账户的新净值重算。仅对没有实质换手约束的四组重放。

## 26　四种设定下双倍成本都选 C，为什么十个种子里有六次选 J？

The four cases use one fixed seed and 252 returns per window. They change the risk estimator and the trading rule. All four crossings lie just below two. The ten-seed comparison keeps the baseline method fixed and changes only forecast noise. Six crossings are above two, so joint protection wins in those six cases.

第 16、17 页与[补充复核](../docs/replication-audit.md)。种子 1 下，二阶矩加重复行不下单时，C 的加权损失只低 0.00247 个百分点。比较基于同一段历史。
