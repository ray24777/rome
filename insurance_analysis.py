#!/usr/bin/env python3
"""
手机碎屏险分析程序
分析购买不同碎屏险（和不买保险）情况下的实际开销与碎屏概率的关系
"""

import random
import matplotlib.pyplot as plt
import numpy as np

# ====== 基础参数 ======
PHONE_PRICE = 6539

# 维修价格（无保险）
REPAIR_NO_INSURANCE = {
    'outer': 3000,   # 外屏
    'inner': 300,    # 内屏
}

# 维修价格（有保险）
REPAIR_WITH_INSURANCE = {
    'outer': 30,     # 外屏
    'inner': 199,   # 内屏
    'back': 30,     # 后壳
}

# 保险方案
INSURANCE_PLANS = {
    '12个月1次': {'price': 699, 'coverage': 1, 'duration_months': 12},
    '12个月2次': {'price': 999, 'coverage': 2, 'duration_months': 12},
    '24个月1次': {'price': 1099, 'coverage': 1, 'duration_months': 24},
    '24个月2次': {'price': 1399, 'coverage': 2, 'duration_months': 24},
}


# ====== Step 2: 期望成本计算函数 ======
def calculate_no_insurance_cost(outer_prob, inner_prob):
    """
    计算无保险的期望维修成本
    假设外屏和内屏碎裂是独立事件
    """
    return outer_prob * REPAIR_NO_INSURANCE['outer'] + inner_prob * REPAIR_NO_INSURANCE['inner']


def calculate_insured_cost(plan_name, outer_prob, inner_prob):
    """
    计算有保险的期望总成本
    考虑保险覆盖次数限制
    """
    plan = INSURANCE_PLANS[plan_name]
    premium = plan['price']
    max_coverage = plan['coverage']
    
    # 计算实际需要维修的次数（考虑保险覆盖上限）
    # 实际维修次数 = min(外屏维修次数 + 内屏维修次数, 保险覆盖次数)
    # 期望维修次数 = P_outer + P_inner，但受保险覆盖次数限制
    
    # 简化计算：期望维修次数 = min(P_outer + P_inner, 保险覆盖次数)
    expected_repairs = min(outer_prob + inner_prob, max_coverage)
    
    # 有保险后的期望维修成本
    repair_cost = expected_repairs * (REPAIR_WITH_INSURANCE['outer'] + REPAIR_WITH_INSURANCE['inner'])
    
    return premium + repair_cost


def calculate_total_cost(plan_name, outer_prob, inner_prob):
    """
    计算各方案的总成本（含手机价格）
    """
    if plan_name == '无保险':
        repair_cost = calculate_no_insurance_cost(outer_prob, inner_prob)
    else:
        repair_cost = calculate_insured_cost(plan_name, outer_prob, inner_prob)
    return PHONE_PRICE + repair_cost


# ====== Step 3: 盈亏平衡分析 ======
def find_break_even_points(inner_prob=0.1, prob_range=(0, 0.5)):
    """
    找出各保险方案的盈亏平衡点（外屏碎裂概率）
    """
    no_insurance_cost_at_0 = calculate_no_insurance_cost(0, inner_prob)
    
    results = {}
    
    for plan_name in INSURANCE_PLANS:
        premium = INSURANCE_PLANS[plan_name]['price']
        max_coverage = INSURANCE_PLANS[plan_name]['coverage']
        
        # 在给定内屏概率下，找出水衡点
        break_even_outer = None
        
        for outer_prob in np.linspace(prob_range[0], prob_range[1], 1000):
            # 无保险成本
            no_ins_cost = calculate_no_insurance_cost(outer_prob, inner_prob)
            
            # 有保险成本
            insured_cost = calculate_insured_cost(plan_name, outer_prob, inner_prob)
            
            if insured_cost <= no_ins_cost:
                break_even_outer = outer_prob
                break
        
        results[plan_name] = break_even_outer
    
    return results


