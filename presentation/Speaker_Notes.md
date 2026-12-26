# 三人排练与逐页英文讲稿

建议试排 15 分钟，每人 5 分钟，含停顿和交接。A 为 OuDaisong（第 1–7 页），B 为 WangYiming（第 8–12 页），C 为 Guoyuhong（第 13–17 页）。时间为排练预算，正式时长以课程通知为准。

## 1 · A · 25 秒 · Mean and Covariance Uncertainty in Robust Portfolio Optimization

直接提问，点明同一压力风险上限下的两种做法。

Suppose a portfolio exceeds its risk limit. We could reduce every position by the same fraction, or we could solve the allocation problem again. Would those choices lead to similar outcomes? We test that question in a controlled simulation.

## 2 · A · 30 秒 · How closely does realized risk track the target?

指向 10%、14.47% 和 9.03%，区分预测与实现。

The first bar, at ten percent, is a limit on forecast volatility. The basic portfolio realized fourteen point four seven percent. Protecting both expected returns and covariances brought that down to nine point zero three. We first separate these two adjustments, then compare reoptimization with a proportional cut.

## 3 · A · 45 秒 · Portfolio choice under a volatility constraint

式（1）到（2）。先说明方向由正向共线确定，风险上限再确定规模。

In Equation one, stock weights are w and cash absorbs the remaining budget. The factor B describes covariance. Apply Cauchy–Schwarz after weighting the forecast by the inverse square root of covariance and the portfolio by its square root. Equality fixes the direction of the optimal portfolio. The binding risk constraint sets its size. Small estimated risks can therefore support very large offsetting positions.

## 4 · A · 40 秒 · Worst-case expected return

式（3）。解释多头、空头对应的最坏误差，以及等半径如何惩罚总杠杆。

For a long position, the most damaging forecast error is negative. For a short position, it is positive. A box allows both errors at once. Summing them gives Equation three. When every asset has the same error radius, the penalty is proportional to gross exposure. Here short selling and residual cash let that exposure change.

## 5 · A · 55 秒 · Worst-case variance and attainment

式（4）和（5）。上界与可达性都要讲，说明秩一扰动满足半正定要求。

For covariance uncertainty, first bound each contribution to variance by the absolute positions and the two individual volatilities. That gives Equation four. To reach this bound, give each volatility the sign of its stock position. Multiply that vector by its transpose and scale it by eta. The resulting matrix is positive semidefinite and respects every entrywise bound. Adding its contribution to nominal variance gives the worst-case risk in Equation five. We will use both parts of this formula.

## 6 · A · 45 秒 · Equivalent second-order cone program

式（6）。解释辅助变量收紧为什么可行，风险取等的条件见第 19 页。

In Equation six, each entry of u bounds the absolute value of a stock weight. The cone combines nominal exposure and the extra term for covariance uncertainty. Tightening u to the absolute weights keeps the solution feasible and can only improve or preserve the objective. With unrestricted residual cash and a positive optimum, the risk limit binds. Otherwise we could scale up and improve the objective. Slide nineteen gives the formal proof.

## 7 · A · 60 秒 · Can we just scale down the basic portfolio?

式（7）。先说同一天所有股票乘同一系数，再说现金补足。强调每天重新计算，交给 B。

Here is our control. Start with the basic stock weights b. Multiply every stock weight by the same nonnegative number k and leave the rest in cash. Both terms inside the square root scale by k squared, so risk scales by k. Equation seven keeps the largest feasible fraction, capped at one. If stressed risk is twenty percent and the budget is ten, we keep half of every position. We repeat this calculation each day. Reoptimization can also change relative positions. WangYiming will compare the two choices.

## 8 · B · 55 秒 · Data and construction of the return forecast

式（8）。明确未来五日信号、幸存者偏差、相同噪声和成本。

We have seventy-four stocks and four thousand four hundred and thirty-six rebalance dates. Covariance uses past observations. The forecast in Equation eight uses the next five returns, adds Gaussian noise and uses a full-sample variance estimate. Within each seed all rules share the same forecast. We account for spreads, cash interest and short financing. The signal looks ahead and the stock panel contains survivors, so these simulations compare allocation rules under artificial inputs.

## 9 · B · 45 秒 · Replication at the reported precision

原论文表 1 有 48 项，39 项按原精度一致。第 20 页备查，避免声称全部复现。

We replicated eight published strategies with six metrics each. Thirty-nine of the forty-eight entries match at the printed precision. All six basic portfolio entries match. For joint protection, turnover is the only discrepancy. The largest drawdown difference occurs under the turnover limit and persists with tighter solver tolerances. Slide twenty lists all nine discrepancies. We now turn to our own comparisons.

## 10 · B · 55 秒 · A two-by-two experiment

原四组独立于缩仓对照。指出第一行和第三行配对，第二行和第四行配对。

