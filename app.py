import os
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# =========================
# 1. 基础设置
# =========================
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
FIG_DIR = BASE_DIR / "figures"

st.set_page_config(
    page_title="EGFR 小分子抑制剂虚拟筛选平台",
    page_icon="🧬",
    layout="wide"
)


# =========================
# 2. 工具函数
# =========================
def load_csv(filename):
    file_path = DATA_DIR / filename
    if file_path.exists():
        return pd.read_csv(file_path)
    return None


def show_image(filename, caption=None, width=None):
    img_path = FIG_DIR / filename
    if img_path.exists():
        if width is None:
            st.image(str(img_path), caption=caption, width="stretch")
        else:
            st.image(str(img_path), caption=caption, width=width)
    else:
        st.info(f"未找到图片：{filename}")


def section_title(title, desc=None):
    st.markdown(f"## {title}")
    if desc:
        st.write(desc)


def metric_card(label, value):
    st.metric(label, value)


# =========================
# 3. 读取数据
# =========================
activity_df = load_csv("egfr_activity_dataset_clean.csv")
generated_df = load_csv("generated_molecules.csv")
prop_df = load_csv("molecular_properties.csv")
passed_prop_df = load_csv("molecular_properties_passed.csv")
qsar_perf_df = load_csv("qsar_model_performance.csv")
qsar_pred_df = load_csv("qsar_generated_predictions.csv")
docking_df = load_csv("moe_docking_best_pose.csv")
final_df = load_csv("final_candidate_ranking.csv")
top10_df = load_csv("top10_final_candidates.csv")
summary_df = load_csv("result_summary.csv")


