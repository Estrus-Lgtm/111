import jinja2
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(page_title="个人理财与贷款决策助手", layout="wide")

st.title("💰 个人理财与贷款决策助手")
st.markdown("帮助您比较不同储蓄、贷款、分期付款或教育投资方案，判断哪种资金安排更有利。")

tab1, tab2, tab3, tab4 = st.tabs(["储蓄计算", "贷款计算", "方案比较", "敏感性分析"])

with tab1:
    st.header("🏦 储蓄计算")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("一次性存款")
        initial_principal = st.number_input("初始本金（万元）", min_value=0.0, value=10.0, step=1.0)
        annual_rate = st.number_input("年利率（%）", min_value=0.0, max_value=20.0, value=4.0, step=0.1)
        years = st.number_input("投资年限（年）", min_value=1, max_value=50, value=10)
        compound_freq = st.selectbox("复利频率", ["年复利", "半年复利", "季度复利", "月复利"], index=0)
        
        freq_dict = {"年复利": 1, "半年复利": 2, "季度复利": 4, "月复利": 12}
        freq = freq_dict[compound_freq]
        
        future_value_lump = initial_principal * ((1 + annual_rate/100/freq) ** (years * freq))
        st.metric("未来终值", f"{future_value_lump:.2f} 万元")
        
        present_value = initial_principal
        st.metric("当前现值", f"{present_value:.2f} 万元")
    
    with col2:
        st.subheader("定期存款（年金）")
        annual_deposit = st.number_input("每年存入金额（万元）", min_value=0.0, value=2.0, step=0.5)
        annual_rate_annuity = st.number_input("年利率（%）", min_value=0.0, max_value=20.0, value=4.0, step=0.1, key="annuity_rate")
        years_annuity = st.number_input("投资年限（年）", min_value=1, max_value=50, value=10, key="annuity_years")
        deposit_type = st.selectbox("存款类型", ["期初存款（年金到期）", "期末存款（普通年金）"], index=1)
        
        rate = annual_rate_annuity / 100
        if deposit_type == "期末存款（普通年金）":
            future_value_annuity = annual_deposit * ((1 + rate)**years_annuity - 1) / rate
        else:
            future_value_annuity = annual_deposit * ((1 + rate)**years_annuity - 1) / rate * (1 + rate)
        
        st.metric("未来终值", f"{future_value_annuity:.2f} 万元")
        
        total_deposited = annual_deposit * years_annuity
        interest_earned = future_value_annuity - total_deposited
        st.metric("累计存入", f"{total_deposited:.2f} 万元")
        st.metric("累计利息", f"{interest_earned:.2f} 万元")

    if st.checkbox("考虑通货膨胀"):
        inflation_rate = st.slider("通货膨胀率（%）", min_value=0.0, max_value=10.0, value=2.5, step=0.1)
        real_rate = (1 + annual_rate/100) / (1 + inflation_rate/100) - 1
        real_future_value = future_value_lump / ((1 + inflation_rate/100) ** years)
        st.write(f"**实际利率**: {real_rate*100:.2f}%")
        st.write(f"**考虑通胀后的实际终值**: {real_future_value:.2f} 万元（相当于当前购买力）")