We independently switch mean protection and covariance protection on or off. The mean radius is the twentieth percentile of absolute forecasts. Covariance protection uses a coefficient of zero point zero two. All four optimized rules have a ten percent annual risk budget. We then create two separate controls. We scale the basic portfolio to compare it with covariance protection alone. We scale the mean-only portfolio to compare it with joint protection. Each pair keeps the same mean penalty.

## 11 · B · 60 秒 · How covariance protection changes volatility

从左向右读第 11 页。解释 5.70、4.90、0.80 个百分点，给下一页缩仓对照提出问题。

Read the solid line from left to right. With no mean protection, covariance protection lowers volatility from fourteen point four seven to eight point seven seven percent. That is a decline of five point seven percentage points. On the dashed line the decline is four point nine points. The difference is zero point eight, using unrounded data. The lines cross because adding mean protection slightly raises volatility on the right. First, though, could we achieve the same result by simply shrinking the original portfolio?

## 12 · B · 85 秒 · Scaling and reoptimization at the same limit

第 12 页按上下两对读。先固定 10% 压力约束，再对比波动、回撤和超标率。十个种子的差值见第 30 页。

All four rows now use the same stressed risk budget. Focus on the top pair. On average we kept about forty-two percent of each basic stock position. It realized just five point nine five percent volatility and never exceeded ten percent in a rolling window. But its largest peak-to-trough loss was almost fifty percent. Reoptimization brought volatility closer to target and reduced that drawdown to about twenty-seven percent. It also exceeded the target more often. The lower pair repeats the comparison with a mean penalty. Both pairs showed smaller gaps and smaller drawdowns after reoptimization in all ten seeds. We recalculated trades and financing for each path. Guoyuhong will explain how the optimizer uses the risk budget.

## 13 · C · 80 秒 · Can lower leverage allow more nominal risk?

式（9）从两个最优性不等式推出，式（10）由两个取等的风险预算相减。第 21 页有反例。

Now compare covariance protection alone, C, with joint protection, J. The two portfolios can choose each other's weights. C maximizes forecast return, so its return advantage is nonnegative. J maximizes return after a common penalty on gross exposure. Rearranging its optimality inequality gives the upper bound in Equation nine. Gross exposure therefore cannot increase. But Equation ten involves exposure weighted by individual stock volatilities. When that weighted exposure falls, the same stressed budget leaves room for more nominal variance. We saw nominal risk rise in all but one of forty-four thousand three hundred and sixty paired comparisons. Slide twenty-one shows the exception. Realized volatility is still an empirical outcome.

## 14 · C · 55 秒 · Why does joint protection track risk more closely?

第 14 页只比较 C 和 J。平均偏差分母包含全部窗口，避免把比例和百分点混淆。

From here on we compare the two reoptimized portfolios. With covariance protection alone, fewer windows exceed ten percent. Joint protection gets closer to target in nearly seventy-eight percent of windows. To reconcile those findings, count the shortfalls and the excesses separately, including zeros. Joint protection reduces the average shortfall by about sixteen hundredths of a point and adds about nine hundredths above target. The net improvement is small. Adjacent windows share two hundred and fifty-one returns.

## 15 · C · 60 秒 · How costly is excess risk?

式（12）和（13）。指图中交点，说明这是两条已实现路径的事后选择。

Suppose that a point below target costs one unit, and a point above costs lambda units. Each portfolio gives a line. Its intercept is average undershooting and its slope is average overshooting. The joint portfolio starts lower but rises faster. Equating the lines gives a crossing near one point eight three. With equal costs, joint protection wins. If excess risk costs twice as much, covariance protection alone wins for this seed and window. We are evaluating two fixed paths. We have not estimated investor preferences.

## 16 · C · 55 秒 · Forecast noise and window length

解释表头等权与正文双倍成本的区别。交点范围 1.799–4.452，不外推为普遍阈值。

The crossing changes with the forecast noise. With a two hundred and fifty-two day window it ranges from one point eight to about four point five. Under equal costs, joint protection gives a smaller gap in all ten seeds. At double cost it wins in six. Even for seed one, lengthening the window to five hundred and four days changes the choice. These ten simulations all use the same history of market returns.

## 17 · C · 50 秒 · Is 10\% a ceiling or a target?

用上限和目标收尾，主动交代模拟边界。第 18 页是文献，后面为答辩。

Our answer depends on the mandate. If the only concern is exceeding ten percent, proportional scaling kept the basic portfolio below that ceiling in every rolling window. If the aim is to track ten percent closely, reoptimization helped in both comparisons and also reduced drawdown. Adding mean protection improved tracking further, at the cost of more exceedances. Future information, survivorship and omitted market impact limit these conclusions to our simulation. Thank you. We welcome questions.

# 附页索引

第 18 页文献，第 19 页 KKT，第 20 页九项复现差异，第 21 页风险预算与例外，第 22 页原四组回撤，第 23 页软约束，第 24 页换手惩罚，第 25 页调参，第 26 页年度波动率，第 27 页杠杆基准，第 28 页年度交互，第 29 页参数敏感性，第 30 页十个种子的缩仓对照。