# ====== Step 4: 可视化 ======
def plot_cost_curves(inner_prob=0.1):
    """
    绘制概率-开销关系曲线图
    """
    outer_probs = np.linspace(0, 0.5, 100)
    
    # 计算各方案成本
    no_insurance_costs = [calculate_total_cost('无保险', p, inner_prob) for p in outer_probs]
    
    insured_costs = {}
    for plan_name in INSURANCE_PLANS:
        insured_costs[plan_name] = [calculate_total_cost(plan_name, p, inner_prob) for p in outer_probs]
    
    # 绑图
    plt.figure(figsize=(12, 8))
    
    # 无保险曲线
    plt.plot(outer_probs * 100, no_insurance_costs, 'b-', linewidth=2, label='无保险')
    
    # 各保险方案曲线
    colors = ['red', 'orange', 'green', 'purple']
    for i, plan_name in enumerate(INSURANCE_PLANS):
        plt.plot(outer_probs * 100, insured_costs[plan_name], 
                color=colors[i], linewidth=2, label=plan_name)
    
    # 手机价格参考线
    plt.axhline(y=PHONE_PRICE, color='gray', linestyle='--', alpha=0.5, label=f'手机价格 ({PHONE_PRICE}元)')
    
    plt.xlabel('外屏碎裂概率 (%)', fontsize=12)
    plt.ylabel('期望总开销 (元)', fontsize=12)
    plt.title(f'手机碎屏险成本分析（内屏碎裂概率={inner_prob*100}%）', fontsize=14)
    plt.legend(loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.xlim(0, 50)
    
    plt.tight_layout()
    plt.savefig('insurance_analysis.png', dpi=150)
    print("图表已保存至 insurance_analysis.png")
    plt.close()


# ====== Step 5: 蒙特卡洛模拟 ======
def monte_carlo_simulation(outer_prob, inner_prob, num_simulations=10000):
    """
    蒙特卡洛模拟验证理论计算
    """
    random.seed(42)  # 设置随机种子确保可复现
    
    results = {'无保险': [], '12个月1次': [], '12个月2次': [], '24个月1次': [], '24个月2次': []}
    
    for _ in range(num_simulations):
        # 模拟外屏是否碎裂
        outer_broken = random.random() < outer_prob
        inner_broken = random.random() < inner_prob
        
        # 计算无保险成本
        repair_cost_no_ins = 0
        if outer_broken:
            repair_cost_no_ins += REPAIR_NO_INSURANCE['outer']
        if inner_broken:
            repair_cost_no_ins += REPAIR_NO_INSURANCE['inner']
        results['无保险'].append(PHONE_PRICE + repair_cost_no_ins)
        
        # 计算各保险方案成本
        for plan_name, plan in INSURANCE_PLANS.items():
            premium = plan['price']
            max_coverage = plan['coverage']
            
            # 计算实际维修次数
            actual_repairs = 0
            if outer_broken:
                actual_repairs += 1
            if inner_broken:
                actual_repairs += 1
            
            # 保险覆盖部分
            covered_repairs = min(actual_repairs, max_coverage)
            uncovered_repairs = actual_repairs - covered_repairs
            
            # 保险后维修价格
            repair_cost_with_ins = 0
            if outer_broken:
                repair_cost_with_ins += REPAIR_WITH_INSURANCE['outer']
            if inner_broken:
                repair_cost_with_ins += REPAIR_WITH_INSURANCE['inner']
            
            total_cost = PHONE_PRICE + premium + repair_cost_with_ins
            results[plan_name].append(total_cost)
    
    # 统计结果
    print("\n========== 蒙特卡洛模拟结果 ==========")
    print(f"模拟次数: {num_simulations}")
    print(f"外屏碎裂概率: {outer_prob*100}%, 内屏碎裂概率: {inner_prob*100}%")
    print("-" * 50)
    
    # 理论值
    print("\n理论期望值 vs 模拟平均值:")
    for plan_name in results:
        theoretical = calculate_total_cost(plan_name if plan_name != '无保险' else '无保险', outer_prob, inner_prob)
        simulated_avg = sum(results[plan_name]) / len(results[plan_name])
        std_dev = np.std(results[plan_name])
        diff_pct = abs(theoretical - simulated_avg) / theoretical * 100 if theoretical > 0 else 0
        
        print(f"{plan_name:12s}: 理论={theoretical:.1f}元, 模拟={simulated_avg:.1f}元, 标准差={std_dev:.1f}元, 偏差={diff_pct:.2f}%")
    
    return results


# ====== Step 6: 完整分析报告 ======
def generate_report():
    """
    生成完整的分析报告
    """
    print("\n" + "=" * 60)
    print("           手机碎屏险成本分析报告")
    print("=" * 60)
    
    # 基础参数
    print("\n【基础参数】")
    print(f"手机价格: {PHONE_PRICE}元")
    print("\n维修价格对比:")
    print(f"  无保险 - 外屏: {REPAIR_NO_INSURANCE['outer']}元, 内屏: {REPAIR_NO_INSURANCE['inner']}元")
    print(f"  有保险 - 外屏: {REPAIR_WITH_INSURANCE['outer']}元, 内屏: {REPAIR_WITH_INSURANCE['inner']}元")
    
    print("\n【保险方案】")
    for plan_name, plan in INSURANCE_PLANS.items():
        print(f"  {plan_name}: 价格={plan['price']}元, 保障{plan['coverage']}次, 有效期{plan['duration_months']}个月")
    
    # 不同概率下的成本对比
    print("\n【成本对比分析】")
    test_probs = [(0.05, 0.05), (0.10, 0.10), (0.15, 0.15), (0.20, 0.20), (0.25, 0.25)]
    
    for outer_prob, inner_prob in test_probs:
        print(f"\n外屏碎裂概率: {outer_prob*100:.0f}%, 内屏碎裂概率: {inner_prob*100:.0f}%")
        print("-" * 50)
        
        # 无保险
        no_ins_cost = calculate_total_cost('无保险', outer_prob, inner_prob)
        print(f"  无保险: {no_ins_cost:.1f}元")
        
        # 各保险方案
        best_plan = None
        best_cost = no_ins_cost
        
        for plan_name in INSURANCE_PLANS:
            cost = calculate_total_cost(plan_name, outer_prob, inner_prob)
            recommendation = ""
            if cost < best_cost:
                recommendation = " ★推荐"
                best_cost = cost
                best_plan = plan_name
            print(f"  {plan_name}: {cost:.1f}元{recommendation}")
        
        if best_plan:
            print(f"  => 最优选择: {best_plan}, 节省 {no_ins_cost - best_cost:.1f}元")
    
    # 盈亏平衡分析
    print("\n【盈亏平衡分析】")
    print("（外屏碎裂概率达到以下值时，购买保险开始划算）")
    break_even = find_break_even_points(inner_prob=0.1)
    
    for plan_name, prob in break_even.items():
        if prob is not None:
            print(f"  {plan_name}: 外屏概率 > {prob*100:.1f}%")
        else:
            print(f"  {plan_name}: 在0-50%概率范围内无盈亏平衡点")
    
    # 决策建议
    print("\n【决策建议】")
    print("  1. 如果您经常不小心摔手机（碎屏概率较高），建议购买保险")
    print("  2. 如果您购买的是24个月方案，保障时间更长，性价比更高")
    print("  3. 如果您担心多次碎屏，选择2次保障的方案更安心")
    print("  4. 如果您使用手机很小心，碎屏概率低，不建议购买保险")


# ====== 主程序 ======
if __name__ == "__main__":
    # 生成完整报告
    generate_report()
    
    # 绘制可视化图表
    print("\n【生成可视化图表】")
    plot_cost_curves(inner_prob=0.10)
    
    # 蒙特卡洛模拟验证
    print("\n【蒙特卡洛模拟验证】")
    monte_carlo_simulation(outer_prob=0.10, inner_prob=0.10, num_simulations=10000)
    
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)
