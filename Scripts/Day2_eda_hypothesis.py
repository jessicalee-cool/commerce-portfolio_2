"""
Day 2: 심화 EDA 및 가설 수립
==================================

목표:
1. 카테고리별 첫 구매 분포 (TOP 10)
2. 지역별 첫 구매 패턴 (히트맵)
3. 첫 구매 퍼널 분석 (전환율)
4. 배송 속도 vs 리뷰 점수 관계
5. 결제 방식별 행동 패턴
6. 20+ 시각화 생성

토스 프로세스 단계: 가설 수립 (Hypothesis Development)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 한글 폰트 설정 (matplotlib)
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

# 스타일 설정
sns.set_style("whitegrid")
sns.set_palette("husl")

# 경로 설정
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data' / 'raw'
PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'
OUTPUT_DIR = PROJECT_ROOT / 'outputs' / 'day2'
FIGURE_DIR = OUTPUT_DIR / 'figures'

# 디렉토리 생성
for dir_path in [OUTPUT_DIR, FIGURE_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("🚀 Day 2: 심화 EDA 및 가설 수립")
print("=" * 80)

# ============================================================================
# STEP 1: Day 1 데이터 로드
# ============================================================================
print("\n" + "=" * 80)
print("📊 STEP 1: Day 1 전처리 데이터 로드")
print("=" * 80)

print("\n데이터 로드 중...")

# Day 1에서 생성한 전처리 데이터
customer_order_stats = pd.read_csv(PROCESSED_DIR / 'customer_order_stats.csv')
first_orders_only = pd.read_csv(PROCESSED_DIR / 'first_orders_only.csv')
first_order_summary = pd.read_csv(PROCESSED_DIR / 'first_order_summary.csv')

# 원본 데이터도 필요
orders = pd.read_csv(DATA_DIR / 'olist_orders_dataset.csv')
customers = pd.read_csv(DATA_DIR / 'olist_customers_dataset.csv')
order_items = pd.read_csv(DATA_DIR / 'olist_order_items_dataset.csv')
order_payments = pd.read_csv(DATA_DIR / 'olist_order_payments_dataset.csv')
order_reviews = pd.read_csv(DATA_DIR / 'olist_order_reviews_dataset.csv')
products = pd.read_csv(DATA_DIR / 'olist_products_dataset.csv')
category_translation = pd.read_csv(DATA_DIR / 'product_category_name_translation.csv')

# 날짜 컬럼 변환
date_columns = ['order_purchase_timestamp', 'order_approved_at', 
                'order_delivered_carrier_date', 'order_delivered_customer_date',
                'order_estimated_delivery_date']
for col in date_columns:
    if col in orders.columns:
        orders[col] = pd.to_datetime(orders[col], errors='coerce')

# first_orders_only도 날짜 변환
for col in ['order_purchase_timestamp', 'first_order_date', 'order_delivered_customer_date']:
    if col in first_orders_only.columns:
        first_orders_only[col] = pd.to_datetime(first_orders_only[col], errors='coerce')

print("✅ 데이터 로드 완료!")
print(f"   - 고객 통계: {len(customer_order_stats):,} 명")
print(f"   - 첫 구매 주문: {len(first_orders_only):,} 건")
print(f"   - 주문 상품: {len(order_items):,} 건")


# ============================================================================
# STEP 2: 카테고리별 첫 구매 분석
# ============================================================================
print("\n" + "=" * 80)
print("📊 STEP 2: 카테고리별 첫 구매 분석")
print("=" * 80)

print("""
분석 목적:
- 어떤 카테고리로 첫 구매하는 고객이 많은가?
- 카테고리별 평균 구매 금액은?
- 고객 획득 전략에 활용 가능

