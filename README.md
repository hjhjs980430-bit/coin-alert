# BTC Price Alert (Upbit / Binance)

비트코인(BTC) 가격을 일정 주기(기본 60초)로 조회하고, 설정한 상한/하한 가격을 넘거나 떨어지면 알림을 주는 파이썬 프로그램입니다.

- **가격 소스**: Upbit(`KRW-BTC`) 또는 Binance(`BTCUSDT`)
- **출력 방식**: 터미널에 현재 가격을 계속 출력
- **알림 방식**: macOS에서는 `osascript` 데스크톱 알림 지원

## 1) 프로젝트 파일

- `alert.py`: BTC 가격 조회 + 임계값 알림 로직
- `requirements.txt`: 파이썬 의존성
- `Dockerfile`: Apple Silicon(arm64) 환경용 이미지 빌드 설정

## 2) 로컬에서 실행하기

### 사전 준비

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 실행 예시

Upbit(KRW) 기준, 1분마다 확인:

```bash
python alert.py --source upbit --interval 60 --lower 130000000 --upper 150000000
```

Binance(USDT) 기준:

```bash
python alert.py --source binance --interval 60 --lower 80000 --upper 120000
```

알림이 한 번 발생하면 종료:

```bash
python alert.py --source upbit --lower 130000000 --once
```

## 3) 옵션 설명

- `--source`: `upbit` 또는 `binance` (기본값: `upbit`)
- `--lower`: 하한 가격
- `--upper`: 상한 가격
- `--interval`: 조회 주기(초), 기본 `60` (최소 `5`)
- `--once`: 첫 알림 발생 시 종료

> `--lower` 또는 `--upper` 중 최소 하나는 반드시 지정해야 합니다.

## 4) Docker로 빌드/실행 (Apple Silicon)

### 이미지 빌드

```bash
docker build -t btc-alert:latest .
```

### 컨테이너 실행 예시

Upbit 기준 실행:

```bash
docker run --rm btc-alert:latest python alert.py --source upbit --interval 60 --lower 130000000 --upper 150000000
```

Binance 기준 실행:

```bash
docker run --rm btc-alert:latest python alert.py --source binance --interval 60 --lower 80000 --upper 120000
```

## 5) 실행 시 출력 예시

```text
BTC 가격 모니터링 시작
- 소스: upbit
- 하한: 130,000,000 KRW
- 상한: 150,000,000 KRW
- 주기: 60초
중지하려면 Ctrl + C를 누르세요.

[2026-04-10 21:15:00] BTC: 141,230,000 KRW
[2026-04-10 21:16:00] BTC: 141,180,000 KRW
...
```

프로그램은 중지할 때까지 현재 가격을 계속 출력합니다. 종료는 `Ctrl + C`를 누르면 됩니다.