with tab2:
    st.header("💳 贷款计算")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("贷款信息")
        loan_amount = st.number_input("贷款金额（万元）", min_value=1.0, value=100.0, step=1.0)
        loan_rate = st.number_input("贷款利率（%）", min_value=0.0, max_value=20.0, value=4.2, step=0.1)
        loan_years = st.number_input("还款年限（年）", min_value=1, max_value=30, value=20)
    
    with col2:
        st.subheader("提前还款选项")
        enable_prepayment = st.checkbox("考虑提前还款")
        prepayment_year = st.number_input("提前还款年份", min_value=1, max_value=loan_years-1, value=5, disabled=not enable_prepayment)
        prepayment_amount = st.number_input("提前还款金额（万元）", min_value=1.0, value=20.0, step=1.0, disabled=not enable_prepayment)
    
    st.subheader("还款方案比较")
    repayment_methods = st.multiselect("选择还款方式", ["等额本息", "等额本金", "提前还款"], default=["等额本息", "等额本金"])
    
    monthly_rate = loan_rate / 100 / 12
    total_months = loan_years * 12
    
    results = {}
    
    if "等额本息" in repayment_methods:
        monthly_payment = loan_amount * monthly_rate * (1 + monthly_rate)**total_months / ((1 + monthly_rate)**total_months - 1)
        total_payment = monthly_payment * total_months
        total_interest = total_payment - loan_amount
        results["等额本息"] = {
            "每月还款": monthly_payment,
            "总还款额": total_payment,
            "总利息": total_interest
        }
    
    if "等额本金" in repayment_methods:
        monthly_principal = loan_amount / total_months
        total_interest_eq = sum([(loan_amount - monthly_principal * i) * monthly_rate for i in range(total_months)])
        total_payment_eq = loan_amount + total_interest_eq
        first_month_payment = monthly_principal + loan_amount * monthly_rate
        last_month_payment = monthly_principal + monthly_principal * monthly_rate
        results["等额本金"] = {
            "首月还款": first_month_payment,
            "末月还款": last_month_payment,
            "总还款额": total_payment_eq,
            "总利息": total_interest_eq
        }
    
    if "提前还款" in repayment_methods and enable_prepayment:
        prepayment_month = prepayment_year * 12
        
        remaining_principal = loan_amount * (1 + monthly_rate)**prepayment_month - monthly_payment * ((1 + monthly_rate)**prepayment_month - 1) / monthly_rate
        remaining_principal_after = remaining_principal - prepayment_amount
        
        remaining_months = total_months - prepayment_month
        new_monthly_payment = remaining_principal_after * monthly_rate * (1 + monthly_rate)**remaining_months / ((1 + monthly_rate)**remaining_months - 1)
        
        total_payment_pre = monthly_payment * prepayment_month + prepayment_amount + new_monthly_payment * remaining_months
        total_interest_pre = total_payment_pre - loan_amount
        interest_saved = results.get("等额本息", {}).get("总利息", total_interest) - total_interest_pre
        
        results["提前还款"] = {
            "提前还款前月供": monthly_payment,
            "提前还款后月供": new_monthly_payment,
            "总还款额": total_payment_pre,
            "总利息": total_interest_pre,
            "节省利息": interest_saved
        }
    
    if results:
        df = pd.DataFrame(results).T
        df_formatted = df.round(2)
        st.dataframe(df_formatted)
        
        best_option = min(results.keys(), key=lambda x: results[x]["总利息"])
        st.success(f"**推荐方案**: {best_option}（总利息最少）")

with tab3:
    st.header("📊 方案比较")
    st.subheader("储蓄方案对比")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**方案A：一次性存款**")
        a_principal = st.number_input("初始本金（万元）", min_value=0.0, value=15.0, step=1.0, key="a_principal")
        a_rate = st.number_input("年利率（%）", min_value=0.0, max_value=20.0, value=4.0, step=0.1, key="a_rate")
    with col2:
        st.write("**方案B：定期存款**")
        b_deposit = st.number_input("每年存入金额（万元）", min_value=0.0, value=2.0, step=0.5, key="b_deposit")
        b_rate = st.number_input("年利率（%）", min_value=0.0, max_value=20.0, value=4.0, step=0.1, key="b_rate")
    
    compare_years = st.slider("比较年限（年）", min_value=1, max_value=30, value=10)
    
    a_fv = a_principal * (1 + a_rate/100) ** compare_years
    b_fv = b_deposit * ((1 + b_rate/100)**compare_years - 1) / (b_rate/100)
    
    st.subheader("比较结果")
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("方案A终值", f"{a_fv:.2f} 万元")
    with col_b:
        st.metric("方案B终值", f"{b_fv:.2f} 万元")
    
    if a_fv > b_fv:
        st.success(f"**方案A更优**，{compare_years}年后比方案B多 {a_fv - b_fv:.2f} 万元")
    else:
        st.success(f"**方案B更优**，{compare_years}年后比方案A多 {b_fv - a_fv:.2f} 万元")
    
    years_range = np.arange(1, compare_years + 1)
    a_values = a_principal * (1 + a_rate/100) ** years_range
    b_values = b_deposit * ((1 + b_rate/100)**years_range - 1) / (b_rate/100)
    
    plt.figure(figsize=(10, 5))
    plt.plot(years_range, a_values, label=f"方案A（一次性存{a_principal}万）", marker='o')
    plt.plot(years_range, b_values, label=f"方案B（每年存{b_deposit}万）", marker='s')
    plt.xlabel("年份")
    plt.ylabel("终值（万元）")
    plt.title("储蓄方案终值对比")
    plt.legend()
    plt.grid(True)
    st.pyplot(plt)