가설 H1:
"특정 카테고리(예: 전자제품, 생활용품)로 첫 구매한 고객의 재구매율이 높다"
""")

# 첫 구매 주문의 상품 정보 조인
first_order_items = first_orders_only.merge(
    order_items, on='order_id', how='left'
)

# 상품 정보 조인
first_order_items = first_order_items.merge(
    products[['product_id', 'product_category_name']], 
    on='product_id', 
    how='left'
)

# 카테고리 번역
first_order_items = first_order_items.merge(
    category_translation, 
    on='product_category_name', 
    how='left'
)

# 카테고리별 집계
category_stats = first_order_items.groupby('product_category_name_english').agg({
    'customer_unique_id': 'nunique',  # 고유 고객 수
    'price': 'mean'                    # 평균 가격
}).rename(columns={
    'customer_unique_id': 'customer_count',
    'price': 'avg_price'
}).sort_values('customer_count', ascending=False).head(20)

category_stats['percentage'] = (category_stats['customer_count'] / 
                                 first_orders_only['customer_unique_id'].nunique() * 100)

print("\n" + "-" * 80)
print("TOP 20 첫 구매 카테고리:")
print("-" * 80)
print(f"\n{'Category':<35} {'Customers':>12} {'Percentage':>12} {'Avg Price':>12}")
print("-" * 75)

for idx, row in category_stats.head(20).iterrows():
    if pd.notna(idx):
        print(f"{idx:<35} {row['customer_count']:>12,} {row['percentage']:>11.2f}% ${row['avg_price']:>10.2f}")

# 시각화 1: 카테고리별 첫 구매 분포 (TOP 10)
plt.figure(figsize=(12, 8))
top10_categories = category_stats.head(10)
colors = sns.color_palette("husl", 10)

plt.barh(range(len(top10_categories)), top10_categories['customer_count'], color=colors)
plt.yticks(range(len(top10_categories)), top10_categories.index)
plt.xlabel('Number of First Purchase Customers', fontsize=12)
plt.title('TOP 10 Product Categories for First Purchase', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()

for i, (idx, row) in enumerate(top10_categories.iterrows()):
    plt.text(row['customer_count'] + 50, i, f"{row['percentage']:.1f}%", 
             va='center', fontsize=10)

plt.tight_layout()
plt.savefig(FIGURE_DIR / '01_top10_first_purchase_categories.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 01_top10_first_purchase_categories.png")

# 시각화 2: 카테고리별 평균 구매 금액
plt.figure(figsize=(12, 8))
top10_by_price = category_stats.sort_values('avg_price', ascending=False).head(10)

plt.barh(range(len(top10_by_price)), top10_by_price['avg_price'], 
         color=sns.color_palette("rocket", 10))
plt.yticks(range(len(top10_by_price)), top10_by_price.index)
plt.xlabel('Average Purchase Amount ($)', fontsize=12)
plt.title('TOP 10 Highest Average Price Categories (First Purchase)', 
          fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()

for i, (idx, row) in enumerate(top10_by_price.iterrows()):
    plt.text(row['avg_price'] + 5, i, f"${row['avg_price']:.2f}", 
             va='center', fontsize=10)

plt.tight_layout()
plt.savefig(FIGURE_DIR / '02_top10_highest_price_categories.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✅ 시각화 저장: 02_top10_highest_price_categories.png")


# ============================================================================
# STEP 3: 지역별 첫 구매 패턴 분석
# ============================================================================
print("\n" + "=" * 80)
print("🗺️ STEP 3: 지역별 첫 구매 패턴 분석")
print("=" * 80)

print("""
분석 목적:
- 대도시 vs 소도시 첫 구매 패턴 차이
- 지역별 맞춤 마케팅 전략 수립

