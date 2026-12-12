<sub>🌐 [English](../../foundations/machine-learning.md) · **简体中文** · [日本語](../../ja/foundations/machine-learning.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../foundations/machine-learning.md)为准。

<sub>[基础知识](README.md)</sub>

# 🤖 交易者的机器学习（不自欺版）

机器学习在金融中既强大又危险：市场噪声大，数据有限，未来也不像过去。关键技能不是花哨的模型，而是**验证**。

---

## 核心问题：信噪比

在图像识别中信号很强。在收益预测中，可预测的部分非常小（1% 的 R² 都可能很有价值）。灵活的模型会欣然记住噪声。

## 偏差–方差权衡

- **高偏差：**太简单，错过真实结构（欠拟合）。
- **高方差：**太灵活，拟合了噪声（过拟合）。
- 金融通常更惩罚方差，所以偏好简单、带正则化的模型。

📘 [第 08 课 · 最小二乘与 kNN](https://hft.md/learn/least-squares-vs-knn/) · [第 09 课 · 偏差–方差](https://hft.md/learn/bias-variance/)

## 正则化

Ridge（L2）把系数向零收缩；Lasso（L1）把很多系数直接设为零（特征选择）。二者都用一点偏差换来大幅降低的方差。

📘 [第 11 课 · Ridge 与 Lasso](https://hft.md/learn/regularization/) · [Ridge](https://hft.md/formulas/regression/ridge/) · [Lasso](https://hft.md/formulas/regression/lasso/)

## PCA

在许多相关序列中，找出解释大部分变化的少数几个方向（例如数百只股票背后的「市场」「行业」「利率」因子）。用于[统计套利](../strategies/equities/pca-statistical-arbitrage.md)、收益率曲线建模和风险模型。

📘 [第 12 课 · PCA（3D）](https://hft.md/learn/pca/)

## 正确的验证方式

| ❌ 错误 | ✅ 正确 |
|---|---|
| 在时间序列上用随机 K 折交叉验证 | **滚动前推**或**清除 + 禁运**的交叉验证 |
| 用未来数据计算特征（全样本 z 分数） | 只用扩展/滚动窗口 |
| 在测试集上调参，然后报告测试集结果 | 训练 / 验证 / 从未碰过的测试集分开 |
| 训练和测试的标签重叠 | 清除重叠样本 + 禁运 |
| 报告准确率 | 报告**扣除成本后**的盈亏、夏普、换手率 |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%95%99%E6%88%91%E4%BA%A4%E6%98%93%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E6%A8%A1%E5%9E%8B%E7%9A%84%E6%BB%9A%E5%8A%A8%E5%89%8D%E6%8E%A8%E9%AA%8C%E8%AF%81%E5%92%8C%E6%B8%85%E9%99%A4%E5%BC%8F%20K%20%E6%8A%98%E4%BA%A4%E5%8F%89%E9%AA%8C%E8%AF%81%E3%80%82%E8%A7%A3%E9%87%8A%E4%B8%BA%E4%BB%80%E4%B9%88%E9%9A%8F%E6%9C%BA%20K%20%E6%8A%98%E4%BC%9A%E5%9C%A8%E6%97%B6%E9%97%B4%E5%BA%8F%E5%88%97%E4%B8%8A%E6%B3%84%E9%9C%B2%E4%BF%A1%E6%81%AF%EF%BC%8C%E7%84%B6%E5%90%8E%E5%86%99%20Python%EF%BC%88scikit-learn%20%2B%20pandas%EF%BC%89%EF%BC%8C%E7%94%A8%205%20%E4%B8%AA%E6%BB%9E%E5%90%8E%E7%89%B9%E5%BE%81%E8%AE%AD%E7%BB%83%E5%B2%AD%E5%9B%9E%E5%BD%92%E9%A2%84%E6%B5%8B%E4%B8%8B%E5%91%A8%E6%94%B6%E7%9B%8A%EF%BC%8C%E5%81%9A%E6%BB%9A%E5%8A%A8%E5%89%8D%E6%8E%A8%E8%AF%84%E4%BC%B0%EF%BC%8C%E5%B9%B6%E6%8A%A5%E5%91%8A%E6%89%A3%E9%99%A4%2010%20%E4%B8%AA%E5%9F%BA%E7%82%B9%E6%88%90%E6%9C%AC%E5%90%8E%E7%9A%84%E6%A0%B7%E6%9C%AC%E5%A4%96%E5%A4%8F%E6%99%AE%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 一个靠谱的机器学习研究循环

1. 从一个不用机器学习的**基线**开始（例如简单的动量规则）。
2. 一次加入一类特征；每一类都必须有经济逻辑。
3. 先用带正则化的线性模型。只有线性模型明显有效时才尝试树模型/提升方法。
4. 滚动前推、扣除成本，与基线比较。如果机器学习在样本外跑不赢基线，就保留基线。

## 延伸阅读

- López de Prado，*Advances in Financial Machine Learning*（Wiley，2018）
- Jansen，*Machine Learning for Algorithmic Trading*（Packt，第 2 版，2020）
- 更多见[书籍](../learn/books.md)和 [hft.md 量化书架](https://hft.md/quant-books/)

---

**下一页：**[🎢 期权数学 →](options-math.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/machine-learning.md) · **简体中文** · [日本語](../../ja/foundations/machine-learning.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