with tab4:
    st.header("📈 敏感性分析")
    st.subheader("利率变化对储蓄终值的影响")
    
    base_principal = st.number_input("初始本金（万元）", min_value=0.0, value=10.0, step=1.0, key="sensi_principal")
    base_years = st.number_input("投资年限（年）", min_value=1, max_value=30, value=10, key="sensi_years")
    
    rate_min = st.slider("最低利率（%）", min_value=0.0, max_value=10.0, value=2.0, step=0.5)
    rate_max = st.slider("最高利率（%）", min_value=0.0, max_value=20.0, value=8.0, step=0.5)
    
    rates = np.linspace(rate_min, rate_max, 20)
    fv_values = base_principal * (1 + rates/100) ** base_years
    
    plt.figure(figsize=(10, 5))
    plt.plot(rates, fv_values, 'b-', linewidth=2)
    plt.xlabel("年利率（%）")
    plt.ylabel("终值（万元）")
    plt.title(f"本金{base_principal}万元，投资{base_years}年的终值敏感性分析")
    plt.grid(True)
    st.pyplot(plt)
    
    st.subheader("贷款利率变化对月供的影响")
    loan_amt = st.number_input("贷款金额（万元）", min_value=10.0, value=100.0, step=10.0, key="sensi_loan")
    loan_yrs = st.number_input("贷款年限（年）", min_value=1, max_value=30, value=20, key="sensi_loan_years")
    
    loan_rates = np.linspace(3.0, 8.0, 20)
    monthly_payments = []
    
    for r in loan_rates:
        mr = r / 100 / 12
        tm = loan_yrs * 12
        mp = loan_amt * mr * (1 + mr)**tm / ((1 + mr)**tm - 1)
        monthly_payments.append(mp)
    
    plt.figure(figsize=(10, 5))
    plt.plot(loan_rates, monthly_payments, 'r-', linewidth=2)
    plt.xlabel("贷款利率（%）")
    plt.ylabel("月供（万元）")
    plt.title(f"贷款{loan_amt}万元，{loan_yrs}年期的月供敏感性分析")
    plt.grid(True)
    st.pyplot(plt)

st.sidebar.header("📋 使用说明")
st.sidebar.markdown("""
**储蓄计算**：计算一次性存款和定期存款的未来终值，支持考虑通货膨胀。

**贷款计算**：比较等额本息、等额本金和提前还款三种还款方式，推荐最优方案。

**方案比较**：对比不同储蓄方案的优劣，帮助做出投资决策。

**敏感性分析**：分析利率变化对储蓄终值和贷款月供的影响。
""")

st.sidebar.header("📚 理论基础")
st.sidebar.markdown("""
- **货币时间价值**：资金在不同时间点的价值不同
- **复利计算**：利息再投资产生的收益
- **年金计算**：定期等额收付的系列款项
- **NPV（净现值）**：将未来现金流折算为现值
- **IRR（内部收益率）**：使净现值为零的折现率
""")

st.sidebar.header("💡 决策建议")
st.sidebar.markdown("""
1. 储蓄时优先选择复利频率高的产品
2. 贷款时等额本金前期还款压力大但总利息少
3. 提前还款可显著节省利息支出
4. 高利率环境下减少贷款，低利率环境下可适当增加贷款
""")