# 答辩准备

## 1　为什么基础模型满足约束，波动率还会超过 10%？

The constraint acts on the forecast covariance at each decision. Realized returns can depart from that estimate. The basic portfolio reached 9.33 times gross leverage, making those errors costly.

报告式（1）与表 4。区分当日预测与事后收益序列。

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

第 27 页及报告表 2。杠杆上限是原论文基准之一，和当天按比例缩仓的控制组定义不同。

## 7　39/48 能否算完整复现？

It is a count of rounded cells. Nine still differ, including turnover-limited drawdown at 24.45% versus 25.0%. The gap survived tighter tolerances.

报告附录 C。不要把舍入一致率解释成正确率。

## 8　为什么换手惩罚差一倍？

The paper and fixed-parameter script give different coefficients. Keeping the same turnover units, halving the penalty lifts annual turnover from 28.03 to 88.88. A unit conversion is possible, but the historical reason is unverified.

报告表 7、第 24 页。区分解释假说和测试结果。

## 9　为何独立调参和回放不同？

Trial three changes the sign of the training improvement. The CVXPY run selects trial 26 and stops at trial 34. The selected test Sharpe ratio is 4.516, compared with 5.985 for the replay.

第 25 页与报告表 7 后的调参分析。单窗口分数和全期夏普比率分开讲。

## 10　这些收益能用来实盘吗？

No. The signal uses future returns, the stock universe has survivorship bias and the cost model omits impact. The exercise compares optimizers conditional on common artificial inputs.

报告方法与局限小节。必须主动披露合成信号。

## 11　为何有 252 和 260.95 两种年化口径？

The four hard-budget runs and the reported performance use observed rows per elapsed year. The soft model sets daily penalties using 252. The rolling diagnostic uses 252 observations for window length and the observed factor for annualization.

报告方法小节。区分窗口长度、目标和绩效折算。

## 12　滚动窗口这么多，能说差异显著吗？

Adjacent windows share 251 returns. We use the frequencies descriptively. Ten noise draws share the same historical returns. Statistical inference would also need to account for dependence.

第 14–16 页及报告表 4–6。滚动统计和配对种子均不提供独立市场样本。

## 13　为什么 1.834 不是通用阈值？

Subtract the two losses and set the difference to zero. The intercept advantage divided by the extra slope is 1.834 at seed one with 252 returns. The same calculation gives 2.499 with 504 returns.

式（12）和（13），第 15、16 页。交点只回答 C 和 J 在固定路径上的比较。

## 14　风险预算一定用满吗？

Positive homogeneity gives f equal to the multiplier times risk at an optimum. If the optimal value is positive, complementary slackness forces the risk limit to bind. Zero exposure can be optimal when every forecast lies inside its mean radius.

报告附录 B，第 19 页。

## 15　交互效应为正意味着什么？

Adding mean protection reduces volatility less, or raises it more, with covariance protection active. This statement concerns a difference of effects and does not determine which rule has lower tracking loss.

第 11、28 页及报告式（14）。交互项衡量条件效应之差。

## 16　新增实验后究竟有多少条路径？

Ten seeds times four optimized rules give forty baseline paths. Twelve additional radius settings bring the count to fifty-two. Two daily scaling controls per seed add twenty paths without new optimizer solves. The scaling table reuses the forty baseline paths, so the combined study has seventy-two distinct paths.

第 10、12、29、30 页，报告附录 A。52 + 20 = 72，缩仓明细的 60 行中有 40 行与原表重复。

## 17　为什么十个种子仍不能证明统计显著？

They resample artificial forecast noise while all policies face the same market history. The experiment checks simulation sensitivity. It does not identify uncertainty across independent market histories.

第 16 页，区分噪声与市场路径。

## 18　压力风险 24.13% 与实际波动率 14.47% 有何区别？

The first averages daily worst-case risk forecasts for the basic holdings under a specified uncertainty set. The second is the annualized standard deviation of realized daily portfolio returns.

第 21 页，压力情景不是对实际波动的点预测。

## 19　为什么每天乘一个系数就能满足压力风险约束？

For nonnegative k both variance terms scale by k squared, so volatility scales by k. We keep the largest feasible fraction up to one. If the original portfolio is already within budget, including at zero risk, the rule leaves the weights unchanged. Cash takes the residual.

第 7 页，式（7）。同一天所有股票共用一个系数，第二天重新计算。

## 20　怎样保证缩仓对照与重新优化之间的比较公平？

We pair the scaled basic rule with covariance-only optimization, and the scaled mean-only rule with joint optimization. Each pair shares forecasts, the mean penalty, a stressed risk limit and execution assumptions. Leverage, trading costs and nominal risk can differ. The results compare complete allocation policies.

第 12、30 页与报告表 5。没有固定杠杆，无法把全部差异归因于持仓方向。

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

第 13、21 页。44,360 次总杠杆下降，44,359 次名义风险上升。后一个数字是样本观察。
