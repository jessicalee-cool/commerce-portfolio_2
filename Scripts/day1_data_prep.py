"""
Day 1: 데이터 준비 및 기초 EDA
====================================

목표:
1. Olist 데이터셋 다운로드 및 로드
2. 9개 테이블 스키마 이해 및 관계 파악
3. 신규 vs 재구매 고객 분류
4. 기초 통계량 산출 및 데이터 품질 검증

토스 프로세스 단계: 문제 정의 (Problem Definition)
"""

import pandas as pd
import numpy as np
import sqlite3
import os
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 프로젝트 루트 경로 설정
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data' / 'raw'
PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'
OUTPUT_DIR = PROJECT_ROOT / 'outputs' / 'day1'

# 디렉토리 생성
for dir_path in [DATA_DIR, PROCESSED_DIR, OUTPUT_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("🚀 Day 1: 데이터 준비 및 기초 EDA")
print("=" * 80)

# ============================================================================
# STEP 1: 데이터 다운로드 안내
# ============================================================================
print("\n" + "=" * 80)
print("📥 STEP 1: 데이터 다운로드 안내")
print("=" * 80)

print("""
Olist 데이터셋을 다운로드해야 합니다.

[방법 1] Kaggle API 사용 (권장)
1. Kaggle 계정 생성 후 API 토큰 다운로드 (kaggle.json)
2. 터미널에서 실행:
   
   pip install kaggle
   kaggle datasets download -d olistbr/brazilian-ecommerce
   unzip brazilian-ecommerce.zip -d data/raw/

[방법 2] 수동 다운로드
1. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. 다운로드 후 data/raw/ 폴더에 압축 해제

필요한 파일 목록 (9개 CSV):
- olist_customers_dataset.csv
- olist_geolocation_dataset.csv
- olist_order_items_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_orders_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- product_category_name_translation.csv
""")

# 데이터 파일 존재 여부 확인
required_files = [
    'olist_customers_dataset.csv',
    'olist_orders_dataset.csv',
    'olist_order_items_dataset.csv',
    'olist_order_payments_dataset.csv',
    'olist_order_reviews_dataset.csv',
    'olist_products_dataset.csv',
    'olist_sellers_dataset.csv',
    'olist_geolocation_dataset.csv',
    'product_category_name_translation.csv'
]

files_exist = all((DATA_DIR / f).exists() for f in required_files)

if not files_exist:
    print("\n⚠️  데이터 파일이 없습니다. 위 안내를 따라 다운로드해주세요.")
    print(f"📁 데이터 경로: {DATA_DIR}")
    exit(1)
else:
    print("\n✅ 모든 데이터 파일이 준비되었습니다!")


# ============================================================================
# STEP 2: 데이터 로드 및 스키마 이해
# ============================================================================
print("\n" + "=" * 80)
print("📊 STEP 2: 데이터 로드 및 스키마 이해")
print("=" * 80)

# 각 테이블 로드
print("\n데이터 로드 중...")

customers = pd.read_csv(DATA_DIR / 'olist_customers_dataset.csv')
orders = pd.read_csv(DATA_DIR / 'olist_orders_dataset.csv')
order_items = pd.read_csv(DATA_DIR / 'olist_order_items_dataset.csv')
order_payments = pd.read_csv(DATA_DIR / 'olist_order_payments_dataset.csv')
order_reviews = pd.read_csv(DATA_DIR / 'olist_order_reviews_dataset.csv')
products = pd.read_csv(DATA_DIR / 'olist_products_dataset.csv')
sellers = pd.read_csv(DATA_DIR / 'olist_sellers_dataset.csv')
geolocation = pd.read_csv(DATA_DIR / 'olist_geolocation_dataset.csv')
category_translation = pd.read_csv(DATA_DIR / 'product_category_name_translation.csv')

print("✅ 데이터 로드 완료!")

# 테이블 크기 확인
print("\n" + "-" * 80)
print("📋 테이블별 레코드 수:")
print("-" * 80)

tables = {
    'customers': customers,
    'orders': orders,
    'order_items': order_items,
    'order_payments': order_payments,
    'order_reviews': order_reviews,
    'products': products,
    'sellers': sellers,
    'geolocation': geolocation,
    'category_translation': category_translation
}

for name, df in tables.items():
    print(f"{name:30s} : {len(df):>10,} rows × {len(df.columns):>3} columns")

# 스키마 상세 정보
print("\n" + "-" * 80)
print("🔍 핵심 테이블 스키마 상세 분석:")
print("-" * 80)

print("\n[1] orders (주문 테이블) - 프로젝트의 중심 테이블")
print("   역할: 각 주문의 상태, 타임스탬프, 고객 ID를 포함")
print("   컬럼:")
print(orders.dtypes)
print(f"\n   결측치: {orders.isnull().sum().sum()} 개")
print(f"   고유 주문: {orders['order_id'].nunique():,} 개")

print("\n[2] customers (고객 테이블)")
print("   역할: 고객 고유 ID로 재구매 추적 가능")
print("   컬럼:")
print(customers.dtypes)
print(f"\n   고유 고객: {customers['customer_unique_id'].nunique():,} 명")

print("\n[3] order_items (주문 상품 테이블)")
print("   역할: 각 주문에 포함된 상품 정보 (가격, 배송비)")
print("   컬럼:")
print(order_items.dtypes)
print(f"\n   총 상품 수: {len(order_items):,} 개")


# ============================================================================
# STEP 3: 데이터 품질 검증
# ============================================================================
print("\n" + "=" * 80)
print("🔬 STEP 3: 데이터 품질 검증")
print("=" * 80)

print("\n[검증 1] 날짜 데이터 형식 확인 및 변환")
print("-" * 80)

# 날짜 컬럼 변환
date_columns = [
    'order_purchase_timestamp',
    'order_approved_at',
    'order_delivered_carrier_date',
    'order_delivered_customer_date',
    'order_estimated_delivery_date'
]

for col in date_columns:
    if col in orders.columns:
        orders[col] = pd.to_datetime(orders[col], errors='coerce')
        print(f"✅ {col:40s} : {orders[col].dtype}")

# 데이터 기간 확인
print(f"\n📅 분석 기간:")
print(f"   시작일: {orders['order_purchase_timestamp'].min()}")
print(f"   종료일: {orders['order_purchase_timestamp'].max()}")
print(f"   기간: {(orders['order_purchase_timestamp'].max() - orders['order_purchase_timestamp'].min()).days} 일")

print("\n[검증 2] 주문 상태 분포")
print("-" * 80)
print(orders['order_status'].value_counts())

print("""
✅ 검증 근거:
- 'delivered' 상태가 대다수여야 정상 (완료된 주문)
- 'canceled', 'unavailable' 등은 분석에서 제외할 수 있음
- 우리의 관심사는 '성공적으로 완료된 첫 구매'이므로 delivered만 사용
""")

print("\n[검증 3] 결측치 분석")
print("-" * 80)

null_summary = orders.isnull().sum()
null_pct = (null_summary / len(orders) * 100).round(2)
null_df = pd.DataFrame({
    'Missing Count': null_summary,
    'Missing %': null_pct
}).sort_values('Missing Count', ascending=False)

print(null_df[null_df['Missing Count'] > 0])

print("""
✅ 검증 근거:
- order_delivered_customer_date: 배송 미완료 주문에서 결측 (정상)
- order_approved_at: 승인 전 주문에서 결측 (정상)
- 결측치가 10% 이상인 컬럼은 주의 깊게 처리 필요
""")


# ============================================================================
# STEP 4: 신규 vs 재구매 고객 분류
# ============================================================================
print("\n" + "=" * 80)
print("🎯 STEP 4: 신규 vs 재구매 고객 분류 (핵심 분석)")
print("=" * 80)

print("""
분석 목표:
- 신규 고객: customer_unique_id별 첫 구매 고객
- 재구매 고객: 2회 이상 구매 고객
- 첫 구매 시점 추적으로 코호트 분석 준비

비즈니스 근거:
- 신규 고객의 첫 구매 경험이 전체 LTV를 결정 (업계 연구 다수)
- 첫 구매 → 재구매 전환율이 플랫폼 성장의 핵심 지표
""")

# 고객별 주문 통계 계산
print("\n계산 중...")

# orders와 customers 조인
orders_with_customer = orders.merge(
    customers[['customer_id', 'customer_unique_id']], 
    on='customer_id', 
    how='left'
)

# 고객별 주문 집계
customer_order_stats = orders_with_customer.groupby('customer_unique_id').agg({
    'order_id': 'count',  # 총 주문 수
    'order_purchase_timestamp': 'min'  # 첫 구매 날짜
}).rename(columns={
    'order_id': 'total_orders',
    'order_purchase_timestamp': 'first_order_date'
}).reset_index()

# 신규/재구매 분류
customer_order_stats['customer_type'] = customer_order_stats['total_orders'].apply(
    lambda x: 'New Customer' if x == 1 else 'Repeat Customer'
)

# 결과 출력
print("\n" + "-" * 80)
print("📊 고객 분류 결과:")
print("-" * 80)

segment_counts = customer_order_stats['customer_type'].value_counts()
segment_pct = (segment_counts / len(customer_order_stats) * 100).round(2)

print(f"\n{'Customer Type':<20} {'Count':>10} {'Percentage':>12}")
print("-" * 45)
for segment in ['New Customer', 'Repeat Customer']:
    if segment in segment_counts.index:
        print(f"{segment:<20} {segment_counts[segment]:>10,} {segment_pct[segment]:>11.2f}%")

print(f"\n{'Total':<20} {len(customer_order_stats):>10,} {'100.00':>11}%")

print("""
✅ 해석:
- 일반적인 이커머스는 신규 고객 비율이 95-98%
- Olist 결과가 이 범위에 있으면 정상적인 패턴
- 재구매율이 낮다는 것은 리텐션 개선 여지가 크다는 의미 (기회!)
""")

# 재구매 고객의 주문 분포
print("\n" + "-" * 80)
print("📈 재구매 고객의 주문 횟수 분포:")
print("-" * 80)

repeat_customers = customer_order_stats[customer_order_stats['customer_type'] == 'Repeat Customer']
order_distribution = repeat_customers['total_orders'].value_counts().sort_index()

print(f"\n{'Order Count':>12} {'Customers':>12} {'Percentage':>12}")
print("-" * 40)
for orders_count in range(2, min(11, order_distribution.index.max() + 1)):
    if orders_count in order_distribution.index:
        count = order_distribution[orders_count]
        pct = (count / len(repeat_customers) * 100)
        print(f"{orders_count:>12} {count:>12,} {pct:>11.2f}%")

# 최대 주문 횟수
max_orders = customer_order_stats['total_orders'].max()
print(f"\n최대 주문 횟수: {max_orders}회 (슈퍼 로열 고객!)")


# ============================================================================
# STEP 5: 기초 통계량 산출
# ============================================================================
print("\n" + "=" * 80)
print("📊 STEP 5: 기초 통계량 산출")
print("=" * 80)

# 첫 구매 고객의 주문만 필터링
first_orders = orders_with_customer.merge(
    customer_order_stats[['customer_unique_id', 'first_order_date']], 
    on='customer_unique_id',
    how='inner'
)

# 첫 구매만 추출
first_orders_only = first_orders[
    first_orders['order_purchase_timestamp'] == first_orders['first_order_date']
].copy()

print(f"\n첫 구매 주문 수: {len(first_orders_only):,} 건")

# 주문 상품 정보와 조인하여 금액 계산
first_orders_with_items = first_orders_only.merge(
    order_items[['order_id', 'price', 'freight_value']], 
    on='order_id',
    how='left'
)

# 주문별 총 금액 계산
first_order_summary = first_orders_with_items.groupby('order_id').agg({
    'price': 'sum',
    'freight_value': 'sum'
}).reset_index()

first_order_summary['total_amount'] = (
    first_order_summary['price'] + first_order_summary['freight_value']
)

print("\n" + "-" * 80)
print("💰 첫 구매 금액 기초 통계:")
print("-" * 80)

stats = first_order_summary['total_amount'].describe()
print(f"\n{'Metric':<20} {'Value':>15}")
print("-" * 40)
print(f"{'평균 (Mean)':<20} ${stats['mean']:>14.2f}")
print(f"{'중앙값 (Median)':<20} ${stats['50%']:>14.2f}")
print(f"{'표준편차 (Std)':<20} ${stats['std']:>14.2f}")
print(f"{'최소값 (Min)':<20} ${stats['min']:>14.2f}")
print(f"{'25% 분위':<20} ${stats['25%']:>14.2f}")
print(f"{'75% 분위':<20} ${stats['75%']:>14.2f}")
print(f"{'최대값 (Max)':<20} ${stats['max']:>14.2f}")

print("""
✅ 해석:
- 평균 vs 중앙값: 중앙값이 평균보다 낮으면 소수 고액 주문이 평균을 끌어올림
- 표준편차: 값이 크면 고객별 구매 금액 편차가 큼 (세그먼트 전략 필요)
- 분위수: 25%-75% 범위가 핵심 고객군
""")

# 배송 소요 시간 분석 (delivered 주문만)
delivered_orders = first_orders_only[first_orders_only['order_status'] == 'delivered'].copy()

delivered_orders['delivery_days'] = (
    (delivered_orders['order_delivered_customer_date'] - 
     delivered_orders['order_purchase_timestamp']).dt.total_seconds() / 86400
).round(1)

print("\n" + "-" * 80)
print("🚚 첫 구매 배송 소요 시간 (일):")
print("-" * 80)

delivery_stats = delivered_orders['delivery_days'].describe()
print(f"\n{'Metric':<20} {'Days':>15}")
print("-" * 40)
print(f"{'평균 (Mean)':<20} {delivery_stats['mean']:>14.1f}")
print(f"{'중앙값 (Median)':<20} {delivery_stats['50%']:>14.1f}")
print(f"{'표준편차 (Std)':<20} {delivery_stats['std']:>14.1f}")
print(f"{'최소값 (Min)':<20} {delivery_stats['min']:>14.1f}")
print(f"{'25% 분위':<20} {delivery_stats['25%']:>14.1f}")
print(f"{'75% 분위':<20} {delivery_stats['75%']:>14.1f}")
print(f"{'최대값 (Max)':<20} {delivery_stats['max']:>14.1f}")

print("""
✅ 해석:
- 업계 평균: 아마존 프라임 1-2일, 일반 이커머스 7-14일
- Olist는 브라질 전역 커버 → 평균 10-15일 예상 정상 범위
- 배송 속도가 리텐션에 미치는 영향은 Day 4에서 가설 검증
""")


# ============================================================================
# STEP 6: 데이터 저장 (전처리 완료)
# ============================================================================
print("\n" + "=" * 80)
print("💾 STEP 6: 전처리 데이터 저장")
print("=" * 80)

# 저장할 데이터프레임 목록
save_data = {
    'customer_order_stats.csv': customer_order_stats,
    'first_orders_only.csv': first_orders_only,
    'first_order_summary.csv': first_order_summary
}

for filename, df in save_data.items():
    filepath = PROCESSED_DIR / filename
    df.to_csv(filepath, index=False)
    print(f"✅ 저장: {filename} ({len(df):,} rows)")

print(f"\n📁 저장 경로: {PROCESSED_DIR}")


# ============================================================================
# STEP 7: Day 1 요약 리포트
# ============================================================================
print("\n" + "=" * 80)
print("📋 Day 1 요약 리포트")
print("=" * 80)

print("""
✅ 완료된 작업:
1. ✓ Olist 데이터셋 9개 테이블 로드
2. ✓ 스키마 구조 및 관계 파악
3. ✓ 데이터 품질 검증 (결측치, 날짜, 상태)
4. ✓ 신규 vs 재구매 고객 분류
5. ✓ 첫 구매 기초 통계량 산출
6. ✓ 전처리 데이터 저장

📊 주요 발견:
- 총 고객 수: {total_customers:,} 명
- 신규 고객 비율: {new_pct:.2f}%
- 재구매 고객 비율: {repeat_pct:.2f}%
- 평균 첫 구매 금액: ${avg_amount:.2f}
- 평균 배송 소요일: {avg_delivery:.1f}일

🎯 다음 단계 (Day 2):
- 심화 EDA: 카테고리별, 지역별 분석
- 첫 구매 퍼널 분석
- 배송 성과와 리뷰 점수 관계
- 시각화 대시보드 생성
""".format(
    total_customers=len(customer_order_stats),
    new_pct=segment_pct.get('New Customer', 0),
    repeat_pct=segment_pct.get('Repeat Customer', 0),
    avg_amount=stats['mean'],
    avg_delivery=delivery_stats['mean']
))

print("\n" + "=" * 80)
print("🎉 Day 1 완료!")
print("=" * 80)