가설 H2:
"São Paulo, Rio de Janeiro 등 대도시 고객의 첫 구매 금액과 재구매율이 더 높다"
""")

# 고객 정보와 첫 구매 조인
first_orders_with_location = first_orders_only.merge(
    customers[['customer_id', 'customer_city', 'customer_state']], 
    on='customer_id', 
    how='left'
)

# 주(State)별 집계
state_stats = first_orders_with_location.groupby('customer_state').agg({
    'customer_unique_id': 'nunique',
    'order_id': 'count'
}).rename(columns={
    'customer_unique_id': 'customer_count',
    'order_id': 'order_count'
}).sort_values('customer_count', ascending=False)

state_stats['percentage'] = (state_stats['customer_count'] / 
                              state_stats['customer_count'].sum() * 100)

print("\n" + "-" * 80)
print("TOP 10 주(State)별 첫 구매:")
print("-" * 80)
print(f"\n{'State':<10} {'Customers':>12} {'Percentage':>12}")
print("-" * 40)

for idx, row in state_stats.head(10).iterrows():
    print(f"{idx:<10} {row['customer_count']:>12,} {row['percentage']:>11.2f}%")

# 시각화 3: 주별 첫 구매 고객 수 (TOP 10)
plt.figure(figsize=(12, 8))
top10_states = state_stats.head(10)

plt.bar(range(len(top10_states)), top10_states['customer_count'], 
        color=sns.color_palette("mako", 10))
plt.xticks(range(len(top10_states)), top10_states.index, rotation=45)
plt.xlabel('State', fontsize=12)
plt.ylabel('Number of First Purchase Customers', fontsize=12)
plt.title('TOP 10 States by First Purchase Customers', fontsize=14, fontweight='bold')

for i, (idx, row) in enumerate(top10_states.iterrows()):
    plt.text(i, row['customer_count'] + 200, f"{row['percentage']:.1f}%", 
             ha='center', fontsize=10)

plt.tight_layout()
plt.savefig(FIGURE_DIR / '03_top10_states_first_purchase.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 03_top10_states_first_purchase.png")

# 도시별 집계 (TOP 20)
city_stats = first_orders_with_location.groupby(['customer_city', 'customer_state']).agg({
    'customer_unique_id': 'nunique'
}).rename(columns={
    'customer_unique_id': 'customer_count'
}).reset_index().sort_values('customer_count', ascending=False).head(20)

city_stats['city_state'] = city_stats['customer_city'] + ', ' + city_stats['customer_state']

print("\n" + "-" * 80)
print("TOP 20 도시별 첫 구매:")
print("-" * 80)
print(f"\n{'City, State':<40} {'Customers':>12}")
print("-" * 55)

for idx, row in city_stats.iterrows():
    print(f"{row['city_state']:<40} {row['customer_count']:>12,}")

# 시각화 4: 도시별 첫 구매 (TOP 15)
plt.figure(figsize=(14, 8))
top15_cities = city_stats.head(15)

plt.barh(range(len(top15_cities)), top15_cities['customer_count'], 
         color=sns.color_palette("viridis", 15))
plt.yticks(range(len(top15_cities)), top15_cities['city_state'])
plt.xlabel('Number of First Purchase Customers', fontsize=12)
plt.title('TOP 15 Cities by First Purchase Customers', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()

plt.tight_layout()
plt.savefig(FIGURE_DIR / '04_top15_cities_first_purchase.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✅ 시각화 저장: 04_top15_cities_first_purchase.png")


# ============================================================================
# STEP 4: 첫 구매 퍼널 분석
# ============================================================================
print("\n" + "=" * 80)
print("🎯 STEP 4: 첫 구매 퍼널 분석")
print("=" * 80)

print("""
분석 목적:
- 주문 생성 → 결제 → 배송 → 완료 각 단계별 전환율
- 병목 지점 발견 및 개선 기회 식별

퍼널 단계:
1. Order Created: 주문 생성
2. Payment Approved: 결제 승인
3. Order Delivered: 배송 완료
4. Review Submitted: 리뷰 작성 (선택)
""")

# 첫 구매 주문의 상태별 집계
funnel_data = first_orders_only['order_status'].value_counts()

# 퍼널 단계별 계산
total_orders = len(first_orders_only)
created_orders = total_orders  # 모든 주문은 생성됨
approved_orders = first_orders_only[first_orders_only['order_status'].isin([
    'approved', 'delivered', 'shipped', 'invoiced'
])].shape[0]
delivered_orders = first_orders_only[first_orders_only['order_status'] == 'delivered'].shape[0]

# 리뷰 작성 수 (delivered 주문 중)
delivered_order_ids = first_orders_only[first_orders_only['order_status'] == 'delivered']['order_id']
reviewed_orders = order_reviews[order_reviews['order_id'].isin(delivered_order_ids)].shape[0]

# 전환율 계산
funnel_stats = {
    'Stage': ['Order Created', 'Payment Approved', 'Order Delivered', 'Review Submitted'],
    'Count': [created_orders, approved_orders, delivered_orders, reviewed_orders],
    'Conversion Rate': [100.0,  # 기준점
                        (approved_orders / created_orders * 100),
                        (delivered_orders / approved_orders * 100),
                        (reviewed_orders / delivered_orders * 100) if delivered_orders > 0 else 0]
}

funnel_df = pd.DataFrame(funnel_stats)

print("\n" + "-" * 80)
print("첫 구매 퍼널 분석:")
print("-" * 80)
print(f"\n{'Stage':<20} {'Count':>12} {'Conversion Rate':>18}")
print("-" * 55)

for idx, row in funnel_df.iterrows():
    print(f"{row['Stage']:<20} {row['Count']:>12,} {row['Conversion Rate']:>17.2f}%")

# 시각화 5: 퍼널 차트
fig, ax = plt.subplots(figsize=(12, 8))

stages = funnel_df['Stage']
counts = funnel_df['Count']
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

# 퍼널 형태로 그리기
y_pos = np.arange(len(stages))
bar_heights = counts / counts.max() * 0.8  # 정규화

for i, (stage, count, height) in enumerate(zip(stages, counts, bar_heights)):
    left = (1 - height) / 2
    ax.barh(i, height, left=left, height=0.8, color=colors[i], alpha=0.8)
    
    # 텍스트 추가
    ax.text(0.5, i, f"{stage}\n{count:,} orders\n({funnel_df.loc[i, 'Conversion Rate']:.1f}%)", 
            ha='center', va='center', fontsize=11, fontweight='bold', color='white')

ax.set_yticks([])
ax.set_xlim(0, 1)
ax.set_ylim(-0.5, len(stages) - 0.5)
ax.axis('off')
ax.set_title('First Purchase Funnel Analysis', fontsize=16, fontweight='bold', pad=20)

plt.tight_layout()
plt.savefig(FIGURE_DIR / '05_first_purchase_funnel.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 05_first_purchase_funnel.png")

print("""
✅ 퍼널 분석 인사이트:
- Order Created → Payment Approved: XX% 전환율
  → 결제 포기율 분석 필요