# =========================
# 4. 侧边栏
# =========================
st.sidebar.title("EGFR CADD 平台")
page = st.sidebar.radio(
    "选择页面",
    [
        "首页",
        "靶点与口袋",
        "活性分子库",
        "分子生成",
        "性质评价",
        "QSAR 模型",
        "MOE 分子对接",
        "最终候选分子",
        "项目总结"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("本平台用于展示 EGFR 小分子抑制剂虚拟筛选流程。")
st.sidebar.write("流程包括：靶点准备、活性分子库、SMILES 生成、性质评价、QSAR、MOE 对接和最终排名。")


# =========================
# 5. 首页
# =========================
if page == "首页":
    st.title("基于 MOE 与 SMILES 生成模型的 EGFR 小分子抑制剂虚拟筛选平台")

    st.write(
        "本网站展示计算机辅助药物设计大作业的完整流程。"
        "实验以 EGFR 为靶点，结合 ChEMBL 活性数据、SMILES 生成模型、RDKit 性质评价、QSAR 模型和 MOE 分子对接，"
        "筛选潜在 EGFR 小分子抑制剂。"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("清洗后活性数据", len(activity_df) if activity_df is not None else "NA")
    with col2:
        metric_card("生成候选分子", len(generated_df) if generated_df is not None else "NA")
    with col3:
        metric_card("类药性通过分子", len(passed_prop_df) if passed_prop_df is not None else "NA")
    with col4:
        metric_card("MOE 对接候选分子", len(docking_df) if docking_df is not None else "NA")

    st.markdown("### 实验整体流程")

    st.write(
        "1. EGFR 受体结构准备与结合口袋识别\n\n"
        "2. ChEMBL EGFR 活性分子库建立\n\n"
        "3. SMILES-GPT / Transformer 分子生成\n\n"
        "4. RDKit 分子性质评价和类药性筛选\n\n"
        "5. QSAR 活性预测模型构建\n\n"
        "6. MOE Docking 分子对接\n\n"
        "7. 综合 docking score、QSAR 活性和 QED 评分筛选最终候选分子"
    )

    show_image("site2_binding_pocket.png", "EGFR Site 2 结合口袋")


# =========================
# 6. 靶点与口袋
# =========================
elif page == "靶点与口袋":
    section_title(
        "靶点准备与结合口袋识别",
        "本实验选择 EGFR 作为药物设计靶点，使用 PDB 结构 4WKQ 作为受体基础。"
    )

    st.write(
        "在 MOE 中对 EGFR 结构进行去水、保留共晶配体、Protonate 3D 质子化和 Partial Charges 电荷分配。"
        "随后利用 Site Finder 识别潜在结合口袋，选择包含 LEU718、LYS745、GLU762、THR790、MET793 等残基的 Site 2 作为对接口袋。"
    )

    col1, col2 = st.columns(2)

    with col1:
        show_image("site2_binding_pocket.png", "Site 2 结合口袋 dummy atoms")

    with col2:
        show_image("dock010_ligand_with_site2.png", "DOCK_010 与 Site 2 口袋位置关系")

    st.markdown("### 受体准备步骤")
    st.write(
        "- 打开 4WKQ EGFR-gefitinib 复合物结构\n"
        "- 去除水分子，保留共晶配体\n"
        "- 使用 Protonate 3D 补氢并优化质子化状态\n"
        "- 使用 Partial Charges 分配部分电荷\n"
        "- 使用 Site Finder 识别结合口袋\n"
        "- 选择 Site 2 作为后续对接区域"
    )


# =========================
# 7. 活性分子库
# =========================
elif page == "活性分子库":
    section_title(
        "EGFR 活性分子库建立",
        "从 ChEMBL 获取 EGFR 相关 IC50 数据，并进行 SMILES 标准化、单位统一和重复结构处理。"
    )

    if activity_df is not None:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("有效分子数", len(activity_df))
        with col2:
            if "Label" in activity_df.columns:
                st.metric("活性分子", int((activity_df["Label"] == 1).sum()))
        with col3:
            if "Label" in activity_df.columns:
                st.metric("弱活性分子", int((activity_df["Label"] == 0).sum()))

        st.markdown("### 活性数据预览")
        st.dataframe(activity_df.head(30), use_container_width=True)

        if "pIC50" in activity_df.columns:
            fig = px.histogram(
                activity_df,
                x="pIC50",
                nbins=40,
                title="EGFR 活性分子 pIC50 分布"
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("未找到 egfr_activity_dataset_clean.csv")


# =========================
# 8. 分子生成
# =========================
elif page == "分子生成":
    section_title(
        "SMILES 生成模型",
        "利用 EGFR 活性分子的 SMILES 序列训练基于 Transformer 的 SMILES 语言模型，并生成新的候选分子。"
    )

    if generated_df is not None:
        st.metric("生成候选分子数", len(generated_df))

        st.write(
            "模型共生成 10000 个原始 SMILES，经 RDKit 合法性检查、去重和相似性过滤后，得到 568 个候选分子。"
        )

        st.markdown("### 生成分子预览")
        st.dataframe(generated_df.head(30), use_container_width=True)

        if "Similarity_to_known_inhibitors" in generated_df.columns:
            fig = px.histogram(
                generated_df,
                x="Similarity_to_known_inhibitors",
                nbins=40,
                title="生成分子与已知 EGFR 抑制剂的相似性分布"
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("未找到 generated_molecules.csv")


# =========================
# 9. 性质评价
# =========================
elif page == "性质评价":
    section_title(
        "分子性质与类药性评价",
        "使用 RDKit 计算 MW、LogP、HBD、HBA、TPSA、RotBonds、QED、Lipinski、Veber 和 PAINS 等指标。"
    )

    if prop_df is not None:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("总分子数", len(prop_df))
        with col2:
            if "Lipinski_pass" in prop_df.columns:
                st.metric("Lipinski 通过", int(prop_df["Lipinski_pass"].sum()))
        with col3:
            if "Veber_pass" in prop_df.columns:
                st.metric("Veber 通过", int(prop_df["Veber_pass"].sum()))
        with col4:
            if "Druglike_pass" in prop_df.columns:
                st.metric("综合类药性通过", int(prop_df["Druglike_pass"].sum()))

        st.markdown("### 分子性质数据")
        st.dataframe(prop_df.head(30), use_container_width=True)

        cols_to_plot = [c for c in ["MW", "LogP", "TPSA", "QED"] if c in prop_df.columns]

        for col in cols_to_plot:
            fig = px.histogram(
                prop_df,
                x=col,
                nbins=40,
                title=f"{col} 分布"
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("未找到 molecular_properties.csv")


# =========================
# 10. QSAR 模型
# =========================
elif page == "QSAR 模型":
    section_title(
        "QSAR 模型训练与预测",
        "使用 Morgan Fingerprint 表征分子结构，并训练随机森林回归模型和分类模型。"
    )

    if qsar_perf_df is not None:
        st.markdown("### QSAR 模型性能")
        st.dataframe(qsar_perf_df, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        show_image("qsar_regression_scatter.png", "QSAR 回归模型真实值与预测值")

    with col2:
        show_image("qsar_classification_roc.png", "QSAR 分类模型 ROC 曲线")

    if qsar_pred_df is not None:
        st.markdown("### 生成分子的 QSAR 预测结果")
        st.dataframe(qsar_pred_df.head(30), use_container_width=True)

        if "predicted_pIC50" in qsar_pred_df.columns and "active_probability" in qsar_pred_df.columns:
            fig = px.scatter(
                qsar_pred_df,
                x="predicted_pIC50",
                y="active_probability",
                hover_data=["Generated_ID"] if "Generated_ID" in qsar_pred_df.columns else None,
                title="生成分子的预测 pIC50 与活性概率"
            )
            st.plotly_chart(fig, use_container_width=True)


# =========================
# 11. MOE 分子对接
# =========================
elif page == "MOE 分子对接":
    section_title(
        "MOE 分子对接",
        "选取 50 个候选分子进入 MOE Docking，以 EGFR Site 2 dummy atoms 作为对接区域。"
    )

    st.write(
        "对接参数：Placement 选择 Triangle Matcher，Rescoring 1 选择 London dG，"
        "Refinement 选择 Forcefield，Rescoring 2 选择 Affinity dG。"
        "最终获得 466 条 docking pose，并为每个分子保留最佳构象。"
    )

    if docking_df is not None:
        st.metric("最佳 pose 数量", len(docking_df))
        st.dataframe(docking_df.head(30), use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        show_image("top10_docking_score.png", "Top 10 候选分子 docking score")

    with col2:
        show_image("docking_vs_predicted_pic50.png", "Docking score 与 QSAR 预测 pIC50")

    st.markdown("### DOCK_010 对接构象与相互作用")

    col3, col4 = st.columns(2)

    with col3:
        show_image("dock010_binding_pose_clean.png", "DOCK_010 在 EGFR 结合口袋中的对接构象")

    with col4:
        show_image("dock010_ligand_interactions.png", "DOCK_010 与 EGFR 口袋残基相互作用")


# =========================
# 12. 最终候选分子
# =========================
elif page == "最终候选分子":
    section_title(
        "最终候选分子综合排名",
        "综合 MOE docking score、QSAR 活性概率、预测 pIC50 和 QED 类药性评分，对候选分子进行排序。"
    )

    if final_df is not None:
        st.markdown("### Top 10 候选分子")

        if top10_df is not None:
            st.dataframe(top10_df, use_container_width=True)
        else:
            st.dataframe(final_df.head(10), use_container_width=True)

        st.markdown("### 全部候选分子排名")
        st.dataframe(final_df, use_container_width=True)

        if "Docking_Score" in final_df.columns and "predicted_pIC50" in final_df.columns:
            fig = px.scatter(
                final_df,
                x="Docking_Score",
                y="predicted_pIC50",
                color="Final_Rank" if "Final_Rank" in final_df.columns else None,
                hover_data=["Docking_ID", "Generated_ID"] if "Generated_ID" in final_df.columns else None,
                title="最终候选分子：Docking Score 与预测 pIC50"
            )
            st.plotly_chart(fig, use_container_width=True)

        if len(final_df) > 0:
            top1 = final_df.iloc[0]

            st.markdown("### 最终推荐候选分子")
            st.success(f"综合排名第一的候选分子为：{top1.get('Docking_ID', 'NA')}")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Docking Score", round(top1.get("Docking_Score", 0), 4))
            with col2:
                st.metric("Predicted pIC50", round(top1.get("predicted_pIC50", 0), 4))
            with col3:
                st.metric("Active Probability", round(top1.get("active_probability", 0), 4))
            with col4:
                st.metric("QED", round(top1.get("QED", 0), 4))

            st.markdown("### Top1 SMILES")
            st.code(str(top1.get("SMILES", "")))
    else:
        st.error("未找到 final_candidate_ranking.csv")


# =========================
# 13. 项目总结
# =========================
elif page == "项目总结":
    section_title("项目总结")

    st.write(
        "本项目完成了一个较完整的 EGFR 小分子虚拟筛选流程。"
        "实验从 EGFR 受体结构出发，结合 ChEMBL 活性数据、SMILES 生成模型、分子性质评价、QSAR 预测和 MOE 分子对接，"
        "最终筛选出综合表现较好的候选分子。"
    )

    st.markdown("### 主要结果")

    st.write(
        "- 清洗后获得 10788 条 EGFR 活性分子数据。\n"
        "- SMILES 生成模型得到 568 个候选分子。\n"
        "- 495 个生成分子通过基本类药性筛选。\n"
        "- QSAR 分类模型 ROC-AUC 达到 0.9456。\n"
        "- MOE Docking 生成 466 条 docking pose。\n"
        "- DOCK_010 被筛选为综合排名第一的候选分子。"
    )

    st.markdown("### 实验意义")

    st.write(
        "本实验说明，将人工智能分子生成方法与传统结构基础药物设计流程结合，可以较系统地完成候选小分子的初步筛选。"
        "其中 SMILES 生成模型用于扩展候选分子空间，QSAR 模型用于快速预测活性，MOE Docking 则从结构层面评估分子与靶点口袋的结合情况。"
        "最终结果仍需要进一步分子动力学模拟和实验验证，但该流程可以为后续药物分子优化提供参考。"
    )