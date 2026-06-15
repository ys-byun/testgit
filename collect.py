import os
from datetime import datetime
import yfinance as yf
from supabase import create_client

# Supabase 접속 정보 (GitHub 환경변수에서 안전하게 가져옴)
SUPABASE_URL = os.environ.get("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.environ.get("NEXT_PUBLIC_SUPABASE_ANON_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# 추적할 핵심 원자재 및 에너지 지표 정의
TARGET_ASSETS = {
    "WTI 원유": "CL=F",
    "천연가스": "NG=F",
    "금 (Gold)": "GC=F",
    "구리 (Copper)": "HG=F"
}

def collect_and_save():
    print(f"[{datetime.now()}] 원자재 데이터 수집 시작...")
    for name, code in TARGET_ASSETS.items():
        try:
            ticker = yf.Ticker(code)
            hist = ticker.history(period="1d")
            if hist.empty:
                print(f"⚠️ {name} ({code}) 데이터를 가져오지 못했습니다.")
                continue

            latest_row = hist.iloc[-1]
            price = float(latest_row['Close'])
            record_date = hist.index[-1].strftime('%Y-%m-%d')

            payload = {
                "asset_name": name,
                "asset_code": code,
                "price": price,
                "record_date": record_date
            }

            # Supabase 테이블에 데이터 삽입
            supabase.table("asset_trends").insert(payload).execute()
            print(f"✅ {name} 저장 완료: {price} ({record_date})")
        except Exception as e:
            print(f"❌ {name} ({code}) 처리 중 오류 발생: {str(e)}")

if __name__ == "__main__":
    collect_and_save()