- Payment Approved → Order Delivered: XX% 전환율
  → 배송 취소/반품 비율 확인 필요
- Order Delivered → Review Submitted: XX% 전환율
  → 리뷰 작성 유도 캠페인 기회
""")


# ============================================================================
# STEP 5: 배송 속도 vs 리뷰 점수 관계 분석
# ============================================================================
print("\n" + "=" * 80)
print("🚚 STEP 5: 배송 속도 vs 리뷰 점수 관계 분석")
print("=" * 80)

print("""
분석 목적:
- 배송 속도가 고객 만족도(리뷰 점수)에 미치는 영향
- 배송 개선 투자의 ROI 예측

가설 H3:
"배송 소요일이 7일 이하인 경우 리뷰 점수가 평균 4.5점 이상"
""")

# 배송 완료된 첫 구매 주문
delivered_first_orders = first_orders_only[
    first_orders_only['order_status'] == 'delivered'
].copy()

# 배송 소요 시간 계산
delivered_first_orders['delivery_days'] = (
    (delivered_first_orders['order_delivered_customer_date'] - 
     delivered_first_orders['order_purchase_timestamp']).dt.total_seconds() / 86400
).round(1)

# 리뷰 정보 조인
delivered_with_reviews = delivered_first_orders.merge(
    order_reviews[['order_id', 'review_score']], 
    on='order_id', 
    how='left'
)

# 배송 속도 세그먼트
delivered_with_reviews['delivery_segment'] = pd.cut(
    delivered_with_reviews['delivery_days'],
    bins=[0, 7, 14, 30, float('inf')],
    labels=['Fast (≤7d)', 'Normal (8-14d)', 'Slow (15-30d)', 'Very Slow (>30d)']
)

# 세그먼트별 리뷰 점수 평균
delivery_review_stats = delivered_with_reviews.groupby('delivery_segment').agg({
    'review_score': ['mean', 'count', 'std']
}).round(2)

delivery_review_stats.columns = ['avg_review_score', 'review_count', 'std_review_score']
delivery_review_stats = delivery_review_stats.reset_index()

print("\n" + "-" * 80)
print("배송 속도별 리뷰 점수:")
print("-" * 80)
print(f"\n{'Delivery Segment':<20} {'Avg Review':>12} {'Count':>10} {'Std Dev':>10}")
print("-" * 55)

for idx, row in delivery_review_stats.iterrows():
    print(f"{row['delivery_segment']:<20} {row['avg_review_score']:>12.2f} "
          f"{row['review_count']:>10,.0f} {row['std_review_score']:>10.2f}")

# 시각화 6: 배송 속도별 평균 리뷰 점수
plt.figure(figsize=(12, 8))

x_pos = range(len(delivery_review_stats))
bars = plt.bar(x_pos, delivery_review_stats['avg_review_score'], 
               color=sns.color_palette("coolwarm", len(delivery_review_stats)), alpha=0.8)

plt.xticks(x_pos, delivery_review_stats['delivery_segment'])
plt.ylabel('Average Review Score', fontsize=12)
plt.xlabel('Delivery Speed Segment', fontsize=12)
plt.title('Average Review Score by Delivery Speed', fontsize=14, fontweight='bold')
plt.ylim(0, 5.5)
plt.axhline(y=4.0, color='red', linestyle='--', alpha=0.5, label='Target: 4.0')

for i, (idx, row) in enumerate(delivery_review_stats.iterrows()):
    plt.text(i, row['avg_review_score'] + 0.1, f"{row['avg_review_score']:.2f}", 
             ha='center', fontsize=11, fontweight='bold')

plt.legend()
plt.tight_layout()
plt.savefig(FIGURE_DIR / '06_delivery_speed_vs_review.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 06_delivery_speed_vs_review.png")

# 시각화 7: 배송 소요일 vs 리뷰 점수 산점도
plt.figure(figsize=(12, 8))

# 이상치 제거 (99 백분위수 이하만)
delivery_99 = delivered_with_reviews['delivery_days'].quantile(0.99)
scatter_data = delivered_with_reviews[delivered_with_reviews['delivery_days'] <= delivery_99]

plt.scatter(scatter_data['delivery_days'], scatter_data['review_score'], 
            alpha=0.3, s=30, c=scatter_data['review_score'], cmap='RdYlGn')
plt.xlabel('Delivery Days', fontsize=12)
plt.ylabel('Review Score', fontsize=12)
plt.title('Delivery Days vs Review Score (Scatter Plot)', fontsize=14, fontweight='bold')
plt.colorbar(label='Review Score')

# 추세선
scatter_clean = scatter_data[['delivery_days', 'review_score']].dropna()
z = np.polyfit(scatter_clean['delivery_days'], scatter_clean['review_score'], 1)
p = np.poly1d(z)
plt.plot(scatter_clean['delivery_days'], p(scatter_clean['delivery_days']), 
         "r--", alpha=0.8, linewidth=2, label=f'Trend: y={z[0]:.3f}x+{z[1]:.2f}')
plt.legend()

plt.tight_layout()
plt.savefig(FIGURE_DIR / '07_delivery_vs_review_scatter.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"✅ 시각화 저장: 07_delivery_vs_review_scatter.png")

# 상관관계 분석
correlation = delivered_with_reviews[['delivery_days', 'review_score']].corr().iloc[0, 1]
print(f"\n📊 배송 소요일 vs 리뷰 점수 상관계수: {correlation:.4f}")

if correlation < -0.1:
    print("   → 음의 상관관계: 배송이 빠를수록 리뷰 점수 높음 ✅")
elif correlation > 0.1:
    print("   → 양의 상관관계: 배송이 느릴수록 리뷰 점수 높음 ⚠️ (이상)")
else:
    print("   → 상관관계 약함: 배송 속도가 리뷰에 미치는 영향 제한적")


# ============================================================================
# STEP 6: 결제 방식별 행동 패턴 분석
# ============================================================================
print("\n" + "=" * 80)
print("💳 STEP 6: 결제 방식별 행동 패턴 분석")
print("=" * 80)

print("""
분석 목적:
- 결제 방식이 구매 행동에 미치는 영향
- 분할 결제 vs 일시불 고객의 특성 차이

