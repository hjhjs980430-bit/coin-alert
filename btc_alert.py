import argparse
import datetime as dt
import subprocess
import time
from typing import Optional

import requests


COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"


def fetch_btc_price_krw(timeout: int = 10) -> float:
    params = {
        "ids": "bitcoin",
        "vs_currencies": "krw",
    }
    response = requests.get(COINGECKO_URL, params=params, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    return float(data["bitcoin"]["krw"])


def notify_macos(title: str, message: str) -> None:
    script = f'display notification "{message}" with title "{title}"'
    try:
        subprocess.run(["osascript", "-e", script], check=False)
    except Exception:
        # If desktop notification fails, console output still works.
        pass


def fmt_krw(value: float) -> str:
    return f"{value:,.0f} KRW"


def should_alert(price: float, lower: Optional[float], upper: Optional[float]) -> Optional[str]:
    if lower is not None and price <= lower:
        return f"BTC 가격 하락 알림: 현재 {fmt_krw(price)} (기준 하한 {fmt_krw(lower)})"
    if upper is not None and price >= upper:
        return f"BTC 가격 상승 알림: 현재 {fmt_krw(price)} (기준 상한 {fmt_krw(upper)})"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="BTC 가격을 주기적으로 확인하고 기준가 이탈 시 알림을 보냅니다."
    )
    parser.add_argument("--lower", type=float, default=None, help="하한 가격 (KRW)")
    parser.add_argument("--upper", type=float, default=None, help="상한 가격 (KRW)")
    parser.add_argument("--interval", type=int, default=60, help="확인 주기(초), 기본 60")
    parser.add_argument(
        "--once",
        action="store_true",
        help="알림이 한 번 발생하면 프로그램을 종료합니다.",
    )
    args = parser.parse_args()

    if args.lower is None and args.upper is None:
        raise SystemExit("오류: --lower 또는 --upper 중 하나는 반드시 지정해야 합니다.")
    if args.interval < 5:
        raise SystemExit("오류: --interval은 최소 5초 이상으로 지정해주세요.")

    print("BTC 가격 모니터링 시작")
    print(f"- 하한: {fmt_krw(args.lower) if args.lower is not None else '미설정'}")
    print(f"- 상한: {fmt_krw(args.upper) if args.upper is not None else '미설정'}")
    print(f"- 주기: {args.interval}초")
    print("중지하려면 Ctrl + C를 누르세요.\n")

    try:
        while True:
            now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            try:
                price = fetch_btc_price_krw()
                print(f"[{now}] BTC: {fmt_krw(price)}")
                message = should_alert(price, args.lower, args.upper)
                if message:
                    print(f"ALERT: {message}")
                    notify_macos("BTC Alert", message)
                    if args.once:
                        print("한 번 알림 발생으로 종료합니다.")
                        break
            except requests.RequestException as exc:
                print(f"[{now}] 가격 조회 실패: {exc}")
            except (KeyError, ValueError) as exc:
                print(f"[{now}] 응답 파싱 실패: {exc}")

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n모니터링을 종료했습니다.")


if __name__ == "__main__":
    main()
