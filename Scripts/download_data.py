"""
Kaggle 데이터 자동 다운로드 스크립트
=====================================

사용법:
1. Kaggle API 토큰 설정 완료 후
2. 터미널에서 실행: python scripts/download_data.py
"""

import os
import subprocess
from pathlib import Path
import zipfile
import sys

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data' / 'raw'

def check_kaggle_setup():
    """Kaggle API 설정 확인"""
    kaggle_dir = Path.home() / '.kaggle'
    kaggle_json = kaggle_dir / 'kaggle.json'
    
    if not kaggle_json.exists():
        print("❌ Kaggle API 토큰이 없습니다!")
        print("\n📝 설정 방법:")
        print("1. https://www.kaggle.com/settings/account")
        print("2. 'Create New API Token' 클릭")
        print(f"3. 다운로드한 kaggle.json을 {kaggle_dir}에 저장")
        
        if os.name != 'nt':  # Mac/Linux
            print("4. 권한 설정: chmod 600 ~/.kaggle/kaggle.json")
        
        return False
    
    return True

def install_kaggle():
    """Kaggle 패키지 설치"""
    print("📦 Kaggle 패키지 설치 중...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'kaggle'], 
                      check=True, capture_output=True)
        print("✅ 설치 완료!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 설치 실패: {e}")
        return False

def download_dataset():
    """데이터셋 다운로드"""
    print("\n📥 Olist 데이터셋 다운로드 중...")
    print("   (약 30MB, 1-2분 소요)")
    
    try:
        subprocess.run([
            'kaggle', 'datasets', 'download', 
            '-d', 'olistbr/brazilian-ecommerce',
            '-p', str(DATA_DIR)
        ], check=True)
        
        print("✅ 다운로드 완료!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 다운로드 실패: {e}")
        print("\n💡 대안:")
        print("   1. 수동 다운로드: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
        print(f"   2. 다운로드 후 {DATA_DIR}에 압축 해제")
        return False
    except FileNotFoundError:
        print("❌ 'kaggle' 명령어를 찾을 수 없습니다!")
        print("\n해결방법:")
        print("   pip install kaggle")
        print("   또는 가상환경을 활성화했는지 확인하세요")
        return False

def extract_dataset():
    """압축 해제"""
    print("\n📂 압축 해제 중...")
    
    zip_path = DATA_DIR / 'brazilian-ecommerce.zip'
    
    if not zip_path.exists():
        print(f"❌ 압축 파일을 찾을 수 없습니다: {zip_path}")
        return False
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(DATA_DIR)
        
        # 압축 파일 삭제
        zip_path.unlink()
        
        print("✅ 압축 해제 완료!")
        return True
    except Exception as e:
        print(f"❌ 압축 해제 실패: {e}")
        return False

def verify_files():
    """파일 검증"""
    print("\n🔍 파일 검증 중...")
    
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
    
    all_exist = True
    for filename in required_files:
        filepath = DATA_DIR / filename
        if filepath.exists():
            size_mb = filepath.stat().st_size / 1024 / 1024
            print(f"   ✅ {filename:<45} ({size_mb:.2f} MB)")
        else:
            print(f"   ❌ {filename:<45} (Missing)")
            all_exist = False
    
    return all_exist

def main():
    print("=" * 80)
    print("🚀 Olist 데이터셋 자동 다운로드")
    print("=" * 80)
    
    # 디렉토리 생성
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"📁 데이터 저장 경로: {DATA_DIR}")
    
    # 1. Kaggle 설정 확인
    print("\n[1/5] Kaggle API 설정 확인...")
    if not check_kaggle_setup():
        return
    print("✅ Kaggle API 설정 완료")
    
    # 2. Kaggle 패키지 설치 확인
    print("\n[2/5] Kaggle 패키지 확인...")
    try:
        import kaggle
        print("✅ Kaggle 패키지 이미 설치됨")
    except ImportError:
        if not install_kaggle():
            return
    
    # 3. 데이터셋 다운로드
    print("\n[3/5] 데이터셋 다운로드...")
    if not download_dataset():
        return
    
    # 4. 압축 해제
    print("\n[4/5] 압축 해제...")
    if not extract_dataset():
        return
    
    # 5. 파일 검증
    print("\n[5/5] 파일 검증...")
    if verify_files():
        print("\n" + "=" * 80)
        print("🎉 데이터 준비 완료!")
        print("=" * 80)
        print("\n다음 단계:")
        print("   python scripts/day1_data_prep.py")
    else:
        print("\n❌ 일부 파일이 누락되었습니다.")
        print("   수동 다운로드를 시도해주세요.")

if __name__ == '__main__':
    main()