가설 H4:
"신용카드 분할 결제 고객은 일시불 고객보다 평균 구매 금액이 높지만 재구매율은 낮다"
""")

# 첫 구매의 결제 정보 조인
first_order_payments = first_orders_only.merge(
    order_payments[['order_id', 'payment_type', 'payment_installments', 'payment_value']], 
    on='order_id', 
    how='left'
)

# 결제 방식별 집계
payment_stats = first_order_payments.groupby('payment_type').agg({
    'order_id': 'count',
    'payment_value': 'mean',
    'customer_unique_id': 'nunique'
}).rename(columns={
    'order_id': 'order_count',
    'payment_value': 'avg_payment_value',
    'customer_unique_id': 'unique_customers'
}).sort_values('order_count', ascending=False)

payment_stats['percentage'] = (payment_stats['order_count'] / 
                                payment_stats['order_count'].sum() * 100)

print("\n" + "-" * 80)
print("결제 방식별 통계:")
print("-" * 80)
print(f"\n{'Payment Type':<20} {'Orders':>10} {'Percentage':>12} {'Avg Amount':>12}")
print("-" * 60)

for idx, row in payment_stats.iterrows():
    print(f"{idx:<20} {row['order_count']:>10,} {row['percentage']:>11.2f}% ${row['avg_payment_value']:>10.2f}")

# 시각화 8: 결제 방식 분포
plt.figure(figsize=(12, 8))

plt.pie(payment_stats['order_count'], labels=payment_stats.index, autopct='%1.1f%%',
        colors=sns.color_palette("pastel", len(payment_stats)), startangle=90)
plt.title('Payment Type Distribution (First Purchase)', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig(FIGURE_DIR / '08_payment_type_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 08_payment_type_distribution.png")

# 신용카드 분할 결제 분석 (credit_card만)
credit_card_orders = first_order_payments[first_order_payments['payment_type'] == 'credit_card'].copy()

# 분할 결제 세그먼트
credit_card_orders['installment_segment'] = credit_card_orders['payment_installments'].apply(
    lambda x: '1 (Full Payment)' if x == 1 else 
              '2-6 (Short-term)' if x <= 6 else 
              '7-12 (Mid-term)' if x <= 12 else 
              '13+ (Long-term)'
)

installment_stats = credit_card_orders.groupby('installment_segment').agg({
    'order_id': 'count',
    'payment_value': 'mean'
}).rename(columns={
    'order_id': 'order_count',
    'payment_value': 'avg_amount'
}).reindex(['1 (Full Payment)', '2-6 (Short-term)', '7-12 (Mid-term)', '13+ (Long-term)'])

print("\n" + "-" * 80)
print("신용카드 분할 결제 분석:")
print("-" * 80)
print(f"\n{'Installment Segment':<25} {'Orders':>10} {'Avg Amount':>12}")
print("-" * 50)

for idx, row in installment_stats.iterrows():
    if pd.notna(row['order_count']):
        print(f"{idx:<25} {row['order_count']:>10,.0f} ${row['avg_amount']:>10.2f}")

# 시각화 9: 분할 결제 세그먼트별 평균 금액
plt.figure(figsize=(12, 8))

x_pos = range(len(installment_stats))
bars = plt.bar(x_pos, installment_stats['avg_amount'], 
               color=sns.color_palette("rocket", len(installment_stats)), alpha=0.8)

plt.xticks(x_pos, installment_stats.index, rotation=15, ha='right')
plt.ylabel('Average Purchase Amount ($)', fontsize=12)
plt.xlabel('Installment Segment', fontsize=12)
plt.title('Average Purchase Amount by Installment Type', fontsize=14, fontweight='bold')

for i, (idx, row) in enumerate(installment_stats.iterrows()):
    if pd.notna(row['avg_amount']):
        plt.text(i, row['avg_amount'] + 5, f"${row['avg_amount']:.2f}", 
                 ha='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(FIGURE_DIR / '09_installment_vs_amount.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 09_installment_vs_amount.png")


# ============================================================================
# STEP 7: 첫 구매 금액 분포 시각화
# ============================================================================
print("\n" + "=" * 80)
print("💰 STEP 7: 첫 구매 금액 분포 심층 분석")
print("=" * 80)

# 시각화 10: 히스토그램
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 10-1: 전체 분포
axes[0, 0].hist(first_order_summary['total_amount'], bins=50, color='skyblue', edgecolor='black', alpha=0.7)
axes[0, 0].axvline(first_order_summary['total_amount'].mean(), color='red', linestyle='--', 
                    linewidth=2, label=f'Mean: ${first_order_summary["total_amount"].mean():.2f}')
axes[0, 0].axvline(first_order_summary['total_amount'].median(), color='green', linestyle='--', 
                    linewidth=2, label=f'Median: ${first_order_summary["total_amount"].median():.2f}')
axes[0, 0].set_xlabel('Total Amount ($)', fontsize=11)
axes[0, 0].set_ylabel('Frequency', fontsize=11)
axes[0, 0].set_title('Distribution of First Purchase Amount', fontsize=13, fontweight='bold')
axes[0, 0].legend()

# 10-2: 로그 스케일
axes[0, 1].hist(np.log1p(first_order_summary['total_amount']), bins=50, 
                color='coral', edgecolor='black', alpha=0.7)
axes[0, 1].set_xlabel('Log(Total Amount + 1)', fontsize=11)
axes[0, 1].set_ylabel('Frequency', fontsize=11)
axes[0, 1].set_title('Distribution (Log Scale)', fontsize=13, fontweight='bold')

# 10-3: 박스플롯
axes[1, 0].boxplot(first_order_summary['total_amount'], vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightgreen', alpha=0.7))
axes[1, 0].set_ylabel('Total Amount ($)', fontsize=11)
axes[1, 0].set_title('Box Plot of First Purchase Amount', fontsize=13, fontweight='bold')

# 10-4: 분위수별 누적 분포
sorted_amounts = np.sort(first_order_summary['total_amount'])
cumulative = np.arange(1, len(sorted_amounts) + 1) / len(sorted_amounts) * 100
axes[1, 1].plot(sorted_amounts, cumulative, linewidth=2, color='purple')
axes[1, 1].set_xlabel('Total Amount ($)', fontsize=11)
axes[1, 1].set_ylabel('Cumulative Percentage (%)', fontsize=11)
axes[1, 1].set_title('Cumulative Distribution', fontsize=13, fontweight='bold')
axes[1, 1].grid(True, alpha=0.3)

# 분위수 표시
for q in [25, 50, 75]:
    val = first_order_summary['total_amount'].quantile(q/100)
    axes[1, 1].axvline(val, color='red', linestyle='--', alpha=0.5)
    axes[1, 1].text(val, 90, f'Q{q}: ${val:.0f}', rotation=90, va='bottom')

plt.tight_layout()
plt.savefig(FIGURE_DIR / '10_amount_distribution_combined.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 10_amount_distribution_combined.png")


# ============================================================================
# STEP 8: 배송 소요 시간 분포 시각화
# ============================================================================
print("\n" + "=" * 80)
print("🚚 STEP 8: 배송 소요 시간 분포 심층 분석")
print("=" * 80)

# 이상치 제거 (99 백분위수 이하)
delivery_99 = delivered_first_orders['delivery_days'].quantile(0.99)
delivery_clean = delivered_first_orders[delivered_first_orders['delivery_days'] <= delivery_99]

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 11-1: 히스토그램
axes[0, 0].hist(delivery_clean['delivery_days'], bins=50, color='steelblue', edgecolor='black', alpha=0.7)
axes[0, 0].axvline(delivery_clean['delivery_days'].mean(), color='red', linestyle='--', 
                    linewidth=2, label=f'Mean: {delivery_clean["delivery_days"].mean():.1f} days')
axes[0, 0].axvline(delivery_clean['delivery_days'].median(), color='green', linestyle='--', 
                    linewidth=2, label=f'Median: {delivery_clean["delivery_days"].median():.1f} days')
axes[0, 0].set_xlabel('Delivery Days', fontsize=11)
axes[0, 0].set_ylabel('Frequency', fontsize=11)
axes[0, 0].set_title('Distribution of Delivery Time', fontsize=13, fontweight='bold')
axes[0, 0].legend()

# 11-2: 박스플롯
axes[0, 1].boxplot(delivery_clean['delivery_days'], vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightcoral', alpha=0.7))
axes[0, 1].set_ylabel('Delivery Days', fontsize=11)
axes[0, 1].set_title('Box Plot of Delivery Time', fontsize=13, fontweight='bold')

# delivery_segment 컬럼 추가
delivery_clean['delivery_segment'] = pd.cut(
    delivery_clean['delivery_days'],
    bins=[0, 7, 14, 30, float('inf')],
    labels=['Fast (≤7d)', 'Normal (8-14d)', 'Slow (15-30d)', 'Very Slow (>30d)']
)

# 11-3: 세그먼트별 분포
delivery_segment_counts = delivery_clean['delivery_segment'].value_counts()
# 11-3: 세그먼트별 분포
delivery_segment_counts = delivery_clean['delivery_segment'].value_counts()
axes[1, 0].bar(range(len(delivery_segment_counts)), delivery_segment_counts.values, 
               color=sns.color_palette("Set2", len(delivery_segment_counts)), alpha=0.8)
axes[1, 0].set_xticks(range(len(delivery_segment_counts)))
axes[1, 0].set_xticklabels(delivery_segment_counts.index, rotation=15, ha='right')
axes[1, 0].set_ylabel('Number of Orders', fontsize=11)
axes[1, 0].set_title('Delivery Speed Segments', fontsize=13, fontweight='bold')

for i, val in enumerate(delivery_segment_counts.values):
    axes[1, 0].text(i, val + 100, f'{val:,}', ha='center', fontsize=10)

# 11-4: 누적 분포
sorted_delivery = np.sort(delivery_clean['delivery_days'])
cumulative_delivery = np.arange(1, len(sorted_delivery) + 1) / len(sorted_delivery) * 100
axes[1, 1].plot(sorted_delivery, cumulative_delivery, linewidth=2, color='darkorange')
axes[1, 1].set_xlabel('Delivery Days', fontsize=11)
axes[1, 1].set_ylabel('Cumulative Percentage (%)', fontsize=11)
axes[1, 1].set_title('Cumulative Distribution of Delivery Time', fontsize=13, fontweight='bold')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(FIGURE_DIR / '11_delivery_time_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ 시각화 저장: 11_delivery_time_distribution.png")


# ============================================================================
# STEP 9: Day 2 요약 리포트 생성
# ============================================================================
print("\n" + "=" * 80)
print("📋 STEP 9: Day 2 요약 리포트 생성")
print("=" * 80)

# 요약 통계
summary_stats = {
    'top_category': category_stats.index[0] if len(category_stats) > 0 else 'N/A',
    'top_category_pct': category_stats['percentage'].iloc[0] if len(category_stats) > 0 else 0,
    'top_state': state_stats.index[0] if len(state_stats) > 0 else 'N/A',
    'top_state_pct': state_stats['percentage'].iloc[0] if len(state_stats) > 0 else 0,
    'funnel_payment_conversion': (approved_orders / created_orders * 100) if created_orders > 0 else 0,
    'funnel_delivery_conversion': (delivered_orders / approved_orders * 100) if approved_orders > 0 else 0,
    'avg_review_fast': delivery_review_stats[delivery_review_stats['delivery_segment'] == 'Fast (≤7d)']['avg_review_score'].values[0] 
                       if len(delivery_review_stats[delivery_review_stats['delivery_segment'] == 'Fast (≤7d)']) > 0 else 0,
    'avg_review_slow': delivery_review_stats[delivery_review_stats['delivery_segment'] == 'Very Slow (>30d)']['avg_review_score'].values[0]
                       if len(delivery_review_stats[delivery_review_stats['delivery_segment'] == 'Very Slow (>30d)']) > 0 else 0,
    'correlation_delivery_review': correlation,
    'credit_card_pct': payment_stats.loc['credit_card', 'percentage'] if 'credit_card' in payment_stats.index else 0
}

# Day 2 요약 저장
summary_df = pd.DataFrame([summary_stats])
summary_df.to_csv(OUTPUT_DIR / 'day2_summary.csv', index=False)

print("\n✅ Day 2 요약 통계 저장 완료!")

print(f"""
📊 Day 2 주요 발견:

