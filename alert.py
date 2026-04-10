import argparse
import datetime as dt
import subprocess
import time
from typing import Optional

import requests

print("🚀 코인 감시 로봇 가동 시작!") # 이 줄이 있어야 시작된 걸 알 수 있어요!

UPBIT_TICKER_URL = "https://api.upbit.com/v1/ticker"
BINANCE_TICKER_URL = "https://api.binance.com/api/v3/ticker/price"


def fetch_btc_price_upbit_krw(timeout: int = 10) -> float:
    response = requests.get(
        UPBIT_TICKER_URL, params={"markets": "KRW-BTC"}, timeout=timeout
    )
    response.raise_for_status()
    data = response.json()
    return float(data[0]["trade_price"])


def fetch_btc_price_binance_usdt(timeout: int = 10) -> float:
    response = requests.get(
        BINANCE_TICKER_URL, params={"symbol": "BTCUSDT"}, timeout=timeout
    )
    response.raise_for_status()
    data = response.json()
    return float(data["price"])


def notify_macos(title: str, message: str) -> None:
    escaped_message = message.replace('"', '\\"')
    escaped_title = title.replace('"', '\\"')
    script = f'display notification "{escaped_message}" with title "{escaped_title}"'
    try:
        subprocess.run(["osascript", "-e", script], check=False)
    except Exception:
        # Desktop notification can fail in Docker/headless environments.
        pass


def format_price(value: float, currency: str) -> str:
    if currency == "KRW":
        return f"{value:,.0f} KRW"
    return f"{value:,.2f} USDT"


def make_alert_message(
    price: float,
    lower: Optional[float],
    upper: Optional[float],
    currency: str,
) -> Optional[str]:
    current = format_price(price, currency)
    if lower is not None and price <= lower:
        return (
            f"BTC 가격 하락 알림: 현재 {current} "
            f"(기준 하한 {format_price(lower, currency)})"
        )
    if upper is not None and price >= upper:
        return (
            f"BTC 가격 상승 알림: 현재 {current} "
            f"(기준 상한 {format_price(upper, currency)})"
        )
    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="BTC 가격을 1분마다 조회하고 기준가 이탈 시 알림을 보냅니다."
    )
    parser.add_argument(
        "--source",
        choices=["upbit", "binance"],
        default="upbit",
        help="가격 조회 소스 (기본: upbit)",
    )
    parser.add_argument("--lower", type=float, default=None, help="하한 가격")
    parser.add_argument("--upper", type=float, default=None, help="상한 가격")
    parser.add_argument("--interval", type=int, default=60, help="조회 주기(초), 기본 60")
    parser.add_argument(
        "--once",
        action="store_true",
        help="알림이 한 번 발생하면 종료",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.lower is None and args.upper is None:
        raise SystemExit("오류: --lower 또는 --upper 중 하나는 반드시 지정해야 합니다.")
    if args.interval < 5:
        raise SystemExit("오류: --interval은 최소 5초 이상으로 지정해주세요.")

    if args.source == "upbit":
        fetch_price = fetch_btc_price_upbit_krw
        currency = "KRW"
    else:
        fetch_price = fetch_btc_price_binance_usdt
        currency = "USDT"

    print("BTC 가격 모니터링 시작")
    print(f"- 소스: {args.source}")
    print(f"- 하한: {format_price(args.lower, currency) if args.lower is not None else '미설정'}")
    print(f"- 상한: {format_price(args.upper, currency) if args.upper is not None else '미설정'}")
    print(f"- 주기: {args.interval}초")
    print("중지하려면 Ctrl + C를 누르세요.\n")

    try:
        while True:
            now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            try:
                price = fetch_price()
                print(f"[{now}] BTC: {format_price(price, currency)}")

                message = make_alert_message(price, args.lower, args.upper, currency)
                if message:
                    print(f"ALERT: {message}")
                    notify_macos("BTC Alert", message)
                    if args.once:
                        print("한 번 알림 발생으로 종료합니다.")
                        break
            except requests.RequestException as exc:
                print(f"[{now}] 가격 조회 실패: {exc}")
            except (KeyError, ValueError, IndexError) as exc:
                print(f"[{now}] 응답 파싱 실패: {exc}")

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n모니터링을 종료했습니다.")


if __name__ == "__main__":
    main()
