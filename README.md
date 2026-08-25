# CS329A 前三讲与 HW1 自学包

本目录把课程前三讲与用户收到的扩展版 HW1 整理为一套可独立阅读、可离线运行的材料。

## 阅读顺序

1. `01_前三讲详细笔记.md`：课程主线、公式、论文结论和概念辨析。
2. `02_HW1_讲解版.md`：逐题说明思路、易错点和推导路线。
3. `03_HW1_完整版.md`：可直接通读的完整书面答案，以及编程题的实验报告模板与离线结果。
4. `code/`：不依赖在线模型的核心实现与合成实验。

## 先说清楚作业对应关系

- Stanford 官网把 Lecture 1–3 列为 Course Overview、Test-time Compute Scaling、Robust Verification；Homework 1 在 Lecture 4 当天发布。因此“前三讲之后做第一份作业”的判断是正确的。
- 用户收到的 `HW1-推理时计算缩放与鲁棒验证.md` **不是 Stanford 官方公开 HW1 原文**。官方 Fall 2025 HW1 使用 AIME25，包含 zero-shot、majority voting、生成式 reward model、反馈式自改进和分析；收到的版本把相同主题扩展成 6 道理论题和 3 组大型实验。
- 本自学包按收到的扩展版作答；官方原版可在 [Stanford CS329A Homework 1](https://github.com/stanford-cs329a/cs329a-homework1-fall2025-public) 对照查看。

## 运行离线实验

```bash
cd cs329a-hw1-selfstudy
python3 -m unittest discover -s tests -v
python3 run_synthetic.py
```

运行后会在 `artifacts/` 生成 CSV、两张 SVG 曲线和摘要。代码只使用 Python 标准库。

## 关于真实模型实验

扩展版 2.1–2.3 要求约 200×256 次生成、训练 ORM/PRM、四个异质验证器和对抗搜索。没有模型权重/API、GPU、固定数据划分和采样缓存时，任何“真实准确率”都是编造。本包因此：

- 完整实现可验证的估计量、选择器、Math-Shepherd 标签、弱监督三元组估计、曲线拟合和模型 A/B 合成实验；
- 给出真实实验的完整协议、报告表和判据；
- 只报告实际运行的离线合成结果，不冒充 GSM8K/MATH 实验结果。