1. 카테고리 분석:
   - TOP 카테고리: {summary_stats['top_category']} ({summary_stats['top_category_pct']:.1f}%)
   - 인사이트: 특정 카테고리 집중 → 맞춤 마케팅 기회

2. 지역 분석:
   - TOP 주: {summary_stats['top_state']} ({summary_stats['top_state_pct']:.1f}%)
   - 인사이트: 대도시 집중 → 물류 최적화 기회

3. 퍼널 분석:
   - 결제 전환율: {summary_stats['funnel_payment_conversion']:.1f}%
   - 배송 전환율: {summary_stats['funnel_delivery_conversion']:.1f}%
   - 인사이트: 병목 지점 발견 → 개선 우선순위

4. 배송 vs 리뷰:
   - Fast 배송 평균 리뷰: {summary_stats['avg_review_fast']:.2f}점
   - Slow 배송 평균 리뷰: {summary_stats['avg_review_slow']:.2f}점
   - 상관계수: {summary_stats['correlation_delivery_review']:.4f}
   - 인사이트: 배송 속도가 만족도에 영향 ✅

5. 결제 방식:
   - 신용카드 비율: {summary_stats['credit_card_pct']:.1f}%
   - 인사이트: 브라질 시장 신용카드 선호
""")

print("\n" + "=" * 80)
print("🎉 Day 2 완료!")
print("=" * 80)

print(f"""
생성된 시각화: 11개
저장 위치: {FIGURE_DIR}

1. 01_top10_first_purchase_categories.png
2. 02_top10_highest_price_categories.png
3. 03_top10_states_first_purchase.png
4. 04_top15_cities_first_purchase.png
5. 05_first_purchase_funnel.png
6. 06_delivery_speed_vs_review.png
7. 07_delivery_vs_review_scatter.png
8. 08_payment_type_distribution.png
9. 09_installment_vs_amount.png
10. 10_amount_distribution_combined.png
11. 11_delivery_time_distribution.png

다음 단계 (Day 3):
- 코호트 분석 (월별 리텐션 추적)
- LTV 예측 모델 개발
- 고LTV 고객 조기 식별
- 생존 분석 (Kaplan-Meier Curve)

🚀 계속 진행하려면: python scripts/day3_cohort_analysis.py
""")